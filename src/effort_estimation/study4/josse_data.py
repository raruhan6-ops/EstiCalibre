"""Load JOSSE issues for Study 4 (protocol §2-§3).

Inputs:
- the raw Jira CSV exports from the JOSSE v1.0 archive;
- ``timing.csv`` (scripts/study4/timing_josse.py): timing class, creation time, cutoff,
  estimate at the cutoff, first-work flag, history status;
- ``cutoff_values.csv`` (scripts/study4/fetch_field_values.py): issue type, priority and
  component count at the cutoff for Class A issues.

Each issue gets one feature vector and baseline (protocol §3): values at the cutoff for
Class A issues, exported values otherwise. The exported values are kept in ``*Export``
columns for sensitivity 5. Times are converted to naive UTC.

No outcome statistic is computed here; the loader only applies the eligibility rule
(Original Estimate > 0 and Time Spent > 0).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from typing import Any

import numpy as np
import pandas as pd

ROW_ID = "IssueID"
FAMILIES = {"ASF": "Apache", "JBoss": "JBoss", "Spring": "Spring"}
FILE_TIME = re.compile(r"([+-]\d{4})\.csv$")
CSV_DATE_FORMATS = ("%d/%b/%y %I:%M %p", "%d/%b/%y %H:%M")
CLASS_A = "A_verified"
FEATURE_COLUMNS = ("HoursEstimate", "IssueType", "Priority", "ComponentCount")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def _verify(path: Path, expected: str | None) -> str:
    actual = sha256_file(path)
    if expected is not None and actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {actual} != {expected}")
    return actual


def family_of(file_name: str) -> str:
    for marker, family in FAMILIES.items():
        if marker in file_name:
            return family
    raise ValueError(f"Cannot tell the source family of {file_name}")


def file_utc_offset(file_name: str) -> pd.Timedelta:
    """The export's UTC offset, from the file name (e.g. ``...-0400.csv``)."""
    match = FILE_TIME.search(file_name)
    if match is None:
        raise ValueError(f"No UTC offset in file name {file_name}")
    off = match.group(1)
    sign = 1 if off[0] == "+" else -1
    return sign * pd.Timedelta(hours=int(off[1:3]), minutes=int(off[3:5]))


def parse_csv_time(value: str, offset: pd.Timedelta) -> pd.Timestamp:
    """Parse a Jira CSV time in the export's local offset; return naive UTC (NaT if empty)."""
    value = (value or "").strip()
    for fmt in CSV_DATE_FORMATS:
        try:
            return pd.Timestamp(pd.to_datetime(value, format=fmt)) - offset
        except (ValueError, TypeError):
            continue
    return pd.NaT


def to_naive_utc(value: Any) -> pd.Timestamp:
    if value is None or (isinstance(value, float) and np.isnan(value)) or value == "":
        return pd.NaT
    ts = pd.Timestamp(value)
    return ts.tz_convert("UTC").tz_localize(None) if ts.tzinfo is not None else ts


