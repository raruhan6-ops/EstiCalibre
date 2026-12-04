"""Paired project-level comparisons and explanation stability summaries."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import rankdata, wilcoxon
from sklearn.inspection import permutation_importance


def paired_mae_comparison(
    actual: Any,
    predicted_a: Any,
    predicted_b: Any,
    *,
    model_a: str = "A",
    model_b: str = "B",
    bootstrap_repetitions: int = 2000,
    confidence: float = 0.95,
    random_state: int = 0,
) -> dict[str, float | int | str]:
    """Compare absolute errors on one paired row per project.

    The reported difference is MAE(A) - MAE(B), so positive values favor B.
    If predictions come from repeated holdout, aggregate each project's paired
    absolute loss across its test appearances before calling this function.
    This avoids treating repeated appearances of one project as independent.
    """
    y = np.asarray(actual, dtype=float).reshape(-1)
    a = np.asarray(predicted_a, dtype=float).reshape(-1)
    b = np.asarray(predicted_b, dtype=float).reshape(-1)
    if y.size < 2 or y.shape != a.shape or y.shape != b.shape:
        raise ValueError("Need at least two paired projects and equal-length actual/prediction arrays")
    if not np.isfinite(y).all() or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Comparison inputs must all be finite")
    if bootstrap_repetitions < 100:
        raise ValueError("Use at least 100 paired bootstrap repetitions")
    if not (0 < confidence < 1):
        raise ValueError("confidence must be strictly between 0 and 1")

    loss_a = np.abs(y - a)
    loss_b = np.abs(y - b)
    difference = loss_a - loss_b
    rng = np.random.default_rng(random_state)
    boot = np.empty(bootstrap_repetitions, dtype=float)
    for iteration in range(bootstrap_repetitions):
        sample = rng.integers(0, y.size, size=y.size)
        boot[iteration] = float(np.mean(difference[sample]))
    tail = (1.0 - confidence) / 2.0
    try:
        p_value = float(wilcoxon(loss_a, loss_b, alternative="two-sided", zero_method="wilcox").pvalue)
    except ValueError:  # all paired losses are identical
        p_value = 1.0
    return {
        "model_a": model_a,
        "model_b": model_b,
        "comparison": "MAE(A) - MAE(B)",
        "mean_difference": float(np.mean(difference)),
        "median_difference": float(np.median(difference)),
        "ci_lower": float(np.quantile(boot, tail)),
        "ci_upper": float(np.quantile(boot, 1.0 - tail)),
        "wilcoxon_p_value": p_value,
        "projects": int(y.size),
        "bootstrap_repetitions": int(bootstrap_repetitions),
        "confidence": float(confidence),
        "random_state": int(random_state),
    }


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    """Holm step-down adjusted p-values in the original input order."""
    values = np.asarray(p_values, dtype=float)
    if values.ndim != 1 or not np.isfinite(values).all() or ((values < 0) | (values > 1)).any():
        raise ValueError("p_values must be a one-dimensional sequence in [0, 1]")
    count = len(values)
    if count == 0:
        return []
    order = np.argsort(values)
    adjusted_sorted = np.maximum.accumulate((count - np.arange(count)) * values[order])
    adjusted_sorted = np.minimum(adjusted_sorted, 1.0)
    adjusted = np.empty(count, dtype=float)
    adjusted[order] = adjusted_sorted
    return adjusted.tolist()


def importance_rank_stability(
    importance_by_fit: pd.DataFrame,
    *,
    fit_column: str = "fit_id",
    feature_columns: Sequence[str] | None = None,
    top_k: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summarize feature ranks and pairwise Spearman stability across fits.

    Input has one row per fitted model and one numeric column per feature.
    Higher importance receives rank 1. Ties use average ranks.
    Returns (feature summary, pairwise fit correlations).
    """
    if fit_column not in importance_by_fit.columns:
        raise ValueError(f"Missing fit identifier column {fit_column!r}")
    features = list(feature_columns) if feature_columns is not None else [
        column for column in importance_by_fit.columns if column != fit_column
    ]
    if not features:
        raise ValueError("At least one feature importance column is required")
    missing = [column for column in features if column not in importance_by_fit.columns]
    if missing:
        raise ValueError(f"Missing importance columns: {missing}")
    if importance_by_fit[fit_column].duplicated().any():
        raise ValueError("fit_column must uniquely identify each fitted model")
    values = importance_by_fit[features].apply(pd.to_numeric, errors="coerce")
    if values.isna().any().any() or not np.isfinite(values.to_numpy(dtype=float)).all():
        raise ValueError("Importance values must all be finite numeric values")
    if len(values) == 0:
        raise ValueError("At least one fitted model row is required")
    if top_k < 1:
        raise ValueError("top_k must be positive")

    ranks = values.apply(lambda row: rankdata(-row.to_numpy(dtype=float), method="average"), axis=1)
    rank_frame = pd.DataFrame(ranks.tolist(), columns=features, index=importance_by_fit[fit_column])
    summary = pd.DataFrame(
        {
            "feature": features,
            "mean_rank": [float(rank_frame[column].mean()) for column in features],
            "rank_std": [float(rank_frame[column].std(ddof=1)) if len(rank_frame) > 1 else 0.0 for column in features],
            "top_k_frequency": [float((rank_frame[column] <= top_k).mean()) for column in features],
            "fits": [int(len(rank_frame)) for _ in features],
        }
    ).sort_values(["mean_rank", "feature"], ignore_index=True)

    pairs = []
    fit_ids = list(rank_frame.index)
    for i in range(len(fit_ids) - 1):
        for j in range(i + 1, len(fit_ids)):
            corr_value = pd.Series(rank_frame.loc[fit_ids[i]]).corr(
                pd.Series(rank_frame.loc[fit_ids[j]]), method="spearman"
            )
            corr = float(corr_value) if pd.notna(corr_value) else None
            pairs.append({"fit_a": fit_ids[i], "fit_b": fit_ids[j], "spearman_rank_correlation": corr})
    pairwise = pd.DataFrame(pairs, columns=["fit_a", "fit_b", "spearman_rank_correlation"])
    return summary, pairwise


def permutation_importance_table(
    fitted_model: Any,
    features: pd.DataFrame,
    actual: Any,
    *,
    fit_id: str,
    dataset: str,
    model_name: str,
    target_transform: str = "raw",
    random_state: int = 0,
    repetitions: int = 20,
) -> pd.DataFrame:
    """Compute held-out permutation importance in raw input-column space.

    The estimator must already be fitted using proper-fit data only. This is a
    descriptive explanation on the supplied evaluation rows, not a causal
    effect or a basis for retuning the model.
    """
    if repetitions < 1:
        raise ValueError("repetitions must be positive")
    y = np.asarray(actual, dtype=float).reshape(-1)
    if len(features) != len(y) or len(y) == 0:
        raise ValueError("features and actual outcomes must have matching non-zero lengths")
    if not np.isfinite(y).all():
        raise ValueError("actual outcomes must be finite")
    result = permutation_importance(
        fitted_model,
        features,
        y,
        scoring="neg_mean_absolute_error",
        n_repeats=repetitions,
        random_state=random_state,
        n_jobs=1,
    )
    return pd.DataFrame(
        {
            "fit_id": fit_id,
            "dataset": dataset,
            "model": model_name,
            "target_transform": target_transform,
            "feature": features.columns,
            "importance_mean": result.importances_mean,
            "importance_std": result.importances_std,
            "repetitions": repetitions,
            "interpretation": "increase in held-out MAE when this feature is permuted",
        }
    )
