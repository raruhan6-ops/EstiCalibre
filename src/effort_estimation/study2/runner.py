"""Study 2 runner with the protocol §13 result-access rule.

Modes
-----
integrity
    Runs every requested component but writes only the manifest, counts, model
    selections, calibration ranks, warnings and integrity checks. No predictions,
    metrics, importance or inference are written.
full
    Allowed only with a passed integrity run that has the same data, protocol, config,
    code commit and component list. Reruns the pipeline (deterministic) and writes the
    held-out outputs.

Components (protocol section in brackets): primary [§5-§8], strict_timing [§10.1],
project_grouped [§10.2], raw_hours [§10.3], extended_predictors [§10.4],
seen_projects [§10.5], fixed_learner [§10.6], training_size [§9], importance [§11],
seed_diagnostics [§5.1].

Run: ``python -m effort_estimation.study2.runner --config configs/study2/sip_v1.yaml --mode integrity``
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
from typing import Any
import warnings

from joblib import Parallel, delayed
import numpy as np
import pandas as pd
import yaml

from ..intervals import split_conformal_intervals
from .conditions import AStar, MLCondition, QuantilePair, Selection, select_model
from .design import Origin, project_grouped_splits, rolling_origins, subsample_fit
from .importance import importance_stability, permutation_importance_hours
from .inference import (
    cluster_bootstrap_mean,
    decision,
    holm_adjust,
    stratified_bootstrap_mean,
    wilcoxon_two_sided,
)
from .intervals_log import absolute_log_error, log_cqr, log_split_conformal
from .sip_data import apply_population, load_sip_tasks, sha256_file

CONDITION_ORDER = ("A", "A_star", "B", "C")
CQR_CONDITIONS = ("A_star", "B", "C")
ALL_COMPONENTS = (
    "primary",
    "strict_timing",
    "seen_projects",
    "project_grouped",
    "raw_hours",
    "extended_predictors",
    "fixed_learner",
    "training_size",
    "importance",
    "seed_diagnostics",
)
SUBSET_SENSITIVITIES = ("strict_timing", "seen_projects")          # same fitted models, restricted test set
REFIT_SENSITIVITIES = ("project_grouped", "raw_hours", "extended_predictors", "fixed_learner")
INTEGRITY_FILES = (
    "run_manifest.json",
    "sample_flow.csv",
    "origin_counts.csv",
    "origin_membership.csv",
    "model_selection.json",
    "calibration.csv",
    "warning_records.json",
    "integrity_checks.json",
)
HELD_OUT_FILES = (
    "predictions.csv",
    "point_metrics.csv",
    "interval_metrics.csv",
    "inference.json",
    "diagnostics.json",
)


# --------------------------------------------------------------------------- provenance

def text_sha256(path: Path) -> str:
    """SHA-256 of a text file with CRLF normalised to LF (git may check out CRLF on Windows)."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def git_state(repo_root: Path) -> dict[str, Any]:
    def run(*args: str) -> str | None:
        try:
            return subprocess.run(["git", *args], cwd=repo_root, capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    status = run("status", "--porcelain", "--untracked-files=no")
    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"), "dirty": bool(status) if status is not None else None}


def package_versions() -> dict[str, str]:
    import joblib
    import scipy
    import sklearn

    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__, "joblib": joblib.__version__}


def _json_default(value: Any) -> Any:
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if value is pd.NaT:
        return None
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    raise TypeError(f"Not JSON serialisable: {type(value)}")


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=_json_default), encoding="utf-8")


# --------------------------------------------------------------------------- analysis specification

@dataclass(frozen=True)
class Spec:
    """One analysis pass over a set of splits."""

    name: str
    categorical: tuple[str, ...]
    scale: str = "log"            # "log" (primary) or "raw" (sensitivity 3)
    selection: str = "grid"       # "grid" (primary) or "fixed_gb" (sensitivity 6)
    cqr: bool = True              # CQR + uncorrected QR (log scale only)
    seed: int = 0
    keep_models: bool = False     # retain B/C models for permutation importance


