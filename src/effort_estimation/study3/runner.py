"""Study 3 (CESAW) runner with the protocol §13 result-access rule.

Modes are as in Study 2:
- integrity: runs every requested component but writes only the manifest, counts, model
  selections, calibration ranks, warnings and integrity checks. No predictions, metrics,
  importance, inference or outcome-defined counts (sensitivity 9) are written.
- full: allowed only with a passed integrity run that has the same data, protocol, config,
  code commit, clean-tree flag and component list.

Components (protocol section in brackets): primary [§4-§8], annual_origins [§10.1],
project_grouped [§10.2], raw_hours [§10.3], history_predictors [§10.4],
seen_projects [§10.5], fixed_learner [§10.6], single_person [§10.7],
organisation_a [§10.8], plan_equals_actual [§10.9], training_size [§9],
importance [§11], seed_diagnostics [§12].

Run: ``python -m effort_estimation.study3.runner --config configs/study3/cesaw_v1.yaml --mode integrity``
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from typing import Any

import joblib
from joblib import Parallel, delayed, parallel_config
import numpy as np
import pandas as pd
import yaml

from ..intervals import split_conformal_intervals
from ..study2.conditions import AStar, Selection
from ..study2.design import Origin, project_grouped_splits, rolling_origins, subsample_fit
from ..study2.importance import importance_stability, permutation_importance_hours
from ..study2.inference import holm_adjust
from ..study2.intervals_log import absolute_log_error, log_cqr, log_split_conformal
from ..study2.runner import (
    WarningLog,
    _integrity_reference,
    _summaries_by_stratum,
    _write_json,
    diagnostics,
    git_state,
    interval_summary,
    package_versions,
    point_summary,
    text_sha256,
)
from ..study2.sip_data import sha256_file
from .cesaw_data import ROW_ID, apply_population, load_cesaw_tasks, plan_equals_actual
from .conditions import MLCondition, QuantilePair, select_model
from .design import q1_origins, quarterly_origins
from .inference import cluster_bootstrap_mean, decision, stratified_bootstrap_mean, wilcoxon_two_sided

CONDITION_ORDER = ("A", "A_star", "B", "C")
CQR_CONDITIONS = ("A_star", "B", "C")
ALL_COMPONENTS = (
    "primary",
    "annual_origins",
    "project_grouped",
    "raw_hours",
    "history_predictors",
    "seen_projects",
    "fixed_learner",
    "single_person",
    "organisation_a",
    "plan_equals_actual",
    "training_size",
    "importance",
    "seed_diagnostics",
)
SUBSET_SENSITIVITIES = ("seen_projects", "plan_equals_actual")   # primary models, restricted test rows
REFIT_SENSITIVITIES = ("annual_origins", "project_grouped", "raw_hours", "history_predictors", "fixed_learner",
                       "single_person", "organisation_a")
INTEGRITY_FILES = ("run_manifest.json", "sample_flow.csv", "origin_counts.csv", "origin_membership.csv",
                   "model_selection.json", "calibration.csv", "warning_records.json", "integrity_checks.json")
HELD_OUT_FILES = ("predictions.csv", "point_metrics.csv", "interval_metrics.csv", "organisation_point_metrics.csv",
                  "organisation_interval_metrics.csv", "plan_band_interval_metrics.csv", "inference.json", "diagnostics.json")
REQUIRED_CAVEAT = ("Comparisons of B with A or A* are biased against B if plans were corrected during work "
                   "(Gate 2 audit, section 1). The planned time is the tool's last recorded value.")


@dataclass(frozen=True)
class Spec:
    """One analysis pass over a set of splits (Study 2's Spec plus ``history``)."""

    name: str
    categorical: tuple[str, ...]
    scale: str = "log"
    selection: str = "grid"        # "grid" or "fixed_gb" (sensitivity 6)
    cqr: bool = True
    history: bool = False          # sensitivity 4
    seed: int = 0
    keep_models: bool = False


def _check_reuse(reuse: dict[str, Any], origin: Origin, spec: Spec) -> None:
    """Seed-free reuse is valid only for the same split under the primary specification."""
    ref = reuse["origin"]
    same_split = all(np.array_equal(getattr(ref, part), getattr(origin, part)) for part in ("fit", "calibration", "test"))
    if not same_split or reuse["spec"] != replace(spec, name="primary", seed=reuse["spec"].seed, keep_models=reuse["spec"].keep_models):
        raise ValueError("Seed-free reuse needs the primary output for the same split and specification")


def _without(record: dict[str, Any], keys: set[str]) -> dict[str, Any]:
    return {k: v for k, v in record.items() if k not in keys}


def _origin_outputs(tasks: pd.DataFrame, origin: Origin, config: dict[str, Any], spec: Spec, label: dict[str, Any],
                    reuse: dict[str, Any] | None = None) -> dict[str, Any]:
    """Fit all conditions for one split; return calibration/test predictions and intervals.

    Mirrors ``study2.runner._origin_outputs``. CQR is skipped when history features are
    used: the protocol fixes CQR inputs as the primary predictors only.

    ``reuse`` (seed diagnostics only): the primary output for the same split. Fits that do
    not depend on the seed are taken from it instead of being repeated: inner-CV errors of
    seed-free candidates and the CQR quantile models (histogram boosting for B and C,
    linear quantile regression for A*). Everything seed-dependent is refitted, so the
    output equals a full refit (tested).
    """
    models = config["models"]
    categorical = list(spec.categorical)
    seed, min_freq = spec.seed, int(models["encoder_min_frequency"])
    fit, cal, test = tasks.loc[origin.fit], tasks.loc[origin.calibration], tasks.loc[origin.test]
    log = WarningLog()
    context = {**label, "stratum": origin.test_year}
    if reuse is not None:
        _check_reuse(reuse, origin, spec)
        reuse_keys = {*reuse["label"], "stratum"}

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
                min_frequency=min_freq, scale=spec.scale, history=spec.history,
                cached_records=reuse["cv_records"][condition] if reuse is not None else None,
            )
        model = MLCondition(selection, categorical, include_estimate, seed=seed, min_frequency=min_freq, scale=spec.scale, history=spec.history)
        model = log.capture("fit", {**context, "condition": condition}, model.fit, fit)
        point[condition] = {"cal": model.predict(cal), "test": model.predict(test)}
        selections[condition] = {"model": selection.model_name, "params": selection.params}
        cv_records[condition] = selection.cv_records
        if spec.keep_models:
            fitted[condition] = model

    intervals: dict[tuple[str, str, float], tuple[np.ndarray, np.ndarray]] = {}
    calibration_rows: list[dict[str, Any]] = []
    cqr_parts: dict[tuple[str, float], dict[str, Any]] = {}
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
        if not (spec.cqr and spec.scale == "log" and not spec.history):
            continue
        for condition in CQR_CONDITIONS:
            if reuse is not None:
                part = reuse["cqr_parts"][(condition, coverage)]
                log.records += [{"stage": w["stage"], **context, **_without(w, {"stage", *reuse_keys})} for w in part["warnings"]]
            else:
                if condition == "A_star":
                    pair = QuantilePair("linear_estimate", coverage, seed=seed)
                else:
                    pair = QuantilePair("gradient_boosting", coverage, categorical=categorical, include_estimate=condition == "C",
                                        gb_params=models["quantile_gradient_boosting"], seed=seed, min_frequency=min_freq)
                n_warn = len(log.records)
                pair = log.capture("quantile_fit", {**context, "condition": condition}, pair.fit, fit)
                cal_lo, cal_hi, cal_cross = pair.predict_log(cal)
                test_lo, test_hi, test_cross = pair.predict_log(test)
                lo, hi, info = log_cqr(y_cal, cal_lo, cal_hi, test_lo, test_hi, coverage=coverage)
                part = {"quantile_regression_log": (np.exp(test_lo), np.exp(test_hi)), "cqr_log": (lo, hi),
                        "row": {"condition": condition, "method": "cqr_log", **info,
                                "crossing_calibration": cal_cross, "crossing_test": test_cross},
                        "warnings": [_without(w, set(context)) for w in log.records[n_warn:]]}
            cqr_parts[(condition, coverage)] = part
            intervals[(condition, "quantile_regression_log", coverage)] = part["quantile_regression_log"]
            intervals[(condition, "cqr_log", coverage)] = part["cqr_log"]
            calibration_rows.append({**context, **part["row"]})
    return {
        "spec": spec, "cqr_parts": cqr_parts,
        "label": label, "origin": origin, "point": point, "intervals": intervals, "selections": selections,
        "cv_records": cv_records, "a_star": a_star.coefficients(), "calibration_rows": calibration_rows,
        "fit_target_range": (float(fit["HoursActual"].min()), float(fit["HoursActual"].max())),
        "fit_target_median": float(fit["HoursActual"].median()), "warnings": log.records, "models": fitted,
    }


