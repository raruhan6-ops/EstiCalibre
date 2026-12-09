"""End-to-end Study 2 runner tests on synthetic SiP-shaped data (Gate 4)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from effort_estimation.study2.runner import ALL_COMPONENTS, HELD_OUT_FILES, INTEGRITY_FILES, run_study2, text_sha256

REPO = Path(__file__).resolve().parents[2]
PRIMARY_ONLY = ["primary"]


def _run(config, mode, **kwargs):
    kwargs.setdefault("components", PRIMARY_ONLY)
    return run_study2(config, mode=mode, repo_root=REPO, verify_data_hashes=False, **kwargs)


def test_locked_protocol_hash_matches_config():
    config = yaml.safe_load((REPO / "configs/study2/sip_v1.yaml").read_text(encoding="utf-8"))
    assert text_sha256(REPO / config["protocol"]) == config["protocol_sha256"]


def test_integrity_run_writes_no_held_out_outputs(small_config):
    run_dir = _run(small_config, "integrity", components=list(ALL_COMPONENTS))
    written = {p.name for p in run_dir.iterdir()}
    assert set(INTEGRITY_FILES) <= written
    held_out_like = {"predictions", "metrics", "inference", "diagnostics", "importance", "sensitivity", "training_size", "seed_diagnostics"}
    assert not [name for name in written if any(token in name for token in held_out_like)]
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    assert manifest["mode"] == "integrity" and manifest["integrity_passed"] is True
    assert manifest["components"] == list(ALL_COMPONENTS)
    for key in ("fingerprint", "git", "packages", "data", "attribution", "population_flow", "origins", "seeds", "output_sha256"):
        assert key in manifest
    assert "CC BY-NC-ND 4.0" in manifest["attribution"]
    checks = json.loads((run_dir / "integrity_checks.json").read_text(encoding="utf-8"))
    assert checks["passed"]
    analyses = " ".join(checks["by_analysis"])
    for name in ("primary", "project_grouped", "raw_hours", "extended_predictors", "fixed_learner", "training_size", "seed_diagnostics", "importance"):
        assert name in analyses


def test_full_mode_refuses_without_passed_integrity_run(small_config, tmp_path):
    with pytest.raises(PermissionError):
        _run(small_config, "full")
    with pytest.raises(PermissionError):
        _run(small_config, "full", integrity_run_dir=tmp_path)


def test_full_mode_refuses_when_integrity_fingerprint_differs(small_config):
    run_dir = _run(small_config, "integrity")
    changed = json.loads(json.dumps(small_config))
    changed["inference"]["bootstrap_seed"] = 1
    with pytest.raises(PermissionError, match="config_sha256"):
        _run(changed, "full", integrity_run_dir=run_dir)
    with pytest.raises(PermissionError, match="components"):
        _run(small_config, "full", integrity_run_dir=run_dir, components=["primary", "raw_hours"])


def test_full_run_primary_outputs_are_paired_and_valid(small_config):
    integrity_dir = _run(small_config, "integrity")
    run_dir = _run(small_config, "full", integrity_run_dir=integrity_dir)
    assert set(HELD_OUT_FILES) <= {p.name for p in run_dir.iterdir()}

    predictions = pd.read_csv(run_dir / "predictions.csv")
    membership = pd.read_csv(run_dir / "origin_membership.csv")
    primary = membership[membership["design"] == "primary"]
    assert list(predictions["TaskNumber"]) == list(primary.loc[primary["set"] == "test", "TaskNumber"])
    for condition in ("A", "A_star", "B", "C"):
        assert predictions[f"pred_{condition}"].gt(0).all()
    lowers = [c for c in predictions.columns if c.startswith("lower__")]
    assert len(lowers) == 20  # (4 split conformal + 3 CQR + 3 uncorrected QR) x 2 levels
    for col in lowers:
        assert (predictions[col] <= predictions[col.replace("lower__", "upper__")]).all()
    for _, group in primary.groupby("stratum"):
        sets = {name: set(g["TaskNumber"]) for name, g in group.groupby("set")}
        assert not (sets["test"] & (sets["fit"] | sets["calibration"]))

    inference = json.loads((run_dir / "inference.json").read_text(encoding="utf-8"))
    primary_result = inference["primary"]
    assert (primary_result["reference"], primary_result["challenger"]) == ("A_star", "C")
    assert primary_result["bootstrap"]["n_strata"] == predictions["stratum"].nunique()
    assert "cluster_bootstrap_robustness" in primary_result
    assert all("holm_adjusted_bootstrap_p" in c for c in inference["key_secondary"])

    tasks = pd.read_csv(small_config["data"]["task_info"], encoding="cp1252").drop_duplicates("TaskNumber").set_index("TaskNumber")
    assert (predictions.set_index("TaskNumber")["pred_A"] == tasks.loc[predictions["TaskNumber"], "HoursEstimate"]).all()
    calibration = pd.read_csv(run_dir / "calibration.csv")
    assert (calibration["rank"] <= calibration["calibration_count"]).all()


def test_full_run_all_components(small_config):
    integrity_dir = _run(small_config, "integrity", components=list(ALL_COMPONENTS))
    run_dir = _run(small_config, "full", integrity_run_dir=integrity_dir, components=list(ALL_COMPONENTS))
    names = {p.name for p in run_dir.iterdir()}
    primary = pd.read_csv(run_dir / "predictions.csv")

    # Subset sensitivities reuse primary predictions exactly.
    strict = pd.read_csv(run_dir / "sensitivity_strict_timing_predictions.csv")
    assert set(strict["TaskNumber"]) == set(primary.loc[primary["strict_timing"], "TaskNumber"])
    seen = pd.read_csv(run_dir / "sensitivity_seen_projects_predictions.csv")
    assert seen["seen_project"].all() and len(seen) == int(primary["seen_project"].sum())

    # Project-grouped: every task tested exactly once; test projects never in fit or calibration.
    grouped = pd.read_csv(run_dir / "sensitivity_project_grouped_predictions.csv")
    assert grouped["TaskNumber"].is_unique and not grouped["seen_project"].any()
    membership = pd.read_csv(run_dir / "origin_membership.csv")
    assert (membership["design"] == "project_grouped").any()

    # Raw-hours: only split conformal in hours; predictions floored.
    raw = pd.read_csv(run_dir / "sensitivity_raw_hours_predictions.csv")
    raw_lowers = [c for c in raw.columns if c.startswith("lower__")]
    assert raw_lowers and all("split_conformal_hours" in c for c in raw_lowers)
    assert (raw[[f"pred_{c}" for c in ("A_star", "B", "C")]] >= 0.01).all().all()

    # Fixed learner never tunes.
    selection = json.loads((run_dir / "model_selection.json").read_text(encoding="utf-8"))
    fixed = [s for s in selection if s["analysis"] == "fixed_learner"]
    assert fixed and all(s["selected"]["B"]["model"] == "gradient_boosting" and not s["inner_cv"]["B"] for s in fixed)
    extended = [s for s in selection if s["analysis"] == "extended_predictors"]
    assert extended

    # Training size: calibration/test unchanged, fit reduced.
    ts = [s for s in selection if s["analysis"] == "training_size"]
    prim = {s["stratum"]: s["fit_count"] for s in selection if s["analysis"] == "primary"}
    assert ts and all(s["fit_count"] == max(2, int(prim[s["stratum"]] * s["fit_fraction"])) for s in ts)
    ts_points = pd.read_csv(run_dir / "training_size_point_metrics.csv")
    assert set(ts_points["fit_fraction"]) == {0.5} and set(ts_points["subsample_seed"]) == {101, 102}

    importance = pd.read_csv(run_dir / "permutation_importance.csv")
    assert set(importance["condition"]) == {"B", "C"}
    assert "log_HoursEstimate" in set(importance.loc[importance["condition"] == "C", "feature"])
    assert "log_HoursEstimate" not in set(importance.loc[importance["condition"] == "B", "feature"])
    assert "importance_stability.json" in names

    seeds = pd.read_csv(run_dir / "seed_diagnostics.csv")
    assert list(seeds["model_seed"]) == [1, 2]
    contrasts = json.loads((run_dir / "sensitivity_contrasts.json").read_text(encoding="utf-8"))
    assert {c["analysis"] for c in contrasts} == {"strict_timing", "seen_projects", "project_grouped", "raw_hours", "extended_predictors", "fixed_learner"}


def test_parallel_and_serial_runs_match(small_config):
    components = ["primary", "fixed_learner"]
    integrity_dir = _run(small_config, "integrity", components=components)
    serial = _run(small_config, "full", integrity_run_dir=integrity_dir, components=components, n_jobs=1)
    parallel = _run(small_config, "full", integrity_run_dir=integrity_dir, components=components, n_jobs=2)
    for name in ("predictions.csv", "sensitivity_fixed_learner_predictions.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(serial / name), pd.read_csv(parallel / name))
    assert (serial / "inference.json").read_text() == (parallel / "inference.json").read_text()


def test_full_runs_are_deterministic(small_config):
    integrity_dir = _run(small_config, "integrity")
    first = _run(small_config, "full", integrity_run_dir=integrity_dir)
    second = _run(small_config, "full", integrity_run_dir=integrity_dir)
    pd.testing.assert_frame_equal(pd.read_csv(first / "predictions.csv"), pd.read_csv(second / "predictions.csv"))
    assert (first / "inference.json").read_text() == (second / "inference.json").read_text()


def test_protocol_hash_mismatch_blocks_run(small_config):
    bad = json.loads(json.dumps(small_config))
    bad["protocol_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="Protocol file hash"):
        _run(bad, "integrity")


def test_unknown_or_missing_primary_component_rejected(small_config):
    with pytest.raises(ValueError, match="Unknown"):
        _run(small_config, "integrity", components=["primary", "nonsense"])
    with pytest.raises(ValueError, match="primary"):
        _run(small_config, "integrity", components=["raw_hours"])
