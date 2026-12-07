"""Gate 1 profile of CESAW for Study 3: counts and dates only.

Per the approved Gate 0 brief (S3-D8), this script reports structure, missingness,
validity counts and date ranges. It never compares planned with actual effort and
computes no accuracy, ratio, correlation or distribution summary of either field.

Usage: python scripts/study3/profile_cesaw.py [--raw data/raw/cesaw] [--out FILE.json]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

DATE_FMT = "%m/%d/%Y %H:%M"


def _parse_dates(col: pd.Series) -> pd.Series:
    """Parse the dominant m/d/Y H:M format, falling back to ISO for the few others."""
    parsed = pd.to_datetime(col, format=DATE_FMT, errors="coerce")
    rest = parsed.isna() & col.notna()
    parsed[rest] = pd.to_datetime(col[rest], format="ISO8601", errors="coerce")
    return parsed


def profile(raw: Path) -> dict:
    task = pd.read_csv(raw / "CESAW_task_fact.csv", na_values=[r"\N"])  # SQL NULL marker
    time_log = pd.read_csv(raw / "CESAW_time_fact.csv", usecols=["organization", "project_key"])
    summary = pd.read_csv(raw / "CESAW_project_summary.csv")
    size = pd.read_csv(raw / "CESAW_size_facts.csv", usecols=["project_key", "measurement_type_name"])

    out: dict = {"task_rows": len(task), "task_columns": list(task.columns)}
    out["missing_by_column"] = {c: int(task[c].isna().sum()) for c in task.columns}
    out["exact_duplicate_rows"] = int(task.duplicated().sum())

    # Key structure: is a task one row?
    for keys in (["plan_item_key"], ["plan_item_key", "person_key"], ["plan_item_key", "phase_key"],
                 ["plan_item_key", "phase_key", "person_key"]):
        out[f"duplicated_on_{'+'.join(keys)}"] = int(task.duplicated(subset=keys).sum())

    # Validity counts (filter facts only; no comparison of the two fields)
    plan, act = task["task_plan_time_minutes"], task["task_actual_time_minutes"]
    out["plan"] = {"na": int(plan.isna().sum()), "zero": int((plan == 0).sum()),
                   "negative": int((plan < 0).sum()), "positive": int((plan > 0).sum())}
    out["actual"] = {"na": int(act.isna().sum()), "zero": int((act == 0).sum()),
                     "negative": int((act < 0).sum()), "positive": int((act > 0).sum())}

    start = _parse_dates(task["task_actual_start_date"])
    done = _parse_dates(task["task_actual_complete_date"])
    out["start_unparsed_nonmissing"] = int((start.isna() & task["task_actual_start_date"].notna()).sum())
    out["complete_unparsed_nonmissing"] = int((done.isna() & task["task_actual_complete_date"].notna()).sum())
    out["start_na"] = int(start.isna().sum())
    out["complete_na"] = int(done.isna().sum())
    out["start_after_complete"] = int((start > done).sum())
    out["start_range"] = [str(start.min()), str(start.max())]
    out["complete_range"] = [str(done.min()), str(done.max())]

    # Plan items worked by several people (structure only: within-item constancy)
    multi = task[task.duplicated("plan_item_key", keep=False)].groupby("plan_item_key")
    out["multi_person_plan_items"] = {
        "items": int(multi.ngroups),
        "rows": int(multi.size().sum()),
        "max_rows_per_item": int(multi.size().max()),
        "share_items_plan_identical_across_rows": round(float((multi["task_plan_time_minutes"].nunique() == 1).mean()), 3),
        "share_items_actual_identical_across_rows": round(float((multi["task_actual_time_minutes"].nunique() == 1).mean()), 3),
        "share_items_single_phase": round(float((multi["phase_key"].nunique() == 1).mean()), 3),
    }
    out["projects_in_task_fact_not_in_time_fact"] = sorted(
        int(p) for p in set(task["project_key"]) - set(time_log["project_key"]))

    eligible = (plan > 0) & (act > 0) & start.notna() & done.notna() & (start <= done)
    out["candidate_rows_plan_pos_actual_pos_dates_ok"] = int(eligible.sum())

    # Organisation mapping from the time log
    out["time_log_rows_missing_org"] = int(time_log["organization"].isna().sum())
    org_map = time_log.dropna().drop_duplicates().groupby("project_key")["organization"].agg(lambda s: sorted(set(s)))
    out["projects_with_multiple_orgs"] = int((org_map.str.len() > 1).sum())
    org = task["project_key"].map(org_map.str[0])
    out["task_rows_without_org"] = int(org.isna().sum())

    # Project counts across files (35 vs 36 question)
    out["unique_projects"] = {
        "task_fact": int(task["project_key"].nunique()),
        "time_fact": int(time_log["project_key"].nunique()),
        "size_facts": int(size["project_key"].nunique()),
        "project_summary": int(summary["project key"].nunique()),
    }
    out["projects_per_org_task_fact"] = (
        task.assign(org=org).groupby("org")["project_key"].nunique().astype(int).to_dict())

    df = task.assign(org=org, year=start.dt.year)[eligible]
    out["candidate_rows_by_org"] = df.groupby("org").size().astype(int).to_dict()
    out["candidate_rows_by_org_year"] = {
        o: g.groupby("year").size().astype(int).to_dict() for o, g in df.groupby("org")}
    out["start_range_by_org"] = {
        o: [str(g.min()), str(g.max())] for o, g in start[eligible].groupby(df["org"])}
    per_project = df.groupby(["org", "project_key"]).size().sort_values(ascending=False)
    out["candidate_rows_per_project"] = [
        {"org": o, "project_key": int(p), "rows": int(n)} for (o, p), n in per_project.items()]
    out["projects_with_at_least_100_candidate_rows"] = int((per_project >= 100).sum())
    out["largest_project_share"] = round(float(per_project.iloc[0] / per_project.sum()), 3)

    out["distinct"] = {c: int(task[c].nunique()) for c in
                       ["person_key", "team_key", "wbs_element_key", "plan_item_key",
                        "phase_short_name", "process_name"]}
    out["candidate_rows_by_phase_top20"] = df["phase_short_name"].value_counts().head(20).astype(int).to_dict()
    out["candidate_rows_by_process"] = df["process_name"].value_counts().astype(int).to_dict()

    # Project summary: identity and dates only (no effort or size)
    out["project_summary"] = summary[["Org", "project key", "team size", "Start Date", "End Date"]] \
        .astype(str).to_dict(orient="records")
    out["size_measurement_types"] = size["measurement_type_name"].value_counts().astype(int).to_dict()
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", default="data/raw/cesaw", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    result = profile(args.raw)
    text = json.dumps(result, indent=2, default=str)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
