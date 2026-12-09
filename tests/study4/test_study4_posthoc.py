"""Gate 6 post hoc module on a synthetic full run."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from effort_estimation.study4.posthoc import run_posthoc
from effort_estimation.study4.runner import run_study4

from .conftest import make_synthetic_issues

REPO = Path(__file__).resolve().parents[2]


def test_posthoc_writes_suppressed_aggregates_only(small_config, tmp_path):
    issues = make_synthetic_issues()
    comps = ["primary", "importance", "training_size"]
    integrity = run_study4(small_config, mode="integrity", repo_root=REPO, issues=issues, components=comps)
    full = run_study4(small_config, mode="full", repo_root=REPO, issues=issues, components=comps, integrity_run_dir=integrity)
    record = run_posthoc(full, tmp_path / "posthoc", config=small_config, issues=issues, min_cell=30, figures=False)
    out = tmp_path / "posthoc"
    errors = pd.read_csv(out / "error_by_group.csv")
    assert {"A_star_minus_C", "A_minus_C", "A_star_minus_A_med", "A_minus_A_gate"} <= set(errors["condition"].dropna())
    assert set(errors["group_by"]) >= {"all", "stratum", "Family", "IssueType", "subtask"}
    assert (errors.loc[errors["suppressed"], "n"] < 30).all()
    for name in record["outputs_sha256"]:
        table = pd.read_csv(out / name)
        assert "IssueKey" not in table.columns and "IssueID" not in table.columns
    models = pd.read_csv(out / "origin_models.csv")
    assert len(models) == len(small_config["design"]["test_years"]) and set(models["a_gate_choice"]) <= {"A", "A_star", "A_med"}
    assert json.loads((out / "posthoc_manifest.json").read_text())["label"].startswith("post-hoc")
