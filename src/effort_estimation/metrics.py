"""Point-prediction metrics reported in each dataset's native effort unit."""
from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def point_metrics(actual: Any, predicted: Any) -> dict[str, float | int]:
    """Compute MAE, RMSE, MdAE, and R-squared after validating paired values."""
    y_true = np.asarray(actual, dtype=float).reshape(-1)
    y_pred = np.asarray(predicted, dtype=float).reshape(-1)
    if y_true.shape != y_pred.shape:
        raise ValueError(f"Actual and predicted arrays differ in shape: {y_true.shape} vs {y_pred.shape}")
    if y_true.size == 0:
        raise ValueError("At least one paired actual/predicted value is required")
    if not np.isfinite(y_true).all() or not np.isfinite(y_pred).all():
        raise ValueError("Actual and predicted values must all be finite")
    if (y_true < 0).any():
        raise ValueError("Actual effort values must be non-negative")
    if y_true.size < 2:
        raise ValueError("At least two test observations are needed for R-squared")

    errors = y_true - y_pred
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "mdae": float(np.median(np.abs(errors))),
        "r2": float(r2_score(y_true, y_pred)),
        "n": int(y_true.size),
    }


def interval_metrics(
    actual: Any,
    lower: Any,
    upper: Any,
    *,
    nominal_coverage: float,
    width_normalizer: float,
) -> dict[str, float | int]:
    """Compute PICP, MPIW, NMIW, and the proper interval score."""
    y = np.asarray(actual, dtype=float).reshape(-1)
    lo = np.asarray(lower, dtype=float).reshape(-1)
    hi = np.asarray(upper, dtype=float).reshape(-1)
    if y.size == 0 or y.shape != lo.shape or y.shape != hi.shape:
        raise ValueError("Actuals and interval endpoints must be non-empty arrays with equal lengths")
    if not np.isfinite(y).all() or not np.isfinite(lo).all() or not np.isfinite(hi).all():
        raise ValueError("Actuals and interval endpoints must all be finite")
    if (y < 0).any():
        raise ValueError("Actual effort values must be non-negative")
    if (lo > hi).any():
        raise ValueError("At least one lower interval endpoint exceeds its upper endpoint")
    if not (0 < nominal_coverage < 1):
        raise ValueError("nominal_coverage must be strictly between 0 and 1")
    if not np.isfinite(width_normalizer) or width_normalizer <= 0:
        raise ValueError("width_normalizer must be finite and positive")

    alpha = 1.0 - nominal_coverage
    width = hi - lo
    below = y < lo
    above = y > hi
    score = width.copy()
    score[below] += (2.0 / alpha) * (lo[below] - y[below])
    score[above] += (2.0 / alpha) * (y[above] - hi[above])
    return {
        "picp": float(np.mean((y >= lo) & (y <= hi))),
        "mpiw": float(np.mean(width)),
        "nmiw": float(np.mean(width) / width_normalizer),
        "interval_score": float(np.mean(score)),
        "nominal_coverage": float(nominal_coverage),
        "width_normalizer": float(width_normalizer),
        "n": int(y.size),
    }
