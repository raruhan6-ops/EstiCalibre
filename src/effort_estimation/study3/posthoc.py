"""Gate 6 post-hoc descriptive analysis of the completed Study 3 (CESAW) full run.

Not prespecified by the protocol. Nothing here refits a model or changes a locked
result: it only re-summarises the full run's primary predictions and auxiliary outputs.
Every table written is an aggregate; cells with fewer than ``min_cell`` rows are
suppressed (S3-D6: aggregates only).

Differences from Study 2's ``posthoc``:
- paired differences use the protocol's cluster bootstrap ((project x quarter) clusters
  resampled within quarter), as in the Study 3 primary analysis;
- two paired differences are reported per group: AE_A* - AE_C (the primary contrast) and
  AE_A - AE_C (the key secondary that went against C);
- groupings add organisation, single- versus multi-person items, phase and process
  (joined from the hash-verified CESAW files by row ID), and summaries of the
  training-size runs.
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

from ..study2.posthoc import CONDITIONS, ESTIMATE_EDGES, ESTIMATE_LABELS, POSTHOC_LABEL, _point_row, calibration_by_bin, coverage_by_group
from .cesaw_data import ROW_ID, apply_population, load_cesaw_tasks
from .inference import cluster_bootstrap_mean

PAIRED = (("A_star_minus_C", "A_star"), ("A_minus_C", "A"))   # positive favours C


def add_groups(predictions: pd.DataFrame, tasks: pd.DataFrame | None = None) -> pd.DataFrame:
    """Grouping columns. Plan bins use the recorded plan, which the predictions use as an input."""
    frame = predictions.copy()
    frame["estimate_bin"] = pd.cut(frame["pred_A"], ESTIMATE_EDGES, labels=ESTIMATE_LABELS, right=True)
    frame["project_seen"] = np.where(frame["seen_project"].astype(bool), "seen", "unseen")
    frame["person_count"] = np.where(frame["single_person"].astype(bool), "single-person item", "multi-person item")
    frame["cluster"] = frame["ProjectCode"].astype(str) + "|" + frame["stratum"].astype(str)
    if tasks is not None:
        joined = tasks.reindex(frame[ROW_ID].to_numpy())
        if joined["Phase"].isna().any():
            raise ValueError("Some prediction rows are not in the CESAW population")
        frame["Phase"] = joined["Phase"].astype(str).to_numpy()
        frame["Process"] = joined["Process"].fillna("missing").astype(str).to_numpy()
    return frame


def error_by_group(frame: pd.DataFrame, group: str | None, *, min_cell: int, n_resamples: int, seed: int,
                   confidence: float = 0.95) -> pd.DataFrame:
    """Point-error summaries per group and condition, plus paired differences with cluster-bootstrap CIs."""
    rows = []
    groups = [("all", frame)] if group is None else list(frame.groupby(group, observed=True, sort=True))
    for value, part in groups:
        n = len(part)
        base = {"group_by": group or "all", "group": str(value), "n": n, "n_clusters": int(part["cluster"].nunique())}
        if n < min_cell:
            rows.append({**base, "condition": "", "suppressed": True})
            continue
        actual = part["actual"].to_numpy(float)
        for condition in CONDITIONS:
            rows.append({**base, "condition": condition, "suppressed": False,
                         **_point_row(actual, part[f"pred_{condition}"].to_numpy(float))})
        ae_c = np.abs(actual - part["pred_C"].to_numpy(float))
        for name, reference in PAIRED:
            d = np.abs(actual - part[f"pred_{reference}"].to_numpy(float)) - ae_c
            boot = cluster_bootstrap_mean(d, part["cluster"].to_numpy(), part["stratum"].to_numpy(),
                                          n_resamples=n_resamples, seed=seed, confidence=confidence)
            rows.append({**base, "condition": name, "suppressed": False, "mae": boot["estimate"],
                         "ci_low": boot["ci_low"], "ci_high": boot["ci_high"]})
    return pd.DataFrame(rows)


def a_star_coefficients(model_selection: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for entry in model_selection:
        if entry.get("analysis") != "primary":
            continue
        coef = entry["a_star_coefficients"]
        rows.append({"test_quarter": entry["stratum"], "intercept_log": coef["intercept"], "slope_log": coef["slope"],
                     "fit_count": entry["fit_count"], "selected_B": entry["selected"]["B"]["model"],
                     "selected_C": entry["selected"]["C"]["model"]})
    return pd.DataFrame(rows).sort_values("test_quarter")


def training_size_summary(points: pd.DataFrame, primary_q1: pd.DataFrame) -> pd.DataFrame:
    """Pooled MAE over the Q1 origins per fit fraction: mean and range over subsample seeds.

    ``primary_q1``: primary predictions restricted to Q1 test quarters (the 100% row).
    """
    pooled = points[points["group"].str.endswith("|pooled")]
    rows = []
    for (fraction, condition), part in pooled.groupby(["fit_fraction", "condition"]):
        rows.append({"fit_fraction": float(fraction), "condition": condition, "n_seeds": len(part),
                     "mae_mean": float(part["mae"].mean()), "mae_min": float(part["mae"].min()),
                     "mae_max": float(part["mae"].max())})
    actual = primary_q1["actual"].to_numpy(float)
    for condition in CONDITIONS:
        mae = float(np.mean(np.abs(actual - primary_q1[f"pred_{condition}"].to_numpy(float))))
        rows.append({"fit_fraction": 1.0, "condition": condition, "n_seeds": 1, "mae_mean": mae, "mae_min": mae, "mae_max": mae})
    return pd.DataFrame(rows).sort_values(["condition", "fit_fraction"], ascending=[True, False])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_figures(errors, coverage, calibration, importance, out_dir: Path) -> list[str]:
    from ..study2 import posthoc_figures as figs

    bins = [str(x) for x in calibration["estimate_bin"] if x != "all"]
    quarters = sorted(str(x) for x in errors.loc[errors["group_by"] == "stratum", "group"].unique())
    orgs = sorted(str(x) for x in errors.loc[errors["group_by"] == "Organisation", "group"].unique())
    return [
        figs.fig_error_by_bin(errors, out_dir, bins),
        figs._coverage_fig(coverage, out_dir, "estimate_bin", bins, "Planned hours", "fig2_coverage_by_plan_bin.png", "By planned size"),
        figs._coverage_fig(coverage, out_dir, "stratum", quarters, "Test quarter (YYYYQ)", "fig3_coverage_by_quarter.png", "By quarter"),
        figs._coverage_fig(coverage, out_dir, "Organisation", orgs, "Organisation", "fig6_coverage_by_organisation.png", "By organisation"),
        figs.fig_calibration(calibration, out_dir),
        figs.fig_importance(importance, out_dir),
    ]


def figures_from_tables(out_dir: str | Path) -> list[str]:
    """Draw the figures from already written tables and add their hashes to the manifest.

    For environments where the tables and figures need different Python installs
    (matplotlib is not in the run environment).
    """
    out_dir = Path(out_dir)
    read = lambda name: pd.read_csv(out_dir / name)  # noqa: E731
    calibration = read("calibration_by_plan_bin.csv")
    calibration["suppressed"] = calibration["suppressed"].astype(bool)
    written = make_figures(read("error_by_group.csv"), read("coverage_by_group.csv"), calibration,
                           read("importance_summary.csv"), out_dir)
    manifest_path = out_dir / "posthoc_manifest.json"
    record = json.loads(manifest_path.read_text(encoding="utf-8"))
    record["outputs_sha256"].update({name: _sha256(out_dir / name) for name in written})
    record["figures_python"] = platform.python_version()
    manifest_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return written


def run_posthoc(full_run_dir: str | Path, out_dir: str | Path, *, config: dict[str, Any], tasks: pd.DataFrame | None = None,
                min_cell: int = 30, figures: bool = True) -> dict[str, Any]:
    full_run_dir, out_dir = Path(full_run_dir), Path(out_dir)
    manifest = json.loads((full_run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("mode") != "full" or not manifest.get("integrity_passed"):
        raise ValueError("Post-hoc analysis needs a completed full run whose integrity checks passed")
    frame = add_groups(pd.read_csv(full_run_dir / "predictions.csv"), tasks)
    inference_cfg = config["inference"]
    n_resamples, seed = int(inference_cfg["bootstrap_resamples"]), int(inference_cfg["bootstrap_seed"])

    out_dir.mkdir(parents=True, exist_ok=True)
    groupings: list[str | None] = [None, "stratum", "estimate_bin", "project_seen", "Organisation", "person_count"]
    if tasks is not None:
        groupings += ["Phase", "Process"]
    errors = pd.concat([error_by_group(frame, g, min_cell=min_cell, n_resamples=n_resamples, seed=seed) for g in groupings])
    coverage = pd.concat([coverage_by_group(frame, g, min_cell=min_cell) for g in groupings])
    calibration = calibration_by_bin(frame, min_cell=min_cell)
    coefficients = a_star_coefficients(json.loads((full_run_dir / "model_selection.json").read_text(encoding="utf-8")))
    importance = pd.read_csv(full_run_dir / "permutation_importance.csv")
    importance_summary = (importance.groupby(["condition", "feature"], as_index=False)["importance_mean"]
                          .agg(mean_over_years="mean", min_over_years="min", max_over_years="max"))
    q1_codes = {int(q) for q in importance["test_year"].unique()}
    training = training_size_summary(pd.read_csv(full_run_dir / "training_size_point_metrics.csv"),
                                     frame[frame["stratum"].isin(q1_codes)])

    tables = {
        "error_by_group.csv": errors,
        "coverage_by_group.csv": coverage,
        "calibration_by_plan_bin.csv": calibration,
        "a_star_coefficients.csv": coefficients,
        "importance_summary.csv": importance_summary,
        "training_size_summary.csv": training,
    }
    written = []
    for name, table in tables.items():
        table.to_csv(out_dir / name, index=False, float_format="%.6g", lineterminator="\n")
        written.append(name)
    if figures:
        written += make_figures(errors, coverage, calibration, importance_summary, out_dir)

    record = {
        "label": POSTHOC_LABEL,
        "full_run_id": manifest["run_id"],
        "full_run_fingerprint": manifest["fingerprint"],
        "min_cell": min_cell,
        "bootstrap": {"n_resamples": n_resamples, "seed": seed, "clusters": "project x quarter", "strata": "test quarter"},
        "plan_bins_hours": [str(x) for x in ESTIMATE_LABELS],
        "attribution": manifest["attribution"],
        "python": platform.python_version(),
        "packages": {"numpy": np.__version__, "pandas": pd.__version__},
        "outputs_sha256": {name: _sha256(out_dir / name) for name in written},
    }
    (out_dir / "posthoc_manifest.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="configs/study3/cesaw_v1.yaml")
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
    data = config["data"]
    tasks, _ = load_cesaw_tasks(data["task_file"], data["time_file"], task_sha256=data["task_file_sha256"],
                                time_sha256=data["time_file_sha256"])
    population = apply_population(tasks, min_start_year=int(config["population"]["min_start_year"])).tasks
    record = run_posthoc(args.full_run, args.out, config=config, tasks=population, min_cell=args.min_cell,
                         figures=not args.no_figures)
    print(json.dumps({"written": sorted(record["outputs_sha256"])}, indent=2))


if __name__ == "__main__":
    main()
