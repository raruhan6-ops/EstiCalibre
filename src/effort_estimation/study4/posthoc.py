"""Gate 6 post-hoc descriptive analysis of the completed Study 4 (JOSSE) full run.

Not prespecified by the protocol. Nothing here refits a model or changes a locked result:
it only re-summarises the full run's primary predictions and auxiliary outputs. Every
table written is an aggregate; cells with fewer than ``min_cell`` issues are suppressed
(S4-D8: aggregates only, no per-issue rows).

Differences from Study 3's ``posthoc``:
- six conditions (A, A*, A_med, A_gate, B, C);
- paired differences (cluster bootstrap, project x test-year clusters resampled within
  year): AE_A* - AE_C, AE_A - AE_C, AE_A* - AE_A_med and AE_A - AE_A_gate;
- groupings add family, issue type (at the cutoff), sub-task and "first work within an hour
  of creation", joined from the hash-verified issue frame by issue ID;
- A_med coefficients and A_gate choices per origin; training size over all 12 origins.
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

from ..study2.posthoc import ESTIMATE_EDGES, ESTIMATE_LABELS, POSTHOC_LABEL, _point_row, calibration_by_bin, coverage_by_group
from ..study3.inference import cluster_bootstrap_mean
from .josse_data import ROW_ID, load_josse_issues
from .runner import CONDITION_ORDER

PAIRED = (("A_star_minus_C", "A_star", "C"), ("A_minus_C", "A", "C"),
          ("A_star_minus_A_med", "A_star", "A_med"), ("A_minus_A_gate", "A", "A_gate"))   # positive favours the second


def add_groups(predictions: pd.DataFrame, issues: pd.DataFrame | None = None) -> pd.DataFrame:
    frame = predictions.copy()
    frame["estimate_bin"] = pd.cut(frame["pred_A"], ESTIMATE_EDGES, labels=ESTIMATE_LABELS, right=True)
    frame["project_seen"] = np.where(frame["seen_project"].astype(bool), "seen", "unseen")
    frame["logged_at_creation"] = np.where(frame["FirstWorkWithin1h"].astype(bool), "first work within 1 h", "later")
    frame["cluster"] = frame["ProjectCode"].astype(str) + "|" + frame["stratum"].astype(str)
    if issues is not None:
        joined = issues.reindex(frame[ROW_ID].to_numpy())
        if joined["IssueKey"].isna().any() or not np.array_equal(joined["IssueKey"].to_numpy(), frame["IssueKey"].to_numpy()):
            raise ValueError("Prediction rows do not match the JOSSE issue frame")
        frame["IssueType"] = joined["IssueType"].astype(str).to_numpy()
        frame["Priority"] = joined["Priority"].astype(str).to_numpy()
        frame["subtask"] = np.where(joined["IsSubtask"].to_numpy() == 1, "sub-task", "not a sub-task")
    return frame


def error_by_group(frame: pd.DataFrame, group: str | None, *, min_cell: int, n_resamples: int, seed: int,
                   confidence: float = 0.95) -> pd.DataFrame:
    rows = []
    groups = [("all", frame)] if group is None else list(frame.groupby(group, observed=True, sort=True))
    for value, part in groups:
        n = len(part)
        base = {"group_by": group or "all", "group": str(value), "n": n, "n_clusters": int(part["cluster"].nunique())}
        if n < min_cell:
            rows.append({**base, "condition": "", "suppressed": True})
            continue
        actual = part["actual"].to_numpy(float)
        for condition in CONDITION_ORDER:
            rows.append({**base, "condition": condition, "suppressed": False,
                         **_point_row(actual, part[f"pred_{condition}"].to_numpy(float))})
        for name, reference, challenger in PAIRED:
            d = np.abs(actual - part[f"pred_{reference}"].to_numpy(float)) - np.abs(actual - part[f"pred_{challenger}"].to_numpy(float))
            boot = cluster_bootstrap_mean(d, part["cluster"].to_numpy(), part["stratum"].to_numpy(),
                                          n_resamples=n_resamples, seed=seed, confidence=confidence)
            rows.append({**base, "condition": name, "suppressed": False, "mae": boot["estimate"],
                         "ci_low": boot["ci_low"], "ci_high": boot["ci_high"]})
    return pd.DataFrame(rows)


def origin_models(model_selection: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for entry in model_selection:
        if entry.get("analysis") != "primary":
            continue
        a_star, a_med, gate = entry["a_star_coefficients"], entry["a_med_coefficients"], entry["a_gate"]
        rows.append({"test_year": entry["stratum"], "fit_count": entry["fit_count"],
                     "a_star_intercept_log": a_star["intercept"], "a_star_slope_log": a_star["slope"],
                     "a_med_intercept_log": a_med["intercept"], "a_med_slope_log": a_med["slope"],
                     "a_gate_choice": gate["choice"], **{f"a_gate_validation_mae_{k}": v for k, v in gate["validation_mae"].items()},
                     "selected_B": entry["selected"]["B"]["model"], "selected_C": entry["selected"]["C"]["model"]})
    return pd.DataFrame(rows).sort_values("test_year")


def training_size_summary(points: pd.DataFrame, primary: pd.DataFrame) -> pd.DataFrame:
    pooled = points[points["group"].str.endswith("|pooled")]
    rows = []
    for (fraction, condition), part in pooled.groupby(["fit_fraction", "condition"]):
        rows.append({"fit_fraction": float(fraction), "condition": condition, "n_seeds": len(part),
                     "mae_mean": float(part["mae"].mean()), "mae_min": float(part["mae"].min()), "mae_max": float(part["mae"].max())})
    actual = primary["actual"].to_numpy(float)
    for condition in CONDITION_ORDER:
        mae = float(np.mean(np.abs(actual - primary[f"pred_{condition}"].to_numpy(float))))
        rows.append({"fit_fraction": 1.0, "condition": condition, "n_seeds": 1, "mae_mean": mae, "mae_min": mae, "mae_max": mae})
    return pd.DataFrame(rows).sort_values(["condition", "fit_fraction"], ascending=[True, False])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_figures(errors, coverage, calibration, importance, out_dir: Path) -> list[str]:
    from ..study2 import posthoc_figures as figs

    bins = [str(x) for x in calibration["estimate_bin"] if x != "all"]
    years = sorted(str(x) for x in errors.loc[errors["group_by"] == "stratum", "group"].unique())
    families = sorted(str(x) for x in errors.loc[errors["group_by"] == "Family", "group"].unique())
    return [
        figs.fig_error_by_bin(errors, out_dir, bins),
        figs._coverage_fig(coverage, out_dir, "estimate_bin", bins, "Estimated hours", "fig2_coverage_by_estimate_bin.png", "By estimate size"),
        figs._coverage_fig(coverage, out_dir, "stratum", years, "Test year", "fig3_coverage_by_year.png", "By test year"),
        figs._coverage_fig(coverage, out_dir, "Family", families, "Repository family", "fig6_coverage_by_family.png", "By family"),
        figs.fig_calibration(calibration, out_dir),
        figs.fig_importance(importance, out_dir),
    ]


def figures_from_tables(out_dir: str | Path) -> list[str]:
    """Draw the figures from written tables (matplotlib is not in the run environment)."""
    out_dir = Path(out_dir)
    read = lambda name: pd.read_csv(out_dir / name)  # noqa: E731
    calibration = read("calibration_by_estimate_bin.csv")
    calibration["suppressed"] = calibration["suppressed"].astype(bool)
    written = make_figures(read("error_by_group.csv"), read("coverage_by_group.csv"), calibration,
                           read("importance_summary.csv"), out_dir)
    manifest_path = out_dir / "posthoc_manifest.json"
    record = json.loads(manifest_path.read_text(encoding="utf-8"))
    record["outputs_sha256"].update({name: _sha256(out_dir / name) for name in written})
    record["figures_python"] = platform.python_version()
    manifest_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return written


def run_posthoc(full_run_dir: str | Path, out_dir: str | Path, *, config: dict[str, Any], issues: pd.DataFrame | None = None,
                min_cell: int = 30, figures: bool = True) -> dict[str, Any]:
    full_run_dir, out_dir = Path(full_run_dir), Path(out_dir)
    manifest = json.loads((full_run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("mode") != "full" or not manifest.get("integrity_passed"):
        raise ValueError("Post-hoc analysis needs a completed full run whose integrity checks passed")
    frame = add_groups(pd.read_csv(full_run_dir / "predictions.csv"), issues)
    inf = config["inference"]
    n_resamples, seed = int(inf["bootstrap_resamples"]), int(inf["bootstrap_seed"])

    out_dir.mkdir(parents=True, exist_ok=True)
    groupings: list[str | None] = [None, "stratum", "estimate_bin", "project_seen", "Family", "logged_at_creation"]
    if issues is not None:
        groupings += ["IssueType", "Priority", "subtask"]
    errors = pd.concat([error_by_group(frame, g, min_cell=min_cell, n_resamples=n_resamples, seed=seed) for g in groupings])
    coverage = pd.concat([coverage_by_group(frame, g, min_cell=min_cell) for g in groupings])
    calibration = calibration_by_bin(frame, min_cell=min_cell)
    models = origin_models(json.loads((full_run_dir / "model_selection.json").read_text(encoding="utf-8")))
    importance = pd.read_csv(full_run_dir / "permutation_importance.csv")
    importance_summary = (importance.groupby(["condition", "feature"], as_index=False)["importance_mean"]
                          .agg(mean_over_years="mean", min_over_years="min", max_over_years="max"))
    tables = {
        "error_by_group.csv": errors,
        "coverage_by_group.csv": coverage,
        "calibration_by_estimate_bin.csv": calibration,
        "origin_models.csv": models,
        "importance_summary.csv": importance_summary,
    }
    ts_path = full_run_dir / "training_size_point_metrics.csv"
    if ts_path.exists():
        tables["training_size_summary.csv"] = training_size_summary(pd.read_csv(ts_path), frame)
    written = []
    for name, table in tables.items():
        table.to_csv(out_dir / name, index=False, float_format="%.6g", lineterminator="\n")
        written.append(name)
    if figures:
        written += make_figures(errors, coverage, calibration, importance_summary, out_dir)

    record = {
        "label": POSTHOC_LABEL, "full_run_id": manifest["run_id"], "full_run_fingerprint": manifest["fingerprint"],
        "min_cell": min_cell,
        "bootstrap": {"n_resamples": n_resamples, "seed": seed, "clusters": "project x test year", "strata": "test year"},
        "estimate_bins_hours": [str(x) for x in ESTIMATE_LABELS], "attribution": manifest["attribution"],
        "python": platform.python_version(), "packages": {"numpy": np.__version__, "pandas": pd.__version__},
        "outputs_sha256": {name: _sha256(out_dir / name) for name in written},
    }
    (out_dir / "posthoc_manifest.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="configs/study4/josse_v1.yaml")
    parser.add_argument("--full-run")
    parser.add_argument("--out", required=True)
    parser.add_argument("--min-cell", type=int, default=30)
    parser.add_argument("--no-figures", action="store_true")
    parser.add_argument("--figures-only", action="store_true", help="Draw figures from tables already in --out")
    args = parser.parse_args(argv)
    if args.figures_only:
        print(json.dumps({"written": figures_from_tables(args.out)}, indent=2))
        return
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    population, _ = load_josse_issues(config["data"], Path("."), verify_hashes=True)
    record = run_posthoc(args.full_run, args.out, config=config, issues=population.issues, min_cell=args.min_cell,
                         figures=not args.no_figures)
    print(json.dumps({"written": sorted(record["outputs_sha256"])}, indent=2))


if __name__ == "__main__":
    main()