class WarningLog:
    def __init__(self) -> None:
        self.records: list[dict[str, Any]] = []

    def capture(self, stage: str, context: dict[str, Any], fn, *args, **kwargs):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = fn(*args, **kwargs)
        for w in caught:
            self.records.append({"stage": stage, **context, "category": w.category.__name__, "message": str(w.message)})
        return result


def _origin_outputs(tasks: pd.DataFrame, origin: Origin, config: dict[str, Any], spec: Spec, label: dict[str, Any]) -> dict[str, Any]:
    """Fit all conditions for one split and return calibration/test predictions and intervals."""
    models = config["models"]
    categorical = list(spec.categorical)
    seed, min_freq = spec.seed, int(models["encoder_min_frequency"])
    fit, cal, test = tasks.loc[origin.fit], tasks.loc[origin.calibration], tasks.loc[origin.test]
    log = WarningLog()
    context = {**label, "test_year": origin.test_year}

    point: dict[str, dict[str, np.ndarray]] = {"A": {"cal": cal["HoursEstimate"].to_numpy(float), "test": test["HoursEstimate"].to_numpy(float)}}
    a_star = log.capture("fit", {**context, "condition": "A_star"}, AStar(spec.scale).fit, fit)
    point["A_star"] = {"cal": a_star.predict(cal), "test": a_star.predict(test)}
    selections, cv_records, fitted = {}, {}, {}
    for condition, include_estimate in (("B", False), ("C", True)):
        if spec.selection == "fixed_gb":
            selection = Selection("gradient_boosting", dict(models["quantile_gradient_boosting"]))
        else:
            selection = log.capture(
                "tuning", {**context, "condition": condition}, select_model, fit, categorical, include_estimate,
                models["candidate_grids"], n_splits=int(models["inner_time_series_folds"]), seed=seed,
                min_frequency=min_freq, scale=spec.scale,
            )
        model = MLCondition(selection, categorical, include_estimate, seed=seed, min_frequency=min_freq, scale=spec.scale)
        model = log.capture("fit", {**context, "condition": condition}, model.fit, fit)
        point[condition] = {"cal": model.predict(cal), "test": model.predict(test)}
        selections[condition] = {"model": selection.model_name, "params": selection.params}
        cv_records[condition] = selection.cv_records
        if spec.keep_models:
            fitted[condition] = model

    intervals: dict[tuple[str, str, float], tuple[np.ndarray, np.ndarray]] = {}
    calibration_rows: list[dict[str, Any]] = []
    y_cal = cal["HoursActual"].to_numpy(float)
    for coverage in (float(c) for c in config["intervals"]["coverages"]):
        for condition in CONDITION_ORDER:
            if spec.scale == "log":
                lo, hi, info = log_split_conformal(y_cal, point[condition]["cal"], point[condition]["test"], coverage=coverage)
                method = "split_conformal_log"
            else:
                lo, hi, info = split_conformal_intervals(y_cal, point[condition]["cal"], point[condition]["test"], coverage=coverage)
                method = "split_conformal_hours"
            intervals[(condition, method, coverage)] = (lo, hi)
            calibration_rows.append({**context, "condition": condition, "method": method, **info})
        if not (spec.cqr and spec.scale == "log"):
            continue
        for condition in CQR_CONDITIONS:
            if condition == "A_star":
                pair = QuantilePair("linear_estimate", coverage, seed=seed)
            else:
                pair = QuantilePair("gradient_boosting", coverage, categorical=categorical, include_estimate=condition == "C",
                                    gb_params=models["quantile_gradient_boosting"], seed=seed, min_frequency=min_freq)
            pair = log.capture("quantile_fit", {**context, "condition": condition}, pair.fit, fit)
            cal_lo, cal_hi, cal_cross = pair.predict_log(cal)
            test_lo, test_hi, test_cross = pair.predict_log(test)
            intervals[(condition, "quantile_regression_log", coverage)] = (np.exp(test_lo), np.exp(test_hi))
            lo, hi, info = log_cqr(y_cal, cal_lo, cal_hi, test_lo, test_hi, coverage=coverage)
            intervals[(condition, "cqr_log", coverage)] = (lo, hi)
            calibration_rows.append({**context, "condition": condition, "method": "cqr_log", **info,
                                     "crossing_calibration": cal_cross, "crossing_test": test_cross})
    return {
        "label": label, "origin": origin, "point": point, "intervals": intervals, "selections": selections,
        "cv_records": cv_records, "a_star": a_star.coefficients(), "calibration_rows": calibration_rows,
        "fit_target_range": (float(fit["HoursActual"].min()), float(fit["HoursActual"].max())),
        "fit_target_median": float(fit["HoursActual"].median()), "warnings": log.records, "models": fitted,
    }


