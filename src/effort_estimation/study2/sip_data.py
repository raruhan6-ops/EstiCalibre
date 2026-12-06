"""Load SiP files, collapse per-developer rows to tasks, and apply the protocol population rules.

Protocol references: §2 (data, unit), §2.1 (population flow), §3 (variables).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
from pathlib import Path
from typing import Any

import pandas as pd

TASK_KEY = "TaskNumber"
DATE_COLUMNS = ("EstimateOn", "StartedOn", "CompletedOn")
# Task-level fields the protocol uses (predictors, filters, baseline, target). They must be
# identical across a task's per-developer rows. Excluded fields (protocol §3) are not loaded.
TASK_LEVEL_FIELDS = (
    "Priority",
    "RaisedByID",
    "AssignedToID",
    "StatusCode",
    "ProjectCode",
    "ProjectBreakdownCode",
    "Category",
    "SubCategory",
    "HoursEstimate",
    "HoursActual",
)
# Needed only to verify that per-developer hours sum to the task total; never kept.
REQUIRED_INFO_COLUMNS = (TASK_KEY, *TASK_LEVEL_FIELDS, "DeveloperHoursActual")
REQUIRED_DATE_COLUMNS = (TASK_KEY, *DATE_COLUMNS)


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _verify_hash(path: Path, expected: str | None) -> str:
    actual = sha256_file(path)
    if expected is not None and actual != expected.lower():
        raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, found {actual}")
    return actual


def _collapse(frame: pd.DataFrame, columns: tuple[str, ...], label: str) -> pd.DataFrame:
    """Return one row per task, raising if any task-level column varies within a task."""
    present = [column for column in columns if column in frame.columns]
    varying = (
        frame.groupby(TASK_KEY)[present].nunique(dropna=False).gt(1).any(axis=0)
    )
    bad = sorted(varying[varying].index)
    if bad:
        raise ValueError(f"{label}: task-level columns vary within a task: {bad}")
    return frame.drop_duplicates(TASK_KEY).set_index(TASK_KEY)[present]


def load_sip_tasks(
    task_info_path: str | Path,
    dates_path: str | Path,
    *,
    task_info_sha256: str | None = None,
    dates_sha256: str | None = None,
    task_info_encoding: str = "cp1252",
    date_format: str = "%d-%b-%y",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Read and verify both SiP files and return one record per task plus load metadata."""
    info_path, dates_path = Path(task_info_path), Path(dates_path)
    hashes = {
        "task_info_sha256": _verify_hash(info_path, task_info_sha256),
        "dates_sha256": _verify_hash(dates_path, dates_sha256),
    }
    info = pd.read_csv(info_path, encoding=task_info_encoding)
    dates = pd.read_csv(dates_path, encoding="ascii")
    for name, frame, required in (
        ("task info", info, REQUIRED_INFO_COLUMNS),
        ("dates", dates, REQUIRED_DATE_COLUMNS),
    ):
        missing = sorted(set(required) - set(frame.columns))
        if missing:
            raise ValueError(f"SiP {name} file is missing columns: {missing}")

    for column in DATE_COLUMNS:
        raw = dates[column]
        parsed = pd.to_datetime(raw, format=date_format, errors="coerce")
        unparsable = raw.notna() & parsed.isna()
        if unparsable.any():
            examples = raw[unparsable].astype(str).unique()[:3].tolist()
            raise ValueError(f"Unparsable {column} values, e.g. {examples}")
        dates[column] = parsed

    # Multi-developer tasks: the task total must equal the sum of developer hours.
    sums = info.groupby(TASK_KEY)["DeveloperHoursActual"].sum()
    totals = info.groupby(TASK_KEY)["HoursActual"].first()
    mismatch = (sums.round(6) != totals.round(6)).sum()
    if mismatch:
        raise ValueError(f"{mismatch} tasks have DeveloperHoursActual not summing to HoursActual")

    task_info = _collapse(info, TASK_LEVEL_FIELDS, "task info")
    task_dates = _collapse(dates, DATE_COLUMNS, "dates")
    if set(task_info.index) != set(task_dates.index):
        raise ValueError("Task info and dates files do not cover the same TaskNumber set")
    tasks = task_info.join(task_dates, how="inner").sort_index()
    metadata = {
        **hashes,
        "rows_task_info": int(len(info)),
        "rows_dates": int(len(dates)),
        "tasks": int(len(tasks)),
        "multi_developer_tasks": int((info.groupby(TASK_KEY).size() > 1).sum()),
    }
    return tasks, metadata


@dataclass
class Population:
    tasks: pd.DataFrame
    flow: list[dict[str, Any]] = field(default_factory=list)


def apply_population(
    tasks: pd.DataFrame,
    *,
    keep_statuses: list[str] | tuple[str, ...],
    timing_rule: str = "estimate_on_or_before_start",
    require_started_on: bool = True,
) -> Population:
    """Apply protocol §2.1 filters in order and record the sample flow."""
    rules = {"estimate_on_or_before_start", "estimate_before_start"}
    if timing_rule not in rules:
        raise ValueError(f"timing_rule must be one of {sorted(rules)}")
    flow = [{"step": "one record per task", "tasks": int(len(tasks))}]
    current = tasks[tasks["StatusCode"].isin(list(keep_statuses))]
    flow.append({"step": f"StatusCode in {sorted(keep_statuses)}", "tasks": int(len(current))})
    if require_started_on:
        current = current[current["StartedOn"].notna()]
        flow.append({"step": "StartedOn present", "tasks": int(len(current))})
    if timing_rule == "estimate_on_or_before_start":
        current = current[current["EstimateOn"] <= current["StartedOn"]]
        flow.append({"step": "EstimateOn <= StartedOn", "tasks": int(len(current))})
    else:
        current = current[current["EstimateOn"] < current["StartedOn"]]
        flow.append({"step": "EstimateOn < StartedOn", "tasks": int(len(current))})
    for column in ("HoursEstimate", "HoursActual"):
        if (current[column] <= 0).any() or current[column].isna().any():
            raise ValueError(f"{column} must be positive and present for every task in the population")
    return Population(tasks=current.copy(), flow=flow)
