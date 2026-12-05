"""Format-aware loading and non-destructive dataset validation."""
from __future__ import annotations

import csv
import io
import re
from pathlib import Path
from typing import Any, Mapping

import pandas as pd
from scipy.io import arff


class DatasetError(ValueError):
    """Raised when a dataset cannot be loaded or violates its declared schema."""


def _validate_arff_row_width(text: str) -> None:
    """Reject dense ARFF rows whose value count differs from the header.

    SciPy's ARFF reader can silently ignore extra values in a dense data row,
    so validate row widths before handing the file to it. Commas inside
    single- or double-quoted values do not count as field separators.
    """
    lines = text.splitlines()
    data_line = next(
        (index for index, line in enumerate(lines) if re.match(r"^\s*@data\s*$", line, re.I)),
        None,
    )
    if data_line is None:
        return  # The ARFF parser will report the missing @data section.

    attribute_count = sum(
        bool(re.match(r"^\s*@attribute\b", line, re.I))
        for line in lines[:data_line]
    )
    for line_number, line in enumerate(lines[data_line + 1 :], start=data_line + 2):
        stripped = line.strip()
        if not stripped or stripped.startswith("%") or stripped.startswith("{"):
            # Blank/comment rows are ignorable. Sparse rows are left to SciPy,
            # which reports that sparse ARFF input is unsupported.
            continue
        value_count = _count_arff_values(line)
        if value_count != attribute_count:
            raise ValueError(
                f"ARFF data row {line_number} has {value_count} values; "
                f"the header declares {attribute_count} attributes"
            )


def _count_arff_values(row: str) -> int:
    """Count comma-separated ARFF values while respecting quoted commas."""
    count = 1
    quote: str | None = None
    index = 0
    while index < len(row):
        char = row[index]
        if quote is not None:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                if index + 1 < len(row) and row[index + 1] == quote:
                    index += 2
                    continue
                quote = None
        elif char in ("'", '"'):
            quote = char
        elif char == "%":
            break
        elif char == ",":
            count += 1
        index += 1
    if quote is not None:
        raise ValueError("ARFF data row has an unterminated quoted value")
    return count


def load_dataset(path: str | Path) -> tuple[pd.DataFrame, dict[str, str]]:
    """Load CSV or ARFF data without modifying the source file.

    Returns the dataframe and ARFF declared types (empty for CSV). Column names
    are preserved. ARFF nominal byte strings are decoded as UTF-8.
    """
    path = Path(path)
    if not path.is_file():
        raise DatasetError(f"Dataset file does not exist: {path}")

    suffix = path.suffix.lower()
    try:
        if suffix == ".csv":
            return pd.read_csv(path), {}
        if suffix == ".arff":
            text = path.read_text(encoding="utf-8-sig")
            # The public Kitchenham mirror declares a string identifier and
            # Java-style date tokens. SciPy's date parser silently loses month
            # and day precision for this format, so parse this schema directly.
            if re.search(r"(?im)^\s*@relation\s+kitchenham\s*$", text):
                frame, declared = _load_kitchenham_arff(text)
                return frame, declared
            else:
                _validate_arff_row_width(text)
                records, metadata = arff.loadarff(path)
            frame = pd.DataFrame(records)
            for column in frame.select_dtypes(["object"]).columns:
                frame[column] = frame[column].map(
                    lambda value: value.decode("utf-8", "replace")
                    if isinstance(value, bytes)
                    else value
                )
            declared = {
                attribute.name: str(getattr(attribute, "type_name", type(attribute).__name__))
                for attribute in metadata._attributes.values()
            }
            return frame, declared
    except Exception as exc:
        raise DatasetError(f"Could not parse {path} as {suffix[1:].upper()}: {exc}") from exc

    raise DatasetError(f"Unsupported dataset format {suffix!r} for {path}; expected .csv or .arff")


def _load_kitchenham_arff(text: str) -> tuple[pd.DataFrame, dict[str, str]]:
    """Parse the public Kitchenham ARFF while preserving its full date precision."""
    data_marker = re.search(r"(?im)^\s*@data\s*$", text)
    if data_marker is None:
        raise DatasetError("Kitchenham ARFF is missing @data")
    header, body = text[:data_marker.start()], text[data_marker.end():]
    attributes = re.findall(r"(?im)^\s*@attribute\s+([^\s]+)\s+(.+?)\s*$", header)
    if not attributes:
        raise DatasetError("Kitchenham ARFF has no declared attributes")
    columns = [name.strip("'\"") for name, _ in attributes]
    types = {name.strip("'\""): kind.strip() for name, kind in attributes}
    rows = [
        [value.strip() if value.strip() != "?" else None for value in row]
        for row in csv.reader(io.StringIO(body), skipinitialspace=True)
        if row and any(value.strip() for value in row)
    ]
    if any(len(row) != len(columns) for row in rows):
        raise DatasetError("Kitchenham ARFF contains a row with a field count that differs from its schema")
    frame = pd.DataFrame(rows, columns=columns)
    for name, kind in types.items():
        lower = kind.casefold()
        if lower.startswith("numeric") or lower.startswith("real") or lower.startswith("integer"):
            frame[name] = pd.to_numeric(frame[name], errors="coerce")
        elif lower.startswith("date"):
            if '"YYYY-MM-DD"' not in kind:
                raise DatasetError(f"Unsupported Kitchenham date declaration for {name}: {kind}")
            frame[name] = pd.to_datetime(frame[name], format="%Y-%m-%d", errors="coerce")
        else:
            frame[name] = frame[name].astype("string")
    return frame, types


