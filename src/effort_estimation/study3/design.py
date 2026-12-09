"""Quarterly rolling-origin design (protocol §4, decision S3-D9).

Strata are integer codes ``YYYYQ`` (e.g. 20121 for 2012Q1) so they fit the Study 2
``Origin.test_year`` field and sort chronologically. The annual design (sensitivity 1)
and the project-grouped design (sensitivity 2) reuse the Study 2 functions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..study2.design import Origin, check_disjoint


def quarter_code(period: pd.Period) -> int:
    return int(period.year) * 10 + int(period.quarter)


def quarter_from_code(code: int) -> pd.Period:
    return pd.Period(year=code // 10, quarter=code % 10, freq="Q")


def quarterly_origins(
    tasks: pd.DataFrame,
    first: str,
    last: str,
    *,
    test_tasks: pd.DataFrame | None = None,
) -> list[Origin]:
    """Fit/calibration/test sets for each test quarter Q (origin O = first instant of Q,
    P = the quarter before Q):

    - fit: EstimateOn < start of P and CompletedOn < O (label known at the origin)
    - calibration: EstimateOn in P and CompletedOn < O
    - test: EstimateOn in Q

    ``EstimateOn`` is the CESAW start timestamp (the cutoff). ``test_tasks`` optionally
    restricts the test pool; it defaults to ``tasks``.
    """
    for column in ("EstimateOn", "CompletedOn"):
        if column not in tasks.columns:
            raise ValueError(f"tasks must contain {column}")
    if not tasks.index.is_unique:
        raise ValueError("Row index must be unique")
    pool = tasks if test_tasks is None else test_tasks
    origins: list[Origin] = []
    for period in pd.period_range(first, last, freq="Q"):
        origin, previous, following = period.start_time, (period - 1).start_time, (period + 1).start_time
        label_known = tasks["CompletedOn"].notna() & (tasks["CompletedOn"] < origin)
        fit = tasks.index[(tasks["EstimateOn"] < previous) & label_known]
        calibration = tasks.index[(tasks["EstimateOn"] >= previous) & (tasks["EstimateOn"] < origin) & label_known]
        test = pool.index[(pool["EstimateOn"] >= origin) & (pool["EstimateOn"] < following)]
        result = Origin(
            test_year=quarter_code(period),
            origin_date=origin,
            fit=np.sort(np.asarray(fit)),
            calibration=np.sort(np.asarray(calibration)),
            test=np.sort(np.asarray(test)),
        )
        check_disjoint(result)
        for name, ids in (("fit", result.fit), ("calibration", result.calibration), ("test", result.test)):
            if len(ids) == 0:
                raise ValueError(f"Test quarter {period}: empty {name} set")
        origins.append(result)
    return origins


def q1_origins(origins: list[Origin]) -> list[Origin]:
    """Protocol §9 and §11: the Q1 origins only."""
    return [o for o in origins if o.test_year % 10 == 1]
