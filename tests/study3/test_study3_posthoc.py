"""Gate 6 post-hoc analysis on a synthetic Study 3 full run."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from effort_estimation.study3.cesaw_data import apply_population, load_cesaw_tasks
from effort_estimation.study3.posthoc import run_posthoc

from .test_study3_runner import _run

COMPONENTS = ["primary", "importance", "training_size"]


def test_posthoc_reproduces_full_run_and_writes_aggregates_only(small_config, synthetic_cesaw, tmp_path):
    small_config["inference"]["bootstrap_resamples"] = 200
    integrity = _run(small_config, "integrity", components=COMPONENTS)
    full = _run(small_config, "full", integrity_run_dir=integrity, components=COMPONENTS)
    tasks = apply_population(load_cesaw_tasks(*synthetic_cesaw)[0]).tasks
    out = tmp_path / "gate6"
    record = run_posthoc(full, out, config=small_config, tasks=tasks, min_cell=30, figures=False)

    errors = pd.read_csv(out / "error_by_group.csv")
    pooled = errors[(errors["group_by"] == "all")].set_index("condition")
    points = pd.read_csv(full / "point_metrics.csv")
    points = points[points["group"] == "pooled"].set_index("condition")
    for condition in ("A", "A_star", "B", "C"):
        assert np.isclose(pooled.loc[condition, "mae"], points.loc[condition, "mae"], rtol=1e-5)
    # paired differences equal the MAE differences, so the primary contrast is reproduced
    assert np.isclose(pooled.loc["A_star_minus_C", "mae"], points.loc["A_star", "mae"] - points.loc["C", "mae"], rtol=1e-5)
    assert np.isclose(pooled.loc["A_minus_C", "mae"], points.loc["A", "mae"] - points.loc["C", "mae"], rtol=1e-5)
    inference = json.loads((full / "inference.json").read_text(encoding="utf-8"))
    assert np.isclose(pooled.loc["A_star_minus_C", "mae"], inference["primary"]["cluster_bootstrap"]["estimate"], rtol=1e-5)

    # every reported cell has at least min_cell rows; smaller cells are suppressed, not shown
    shown = errors[~errors["suppressed"].astype(bool)]
    assert (shown["n"] >= 30).all()
    assert {"Phase", "Process", "Organisation", "person_count", "estimate_bin"} <= set(errors["group_by"])
    for name in record["outputs_sha256"]:
        table = pd.read_csv(out / name)
        assert "RowID" not in table.columns and "actual" not in table.columns

    training = pd.read_csv(out / "training_size_summary.csv")
    assert set(training["fit_fraction"]) == {1.0, 0.5}
    assert (training.loc[training["fit_fraction"] == 0.5, "n_seeds"] == 2).all()
