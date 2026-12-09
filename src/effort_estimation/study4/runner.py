"""Study 4 (JOSSE) runner with the protocol §13 result-access rule.

Modes, as in Studies 2-3:
- integrity: runs every requested component but writes only the manifest, counts, model
  selections (including A_gate choices), calibration ranks, warnings and integrity checks.
  No predictions, metrics, importance or inference.
- full: allowed only with a passed integrity run with the same data, protocol, config,
  code commit, clean-tree flag and components.

Components (protocol section): primary [§4-§8]; population_s1, population_s2 [§2.2, §7];
completed_only [§10.1]; no_subtasks [§10.2]; not_logged_at_creation [§10.3];
class_a_training [§10.4]; exported_values [§10.5]; raw_hours [§10.6]; seen_projects [§10.7];
fixed_learner [§10.8]; project_grouped [§10.9]; apache_only [§10.10]; training_size [§9];
importance [§11]; seed_diagnostics [§12].

Run: ``python -m effort_estimation.study4.runner --config configs/study4/josse_v1.yaml --mode integrity``
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any

import joblib
import numpy as np
import pandas as pd
import yaml

from ..intervals import split_conformal_intervals
from ..study2.conditions import AStar, Selection
from ..study2.design import Origin, project_grouped_splits, subsample_fit
from ..study2.importance import importance_stability, permutation_importance_hours
from ..study2.inference import holm_adjust
from ..study2.intervals_log import absolute_log_error, log_cqr, log_split_conformal
from ..study2.runner import WarningLog, _integrity_reference, _write_json, git_state, package_versions, text_sha256
from ..study3.inference import cluster_bootstrap_mean, decision, stratified_bootstrap_mean, wilcoxon_two_sided
from ..study3.runner import CheckpointStore, code_sha256
from .conditions import CATEGORICAL, NUMERIC, AGate, AMed, MLCondition, QuantilePair, select_model
from .design import annual_origins
from .josse_data import ROW_ID, exported_values, load_josse_issues, noncompletion, sha256_file

CONDITION_ORDER = ("A", "A_star", "A_med", "A_gate", "B", "C")
CQR_CONDITIONS = ("A_star", "B", "C")
ALL_COMPONENTS = (
    "primary", "population_s1", "population_s2", "completed_only", "no_subtasks", "not_logged_at_creation",
    "class_a_training", "exported_values", "raw_hours", "seen_projects", "fixed_learner", "project_grouped",
    "apache_only", "training_size", "importance", "seed_diagnostics",
)
POPULATIONS = ("population_s1", "population_s2")
SUBSET_SENSITIVITIES = ("not_logged_at_creation", "seen_projects", "apache_only")
REFIT_SENSITIVITIES = ("completed_only", "no_subtasks", "class_a_training", "exported_values", "raw_hours",
                       "fixed_learner", "project_grouped")
REQUIRED_AMENDMENTS = (1,)
INTEGRITY_FILES = ("run_manifest.json", "sample_flow.csv", "origin_counts.csv", "origin_membership.csv",
                   "model_selection.json", "calibration.csv", "warning_records.json", "integrity_checks.json")
HELD_OUT_FILES = ("predictions.csv", "point_metrics.csv", "interval_metrics.csv", "family_point_metrics.csv",
                  "family_interval_metrics.csv", "estimate_bin_interval_metrics.csv", "inference.json",
                  "diagnostics.json", "a_gate_choices.csv")
REQUIRED_CAVEAT = ("The estimator's identity is unknown. Population P is a non-random subset of JOSSE: it lacks Spring "
                   "and the JBoss projects no longer publicly available (protocol §7).")
KEY_SECONDARY = (("A", "C", "absolute_error"), ("A_star", "C", "absolute_log_error"),
                 ("A_star", "A_med", "absolute_error"), ("A", "A_gate", "absolute_error"))


@dataclass(frozen=True)
class Spec:
    """One analysis pass over a set of splits."""

    name: str
    scale: str = "log"            # "log" or "raw" (sensitivity 6)
    selection: str = "grid"       # "grid" or "fixed_gb" (sensitivity 8)
    cqr: bool = True
    exported_test: bool = False   # sensitivity 5: test issues use exported values
    seed: int = 0
    keep_models: bool = False


def _origin_outputs(issues: pd.DataFrame, origin: Origin, config: dict[str, Any], spec: Spec, label: dict[str, Any]) -> dict[str, Any]:
    """Fit all six conditions for one split; return calibration/test predictions and intervals."""
    models = config["models"]
    cats, nums = list(CATEGORICAL), list(NUMERIC)
    seed, min_freq, n_splits = spec.seed, int(models["encoder_min_frequency"]), int(models["inner_time_series_folds"])
    fit, cal, test = issues.loc[origin.fit], issues.loc[origin.calibration], issues.loc[origin.test]
    if spec.exported_test:
        test = exported_values(test)
    log = WarningLog()
    context = {**label, "stratum": origin.test_year}

    point: dict[str, dict[str, np.ndarray]] = {"A": {"cal": cal["HoursEstimate"].to_numpy(float), "test": test["HoursEstimate"].to_numpy(float)}}
    a_star = log.capture("fit", {**context, "condition": "A_star"}, AStar(spec.scale).fit, fit)
    a_med = log.capture("fit", {**context, "condition": "A_med"}, AMed().fit, fit)
    a_gate = log.capture("fit", {**context, "condition": "A_gate"}, AGate(n_splits).fit, fit)
    for name, model in (("A_star", a_star), ("A_med", a_med), ("A_gate", a_gate)):
        point[name] = {"cal": model.predict(cal), "test": model.predict(test)}
    selections, cv_records, fitted = {}, {}, {}
    for condition, include_estimate in (("B", False), ("C", True)):
        if spec.selection == "fixed_gb":
            selection = Selection("gradient_boosting", dict(models["quantile_gradient_boosting"]))
        else:
            selection = log.capture("tuning", {**context, "condition": condition}, select_model, fit, cats, nums, include_estimate,
                                    models["candidate_grids"], n_splits=n_splits, seed=seed, min_frequency=min_freq, scale=spec.scale)
        model = MLCondition(selection, cats, nums, include_estimate, seed=seed, min_frequency=min_freq, scale=spec.scale)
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
                pair = QuantilePair("gradient_boosting", coverage, categorical=cats, numeric=nums, include_estimate=condition == "C",
                                    gb_params=models["quantile_gradient_boosting"], seed=seed, min_frequency=min_freq)
            pair = log.capture("quantile_fit", {**context, "condition": condition}, pair.fit, fit)
            cal_lo, cal_hi, cal_cross = pair.predict_log(cal)
            test_lo, test_hi, test_cross = pair.predict_log(test)
            lo, hi, info = log_cqr(y_cal, cal_lo, cal_hi, test_lo, test_hi, coverage=coverage)
            intervals[(condition, "quantile_regression_log", coverage)] = (np.exp(test_lo), np.exp(test_hi))
            intervals[(condition, "cqr_log", coverage)] = (lo, hi)
            calibration_rows.append({**context, "condition": condition, "method": "cqr_log", **info,
                                     "crossing_calibration": cal_cross, "crossing_test": test_cross})
    return {
        "spec": spec, "label": label, "origin": origin, "point": point, "intervals": intervals, "selections": selections,
        "cv_records": cv_records, "a_star": a_star.coefficients(), "a_med": a_med.coefficients(),
        "a_gate": {"choice": a_gate.choice_, "validation_mae": a_gate.validation_mae_},
        "calibration_rows": calibration_rows, "test_hours_estimate": test["HoursEstimate"].to_numpy(float),
        "fit_target_range": (float(fit["HoursActual"].min()), float(fit["HoursActual"].max())),
        "fit_target_median": float(fit["HoursActual"].median()), "warnings": log.records, "models": fitted,
    }


def _cached_job(job: tuple, path: Path | None) -> dict[str, Any]:
    if path is not None and path.exists():
        return joblib.load(path)
    out = _origin_outputs(*job)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".tmp{os.getpid()}")
        joblib.dump(out, tmp)
        os.replace(tmp, path)
    return out


def _run_jobs(jobs: list[tuple], store: CheckpointStore | None) -> list[dict[str, Any]]:
    return [_cached_job(job, store.path(job) if store is not None else None) for job in jobs]


def _assemble(issues: pd.DataFrame, out: dict[str, Any]) -> pd.DataFrame:
    origin = out["origin"]
    test, fit = issues.loc[origin.test], issues.loc[origin.fit]
    frame = pd.DataFrame({
        ROW_ID: origin.test, "IssueKey": test["IssueKey"].to_numpy(), "stratum": origin.test_year,
        "ProjectCode": test["ProjectCode"].to_numpy(), "Family": test["Family"].to_numpy(),
        "IsClassA": test["IsClassA"].to_numpy(), "FirstWorkWithin1h": test["FirstWorkWithin1h"].to_numpy(),
        "plan_hours": out["test_hours_estimate"], "actual": test["HoursActual"].to_numpy(float),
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
        frame[f"lower__{tag}"], frame[f"upper__{tag}"] = lo, hi
    return frame


def integrity_checks(predictions: pd.DataFrame, expected_ids: np.ndarray) -> dict[str, Any]:
    numeric = predictions.select_dtypes(include=[np.number]).drop(columns=["stratum"], errors="ignore")
    lower_cols = [c for c in predictions.columns if c.startswith("lower__")]
    checks = {
        "all_finite": bool(np.isfinite(numeric.to_numpy(float)).all()),
        "intervals_ordered": all(bool((predictions[c] <= predictions[c.replace("lower__", "upper__")]).all()) for c in lower_cols),
        "point_predictions_positive": all(bool((predictions[f"pred_{c}"] > 0).all()) for c in CONDITION_ORDER),
        "conditions_paired_same_rows_same_order": bool(np.array_equal(predictions[ROW_ID].to_numpy(), expected_ids)),
        "test_rows_unique": bool(predictions[ROW_ID].is_unique),
        "n_test_rows": int(len(predictions)),
        "n_interval_columns": len(lower_cols),
    }
    checks["passed"] = all(v for v in checks.values() if isinstance(v, bool))
    return checks


# --------------------------------------------------------------------------- held-out summaries (full mode only)

def point_summary(frame: pd.DataFrame, group: str) -> list[dict[str, Any]]:
    rows = []
    for condition in CONDITION_ORDER:
        err = frame["actual"] - frame[f"pred_{condition}"]
        rows.append({"group": group, "condition": condition, "n": int(len(frame)), "mae": float(err.abs().mean()),
                     "rmse": float(np.sqrt((err ** 2).mean())), "mdae": float(err.abs().median()),
                     "mean_abs_log_error": float(absolute_log_error(frame["actual"], frame[f"pred_{condition}"]).mean())})
    return rows


def interval_summary(frame: pd.DataFrame, group: str) -> list[dict[str, Any]]:
    rows = []
    for col in [c for c in frame.columns if c.startswith("lower__")]:
        condition, method, level = col.removeprefix("lower__").split("__")
        coverage = int(level) / 100
        lo, hi, y = frame[col], frame[col.replace("lower__", "upper__")], frame["actual"]
        width = hi - lo
        score = width + (2 / (1 - coverage)) * ((lo - y).clip(lower=0) + (y - hi).clip(lower=0))
        rows.append({"group": group, "condition": condition, "method": method, "nominal_coverage": coverage, "n": int(len(frame)),
                     "picp": float(((y >= lo) & (y <= hi)).mean()), "mpiw": float(width.mean()),
                     "nmiw": float((width / frame["fit_target_median"]).mean()), "interval_score": float(score.mean())})
    return rows


def summaries_by_stratum(frame: pd.DataFrame, prefix: str = "") -> tuple[list[dict], list[dict]]:
    points, intervals = point_summary(frame, f"{prefix}pooled"), interval_summary(frame, f"{prefix}pooled")
    for stratum, part in frame.groupby("stratum"):
        points += point_summary(part, f"{prefix}stratum_{stratum}")
        intervals += interval_summary(part, f"{prefix}stratum_{stratum}")
    return points, intervals


def by_group(frame: pd.DataFrame, column: str, min_cell: int, prefix: str) -> tuple[list[dict], list[dict]]:
    points, intervals = [], []
    for value, part in frame.groupby(column, observed=True):
        if len(part) < min_cell:
            continue
        points += point_summary(part, f"{prefix}{value}")
        intervals += interval_summary(part, f"{prefix}{value}")
    return points, intervals


def estimate_bin(hours: pd.Series, edges: list[float]) -> pd.Series:
    bins = [-np.inf, *edges, np.inf]
    labels = [f"<={edges[0]:g}h"] + [f"{a:g}-{b:g}h" for a, b in zip(edges[:-1], edges[1:])] + [f">{edges[-1]:g}h"]
    return pd.cut(hours, bins=bins, labels=labels, right=True)


def _losses(frame: pd.DataFrame, condition: str, loss: str) -> np.ndarray:
    if loss == "absolute_error":
        return (frame["actual"] - frame[f"pred_{condition}"]).abs().to_numpy(float)
    return absolute_log_error(frame["actual"], frame[f"pred_{condition}"])


def contrast(frame: pd.DataFrame, reference: str, challenger: str, loss: str, config: dict[str, Any]) -> dict[str, Any]:
    """Paired contrast d = loss(reference) - loss(challenger); positive favours the challenger."""
    d = _losses(frame, reference, loss) - _losses(frame, challenger, loss)
    inf = config["inference"]
    n_boot, seed, conf = int(inf["bootstrap_resamples"]), int(inf["bootstrap_seed"]), float(inf["confidence"])
    strata = frame["stratum"].to_numpy()
    clusters = (frame["ProjectCode"].astype(str) + "|" + frame["stratum"].astype(str)).to_numpy()
    return {"reference": reference, "challenger": challenger, "loss": loss, "sign": "positive favours challenger",
            "cluster_bootstrap": cluster_bootstrap_mean(d, clusters, strata, n_resamples=n_boot, seed=seed, confidence=conf),
            "row_bootstrap_comparison": stratified_bootstrap_mean(d, strata, n_resamples=n_boot, seed=seed, confidence=conf),
            "wilcoxon": wilcoxon_two_sided(d)}


def inference_set(predictions: pd.DataFrame, config: dict[str, Any], *, label: str) -> dict[str, Any]:
    """Primary contrast, the four Holm-adjusted key secondaries, and descriptive B contrasts."""
    primary = contrast(predictions, "A_star", "C", "absolute_error", config)
    primary["decision"] = decision(primary["cluster_bootstrap"]["ci_low"], primary["cluster_bootstrap"]["ci_high"])
    primary["decision_basis"] = "cluster_bootstrap (protocol §8)"
    key_secondary = [contrast(predictions, r, c, loss, config) for r, c, loss in KEY_SECONDARY]
    for item, p_adj in zip(key_secondary, holm_adjust([c["cluster_bootstrap"]["p_two_sided"] for c in key_secondary])):
        item["holm_adjusted_cluster_bootstrap_p"] = float(p_adj)
    descriptive = [contrast(predictions, "A", "B", "absolute_error", config),
                   contrast(predictions, "A_star", "B", "absolute_error", config)]
    return {"label": label, "n_test": int(len(predictions)), "primary": primary, "key_secondary": key_secondary,
            "descriptive": descriptive, "caveat": REQUIRED_CAVEAT}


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

def check_amendments(config: dict[str, Any]) -> None:
    ids = {int(a["id"]) for a in config.get("amendments") or []}
    missing = [i for i in REQUIRED_AMENDMENTS if i not in ids]
    if missing:
        raise ValueError(f"The config must record Amendment(s) {missing}, which this code implements")


def build_splits(issues: pd.DataFrame, config: dict[str, Any], components: tuple[str, ...], seed: int) -> dict[str, tuple[pd.DataFrame, list[Origin]]]:
    """Every design's (issue frame, splits), keyed by analysis name."""
    years = list(config["design"]["test_years"])
    cal_size = int(config["design"]["calibration_size"])
    sens = config["sensitivities"]
    a = issues["IsClassA"].to_numpy()
    out = {"primary": (issues, annual_origins(issues, years, test_mask=a, calibration_size=cal_size))}
    if "population_s1" in components:
        out["population_s1"] = (issues, annual_origins(issues, years, test_mask=np.ones(len(issues), bool), calibration_size=cal_size))
    if "population_s2" in components:
        out["population_s2"] = (issues, annual_origins(issues, years, test_mask=issues["HasHistory"].to_numpy(), calibration_size=cal_size))
    if "completed_only" in components:
        sub = issues[~noncompletion(issues, sens["noncompletion_resolutions"])]
        out["completed_only"] = (sub, annual_origins(sub, years, test_mask=sub["IsClassA"].to_numpy(), calibration_size=cal_size))
    if "no_subtasks" in components:
        sub = issues[issues["IsSubtask"] == 0]
        out["no_subtasks"] = (sub, annual_origins(sub, years, test_mask=sub["IsClassA"].to_numpy(), calibration_size=cal_size))
    if "class_a_training" in components:
        out["class_a_training"] = (issues, annual_origins(
            issues, years, test_mask=a, pool_mask=a, calibration_size=None,
            calibration_fraction=float(sens["class_a_only_calibration_fraction"]), min_calibration=int(sens["class_a_only_min_calibration"])))
    for name in ("exported_values", "raw_hours", "fixed_learner"):
        if name in components:
            out[name] = out["primary"]
    if "project_grouped" in components:
        sub = issues[a]
        out["project_grouped"] = (sub, project_grouped_splits(sub, n_folds=int(config["design"]["project_grouped_folds"]), seed=seed))
    return out


