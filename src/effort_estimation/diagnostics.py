"""Exploratory data-quality diagnostics; nothing is removed automatically."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np
import pandas as pd


def data_quality_report(
    frame: pd.DataFrame,
    *,
    target: str,
    feature_columns: Sequence[str] | None = None,
    identifier_columns: Sequence[str] = (),
    categorical_columns: Sequence[str] = (),
    similar_distance_threshold: float = 0.05,
) -> dict[str, Any]:
    """Summarize missingness, constants, duplicates, near-duplicates, and IQR flags.

    Similarity is a simple mixed-type distance: numeric differences are scaled
    by each feature's IQR and clipped to [0, 1], categorical differences are
    0/1, and missing feature pairs are omitted. The score is diagnostic only,
    not a scientific definition of project similarity.
    """
    if target not in frame.columns:
        raise ValueError(f"Target column {target!r} is not in the data")
    ids = list(identifier_columns)
    requested_features = list(feature_columns) if feature_columns is not None else [
        column for column in frame.columns if column != target and column not in ids
    ]
    absent = [column for column in requested_features + ids if column not in frame.columns]
    if absent:
        raise ValueError(f"Configured columns are absent: {absent}")
    if target in requested_features:
        raise ValueError("Target must not be included in feature similarity diagnostics")
    if not (0 <= similar_distance_threshold <= 1):
        raise ValueError("similar_distance_threshold must be between 0 and 1")

    values = frame[requested_features]
    duplicate_groups = _duplicate_groups(values)
    similar_pairs = _similar_feature_pairs(
        values,
        categorical_columns=set(categorical_columns),
        threshold=similar_distance_threshold,
    )
    numeric = frame.select_dtypes(include=["number"]).drop(columns=ids, errors="ignore")
    iqr_flags = {
        column: _iqr_outlier_positions(numeric[column])
        for column in numeric.columns
        if numeric[column].notna().any()
    }
    target_numeric = pd.to_numeric(frame[target], errors="coerce")

    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "target": target,
        "target_summary": {
            "missing": int(target_numeric.isna().sum()),
            "min": _finite_or_none(target_numeric.min()),
            "median": _finite_or_none(target_numeric.median()),
            "max": _finite_or_none(target_numeric.max()),
        },
        "missing_by_column": {column: int(count) for column, count in frame.isna().sum().items()},
        "constant_columns": [column for column in frame if frame[column].nunique(dropna=True) <= 1],
        "duplicate_full_rows": int(frame.duplicated().sum()),
        "duplicate_feature_groups": duplicate_groups,
        "near_duplicate_feature_pairs": similar_pairs,
        "iqr_outlier_row_positions": iqr_flags,
        "note": "All flags are for review only; this report never removes or alters rows.",
    }


def _duplicate_groups(features: pd.DataFrame) -> list[dict[str, Any]]:
    if features.shape[1] == 0:
        return []
    duplicate_mask = features.duplicated(keep=False)
    if not duplicate_mask.any():
        return []
    rows = features.loc[duplicate_mask]
    groups = []
    for _, group in rows.groupby(list(features.columns), dropna=False, sort=False):
        positions = [int(features.index.get_loc(index)) for index in group.index]
        if len(positions) > 1:
            groups.append({"row_positions": positions})
    return groups


def _similar_feature_pairs(
    features: pd.DataFrame,
    *,
    categorical_columns: set[str],
    threshold: float,
) -> list[dict[str, Any]]:
    n_rows, n_features = features.shape
    if n_rows < 2 or n_features == 0:
        return []
    columns = list(features.columns)
    categorical = categorical_columns | {
        column for column in columns if not pd.api.types.is_numeric_dtype(features[column])
    }
    numeric = [column for column in columns if column not in categorical]
    scales = {}
    for column in numeric:
        q1, q3 = features[column].quantile([0.25, 0.75])
        scale = float(q3 - q1)
        if not np.isfinite(scale) or scale <= 0:
            scale = float(features[column].max() - features[column].min())
        scales[column] = scale if scale > 0 else 1.0

    pairs = []
    for left in range(n_rows - 1):
        for right in range(left + 1, n_rows):
            distances = []
            for column in columns:
                a, b = features.iloc[left][column], features.iloc[right][column]
                if pd.isna(a) or pd.isna(b):
                    continue
                if column in categorical:
                    distances.append(0.0 if a == b else 1.0)
                else:
                    distances.append(min(abs(float(a) - float(b)) / scales[column], 1.0))
            if distances:
                distance = float(np.mean(distances))
                if 0 < distance <= threshold:
                    pairs.append({"row_positions": [left, right], "distance": distance})
    return pairs


def _iqr_outlier_positions(values: pd.Series) -> list[int]:
    clean = values.dropna()
    if clean.empty:
        return []
    q1, q3 = clean.quantile([0.25, 0.75])
    spread = q3 - q1
    if not np.isfinite(spread) or spread <= 0:
        return []
    mask = (values < q1 - 1.5 * spread) | (values > q3 + 1.5 * spread)
    return [int(values.index.get_loc(index)) for index in values.index[mask.fillna(False)]]


def _finite_or_none(value: Any) -> float | None:
    return float(value) if pd.notna(value) and np.isfinite(value) else None