def _run_jobs(jobs: list[tuple], n_jobs: int) -> list[dict[str, Any]]:
    if n_jobs == 1 or len(jobs) <= 1:
        return [_origin_outputs(*job) for job in jobs]
    return Parallel(n_jobs=n_jobs, backend="loky")(delayed(_origin_outputs)(*job) for job in jobs)


def _assemble(tasks: pd.DataFrame, outputs: list[dict[str, Any]]) -> pd.DataFrame:
    frames = []
    for out in outputs:
        origin = out["origin"]
        test, fit = tasks.loc[origin.test], tasks.loc[origin.fit]
        frame = pd.DataFrame({
            "TaskNumber": origin.test, "stratum": origin.test_year, "ProjectCode": test["ProjectCode"].to_numpy(),
            "actual": test["HoursActual"].to_numpy(float),
            "strict_timing": (test["EstimateOn"] < test["StartedOn"]).to_numpy(),
            "seen_project": test["ProjectCode"].isin(set(fit["ProjectCode"])).to_numpy(),
            "fit_target_median": out["fit_target_median"], "fit_target_min": out["fit_target_range"][0],
            "fit_target_max": out["fit_target_range"][1],
        })
        for key, value in out["label"].items():
            frame[key] = value
        for condition in CONDITION_ORDER:
            frame[f"pred_{condition}"] = out["point"][condition]["test"]
        for (condition, method, coverage), (lo, hi) in out["intervals"].items():
            tag = f"{condition}__{method}__{int(round(coverage * 100))}"
            frame[f"lower__{tag}"] = lo
            frame[f"upper__{tag}"] = hi
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def integrity_checks(predictions: pd.DataFrame, expected_ids: np.ndarray) -> dict[str, Any]:
    numeric = predictions.select_dtypes(include=[np.number]).drop(columns=["stratum"], errors="ignore")
    lower_cols = [c for c in predictions.columns if c.startswith("lower__")]
    checks = {
        "all_finite": bool(np.isfinite(numeric.to_numpy(float)).all()),
        "intervals_ordered": all(bool((predictions[c] <= predictions[c.replace("lower__", "upper__")]).all()) for c in lower_cols),
        "point_predictions_positive": all(bool((predictions[f"pred_{c}"] > 0).all()) for c in CONDITION_ORDER),
        "conditions_paired_same_tasks_same_order": bool(np.array_equal(predictions["TaskNumber"].to_numpy(), expected_ids)),
        "test_tasks_unique": bool(predictions["TaskNumber"].is_unique),
        "n_test_tasks": int(len(predictions)),
        "n_interval_columns": len(lower_cols),
    }
    checks["passed"] = all(v for v in checks.values() if isinstance(v, bool))
    return checks


# --------------------------------------------------------------------------- held-out summaries (full mode only)

def point_summary(frame: pd.DataFrame, group: str) -> list[dict[str, Any]]:
    rows = []
    for condition in CONDITION_ORDER:
        err = frame["actual"] - frame[f"pred_{condition}"]
        rows.append({
            "group": group, "condition": condition, "n": int(len(frame)), "mae": float(err.abs().mean()),
            "rmse": float(np.sqrt((err ** 2).mean())), "mdae": float(err.abs().median()),
            "mean_abs_log_error": float(absolute_log_error(frame["actual"], frame[f"pred_{condition}"]).mean()),
        })
    return rows


