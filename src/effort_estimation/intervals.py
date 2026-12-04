"""Split conformal and conformalized quantile prediction intervals."""
from __future__ import annotations

from typing import Any

import numpy as np

from .splits import conformal_rank


def _vector(name: str, values: Any) -> np.ndarray:
    result = np.asarray(values, dtype=float).reshape(-1)
    if result.size == 0 or not np.isfinite(result).all():
        raise ValueError(f"{name} must be a non-empty vector of finite values")
    return result


def validate_intervals(lower: Any, upper: Any) -> tuple[np.ndarray, np.ndarray]:
    """Check finite interval endpoints and enforce lower <= upper."""
    lo = _vector("lower", lower)
    hi = _vector("upper", upper)
    if lo.shape != hi.shape:
        raise ValueError(f"Lower and upper arrays differ in shape: {lo.shape} vs {hi.shape}")
    if (lo > hi).any():
        raise ValueError("Prediction interval has at least one lower endpoint above its upper endpoint")
    return lo, hi


def split_conformal_intervals(
    y_calibration: Any,
    calibration_prediction: Any,
    test_prediction: Any,
    *,
    coverage: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, float | int]]:
    """Calibrate absolute residual intervals on a held-out calibration sample."""
    if not (0 < coverage < 1):
        raise ValueError("coverage must be strictly between 0 and 1")
    y_cal = _vector("y_calibration", y_calibration)
    pred_cal = _vector("calibration_prediction", calibration_prediction)
    pred_test = _vector("test_prediction", test_prediction)
    if y_cal.shape != pred_cal.shape:
        raise ValueError("Calibration actuals and predictions must have the same length")

    miscoverage = 1.0 - coverage
    rank = conformal_rank(len(y_cal), miscoverage)
    scores = np.sort(np.abs(y_cal - pred_cal))
    threshold = float(scores[rank - 1])
    lower = np.maximum(0.0, pred_test - threshold)
    upper = pred_test + threshold
    lower, upper = validate_intervals(lower, upper)
    return lower, upper, {
        "calibration_count": int(len(y_cal)),
        "coverage": float(coverage),
        "miscoverage": float(miscoverage),
        "rank": int(rank),
        "threshold": threshold,
    }


def cqr_intervals(
    y_calibration: Any,
    calibration_lower: Any,
    calibration_upper: Any,
    test_lower: Any,
    test_upper: Any,
    *,
    coverage: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, float | int]]:
    """Conformalize fitted lower/upper conditional quantiles using CQR scores."""
    if not (0 < coverage < 1):
        raise ValueError("coverage must be strictly between 0 and 1")
    y_cal = _vector("y_calibration", y_calibration)
    cal_lo, cal_hi = validate_intervals(calibration_lower, calibration_upper)
    test_lo, test_hi = validate_intervals(test_lower, test_upper)
    if y_cal.shape != cal_lo.shape:
        raise ValueError("Calibration actuals and quantile bounds must have the same length")

    miscoverage = 1.0 - coverage
    rank = conformal_rank(len(y_cal), miscoverage)
    # Standard CQR conformity score; scores may be negative when y lies well
    # inside the predicted quantile interval.
    scores = np.sort(np.maximum(cal_lo - y_cal, y_cal - cal_hi))
    correction = float(scores[rank - 1])
    lower = np.maximum(0.0, test_lo - correction)
    upper = test_hi + correction
    lower, upper = validate_intervals(lower, upper)
    return lower, upper, {
        "calibration_count": int(len(y_cal)),
        "coverage": float(coverage),
        "miscoverage": float(miscoverage),
        "rank": int(rank),
        "correction": correction,
    }
