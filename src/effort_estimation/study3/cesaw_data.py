"""Load CESAW task records and apply the Study 3 population rules (protocol §2, §2.1, §3).

The loader maps CESAW fields onto the canonical column names used by the Study 2
components, so those components run unchanged:

==================  =========================================  ===========================
Canonical column    CESAW source                               Role
==================  =========================================  ===========================
HoursEstimate       task_plan_time_minutes / 60                Planning baseline (A, A*, C)
HoursActual         task_actual_time_minutes / 60              Target
EstimateOn          task_actual_start_date                     Cutoff, ordering, origins
CompletedOn         task_actual_complete_date                  Label availability only
ProjectCode         project_key                                Predictor, cluster
Organisation        time-log organisation of the project       Predictor, reporting
Team, Person        team_key, person_key                       Predictors
Phase, Process      phase_short_name, process_name             Predictors
PlanItem            plan_item_key                              Unit key, single-person flag
==================  =========================================  ===========================

The unit is the person-task row: (plan_item_key, person_key) must be unique. The
index ``RowID`` is the 0-based row position in the hash-pinned task file.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ..study2.sip_data import sha256_file

ROW_ID = "RowID"
NULL_MARKER = r"\N"
DATE_FORMAT = "%m/%d/%Y %H:%M"
TASK_COLUMNS = (
    "project_key", "person_key", "team_key", "wbs_element_key", "plan_item_key",
    "task_actual_start_date", "task_actual_complete_date", "task_actual_time_minutes",
    "task_plan_time_minutes", "phase_key", "phase_short_name", "process_name",
)
TIME_COLUMNS = ("organization", "project_key")
PREDICTORS = ("Organisation", "ProjectCode", "Team", "Person", "Phase", "Process")


def _verify_hash(path: Path, expected: str | None) -> str:
    actual = sha256_file(path)
    if expected is not None and actual != expected.lower():
        raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, found {actual}")
    return actual


def parse_timestamps(values: pd.Series, date_format: str = DATE_FORMAT) -> pd.Series:
    """Parse the dominant ``m/d/Y H:M`` format, falling back to ISO 8601 (protocol §2).

    Values that are present but match neither format raise, so no timestamp is lost silently.
    """
    parsed = pd.to_datetime(values, format=date_format, errors="coerce")
    rest = parsed.isna() & values.notna()
    if rest.any():
        parsed[rest] = pd.to_datetime(values[rest], format="ISO8601", errors="coerce")
    bad = parsed.isna() & values.notna()
    if bad.any():
        raise ValueError(f"Unparsable timestamps, e.g. {values[bad].astype(str).unique()[:3].tolist()}")
    return parsed


def project_organisations(time_log: pd.DataFrame) -> pd.Series:
    """Map project_key to its organisation; a project with several organisations is an error."""
    pairs = time_log.dropna(subset=["organization", "project_key"]).drop_duplicates()
    counts = pairs.groupby("project_key")["organization"].nunique()
    if (counts > 1).any():
        raise ValueError(f"Projects with several organisations: {sorted(counts[counts > 1].index)[:5]}")
    return pairs.drop_duplicates("project_key").set_index("project_key")["organization"]


def load_cesaw_tasks(
    task_path: str | Path,
    time_path: str | Path,
    *,
    task_sha256: str | None = None,
    time_sha256: str | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Read and verify the task and time-log files; return canonical rows and load metadata."""
    task_path, time_path = Path(task_path), Path(time_path)
    hashes = {"task_sha256": _verify_hash(task_path, task_sha256), "time_sha256": _verify_hash(time_path, time_sha256)}
    raw = pd.read_csv(task_path, na_values=[NULL_MARKER], keep_default_na=True)
    missing = sorted(set(TASK_COLUMNS) - set(raw.columns))
    if missing:
        raise ValueError(f"CESAW task file is missing columns: {missing}")
    time_log = pd.read_csv(time_path, usecols=list(TIME_COLUMNS), na_values=[NULL_MARKER])
    if raw.duplicated(["plan_item_key", "person_key"]).any():
        raise ValueError("(plan_item_key, person_key) is not unique: the person-task unit is not well defined")

    organisation = raw["project_key"].map(project_organisations(time_log))
    tasks = pd.DataFrame(
        {
            "Organisation": organisation,
            "ProjectCode": raw["project_key"].astype("Int64").astype(str),
            "Team": raw["team_key"].astype("Int64").astype(str),
            "Person": raw["person_key"].astype("Int64").astype(str),
            "Phase": raw["phase_short_name"],
            "Process": raw["process_name"],
            "PlanItem": raw["plan_item_key"].astype("Int64"),
            "PlanMinutes": raw["task_plan_time_minutes"].astype(float),
            "ActualMinutes": raw["task_actual_time_minutes"].astype(float),
            "HoursEstimate": raw["task_plan_time_minutes"].astype(float) / 60.0,
            "HoursActual": raw["task_actual_time_minutes"].astype(float) / 60.0,
            "EstimateOn": parse_timestamps(raw["task_actual_start_date"]),
            "CompletedOn": parse_timestamps(raw["task_actual_complete_date"]),
        }
    )
    tasks.index = pd.RangeIndex(len(tasks), name=ROW_ID)
    metadata = {
        **hashes,
        "rows_task_file": int(len(raw)),
        "rows_time_file": int(len(time_log)),
        "projects_task_file": int(raw["project_key"].nunique()),
    }
    return tasks, metadata


@dataclass
class Population:
    tasks: pd.DataFrame
    flow: list[dict[str, Any]] = field(default_factory=list)


def apply_population(tasks: pd.DataFrame, *, min_start_year: int = 2008) -> Population:
    """Protocol §2.1 (S3-D10): six filters in order, with the sample flow recorded.

    Adds ``SinglePerson``: whether the row's plan item has exactly one person in the
    final population (protocol §10 sensitivity 7).
    """
    steps = [
        ("task_plan_time_minutes > 0", lambda t: t["PlanMinutes"] > 0),
        ("start and completion timestamps present", lambda t: t["EstimateOn"].notna() & t["CompletedOn"].notna()),
        (f"start year >= {min_start_year}", lambda t: t["EstimateOn"].dt.year >= min_start_year),
        ("start <= completion", lambda t: t["EstimateOn"] <= t["CompletedOn"]),
        ("phase present", lambda t: t["Phase"].notna()),
        ("organisation known", lambda t: t["Organisation"].notna()),
    ]
    flow = [{"step": "rows in task file", "rows": int(len(tasks))}]
    current = tasks
    for name, rule in steps:
        current = current[rule(current).fillna(False).to_numpy(bool)]
        flow.append({"step": name, "rows": int(len(current))})
    if (current["HoursActual"] <= 0).any() or current["HoursActual"].isna().any():
        raise ValueError("Logged effort must be positive and present for every row in the population")
    current = current.copy()
    current["Process"] = current["Process"].fillna("missing")
    persons = current.groupby("PlanItem")["Person"].transform("nunique")
    current["SinglePerson"] = (persons == 1).to_numpy()
    return Population(tasks=current, flow=flow)


def plan_equals_actual(tasks: pd.DataFrame) -> np.ndarray:
    """Protocol §10 sensitivity 9 flag (outcome-defined). Call only when writing held-out outputs."""
    return (tasks["PlanMinutes"].to_numpy(float) == tasks["ActualMinutes"].to_numpy(float))
