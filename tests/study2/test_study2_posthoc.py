"""Gate 6 post-hoc summaries on a synthetic full run."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from effort_estimation.study2.posthoc import add_groups, run_posthoc
from effort_estimation.study2.runner import run_study2
from effort_estimation.study2.sip_data import load_sip_tasks

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def full_run(small_config):
    kwargs = dict(repo_root=REPO, verify_data_hashes=False, components=["primary", "importance"])
    integrity = run_study2(small_config, mode="integrity", **kwargs)
    return run_study2(small_config, mode="full", integrity_run_dir=integrity, **kwargs)


def _tasks(config):
    tasks, _ = load_sip_tasks(config["data"]["task_info"], config["data"]["dates"])
    return tasks


def test_posthoc_tables_are_aggregate_and_consistent(small_config, full_run, tmp_path):
    out = tmp_path / "gate6"
    record = run_posthoc(full_run, out, config=small_config, tasks=_tasks(small_config), min_cell=30, figures=False)
    assert record["label"].startswith("post-hoc")
    for name in record["outputs_sha256"]:
        assert "TaskNumber" not in pd.read_csv(out / name).columns

    errors = pd.read_csv(out / "error_by_group.csv")
    assert (errors.loc[errors["suppressed"], "n"] < 30).all()
    assert (errors.loc[~errors["suppressed"], "n"] >= 30).all()
    point = pd.read_csv(full_run / "point_metrics.csv")
    overall = errors[(errors["group_by"] == "all") & errors["condition"].isin(["A", "A_star", "B", "C"])]
    pooled = point[point["group"] == "pooled"].set_index("condition")
    for _, row in overall.iterrows():
        assert row["mae"] == pytest.approx(pooled.loc[row["condition"], "mae"], rel=1e-5)
    diffs = errors[errors["condition"] == "A_star_minus_C"]
    assert ((diffs["ci_low"] <= diffs["mae"]) & (diffs["mae"] <= diffs["ci_high"])).all()

    coverage = pd.read_csv(out / "coverage_by_group.csv")
    intervals = pd.read_csv(full_run / "interval_metrics.csv")
    ref = intervals[(intervals["group"] == "pooled") & (intervals["method"] == "split_conformal_log")]
    mine = coverage[(coverage["group_by"] == "all") & (coverage["method"] == "split_conformal_log")]
    merged = mine.merge(ref, on=["condition", "nominal_coverage"], suffixes=("", "_ref"))
    assert len(merged) == 8 and np.allclose(merged["picp"], merged["picp_ref"])
    assert {"Category", "SubCategory", "estimate_bin", "project_seen", "stratum"} <= set(coverage["group_by"])


def test_posthoc_refuses_integrity_run(small_config, tmp_path):
    integrity = run_study2(small_config, mode="integrity", repo_root=REPO, verify_data_hashes=False, components=["primary"])
    with pytest.raises(ValueError, match="full run"):
        run_posthoc(integrity, tmp_path / "x", config=small_config, figures=False)


def test_estimate_bins_cover_every_task():
    frame = pd.DataFrame({"pred_A": [0.1, 1.0, 1.5, 16.0, 900.0], "seen_project": [True, False, True, True, False]})
    grouped = add_groups(frame)
    assert grouped["estimate_bin"].notna().all()
    assert list(grouped["estimate_bin"].astype(str)) == ["<=1 h", "<=1 h", "1-2 h", "8-16 h", ">16 h"]


def test_figures_render(small_config, full_run, tmp_path):
    pytest.importorskip("matplotlib")
    record = run_posthoc(full_run, tmp_path / "fig", config=small_config, tasks=_tasks(small_config), min_cell=10, figures=True)
    assert sum(name.endswith(".png") for name in record["outputs_sha256"]) == 5
