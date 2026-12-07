"""Download the CESAW dataset (Study 3, Gate 1) and record file hashes.

Source: Nichols, W. R. (2019). CESAW Project Data Fact sheets. Carnegie Mellon
University. KiltHub article 9922697, version 1, doi 10.1184/R1/9922697.v1.
Licence: CC BY 4.0.

Files are written to data/raw/cesaw/ (git-ignored). Each file is checked against
the MD5 checksum published by KiltHub (figshare), and a manifest with SHA-256
hashes is written next to the files.

Usage: python scripts/study3/fetch_cesaw.py [--out data/raw/cesaw] [--force]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ARTICLE_ID = 9922697
VERSION = 1
API = f"https://api.figshare.com/v2/articles/{ARTICLE_ID}/versions/{VERSION}"


def _get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "study3-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def _download(url: str, dest: Path, attempts: int = 3) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "study3-fetch/1.0"})
    tmp = dest.with_suffix(dest.suffix + ".part")
    for i in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp, open(tmp, "wb") as fh:
                while chunk := resp.read(1 << 20):
                    fh.write(chunk)
            tmp.replace(dest)
            return
        except OSError as exc:  # URLError and SSL errors are OSError subclasses
            if i == attempts:
                raise
            print(f"  retry {i}/{attempts - 1} after error: {exc}")
            time.sleep(2 * i)


def _digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="data/raw/cesaw", type=Path)
    ap.add_argument("--force", action="store_true", help="re-download existing files")
    args = ap.parse_args(argv)

    meta = _get_json(API)
    licence = (meta.get("license") or {}).get("name")
    if licence != "CC BY 4.0":
        print(f"Unexpected licence {licence!r}; stopping.", file=sys.stderr)
        return 2

    args.out.mkdir(parents=True, exist_ok=True)
    entries = []
    for f in sorted(meta["files"], key=lambda x: x["name"]):
        dest = args.out / f["name"]
        if args.force or not dest.exists():
            print(f"downloading {f['name']} ({f['size'] / 1e6:.1f} MB)")
            _download(f["download_url"], dest)
        md5 = _digest(dest, "md5")
        if f.get("computed_md5") and md5 != f["computed_md5"]:
            print(f"MD5 mismatch for {f['name']}: {md5} != {f['computed_md5']}", file=sys.stderr)
            return 1
        entries.append(
            {
                "name": f["name"],
                "bytes": dest.stat().st_size,
                "md5_published": f.get("computed_md5"),
                "sha256": _digest(dest, "sha256"),
            }
        )

    manifest = {
        "dataset": meta.get("title"),
        "doi": meta.get("doi"),
        "article_id": ARTICLE_ID,
        "version": VERSION,
        "licence": licence,
        "published_date": meta.get("published_date"),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": entries,
    }
    (args.out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for e in entries:
        print(f"{e['sha256']}  {e['name']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
