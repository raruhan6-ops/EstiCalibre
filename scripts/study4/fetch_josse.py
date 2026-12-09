"""Download the JOSSE dataset (Study 4, Gate 1) and record file hashes.

Source: Alhamed, M., & Storer, T. (2022). JOSSE: A Software Development Effort
Dataset Annotated with Expert Estimates (Version 1.0). Zenodo.
doi 10.5281/zenodo.7022735. Licence: CC BY 4.0.

The archive is written to data/raw/josse/ (git-ignored), checked against the MD5
published by Zenodo and pinned in this script, and extracted into
data/raw/josse/extracted/ with path checks (no absolute paths, no "..").
A manifest with SHA-256 hashes of the archive and every extracted file is written
next to the archive. Nothing in the archive is executed.

Usage: python scripts/study4/fetch_josse.py [--out data/raw/josse] [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

RECORD = 7022735
API = f"https://zenodo.org/api/records/{RECORD}"
EXPECTED = {"name": "JOSSE_Dataset.zip", "bytes": 193085891, "md5": "4673967bed8c9b7ab360bbe0e8d97206"}
HEADERS = {"User-Agent": "study4-fetch/1.0"}


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as resp:
        return json.load(resp)


def _download(url: str, dest: Path, attempts: int = 3) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    for i in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=600) as resp, open(tmp, "wb") as fh:
                while chunk := resp.read(1 << 20):
                    fh.write(chunk)
            tmp.replace(dest)
            return
        except OSError as exc:
            if i == attempts:
                raise
            print(f"  retry {i}/{attempts - 1} after error: {exc}")
            time.sleep(5 * i)


def _digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def _safe_extract(archive: Path, target: Path) -> list[Path]:
    target.mkdir(parents=True, exist_ok=True)
    written = []
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            name = PurePosixPath(info.filename)
            if name.is_absolute() or ".." in name.parts or ":" in info.filename:
                raise ValueError(f"Unsafe path in archive: {info.filename!r}")
            if info.is_dir():
                continue
            dest = target.joinpath(*name.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(dest, "wb") as out:
                while chunk := src.read(1 << 20):
                    out.write(chunk)
            written.append(dest)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="data/raw/josse", type=Path)
    ap.add_argument("--force", action="store_true", help="re-download and re-extract")
    args = ap.parse_args(argv)

    meta = _get_json(API)
    licence = (meta.get("metadata", {}).get("license") or {}).get("id")
    if licence != "cc-by-4.0":
        print(f"Unexpected licence {licence!r}; stopping.", file=sys.stderr)
        return 2
    files = {f["key"]: f for f in meta["files"]}
    entry = files.get(EXPECTED["name"])
    if entry is None or entry["size"] != EXPECTED["bytes"] or entry["checksum"] != f"md5:{EXPECTED['md5']}":
        print(f"Zenodo file listing differs from the pinned record: {sorted(files)}", file=sys.stderr)
        return 2

    args.out.mkdir(parents=True, exist_ok=True)
    archive = args.out / EXPECTED["name"]
    if args.force or not archive.exists():
        print(f"downloading {EXPECTED['name']} ({EXPECTED['bytes'] / 1e6:.1f} MB)")
        _download(entry["links"]["self"], archive)
    md5 = _digest(archive, "md5")
    if md5 != EXPECTED["md5"]:
        print(f"MD5 mismatch: {md5} != {EXPECTED['md5']}", file=sys.stderr)
        return 1

    extracted_dir = args.out / "extracted"
    if args.force or not extracted_dir.exists():
        _safe_extract(archive, extracted_dir)
    extracted = sorted(p for p in extracted_dir.rglob("*") if p.is_file())

    manifest = {
        "dataset": meta["metadata"].get("title"),
        "doi": meta.get("doi"),
        "record": RECORD,
        "version": meta["metadata"].get("version"),
        "licence": licence,
        "publication_date": meta["metadata"].get("publication_date"),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "archive": {"name": archive.name, "bytes": archive.stat().st_size, "md5_published": EXPECTED["md5"],
                    "sha256": _digest(archive, "sha256")},
        "extracted": [{"path": p.relative_to(extracted_dir).as_posix(), "bytes": p.stat().st_size,
                       "sha256": _digest(p, "sha256")} for p in extracted],
    }
    (args.out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{manifest['archive']['sha256']}  {archive.name}")
    print(f"{len(extracted)} files extracted to {extracted_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
