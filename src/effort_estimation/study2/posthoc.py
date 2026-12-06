"""Gate 6 post-hoc descriptive analysis of a completed Study 2 full run.

Not prespecified by the protocol. Nothing here refits a model or changes a locked
result: it only re-summarises the full run's primary predictions. Every table written
is an aggregate; cells with fewer than ``min_cell`` tasks are suppressed, so no
per-task SiP value is reproduced (CC BY-NC-ND 4.0).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from .inference import stratified_bootstrap_mean
from .sip_data import load_sip_tasks

CONDITIONS = ("A", "A_star", "B", "C")
ESTIMATE_EDGES = (0.0, 1.0, 2.0, 4.0, 8.0, 16.0, np.inf)
ESTIMATE_LABELS = ("<=1 h", "1-2 h", "2-4 h", "4-8 h", "8-16 h", ">16 h")
INTERVAL_METHODS = ("split_conformal_log", "cqr_log")
LEVELS = (80, 90)
POSTHOC_LABEL = "post-hoc descriptive (not prespecified)"


def add_groups(predictions: pd.DataFrame, tasks: pd.DataFrame | None = None) -> pd.DataFrame:
    """Add the grouping columns used here. Bins use the developer estimate, known at prediction time."""
    frame = predictions.copy()
    frame["estimate_bin"] = pd.cut(frame["pred_A"], ESTIMATE_EDGES, labels=ESTIMATE_LABELS, right=True)
    frame["project_seen"] = np.where(frame["seen_project"].astype(bool), "seen", "unseen")
    if tasks is not None:
        joined = tasks.reindex(frame["TaskNumber"].to_numpy())
        frame["Category"] = joined["Category"].astype(str).to_numpy()
        frame["SubCategory"] = joined["SubCategory"].astype(str).to_numpy()
    return frame


def _point_row(actual: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    ae = np.abs(actual - pred)
    ratio = np.maximum(actual / pred, pred / actual)
    top = max(1, int(np.ceil(0.05 * len(ae))))
    return {
        "mae": float(ae.mean()),
        "mdae": float(np.median(ae)),
        "p90_ae": float(np.quantile(ae, 0.9)),
        "mean_abs_log_error": float(np.mean(np.abs(np.log(actual) - np.log(pred)))),
        "share_off_by_more_than_2x": float(np.mean(ratio > 2)),
        "share_off_by_more_than_5x": float(np.mean(ratio > 5)),
        "share_underestimated": float(np.mean(actual > pred)),
        "top5pct_share_of_total_ae": float(np.sort(ae)[::-1][:top].sum() / ae.sum()) if ae.sum() > 0 else 0.0,
    }


def error_by_group(
    frame: pd.DataFrame,
    group: str | None,
    *,
    min_cell: int,
    n_resamples: int,
    seed: int,
    confidence: float = 0.95,
) -> pd.DataFrame:
    """Point-error summaries per group and condition, plus the A* - C paired difference with a year-stratified bootstrap CI."""
    rows = []
    groups = [("all", frame)] if group is None else list(frame.groupby(group, observed=True, sort=True))
    for value, part in groups:
        n = len(part)
        base = {"group_by": group or "all", "group": str(value), "n": n}
        if n < min_cell:
            rows.append({**base, "condition": "", "suppressed": True})
            continue
        actual = part["actual"].to_numpy(float)
        for condition in CONDITIONS:
            rows.append({**base, "condition": condition, "suppressed": False,
                         **_point_row(actual, part[f"pred_{condition}"].to_numpy(float))})
        d = np.abs(actual - part["pred_A_star"].to_numpy(float)) - np.abs(actual - part["pred_C"].to_numpy(float))
        boot = stratified_bootstrap_mean(d, part["stratum"].to_numpy(), n_resamples=n_resamples, seed=seed, confidence=confidence)
        rows.append({**base, "condition": "A_star_minus_C", "suppressed": False, "mae": boot["estimate"],
                     "ci_low": boot["ci_low"], "ci_high": boot["ci_high"]})
    return pd.DataFrame(rows)


def coverage_by_group(frame: pd.DataFrame, group: str | None, *, min_cell: int) -> pd.DataFrame:
    rows = []
    groups = [("all", frame)] if group is None else list(frame.groupby(group, observed=True, sort=True))
    for value, part in groups:
        n = len(part)
        base = {"group_by": group or "all", "group": str(value), "n": n}
        if n < min_cell:
            rows.append({**base, "suppressed": True})
            continue
        actual = part["actual"].to_numpy(float)
        for column in part.columns:
            if not column.startswith("lower__"):
                continue
            _, condition, method, level = column.split("__")
            if method not in INTERVAL_METHODS:
                continue
            lo = part[column].to_numpy(float)
            hi = part[column.replace("lower__", "upper__")].to_numpy(float)
            width = hi - lo
            rows.append({**base, "suppressed": False, "condition": condition, "method": method,
                         "nominal_coverage": int(level) / 100,
                         "picp": float(np.mean((actual >= lo) & (actual <= hi))),
                         "share_above_upper": float(np.mean(actual > hi)),
                         "share_below_lower": float(np.mean(actual < lo)),
                         "mpiw": float(width.mean()),
                         "median_width_over_estimate": float(np.median(width / part["pred_A"].to_numpy(float)))})
    return pd.DataFrame(rows)


def calibration_by_bin(frame: pd.DataFrame, *, min_cell: int) -> pd.DataFrame:
    """How actual effort relates to the estimate, per estimate bin (ratio actual / estimate)."""
    rows = []
    for value, part in frame.groupby("estimate_bin", observed=True, sort=True):
        if len(part) < min_cell:
            rows.append({"estimate_bin": str(value), "n": len(part), "suppressed": True})
            continue
        ratio = part["actual"].to_numpy(float) / part["pred_A"].to_numpy(float)
        rows.append({
            "estimate_bin": str(value), "n": len(part), "suppressed": False,
            "median_estimate": float(part["pred_A"].median()),
            "share_actual_equals_estimate": float(np.mean(np.isclose(ratio, 1.0))),
            "ratio_q25": float(np.quantile(ratio, 0.25)), "ratio_median": float(np.median(ratio)),
            "ratio_q75": float(np.quantile(ratio, 0.75)),
            "geometric_mean_ratio": float(np.exp(np.mean(np.log(ratio)))),
            "a_star_median_ratio": float(np.median(part["pred_A_star"] / part["pred_A"])),
            "c_median_ratio": float(np.median(part["pred_C"] / part["pred_A"])),
        })
    ratio_all = frame["actual"].to_numpy(float) / frame["pred_A"].to_numpy(float)
    rows.append({"estimate_bin": "all", "n": len(frame), "suppressed": False,
                 "median_estimate": float(frame["pred_A"].median()),
                 "share_actual_equals_estimate": float(np.mean(np.isclose(ratio_all, 1.0))),
                 "ratio_q25": float(np.quantile(ratio_all, 0.25)), "ratio_median": float(np.median(ratio_all)),
                 "ratio_q75": float(np.quantile(ratio_all, 0.75)),
                 "geometric_mean_ratio": float(np.exp(np.mean(np.log(ratio_all)))),
                 "a_star_median_ratio": float(np.median(frame["pred_A_star"] / frame["pred_A"])),
                 "c_median_ratio": float(np.median(frame["pred_C"] / frame["pred_A"]))})
    return pd.DataFrame(rows)


def a_star_coefficients(model_selection: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for entry in model_selection:
        if entry.get("analysis") != "primary":
            continue
        coef = entry["a_star_coefficients"]
        rows.append({"test_year": entry["stratum"], "intercept_log": coef["intercept"], "slope_log": coef["slope"],
                     "selected_B": entry["selected"]["B"]["model"], "selected_C": entry["selected"]["C"]["model"]})
    return pd.DataFrame(rows).sort_values("test_year")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_posthoc(
    full_run_dir: str | Path,
    out_dir: str | Path,
    *,
    config: dict[str, Any],
    tasks: pd.DataFrame | None = None,
    min_cell: int = 30,
    figures: bool = True,
) -> dict[str, Any]:
    full_run_dir, out_dir = Path(full_run_dir), Path(out_dir)
    manifest = json.loads((full_run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("mode") != "full" or not manifest.get("integrity_passed"):
        raise ValueError("Post-hoc analysis needs a completed full run whose integrity checks passed")
    predictions = pd.read_csv(full_run_dir / "predictions.csv")
    frame = add_groups(predictions, tasks)
    inference_cfg = config["inference"]
    n_resamples, seed = int(inference_cfg["bootstrap_resamples"]), int(inference_cfg["bootstrap_seed"])

    out_dir.mkdir(parents=True, exist_ok=True)
    groupings: list[str | None] = [None, "stratum", "estimate_bin", "project_seen"]
    if tasks is not None:
        groupings += ["Category", "SubCategory"]
    errors = pd.concat([error_by_group(frame, g, min_cell=min_cell, n_resamples=n_resamples, seed=seed) for g in groupings])
    coverage = pd.concat([coverage_by_group(frame, g, min_cell=min_cell) for g in groupings])
    calibration = calibration_by_bin(frame, min_cell=min_cell)
    coefficients = a_star_coefficients(json.loads((full_run_dir / "model_selection.json").read_text(encoding="utf-8")))
    importance = pd.read_csv(full_run_dir / "permutation_importance.csv")
    importance_summary = (importance.groupby(["condition", "feature"], as_index=False)["importance_mean"]
                          .agg(mean_over_years="mean", min_over_years="min", max_over_years="max"))

    tables = {
        "error_by_group.csv": errors,
        "coverage_by_group.csv": coverage,
        "calibration_by_estimate_bin.csv": calibration,
        "a_star_coefficients.csv": coefficients,
        "importance_summary.csv": importance_summary,
    }
    written = []
    for name, table in tables.items():
        table.to_csv(out_dir / name, index=False, float_format="%.6g", lineterminator="\n")
        written.append(name)
    if figures:
        from .posthoc_figures import make_figures

        written += make_figures(errors, coverage, calibration, coefficients, importance_summary, out_dir)

    record = {
        "label": POSTHOC_LABEL,
        "full_run_id": manifest["run_id"],
        "full_run_fingerprint": manifest["fingerprint"],
        "min_cell": min_cell,
        "bootstrap": {"n_resamples": n_resamples, "seed": seed, "strata": "test year"},
        "estimate_bins_hours": [str(x) for x in ESTIMATE_LABELS],
        "attribution": manifest["attribution"],
        "python": platform.python_version(),
        "packages": {"numpy": np.__version__, "pandas": pd.__version__},
        "outputs_sha256": {name: _sha256(out_dir / name) for name in written},
    }
    (out_dir / "posthoc_manifest.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="configs/study2/sip_v1.yaml")
    parser.add_argument("--full-run", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--min-cell", type=int, default=30)
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args(argv)
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    data = config["data"]
    tasks, _ = load_sip_tasks(data["task_info"], data["dates"], task_info_sha256=data["task_info_sha256"],
                              dates_sha256=data["dates_sha256"], task_info_encoding=data.get("task_info_encoding", "cp1252"))
    record = run_posthoc(args.full_run, args.out, config=config, tasks=tasks, min_cell=args.min_cell, figures=not args.no_figures)
    print(json.dumps({"written": sorted(record["outputs_sha256"])}, indent=2))


if __name__ == "__main__":
    main()
