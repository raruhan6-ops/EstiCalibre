"""Recover issue type, priority and component count at the cutoff (Study 4, S4-D15 (a)).

For Class A issues whose change history shows an edit of issue type, priority or
component after the estimate was set (the cutoff), request the change history
again and keep only the old and new *values* of those three fields, with the
event time. Category names only: no user names, comments or text are stored.

Then reconstruct the value at the cutoff for every Class A issue:
  type, priority = old value of the first edit after the cutoff, else the
                   exported value;
  component count = exported count - components added after the cutoff
                    + components removed after the cutoff.
Events after the export time are ignored.

Outputs (git-ignored):
  data/raw/josse/changelog/field_values.jsonl  (raw, resumable)
  data/raw/josse/derived/cutoff_values.csv     (one row per Class A issue)
Usage: python -I scripts/study4/fetch_field_values.py [--limit N] [--delay 1.0] [--no-fetch]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_josse  # noqa: E402
import fetch_changelogs as fc  # noqa: E402
import profile_josse  # noqa: E402
import timing_josse  # noqa: E402

FIELDS = {"issuetype": "type", "priority": "priority", "Component": "component"}
STRUCTURAL = {"type", "priority", "component"}


def reduce(key: str, status: int, d: dict | None) -> dict:
    rec = {"key": key, "status": status, "events": []}
    if d is None:
        return rec
    ch = d.get("changelog") or {}
    rec["complete"] = ch.get("total") == len(ch.get("histories") or [])
    for h in ch.get("histories") or []:
        for it in h.get("items") or []:
            if it.get("field") in FIELDS:
                rec["events"].append({"t": h.get("created"), "field": FIELDS[it["field"]],
                                      "from": it.get("fromString"), "to": it.get("toString")})
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=profile_josse.RAW)
    ap.add_argument("--timing", type=Path, default=Path("data/raw/josse/derived/timing.csv"))
    ap.add_argument("--changelog", type=Path, default=Path("data/raw/josse/changelog/changelogs.jsonl"))
    ap.add_argument("--values", type=Path, default=Path("data/raw/josse/changelog/field_values.jsonl"))
    ap.add_argument("--out", type=Path, default=Path("data/raw/josse/derived/cutoff_values.csv"))
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args(argv)

    timing = {r["key"]: r for r in csv.DictReader(open(a.timing, encoding="utf-8"))
              if r["timing_class"] == "A_verified"}
    hist = {json.loads(l)["key"]: json.loads(l) for l in open(a.changelog, encoding="utf-8")}

    need = []
    for k, t in timing.items():
        cutoff = timing_josse.iso_any(t["est_set"])
        if any(ev["kind"] in STRUCTURAL and timing_josse.iso(ev["t"]) > cutoff for ev in hist[k]["events"]):
            need.append((t["family"], k))
    need.sort()

    done = {}
    if a.values.exists():
        for line in a.values.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["status"] == 200:
                done[r["key"]] = r
    pending = [x for x in need if x[1] not in done][: a.limit]
    print(f"{len(timing)} Class A issues, {len(need)} with structural edits after the cutoff, "
          f"{len(done)} fetched, {len(pending)} to fetch", flush=True)
    if not a.no_fetch and pending:
        a.values.parent.mkdir(parents=True, exist_ok=True)
        with open(a.values, "a", encoding="utf-8") as fh:
            for n, (fam, key) in enumerate(pending, 1):
                url = f"{fc.BASES[fam]}/rest/api/2/issue/{key}?expand=changelog&fields=created"
                status, d = fc.get(url)
                rec = reduce(key, status, d)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                if status == 200:
                    done[key] = rec
                if n % 50 == 0:
                    print(f"{n}/{len(pending)}", flush=True)
                time.sleep(a.delay)

    # reconstruct values at the cutoff for every Class A issue
    export = {}
    for r in profile_josse.read_rows(a.raw / "dataset_replication" / "raw_data"):
        if r["Issue key"] in timing:
            export_t, _ = timing_josse.file_export_time(r["_file"])
            export[r["Issue key"]] = (r["Issue Type"], r["Priority"], r["_n_components"], export_t)
    rows, missing = [], 0
    for k, t in sorted(timing.items()):
        typ, pri, ncomp, export_t = export[k]
        cutoff = timing_josse.iso_any(t["est_set"])
        status = "unchanged"
        if any(k == x[1] for x in need):
            rec = done.get(k)
            if rec is None or not rec.get("complete", False):
                status, missing = "values_missing", missing + 1
            else:
                status = "reconstructed"
                after = sorted((e for e in rec["events"]
                                if cutoff < timing_josse.iso(e["t"]) <= export_t), key=lambda e: e["t"])
                first = {}
                for e in after:
                    first.setdefault(e["field"], e)
                if "type" in first and first["type"]["from"]:
                    typ = first["type"]["from"]
                if "priority" in first and first["priority"]["from"]:
                    pri = first["priority"]["from"]
                adds = sum(1 for e in after if e["field"] == "component" and e["to"] and not e["from"])
                rems = sum(1 for e in after if e["field"] == "component" and e["from"] and not e["to"])
                ncomp = max(0, ncomp - adds + rems)
        rows.append({"key": k, "type_at_cutoff": typ, "priority_at_cutoff": pri,
                     "component_count_at_cutoff": ncomp, "status": status})

    a.out.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by[r["status"]] = by.get(r["status"], 0) + 1
    print(json.dumps({"class_A": len(rows), "status": by}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