def run_study4(
    config: dict[str, Any],
    *,
    mode: str,
    repo_root: str | Path = ".",
    output_root: str | Path | None = None,
    integrity_run_dir: str | Path | None = None,
    components: list[str] | tuple[str, ...] | None = None,
    verify_protocol: bool = True,
    verify_data_hashes: bool = True,
    require_clean_tree: bool = False,
    checkpoint_dir: str | Path | None = None,
    issues: pd.DataFrame | None = None,
) -> Path:
    """Run Study 4. ``issues`` (tests only): a pre-built issue frame instead of loading JOSSE."""
    if mode not in {"integrity", "full"}:
        raise ValueError("mode must be 'integrity' or 'full'")
    components = tuple(ALL_COMPONENTS if components is None else components)
    unknown = sorted(set(components) - set(ALL_COMPONENTS))
    if unknown:
        raise ValueError(f"Unknown components: {unknown}")
    if "primary" not in components:
        raise ValueError("The primary component is always required")
    components = tuple(c for c in ALL_COMPONENTS if c in components)
    check_amendments(config)
    repo = Path(repo_root)
    models_cfg = config["models"]
    if models_cfg.get("gradient_boosting_implementation") != "histogram":
        raise ValueError("Study 4 uses histogram gradient boosting (protocol §5.1); the config must say so")

    protocol_hash = None
    if verify_protocol:
        protocol_hash = text_sha256(repo / config["protocol"])
        if protocol_hash != config["protocol_sha256"]:
            raise ValueError("Protocol file hash does not match the locked hash in the config")
    git = git_state(repo)
    if require_clean_tree and git["dirty"]:
        raise RuntimeError("Working tree has uncommitted changes to tracked files")

    if issues is None:
        population, load_meta = load_josse_issues(config["data"], repo, verify_hashes=verify_data_hashes)
        issues, flow = population.issues, population.flow
    else:
        load_meta, flow = {"source": "supplied issue frame (tests)"}, [{"step": 0, "rule": "supplied", "issues": int(len(issues))}]

    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()
    fingerprint = {"data": {k: v for k, v in load_meta.items() if k.endswith("sha256")}, "protocol_sha256": protocol_hash,
                   "config_sha256": config_hash, "code_commit": git["commit"], "code_dirty": git["dirty"], "components": list(components)}
    integrity_ref = _integrity_reference(Path(integrity_run_dir) if integrity_run_dir else None, fingerprint) if mode == "full" else None

    seed = int(models_cfg["random_seed"])
    primary_spec = Spec("primary", seed=seed, keep_models="importance" in components)
    plain = replace(primary_spec, keep_models=False)
    split_sets = build_splits(issues, config, components, seed)
    origins = split_sets["primary"][1]

    specs = {"primary": primary_spec, "exported_values": replace(plain, name="exported_values", exported_test=True),
             "raw_hours": replace(plain, name="raw_hours", scale="raw", cqr=False),
             "fixed_learner": replace(plain, name="fixed_learner", selection="fixed_gb")}
    jobs: list[tuple] = []
    for name, (frame, splits) in split_sets.items():
        spec = specs.get(name, replace(plain, name=name))
        jobs += [(frame, o, config, spec, {"analysis": name}) for o in splits]
    if "training_size" in components:
        ts = config["training_size"]
        for fraction in ts["fractions"]:
            for sub_seed in ts["seeds"]:
                jobs += [(issues, subsample_fit(o, fraction=float(fraction), seed=int(sub_seed)), config, replace(plain, name="training_size"),
                          {"analysis": "training_size", "fit_fraction": float(fraction), "subsample_seed": int(sub_seed)}) for o in origins]
    if "seed_diagnostics" in components:
        for diag_seed in models_cfg["diagnostic_seeds"]:
            jobs += [(issues, o, config, replace(plain, name="seed_diagnostics", seed=int(diag_seed)),
                      {"analysis": "seed_diagnostics", "model_seed": int(diag_seed)}) for o in origins]

    store = None
    if checkpoint_dir is not None:
        store = CheckpointStore(Path(checkpoint_dir), {
            **{k: v for k, v in fingerprint.items() if k not in {"code_commit", "code_dirty", "components"}}, "mode": mode,
            "code_sha256": code_sha256(Path(__file__).resolve().parents[1]), "packages": package_versions()})
    outputs = _run_jobs(jobs, store)

    def key_of(label: dict[str, Any]) -> tuple:
        return tuple(sorted(label.items()))

    grouped: dict[tuple, list[tuple[pd.DataFrame, dict[str, Any]]]] = {}
    for job, out in zip(jobs, outputs):
        grouped.setdefault(key_of(out["label"]), []).append((job[0], out))
    frames = {k: pd.concat([_assemble(frame, out) for frame, out in v], ignore_index=True) for k, v in grouped.items()}
    checks: dict[str, Any] = {}
    for key, frame in frames.items():
        expected = np.concatenate([out["origin"].test for _, out in grouped[key]])
        checks["|".join(f"{a}={b}" for a, b in key)] = integrity_checks(frame, expected)
    primary_key = key_of({"analysis": "primary"})
    predictions = frames[primary_key]

    importance = None
    if "importance" in components:
        reps = int(config["importance"]["repetitions"])
        rows = []
        for frame_src, out in grouped[primary_key]:
            test = frame_src.loc[out["origin"].test]
            for condition, model in out["models"].items():
                table = permutation_importance_hours(model, test, repetitions=reps, seed=seed)
                table.insert(0, "condition", condition)
                table.insert(0, "test_year", out["origin"].test_year)
                rows.append(table)
        importance = pd.concat(rows, ignore_index=True)
        ok = bool(np.isfinite(importance[["importance_mean", "importance_std"]].to_numpy()).all())
        checks["importance"] = {"all_finite": ok, "passed": ok}
    all_passed = all(c["passed"] for c in checks.values())

    # ---- integrity artefacts
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_id = f"{config['outputs']['run_id_prefix']}-{mode}-{stamp}"
    root = Path(output_root) if output_root is not None else repo / config["outputs"]["root"]
    run_dir = root / run_id
    run_dir.mkdir(parents=True, exist_ok=False)

    pd.DataFrame(flow).to_csv(run_dir / "sample_flow.csv", index=False)
    count_rows, member_rows = [], []
    for design, (frame, splits) in split_sets.items():
        for o in splits:
            test = frame.loc[o.test]
            seen = test["ProjectCode"].isin(set(frame.loc[o.fit, "ProjectCode"]))
            count_rows.append({"design": design, "stratum": o.test_year, "origin_date": o.origin_date, **o.counts(),
                               "test_unseen_project": int((~seen).sum()), "test_class_a": int(test["IsClassA"].sum()),
                               "test_projects": int(test["ProjectCode"].nunique()),
                               "calibration_class_a": int(frame.loc[o.calibration, "IsClassA"].sum())})
            member_rows += [{"design": design, "stratum": o.test_year, "set": name, "IssueKey": k}
                            for name, ids in (("fit", o.fit), ("calibration", o.calibration), ("test", o.test))
                            for k in frame.loc[ids, "IssueKey"]]
    pd.DataFrame(count_rows).to_csv(run_dir / "origin_counts.csv", index=False)
    pd.DataFrame(member_rows).to_csv(run_dir / "origin_membership.csv", index=False)
    _write_json(run_dir / "model_selection.json", [
        {**out["label"], "stratum": out["origin"].test_year, "fit_count": len(out["origin"].fit), "selected": out["selections"],
         "a_star_coefficients": out["a_star"], "a_med_coefficients": out["a_med"], "a_gate": out["a_gate"],
         "inner_cv": out["cv_records"]} for out in outputs])
    pd.DataFrame([row for out in outputs for row in out["calibration_rows"]]).to_csv(run_dir / "calibration.csv", index=False)
    warning_records = [w for out in outputs for w in out["warnings"]]
    _write_json(run_dir / "warning_records.json", warning_records)
    _write_json(run_dir / "integrity_checks.json", {"passed": all_passed, "by_analysis": checks})
    written = list(INTEGRITY_FILES[1:])

    # ---- held-out outputs (full mode only)
    if mode == "full":
        if not all_passed:
            raise RuntimeError("Integrity checks failed in full mode; held-out outputs not written")
        rep = config["reporting"]
        min_cell = int(rep["min_cell"])
        predictions.to_csv(run_dir / "predictions.csv", index=False)
        points, interval_rows = summaries_by_stratum(predictions)
        pd.DataFrame(points).to_csv(run_dir / "point_metrics.csv", index=False)
        pd.DataFrame(interval_rows).to_csv(run_dir / "interval_metrics.csv", index=False)
        fam_points, fam_intervals = by_group(predictions, "Family", min_cell, "family_")
        pd.DataFrame(fam_points).to_csv(run_dir / "family_point_metrics.csv", index=False)
        pd.DataFrame(fam_intervals).to_csv(run_dir / "family_interval_metrics.csv", index=False)
        binned = predictions.assign(estimate_bin=estimate_bin(predictions["plan_hours"], list(rep["estimate_bin_edges"])))
        _, bin_intervals = by_group(binned, "estimate_bin", min_cell, "estimate_bin_")
        pd.DataFrame(bin_intervals).to_csv(run_dir / "estimate_bin_interval_metrics.csv", index=False)
        inference = {"P": inference_set(predictions, config, label="primary population P (protocol §8)")}
        for name in POPULATIONS:
            if name in components:
                inference[name] = inference_set(frames[key_of({"analysis": name})], config, label=f"{name} (descriptive, protocol §7)")
        _write_json(run_dir / "inference.json", inference)
        _write_json(run_dir / "diagnostics.json", diagnostics(predictions))
        pd.DataFrame([{"stratum": out["origin"].test_year, "choice": out["a_gate"]["choice"], **{f"validation_mae_{k}": v for k, v in out["a_gate"]["validation_mae"].items()}}
                      for _, out in grouped[primary_key]]).to_csv(run_dir / "a_gate_choices.csv", index=False)
        written += list(HELD_OUT_FILES)

        for name in POPULATIONS:
            if name in components:
                frame = frames[key_of({"analysis": name})]
                frame.to_csv(run_dir / f"{name}_predictions.csv", index=False)
                p, i = summaries_by_stratum(frame, prefix=f"{name}|")
                _, bi = by_group(frame.assign(estimate_bin=estimate_bin(frame["plan_hours"], list(rep["estimate_bin_edges"]))),
                                 "estimate_bin", min_cell, f"{name}|estimate_bin_")
                pd.DataFrame(p).to_csv(run_dir / f"{name}_point_metrics.csv", index=False)
                pd.DataFrame(i + bi).to_csv(run_dir / f"{name}_interval_metrics.csv", index=False)
                written += [f"{name}_predictions.csv", f"{name}_point_metrics.csv", f"{name}_interval_metrics.csv"]

        sens_points, sens_intervals, sens_contrasts = [], [], []
        variants: dict[str, pd.DataFrame] = {}
        if "not_logged_at_creation" in components:
            variants["not_logged_at_creation"] = predictions[~predictions["FirstWorkWithin1h"].astype(bool)]
        if "seen_projects" in components:
            variants["seen_projects"] = predictions[predictions["seen_project"]]
        if "apache_only" in components:
            variants["apache_only"] = predictions[predictions["Family"] == "Apache"]
        for name in REFIT_SENSITIVITIES:
            if name in components:
                variants[name] = frames[key_of({"analysis": name})]
        for name, frame in variants.items():
            if len(frame) == 0:
                sens_contrasts.append({"analysis": name, "note": "no test issues"})
                continue
            p, i = summaries_by_stratum(frame, prefix=f"{name}|")
            sens_points += p
            sens_intervals += i
            sens_contrasts.append({"analysis": name, "label": "sensitivity (descriptive)", "n_test": int(len(frame)),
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
                p, i = summaries_by_stratum(frame, prefix=tag)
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
                c = contrast(frame, "A_star", "C", "absolute_error", config)["cluster_bootstrap"]
                rows.append({"model_seed": label["model_seed"], "estimate": c["estimate"], "ci_low": c["ci_low"],
                             "ci_high": c["ci_high"], "decision": decision(c["ci_low"], c["ci_high"])})
            pd.DataFrame(rows).sort_values("model_seed").to_csv(run_dir / "seed_diagnostics.csv", index=False)
            written.append("seed_diagnostics.csv")

    manifest = {
        "run_id": run_id, "mode": mode, "created_utc": stamp, "study": config["study"], "protocol": config["protocol"],
        "amendments": config.get("amendments"), "components": list(components), "integrity_passed": bool(all_passed),
        "integrity_reference": integrity_ref, "fingerprint": fingerprint, "git": git, "packages": package_versions(),
        "argv": sys.argv, "data": {**load_meta, "source": config["data"]["source"]},
        "attribution": config["data"]["attribution"].strip(), "caveat": REQUIRED_CAVEAT, "population_flow": flow,
        "origins": [{"stratum": o.test_year, "origin_date": o.origin_date, **o.counts()} for o in origins],
        "seeds": {"model": seed, "bootstrap": config["inference"]["bootstrap_seed"]},
        "jobs": len(jobs), "warning_count": len(warning_records),
        "output_sha256": {name: sha256_file(run_dir / name) for name in written},
    }
    _write_json(run_dir / "run_manifest.json", manifest)
    if store is not None:
        store.cleanup()
    return run_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Study 4 (JOSSE) under the locked protocol")
    parser.add_argument("--config", default="configs/study4/josse_v1.yaml")
    parser.add_argument("--mode", choices=["integrity", "full"], required=True)
    parser.add_argument("--integrity-run", help="Path to a passed integrity run (required for --mode full)")
    parser.add_argument("--components", nargs="+", choices=ALL_COMPONENTS, default=None)
    parser.add_argument("--require-clean-tree", action="store_true")
    parser.add_argument("--no-checkpoint", action="store_true", help="Do not keep per-job checkpoints for resuming")
    args = parser.parse_args(argv)
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    try:
        run_dir = run_study4(config, mode=args.mode, integrity_run_dir=args.integrity_run, components=args.components,
                             require_clean_tree=args.require_clean_tree,
                             checkpoint_dir=None if args.no_checkpoint else Path(config["outputs"]["root"]) / "_checkpoints")
    except Exception as exc:  # noqa: BLE001
        print(f"Study 4 run failed: {exc}", file=sys.stderr)
        return 1
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
