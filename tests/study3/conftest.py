"""Synthetic CESAW-shaped data for Study 3 tests. No real CESAW data is read."""
from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
TASK_HEADER = ["project_key", "person_key", "team_key", "wbs_element_key", "plan_item_key", "task_actual_start_date",
               "task_actual_complete_date", "task_actual_time_minutes", "task_plan_time_minutes", "phase_key",
               "phase_short_name", "process_name"]
TIME_HEADER = ["time_log_fact_key", "organization", "project_key", "person_key", "team_key", "wbs_element_key", "plan_item_key",
               "time_log_start_date", "time_log_end_date", "time_log_delta_minutes", "time_log_interrupt_minutes", "phase_key",
               "phase_short_name", "phase.process_key", "process_name"]
PHASES = {1: "Code", 2: "Code Inspect", 3: "Design", 4: "Test", 5: "Reqts Inspect"}
UNMAPPED_PROJECT = 99
# Anomaly rows appended after the regular rows: each is removed by exactly one population step.
ANOMALIES = ("zero_plan", "missing_start", "year_16", "start_after_complete", "missing_phase", "unmapped_project")


def _fmt(ts: pd.Timestamp) -> str:
    return f"{ts.month}/{ts.day}/{ts.year} {ts.hour}:{ts.minute:02d}"  # unpadded, as in the real file


def make_synthetic_cesaw(directory: Path, *, n_items: int = 1400, seed: int = 11) -> tuple[Path, Path]:
    """Write CESAW-schema task and time-log CSVs.

    Projects 1-4 belong to organisation A and 5-6 to organisation B; all span 2010-2017 so
    every quarterly origin from 2012Q1 has fit, calibration and test rows. About 20% of plan
    items have two or three people. A late project (7, organisation B) exercises unseen
    categories. One timestamp is ISO formatted.
    """
    rng = np.random.default_rng(seed)
    start0, span = pd.Timestamp("2010-01-04 08:00"), (pd.Timestamp("2017-06-20") - pd.Timestamp("2010-01-04")).days
    rows, item = [], 1000
    for _ in range(n_items):
        item += 1
        start = start0 + pd.Timedelta(days=int(rng.integers(0, span)), minutes=int(rng.integers(0, 600)))
        project = 7 if start.year >= 2016 and rng.random() < 0.2 else int(rng.integers(1, 7))
        phase = int(rng.integers(1, 6))
        n_people = int(rng.choice([1, 1, 1, 1, 2, 3]))
        plan = int(np.clip(np.round(np.exp(rng.normal(4.0, 1.0))), 1, 3000))
        for p in range(n_people):
            person = project * 100 + int(rng.integers(0, 6)) + p * 10
            actual = int(max(1, np.round(plan * np.exp(rng.normal(0.1, 0.5)))))
            finish = start + pd.Timedelta(days=int(rng.integers(0, 20)), minutes=int(rng.integers(1, 400)))
            rows.append({"project_key": project, "person_key": person, "team_key": project * 10, "wbs_element_key": item // 3,
                         "plan_item_key": item, "task_actual_start_date": _fmt(start), "task_actual_complete_date": _fmt(finish),
                         "task_actual_time_minutes": actual, "task_plan_time_minutes": plan, "phase_key": phase,
                         "phase_short_name": PHASES[phase], "process_name": "Process-A" if project <= 4 else "TSP(SM)"})
    rows[5]["task_actual_start_date"] = pd.Timestamp(
        pd.to_datetime(rows[5]["task_actual_start_date"], format="%m/%d/%Y %H:%M")).strftime("%Y-%m-%d %H:%M:%S")
    base = dict(rows[0])
    anomalies = [
        {**base, "plan_item_key": 1, "task_plan_time_minutes": 0},
        {**base, "plan_item_key": 2, "task_actual_start_date": r"\N"},
        {**base, "plan_item_key": 3, "task_actual_start_date": "0016-01-11 16:22:26"},
        {**base, "plan_item_key": 4, "task_actual_start_date": "3/2/2014 10:00", "task_actual_complete_date": "3/1/2014 10:00"},
        {**base, "plan_item_key": 5, "phase_key": r"\N", "phase_short_name": r"\N", "process_name": r"\N"},
        {**base, "plan_item_key": 6, "project_key": UNMAPPED_PROJECT},
    ]
    task = pd.DataFrame(rows + anomalies, columns=TASK_HEADER)
    orgs = {p: ("A" if p <= 4 else "B") for p in range(1, 8)}
    time_rows = [{"time_log_fact_key": i, "organization": orgs[p], "project_key": p} for i, p in enumerate(range(1, 8))]
    time_rows.append({"time_log_fact_key": 99, "organization": np.nan, "project_key": 1})   # missing organisation
    time = pd.DataFrame(time_rows).reindex(columns=TIME_HEADER)
    task_path, time_path = directory / "CESAW_task_fact.csv", directory / "CESAW_time_fact.csv"
    task.to_csv(task_path, index=False)
    time.to_csv(time_path, index=False)
    return task_path, time_path


@pytest.fixture
def synthetic_cesaw(tmp_path) -> tuple[Path, Path]:
    return make_synthetic_cesaw(tmp_path)


@pytest.fixture
def small_config(tmp_path, synthetic_cesaw) -> dict:
    """The real locked config with synthetic data, a short test window and tiny grids for speed."""
    config = copy.deepcopy(yaml.safe_load((REPO / "configs/study3/cesaw_v1.yaml").read_text(encoding="utf-8")))
    task, time = synthetic_cesaw
    config["data"]["task_file"], config["data"]["time_file"] = str(task), str(time)
    config["design"]["first_test_quarter"], config["design"]["last_test_quarter"] = "2016Q1", "2017Q2"
    config["design"]["annual_test_years"] = [2016, 2017]
    config["models"]["candidate_grids"] = {
        "ridge": {"alpha": [1.0]},
        "random_forest": {"n_estimators": [20], "max_depth": [4], "min_samples_leaf": [5]},
    }
    config["models"]["quantile_gradient_boosting"] = {"n_estimators": 30, "learning_rate": 0.1, "max_depth": 2, "min_samples_leaf": 5}
    config["models"]["encoder_min_frequency"] = 3
    config["models"]["diagnostic_seeds"] = [1, 2]
    config["inference"]["bootstrap_resamples"] = 300
    config["training_size"] = {"fractions": [0.5], "seeds": [101, 102]}
    config["importance"]["repetitions"] = 3
    config["outputs"]["root"] = str(tmp_path / "runs")
    return config