# --------------------------------------------------------------------------- checkpoints

def code_sha256(package_root: Path) -> str:
    """Hash of every Python source file in the package (covers uncommitted edits)."""
    digest = hashlib.sha256()
    for path in sorted(package_root.rglob("*.py")):
        digest.update(path.relative_to(package_root).as_posix().encode())
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def _ids_sha256(ids: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(np.asarray(ids, dtype=np.int64)).tobytes()).hexdigest()


class CheckpointStore:
    """One file per finished (analysis, split) job, so an interrupted run can resume.

    The directory name is a hash of everything that determines the outputs: data, protocol
    and config hashes, the mode, the package source code and the package versions. A job's
    file name adds its specification, label and split membership. A changed input therefore
    never reuses an old file. Files are written atomically; the directory is deleted when the
    run finishes. Checkpoints are working files of the runner, never results to inspect.
    """

    def __init__(self, root: Path, run_key: dict[str, Any]):
        self.run_hash = hashlib.sha256(json.dumps(run_key, sort_keys=True, default=str).encode()).hexdigest()
        self.directory = root / self.run_hash[:24]

    def path(self, job: tuple) -> Path:
        _, origin, _, spec, label, *rest = job
        key = {"spec": asdict(spec), "label": label, "reuse": bool(rest and rest[0] is not None),
               **{part: _ids_sha256(getattr(origin, part)) for part in ("fit", "calibration", "test")}}
        return self.directory / (hashlib.sha256(json.dumps(key, sort_keys=True, default=str).encode()).hexdigest()[:32] + ".joblib")

    def cleanup(self) -> None:
        shutil.rmtree(self.directory, ignore_errors=True)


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


