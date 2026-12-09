"""End-to-end Study 4 runner tests on synthetic JOSSE-shaped data (Gate 4)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from effort_estimation.study2.runner import text_sha256
from effort_estimation.study4.runner import ALL_COMPONENTS, CONDITION_ORDER, HELD_OUT_FILES, INTEGRITY_FILES, run_study4

from .conftest import make_synthetic_issues

REPO = Path(__file__).resolve().parents[2]
CONFIG = REPO / "configs/study4/josse_v1.yaml"


def _run(config, mode, issues, **kwargs):
    kwargs.setdefault("components", ["primary"])
    return run_study4(config, mode=mode, repo_root=REPO, issues=issues, **kwargs)


def test_locked_protocol_hash_matches_config():
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    assert config["status"] == "locked"
    assert text_sha256(REPO / config["protocol"]) == config["protocol_sha256"]


def test_config_matches_locked_protocol_values():
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    assert config["design"]["test_years"] == list(range(2008, 2020))
    assert config["design"]["calibration_size"] == 300 and config["design"]["project_grouped_folds"] == 5
    assert config["models"]["random_seed"] == 20261209 and config["inference"]["bootstrap_seed"] == 20261209
    assert config["models"]["diagnostic_seeds"] == [1, 2, 3, 4, 5]
    assert config["models"]["candidate_grids"]["random_forest"] == {"n_estimators": [300], "max_depth": [6, 12, None], "min_samples_leaf": [5, 20]}
    assert config["models"]["candidate_grids"]["ridge"] == {"alpha": [0.1, 1.0, 10.0, 100.0]}
    assert config["models"]["candidate_grids"]["gradient_boosting"] == {"n_estimators": [200, 500], "learning_rate": [0.03, 0.1], "max_depth": [2, 3]}
    assert config["intervals"]["coverages"] == [0.8, 0.9] and config["inference"]["bootstrap_resamples"] == 10000
    assert config["importance"]["repetitions"] == 20 and config["training_size"]["seeds"] == [101, 102, 103, 104, 105]
    assert config["reporting"]["estimate_bin_edges"] == [1, 2, 4, 8, 16]
    assert [a["id"] for a in config["amendments"]] == [1]


def test_runner_refuses_config_without_amendment_1(small_config):
    small_config["amendments"] = []
    with pytest.raises(ValueError, match="Amendment"):
        _run(small_config, "integrity", make_synthetic_issues())


def test_integrity_run_writes_no_held_out_outputs(small_config):
    small_config["design"]["project_grouped_folds"] = 3
    run_dir = _run(small_config, "integrity", make_synthetic_issues(), components=list(ALL_COMPONENTS))
    written = {p.name for p in run_dir.iterdir()}
    assert written == set(INTEGRITY_FILES)
    checks = json.loads((run_dir / "integrity_checks.json").read_text(encoding="utf-8"))
    assert checks["passed"], checks
    selection = json.loads((run_dir / "model_selection.json").read_text(encoding="utf-8"))
    assert all(r["a_gate"]["choice"] in {"A", "A_star", "A_med"} for r in selection)
    analyses = {r["analysis"] for r in selection}
    assert {"primary", "population_s1", "population_s2", "completed_only", "no_subtasks", "class_a_training", "exported_values",
            "raw_hours", "fixed_learner", "project_grouped", "training_size", "seed_diagnostics"} <= analyses


def test_full_mode_requires_a_matching_integrity_run(small_config):
    issues = make_synthetic_issues()
    with pytest.raises(PermissionError):
        _run(small_config, "full", issues)
    integrity = _run(small_config, "integrity", issues)
    other = dict(small_config, inference={**small_config["inference"], "bootstrap_resamples": 301})
    with pytest.raises(PermissionError, match="config_sha256"):
        _run(other, "full", issues, integrity_run_dir=integrity)


def test_full_run_outputs_pairing_and_inference(small_config):
    issues = make_synthetic_issues()
    comps = ["primary", "population_s1", "population_s2", "not_logged_at_creation", "seen_projects", "apache_only",
             "exported_values", "importance", "seed_diagnostics"]
    integrity = _run(small_config, "integrity", issues, components=comps)
    run_dir = _run(small_config, "full", issues, components=comps, integrity_run_dir=integrity)
    names = {p.name for p in run_dir.iterdir()}
    assert set(HELD_OUT_FILES) <= names and "population_s1_predictions.csv" in names
    pred = pd.read_csv(run_dir / "predictions.csv")
    assert pred["IsClassA"].all()
    expected_test = sum(int(((issues["OrderTime"].dt.year == y) & issues["IsClassA"]).sum()) for y in small_config["design"]["test_years"])
    assert len(pred) == expected_test
    assert all(f"pred_{c}" in pred.columns for c in CONDITION_ORDER)
    assert (pred["plan_hours"].to_numpy() == issues.set_index("IssueKey").loc[pred["IssueKey"], "HoursEstimate"].to_numpy()).all()
    assert np.allclose(pred["pred_A"], pred["plan_hours"])
    inference = json.loads((run_dir / "inference.json").read_text(encoding="utf-8"))
    assert set(inference) == {"P", "population_s1", "population_s2"}
    assert inference["P"]["n_test"] == len(pred) and len(inference["P"]["key_secondary"]) == 4
    s1 = pd.read_csv(run_dir / "population_s1_predictions.csv")
    merged = pred.merge(s1, on="IssueKey", suffixes=("", "_s1"))
    assert len(merged) == len(pred)                                       # P is inside S1 with identical predictions
    for c in CONDITION_ORDER:
        assert np.allclose(merged[f"pred_{c}"], merged[f"pred_{c}_s1"])
    sens = {s["analysis"]: s for s in json.loads((run_dir / "sensitivity_contrasts.json").read_text(encoding="utf-8"))}
    assert sens["not_logged_at_creation"]["n_test"] == int((~pred["FirstWorkWithin1h"]).sum())
    assert sens["apache_only"]["n_test"] == int((pred["Family"] == "Apache").sum())
    exported = pd.read_csv(run_dir / "sensitivity_exported_values_predictions.csv")
    assert np.allclose(exported["plan_hours"], issues.set_index("IssueKey").loc[exported["IssueKey"], "HoursEstimateExport"])
    seeds = pd.read_csv(run_dir / "seed_diagnostics.csv")
    assert list(seeds["model_seed"]) == [1, 2]
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    assert manifest["integrity_reference"]["run_id"] == integrity.name and manifest["amendments"][0]["id"] == 1


def test_runs_are_reproducible(small_config):
    issues = make_synthetic_issues()
    first = _run(small_config, "integrity", issues)
    a = _run(small_config, "full", issues, integrity_run_dir=first)
    b = _run(small_config, "full", issues, integrity_run_dir=first)
    pa, pb = pd.read_csv(a / "predictions.csv"), pd.read_csv(b / "predictions.csv")
    pd.testing.assert_frame_equal(pa, pb)


def test_interrupted_run_resumes_from_checkpoints_with_identical_outputs(small_config, tmp_path, monkeypatch):
    from effort_estimation.study3.runner import CheckpointStore

    issues = make_synthetic_issues()
    store = tmp_path / "ckpt"
    integrity = _run(small_config, "integrity", issues)
    full_ref = _run(small_config, "full", issues, integrity_run_dir=integrity)
    monkeypatch.setattr(CheckpointStore, "cleanup", lambda self: None)      # keep files, as after an interruption
    _run(small_config, "full", issues, integrity_run_dir=integrity, checkpoint_dir=store)
    files = sorted(store.rglob("*.joblib"))
    assert len(files) == len(small_config["design"]["test_years"])
    files[0].unlink()                                                        # one job "did not finish"
    monkeypatch.undo()
    resumed = _run(small_config, "full", issues, integrity_run_dir=integrity, checkpoint_dir=store)
    assert not any(store.rglob("*.joblib"))                                  # cleaned up after success
    pd.testing.assert_frame_equal(pd.read_csv(full_ref / "predictions.csv"), pd.read_csv(resumed / "predictions.csv"))