def _number(value: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def read_raw_issues(raw_dir: Path) -> pd.DataFrame:
    """Read the structural fields of every issue in the raw CSV exports."""
    rows = []
    csv.field_size_limit(2**31 - 1)
    files = sorted(Path(raw_dir).glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No CSV files in {raw_dir}")
    for path in files:
        offset, family = file_utc_offset(path.name), family_of(path.name)
        with open(path, encoding="utf8", newline="") as fh:
            reader = csv.reader(line.replace("\0", "") for line in fh)
            header = next(reader)
            pos = {name: header.index(name) for name in (
                "Issue key", "Project key", "Issue Type", "Priority", "Resolved", "Resolution",
                "Original Estimate", "Time Spent")}
            if "Parent id" in header:  # absent from exports with no sub-tasks
                pos["Parent id"] = header.index("Parent id")
            components = [i for i, name in enumerate(header) if name == "Component/s"]
            for row in reader:
                get = lambda name: row[pos[name]] if name in pos and pos[name] < len(row) else ""  # noqa: E731
                rows.append({
                    "IssueKey": get("Issue key"), "Family": family, "ProjectCode": get("Project key"),
                    "IssueTypeExport": get("Issue Type"), "PriorityExport": get("Priority"),
                    "ComponentCountExport": sum(1 for i in components if i < len(row) and row[i].strip()),
                    "IsSubtask": int(bool(get("Parent id").strip())),
                    "Resolved": parse_csv_time(get("Resolved"), offset), "Resolution": get("Resolution").strip(),
                    "EstimateSecondsExport": _number(get("Original Estimate")), "TimeSpentSeconds": _number(get("Time Spent")),
                    "SourceFile": path.name,
                })
    frame = pd.DataFrame(rows)
    if not frame["IssueKey"].is_unique:
        raise ValueError("Duplicate issue keys in the raw export")
    return frame


@dataclass
class Population:
    issues: pd.DataFrame
    flow: list[dict[str, Any]]


def load_josse_issues(data_cfg: dict[str, Any], repo: Path, *, verify_hashes: bool = True) -> tuple[Population, dict[str, Any]]:
    """Eligible issues (protocol §2.1) with timing, cutoff values and order time."""
    repo = Path(repo)
    meta: dict[str, Any] = {}
    paths = {key: repo / data_cfg[key] for key in ("changelogs", "field_values", "timing", "cutoff_values")}
    for key, path in paths.items():
        meta[f"{key}_sha256"] = _verify(path, data_cfg.get(f"{key}_sha256") if verify_hashes else None)
    raw_dir = repo / data_cfg["raw_csv_dir"]
    if verify_hashes:
        meta["archive_sha256"] = _verify(repo / data_cfg["archive"], data_cfg["archive_sha256"])
        manifest = json.loads((repo / data_cfg["manifest"]).read_text(encoding="utf-8"))
        expected = {Path(e["path"]).name: e["sha256"] for e in manifest["extracted"]
                    if e["path"].startswith("josse/dataset_replication/raw_data/")}
        for path in sorted(raw_dir.glob("*.csv")):
            _verify(path, expected.get(path.name, "missing-from-manifest"))
        meta["raw_csv_files_verified"] = len(expected)

    raw = read_raw_issues(raw_dir)
    flow = [{"step": 0, "rule": "issues in the raw CSVs", "issues": int(len(raw))}]
    eligible = raw[(raw["EstimateSecondsExport"] > 0) & (raw["TimeSpentSeconds"] > 0)].copy()
    flow.append({"step": 1, "rule": "Original Estimate > 0 and Time Spent > 0", "issues": int(len(eligible))})

    timing = pd.read_csv(paths["timing"], dtype=str, keep_default_na=False).set_index("key")
    cutoff = pd.read_csv(paths["cutoff_values"], dtype=str, keep_default_na=False).set_index("key")
    missing = sorted(set(eligible["IssueKey"]) - set(timing.index))
    if missing:
        raise ValueError(f"Eligible issues without a timing record: {missing[:5]}")
    t = timing.loc[eligible["IssueKey"]]
    eligible["TimingClass"] = t["timing_class"].to_numpy()
    eligible["IsClassA"] = eligible["TimingClass"] == CLASS_A
    eligible["HasHistory"] = (t["history"] == "ok").to_numpy()
    eligible["Created"] = [to_naive_utc(v) for v in t["created"]]
    eligible["Cutoff"] = [to_naive_utc(v) for v in t["est_set"]]
    eligible["FirstWorkWithin1h"] = (t["first_work_within_1h_of_creation"] == "1").to_numpy()
    eligible["OrderTime"] = eligible["Cutoff"].where(eligible["Cutoff"].notna(), eligible["Created"])
    est_cutoff = pd.to_numeric(t["est_at_cutoff_s"].replace("", np.nan)).to_numpy(float)

    # one feature vector per issue: cutoff values for Class A, exported values otherwise (protocol §3)
    a = eligible["IsClassA"].to_numpy()
    if np.isnan(est_cutoff[a]).any():
        raise ValueError("A Class A issue has no estimate at the cutoff")
    cut_missing = sorted(set(eligible.loc[a, "IssueKey"]) - set(cutoff.index))
    if cut_missing:
        raise ValueError(f"Class A issues without cutoff values: {cut_missing[:5]}")
    eligible["HoursEstimateExport"] = eligible["EstimateSecondsExport"] / 3600.0
    eligible["HoursEstimate"] = np.where(a, est_cutoff / 3600.0, eligible["HoursEstimateExport"])
    cv = cutoff.reindex(eligible["IssueKey"])
    eligible["IssueType"] = np.where(a, cv["type_at_cutoff"].to_numpy(), eligible["IssueTypeExport"].to_numpy())
    eligible["Priority"] = np.where(a, cv["priority_at_cutoff"].to_numpy(), eligible["PriorityExport"].to_numpy())
    eligible["ComponentCount"] = np.where(a, pd.to_numeric(cv["component_count_at_cutoff"]).to_numpy(),
                                          eligible["ComponentCountExport"].to_numpy()).astype(int)
    eligible["HoursActual"] = eligible["TimeSpentSeconds"] / 3600.0
    if (eligible["HoursEstimate"] <= 0).any():
        raise ValueError("Non-positive estimate after applying cutoff values")
    if eligible["OrderTime"].isna().any():
        raise ValueError("Issues without an order time")

    # aliases used by shared Study 2 helpers
    eligible["EstimateOn"], eligible["CompletedOn"] = eligible["OrderTime"], eligible["Resolved"]
    eligible = eligible.sort_values("IssueKey").reset_index(drop=True)
    eligible.index.name = ROW_ID
    flow.append({"step": 2, "rule": "timing Class A (primary population P)", "issues": int(eligible["IsClassA"].sum())})
    flow.append({"step": 3, "rule": "complete change history (population S2)", "issues": int(eligible["HasHistory"].sum())})
    meta["family_counts"] = eligible["Family"].value_counts().sort_index().to_dict()
    return Population(eligible, flow), meta


def exported_values(issues: pd.DataFrame) -> pd.DataFrame:
    """Sensitivity 5: replace cutoff values by the exported values."""
    out = issues.copy()
    out["HoursEstimate"] = out["HoursEstimateExport"]
    out["IssueType"], out["Priority"], out["ComponentCount"] = out["IssueTypeExport"], out["PriorityExport"], out["ComponentCountExport"]
    return out


def noncompletion(issues: pd.DataFrame, resolutions: list[str]) -> np.ndarray:
    wanted = {r.lower() for r in resolutions}
    return issues["Resolution"].str.lower().isin(wanted).to_numpy()
