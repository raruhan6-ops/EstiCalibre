"""End-to-end Study 3 runner tests on synthetic CESAW-shaped data (Gate 4)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from effort_estimation.study3.runner import ALL_COMPONENTS, HELD_OUT_FILES, INTEGRITY_FILES, run_study3, text_sha256

REPO = Path(__file__).resolve().parents[2]
PRIMARY_ONLY = ["primary"]


def _run(config, mode, **kwargs):
    kwargs.setdefault("components", PRIMARY_ONLY)
    return run_study3(config, mode=mode, repo_root=REPO, verify_data_hashes=False, **kwargs)


def test_locked_protocol_hash_matches_config():
    config = yaml.safe_load((REPO / "configs/study3/cesaw_v1.yaml").read_text(encoding="utf-8"))
    assert text_sha256(REPO / config["protocol"]) == config["protocol_sha256"]


def test_config_matches_locked_protocol_values():
    config = yaml.safe_load((REPO / "configs/study3/cesaw_v1.yaml").read_text(encoding="utf-8"))
    assert config["design"]["first_test_quarter"] == "2012Q1" and config["design"]["last_test_quarter"] == "2017Q2"
    assert config["design"]["annual_test_years"] == [2012, 2013, 2014, 2015, 2016, 2017]
    assert config["models"]["random_seed"] == 20261207 and config["inference"]["bootstrap_seed"] == 20261207
    assert config["models"]["diagnostic_seeds"] == [1, 2, 3]
    assert config["training_size"]["seeds"] == [101, 102, 103, 104, 105]
    assert config["importance"]["repetitions"] == 10 and config["inference"]["bootstrap_resamples"] == 10000
    assert config["variables"]["primary_categorical"] == ["Organisation", "ProjectCode", "Team", "Person", "Phase", "Process"]


def test_integrity_run_writes_no_held_out_or_outcome_defined_outputs(small_config):
    run_dir = _run(small_config, "integrity", components=list(ALL_COMPONENTS))
    written = {p.name for p in run_dir.iterdir()}
    assert set(INTEGRITY_FILES) <= written
    held_out_like = {"predictions", "metrics", "inference", "diagnostics", "importance", "sensitivity", "training_size", "seed_diagnostics"}
    assert not [name for name in written if any(token in name for token in held_out_like)]
    text = " ".join((run_dir / name).read_text(encoding="utf-8") for name in written)
    assert "plan_equals_actual" not in text.replace('"plan_equals_actual"', "") or "rows_removed" not in text
    counts = pd.read_csv(run_dir / "origin_counts.csv")
    assert not [c for c in counts.columns if "equal" in c]
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    assert manifest["mode"] == "integrity" and manifest["integrity_passed"] is True
    assert manifest["components"] == list(ALL_COMPONENTS)
    for key in ("fingerprint", "git", "packages", "data", "attribution", "caveat", "population_flow", "origins", "seeds", "output_sha256"):
        assert key in manifest
    assert "CC BY 4.0" in manifest["attribution"]
    assert {"task_file_sha256", "time_file_sha256", "protocol_sha256", "config_sha256", "code_commit"} <= set(manifest["fingerprint"])
    checks = json.loads((run_dir / "integrity_checks.json").read_text(encoding="utf-8"))
    assert checks["passed"]
    analyses = " ".join(checks["by_analysis"])
    for name in ("primary", "annual_origins", "project_grouped", "raw_hours", "history_predictors", "fixed_learner",
                 "single_person", "organisation_a", "training_size", "seed_diagnostics", "importance"):
        assert name in analyses
    designs = set(counts["design"])
    assert {"primary", "annual_origins", "project_grouped", "single_person", "organisation_a"} <= designs
    assert set(counts.loc[counts["design"] == "organisation_a", "test_organisations"]) == {"A"}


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


def test_full_run_outputs_paired_conditions_and_cluster_primary(small_config):
    components = ["primary", "seen_projects", "plan_equals_actual", "single_person", "importance", "seed_diagnostics"]
    integrity = _run(small_config, "integrity", components=components)
    full = _run(small_config, "full", integrity_run_dir=integrity, components=components)
    written = {p.name for p in full.iterdir()}
    assert set(HELD_OUT_FILES) <= written
    predictions = pd.read_csv(full / "predictions.csv")
    assert predictions["RowID"].is_unique
    for condition in ("A", "A_star", "B", "C"):
        assert predictions[f"pred_{condition}"].notna().all()
    membership = pd.read_csv(integrity / "origin_membership.csv")
    test_ids = membership[(membership["design"] == "primary") & (membership["set"] == "test")]["RowID"]
    assert sorted(predictions["RowID"]) == sorted(test_ids)
    inference = json.loads((full / "inference.json").read_text(encoding="utf-8"))
    primary = inference["primary"]
    assert primary["decision_basis"].startswith("cluster_bootstrap")
    assert primary["cluster_bootstrap"]["n_clusters"] >= primary["cluster_bootstrap"]["n_strata"]
    assert "row_bootstrap_comparison" in primary and "caveat" in inference
    assert all("holm_adjusted_cluster_bootstrap_p" in k for k in inference["key_secondary"])
    sens = {s["analysis"]: s for s in json.loads((full / "sensitivity_contrasts.json").read_text(encoding="utf-8"))}
    assert {"seen_projects", "plan_equals_actual", "single_person"} <= set(sens)
    assert sens["plan_equals_actual"]["label"].startswith("bounding sensitivity")
    assert sens["plan_equals_actual"]["rows_removed"] >= 0
    bands = pd.read_csv(full / "plan_band_interval_metrics.csv")
    assert bands["group"].str.startswith("plan_band_").all() and (bands["n"] >= 30).all()
    importance = pd.read_csv(full / "permutation_importance.csv")
    assert set(importance["test_year"] % 10) == {1}                     # Q1 origins only
    seeds = pd.read_csv(full / "seed_diagnostics.csv")
    assert seeds["model_seed"].tolist() == [1, 2]


def test_full_run_is_deterministic(small_config):
    integrity = _run(small_config, "integrity")
    a = pd.read_csv(_run(small_config, "full", integrity_run_dir=integrity) / "predictions.csv")
    b = pd.read_csv(_run(small_config, "full", integrity_run_dir=integrity) / "predictions.csv")
    pd.testing.assert_frame_equal(a, b)


def test_runner_refuses_config_without_amendment_1(small_config):
    small_config["models"].pop("gradient_boosting_implementation")
    with pytest.raises(ValueError, match="Amendment 1"):
        _run(small_config, "integrity")


def test_interrupted_run_resumes_from_checkpoints_with_identical_outputs(small_config, tmp_path, monkeypatch):
    import effort_estimation.study3.runner as runner

    components = ["primary", "seed_diagnostics"]
    reference = _run(small_config, "integrity", components=components)

    calls = {"n": 0}
    real = runner._origin_outputs

    def flaky(*args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 5:
            raise KeyboardInterrupt("simulated interruption")
        return real(*args, **kwargs)

    store_root = tmp_path / "checkpoints"
    monkeypatch.setattr(runner, "_origin_outputs", flaky)
    with pytest.raises(KeyboardInterrupt):
        _run(small_config, "integrity", components=components, checkpoint_dir=store_root)
    saved = list(store_root.rglob("*.joblib"))
    assert len(saved) == 4

    calls["n"] = -10_000          # no more interruptions; count the jobs actually recomputed
    resumed = _run(small_config, "integrity", components=components, checkpoint_dir=store_root)
    n_jobs = json.loads((resumed / "run_manifest.json").read_text())["jobs"]
    assert calls["n"] + 10_000 == n_jobs - 4
    assert not any(store_root.rglob("*.joblib"))          # removed after a finished run
    for name in ("calibration.csv", "model_selection.json", "origin_counts.csv", "integrity_checks.json", "warning_records.json"):
        assert (resumed / name).read_bytes() == (reference / name).read_bytes(), name


def test_checkpoints_are_not_reused_across_modes_or_configs(small_config, tmp_path):
    from effort_estimation.study3.runner import CheckpointStore

    base = {"config_sha256": "a", "mode": "integrity"}
    assert CheckpointStore(tmp_path, base).directory != CheckpointStore(tmp_path, {**base, "mode": "full"}).directory
    assert CheckpointStore(tmp_path, base).directory != CheckpointStore(tmp_path, {**base, "config_sha256": "b"}).directory