def interval_summary(frame: pd.DataFrame, group: str) -> list[dict[str, Any]]:
    rows = []
    for col in [c for c in frame.columns if c.startswith("lower__")]:
        condition, method, level = col.removeprefix("lower__").split("__")
        coverage = int(level) / 100
        lo, hi, y = frame[col], frame[col.replace("lower__", "upper__")], frame["actual"]
        width = hi - lo
        score = width + (2 / (1 - coverage)) * ((lo - y).clip(lower=0) + (y - hi).clip(lower=0))
        rows.append({
            "group": group, "condition": condition, "method": method, "nominal_coverage": coverage, "n": int(len(frame)),
            "picp": float(((y >= lo) & (y <= hi)).mean()), "mpiw": float(width.mean()),
            "nmiw": float((width / frame["fit_target_median"]).mean()), "interval_score": float(score.mean()),
        })
    return rows


def _summaries_by_stratum(frame: pd.DataFrame, prefix: str = "") -> tuple[list[dict], list[dict]]:
    points, intervals = point_summary(frame, f"{prefix}pooled"), interval_summary(frame, f"{prefix}pooled")
    for stratum, part in frame.groupby("stratum"):
        points += point_summary(part, f"{prefix}stratum_{stratum}")
        intervals += interval_summary(part, f"{prefix}stratum_{stratum}")
    return points, intervals


def contrast(frame: pd.DataFrame, reference: str, challenger: str, loss: str, config: dict[str, Any]) -> dict[str, Any]:
    if loss == "absolute_error":
        ref = (frame["actual"] - frame[f"pred_{reference}"]).abs().to_numpy()
        cha = (frame["actual"] - frame[f"pred_{challenger}"]).abs().to_numpy()
    else:
        ref = absolute_log_error(frame["actual"], frame[f"pred_{reference}"])
        cha = absolute_log_error(frame["actual"], frame[f"pred_{challenger}"])
    d = ref - cha
    inf = config["inference"]
    n_boot, seed = int(inf["bootstrap_resamples"]), int(inf["bootstrap_seed"])
    strata = frame["stratum"].to_numpy()
    boot = stratified_bootstrap_mean(d, strata, n_resamples=n_boot, seed=seed, confidence=float(inf["confidence"]))
    # Two-sided bootstrap p-value from the same resample stream (used only for the Holm family).
    rng = np.random.default_rng(seed)
    totals = np.zeros(n_boot)
    for value in np.unique(strata):
        idx = np.flatnonzero(strata == value)
        totals += d[idx][rng.integers(0, len(idx), size=(n_boot, len(idx)))].sum(axis=1)
    means = totals / len(d)
    p_boot = float(min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean())))
    return {"reference": reference, "challenger": challenger, "loss": loss, "sign": "positive favours challenger",
            "bootstrap": boot, "bootstrap_p_two_sided": p_boot, "wilcoxon": wilcoxon_two_sided(d)}


def primary_inference(predictions: pd.DataFrame, config: dict[str, Any]) -> dict[str, Any]:
    inf = config["inference"]
    primary = contrast(predictions, "A_star", "C", "absolute_error", config)
    clusters = predictions["ProjectCode"].astype(str) + "|" + predictions["stratum"].astype(str)
    d = ((predictions["actual"] - predictions["pred_A_star"]).abs() - (predictions["actual"] - predictions["pred_C"]).abs()).to_numpy()
    primary["cluster_bootstrap_robustness"] = cluster_bootstrap_mean(
        d, clusters.to_numpy(), predictions["stratum"].to_numpy(), n_resamples=int(inf["bootstrap_resamples"]),
        seed=int(inf["bootstrap_seed"]), confidence=float(inf["confidence"]))
    primary["decision"] = decision(primary["bootstrap"]["ci_low"], primary["bootstrap"]["ci_high"])
    key_secondary = [contrast(predictions, "A", "C", "absolute_error", config),
                     contrast(predictions, "A_star", "C", "absolute_log_error", config)]
    for item, p_adj in zip(key_secondary, holm_adjust([c["bootstrap_p_two_sided"] for c in key_secondary])):
        item["holm_adjusted_bootstrap_p"] = float(p_adj)
    descriptive = [contrast(predictions, "A", "B", "absolute_error", config),
                   contrast(predictions, "A_star", "B", "absolute_error", config)]
    return {"primary": primary, "key_secondary": key_secondary, "descriptive": descriptive}


