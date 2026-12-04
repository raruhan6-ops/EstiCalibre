"""Read-only schema and quality audit for the four effort datasets."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent / "src"))
from effort_estimation.data import load_dataset

DATASETS = {
    "china": ("china", "Effort"),
    "nasa93": ("nasa93", "act_effort"),
    "cocomo81": ("cocomo81", "actual"),
    "desharnais": ("desharnais", "Effort"),
    "kitchenham": ("kitchenham", "Actual.effort"),
}
ALIASES = {"cocomo81": ("cocomo-81", "COCOMO-81", "coc81"), "china": (), "nasa93": (), "desharnais": (), "kitchenham": ()}


def locate(root: Path, stem: str) -> Path | None:
    names = (stem, *ALIASES[stem])
    for name in names:
        for suffix in (".csv", ".arff"):
            p = root / (name + suffix)
            if p.is_file():
                return p
    return None


def read_dataset(path: Path) -> tuple[pd.DataFrame, dict]:
    return load_dataset(path)


def audit(path: Path, target: str) -> tuple[dict, list[dict], list[dict]]:
    df, declared = read_dataset(path)
    cols, risks = [], []
    for name in df.columns:
        s = df[name]
        item = {"dataset_file": path.name, "column": name, "inferred_type": str(s.dtype),
                "declared_type": declared.get(name, ""), "distinct_non_null": int(s.nunique(dropna=True)),
                "missing": int(s.isna().sum()), "missing_pct": float(s.isna().mean() * 100),
                "constant": bool(s.nunique(dropna=True) <= 1)}
        if pd.api.types.is_numeric_dtype(s):
            item.update({"min": _num(s.min()), "mean": _num(s.mean()), "median": _num(s.median()), "max": _num(s.max())})
        cols.append(item)
        low = name.lower()
        role = "target" if name.lower() == target.lower() else "review"
        reason = ""
        if low in {"id", "project", "projectname", "recordnumber", "num", "project_id"}:
            role, reason = "exclude_identifier", "Identifier or project label"
        elif low in {"pdr_afp", "pdr_ufp", "npdr_afp", "npdu_ufp", "n_effort"} and path.stem.lower().startswith("china"):
            role, reason = "exclude_leakage_risk", "Effort-derived or alternative effort measure"
        elif low in {"duration", "length", "yearend"}:
            role, reason = "exclude_ex_ante", "Post-planning/completion field; verify timing"
        elif low == "actual.duration":
            role, reason = "exclude_ex_ante", "Actual duration is post-outcome; not an effort predictor"
        elif low == "adjusted.function.points" and path.stem.lower() == "kitchenham":
            role, reason = "exclude_ex_ante", "Final Function Point count is added at project end"
        elif low in {"actual.start.date", "estimated.completion.date"} and path.stem.lower() == "kitchenham":
            role, reason = "sensitivity_only", "Date/estimate metadata; not a predictor for independent ex-ante effort estimation"
        elif low == "first.estimate" and path.stem.lower() == "kitchenham":
            role, reason = "sensitivity_only", "Direct historical human-estimate comparator; do not use to predict the same effort outcome"
        elif low == "first.estimate.method" and path.stem.lower() == "kitchenham":
            role, reason = "sensitivity_only", "Historical estimate-method metadata; timing and scenario require review"
        elif low == "year":
            role, reason = "sensitivity_only", "Historical time field"
        elif low in {"teamexp", "managerexp"}:
            reason = "Convert documented -1 missing sentinel before modeling"
        if role != "review" or reason:
            risks.append({"dataset_file": path.name, "column": name, "role": role, "reason": reason})
    target_series = df[next((c for c in df.columns if c.lower() == target.lower()), "") ] if any(c.lower() == target.lower() for c in df.columns) else None
    overview = {"file": path.name, "rows": len(df), "columns": len(df.columns), "target_expected": target,
                "target_found": target_series is not None, "target_missing": int(target_series.isna().sum()) if target_series is not None else None,
                "target_min": _num(pd.to_numeric(target_series, errors="coerce").min()) if target_series is not None else None,
                "duplicate_rows": int(df.duplicated().sum()), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    return overview, cols, risks


def _num(x):
    return None if pd.isna(x) else float(x)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=Path("data/raw"))
    ap.add_argument("--out-dir", type=Path, default=Path("outputs/dataset_audit"))
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    overview, profiles, risks, report = [], [], [], {"files": [], "missing_datasets": []}
    for name, (_, target) in DATASETS.items():
        path = locate(args.data_dir, name)
        if path is None:
            report["missing_datasets"].append(name)
            continue
        try:
            ov, cp, rp = audit(path, target)
            overview.append(ov); profiles.extend(cp); risks.extend(rp)
            report["files"].append({"file": path.name, "status": "audited"})
        except Exception as e:
            report["files"].append({"file": path.name, "status": "error", "error": str(e)})
    for filename, rows in (("dataset_overview.csv", overview), ("column_profiles.csv", profiles), ("leakage_and_quality_review.csv", risks)):
        pd.DataFrame(rows).to_csv(args.out_dir / filename, index=False)
    (args.out_dir / "run_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
