"""Reproducible proper-fit/calibration/test partition utilities."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

import numpy as np
from sklearn.model_selection import train_test_split


@dataclass(frozen=True)
class DataSplit:
    """Positional row indices for one outer evaluation repetition."""

    seed: int
    fit: np.ndarray
    calibration: np.ndarray
    test: np.ndarray

    def counts(self) -> dict[str, int]:
        return {"fit": len(self.fit), "calibration": len(self.calibration), "test": len(self.test)}


def repeated_holdout_splits(
    n_rows: int,
    *,
    seeds: Iterator[int] | list[int] | tuple[int, ...],
    test_fraction: float = 0.20,
    calibration_fraction: float = 0.20,
) -> list[DataSplit]:
    """Generate deterministic disjoint fit/calibration/test indices.

    Fractions are relative to the full dataset. Test is split off first, then
    calibration is selected from the remaining rows. Rounding follows
    scikit-learn's ``ceil`` behavior for fractional test sizes.
    """
    if n_rows < 3:
        raise ValueError("At least 3 rows are required for fit/calibration/test partitions")
    if not (0 < test_fraction < 1 and 0 < calibration_fraction < 1):
        raise ValueError("test_fraction and calibration_fraction must be between 0 and 1")
    if test_fraction + calibration_fraction >= 1:
        raise ValueError("test_fraction + calibration_fraction must be less than 1")

    positions = np.arange(n_rows)
    splits: list[DataSplit] = []
    for seed in seeds:
        fit_and_calibration, test = train_test_split(
            positions, test_size=test_fraction, random_state=int(seed), shuffle=True
        )
        # Convert the full-data calibration fraction to the remaining pool's scale.
        calibration_size = calibration_fraction / (1.0 - test_fraction)
        fit, calibration = train_test_split(
            fit_and_calibration,
            test_size=calibration_size,
            random_state=int(seed) + 1,
            shuffle=True,
        )
        splits.append(
            DataSplit(
                seed=int(seed),
                fit=np.sort(fit),
                calibration=np.sort(calibration),
                test=np.sort(test),
            )
        )
    return splits


def conformal_rank(calibration_count: int, miscoverage: float) -> int:
    """Return the split-conformal finite-sample rank, or raise if unsupported."""
    if calibration_count < 1:
        raise ValueError("calibration_count must be at least 1")
    if not (0 < miscoverage < 1):
        raise ValueError("miscoverage must be strictly between 0 and 1")
    rank = int(np.ceil((calibration_count + 1) * (1 - miscoverage)))
    if rank > calibration_count:
        raise ValueError(
            f"No finite split-conformal threshold: rank {rank} exceeds calibration size {calibration_count}"
        )
    return rank
