"""Machine-readable experiment artifact writers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import pandas as pd


TABLE_ARTIFACTS = {
    "predictions": "predictions.csv",
    "intervals": "intervals.csv",
    "point_metrics": "point_metrics.csv",
    "interval_metrics": "interval_metrics.csv",
    "paired_comparisons": "paired_comparisons.csv",
    "feature_importance": "feature_importance.csv",
    "importance_rank_summary": "importance_rank_summary.csv",
    "importance_rank_pairs": "importance_rank_pairs.csv",
    "diagnostics_table": "diagnostics.csv",
    "cv_results": "cv_results.csv",
}


def write_experiment_artifacts(
    run_directory: str | Path,
    *,
    tables: Mapping[str, Any] | None = None,
    json_artifacts: Mapping[str, Any] | None = None,
) -> dict[str, str]:
    """Write named CSV/JSON outputs without overwriting existing artifact files.

    ``tables`` keys use ``TABLE_ARTIFACTS``. JSON artifact names must be simple
    filenames ending in ``.json``. Returned paths are relative to run folder.
    """
    root = Path(run_directory)
    root.mkdir(parents=True, exist_ok=True)
    written: dict[str, str] = {}
    for key, table in (tables or {}).items():
        if key not in TABLE_ARTIFACTS:
            raise ValueError(f"Unknown table artifact {key!r}; expected one of {sorted(TABLE_ARTIFACTS)}")
        filename = TABLE_ARTIFACTS[key]
        destination = root / filename
        if destination.exists():
            raise FileExistsError(f"Refusing to overwrite existing artifact: {destination}")
        frame = table.copy() if isinstance(table, pd.DataFrame) else pd.DataFrame(table)
        frame.to_csv(destination, index=False)
        written[key] = filename

    for filename, value in (json_artifacts or {}).items():
        path = Path(filename)
        if path.name != filename or path.suffix.lower() != ".json":
            raise ValueError(f"JSON artifact name must be a simple .json filename: {filename!r}")
        destination = root / filename
        if destination.exists():
            raise FileExistsError(f"Refusing to overwrite existing artifact: {destination}")
        destination.write_text(json.dumps(value, indent=2, sort_keys=True, default=_json_default), encoding="utf-8")
        written[path.stem] = filename

    index_path = root / "artifact_index.json"
    if index_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing artifact: {index_path}")
    index_path.write_text(json.dumps(written, indent=2, sort_keys=True), encoding="utf-8")
    return written


def _json_default(value: Any) -> Any:
    if hasattr(value, "item"):
        return value.item()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")
