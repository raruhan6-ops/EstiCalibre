"""China fitting-data subsampling and auditable run-manifest helpers."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import platform
from typing import Any, Iterable

import numpy as np
import pandas as pd

from .splits import DataSplit


@dataclass(frozen=True)
class TrainingCondition:
    """One fit-size condition sharing its outer repetition's calibration/test rows."""

    outer_seed: int
    fit_fraction: float
    subsample: int
    sample_seed: int
    fit: np.ndarray
    calibration: np.ndarray
    test: np.ndarray

    @property
    def seed(self) -> int:
        """Outer repetition seed, matching the DataSplit interface."""
        return self.outer_seed

    def counts(self) -> dict[str, int]:
        return {"fit": len(self.fit), "calibration": len(self.calibration), "test": len(self.test)}


def china_training_conditions(
    split: DataSplit,
    *,
    fractions: Iterable[float] = (1.0, 0.75, 0.50, 0.25),
    subsamples_per_reduced_fraction: int = 10,
) -> list[TrainingCondition]:
    """Vary only the proper-fit subset; keep calibration/test rows fixed.

    The 100% condition is emitted once because repeated full-pool seeds would
    create exact duplicate fits. Reduced fractions get the requested number of
    deterministic subsamples. Counts use floor, with a minimum of two fit rows.
    """
    fractions = tuple(float(value) for value in fractions)
    if not fractions or any(value <= 0 or value > 1 for value in fractions):
        raise ValueError("fractions must be a non-empty sequence in (0, 1]")
    if len(set(fractions)) != len(fractions):
        raise ValueError("fractions must be unique")
    if subsamples_per_reduced_fraction < 1:
        raise ValueError("subsamples_per_reduced_fraction must be at least 1")
    if len(split.fit) < 2:
        raise ValueError("The outer proper-fit pool must contain at least two rows")

    conditions: list[TrainingCondition] = []
    for fraction in fractions:
        repetitions = 1 if fraction == 1.0 else subsamples_per_reduced_fraction
        subset_count = len(split.fit) if fraction == 1.0 else max(2, int(np.floor(len(split.fit) * fraction)))
        for subsample in range(repetitions):
            sample_seed = int(
                np.random.SeedSequence(
                    [int(split.seed), int(round(fraction * 10000)), int(subsample)]
                ).generate_state(1)[0]
            )
            if fraction == 1.0:
                fit_rows = np.sort(split.fit.copy())
            else:
                rng = np.random.default_rng(sample_seed)
                fit_rows = np.sort(rng.choice(split.fit, size=subset_count, replace=False))
            condition = TrainingCondition(
                outer_seed=int(split.seed),
                fit_fraction=fraction,
                subsample=subsample,
                sample_seed=sample_seed,
                fit=fit_rows,
                calibration=split.calibration.copy(),
                test=split.test.copy(),
            )
            _validate_training_condition(condition)
            conditions.append(condition)
    return conditions


def _validate_training_condition(condition: TrainingCondition) -> None:
    fit = set(map(int, condition.fit))
    calibration = set(map(int, condition.calibration))
    test = set(map(int, condition.test))
    if fit & calibration or fit & test or calibration & test:
        raise ValueError("Fit, calibration, and test rows must be pairwise disjoint")


def split_index_rows(
    conditions: Iterable[TrainingCondition],
    *,
    dataset: str = "china",
) -> list[dict[str, Any]]:
    """Flatten condition indices to a CSV-ready long-form representation."""
    rows: list[dict[str, Any]] = []
    for condition in conditions:
        common = {
            "dataset": dataset,
            "outer_seed": condition.outer_seed,
            "fit_fraction": condition.fit_fraction,
            "subsample": condition.subsample,
            "sample_seed": condition.sample_seed,
        }
        for split_name, indices in (
            ("fit", condition.fit),
            ("calibration", condition.calibration),
            ("test", condition.test),
        ):
            rows.extend({**common, "partition": split_name, "row_position": int(index)} for index in indices)
    return rows


def sha256_file(path: str | Path) -> str:
    """Hash a file in streaming chunks."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_run_manifest(
    *,
    experiment: str,
    dataset: str,
    source_file: str | Path,
    config_file: str | Path,
    random_seeds: Iterable[int],
    git_revision: str | None = None,
    notes: str = "",
    source_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create JSON-serializable provenance for one configured experiment run."""
    source = Path(source_file)
    config = Path(config_file)
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    packages = {}
    for distribution in ("numpy", "pandas", "scipy", "scikit-learn", "PyYAML"):
        try:
            packages[distribution] = version(distribution)
        except PackageNotFoundError:
            packages[distribution] = None
    return {
        "run_id": f"{experiment}-{dataset}-{timestamp.replace(':', '').replace('+00:00', 'Z')}",
        "experiment": experiment,
        "dataset": dataset,
        "created_utc": timestamp,
        "source_file": str(source),
        "source_sha256": sha256_file(source),
        "config_file": str(config),
        "config_sha256": sha256_file(config),
        "random_seeds": [int(seed) for seed in random_seeds],
        "git_revision": git_revision,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "package_versions": packages,
        "source_metadata": source_metadata or {},
        "notes": notes,
    }


def write_run_manifest(
    output_dir: str | Path,
    manifest: dict[str, Any],
    *,
    index_rows: Iterable[dict[str, Any]] | None = None,
) -> Path:
    """Write a run manifest and optional split-index table to a new run folder."""
    root = Path(output_dir) / str(manifest["run_id"])
    root.mkdir(parents=True, exist_ok=False)
    manifest_path = root / "run_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    if index_rows is not None:
        pd.DataFrame(index_rows).to_csv(root / "split_indices.csv", index=False)
    return root
