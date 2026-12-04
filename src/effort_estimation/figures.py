"""Manuscript-oriented figures from exported experiment tables."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def plot_coverage_width(
    interval_metrics: pd.DataFrame,
    output_path: str | Path,
    *,
    dataset: str | None = None,
    model: str | None = None,
    target_transform: str | None = None,
) -> Path:
    """Plot empirical PICP against MPIW, distinguishing method and level."""
    frame = interval_metrics.copy()
    required = {"dataset", "model", "method", "nominal_coverage", "picp", "mpiw"}
    absent = required - set(frame.columns)
    if absent:
        raise ValueError(f"Interval metric table is missing columns: {sorted(absent)}")
    for column, value in (("dataset", dataset), ("model", model), ("target_transform", target_transform)):
        if value is not None:
            if column not in frame.columns:
                raise ValueError(f"Cannot filter by {column!r}; column is absent")
            frame = frame.loc[frame[column] == value]
        elif column in frame.columns and frame[column].nunique(dropna=False) > 1:
            raise ValueError(f"Select a single {column} before plotting coverage against width")
    if frame.empty:
        raise ValueError("No interval metric rows match the requested selection")

    summary = frame.groupby(["method", "nominal_coverage"], as_index=False).agg(
        picp_mean=("picp", "mean"),
        picp_sd=("picp", "std"),
        mpiw_mean=("mpiw", "mean"),
    )
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    methods = list(summary["method"].drop_duplicates())
    marker_set = ["o", "s", "^", "D", "v", "P"]
    markers = {method: marker_set[index % len(marker_set)] for index, method in enumerate(methods)}
    for method in methods:
        data = summary.loc[summary["method"] == method]
        ax.scatter(data["mpiw_mean"], data["picp_mean"], marker=markers[method], s=65, label=method)
        for row in data.itertuples(index=False):
            ax.annotate(f"{row.nominal_coverage:.0%}", (row.mpiw_mean, row.picp_mean), xytext=(4, 4), textcoords="offset points", fontsize=8)
    ax.set_xlabel("Mean prediction interval width (native effort unit)")
    ax.set_ylabel("Empirical prediction interval coverage")
    ax.set_ylim(-0.02, 1.02)
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False)
    title_parts = [value for value in (dataset, model, target_transform) if value]
    if title_parts:
        ax.set_title(" | ".join(title_parts))
    return _save_figure(fig, output_path)


def plot_training_fraction(
    metrics: pd.DataFrame,
    output_path: str | Path,
    *,
    metric: str = "mae",
    dataset: str = "china",
    target_transform: str | None = None,
) -> Path:
    """Plot mean performance by fitting fraction with SD across split runs.

    Error bars show descriptive variation across repetitions, not a confidence
    interval or independent-sample inferential uncertainty.
    """
    required = {"dataset", "fit_fraction", "model", metric}
    absent = required - set(metrics.columns)
    if absent:
        raise ValueError(f"Training-fraction table is missing columns: {sorted(absent)}")
    frame = metrics.loc[metrics["dataset"] == dataset].copy()
    if target_transform is not None:
        if "target_transform" not in frame.columns:
            raise ValueError("Metrics table has no target_transform column")
        frame = frame.loc[frame["target_transform"] == target_transform]
    if frame.empty:
        raise ValueError(f"No metrics found for dataset {dataset!r}")
    group_columns = ["fit_fraction", "model"]
    if "target_transform" in frame.columns and target_transform is None:
        group_columns.append("target_transform")
    summary = frame.groupby(group_columns, as_index=False).agg(
        mean=(metric, "mean"),
        sd=(metric, "std"),
    )
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    line_columns = ["model"] + (["target_transform"] if "target_transform" in summary.columns else [])
    for grouping_value, rows in summary.groupby(line_columns, sort=False):
        rows = rows.sort_values("fit_fraction")
        yerr = rows["sd"].fillna(0.0).to_numpy()
        label = " | ".join(grouping_value) if isinstance(grouping_value, tuple) else str(grouping_value)
        ax.errorbar(rows["fit_fraction"], rows["mean"], yerr=yerr, marker="o", capsize=3, label=label)
    ax.set_xlabel("Fraction of proper model-fitting data")
    ax.set_ylabel(f"{metric.upper()} (native effort unit)")
    ax.set_xlim(0, 1.03)
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False)
    ax.set_title(f"{dataset}: {metric.upper()} by fitting-data availability")
    return _save_figure(fig, output_path)


def plot_interval_examples(
    intervals: pd.DataFrame,
    output_path: str | Path,
    *,
    dataset: str,
    model: str,
    method: str,
    nominal_coverage: float,
    outer_seed: int,
    max_projects: int = 40,
) -> Path:
    """Plot actual outcomes and their intervals for one held-out split."""
    required = {"dataset", "model", "method", "nominal_coverage", "outer_seed", "actual", "lower", "upper", "row_position"}
    absent = required - set(intervals.columns)
    if absent:
        raise ValueError(f"Interval prediction table is missing columns: {sorted(absent)}")
    if max_projects < 1:
        raise ValueError("max_projects must be at least 1")
    selected = intervals.loc[
        (intervals["dataset"] == dataset)
        & (intervals["model"] == model)
        & (intervals["method"] == method)
        & (intervals["nominal_coverage"] == nominal_coverage)
        & (intervals["outer_seed"] == outer_seed)
    ].sort_values("actual")
    if selected.empty:
        raise ValueError("No interval predictions match the requested split and method")
    selected = selected.head(max_projects)
    x = np.arange(len(selected))
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    ax.vlines(x, selected["lower"], selected["upper"], color="#5b8db8", linewidth=1.2, alpha=0.85)
    ax.scatter(x, selected["actual"], s=18, color="#b23a48", zorder=3, label="Actual effort")
    ax.scatter(x, selected["lower"], s=10, marker="_", color="#1f4e79", label="Interval bounds")
    ax.scatter(x, selected["upper"], s=10, marker="_", color="#1f4e79")
    ax.set_xlabel("Held-out projects, ordered by actual effort")
    ax.set_ylabel("Effort (native unit)")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(frameon=False)
    ax.set_title(f"{dataset} | {model} | {method} | {nominal_coverage:.0%} interval | seed {outer_seed}")
    return _save_figure(fig, output_path)


def _save_figure(figure: Any, output_path: str | Path) -> Path:
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(destination, dpi=300, bbox_inches="tight")
    plt.close(figure)
    return destination
