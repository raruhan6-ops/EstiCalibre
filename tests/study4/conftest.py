"""Synthetic JOSSE-shaped data for Study 4 tests. No real JOSSE data is read."""
from __future__ import annotations

import copy
import csv
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
TYPES = ("Bug", "Task", "Improvement", "Sub-task")
PRIORITIES = ("Major", "Minor", "Critical")


def make_synthetic_issues(n: int = 900, *, seed: int = 7, first_year: int = 2010, last_year: int = 2015) -> pd.DataFrame:
    """An issue frame with the loader's columns.

    Three families; Apache and JBoss issues are Class A with probability 0.6, Spring never.
    Order times span ``first_year``..``last_year``; resolution follows 1-60 days later.
    A late project (P9) exercises unseen categories. Three issues have an order time after
    their resolution (the Amendment 1 case).
    """
    rng = np.random.default_rng(seed)
    start = pd.Timestamp(year=first_year, month=1, day=1)
    span = (pd.Timestamp(year=last_year, month=12, day=31) - start).days
    rows = []
    for i in range(n):
        order = start + pd.Timedelta(days=int(rng.integers(0, span)), minutes=int(rng.integers(0, 1440)))
        family = str(rng.choice(["Apache", "JBoss", "Spring"], p=[0.45, 0.35, 0.2]))
        project = "P9" if order.year == last_year and rng.random() < 0.3 else f"{family[:2].upper()}{int(rng.integers(1, 5))}"
        estimate = float(np.clip(np.round(np.exp(rng.normal(1.4, 1.0)), 2), 0.1, 400))
        actual = float(max(0.05, estimate * np.exp(rng.normal(0.2, 0.7))))
        class_a = family != "Spring" and rng.random() < 0.6
        has_history = class_a or (family != "Spring" and rng.random() < 0.2)
        typ, pri, comp = str(rng.choice(TYPES)), str(rng.choice(PRIORITIES)), int(rng.integers(0, 3))
        changed = class_a and rng.random() < 0.2
        rows.append({
            "IssueKey": f"K-{i:05d}", "Family": family, "ProjectCode": project,
            "IssueType": typ, "Priority": pri, "ComponentCount": comp, "IsSubtask": int(typ == "Sub-task"),
            "IssueTypeExport": "Bug" if changed else typ, "PriorityExport": pri, "ComponentCountExport": comp + int(changed),
            "HoursEstimate": estimate, "HoursEstimateExport": estimate * (2 if changed else 1), "HoursActual": actual,
            "OrderTime": order, "Created": order - pd.Timedelta(hours=int(rng.integers(0, 48))),
            "Cutoff": order if has_history else pd.NaT,
            "Resolved": order + pd.Timedelta(days=int(rng.integers(1, 60))),
            "Resolution": str(rng.choice(["Fixed", "Done", "Won't Fix"], p=[0.6, 0.35, 0.05])),
            "IsClassA": class_a, "HasHistory": has_history,
            "TimingClass": "A_verified" if class_a else ("C_set_after_work_began" if has_history else "B_unverified"),
            "FirstWorkWithin1h": bool(rng.random() < 0.15),
        })
    frame = pd.DataFrame(rows)
    for k in (3, 4, 5):   # estimate recorded after resolution (Amendment 1)
        frame.loc[k, "Resolved"] = frame.loc[k, "OrderTime"] - pd.Timedelta(days=2)
    frame["EstimateOn"], frame["CompletedOn"] = frame["OrderTime"], frame["Resolved"]
    frame = frame.sort_values("IssueKey").reset_index(drop=True)
    frame.index.name = "IssueID"
    return frame


@pytest.fixture
def issues() -> pd.DataFrame:
    return make_synthetic_issues()


@pytest.fixture
def small_config(tmp_path) -> dict:
    """The real locked config with tiny grids and a short test window for speed."""
    config = copy.deepcopy(yaml.safe_load((REPO / "configs/study4/josse_v1.yaml").read_text(encoding="utf-8")))
    config["design"]["test_years"] = [2013, 2014, 2015]
    config["design"]["calibration_size"] = 60
    config["models"]["candidate_grids"] = {
        "ridge": {"alpha": [1.0]},
        "random_forest": {"n_estimators": [20], "max_depth": [4], "min_samples_leaf": [5]},
        "gradient_boosting": {"n_estimators": [20], "learning_rate": [0.1], "max_depth": [2]},
    }
    config["models"]["quantile_gradient_boosting"] = {"n_estimators": 30, "learning_rate": 0.1, "max_depth": 2, "min_samples_leaf": 5}
    config["models"]["encoder_min_frequency"] = 3
    config["models"]["diagnostic_seeds"] = [1, 2]
    config["inference"]["bootstrap_resamples"] = 300
    config["training_size"] = {"fractions": [0.5], "seeds": [101]}
    config["importance"]["repetitions"] = 3
    config["outputs"]["root"] = str(tmp_path / "runs")
    return config