def diagnostics(predictions: pd.DataFrame) -> dict[str, Any]:
    result = {}
    for condition in CONDITION_ORDER:
        pred = predictions[f"pred_{condition}"]
        outside = (pred < 0.5 * predictions["fit_target_min"]) | (pred > 2 * predictions["fit_target_max"])
        result[condition] = {"min": float(pred.min()), "median": float(pred.median()), "p95": float(pred.quantile(0.95)),
                             "max": float(pred.max()), "outside_half_min_to_double_max_of_fit_target": int(outside.sum())}
    actual = predictions["actual"]
    result["actual"] = {"min": float(actual.min()), "median": float(actual.median()), "p95": float(actual.quantile(0.95)), "max": float(actual.max())}
    return result


# --------------------------------------------------------------------------- orchestration

def _integrity_reference(integrity_run_dir: Path | None, fingerprint: dict[str, Any]) -> dict[str, Any]:
    if integrity_run_dir is None:
        raise PermissionError("Full mode requires --integrity-run pointing to a passed integrity run (protocol §13)")
    manifest_path = Path(integrity_run_dir) / "run_manifest.json"
    if not manifest_path.is_file():
        raise PermissionError(f"No integrity manifest at {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("mode") != "integrity" or not manifest.get("integrity_passed"):
        raise PermissionError("Referenced run is not a passed integrity run")
    for key, value in fingerprint.items():
        if manifest.get("fingerprint", {}).get(key) != value:
            raise PermissionError(f"Integrity run does not match this run on {key}")
    return {"run_id": manifest.get("run_id"), "path": str(integrity_run_dir)}


def run_study2(
    config: dict[str, Any],
    *,
    mode: str,
    repo_root: str | Path = ".",
    output_root: str | Path | None = None,
    integrity_run_dir: str | Path | None = None,
    components: list[str] | tuple[str, ...] | None = None,
    n_jobs: int = 1,
    verify_protocol: bool = True,
    verify_data_hashes: bool = True,
    require_clean_tree: bool = False,
) -> Path:
    if mode not in {"integrity", "full"}:
        raise ValueError("mode must be 'integrity' or 'full'")
    components = tuple(ALL_COMPONENTS if components is None else components)
    unknown = sorted(set(components) - set(ALL_COMPONENTS))
    if unknown:
        raise ValueError(f"Unknown components: {unknown}")
    if "primary" not in components:
        raise ValueError("The primary component is always required")
    components = tuple(c for c in ALL_COMPONENTS if c in components)  # canonical order
    repo = Path(repo_root)
    data_cfg, models_cfg = config["data"], config["models"]

    protocol_hash = None
    if verify_protocol:
        protocol_hash = text_sha256(repo / config["protocol"])
        if protocol_hash != config["protocol_sha256"]:
            raise ValueError("Protocol file hash does not match the locked hash in the config")
    git = git_state(repo)
    if require_clean_tree and git["dirty"]:
        raise RuntimeError("Working tree has uncommitted changes to tracked files")

    tasks, load_meta = load_sip_tasks(
        repo / data_cfg["task_info"], repo / data_cfg["dates"],
        task_info_sha256=data_cfg["task_info_sha256"] if verify_data_hashes else None,
        dates_sha256=data_cfg["dates_sha256"] if verify_data_hashes else None,
        task_info_encoding=data_cfg.get("task_info_encoding", "cp1252"), date_format=data_cfg.get("date_format", "%d-%b-%y"),
    )
    pop_cfg = config["population"]
    population = apply_population(tasks, keep_statuses=pop_cfg["keep_statuses"], timing_rule=pop_cfg["timing_rule"],
                                  require_started_on=pop_cfg.get("require_started_on", True))
    pop = population.tasks
    origins = rolling_origins(pop, config["design"]["test_years"])

    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()
    fingerprint = {"task_info_sha256": load_meta["task_info_sha256"], "dates_sha256": load_meta["dates_sha256"],
                   "protocol_sha256": protocol_hash, "config_sha256": config_hash, "code_commit": git["commit"],
                   "code_dirty": git["dirty"], "components": list(components)}
    integrity_ref = _integrity_reference(Path(integrity_run_dir) if integrity_run_dir else None, fingerprint) if mode == "full" else None

    seed = int(models_cfg["random_seed"])
    primary_cats = tuple(config["variables"]["primary_categorical"])
    primary_spec = Spec("primary", primary_cats, seed=seed, keep_models="importance" in components)

    # ---- build every (analysis, split) job
    jobs: list[tuple] = [(pop, o, config, primary_spec, {"analysis": "primary"}) for o in origins]
    split_sets: dict[str, list[Origin]] = {"primary": origins}
    if "project_grouped" in components:
        grouped = project_grouped_splits(pop, n_folds=5, seed=seed)
        split_sets["project_grouped"] = grouped
        jobs += [(pop, o, config, replace(primary_spec, name="project_grouped", keep_models=False), {"analysis": "project_grouped"}) for o in grouped]
    if "raw_hours" in components:
        jobs += [(pop, o, config, replace(primary_spec, name="raw_hours", scale="raw", cqr=False, keep_models=False), {"analysis": "raw_hours"}) for o in origins]
    if "extended_predictors" in components:
        extended = primary_cats + tuple(config["variables"]["sensitivity_categorical"])
        jobs += [(pop, o, config, replace(primary_spec, name="extended_predictors", categorical=extended, keep_models=False), {"analysis": "extended_predictors"}) for o in origins]
    if "fixed_learner" in components:
        jobs += [(pop, o, config, replace(primary_spec, name="fixed_learner", selection="fixed_gb", keep_models=False), {"analysis": "fixed_learner"}) for o in origins]
    if "training_size" in components:
        ts = config["training_size"]
        for fraction in ts["fractions"]:
            for sub_seed in ts["seeds"]:
                for o in origins:
                    jobs.append((pop, subsample_fit(o, fraction=float(fraction), seed=int(sub_seed)), config,
                                 replace(primary_spec, name="training_size", keep_models=False),
                                 {"analysis": "training_size", "fit_fraction": float(fraction), "subsample_seed": int(sub_seed)}))
    if "seed_diagnostics" in components:
        for diag_seed in models_cfg["diagnostic_seeds"]:
            jobs += [(pop, o, config, replace(primary_spec, name="seed_diagnostics", seed=int(diag_seed), keep_models=False),
                      {"analysis": "seed_diagnostics", "model_seed": int(diag_seed)}) for o in origins]

    outputs = _run_jobs(jobs, n_jobs)

    # ---- group outputs into prediction frames per analysis variant
    def key_of(label: dict[str, Any]) -> tuple:
        return tuple(sorted(label.items()))

    grouped_outputs: dict[tuple, list[dict[str, Any]]] = {}
    for out in outputs:
        grouped_outputs.setdefault(key_of(out["label"]), []).append(out)
    frames: dict[tuple, pd.DataFrame] = {k: _assemble(pop, v) for k, v in grouped_outputs.items()}
    checks: dict[str, Any] = {}
    for key, frame in frames.items():
        outs = grouped_outputs[key]
        expected = np.concatenate([o["origin"].test for o in outs])
        checks["|".join(f"{a}={b}" for a, b in key)] = integrity_checks(frame, expected)
    primary_key = key_of({"analysis": "primary"})
    predictions = frames[primary_key]

    importance = None
    if "importance" in components:
        reps = 20
        rows = []
        for out in grouped_outputs[primary_key]:
            test = pop.loc[out["origin"].test]
            for condition, model in out["models"].items():
                table = permutation_importance_hours(model, test, repetitions=reps, seed=seed)
                table.insert(0, "condition", condition)
                table.insert(0, "test_year", out["origin"].test_year)
                rows.append(table)
        importance = pd.concat(rows, ignore_index=True)
        checks["importance"] = {"all_finite": bool(np.isfinite(importance[["importance_mean", "importance_std"]].to_numpy()).all())}
        checks["importance"]["passed"] = checks["importance"]["all_finite"]
    all_passed = all(c["passed"] for c in checks.values())

    # ---- write integrity artefacts
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_id = f"{config['outputs']['run_id_prefix']}-{mode}-{stamp}"
    root = Path(output_root) if output_root is not None else repo / config["outputs"]["root"]
    run_dir = root / run_id
    run_dir.mkdir(parents=True, exist_ok=False)

    pd.DataFrame(population.flow).to_csv(run_dir / "sample_flow.csv", index=False)
    count_rows, member_rows = [], []
    for design, splits in split_sets.items():
        for o in splits:
            seen = pop.loc[o.test, "ProjectCode"].isin(set(pop.loc[o.fit, "ProjectCode"]))
            count_rows.append({"design": design, "stratum": o.test_year, "origin_date": o.origin_date, **o.counts(),
                               "test_unseen_project": int((~seen).sum()),
                               "test_strict_timing": int((pop.loc[o.test, "EstimateOn"] < pop.loc[o.test, "StartedOn"]).sum())})
            member_rows += [{"design": design, "stratum": o.test_year, "set": name, "TaskNumber": int(t)}
                            for name, ids in (("fit", o.fit), ("calibration", o.calibration), ("test", o.test)) for t in ids]
    pd.DataFrame(count_rows).to_csv(run_dir / "origin_counts.csv", index=False)
    pd.DataFrame(member_rows).to_csv(run_dir / "origin_membership.csv", index=False)
    _write_json(run_dir / "model_selection.json", [
        {**out["label"], "stratum": out["origin"].test_year, "fit_count": len(out["origin"].fit), "selected": out["selections"],
         "a_star_coefficients": out["a_star"], "inner_cv": out["cv_records"]} for out in outputs])
    pd.DataFrame([row for out in outputs for row in out["calibration_rows"]]).to_csv(run_dir / "calibration.csv", index=False)
    warning_records = [w for out in outputs for w in out["warnings"]]
    _write_json(run_dir / "warning_records.json", warning_records)
    _write_json(run_dir / "integrity_checks.json", {"passed": all_passed, "by_analysis": checks})
    written = list(INTEGRITY_FILES[1:])

    # ---- held-out outputs (full mode only)
    if mode == "full":
        if not all_passed:
            raise RuntimeError("Integrity checks failed in full mode; held-out outputs not written")
        predictions.to_csv(run_dir / "predictions.csv", index=False)
        points, intervals_rows = _summaries_by_stratum(predictions)
        pd.DataFrame(points).to_csv(run_dir / "point_metrics.csv", index=False)
        pd.DataFrame(intervals_rows).to_csv(run_dir / "interval_metrics.csv", index=False)
        _write_json(run_dir / "inference.json", primary_inference(predictions, config))
        _write_json(run_dir / "diagnostics.json", diagnostics(predictions))
        written += list(HELD_OUT_FILES)

        sens_points, sens_intervals, sens_contrasts = [], [], []
        variants: dict[str, pd.DataFrame] = {}
        if "strict_timing" in components:
            variants["strict_timing"] = predictions[predictions["strict_timing"]]
        if "seen_projects" in components:
            variants["seen_projects"] = predictions[predictions["seen_project"]]
        for name in REFIT_SENSITIVITIES:
            if name in components:
                variants[name] = frames[key_of({"analysis": name})]
        for name, frame in variants.items():
            if len(frame) == 0:
                sens_contrasts.append({"analysis": name, "note": "no test tasks"})
                continue
            p, i = _summaries_by_stratum(frame, prefix=f"{name}|")
            sens_points += p
            sens_intervals += i
            sens_contrasts.append({"analysis": name, "label": "sensitivity (descriptive)",
                                   "primary_contrast": contrast(frame, "A_star", "C", "absolute_error", config)})
            frame.to_csv(run_dir / f"sensitivity_{name}_predictions.csv", index=False)
            written.append(f"sensitivity_{name}_predictions.csv")
        if variants:
            pd.DataFrame(sens_points).to_csv(run_dir / "sensitivity_point_metrics.csv", index=False)
            pd.DataFrame(sens_intervals).to_csv(run_dir / "sensitivity_interval_metrics.csv", index=False)
            _write_json(run_dir / "sensitivity_contrasts.json", sens_contrasts)
            written += ["sensitivity_point_metrics.csv", "sensitivity_interval_metrics.csv", "sensitivity_contrasts.json"]

        if "training_size" in components:
            ts_points, ts_intervals = [], []
            for key, frame in frames.items():
                label = dict(key)
                if label.get("analysis") != "training_size":
                    continue
                tag = f"fraction={label['fit_fraction']}|seed={label['subsample_seed']}|"
                p, i = _summaries_by_stratum(frame, prefix=tag)
                ts_points += [{**r, "fit_fraction": label["fit_fraction"], "subsample_seed": label["subsample_seed"]} for r in p]
                ts_intervals += [{**r, "fit_fraction": label["fit_fraction"], "subsample_seed": label["subsample_seed"]} for r in i]
            pd.DataFrame(ts_points).to_csv(run_dir / "training_size_point_metrics.csv", index=False)
            pd.DataFrame(ts_intervals).to_csv(run_dir / "training_size_interval_metrics.csv", index=False)
            written += ["training_size_point_metrics.csv", "training_size_interval_metrics.csv"]

        if importance is not None:
            importance.to_csv(run_dir / "permutation_importance.csv", index=False)
            _write_json(run_dir / "importance_stability.json", importance_stability(importance))
            written += ["permutation_importance.csv", "importance_stability.json"]

        if "seed_diagnostics" in components:
            rows = []
            for key, frame in frames.items():
                label = dict(key)
                if label.get("analysis") != "seed_diagnostics":
                    continue
                c = contrast(frame, "A_star", "C", "absolute_error", config)
                rows.append({"model_seed": label["model_seed"], "estimate": c["bootstrap"]["estimate"],
                             "ci_low": c["bootstrap"]["ci_low"], "ci_high": c["bootstrap"]["ci_high"],
                             "decision": decision(c["bootstrap"]["ci_low"], c["bootstrap"]["ci_high"])})
            pd.DataFrame(rows).sort_values("model_seed").to_csv(run_dir / "seed_diagnostics.csv", index=False)
            written.append("seed_diagnostics.csv")

    manifest = {
        "run_id": run_id, "mode": mode, "created_utc": stamp, "study": config["study"], "protocol": config["protocol"],
        "components": list(components), "integrity_passed": bool(all_passed), "integrity_reference": integrity_ref,
        "fingerprint": fingerprint, "git": git, "packages": package_versions(), "argv": sys.argv, "n_jobs": n_jobs,
        "data": {**load_meta, "source": data_cfg["source"], "source_commit": data_cfg["source_commit"]},
        "attribution": data_cfg["attribution"].strip(), "population_flow": population.flow,
        "origins": [{"test_year": o.test_year, "origin_date": o.origin_date, **o.counts()} for o in origins],
        "seeds": {"model": seed, "bootstrap": config["inference"]["bootstrap_seed"]},
        "jobs": len(jobs), "warning_count": len(warning_records),
        "output_sha256": {name: sha256_file(run_dir / name) for name in written},
    }
    _write_json(run_dir / "run_manifest.json", manifest)
    return run_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Study 2 (SiP) under the locked protocol")
    parser.add_argument("--config", default="configs/study2/sip_v1.yaml")
    parser.add_argument("--mode", choices=["integrity", "full"], required=True)
    parser.add_argument("--integrity-run", help="Path to a passed integrity run (required for --mode full)")
    parser.add_argument("--components", nargs="+", choices=ALL_COMPONENTS, default=None,
                        help="Subset of components (default: all). Full mode must match its integrity run.")
    parser.add_argument("--n-jobs", type=int, default=1, help="Parallel worker processes across analysis splits")
    parser.add_argument("--require-clean-tree", action="store_true")
    args = parser.parse_args(argv)
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    try:
        run_dir = run_study2(config, mode=args.mode, integrity_run_dir=args.integrity_run, components=args.components,
                             n_jobs=args.n_jobs, require_clean_tree=args.require_clean_tree)
    except Exception as exc:  # noqa: BLE001
        print(f"Study 2 run failed: {exc}", file=sys.stderr)
        return 1
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
