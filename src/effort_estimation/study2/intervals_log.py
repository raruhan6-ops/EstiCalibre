"""Log-scale split conformal and CQR intervals (protocol §6).

The v0.5 interval functions clip lower bounds at zero on the hours scale, which is
wrong on the log scale, so Study 2 uses these dedicated versions. The finite-sample
rank is the shared v0.5 ``conformal_rank``.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from ..splits import conformal_rank


def _positive(name: str, values: Any) -> np.ndarray:
    array = np.asarray(values, dtype=float).reshape(-1)
    if array.size == 0 or not np.isfinite(array).all() or (array <= 0).any():
        raise ValueError(f"{name} must be a non-empty vector of finite positive values")
    return array


def _finite(name: str, values: Any) -> np.ndarray:
    array = np.asarray(values, dtype=float).reshape(-1)
    if array.size == 0 or not np.isfinite(array).all():
        raise ValueError(f"{name} must be a non-empty vector of finite values")
    return array


def log_split_conformal(
    y_calibration: Any,
    calibration_prediction: Any,
    test_prediction: Any,
    *,
    coverage: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, float | int]]:
    """Score s = |log y - log yhat|; interval [yhat * exp(-q), yhat * exp(q)]."""
    if not (0 < coverage < 1):
        raise ValueError("coverage must be strictly between 0 and 1")
    y_cal = _positive("y_calibration", y_calibration)
    pred_cal = _positive("calibration_prediction", calibration_prediction)
    pred_test = _positive("test_prediction", test_prediction)
    if y_cal.shape != pred_cal.shape:
        raise ValueError("Calibration actuals and predictions must have the same length")
    rank = conformal_rank(len(y_cal), 1.0 - coverage)
    scores = np.sort(np.abs(np.log(y_cal) - np.log(pred_cal)))
    q = float(scores[rank - 1])
    lower, upper = pred_test * np.exp(-q), pred_test * np.exp(q)
    return lower, upper, {
        "calibration_count": int(len(y_cal)),
        "coverage": float(coverage),
        "rank": int(rank),
        "threshold_log": q,
    }


def log_cqr(
    y_calibration: Any,
    calibration_lower_log: Any,
    calibration_upper_log: Any,
    test_lower_log: Any,
    test_upper_log: Any,
    *,
    coverage: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, float | int]]:
    """Standard CQR on log hours, returned on the hours scale.

    Quantile bounds must already be ordered (lower <= upper); crossing pairs are
    reordered and counted by ``QuantilePair.predict_log``.
    """
    if not (0 < coverage < 1):
        raise ValueError("coverage must be strictly between 0 and 1")
    log_y = np.log(_positive("y_calibration", y_calibration))
    cal_lo, cal_hi = _finite("calibration_lower_log", calibration_lower_log), _finite("calibration_upper_log", calibration_upper_log)
    test_lo, test_hi = _finite("test_lower_log", test_lower_log), _finite("test_upper_log", test_upper_log)
    if not (log_y.shape == cal_lo.shape == cal_hi.shape) or test_lo.shape != test_hi.shape:
        raise ValueError("Quantile bounds and actuals must have matching shapes")
    if (cal_lo > cal_hi).any() or (test_lo > test_hi).any():
        raise ValueError("Quantile bounds must be ordered before CQR")
    rank = conformal_rank(len(log_y), 1.0 - coverage)
    scores = np.sort(np.maximum(cal_lo - log_y, log_y - cal_hi))
    correction = float(scores[rank - 1])
    lower_log, upper_log = test_lo - correction, test_hi + correction
    inverted = lower_log > upper_log
    if inverted.any():
        # A negative correction larger than half an interval's width inverts it. The protocol
        # does not specify this case; collapse to the midpoint (a zero-width interval) and count it.
        mid = (lower_log + upper_log) / 2
        lower_log = np.where(inverted, mid, lower_log)
        upper_log = np.where(inverted, mid, upper_log)
    return np.exp(lower_log), np.exp(upper_log), {
        "calibration_count": int(len(log_y)),
        "coverage": float(coverage),
        "rank": int(rank),
        "correction_log": correction,
        "inverted_after_correction": int(inverted.sum()),
    }


def absolute_log_error(actual: Any, predicted: Any) -> np.ndarray:
    return np.abs(np.log(_positive("actual", actual)) - np.log(_positive("predicted", predicted)))
