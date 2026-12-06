"""Rolling-origin annual evaluation design (protocol §4, decision D13)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Origin:
    """Task IDs (index values) for one test year."""

    test_year: int
    origin_date: pd.Timestamp
    fit: np.ndarray
    calibration: np.ndarray
    test: np.ndarray

    def counts(self) -> dict[str, int]:
        return {"fit": len(self.fit), "calibration": len(self.calibration), "test": len(self.test)}


def rolling_origins(
    tasks: pd.DataFrame,
    test_years: list[int] | tuple[int, ...],
    *,
    test_tasks: pd.DataFrame | None = None,
) -> list[Origin]:
    """Build fit/calibration/test task sets for each test year.

    ``tasks`` is the population used for fitting and calibration. ``test_tasks``
    optionally restricts the test set (e.g. the strict-timing sensitivity); it
    defaults to ``tasks``. Rules, with origin O = 1 Jan Y:

    - fit: EstimateOn < 1 Jan (Y-1) and CompletedOn < O (label known at origin)
    - calibration: EstimateOn in year Y-1 and CompletedOn < O
    - test: EstimateOn in year Y
    """
    for column in ("EstimateOn", "CompletedOn"):
        if column not in tasks.columns:
            raise ValueError(f"tasks must contain {column}")
    if not tasks.index.is_unique:
        raise ValueError("Task index must be unique")
    test_pool = tasks if test_tasks is None else test_tasks
    origins: list[Origin] = []
    for year in sorted(int(y) for y in test_years):
        origin = pd.Timestamp(year=year, month=1, day=1)
        previous = pd.Timestamp(year=year - 1, month=1, day=1)
        following = pd.Timestamp(year=year + 1, month=1, day=1)
        label_known = tasks["CompletedOn"].notna() & (tasks["CompletedOn"] < origin)
        fit = tasks.index[(tasks["EstimateOn"] < previous) & label_known]
        calibration = tasks.index[
            (tasks["EstimateOn"] >= previous) & (tasks["EstimateOn"] < origin) & label_known
        ]
        test = test_pool.index[(test_pool["EstimateOn"] >= origin) & (test_pool["EstimateOn"] < following)]
        result = Origin(
            test_year=year,
            origin_date=origin,
            fit=np.sort(np.asarray(fit)),
            calibration=np.sort(np.asarray(calibration)),
            test=np.sort(np.asarray(test)),
        )
        check_disjoint(result)
        for name, ids in (("fit", result.fit), ("calibration", result.calibration), ("test", result.test)):
            if len(ids) == 0:
                raise ValueError(f"Test year {year}: empty {name} set")
        origins.append(result)
    return origins


def project_folds(tasks: pd.DataFrame, *, n_folds: int, seed: int, group_column: str = "ProjectCode") -> dict[str, int]:
    """Assign each project to one of ``n_folds`` folds, balancing task counts.

    Projects are shuffled with ``seed`` (tie-breaking), then placed largest-first
    into the fold with the fewest tasks so far.
    """
    sizes = tasks.groupby(group_column).size()
    if len(sizes) < n_folds:
        raise ValueError(f"Need at least {n_folds} groups, found {len(sizes)}")
    rng = np.random.default_rng(seed)
    shuffled = list(sizes.index[rng.permutation(len(sizes))])
    ordered = sorted(shuffled, key=lambda g: -int(sizes[g]))  # stable: ties keep shuffled order
    totals = [0] * n_folds
    assignment: dict[str, int] = {}
    for group in ordered:
        fold = int(np.argmin(totals))
        assignment[group] = fold
        totals[fold] += int(sizes[group])
    return assignment


def project_grouped_splits(
    tasks: pd.DataFrame, *, n_folds: int = 5, seed: int, group_column: str = "ProjectCode"
) -> list[Origin]:
    """Protocol §10 sensitivity 2: fold k is test, fold k+1 calibration, the rest fit.

    Time is ignored (no label-availability rule). ``test_year`` holds the fold number
    (1..n_folds) and ``origin_date`` is NaT.
    """
    assignment = project_folds(tasks, n_folds=n_folds, seed=seed, group_column=group_column)
    fold_of = tasks[group_column].map(assignment).to_numpy()
    splits: list[Origin] = []
    for k in range(n_folds):
        cal_fold = (k + 1) % n_folds
        split = Origin(
            test_year=k + 1,
            origin_date=pd.NaT,
            fit=np.sort(np.asarray(tasks.index[(fold_of != k) & (fold_of != cal_fold)])),
            calibration=np.sort(np.asarray(tasks.index[fold_of == cal_fold])),
            test=np.sort(np.asarray(tasks.index[fold_of == k])),
        )
        check_disjoint(split)
        splits.append(split)
    return splits


def subsample_fit(origin: Origin, *, fraction: float, seed: int) -> Origin:
    """Protocol §9: random fit subset (without replacement); calibration and test unchanged."""
    if not (0 < fraction <= 1):
        raise ValueError("fraction must be in (0, 1]")
    size = max(2, int(np.floor(len(origin.fit) * fraction)))
    rng = np.random.default_rng(seed)
    chosen = np.sort(rng.choice(origin.fit, size=size, replace=False))
    return Origin(origin.test_year, origin.origin_date, chosen, origin.calibration, origin.test)


def check_disjoint(origin: Origin) -> None:
    sets = {"fit": set(origin.fit), "calibration": set(origin.calibration), "test": set(origin.test)}
    for a, b in (("fit", "calibration"), ("fit", "test"), ("calibration", "test")):
        overlap = sets[a] & sets[b]
        if overlap:
            raise ValueError(f"Test year {origin.test_year}: {a} and {b} share tasks {sorted(overlap)[:5]}")