# --------------------------------------------------------------------------- raw files for the loader

RAW_HEADER = ["Summary", "Issue key", "Issue id", "Project key", "Issue Type", "Priority", "Created", "Resolved", "Resolution",
              "Original Estimate", "Time Spent", "Parent id", "Component/s", "Component/s", "Log Work"]


def write_synthetic_raw(directory: Path) -> dict:
    """Two raw CSV exports, timing.csv and cutoff_values.csv, and empty history files.

    Issues: A-1 (Class A; cutoff values differ from the export), A-2 (unverified),
    A-3 (zero estimate: ineligible), J-1 (Class A, JBoss export at UTC-4, no Parent id column).
    """
    raw = directory / "raw"
    raw.mkdir()
    apache = [
        ["s", "A-1", "1", "A", "Bug", "Major", "01/Mar/12 10:00 AM", "05/Mar/12 3:30 PM", "Fixed", "7200", "3600", "", "core", "ui", "x"],
        ["s", "A-2", "2", "A", "Task", "Minor", "02/Mar/12 10:00 AM", "06/Mar/12 10:00 AM", "Done", "3600", "1800", "7", "", "", ""],
        ["s", "A-3", "3", "A", "Task", "Minor", "02/Mar/12 10:00 AM", "06/Mar/12 10:00 AM", "Done", "0", "1800", "", "", "", ""],
    ]
    with open(raw / "1_ASF JIRA 2019-05-10T02_08_53+0000.csv", "w", newline="", encoding="utf8") as fh:
        csv.writer(fh, quoting=csv.QUOTE_ALL).writerows([RAW_HEADER, *apache])
    jboss_header = [c for c in RAW_HEADER if c != "Parent id"]
    jboss = [["s", "J-1", "9", "J", "Task", "Major", "01/Apr/13 9:00 AM", "02/Apr/13 9:00 PM", "Done", "14400", "10800", "c", "", ""]]
    with open(raw / "1_JBoss Issue Tracker 2019-05-09T21_01_59-0400.csv", "w", newline="", encoding="utf8") as fh:
        csv.writer(fh, quoting=csv.QUOTE_ALL).writerows([jboss_header, *jboss])
    timing = pd.DataFrame([
        {"key": "A-1", "family": "Apache", "project": "A", "created": "2012-03-01T10:00:00+00:00", "history": "ok",
         "timing_class": "A_verified", "est_at_cutoff_s": "3600.0", "est_changed_before_export": "1",
         "est_set": "2012-03-01T10:00:00+00:00", "first_work": "2012-03-02T10:00:00+00:00", "first_work_within_1h_of_creation": "0"},
        {"key": "A-2", "family": "Apache", "project": "A", "created": "2012-03-02T10:00:00+00:00", "history": "missing",
         "timing_class": "B_unverified", "est_at_cutoff_s": "", "est_changed_before_export": "", "est_set": "",
         "first_work": "", "first_work_within_1h_of_creation": "1"},
        {"key": "A-3", "family": "Apache", "project": "A", "created": "2012-03-02T10:00:00+00:00", "history": "missing",
         "timing_class": "B_unverified", "est_at_cutoff_s": "", "est_changed_before_export": "", "est_set": "",
         "first_work": "", "first_work_within_1h_of_creation": ""},
        {"key": "J-1", "family": "JBoss", "project": "J", "created": "2013-04-01T13:00:00+00:00", "history": "ok",
         "timing_class": "A_verified", "est_at_cutoff_s": "14400.0", "est_changed_before_export": "0",
         "est_set": "2013-04-01T13:30:00.123+00:00", "first_work": "2013-04-01T20:00:00+00:00", "first_work_within_1h_of_creation": "0"},
    ])
    derived = directory / "derived"
    derived.mkdir()
    timing.to_csv(derived / "timing.csv", index=False)
    pd.DataFrame([
        {"key": "A-1", "type_at_cutoff": "Improvement", "priority_at_cutoff": "Minor", "component_count_at_cutoff": 1, "status": "reconstructed"},
        {"key": "J-1", "type_at_cutoff": "Task", "priority_at_cutoff": "Major", "component_count_at_cutoff": 1, "status": "unchanged"},
    ]).to_csv(derived / "cutoff_values.csv", index=False)
    (derived / "changelogs.jsonl").write_text("", encoding="utf-8")
    (derived / "field_values.jsonl").write_text("", encoding="utf-8")
    return {"raw_csv_dir": str(raw), "timing": str(derived / "timing.csv"), "cutoff_values": str(derived / "cutoff_values.csv"),
            "changelogs": str(derived / "changelogs.jsonl"), "field_values": str(derived / "field_values.jsonl")}
