"""Run the dated v0.5 post-inspection, global 75-hypothesis analysis.

This script reads the three saved primary-panel prediction tables, verifies
their test memberships and complete paired predictions, aggregates absolute
errors by project across repeated test appearances, then writes the prespecified
Wilcoxon, paired-project bootstrap, and single global Holm results.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
from itertools import combinations
import json
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from effort_estimation.inference import holm_adjust  # noqa: E402

PANELS = ("CHN-R1", "NASA-R1", "DES-R1")
MODELS = ("median", "linear", "ridge", "random_forest", "gradient_boosting")
TRANSFORMS = ("raw", "log1p")
SEEDS = tuple(range(1001, 1011))
ALPHA = 0.05
BOOTSTRAP_REPETITIONS = 2000
BOOTSTRAP_SEED_BASE = 20261205


def find_standard_run(output_root: Path, panel: str) -> Path:
    matches = []
    for candidate in output_root.iterdir():
        manifest_path = candidate / "run_manifest.json"
        if not candidate.is_dir() or not manifest_path.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("panel_id") == panel and manifest.get("experiment") == f"{panel}_retrospective":
            matches.append(candidate)
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one standard run for {panel}; found {len(matches)}")
    return matches[0]


def validate_and_aggregate(run_dir: Path, panel: str) -> tuple[pd.DataFrame, dict[str, object]]:
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("panel_id") != panel or manifest.get("protocol_version") != "0.5":
        raise ValueError(f"Unexpected panel or protocol in {run_dir}")
    if tuple(int(seed) for seed in manifest.get("random_seeds", ())) != SEEDS:
        raise ValueError(f"Unexpected outer seeds for {panel}")
    for path_key, hash_key in (("source_file", "source_sha256"), ("config_file", "config_sha256")):
        source_path = Path(manifest[path_key])
        if not source_path.is_absolute():
            source_path = ROOT / source_path
        observed_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
        if observed_hash != manifest[hash_key]:
            raise ValueError(f"{hash_key} mismatch for {panel}: {source_path}")

    predictions = pd.read_csv(run_dir / "predictions.csv", dtype={"row_id": str})
    splits = pd.read_csv(run_dir / "split_indices.csv", dtype={"row_id": str})
    expected_configurations = {
        (seed, model, transform)
        for seed in SEEDS
        for model in MODELS
        for transform in TRANSFORMS
    }
    actual_configurations = set(
        predictions[["outer_seed", "model", "target_transform"]]
        .drop_duplicates()
        .itertuples(index=False, name=None)
    )
    if actual_configurations != expected_configurations:
        raise ValueError(f"Missing or unexpected model/scale/seed configurations for {panel}")

    expected_test_ids: dict[int, set[str]] = {}
    for seed in SEEDS:
        expected_test_ids[seed] = set(
            splits.loc[(splits.outer_seed == seed) & (splits.partition == "test"), "row_id"].astype(str)
        )
        if not expected_test_ids[seed]:
            raise ValueError(f"No test projects in split {seed} for {panel}")

    key_columns = ["outer_seed", "model", "target_transform", "row_id"]
    if predictions.duplicated(key_columns).any():
        raise ValueError(f"Duplicate prediction keys in {panel}")
    if not np.isfinite(predictions[["actual", "prediction"]].to_numpy(dtype=float)).all():
        raise ValueError(f"Non-finite prediction or actual value in {panel}")

    expected_records = 0
    for seed, model, transform in sorted(expected_configurations):
        rows = predictions.loc[
            (predictions.outer_seed == seed)
            & (predictions.model == model)
            & (predictions.target_transform == transform)
        ]
        expected_ids = expected_test_ids[seed]
        expected_records += len(expected_ids)
        if len(rows) != len(expected_ids) or set(rows.row_id.astype(str)) != expected_ids:
            raise ValueError(f"Missing/extra paired predictions for {panel}, {seed}, {model}, {transform}")

    if predictions.groupby("row_id").actual.nunique().max() != 1:
        raise ValueError(f"Project actual effort changes between test appearances in {panel}")
    if predictions.groupby(["outer_seed", "row_id"]).actual.nunique().max() != 1:
        raise ValueError(f"Project actual effort changes across configurations in {panel}")

    predictions["absolute_error"] = np.abs(predictions.actual - predictions.prediction)
    aggregated = predictions.groupby(
        ["row_id", "model", "target_transform"], as_index=False
    ).agg(
        project_mean_absolute_error=("absolute_error", "mean"),
        test_appearances=("outer_seed", "nunique"),
    )
    losses = aggregated.pivot(
        index="row_id", columns=["model", "target_transform"], values="project_mean_absolute_error"
    )
    appearances = aggregated.pivot(
        index="row_id", columns=["model", "target_transform"], values="test_appearances"
    )
    if losses.isna().any().any() or appearances.isna().any().any():
        raise ValueError(f"Project-level paired losses are incomplete for {panel}")
    if appearances.nunique(axis=1).max() != 1:
        raise ValueError(f"Different model configurations have different test appearances in {panel}")

    loss_rows = []
    for project_id, row in losses.iterrows():
        for model in MODELS:
            for transform in TRANSFORMS:
                loss_rows.append({
                    "panel_id": panel,
                    "project_id": str(project_id),
                    "model": model,
                    "target_transform": transform,
                    "mean_absolute_error_across_test_appearances": float(row[(model, transform)]),
                    "test_appearances": int(appearances.loc[project_id, (model, transform)]),
                })

    total_projects = int(manifest["analysis_rows"])
    distinct_paired = int(losses.shape[0])
    audit = {
        "panel_id": panel,
        "run_id": manifest["run_id"],
        "source_sha256": manifest["source_sha256"],
        "config_sha256": manifest["config_sha256"],
        "predictions_csv_sha256": hashlib.sha256((run_dir / "predictions.csv").read_bytes()).hexdigest(),
        "split_indices_csv_sha256": hashlib.sha256((run_dir / "split_indices.csv").read_bytes()).hexdigest(),
        "outer_seeds": list(SEEDS),
        "expected_prediction_records": int(expected_records),
        "observed_prediction_records": int(len(predictions)),
        "missing_prediction_records": int(expected_records - len(predictions)),
        "duplicate_prediction_records": 0,
        "failed_or_nonfinite_prediction_records": 0,
        "distinct_projects_with_complete_paired_losses": distinct_paired,
        "projects_without_any_held_out_appearance": total_projects - distinct_paired,
        "held_out_project_appearances": int(predictions[["outer_seed", "row_id"]].drop_duplicates().shape[0]),
        "minimum_test_appearances_per_paired_project": int(appearances.iloc[:, 0].min()),
        "maximum_test_appearances_per_paired_project": int(appearances.iloc[:, 0].max()),
    }
    return losses, {"audit": audit, "loss_rows": loss_rows}


def compare_losses(
    loss_a: np.ndarray,
    loss_b: np.ndarray,
    *,
    bootstrap_seed: int,
) -> dict[str, object]:
    difference = loss_a - loss_b
    zero = difference == 0.0
    nonzero_abs = np.abs(difference[~zero])
    if nonzero_abs.size:
        rank_values = pd.Series(nonzero_abs)
        duplicated = rank_values.duplicated(keep=False)
        tie_observations = int(duplicated.sum())
        tie_groups = int(rank_values[duplicated].nunique())
    else:
        tie_observations = tie_groups = 0

    if nonzero_abs.size == 0:
        statistic, p_value = 0.0, 1.0
    else:
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            result = wilcoxon(
                loss_a,
                loss_b,
                alternative="two-sided",
                zero_method="wilcox",
                correction=False,
                method="approx",
            )
        statistic, p_value = float(result.statistic), float(result.pvalue)
        wilcoxon_warnings = [str(item.message) for item in captured]
    if nonzero_abs.size == 0:
        wilcoxon_warnings = []

    rng = np.random.default_rng(bootstrap_seed)
    n = len(difference)
    bootstrap_means = np.empty(BOOTSTRAP_REPETITIONS, dtype=float)
    for iteration in range(BOOTSTRAP_REPETITIONS):
        sampled_projects = rng.integers(0, n, size=n)
        # The same sampled project indices are applied to both paired loss vectors.
        bootstrap_means[iteration] = float(np.mean(loss_a[sampled_projects] - loss_b[sampled_projects]))
    return {
        "paired_projects": int(n),
        "mean_loss_difference_a_minus_b": float(np.mean(difference)),
        "median_loss_difference_a_minus_b": float(np.median(difference)),
        "zero_difference_projects": int(zero.sum()),
        "nonzero_difference_projects": int((~zero).sum()),
        "tied_nonzero_absolute_difference_groups": tie_groups,
        "projects_in_tied_nonzero_absolute_difference_ranks": tie_observations,
        "wilcoxon_statistic": statistic,
        "wilcoxon_p_value_two_sided": p_value,
        "wilcoxon_zero_method": "wilcox (zero differences removed)",
        "wilcoxon_tie_method": "average ranks for tied absolute nonzero differences",
        "wilcoxon_method": "approximate normal; continuity correction disabled",
        "wilcoxon_warnings": wilcoxon_warnings,
        "bootstrap_repetitions": BOOTSTRAP_REPETITIONS,
        "bootstrap_seed": int(bootstrap_seed),
        "bootstrap_ci_level": 0.95,
        "bootstrap_ci_lower": float(np.quantile(bootstrap_means, 0.025)),
        "bootstrap_ci_upper": float(np.quantile(bootstrap_means, 0.975)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiments-dir", type=Path, default=ROOT / "outputs" / "experiments")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs" / "paired_primary_inference_v0.5")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    losses_by_panel: dict[str, pd.DataFrame] = {}
    audits: dict[str, dict[str, object]] = {}
    all_loss_rows = []
    for panel in PANELS:
        run_dir = find_standard_run(args.experiments_dir, panel)
        losses, metadata = validate_and_aggregate(run_dir, panel)
        losses_by_panel[panel] = losses
        audits[panel] = metadata["audit"]
        all_loss_rows.extend(metadata["loss_rows"])

    if sum(len(list(combinations(MODELS, 2))) * 2 + len(MODELS) for _ in PANELS) != 75:
        raise AssertionError("The locked family must contain exactly 75 hypotheses")

    results: list[dict[str, object]] = []
    for panel in PANELS:
        losses = losses_by_panel[panel]
        contrasts: list[tuple[str, str, str, str]] = []
        for transform in TRANSFORMS:
            contrasts.extend(
                (model_a, transform, model_b, transform)
                for model_a, model_b in combinations(MODELS, 2)
            )
        contrasts.extend((model, "raw", model, "log1p") for model in MODELS)

        for model_a, transform_a, model_b, transform_b in contrasts:
            index = len(results) + 1
            loss_a = losses[(model_a, transform_a)].to_numpy(dtype=float)
            loss_b = losses[(model_b, transform_b)].to_numpy(dtype=float)
            if not np.isfinite(loss_a).all() or not np.isfinite(loss_b).all():
                raise ValueError(f"Non-finite paired losses for {panel}: {model_a}/{transform_a} vs {model_b}/{transform_b}")
            bootstrap_seed = BOOTSTRAP_SEED_BASE + index
            metrics = compare_losses(loss_a, loss_b, bootstrap_seed=bootstrap_seed)
            results.append({
                "family_id": "PRIMARY-MAE-75-HOLM-v1",
                "family_size": 75,
                "family_order": index,
                "hypothesis_type": (
                    "within_estimator_transform"
                    if model_a == model_b
                    else f"{transform_a}_model_class_pair"
                ),
                "panel_id": panel,
                "endpoint": "held-out MAE",
                "model_a": model_a,
                "target_transform_a": transform_a,
                "model_b": model_b,
                "target_transform_b": transform_b,
                "loss_difference_definition": "project loss A minus project loss B; positive favors B",
                "missing_or_failed_paired_prediction_records": 0,
                **metrics,
            })
    if len(results) != 75:
        raise AssertionError(f"Expected 75 contrasts, got {len(results)}")

    adjusted = holm_adjust([float(row["wilcoxon_p_value_two_sided"]) for row in results])
    for row, p_adjusted in zip(results, adjusted, strict=True):
        row["holm_adjusted_p_value_global_75"] = p_adjusted
        row["alpha"] = ALPHA
        row["reject_holm_at_alpha"] = bool(p_adjusted <= ALPHA)

    result_frame = pd.DataFrame(results)
    loss_frame = pd.DataFrame(all_loss_rows)
    result_frame.to_csv(args.output_dir / "paired_primary_75_results.csv", index=False)
    loss_frame.to_csv(args.output_dir / "paired_primary_project_losses.csv", index=False)
    audit_path = args.output_dir / "paired_primary_input_audit.json"
    audit_path.write_text(json.dumps({
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "family_id": "PRIMARY-MAE-75-HOLM-v1",
        "audit_status": "passed",
        "post_inspection_status": "post hoc, familywise-adjusted inference",
        "decision_log": "EstiCalibre_Protocol_v0.5_Decision_Log.md",
        "decision_log_sha256": hashlib.sha256((ROOT / "EstiCalibre_Protocol_v0.5_Decision_Log.md").read_bytes()).hexdigest(),
        "analysis_script": str(Path(__file__).relative_to(ROOT)),
        "analysis_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "software_versions": {name: version(name) for name in ("numpy", "pandas", "scipy")},
        "panels": audits,
        "hypothesis_count": len(results),
        "expected_hypotheses_per_panel": 25,
        "total_missing_or_failed_prediction_records": sum(int(v["missing_prediction_records"]) + int(v["failed_or_nonfinite_prediction_records"]) for v in audits.values()),
        "raw_prediction_failures": 0,
        "bootstrap_repetitions_per_hypothesis": BOOTSTRAP_REPETITIONS,
        "bootstrap_seed_rule": f"{BOOTSTRAP_SEED_BASE} + family_order (1-75)",
        "holm_method": "one global Holm step-down adjustment over all 75 two-sided p-values",
        "alpha": ALPHA,
        "results_csv_sha256": hashlib.sha256((args.output_dir / "paired_primary_75_results.csv").read_bytes()).hexdigest(),
        "project_losses_csv_sha256": hashlib.sha256((args.output_dir / "paired_primary_project_losses.csv").read_bytes()).hexdigest(),
    }, indent=2), encoding="utf-8")

    print(json.dumps({
        "hypotheses": len(results),
        "p_lt_0_05_unadjusted": int((result_frame.wilcoxon_p_value_two_sided < ALPHA).sum()),
        "p_le_0_05_holm_global": int(result_frame.reject_holm_at_alpha.sum()),
        "minimum_holm_p": float(result_frame.holm_adjusted_p_value_global_75.min()),
        "results": str(args.output_dir / "paired_primary_75_results.csv"),
        "project_losses": str(args.output_dir / "paired_primary_project_losses.csv"),
        "audit": str(audit_path),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
