"""Held-out permutation importance for the selected B and C models (protocol §11).

Descriptive only: increase in test-set MAE (hours) when one input column is shuffled.
Not causal, and never used to change models.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ..inference import importance_rank_stability
from .conditions import MLCondition


def permutation_importance_hours(
    model: MLCondition,
    tasks: pd.DataFrame,
    *,
    repetitions: int,
    seed: int,
) -> pd.DataFrame:
    if repetitions < 1:
        raise ValueError("repetitions must be positive")
    X = model.features(tasks)
    y = tasks["HoursActual"].to_numpy(float)
    baseline = float(np.mean(np.abs(y - model.predict_from_features(X))))
    rng = np.random.default_rng(seed)
    rows = []
    for column in X.columns:
        increases = []
        for _ in range(repetitions):
            shuffled = X.copy()
            shuffled[column] = rng.permutation(shuffled[column].to_numpy())
            increases.append(float(np.mean(np.abs(y - model.predict_from_features(shuffled)))) - baseline)
        rows.append(
            {
                "feature": column,
                "importance_mean": float(np.mean(increases)),
                "importance_std": float(np.std(increases, ddof=1)) if repetitions > 1 else 0.0,
                "repetitions": repetitions,
                "baseline_mae": baseline,
            }
        )
    return pd.DataFrame(rows)


def importance_stability(importance: pd.DataFrame) -> dict[str, Any]:
    """Rank stability across origins, per condition, using the v0.5 summary helper."""
    result: dict[str, Any] = {}
    for condition, frame in importance.groupby("condition"):
        wide = frame.pivot(index="test_year", columns="feature", values="importance_mean").reset_index()
        wide = wide.rename(columns={"test_year": "fit_id"})
        summary, pairwise = importance_rank_stability(wide, fit_column="fit_id", top_k=3)
        result[condition] = {"summary": summary.to_dict(orient="records"), "pairwise": pairwise.to_dict(orient="records")}
    return result
