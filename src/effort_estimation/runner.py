"""Gated repeated-holdout batch runner for the primary model comparison."""
from __future__ import annotations

import hashlib
import json
import subprocess
import warnings
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd
import yaml
from sklearn.model_selection import GridSearchCV, KFold

from .data import apply_row_filter, load_dataset, normalize_missing_values, validate_dataset
from .diagnostics import data_quality_report
from .experiments import (
    build_run_manifest,
    china_training_conditions,
    sha256_file,
    write_run_manifest,
)
from .intervals import cqr_intervals, split_conformal_intervals
from .inference import importance_rank_stability, permutation_importance_table
from .metrics import interval_metrics, point_metrics
from .models import MODEL_NAMES, make_point_model, make_quantile_model, point_model_grid, predict_effort
from .preprocessing import make_preprocessor
from .readiness import build_readiness_report
from .reporting import write_experiment_artifacts
from .splits import repeated_holdout_splits


def run_dataset(
    dataset_config: str | Path,
    *,
    output_dir: str | Path = "outputs/experiments",
    seeds: Sequence[int] | None = None,
    models: Sequence[str] = MODEL_NAMES,
    include_log_target: bool = True,
    allow_unapproved_features: bool = False,
    inner_folds: int = 3,
    explain: bool = False,
    experiment_config: str | Path | None = None,
) -> Path:
    """Fit/evaluate configured point models and interval methods.

    Confirmatory execution is blocked unless the dataset config explicitly
    sets ``primary_features_approved: true``. The override is intended only
    for clearly labeled exploratory work while timing decisions remain open.
    """
    config_path = Path(dataset_config)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError(f"Dataset config must contain a YAML mapping: {config_path}")
    analysis_track = str(config.get("analysis_track", "strict_ex_ante"))
    strict_approved = (
        analysis_track == "strict_ex_ante"
        and bool(config.get("primary_features_approved", False))
        and config.get("feature_set_status") == "approved"
    )
    retrospective_approved = (
        analysis_track == "retrospective"
        and config.get("panel_approval_status") == "approved"
        and config.get("feature_set_status") == "approved_retrospective"
        and config.get("primary_features_approved") is False
    )
    approved = strict_approved or retrospective_approved
    dataset = str(config["dataset"])
    experiment = None
    experiment_path = Path(experiment_config) if experiment_config else None
    if experiment_path:
        experiment = yaml.safe_load(experiment_path.read_text(encoding="utf-8"))
        if not isinstance(experiment, dict):
            raise ValueError(f"Experiment config must contain a YAML mapping: {experiment_path}")
        if experiment.get("dataset") != dataset:
            raise ValueError("Experiment config dataset does not match the dataset config")
        if experiment.get("status") not in {"draft", "approved"}:
            raise ValueError("Experiment config status must be draft or approved")
    if not allow_unapproved_features:
        if not approved:
            raise ValueError("Confirmatory run blocked: configured analysis track/panel has not been approved")
        readiness = build_readiness_report([config_path])
        dataset_status = readiness["datasets"][0]
        blockers = list(dataset_status.get("blockers", []))
        if not readiness["protocol_freeze_checklist_complete"]:
            blockers.append("analysis protocol freeze checklist is incomplete")
        if experiment and experiment.get("status") != "approved":
            blockers.append("experiment config is not approved")
        if blockers:
            raise ValueError("Confirmatory run blocked: " + "; ".join(blockers))
    if seeds is None:
        configured_seeds = (
            experiment.get("outer_split", {}).get("seeds")
            if experiment
            else config.get("outer_seeds")
        )
        seeds = tuple(configured_seeds or range(1001, 1011))
    target = str(config["target"])
    source = Path(config["file"])
    features = list(config.get("primary_features", []))
    categorical = list(config.get("categorical_features", []))
    if not features:
        raise ValueError(f"No primary_features configured for {dataset}")
    if target in features or any(column in features for column in config.get("excluded", {})):
        raise ValueError("Feature config includes the target or a field marked excluded")

    frame, declared_types = load_dataset(source)
    source_rows = int(len(frame))
    source_rows_expected = config.get("source_rows_expected")
    if source_rows_expected is not None and source_rows != int(source_rows_expected):
        raise ValueError(f"Source row count is {source_rows}; expected {source_rows_expected}")
    sentinel_rules = config.get("missing_value_rules", {})
    frame, sentinel_counts = normalize_missing_values(frame, sentinel_rules)
    frame, row_filter_info = apply_row_filter(
        frame,
        config.get("row_filter"),
        row_id_column=config.get("row_id_column"),
    )
    row_id_column = config.get("row_id_column")
    if row_id_column and row_id_column not in frame.columns:
        raise ValueError(f"Configured row ID column {row_id_column!r} is absent from the analysis data")
    row_ids = frame[row_id_column].astype(str).tolist() if row_id_column else [str(i) for i in range(len(frame))]
    validation = validate_dataset(
        frame,
        target=target,
        expected_rows=config.get("rows_expected"),
    )
    if validation["invalid_target_rows"]:
        raise ValueError(f"Invalid target values at positional rows: {validation['invalid_target_rows']}")
    missing_features = [column for column in features if column not in frame.columns]
    if missing_features:
        raise ValueError(f"Configured predictors are absent from {source}: {missing_features}")
    if frame[target].isna().any():
        raise ValueError(f"Target {target!r} contains missing values; resolve before fitting")
    y = pd.to_numeric(frame[target], errors="raise").to_numpy(dtype=float)
    X = frame.loc[:, features]
    if any(column not in features for column in categorical):
        raise ValueError("categorical_features must be a subset of primary_features")

    if experiment:
        outer_config = experiment.get("outer_split", {})
        test_fraction = float(outer_config.get("test_fraction", 0.20))
        calibration_fraction = float(outer_config.get("calibration_fraction", 0.20))
        fit_pool_fraction = float(outer_config.get("fit_pool_fraction", 1 - test_fraction - calibration_fraction))
        if not np.isclose(fit_pool_fraction + calibration_fraction + test_fraction, 1.0):
            raise ValueError("outer fit/calibration/test fractions must sum to 1")
    else:
        test_fraction, calibration_fraction = 0.20, 0.20
    outer_splits = repeated_holdout_splits(
        len(frame),
        seeds=seeds,
        test_fraction=test_fraction,
        calibration_fraction=calibration_fraction,
    )
    if experiment:
        if dataset.casefold() != "china":
            raise ValueError("Training-fraction experiment config currently supports China only")
        fit_config = experiment.get("fit_conditions", {})
        configured_fractions = fit_config.get("fractions", (1.0, 0.75, 0.5, 0.25))
        splits = [
            condition
            for outer_split in outer_splits
            for condition in china_training_conditions(
                outer_split,
                fractions=configured_fractions,
                subsamples_per_reduced_fraction=fit_config.get("reduced_fraction_subsamples", 10),
            )
        ]
        if experiment.get("reference_run_dir"):
            reference_metadata = _verify_full_pool_reference(
                experiment["reference_run_dir"],
                config_path=config_path,
                source_file=source,
                panel_id=config.get("panel_id"),
                features=features,
                seeds=seeds,
                outer_splits=outer_splits,
                models=models,
                include_log_target=include_log_target,
                row_ids=row_ids,
            )
        else:
            reference_metadata = None
    else:
        splits = outer_splits
        reference_metadata = None
    source_register = Path("source_register.csv")
    provenance = {}
    if source_register.is_file():
        registered = pd.read_csv(source_register)
        match = registered.loc[registered["dataset"].astype(str).str.casefold() == dataset.casefold()]
        if not match.empty:
            provenance = match.iloc[0].where(pd.notna(match.iloc[0]), None).to_dict()
    split_rows = []
    panel_id = config.get("panel_id")
    for split in splits:
        condition_metadata = _condition_metadata(split)
        for name, indices in (("fit", split.fit), ("calibration", split.calibration), ("test", split.test)):
            split_rows.extend(
                {
                    "dataset": dataset,
                    "outer_seed": split.seed,
                    **condition_metadata,
                    "partition": name,
                    "row_position": int(index),
                    "row_id": row_ids[int(index)],
                    "panel_id": panel_id,
                }
                for index in indices
            )
    exploratory = not approved or bool(experiment and experiment.get("status") != "approved")
    notes = "EXPLORATORY: analysis panel or experiment protocol is not approved." if exploratory else "Approved retrospective configuration; not strict ex-ante."
    git_provenance = _git_provenance()
    manifest = build_run_manifest(
        experiment=(
            str(experiment.get("experiment"))
            if experiment
            else f"{panel_id or 'primary_model_comparison'}_retrospective"
        ),
        dataset=dataset,
        source_file=source,
        config_file=config_path,
        random_seeds=seeds,
        git_revision=git_provenance["commit"],
        notes=notes,
        source_metadata={
            **provenance,
            "unit": config.get("unit"),
            "declared_arff_types": declared_types,
        },
    )
    manifest["feature_set"] = features
    manifest["categorical_features"] = categorical
    manifest["exploratory"] = exploratory
    manifest["analysis_track"] = analysis_track
    manifest["protocol_version"] = config.get("protocol_version")
    manifest["panel_id"] = panel_id
    manifest["panel_approval_status"] = config.get("panel_approval_status")
    manifest["strict_ex_ante_approved"] = bool(config.get("primary_features_approved", False))
    manifest["git_provenance"] = git_provenance
    manifest["source_rows"] = source_rows
    manifest["analysis_rows"] = int(len(frame))
    manifest["row_id_column"] = row_id_column
    manifest["row_filter"] = row_filter_info
    manifest["nominal_coverages"] = [0.80, 0.90]
    manifest["split_counts"] = [split.counts() for split in splits]
    if experiment_path:
        manifest["experiment_config_file"] = str(experiment_path)
        manifest["experiment_config_sha256"] = sha256_file(experiment_path)
        manifest["experiment_design"] = {
            "descriptive_only": bool(experiment.get("descriptive_only", False)),
            "post_results_plan_locked": bool(experiment.get("post_results_plan_locked", False)),
            "reference_run": reference_metadata,
        }
    run_dir = write_run_manifest(output_dir, manifest, index_rows=split_rows)

    predictions_rows: list[dict[str, Any]] = []
    point_metric_rows: list[dict[str, Any]] = []
    interval_rows: list[dict[str, Any]] = []
    interval_metric_rows: list[dict[str, Any]] = []
    fit_details: list[dict[str, Any]] = []
    cv_result_rows: list[dict[str, Any]] = []
    warning_records: list[dict[str, Any]] = []
    importance_rows: list[dict[str, Any]] = []

    for split in splits:
        fit_idx, cal_idx, test_idx = split.fit, split.calibration, split.test
        X_fit, X_cal, X_test = X.iloc[fit_idx], X.iloc[cal_idx], X.iloc[test_idx]
        y_fit, y_cal, y_test = y[fit_idx], y[cal_idx], y[test_idx]
        for log_target in ([False, True] if include_log_target else [False]):
            transform_name = "log1p" if log_target else "raw"
            for model_name in models:
                processor = make_preprocessor(features, categorical, scale_numeric=model_name in {"linear", "ridge"})
                estimator = make_point_model(
                    model_name,
                    processor,
                    random_state=split.seed,
                    log_target=log_target,
                )
                grid = point_model_grid(model_name, log_target=log_target)
                best_params: dict[str, Any] = {}
                cv_metadata: dict[str, Any] = {
                    "tuning_status": "not applicable",
                    "fold_count": None,
                    "scoring": None,
                    "candidate_count": 0,
                    "best_score": None,
                    "selected_parameters": {},
                }
                if grid:
                    folds = min(inner_folds, max(2, len(fit_idx) // 2))
                    search = GridSearchCV(
                        estimator,
                        param_grid=grid,
                        scoring="neg_mean_absolute_error",
                        cv=KFold(n_splits=folds, shuffle=True, random_state=split.seed),
                        refit=True,
                        n_jobs=1,
                        error_score="raise",
                    )
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always")
                        search.fit(X_fit, y_fit)
                    warning_records.extend(_warning_entries(caught, common={"model": model_name, "outer_seed": split.seed, "target_transform": transform_name}, stage="fit"))
                    fitted = search.best_estimator_
                    best_params = search.best_params_
                    cv_metadata = {
                        "tuning_status": "tuned",
                        "fold_count": int(folds),
                        "scoring": "neg_mean_absolute_error",
                        "candidate_count": int(len(search.cv_results_["params"])),
                        "best_score": float(search.best_score_),
                        "selected_parameters": best_params,
                    }
                    for candidate_index, candidate in enumerate(search.cv_results_["params"]):
                        cv_result_rows.append({
                            "dataset": dataset, "outer_seed": int(split.seed), "model": model_name,
                            "target_transform": transform_name, "candidate_index": candidate_index,
                            "fold_count": int(folds), "scoring": "neg_mean_absolute_error",
                            "candidate_count": int(len(search.cv_results_["params"])),
                            "best_score": float(search.best_score_), "is_best": candidate_index == search.best_index_,
                            "selected_parameters": json.dumps(best_params, sort_keys=True),
                            "candidate_parameters": json.dumps(candidate, sort_keys=True),
                            "mean_test_score": float(search.cv_results_["mean_test_score"][candidate_index]),
                            "std_test_score": float(search.cv_results_["std_test_score"][candidate_index]),
                        })
                else:
                    cv_result_rows.append({
                        "dataset": dataset, "outer_seed": int(split.seed), "model": model_name,
                        "target_transform": transform_name, "candidate_index": None,
                        "fold_count": None, "scoring": "not applicable", "candidate_count": 0,
                        "best_score": None, "is_best": False, "selected_parameters": "{}",
                        "candidate_parameters": "not applicable", "mean_test_score": None, "std_test_score": None,
                    })
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always")
                        fitted = estimator.fit(X_fit, y_fit)
                    warning_records.extend(_warning_entries(caught, common={"model": model_name, "outer_seed": split.seed, "target_transform": transform_name}, stage="fit"))

                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    pred_cal = predict_effort(fitted, X_cal)
                    pred_test = predict_effort(fitted, X_test)
                warning_records.extend(_warning_entries(caught, common={"model": model_name, "outer_seed": split.seed, "target_transform": transform_name}, stage="predict"))
                common = {
                    "dataset": dataset,
                    "panel_id": panel_id,
                    "analysis_track": analysis_track,
                    "outer_seed": split.seed,
                    "model": model_name,
                    "target_transform": transform_name,
                    "unit": config.get("unit"),
                    "exploratory": exploratory,
                    **_condition_metadata(split),
                }
                point_metric_rows.append({**common, **point_metrics(y_test, pred_test)})
                predictions_rows.extend(
                    {
                        **common,
                        "row_position": int(row),
                        "row_id": row_ids[int(row)],
                        "actual": float(actual),
                        "prediction": float(prediction),
                    }
                    for row, actual, prediction in zip(test_idx, y_test, pred_test, strict=True)
                )
                if explain and model_name in {"random_forest", "gradient_boosting"}:
                    condition_label = (
                        f"-{split.fit_fraction:g}-{split.subsample}"
                        if hasattr(split, "fit_fraction")
                        else ""
                    )
                    fit_id = f"{dataset}-{split.seed}-{model_name}-{transform_name}{condition_label}"
                    importance_frame = permutation_importance_table(
                            fitted,
                            X_test,
                            y_test,
                            fit_id=fit_id,
                            dataset=dataset,
                            model_name=model_name,
                            target_transform=transform_name,
                            random_state=split.seed,
                        )
                    importance_frame["fit_fraction"] = getattr(split, "fit_fraction", np.nan)
                    importance_frame["subsample"] = getattr(split, "subsample", np.nan)
                    importance_rows.extend(importance_frame.to_dict("records"))
                fit_details.append({**common, "best_params": best_params, "cv": cv_metadata})

                for coverage in (0.80, 0.90):
                    lo, hi, calibration = split_conformal_intervals(
                        y_cal, pred_cal, pred_test, coverage=coverage
                    )
                    _append_intervals(
                        interval_rows,
                        interval_metric_rows,
                        common=common,
                        method="split_conformal",
                        coverage=coverage,
                        lower=lo,
                        upper=hi,
                        actual=y_test,
                        row_positions=test_idx,
                        row_ids=[row_ids[int(row)] for row in test_idx],
                        calibration=calibration,
                        width_normalizer=float(np.median(y_fit)),
                    )

        # Quantile regression intervals and CQR are trained only on proper-fit rows.
        for coverage in (0.80, 0.90):
            miscoverage = 1.0 - coverage
            q_low, q_high = miscoverage / 2.0, 1.0 - miscoverage / 2.0
            quantile_predictions = {}
            for quantile in (q_low, q_high):
                q_model = make_quantile_model(
                    quantile,
                    make_preprocessor(features, categorical),
                    estimator="gradient_boosting",
                    random_state=split.seed,
                )
                warning_context = {
                    "model": "gradient_boosting_quantile",
                    "outer_seed": int(split.seed),
                    "target_transform": "raw",
                    "quantile": float(quantile),
                }
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    q_model.fit(X_fit, y_fit)
                warning_records.extend(_warning_entries(caught, common=warning_context, stage="fit"))
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    q_cal = np.maximum(q_model.predict(X_cal), 0.0)
                    q_test = np.maximum(q_model.predict(X_test), 0.0)
                warning_records.extend(_warning_entries(caught, common=warning_context, stage="predict"))
                quantile_predictions[quantile] = (q_cal, q_test)
            cal_lower, test_lower = quantile_predictions[q_low]
            cal_upper, test_upper = quantile_predictions[q_high]
            cal_crossings = int((cal_lower > cal_upper).sum())
            test_crossings = int((test_lower > test_upper).sum())
            cal_lower, cal_upper = np.minimum(cal_lower, cal_upper), np.maximum(cal_lower, cal_upper)
            test_lower, test_upper = np.minimum(test_lower, test_upper), np.maximum(test_lower, test_upper)
            calibration_info = {
                "calibration_count": int(len(y_cal)),
                "coverage": coverage,
                "quantile_lower": q_low,
                "quantile_upper": q_high,
                "crossing_repairs_calibration": cal_crossings,
                "crossing_repairs_test": test_crossings,
            }
            common_q = {
                "dataset": dataset,
                "panel_id": panel_id,
                "analysis_track": analysis_track,
                "outer_seed": split.seed,
                "model": "gradient_boosting_quantiles",
                "target_transform": "raw",
                "unit": config.get("unit"),
                "exploratory": exploratory,
                **_condition_metadata(split),
            }
            _append_intervals(
                interval_rows,
                interval_metric_rows,
                common=common_q,
                method="ordinary_quantile",
                coverage=coverage,
                lower=test_lower,
                upper=test_upper,
                actual=y_test,
                row_positions=test_idx,
                row_ids=[row_ids[int(row)] for row in test_idx],
                calibration=calibration_info,
                width_normalizer=float(np.median(y_fit)),
            )
            cqr_lower, cqr_upper, cqr_info = cqr_intervals(
                y_cal,
                cal_lower,
                cal_upper,
                test_lower,
                test_upper,
                coverage=coverage,
            )
            cqr_info.update({
                "quantile_lower": q_low,
                "quantile_upper": q_high,
                "crossing_repairs_calibration": cal_crossings,
                "crossing_repairs_test": test_crossings,
            })
            _append_intervals(
                interval_rows,
                interval_metric_rows,
                common=common_q,
                method="cqr",
                coverage=coverage,
                lower=cqr_lower,
                upper=cqr_upper,
                actual=y_test,
                row_positions=test_idx,
                row_ids=[row_ids[int(row)] for row in test_idx],
                calibration=cqr_info,
                width_normalizer=float(np.median(y_fit)),
            )

    tables = {
        "predictions": predictions_rows,
        "intervals": interval_rows,
        "point_metrics": point_metric_rows,
        "interval_metrics": interval_metric_rows,
    }
    tables["cv_results"] = pd.DataFrame(cv_result_rows, columns=[
        "dataset", "outer_seed", "model", "target_transform", "candidate_index",
        "fold_count", "scoring", "candidate_count", "best_score", "is_best",
        "selected_parameters", "candidate_parameters", "mean_test_score", "std_test_score",
    ])
    if importance_rows:
        importance_frame = pd.DataFrame(importance_rows)
        tables["feature_importance"] = importance_frame
        summaries, pairs = [], []
        for (model_name, transform_name), group in importance_frame.groupby(["model", "target_transform"]):
            wide = group.pivot(index="fit_id", columns="feature", values="importance_mean").reset_index()
            summary, pair = importance_rank_stability(wide, fit_column="fit_id")
            summary.insert(0, "target_transform", transform_name)
            summary.insert(0, "model", model_name)
            pair.insert(0, "target_transform", transform_name)
            pair.insert(0, "model", model_name)
            summaries.append(summary)
            pairs.append(pair)
        tables["importance_rank_summary"] = pd.concat(summaries, ignore_index=True)
        tables["importance_rank_pairs"] = pd.concat(pairs, ignore_index=True)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        artifact_index = write_experiment_artifacts(
        run_dir,
        tables=tables,
        json_artifacts={
            "dataset_validation.json": validation,
            "sentinel_replacements.json": sentinel_counts,
            "row_filter.json": row_filter_info,
            "fit_details.json": fit_details,
            "warning_records.json": warning_records,
            "data_quality_report.json": data_quality_report(
                frame,
                target=target,
                feature_columns=features,
                identifier_columns=list(config.get("excluded", {}).keys()),
                categorical_columns=categorical,
            ),
        },
        )
    warning_records.extend(_warning_entries(caught, common={}, stage="artifact_write"))
    if caught:
        warning_path = run_dir / "warning_records.json"
        warning_path.write_text(json.dumps(warning_records, indent=2, sort_keys=True), encoding="utf-8")
        artifact_index["warning_records"] = "warning_records.json"
        (run_dir / "artifact_index.json").write_text(json.dumps(artifact_index, indent=2, sort_keys=True), encoding="utf-8")
    return run_dir


def _append_intervals(
    interval_rows: list[dict[str, Any]],
    metric_rows: list[dict[str, Any]],
    *,
    common: dict[str, Any],
    method: str,
    coverage: float,
    lower: np.ndarray,
    upper: np.ndarray,
    actual: np.ndarray,
    row_positions: np.ndarray,
    row_ids: Sequence[str],
    calibration: dict[str, Any],
    width_normalizer: float,
) -> None:
    common_interval = {**common, "method": method, "nominal_coverage": coverage}
    interval_rows.extend(
        {
            **common_interval,
            "row_position": int(row),
            "row_id": str(row_id),
            "actual": float(y),
            "lower": float(lo),
            "upper": float(hi),
            **calibration,
        }
        for row, row_id, y, lo, hi in zip(row_positions, row_ids, actual, lower, upper, strict=True)
    )
    metric_rows.append(
        {
            **common_interval,
            **interval_metrics(
                actual,
                lower,
                upper,
                nominal_coverage=coverage,
                width_normalizer=width_normalizer,
            ),
            **calibration,
        }
    )


def _warning_entries(caught: Sequence[warnings.WarningMessage], *, common: dict[str, Any], stage: str) -> list[dict[str, Any]]:
    """Serialize warnings with the runner stage and model context that emitted them."""
    return [
        {
            **common,
            "stage": stage,
            "category": item.category.__name__,
            "message": str(item.message),
        }
        for item in caught
    ]
def _verify_full_pool_reference(
    reference_run_dir: str | Path,
    *,
    config_path: Path,
    source_file: Path,
    panel_id: str | None,
    features: Sequence[str],
    seeds: Sequence[int],
    outer_splits: Sequence[Any],
    models: Sequence[str],
    include_log_target: bool,
    row_ids: Sequence[str],
) -> dict[str, Any]:
    """Validate the saved primary-panel run before using it as the full-pool reference."""
    reference_dir = Path(reference_run_dir)
    manifest_path = reference_dir / "run_manifest.json"
    split_path = reference_dir / "split_indices.csv"
    prediction_path = reference_dir / "predictions.csv"
    metric_path = reference_dir / "point_metrics.csv"
    required = (manifest_path, split_path, prediction_path, metric_path)
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise ValueError(f"Full-pool reference is missing required artifacts: {missing}")

    reference = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected_source_sha = sha256_file(source_file)
    expected_config_sha = sha256_file(config_path)
    if reference.get("panel_id") != panel_id or panel_id != "CHN-R1":
        raise ValueError("Full-pool reference must be the approved CHN-R1 panel")
    if reference.get("source_sha256") != expected_source_sha:
        raise ValueError("Full-pool reference source hash does not match the current source")
    if reference.get("config_sha256") != expected_config_sha:
        raise ValueError("Full-pool reference panel-config hash does not match the current config")
    if reference.get("feature_set") != list(features):
        raise ValueError("Full-pool reference feature set does not match the experiment panel")
    if [int(value) for value in reference.get("random_seeds", [])] != [int(value) for value in seeds]:
        raise ValueError("Full-pool reference outer seeds do not match the experiment")

    saved_splits = pd.read_csv(split_path)
    expected_splits = {int(split.seed): split for split in outer_splits}
    for seed, expected in expected_splits.items():
        saved_seed = saved_splits.loc[saved_splits["outer_seed"].astype(int) == seed]
        for partition in ("fit", "calibration", "test"):
            saved_rows = saved_seed.loc[saved_seed["partition"] == partition]
            saved_positions = set(saved_rows["row_position"].astype(int))
            expected_positions = set(map(int, getattr(expected, partition)))
            if saved_positions != expected_positions:
                raise ValueError(f"Full-pool reference {partition} positions differ for outer seed {seed}")
            expected_ids = {str(row_ids[index]) for index in expected_positions}
            saved_ids = set(saved_rows["row_id"].astype(str))
            if saved_ids != expected_ids:
                raise ValueError(f"Full-pool reference {partition} row IDs differ for outer seed {seed}")

    transforms = {"raw", "log1p"} if include_log_target else {"raw"}
    expected_combinations = {
        (int(seed), str(model), transform)
        for seed in seeds
        for model in models
        for transform in transforms
    }
    predictions = pd.read_csv(prediction_path)
    pred_combinations = set(
        predictions[["outer_seed", "model", "target_transform"]]
        .drop_duplicates()
        .itertuples(index=False, name=None)
    )
    if pred_combinations != expected_combinations:
        raise ValueError("Full-pool reference prediction model/seed/scale combinations are incomplete or unexpected")
    for seed, split in expected_splits.items():
        expected_test_ids = {str(row_ids[int(index)]) for index in split.test}
        for model in models:
            for transform in transforms:
                group = predictions.loc[
                    (predictions["outer_seed"] == seed)
                    & (predictions["model"] == model)
                    & (predictions["target_transform"] == transform)
                ]
                if len(group) != len(expected_test_ids) or set(group["row_id"].astype(str)) != expected_test_ids:
                    raise ValueError(f"Full-pool reference predictions do not match test rows: seed={seed}, {model}, {transform}")

    metrics = pd.read_csv(metric_path)
    metric_combinations = set(
        metrics[["outer_seed", "model", "target_transform"]]
        .drop_duplicates()
        .itertuples(index=False, name=None)
    )
    if metric_combinations != expected_combinations:
        raise ValueError("Full-pool reference point-metric combinations are incomplete or unexpected")

    return {
        "run_id": reference.get("run_id"),
        "directory": str(reference_dir),
        "manifest_sha256": sha256_file(manifest_path),
        "split_indices_sha256": sha256_file(split_path),
        "predictions_sha256": sha256_file(prediction_path),
        "point_metrics_sha256": sha256_file(metric_path),
        "source_sha256": expected_source_sha,
        "panel_config_sha256": expected_config_sha,
        "outer_seeds": [int(value) for value in seeds],
        "verified_partitions": ["fit", "calibration", "test"],
        "verified_model_scale_combinations": len(expected_combinations),
    }


def _git_provenance() -> dict[str, Any]:
    """Capture repository identity and the exact dirty source/config snapshot for this run."""
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        branch = subprocess.check_output(
            ["git", "branch", "--show-current"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        status = subprocess.check_output(
            ["git", "status", "--porcelain=v1"], text=True, stderr=subprocess.DEVNULL
        )
        diff = subprocess.check_output(
            ["git", "diff", "HEAD", "--binary"], stderr=subprocess.DEVNULL
        )
    except (OSError, subprocess.CalledProcessError):
        return {"available": False}

    digest = hashlib.sha256()
    snapshot_paths = [Path("pyproject.toml"), Path("requirements.txt")]
    for root in (Path("src/effort_estimation"), Path("configs")):
        if root.exists():
            snapshot_paths.extend(path for path in root.rglob("*") if path.is_file())
    for path in sorted(set(snapshot_paths), key=lambda item: item.as_posix()):
        digest.update(path.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return {
        "available": True,
        "commit": commit,
        "branch": branch,
        "working_tree_state": "dirty" if status else "clean",
        "status_porcelain": status.splitlines(),
        "tracked_diff_sha256": hashlib.sha256(diff).hexdigest(),
        "source_config_snapshot_sha256": digest.hexdigest(),
        "dependency_files": {
            str(path): sha256_file(path)
            for path in (Path("requirements.txt"), Path("pyproject.toml"))
            if path.is_file()
        },
    }


def _condition_metadata(split: Any) -> dict[str, Any]:
    """Return training-fraction fields when a split is a scarcity condition."""
    if not hasattr(split, "fit_fraction"):
        return {}
    return {
        "fit_fraction": float(split.fit_fraction),
        "subsample": int(split.subsample),
        "sample_seed": int(split.sample_seed),
    }

