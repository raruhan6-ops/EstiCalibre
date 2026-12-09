"""Retrieve Jira change histories for JOSSE estimated issues (Study 4, decision S4-D13).

For every Apache and JBoss issue in the JOSSE raw CSVs with a positive Original
Estimate and positive Time Spent, request the public, anonymous Jira REST endpoint
  <base>/rest/api/2/issue/<key>?expand=changelog&fields=created,issuetype,project
and keep only what S4-D13 allows:
  - issue key requested, key returned (issues can move), HTTP status;
  - creation time;
  - Original Estimate change events: time, old value, new value (seconds);
  - times (only) of Remaining Estimate, Time Spent and work-log events;
  - times (only) of edits to type, priority, component, summary and description.
No user names, comments, text or field values other than the estimate are stored.
Time Spent values are not stored.

Output: data/raw/josse/changelog/changelogs.jsonl (one line per issue; resumable)
and MANIFEST.json with its SHA-256. Requests are throttled (default 1 per second).

Usage: python -I scripts/study4/fetch_changelogs.py [--limit N] [--delay 1.0]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_josse  # noqa: E402  (our own reader of the raw CSVs)

BASES = {"Apache": "https://issues.apache.org/jira", "JBoss": "https://issues.redhat.com"}
HEADERS = {"User-Agent": "study4-changelog/1.0", "Accept": "application/json"}
ESTIMATE = "timeoriginalestimate"
TIMES_ONLY = {"timeestimate": "remaining_estimate", "timespent": "time_spent", "WorklogId": "worklog",
              "WorklogTimeSpent": "worklog", "issuetype": "type", "priority": "priority",
              "Component": "component", "summary": "summary", "description": "description"}


def targets(raw: Path) -> list[tuple[str, str]]:
    out = []
    for r in profile_josse.read_rows(raw / "dataset_replication" / "raw_data"):
        if r["_family"] not in BASES:
            continue
        e, t = profile_josse.num(r.get("Original Estimate", "")), profile_josse.num(r.get("Time Spent", ""))
        if e and e > 0 and t and t > 0:
            out.append((r["_family"], r["Issue key"]))
    return sorted(set(out), key=lambda x: (x[0], x[1]))


def get(url: str, attempts: int = 4) -> tuple[int, dict | None]:
    for i in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as resp:
                return resp.status, json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403, 404):
                return exc.code, None
            wait = int(exc.headers.get("Retry-After", "0") or 0) or 10 * i
        except (OSError, ValueError):
            wait = 10 * i
        if i == attempts:
            return -1, None
        time.sleep(wait)
    return -1, None


def reduce(family: str, key: str, status: int, d: dict | None) -> dict:
    rec = {"family": family, "key": key, "status": status}
    if d is None:
        return rec
    ch = d.get("changelog") or {}
    hist = ch.get("histories") or []
    rec.update({"returned_key": d.get("key"), "created": (d.get("fields") or {}).get("created"),
                "histories_total": ch.get("total"), "histories_returned": len(hist),
                "estimate_events": [], "events": []})
    for h in hist:
        for it in h.get("items") or []:
            field = it.get("field")
            if field == ESTIMATE:
                rec["estimate_events"].append({"t": h.get("created"), "from": it.get("from"), "to": it.get("to")})
            elif field in TIMES_ONLY:
                rec["events"].append({"t": h.get("created"), "kind": TIMES_ONLY[field]})
    return rec


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=profile_josse.RAW)
    ap.add_argument("--out", type=Path, default=Path("data/raw/josse/changelog"))
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args(argv)

    todo = targets(a.raw)
    a.out.mkdir(parents=True, exist_ok=True)
    jsonl = a.out / "changelogs.jsonl"
    done = set()
    if jsonl.exists():
        for line in jsonl.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["status"] != -1:  # retry transient failures on a rerun
                done.add(r["key"])
    pending = [t for t in todo if t[1] not in done][: a.limit]
    print(f"{len(todo)} target issues, {len(done)} done, {len(pending)} to fetch", flush=True)

    with open(jsonl, "a", encoding="utf-8") as fh:
        for n, (family, key) in enumerate(pending, 1):
            url = f"{BASES[family]}/rest/api/2/issue/{key}?expand=changelog&fields=created,issuetype,project"
            status, d = get(url)
            fh.write(json.dumps(reduce(family, key, status, d)) + "\n")
            fh.flush()
            if n % 100 == 0:
                print(f"{n}/{len(pending)}", flush=True)
            time.sleep(a.delay)

    # keep the last record per key (a rerun may append a retry)
    last = {}
    for line in jsonl.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        last[r["key"]] = r
    status = {}
    for r in last.values():
        status[str(r["status"])] = status.get(str(r["status"]), 0) + 1
    manifest = {"retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "targets": len(todo), "records": len(last), "status_counts": status,
                "file": jsonl.name, "sha256": sha256(jsonl), "bases": BASES}
    (a.out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
