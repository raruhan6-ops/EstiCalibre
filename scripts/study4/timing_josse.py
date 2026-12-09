"""Classify estimate timing for JOSSE estimated issues (Study 4, Gate 2 input).

Combines the raw CSV export (creation time, current Original Estimate, work-log
start dates) with the retrieved change histories (fetch_changelogs.py). Events
after the issue's export time (from its CSV file name) are ignored, so the
population is the one JOSSE recorded.

Per issue it derives:
  first_work  = earliest of: CSV work-log start dates, change-history work-log or
                time-spent events (the record time).
  est_set     = creation time if the estimate was present at creation (no change
                event, or the first event has a non-empty old value), otherwise the
                time of the first event that set it.
  Class A     = history retrieved and complete, est_set < first_work, and no
                estimate change at or after first_work.
  estimate_at_cutoff = the estimate value in force at est_set (from the history);
                compared only with the current exported estimate (estimate vs
                estimate), never with effort.

Writes per-issue classes to data/raw/josse/derived/timing.csv (git-ignored) and
aggregate counts to docs/research/study4/gate2/timing_summary.json.
No Time Spent value is read or written.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_josse  # noqa: E402

FILE_TIME = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2})[_ ](\d{2})[_ ](\d{2})([+-]\d{4})")


def file_export_time(name: str) -> tuple[datetime, timezone]:
    m = FILE_TIME.search(name)
    d, hh, mm, ss, off = m.groups()
    tz = timezone(timedelta(hours=int(off[:3]), minutes=int(off[0] + off[3:])))
    return datetime.fromisoformat(f"{d}T{hh}:{mm}:{ss}").replace(tzinfo=tz), tz


def iso(s: str | None) -> datetime | None:
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%f%z")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=profile_josse.RAW)
    ap.add_argument("--changelog", type=Path, default=Path("data/raw/josse/changelog/changelogs.jsonl"))
    ap.add_argument("--per-issue", type=Path, default=Path("data/raw/josse/derived/timing.csv"))
    ap.add_argument("--summary", type=Path, default=Path("docs/research/study4/gate2/timing_summary.json"))
    a = ap.parse_args(argv)

    hist = {}
    if a.changelog.exists():
        for line in a.changelog.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            hist[r["key"]] = r

    rows, counts = [], collections.defaultdict(collections.Counter)
    for r in profile_josse.read_rows(a.raw / "dataset_replication" / "raw_data"):
        e, t = profile_josse.num(r.get("Original Estimate", "")), profile_josse.num(r.get("Time Spent", ""))
        if not (e and e > 0 and t and t > 0):
            continue
        fam = r["_family"]
        export_t, tz = file_export_time(r["_file"])
        created_local = profile_josse.parse_date(r["Created"])
        created = created_local.replace(tzinfo=tz) if created_local else None
        csv_logs = [d.replace(tzinfo=tz) for d, _ in r["_logs"] if d is not None]
        out = {"key": r["Issue key"], "family": fam, "project": r["Project key"],
               "created": created.isoformat() if created else "", "history": "none",
               "timing_class": "B_unverified", "est_at_cutoff_s": "", "est_changed_before_export": "",
               "est_set": "", "first_work": "", "first_work_within_1h_of_creation": ""}
        c = counts[fam]
        c["issues"] += 1
        h = hist.get(r["Issue key"])
        work = list(csv_logs)
        if h is None:
            out["history"] = "not_requested" if fam == "Spring" else "missing"
        elif h["status"] != 200:
            out["history"] = f"http_{h['status']}"
        elif h.get("histories_total") != h.get("histories_returned"):
            out["history"] = "truncated"
        else:
            out["history"] = "ok"
            if h.get("returned_key") and h["returned_key"] != r["Issue key"]:
                c["moved_key"] += 1
            work += [iso(ev["t"]) for ev in h["events"]
                     if ev["kind"] in ("worklog", "time_spent") and iso(ev["t"]) <= export_t]
        c[f"history_{out['history']}"] += 1

        first_work = min(work) if work else None
        if first_work:
            out["first_work"] = first_work.isoformat()
            if created:
                out["first_work_within_1h_of_creation"] = int(first_work - created <= timedelta(hours=1))

        if out["history"] == "ok":
            ev = sorted((x for x in h["estimate_events"] if iso(x["t"]) <= export_t), key=lambda x: x["t"])
            created_api = iso(h.get("created")) or created  # seconds precision; CSV has minutes
            if not ev:
                est_set, est_val, changed = created_api, e, False
                c["estimate_at_creation_unchanged"] += 1
            elif ev[0]["from"] not in (None, "", "0"):
                est_set, est_val, changed = created_api, float(ev[0]["from"]), True
                c["estimate_at_creation_then_changed"] += 1
            else:
                first_set = next((x for x in ev if x["to"] not in (None, "", "0")), None)
                est_set = iso(first_set["t"]) if first_set else None
                est_val = float(first_set["to"]) if first_set else None
                changed = sum(1 for x in ev if x["to"] not in (None, "", "0")) > 1
                c["estimate_set_after_creation"] += 1
            out["est_set"] = est_set.isoformat() if est_set else ""
            out["est_at_cutoff_s"] = est_val if est_val is not None else ""
            out["est_changed_before_export"] = int(changed)
            if est_set is None or first_work is None:
                out["timing_class"] = "B_no_work_time" if first_work is None else "B_unverified"
            else:
                later_change = any(iso(x["t"]) >= first_work for x in ev
                                   if x["to"] not in (None, "", "0") and iso(x["t"]) > est_set)
                if est_set < first_work and not later_change:
                    out["timing_class"] = "A_verified"
                elif est_set >= first_work:
                    out["timing_class"] = "C_set_after_work_began"
                else:
                    out["timing_class"] = "C_changed_after_work_began"
            c["estimate_at_cutoff_differs_from_export"] += int(est_val is not None and abs(est_val - e) >= 1)
        c[f"class_{out['timing_class']}"] += 1
        if out["timing_class"] == "A_verified" and out["first_work_within_1h_of_creation"] == 1:
            c["class_A_first_work_within_1h"] += 1
        if out["timing_class"] == "A_verified" and created:
            c[f"class_A_year_{created.year}"] += 1
        rows.append(out)

    a.per_issue.parent.mkdir(parents=True, exist_ok=True)
    with open(a.per_issue, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary = {fam: dict(sorted(c.items())) for fam, c in counts.items()}
    summary["class_A_projects"] = len({r["project"] for r in rows if r["timing_class"] == "A_verified"})
    a.summary.parent.mkdir(parents=True, exist_ok=True)
    a.summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def iso_any(s: str) -> datetime:
    """Parse an ISO time written by this script (datetime.isoformat) or by Jira."""
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return iso(s)
