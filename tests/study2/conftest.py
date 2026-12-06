"""Synthetic SiP-shaped data for Study 2 tests. No real SiP data is read."""
from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]


def make_synthetic_sip(directory: Path, *, n_tasks: int = 900, seed: int = 7) -> tuple[Path, Path]:
    """Write SiP-schema CSVs: task info (cp1252, one row per developer) and dates.

    Tasks are estimated between 2008 and 2014 so that test years 2010-2014 have data.
    """
    rng = np.random.default_rng(seed)
    projects = [f"PC{i}" for i in range(1, 7)]
    rows, date_rows = [], []
    start = pd.Timestamp("2008-01-02")
    span = (pd.Timestamp("2014-12-20") - start).days
    for task in range(1, n_tasks + 1):
        estimate_on = start + pd.Timedelta(days=int(rng.integers(0, span)))
        # Late-appearing project to exercise unseen categories.
        project = "PC_NEW" if estimate_on.year >= 2013 and rng.random() < 0.3 else projects[int(rng.integers(0, len(projects)))]
        estimate = float(np.round(np.exp(rng.normal(1.5, 0.8)), 2))
        actual = float(np.round(estimate * np.exp(rng.normal(0.1, 0.4)), 2)) or 0.25
        status = rng.choice(["COMPLETED", "FINISHED", "RELEASED", "CHRONICLE", "CANCELLED"], p=[0.4, 0.35, 0.1, 0.1, 0.05])
        lag = int(rng.choice([0, 0, 0, 0, 2, 5]))
        started = estimate_on + pd.Timedelta(days=lag)
        completed = started + pd.Timedelta(days=int(rng.integers(1, 40)))
        n_dev = int(rng.choice([1, 1, 1, 2, 3]))
        shares = rng.dirichlet(np.ones(n_dev)) * actual
        shares = np.round(shares, 2)
        shares[-1] = round(actual - shares[:-1].sum(), 2)
        base = {
            "TaskNumber": task, "Summary": "Fix café ’quote’ issue", "Priority": int(rng.integers(1, 6)),
            "RaisedByID": int(rng.integers(1, 8)), "AssignedToID": int(rng.integers(1, 6)), "AuthorisedByID": np.nan,
            "StatusCode": status, "ProjectCode": project, "ProjectBreakdownCode": f"PBC{int(rng.integers(1, 10))}",
            "Category": rng.choice(["Development", "Operational", "Management"]),
            "SubCategory": rng.choice(["Enhancement", "Bug", "Support"]),
            "HoursEstimate": estimate, "HoursActual": actual, "TaskPerformance": estimate - actual,
        }
        for dev in range(n_dev):
            rows.append({**base, "DeveloperID": dev + 1, "DeveloperHoursActual": shares[dev], "DeveloperPerformance": 0.0})
            date_rows.append({
                "TaskNumber": task, "EstimateOn": estimate_on.strftime("%d-%b-%y"),
                "StartedOn": started.strftime("%d-%b-%y"), "CompletedOn": completed.strftime("%d-%b-%y"),
            })
    info_path, dates_path = directory / "Sip-task-info.csv", directory / "est-act-dates.csv"
    pd.DataFrame(rows).to_csv(info_path, index=False, encoding="cp1252")
    pd.DataFrame(date_rows).to_csv(dates_path, index=False, encoding="ascii")
    return info_path, dates_path


@pytest.fixture
def synthetic_sip(tmp_path) -> tuple[Path, Path]:
    return make_synthetic_sip(tmp_path)


@pytest.fixture
def small_config(tmp_path, synthetic_sip) -> dict:
    """The real locked config with synthetic data paths and tiny grids for speed."""
    config = yaml.safe_load((REPO / "configs/study2/sip_v1.yaml").read_text(encoding="utf-8"))
    config = copy.deepcopy(config)
    info, dates = synthetic_sip
    config["data"]["task_info"] = str(info)
    config["data"]["dates"] = str(dates)
    config["models"]["candidate_grids"] = {
        "ridge": {"alpha": [1.0]},
        "random_forest": {"n_estimators": [20], "max_depth": [4], "min_samples_leaf": [5]},
    }
    config["models"]["quantile_gradient_boosting"] = {"n_estimators": 30, "learning_rate": 0.1, "max_depth": 2, "min_samples_leaf": 5}
    config["models"]["encoder_min_frequency"] = 3
    config["inference"]["bootstrap_resamples"] = 300
    config["training_size"] = {"fractions": [0.5], "seeds": [101, 102]}
    config["models"]["diagnostic_seeds"] = [1, 2]
    config["outputs"]["root"] = str(tmp_path / "runs")
    return config