def normalize_missing_values(
    frame: pd.DataFrame,
    sentinel_rules: Mapping[str, Any] | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Copy a frame and replace configured, column-specific sentinels with NA.

    Rules accept either a scalar (e.g. ``{"TeamExp": -1}``) or a mapping with
    a ``sentinel`` key as used in the dataset YAML files. No global replacement
    is performed because numeric values can be valid in other columns.
    Returns the copied frame and number of replacements by column.
    """
    result = frame.copy(deep=True)
    counts: dict[str, int] = {}
    for column, rule in (sentinel_rules or {}).items():
        if column not in result.columns:
            raise DatasetError(f"Missing-value rule refers to absent column {column!r}")
        sentinel = rule.get("sentinel") if isinstance(rule, Mapping) else rule
        if sentinel is None:
            raise DatasetError(f"Missing-value rule for {column!r} has no sentinel")
        mask = result[column].eq(sentinel)
        counts[column] = int(mask.sum())
        result.loc[mask, column] = pd.NA
    return result, counts


def apply_row_filter(
    frame: pd.DataFrame,
    filter_spec: Mapping[str, Any] | None = None,
    *,
    row_id_column: str | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Apply a preregistered analysis-row filter and retain audit information.

    Filtering is intentionally separate from raw loading and must be specified
    by an approved panel config. ``complete_cases`` drops rows missing one or
    more named fields, after configured sentinels have been normalized.
    """
    spec = dict(filter_spec or {})
    method = spec.get("method", "none")
    if method in (None, "none"):
        return frame.copy(deep=True).reset_index(drop=True), {
            "method": "none",
            "rows_before": int(len(frame)),
            "rows_after": int(len(frame)),
            "rows_dropped": 0,
            "dropped_row_ids": [],
        }
    if method != "complete_cases":
        raise DatasetError(f"Unsupported row-filter method: {method!r}")
    columns = list(spec.get("columns", []))
    if not columns:
        raise DatasetError("complete_cases row filter requires one or more columns")
    absent = [column for column in columns if column not in frame.columns]
    if absent:
        raise DatasetError(f"Row filter refers to absent columns: {absent}")
    if row_id_column and row_id_column not in frame.columns:
        raise DatasetError(f"Configured row ID column {row_id_column!r} is absent")
    keep = frame[columns].notna().all(axis=1)
    dropped_ids = (
        frame.loc[~keep, row_id_column].astype(str).tolist()
        if row_id_column
        else frame.index[~keep].astype(int).tolist()
    )
    result = frame.loc[keep].copy().reset_index(drop=True)
    return result, {
        "method": "complete_cases",
        "columns": columns,
        "rows_before": int(len(frame)),
        "rows_after": int(len(result)),
        "rows_dropped": int((~keep).sum()),
        "dropped_row_ids": dropped_ids,
    }


def validate_dataset(
    frame: pd.DataFrame,
    *,
    target: str,
    expected_rows: int | None = None,
    require_positive_target: bool = True,
) -> dict[str, Any]:
    """Return schema/target diagnostics; do not drop or repair any observations."""
    if target not in frame.columns:
        raise DatasetError(f"Target column {target!r} not found. Available columns: {list(frame.columns)}")

    values = pd.to_numeric(frame[target], errors="coerce")
    invalid = values.isna() | ~values.map(lambda value: pd.notna(value) and abs(value) != float("inf"))
    if require_positive_target:
        invalid |= values.le(0)

    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "expected_rows": expected_rows,
        "row_count_matches": expected_rows is None or len(frame) == expected_rows,
        "target": target,
        "target_missing": int(frame[target].isna().sum()),
        "target_non_numeric": int(pd.to_numeric(frame[target], errors="coerce").isna().sum()),
        "target_non_positive": int(values.le(0).sum()),
        "target_non_finite": int((~values.map(lambda value: pd.notna(value) and abs(value) != float("inf"))).sum()),
        "invalid_target_rows": [int(index) for index in frame.index[invalid]],
        "duplicate_rows": int(frame.duplicated().sum()),
        "columns_in_source_order": list(frame.columns),
    }