def _run_jobs(jobs: list[tuple], n_jobs: int, store: CheckpointStore | None = None) -> list[dict[str, Any]]:
    paths = [store.path(job) if store is not None else None for job in jobs]
    if n_jobs == 1 or len(jobs) <= 1:
        return [_cached_job(job, path) for job, path in zip(jobs, paths)]
    # Cap each worker's native thread pools so workers x threads does not exceed the cores.
    with parallel_config(backend="loky", inner_max_num_threads=max(1, (os.cpu_count() or 1) // n_jobs)):
        return Parallel(n_jobs=n_jobs)(delayed(_cached_job)(job, path) for job, path in zip(jobs, paths))


def _assemble(tasks: pd.DataFrame, outputs: list[dict[str, Any]]) -> pd.DataFrame:
    frames = []
    for out in outputs:
        origin = out["origin"]
        test, fit = tasks.loc[origin.test], tasks.loc[origin.fit]
        frame = pd.DataFrame({
            ROW_ID: origin.test, "stratum": origin.test_year, "ProjectCode": test["ProjectCode"].to_numpy(),
            "Organisation": test["Organisation"].to_numpy(), "single_person": test["SinglePerson"].to_numpy(),
            "plan_hours": test["HoursEstimate"].to_numpy(float), "actual": test["HoursActual"].to_numpy(float),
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
        "conditions_paired_same_rows_same_order": bool(np.array_equal(predictions[ROW_ID].to_numpy(), expected_ids)),
        "test_rows_unique": bool(predictions[ROW_ID].is_unique),
        "n_test_rows": int(len(predictions)),
        "n_interval_columns": len(lower_cols),
    }
    checks["passed"] = all(v for v in checks.values() if isinstance(v, bool))
    return checks


# --------------------------------------------------------------------------- held-out summaries (full mode only)

def _losses(frame: pd.DataFrame, condition: str, loss: str) -> np.ndarray:
    if loss == "absolute_error":
        return (frame["actual"] - frame[f"pred_{condition}"]).abs().to_numpy(float)
    return absolute_log_error(frame["actual"], frame[f"pred_{condition}"])


def contrast(frame: pd.DataFrame, reference: str, challenger: str, loss: str, config: dict[str, Any]) -> dict[str, Any]:
    """Paired contrast: cluster bootstrap (primary method) plus row-level bootstrap and Wilcoxon."""
    d = _losses(frame, reference, loss) - _losses(frame, challenger, loss)
    inf = config["inference"]
    n_boot, seed, conf = int(inf["bootstrap_resamples"]), int(inf["bootstrap_seed"]), float(inf["confidence"])
    strata = frame["stratum"].to_numpy()
    clusters = (frame["ProjectCode"].astype(str) + "|" + frame["stratum"].astype(str)).to_numpy()
    return {
        "reference": reference, "challenger": challenger, "loss": loss, "sign": "positive favours challenger",
        "cluster_bootstrap": cluster_bootstrap_mean(d, clusters, strata, n_resamples=n_boot, seed=seed, confidence=conf),
        "row_bootstrap_comparison": stratified_bootstrap_mean(d, strata, n_resamples=n_boot, seed=seed, confidence=conf),
        "wilcoxon": wilcoxon_two_sided(d),
    }


def primary_inference(predictions: pd.DataFrame, config: dict[str, Any]) -> dict[str, Any]:
    primary = contrast(predictions, "A_star", "C", "absolute_error", config)
    primary["decision"] = decision(primary["cluster_bootstrap"]["ci_low"], primary["cluster_bootstrap"]["ci_high"])
    primary["decision_basis"] = "cluster_bootstrap (protocol §8)"
    key_secondary = [contrast(predictions, "A", "C", "absolute_error", config),
                     contrast(predictions, "A_star", "C", "absolute_log_error", config)]
    for item, p_adj in zip(key_secondary, holm_adjust([c["cluster_bootstrap"]["p_two_sided"] for c in key_secondary])):
        item["holm_adjusted_cluster_bootstrap_p"] = float(p_adj)
    descriptive = [contrast(predictions, "A", "B", "absolute_error", config),
                   contrast(predictions, "A_star", "B", "absolute_error", config)]
    return {"primary": primary, "key_secondary": key_secondary, "descriptive": descriptive, "caveat": REQUIRED_CAVEAT}


def _by_group(frame: pd.DataFrame, column: str, min_cell: int, prefix: str) -> tuple[list[dict], list[dict]]:
    points, intervals = [], []
    for value, part in frame.groupby(column, observed=True):
        if len(part) < min_cell:
            continue
        points += point_summary(part, f"{prefix}{value}")
        intervals += interval_summary(part, f"{prefix}{value}")
    return points, intervals


def plan_band(hours: pd.Series, edges: list[float]) -> pd.Series:
    """Planned-hours bands, e.g. edges [1, 2, 4, 8, 16] give <=1, 1-2, ..., >16 h."""
    bins = [-np.inf, *edges, np.inf]
    labels = [f"<={edges[0]:g}h"] + [f"{a:g}-{b:g}h" for a, b in zip(edges[:-1], edges[1:])] + [f">{edges[-1]:g}h"]
    return pd.cut(hours, bins=bins, labels=labels, right=True)


# --------------------------------------------------------------------------- orchestration

def _load(config: dict[str, Any], repo: Path, verify_data_hashes: bool) -> tuple[pd.DataFrame, list[dict[str, Any]], dict[str, Any]]:
    data_cfg = config["data"]
    tasks, meta = load_cesaw_tasks(
        repo / data_cfg["task_file"], repo / data_cfg["time_file"],
        task_sha256=data_cfg["task_file_sha256"] if verify_data_hashes else None,
        time_sha256=data_cfg["time_file_sha256"] if verify_data_hashes else None,
    )
    population = apply_population(tasks, min_start_year=int(config["population"]["min_start_year"]))
    return population.tasks, population.flow, meta


def run_study3(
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
    checkpoint_dir: str | Path | None = None,
    reuse_seed_free_fits: bool = True,
) -> Path:
    """Run Study 3. ``checkpoint_dir``: resume store for finished jobs (None = no checkpoints).
    ``reuse_seed_free_fits``: seed diagnostics reuse the primary's seed-free fits (identical
    outputs, tested); False refits everything."""
    if mode not in {"integrity", "full"}:
        raise ValueError("mode must be 'integrity' or 'full'")
    components = tuple(ALL_COMPONENTS if components is None else components)
    unknown = sorted(set(components) - set(ALL_COMPONENTS))
    if unknown:
        raise ValueError(f"Unknown components: {unknown}")
    if "primary" not in components:
        raise ValueError("The primary component is always required")
    components = tuple(c for c in ALL_COMPONENTS if c in components)
    repo = Path(repo_root)
    models_cfg, design_cfg = config["models"], config["design"]
    if models_cfg.get("gradient_boosting_implementation") != "histogram":
        raise ValueError("Study 3 code implements Amendment 1 (histogram gradient boosting); the config must say so")

    protocol_hash = None
    if verify_protocol:
        protocol_hash = text_sha256(repo / config["protocol"])
        if protocol_hash != config["protocol_sha256"]:
            raise ValueError("Protocol file hash does not match the locked hash in the config")
    git = git_state(repo)
    if require_clean_tree and git["dirty"]:
        raise RuntimeError("Working tree has uncommitted changes to tracked files")

    pop, flow, load_meta = _load(config, repo, verify_data_hashes)
    first, last = design_cfg["first_test_quarter"], design_cfg["last_test_quarter"]
    origins = quarterly_origins(pop, first, last)

    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()
    fingerprint = {"task_file_sha256": load_meta["task_sha256"], "time_file_sha256": load_meta["time_sha256"],
                   "protocol_sha256": protocol_hash, "config_sha256": config_hash, "code_commit": git["commit"],
                   "code_dirty": git["dirty"], "components": list(components)}
    integrity_ref = _integrity_reference(Path(integrity_run_dir) if integrity_run_dir else None, fingerprint) if mode == "full" else None

    seed = int(models_cfg["random_seed"])
    cats = tuple(config["variables"]["primary_categorical"])
    primary_spec = Spec("primary", cats, seed=seed, keep_models="importance" in components)
    plain = replace(primary_spec, keep_models=False)

    # ---- build every (analysis, split) job; each job carries the population it uses
    jobs: list[tuple] = [(pop, o, config, primary_spec, {"analysis": "primary"}) for o in origins]
    split_sets: dict[str, tuple[pd.DataFrame, list[Origin]]] = {"primary": (pop, origins)}

    def add(name: str, frame: pd.DataFrame, splits: list[Origin], spec: Spec, extra: dict[str, Any] | None = None) -> None:
        split_sets.setdefault(name, (frame, splits))
        jobs.extend((frame, o, config, spec, {"analysis": name, **(extra or {})}) for o in splits)

    if "annual_origins" in components:
        add("annual_origins", pop, rolling_origins(pop, design_cfg["annual_test_years"]), replace(plain, name="annual_origins"))
    if "project_grouped" in components:
        add("project_grouped", pop, project_grouped_splits(pop, n_folds=int(design_cfg["project_grouped_folds"]), seed=seed),
            replace(plain, name="project_grouped"))
    if "raw_hours" in components:
        add("raw_hours", pop, origins, replace(plain, name="raw_hours", scale="raw", cqr=False))
    if "history_predictors" in components:
        add("history_predictors", pop, origins, replace(plain, name="history_predictors", history=True))
    if "fixed_learner" in components:
        add("fixed_learner", pop, origins, replace(plain, name="fixed_learner", selection="fixed_gb"))
    if "single_person" in components:
        sub = pop[pop["SinglePerson"]]
        add("single_person", sub, quarterly_origins(sub, first, last), replace(plain, name="single_person"))
    if "organisation_a" in components:
        sub = pop[pop["Organisation"] == config["sensitivities"]["organisation_a"]]
        add("organisation_a", sub, quarterly_origins(sub, first, last), replace(plain, name="organisation_a"))
    if "training_size" in components:
        ts = config["training_size"]
        for fraction in ts["fractions"]:
            for sub_seed in ts["seeds"]:
                for o in q1_origins(origins):
                    jobs.append((pop, subsample_fit(o, fraction=float(fraction), seed=int(sub_seed)), config,
                                 replace(plain, name="training_size"),
                                 {"analysis": "training_size", "fit_fraction": float(fraction), "subsample_seed": int(sub_seed)}))
    store = None
    if checkpoint_dir is not None:
        store = CheckpointStore(Path(checkpoint_dir), {
            **_without(fingerprint, {"code_commit", "code_dirty", "components"}), "mode": mode,
            "code_sha256": code_sha256(Path(__file__).resolve().parents[1]), "packages": package_versions()})
    outputs = _run_jobs(jobs, n_jobs, store)

    # ---- seed diagnostics (phase 2): seed-free fits are reused from the primary outputs
    if "seed_diagnostics" in components:
        primary_by_stratum = {out["origin"].test_year: {k: v for k, v in out.items() if k != "models"}
                              for out in outputs[:len(origins)]}
        seed_jobs = []
        for diag_seed in models_cfg["diagnostic_seeds"]:
            seed_jobs.extend((pop, o, config, replace(plain, name="seed_diagnostics", seed=int(diag_seed)),
                              {"analysis": "seed_diagnostics", "model_seed": int(diag_seed)},
                              primary_by_stratum[o.test_year] if reuse_seed_free_fits else None) for o in origins)
        jobs += seed_jobs
        outputs += _run_jobs(seed_jobs, n_jobs, store)

    # ---- group outputs into prediction frames per analysis variant
    def key_of(label: dict[str, Any]) -> tuple:
        return tuple(sorted(label.items()))

    grouped_outputs: dict[tuple, list[dict[str, Any]]] = {}
    for job, out in zip(jobs, outputs):
        grouped_outputs.setdefault(key_of(out["label"]), []).append((job[0], out))
    frames = {k: pd.concat([_assemble(frame, [out]) for frame, out in v], ignore_index=True) for k, v in grouped_outputs.items()}
    checks: dict[str, Any] = {}
    for key, frame in frames.items():
        expected = np.concatenate([out["origin"].test for _, out in grouped_outputs[key]])
        checks["|".join(f"{a}={b}" for a, b in key)] = integrity_checks(frame, expected)
    primary_key = key_of({"analysis": "primary"})
    predictions = frames[primary_key]

    importance = None
    if "importance" in components:
        reps = int(config["importance"]["repetitions"])
        q1_codes = {o.test_year for o in q1_origins(origins)}
        rows = []
        for _, out in grouped_outputs[primary_key]:
            if out["origin"].test_year not in q1_codes:
                continue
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
                               "test_unseen_project": int((~seen).sum()), "test_single_person": int(test["SinglePerson"].sum()),
                               "test_organisations": "".join(sorted(test["Organisation"].unique()))})
            member_rows += [{"design": design, "stratum": o.test_year, "set": name, ROW_ID: int(t)}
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
        rep = config["reporting"]
        predictions.to_csv(run_dir / "predictions.csv", index=False)
        points, intervals_rows = _summaries_by_stratum(predictions)
        pd.DataFrame(points).to_csv(run_dir / "point_metrics.csv", index=False)
        pd.DataFrame(intervals_rows).to_csv(run_dir / "interval_metrics.csv", index=False)
        org_points, org_intervals = _by_group(predictions, "Organisation", int(rep["min_cell"]), "organisation_")
        pd.DataFrame(org_points).to_csv(run_dir / "organisation_point_metrics.csv", index=False)
        pd.DataFrame(org_intervals).to_csv(run_dir / "organisation_interval_metrics.csv", index=False)
        banded = predictions.assign(plan_band=plan_band(predictions["plan_hours"], list(rep["plan_band_edges"])))
        _, band_intervals = _by_group(banded, "plan_band", int(rep["min_cell"]), "plan_band_")
        pd.DataFrame(band_intervals).to_csv(run_dir / "plan_band_interval_metrics.csv", index=False)
        _write_json(run_dir / "inference.json", primary_inference(predictions, config))
        _write_json(run_dir / "diagnostics.json", diagnostics(predictions))
        written += list(HELD_OUT_FILES)

        sens_points, sens_intervals, sens_contrasts = [], [], []
        variants: dict[str, pd.DataFrame] = {}
        if "seen_projects" in components:
            variants["seen_projects"] = predictions[predictions["seen_project"]]
        if "plan_equals_actual" in components:
            equal = plan_equals_actual(pop.loc[predictions[ROW_ID].to_numpy()])
            variants["plan_equals_actual"] = predictions[~equal]
        for name in REFIT_SENSITIVITIES:
            if name in components:
                variants[name] = frames[key_of({"analysis": name})]
        for name, frame in variants.items():
            if len(frame) == 0:
                sens_contrasts.append({"analysis": name, "note": "no test rows"})
                continue
            p, i = _summaries_by_stratum(frame, prefix=f"{name}|")
            sens_points += p
            sens_intervals += i
            entry = {"analysis": name, "label": "sensitivity (descriptive)", "n_test_rows": int(len(frame)),
                     "primary_contrast": contrast(frame, "A_star", "C", "absolute_error", config)}
            if name == "plan_equals_actual":
                entry["label"] = "bounding sensitivity, defined using outcomes (protocol §10.9)"
                entry["rows_removed"] = int(len(predictions) - len(frame))
            sens_contrasts.append(entry)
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
                c = contrast(frame, "A_star", "C", "absolute_error", config)["cluster_bootstrap"]
                rows.append({"model_seed": label["model_seed"], "estimate": c["estimate"], "ci_low": c["ci_low"],
                             "ci_high": c["ci_high"], "decision": decision(c["ci_low"], c["ci_high"])})
            pd.DataFrame(rows).sort_values("model_seed").to_csv(run_dir / "seed_diagnostics.csv", index=False)
            written.append("seed_diagnostics.csv")

    manifest = {
        "run_id": run_id, "mode": mode, "created_utc": stamp, "study": config["study"], "protocol": config["protocol"],
        "components": list(components), "integrity_passed": bool(all_passed), "integrity_reference": integrity_ref,
        "fingerprint": fingerprint, "git": git, "packages": package_versions(), "argv": sys.argv, "n_jobs": n_jobs,
        "data": {**load_meta, "source": config["data"]["source"], "doi": config["data"]["doi"]},
        "attribution": config["data"]["attribution"].strip(), "caveat": REQUIRED_CAVEAT, "population_flow": flow,
        "origins": [{"stratum": o.test_year, "origin_date": o.origin_date, **o.counts()} for o in origins],
        "seeds": {"model": seed, "bootstrap": config["inference"]["bootstrap_seed"]},
        "jobs": len(jobs), "warning_count": len(warning_records),
        "seed_diagnostics_reuse_seed_free_fits": bool(reuse_seed_free_fits and "seed_diagnostics" in components),
        "output_sha256": {name: sha256_file(run_dir / name) for name in written},
    }
    _write_json(run_dir / "run_manifest.json", manifest)
    if store is not None:
        store.cleanup()
    return run_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Study 3 (CESAW) under the locked protocol")
    parser.add_argument("--config", default="configs/study3/cesaw_v1.yaml")
    parser.add_argument("--mode", choices=["integrity", "full"], required=True)
    parser.add_argument("--integrity-run", help="Path to a passed integrity run (required for --mode full)")
    parser.add_argument("--components", nargs="+", choices=ALL_COMPONENTS, default=None)
    parser.add_argument("--n-jobs", type=int, default=1, help="Parallel worker processes across analysis splits")
    parser.add_argument("--require-clean-tree", action="store_true")
    parser.add_argument("--no-checkpoint", action="store_true", help="Do not keep per-job checkpoints for resuming")
    args = parser.parse_args(argv)
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    try:
        run_dir = run_study3(config, mode=args.mode, integrity_run_dir=args.integrity_run, components=args.components,
                             n_jobs=args.n_jobs, require_clean_tree=args.require_clean_tree,
                             checkpoint_dir=None if args.no_checkpoint else Path(config["outputs"]["root"]) / "_checkpoints")
    except Exception as exc:  # noqa: BLE001
        print(f"Study 3 run failed: {exc}", file=sys.stderr)
        return 1
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
