"""Post hoc checks requested in review of the combined manuscript (2026-12-10).

Not prespecified. Reads the locked full-run outputs of Studies 2-4 and writes aggregates only:
  1. A* calibration intercepts, slopes and crossover estimates by origin.
  2. Primary and A-vs-C contrasts with a whole-project cluster bootstrap (projects resampled
     across all periods), as a check on project x period clustering.
  3. Primary contrast and MAE on test units from projects seen vs unseen in fitting.
  4. Permutation-importance ranks of project and person identifiers in condition C.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RUNS = {
    "SiP": ROOT / "outputs/experiments/study2/study2-sip-v1-full-20261206T143857594695Z",
    "CESAW": ROOT / "outputs/experiments/study3/study3-cesaw-v1-full-20261208T223401578949Z",
    "JOSSE P": ROOT / "outputs/experiments/study4/study4-josse-v1-full-20261209T095506989931Z",
}
OUT = Path(__file__).parent / "posthoc_review"
OUT.mkdir(exist_ok=True)
N_BOOT, SEED = 10_000, 20261210


def project_bootstrap(d, projects, rng):
    """Percentile CI for mean(d), resampling whole projects with replacement (ratio of sums)."""
    df = pd.DataFrame({"d": d, "p": projects}).groupby("p")["d"].agg(["sum", "count"])
    s, n = df["sum"].to_numpy(), df["count"].to_numpy()
    idx = rng.integers(0, len(s), size=(N_BOOT, len(s)))
    means = s[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(d.mean()), float(lo), float(hi), len(s)


cal_rows, boot_rows, seen_rows, imp_rows = [], [], [], []
for study, run in RUNS.items():
    sel = json.loads((run / "model_selection.json").read_text())
    for r in sel:
        if r.get("analysis") != "primary" or "a_star_coefficients" not in r:
            continue
        a, b = r["a_star_coefficients"]["intercept"], r["a_star_coefficients"]["slope"]
        cal_rows.append({"study": study, "origin": r["stratum"], "intercept": a, "slope": b,
                         "crossover_hours": float(np.exp(a / (1 - b))) if b != 1 else np.nan})

    p = pd.read_csv(run / "predictions.csv", low_memory=False)
    p = p[p["analysis"] == "primary"]
    ae = {c: (p["actual"] - p[f"pred_{c}"]).abs().to_numpy() for c in ("A", "A_star", "B", "C")}
    rng = np.random.default_rng(SEED)
    for name, ref in (("A* - C (primary)", "A_star"), ("A - C", "A")):
        est, lo, hi, k = project_bootstrap(ae[ref] - ae["C"], p["ProjectCode"].astype(str).to_numpy(), rng)
        boot_rows.append({"study": study, "contrast": name, "estimate_h": est, "ci_low": lo, "ci_high": hi,
                          "n_units": len(p), "n_projects": k, "method": "whole-project cluster bootstrap"})
    for seen, part in p.groupby("seen_project"):
        sub = {c: (part["actual"] - part[f"pred_{c}"]).abs().to_numpy() for c in ("A", "A_star", "B", "C")}
        est, lo, hi, k = project_bootstrap(sub["A_star"] - sub["C"], part["ProjectCode"].astype(str).to_numpy(), rng)
        seen_rows.append({"study": study, "test_project_seen_in_fitting": bool(seen), "n_units": len(part),
                          "n_projects": k, **{f"MAE_{c}": float(v.mean()) for c, v in sub.items()},
                          "A*_minus_C": est, "ci_low": lo, "ci_high": hi})

    imp = pd.read_csv(run / "permutation_importance.csv")
    imp_rows.append(imp.assign(study=study))

cal = pd.DataFrame(cal_rows)
cal_summary = cal.groupby("study").agg(origins=("origin", "count"), intercept_min=("intercept", "min"),
                                       intercept_max=("intercept", "max"), slope_min=("slope", "min"),
                                       slope_max=("slope", "max"), crossover_min_h=("crossover_hours", "min"),
                                       crossover_max_h=("crossover_hours", "max"))
cal.to_csv(OUT / "a_star_coefficients_by_origin.csv", index=False)
cal_summary.to_csv(OUT / "a_star_coefficients_summary.csv")
pd.DataFrame(boot_rows).to_csv(OUT / "project_cluster_bootstrap.csv", index=False)
pd.DataFrame(seen_rows).to_csv(OUT / "seen_vs_unseen_projects.csv", index=False)
imp_all = pd.concat(imp_rows, ignore_index=True)
imp_c = imp_all[imp_all["condition"] == "C"].groupby(["study", "feature"]).agg(
    mean_mae_increase_h=("importance_mean", "mean"), baseline_mae_h=("baseline_mae", "mean")).reset_index()
imp_c["pct_of_baseline_mae"] = 100 * imp_c["mean_mae_increase_h"] / imp_c["baseline_mae_h"]
imp_c.sort_values(["study", "mean_mae_increase_h"], ascending=[True, False]).to_csv(
    OUT / "condition_c_permutation_importance_summary.csv", index=False)

pd.set_option("display.width", 250)
print(cal_summary.round(4).to_string())
print(pd.DataFrame(boot_rows).round(4).to_string())
print(pd.DataFrame(seen_rows).round(3).to_string())
print(imp_c.round(4).to_string())
