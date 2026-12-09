"""Gate 1 profile of JOSSE (Study 4): counts, dates, field structure and timing only.

Reads the raw Jira CSV exports in data/raw/josse/extracted/josse/dataset_replication/raw_data
and the packaged SQLite file. It never compares an estimate with an actual value:
no ratio, difference, error or correlation between Original Estimate and Time Spent
is computed. Personal names, comments and text are never written out.

Output: an aggregate JSON (default docs/research/study4/gate1/profile.json).
Usage: python -I scripts/study4/profile_josse.py [--raw DIR] [--out FILE]
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import sqlite3
import statistics
import sys
from datetime import datetime
from pathlib import Path

csv.field_size_limit(2**31 - 1)
RAW = Path("data/raw/josse/extracted/josse")
WANTED = ["Issue key", "Issue id", "Issue Type", "Status", "Resolution", "Project key", "Priority",
          "Created", "Updated", "Resolved", "Original Estimate", "Remaining Estimate", "Time Spent",
          "Σ Original Estimate", "Σ Time Spent", "Parent id", "Custom field (Story Points)", "Sprint",
          "Component/s"]


def family(name: str) -> str:
    return "Apache" if "ASF" in name else ("JBoss" if "JBoss" in name else "Spring")


def parse_date(s: str) -> datetime | None:
    s = s.strip()
    for fmt in ("%d/%b/%y %I:%M %p", "%d/%b/%y %H:%M"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def num(s: str) -> float | None:
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v


def read_rows(raw_dir: Path):
    for f in sorted(raw_dir.glob("*.csv")):
        with open(f, encoding="utf8", newline="") as fh:
            r = csv.reader(l.replace("\0", "") for l in fh)
            h = next(r)
            pos = {c: h.index(c) for c in WANTED if c in h}
            multi = {c: [i for i, x in enumerate(h) if x == c] for c in ("Log Work", "Comment", "Component/s")}
            for row in r:
                rec = {c: (row[i] if i < len(row) else "") for c, i in pos.items()}
                logs = []
                for i in multi["Log Work"]:
                    v = row[i] if i < len(row) else ""
                    if v:
                        parts = v.split(";")
                        if len(parts) >= 4:
                            logs.append((parse_date(parts[-3]), num(parts[-1])))  # comment may contain ";"
                rec["_logs"] = logs
                rec["_n_components"] = sum(1 for i in multi["Component/s"] if i < len(row) and row[i])
                rec["_family"] = family(f.name)
                rec["_file"] = f.name
                yield rec


def q(values, ps=(0.0, 0.25, 0.5, 0.75, 1.0)):
    v = sorted(values)
    if not v:
        return None
    return {f"p{int(p * 100)}": v[min(len(v) - 1, int(round(p * (len(v) - 1))))] for p in ps}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--out", type=Path, default=Path("docs/research/study4/gate1/profile.json"))
    a = ap.parse_args(argv)

    rows = list(read_rows(a.raw / "dataset_replication" / "raw_data"))
    out: dict = {"n_csv_rows": len(rows)}

    keys = collections.Counter(r.get("Issue key", "") for r in rows)
    out["duplicate_issue_keys"] = {"keys_seen_more_than_once": sum(1 for k, c in keys.items() if c > 1),
                                   "extra_rows": sum(c - 1 for c in keys.values() if c > 1)}
    seen, uniq = set(), []
    for r in rows:  # keep the first occurrence of each key (as the packaged SQLite does via UNIQUE)
        if r["Issue key"] not in seen:
            seen.add(r["Issue key"])
            uniq.append(r)

    def has(r, c):
        v = num(r.get(c, ""))
        return v is not None and v > 0

    fam = collections.defaultdict(collections.Counter)
    for r in uniq:
        f = fam[r["_family"]]
        f["issues"] += 1
        f["time_spent_pos"] += has(r, "Time Spent")
        f["orig_est_pos"] += has(r, "Original Estimate")
        both = has(r, "Time Spent") and has(r, "Original Estimate")
        f["both_pos"] += both
        if both:
            f["both_with_worklog_entries"] += bool(r["_logs"])
            f["both_story_points_present"] += bool(r.get("Custom field (Story Points)", "").strip())
            f["both_is_subtask_or_has_parent"] += bool(r.get("Parent id", "").strip())
            f["both_resolution_set"] += bool(r.get("Resolution", "").strip()) and r["Resolution"].strip().lower() != "unresolved"
            f["both_created_parsed"] += parse_date(r.get("Created", "")) is not None
    out["by_family"] = {k: dict(v) for k, v in fam.items()}

    est = [r for r in uniq if has(r, "Time Spent") and has(r, "Original Estimate")]
    out["estimated"] = {"n": len(est), "projects": len({r["Project key"] for r in est})}

    # project sizes (number of estimated issues per project)
    per_proj = collections.Counter((r["_family"], r["Project key"]) for r in est)
    out["estimated"]["issues_per_project"] = q(list(per_proj.values()))
    out["estimated"]["projects_with_ge_20"] = sum(1 for v in per_proj.values() if v >= 20)
    out["estimated"]["share_in_top10_projects"] = round(sum(v for _, v in per_proj.most_common(10)) / len(est), 3)

    # dates: creation year counts and half-year counts
    years = collections.Counter()
    years_fam = collections.defaultdict(collections.Counter)
    for r in est:
        d = parse_date(r["Created"])
        if d:
            years[d.year] += 1
            years_fam[r["_family"]][d.year] += 1
    out["estimated"]["created_by_year"] = dict(sorted(years.items()))
    out["estimated"]["created_by_year_family"] = {k: dict(sorted(v.items())) for k, v in years_fam.items()}

    # timing: work-log timestamps relative to creation; no change history in the export
    timing = collections.Counter()
    lag_days = []
    for r in est:
        c = parse_date(r["Created"])
        dates = [d for d, _ in r["_logs"] if d is not None]
        if not r["_logs"]:
            timing["no_worklog_entries"] += 1
            continue
        timing["has_worklog_entries"] += 1
        if len(dates) < len(r["_logs"]):
            timing["some_worklog_dates_unparsed"] += 1
        if c and dates:
            first = min(dates)
            if first < c:
                timing["first_worklog_before_created"] += 1
            lag_days.append((first - c).total_seconds() / 86400)
        # export truncation: logged seconds in the export vs Time Spent (both are actual effort, not estimate)
        logged = sum(s for _, s in r["_logs"] if s)
        ts = num(r["Time Spent"])
        timing["worklog_sum_equals_time_spent"] += abs(logged - ts) < 1
        timing["worklog_sum_below_time_spent"] += logged < ts - 1
    out["estimated"]["timing"] = dict(timing)
    out["estimated"]["first_worklog_lag_days_after_created"] = q(lag_days, (0.1, 0.25, 0.5, 0.75, 0.9))
    out["estimated"]["n_worklog_entries_per_issue"] = q([len(r["_logs"]) for r in est])

    # structure of estimate values only (granularity), never compared with the outcome
    out["estimated"]["orig_est_hours_quantiles"] = q([num(r["Original Estimate"]) / 3600 for r in est])
    out["estimated"]["orig_est_whole_hours_share"] = round(
        sum(1 for r in est if num(r["Original Estimate"]) % 3600 == 0) / len(est), 3)
    out["estimated"]["issue_type"] = dict(collections.Counter(r["Issue Type"] for r in est).most_common(8))
    out["estimated"]["priority"] = dict(collections.Counter(r["Priority"] for r in est).most_common(8))
    out["estimated"]["status"] = dict(collections.Counter(r["Status"] for r in est).most_common(8))
    out["estimated"]["resolution"] = dict(collections.Counter(r["Resolution"] for r in est).most_common(8))
    out["estimated"]["components_zero_share"] = round(sum(1 for r in est if r["_n_components"] == 0) / len(est), 3)

    # the packaged SQLite (as distributed)
    con = sqlite3.connect(f"file:{(a.raw / 'JOSSE_18092020.sqlite3').as_posix()}?mode=ro", uri=True)
    n, n_both = con.execute(
        'select count(*), sum(expert_estimated_effort > 0 and actual_effort > 0) from "case"').fetchone()
    out["sqlite"] = {"rows": n, "both_pos": n_both,
                     "keys_in_csv": sum(1 for (k,) in con.execute('select id from "case"') if k in seen)}

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
