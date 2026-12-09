"""Gate 2 field and timing audit of JOSSE (Study 4). No outcome statistics.

Inputs: the raw CSV export (structural fields, Resolved date), the retrieved change
histories, and data/raw/josse/derived/timing.csv from timing_josse.py.

Reports, without reading Time Spent except to apply the eligibility rule (> 0):
  1. Class A (timing-verified) against the other estimated issues: family, cutoff
     year, estimate size, issue type, priority, sub-task share, project size, and
     non-completion resolutions. Within-family comparisons separate the family mix.
  2. Edits to structural fields after the cutoff (from change-history event times).
  3. Field completeness at export for candidate predictors.
  4. Annual rolling-origin set sizes (fit / calibration / test) for Class A and
     for all estimated issues, under the Study 3 rules adapted to the cutoff time.
Output: docs/research/study4/gate2/audit.json
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_josse  # noqa: E402
import timing_josse  # noqa: E402

NONCOMPLETION = {"won't fix", "cannot reproduce", "out of date", "rejected", "won't do", "duplicate",
                 "incomplete", "invalid", "not a problem", "abandoned", "won't do", "obsolete", "deferred",
                 "unresolved", "later", "workaround"}
CANDIDATES = ["Issue Type", "Priority", "Component/s", "Labels", "Affects Version/s", "Fix Version/s",
              "Due Date", "Parent id", "Sprint", "Custom field (Story Points)", "Environment"]


def q(v, ps=(0.1, 0.25, 0.5, 0.75, 0.9)):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    return {f"p{int(p * 100)}": round(v[min(len(v) - 1, int(round(p * (len(v) - 1))))], 3) for p in ps} | {"n": len(v)}


def share(rows, pred):
    return round(sum(1 for r in rows if pred(r)) / len(rows), 3) if rows else None


def multi_counts(raw_dir: Path) -> dict[str, dict[str, int]]:
    """Number of non-empty values per issue for repeated candidate columns."""
    out = {}
    for f in sorted(raw_dir.glob("*.csv")):
        with open(f, encoding="utf8", newline="") as fh:
            r = csv.reader(l.replace("\0", "") for l in fh)
            h = next(r)
            idx = {c: [i for i, x in enumerate(h) if x == c] for c in CANDIDATES}
            k = h.index("Issue key")
            for row in r:
                out[row[k]] = {c: sum(1 for i in ii if i < len(row) and row[i].strip()) for c, ii in idx.items()}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=profile_josse.RAW)
    ap.add_argument("--timing", type=Path, default=Path("data/raw/josse/derived/timing.csv"))
    ap.add_argument("--changelog", type=Path, default=Path("data/raw/josse/changelog/changelogs.jsonl"))
    ap.add_argument("--out", type=Path, default=Path("docs/research/study4/gate2/audit.json"))
    a = ap.parse_args(argv)

    raw_dir = a.raw / "dataset_replication" / "raw_data"
    timing = {r["key"]: r for r in csv.DictReader(open(a.timing, encoding="utf-8"))}
    hist = {json.loads(l)["key"]: json.loads(l) for l in open(a.changelog, encoding="utf-8")}
    counts = multi_counts(raw_dir)

    rows = []
    for r in profile_josse.read_rows(raw_dir):
        t = timing.get(r["Issue key"])
        if t is None:
            continue
        _, tz = timing_josse.file_export_time(r["_file"])
        res = profile_josse.parse_date(r.get("Resolved", ""))
        cutoff = datetime.fromisoformat(t["est_set"]) if t["est_set"] else None
        created = datetime.fromisoformat(t["created"]) if t["created"] else None
        est = float(t["est_at_cutoff_s"]) if t["est_at_cutoff_s"] else profile_josse.num(r["Original Estimate"])
        rows.append({
            "key": r["Issue key"], "family": r["_family"], "project": r["Project key"],
            "cls": t["timing_class"], "A": t["timing_class"] == "A_verified",
            "created": created, "cutoff": cutoff, "order_time": cutoff or created,
            "resolved": res.replace(tzinfo=tz) if res else None,
            "est_h": est / 3600 if est else None,
            "type": r["Issue Type"], "priority": r["Priority"], "subtask": bool(r.get("Parent id", "").strip()),
            "noncompletion": r.get("Resolution", "").strip().lower() in NONCOMPLETION,
            "first_work_1h": t["first_work_within_1h_of_creation"] == "1",
            "counts": counts.get(r["Issue key"], {}),
        })
    proj_size = collections.Counter(r["project"] for r in rows)
    out: dict = {"n_estimated": len(rows)}

    # 1. Class A versus the rest
    def describe(rs):
        return {
            "n": len(rs), "projects": len({r["project"] for r in rs}),
            "family": dict(collections.Counter(r["family"] for r in rs)),
            "order_year": dict(sorted(collections.Counter(r["order_time"].year for r in rs if r["order_time"]).items())),
            "estimate_hours": q([r["est_h"] for r in rs]),
            "type_top": dict(collections.Counter(r["type"] for r in rs).most_common(6)),
            "priority_top": dict(collections.Counter(r["priority"] for r in rs).most_common(5)),
            "subtask_share": share(rs, lambda r: r["subtask"]),
            "noncompletion_share": share(rs, lambda r: r["noncompletion"]),
            "project_size_of_issue": q([proj_size[r["project"]] for r in rs]),
        }
    groups = {"A_verified": [r for r in rows if r["A"]], "not_A": [r for r in rows if not r["A"]]}
    for fam in ("Apache", "JBoss"):
        groups[f"A_verified_{fam}"] = [r for r in groups["A_verified"] if r["family"] == fam]
        groups[f"not_A_{fam}"] = [r for r in groups["not_A"] if r["family"] == fam]
    out["comparison"] = {k: describe(v) for k, v in groups.items()}

    # 2. structural edits after the cutoff (Class A only)
    A = groups["A_verified"]
    edits = collections.Counter()
    for r in A:
        h = hist[r["key"]]
        export_t = None
        kinds = set()
        for ev in h.get("events", []):
            t = timing_josse.iso(ev["t"])
            if ev["kind"] in ("type", "priority", "component", "summary", "description") and t > r["cutoff"]:
                kinds.add(ev["kind"])
        for k in kinds:
            edits[k] += 1
        edits["any_structural"] += bool(kinds & {"type", "priority", "component"})
    out["classA_edits_after_cutoff_share"] = {k: round(v / len(A), 3) for k, v in sorted(edits.items())}
    out["classA_first_work_within_1h_share"] = share(A, lambda r: r["first_work_1h"])

    # 3. completeness at export (Class A)
    out["classA_field_nonempty_share"] = {c: share(A, lambda r, c=c: r["counts"].get(c, 0) > 0) for c in CANDIDATES}

    # 4. annual rolling origins: test year Y, calibration year Y-1, fit = earlier
    def sets(rs, Y):
        o = datetime(Y, 1, 1, tzinfo=timezone.utc)
        p = datetime(Y - 1, 1, 1, tzinfo=timezone.utc)
        e = datetime(Y + 1, 1, 1, tzinfo=timezone.utc)
        done = [r for r in rs if r["resolved"] and r["resolved"] < o and r["order_time"]]
        fit = [r for r in done if r["order_time"] < p]
        cal = [r for r in done if p <= r["order_time"] < o]
        test = [r for r in rs if r["order_time"] and o <= r["order_time"] < e]
        fit_proj = {r["project"] for r in fit} | {r["project"] for r in cal}
        return {"fit": len(fit), "cal": len(cal), "test": len(test),
                "test_projects": len({r["project"] for r in test}),
                "test_unseen_project_share": share(test, lambda r: r["project"] not in fit_proj)}
    out["origins_classA"] = {Y: sets(A, Y) for Y in range(2007, 2020)}
    out["origins_all_estimated"] = {Y: sets(rows, Y) for Y in range(2007, 2020)}
    out["test_resolved_after_export_or_missing"] = sum(1 for r in A if r["resolved"] is None)

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=2, default=str) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
