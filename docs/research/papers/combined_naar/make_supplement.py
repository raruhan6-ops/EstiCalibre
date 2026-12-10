"""Supplementary tables for the combined manuscript, built from the run outputs (aggregates only).

S1: Study 1 point accuracy by panel, model and target scale (median over the ten holdout seeds).
S2: Study 1 interval performance by panel, model, scale, method and level (median over seeds).
S3: Provenance of every run reported in the paper: data, protocol and configuration hashes,
    code commit and software versions.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
EXP = ROOT / "outputs" / "experiments"
OUT = Path(__file__).parent / "supplement"
OUT.mkdir(exist_ok=True)

STUDY1 = sorted(p for p in EXP.iterdir() if p.is_dir() and "_retrospective-" in p.name)
STUDY1_TRAINING = sorted(EXP.glob("china_training_availability-*"))
TASK_RUNS = [
    EXP / "study2/study2-sip-v1-full-20261206T143857594695Z",
    EXP / "study3/study3-cesaw-v1-full-20261208T223401578949Z",
    EXP / "study4/study4-josse-v1-full-20261209T095506989931Z",
]

point = pd.concat(pd.read_csv(r / "point_metrics.csv") for r in STUDY1)
s1 = (point.groupby(["dataset", "panel_id", "unit", "model", "target_transform"])
      .agg(seeds=("outer_seed", "nunique"), test_n=("n", "median"), median_mae=("mae", "median"),
           mean_mae=("mae", "mean"), median_mdae=("mdae", "median"), median_rmse=("rmse", "median"))
      .reset_index())
s1.to_csv(OUT / "S1_study1_point_accuracy_by_panel.csv", index=False, float_format="%.6g")

intervals = pd.concat(pd.read_csv(r / "interval_metrics.csv") for r in STUDY1)
s2 = (intervals.groupby(["dataset", "panel_id", "unit", "model", "target_transform", "method", "nominal_coverage"])
      .agg(seeds=("outer_seed", "nunique"), median_picp=("picp", "median"), min_picp=("picp", "min"),
           max_picp=("picp", "max"), median_mpiw=("mpiw", "median"), median_nmiw=("nmiw", "median"),
           median_interval_score=("interval_score", "median"))
      .reset_index())
s2.to_csv(OUT / "S2_study1_intervals_by_panel.csv", index=False, float_format="%.6g")


def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flat(v, key + "."))
        elif not isinstance(v, list):
            out[key] = v
    return out


rows = []
for run in STUDY1 + STUDY1_TRAINING + TASK_RUNS:
    m = flat(json.loads((run / "run_manifest.json").read_text(encoding="utf-8")))
    keep = {k: v for k, v in m.items()
            if any(t in k.lower() for t in ("sha256", "commit", "version", "protocol", "run_id", "created", "dirty"))
            and "path" not in k.lower()}
    rows.append({"run_folder": run.name, **keep})
prov = (pd.DataFrame(rows).melt(id_vars="run_folder", var_name="field", value_name="value")
        .dropna(subset=["value"]).sort_values(["run_folder", "field"]))
prov.to_csv(OUT / "S3_run_provenance.csv", index=False)
print(len(s1), len(s2), prov.shape)
