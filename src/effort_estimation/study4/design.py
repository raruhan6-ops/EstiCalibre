"""Study 4 evaluation design (protocol §4, S4-D10; Amendment 1).

Annual rolling origins. Origin O = 00:00 UTC, 1 January of test year Y.

- Training pool: eligible issues resolved before O **and** with order time before O
  (Amendment 1: an issue whose estimate was recorded after its resolution must not
  enter training before its own order time).
- Calibration: the ``calibration_size`` pool issues with the latest order time (ties by
  issue key); fit: the rest of the pool.
- Test: issues of the evaluated population with order time in [O, next O).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from ..study2.design import Origin, check_disjoint


def _pool_order(issues: pd.DataFrame, pool: pd.Index) -> np.ndarray:
    part = issues.loc[pool, ["OrderTime", "IssueKey"]].sort_values(["OrderTime", "IssueKey"])
    return part.index.to_numpy()


def annual_origins(
    issues: pd.DataFrame,
    test_years: list[int] | tuple[int, ...],
    *,
    test_mask: np.ndarray | pd.Series,
    calibration_size: int | None = 300,
    calibration_fraction: float | None = None,
    min_calibration: int = 30,
    pool_mask: np.ndarray | pd.Series | None = None,
) -> list[Origin]:
    """Fit / calibration / test issue IDs for each test year.

    ``test_mask``: issues eligible for testing (population P, S1 or S2).
    ``pool_mask``: issues eligible for training (default: all).
    Calibration is either a fixed size (protocol §4) or, for sensitivity 4, a fraction of
    the pool with a minimum (``calibration_fraction``, ``min_calibration``).
    """
    if not issues.index.is_unique:
        raise ValueError("Issue index must be unique")
    test_mask = np.asarray(test_mask, bool)
    pool_ok = np.ones(len(issues), bool) if pool_mask is None else np.asarray(pool_mask, bool)
    order, resolved = issues["OrderTime"], issues["Resolved"]
    origins = []
    for year in sorted(int(y) for y in test_years):
        start, end = pd.Timestamp(year=year, month=1, day=1), pd.Timestamp(year=year + 1, month=1, day=1)
        in_pool = pool_ok & resolved.notna().to_numpy() & (resolved < start).to_numpy() & (order < start).to_numpy()
        ordered = _pool_order(issues, issues.index[in_pool])
        if calibration_fraction is not None:
            n_cal = max(min_calibration, math.ceil(calibration_fraction * len(ordered)))
        else:
            n_cal = int(calibration_size)
        if len(ordered) <= n_cal:
            raise ValueError(f"Test year {year}: training pool of {len(ordered)} cannot supply {n_cal} calibration issues and a fit set")
        calibration, fit = ordered[-n_cal:], ordered[:-n_cal]
        test = issues.index[test_mask & (order >= start).to_numpy() & (order < end).to_numpy()]
        result = Origin(test_year=year, origin_date=start, fit=np.sort(fit), calibration=np.sort(calibration),
                        test=np.sort(np.asarray(test)))
        check_disjoint(result)
        if len(result.test) == 0:
            raise ValueError(f"Test year {year}: empty test set")
        origins.append(result)
    return origins
