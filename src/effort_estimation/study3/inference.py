"""Study 3 inference (protocol §8): cluster bootstrap primary, row-level bootstrap for comparison.

Sign convention (v0.5): d_i = loss_reference_i - loss_challenger_i; positive favours the challenger.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from ..study2.inference import decision, stratified_bootstrap_mean, wilcoxon_two_sided  # noqa: F401


def cluster_bootstrap_draws(
    differences: Any,
    clusters: Any,
    strata: Any,
    *,
    n_resamples: int,
    seed: int,
) -> tuple[np.ndarray, int]:
    """Resampled means: whole clusters drawn with replacement within each stratum, keeping
    the number of clusters per stratum fixed; each resample's mean is a ratio of sums.

    Returns (means, number of clusters).
    """
    d = np.asarray(differences, float).reshape(-1)
    c = np.asarray(clusters).reshape(-1)
    s = np.asarray(strata).reshape(-1)
    if d.size == 0 or not np.isfinite(d).all():
        raise ValueError("differences must be a non-empty vector of finite values")
    if c.shape != d.shape or s.shape != d.shape:
        raise ValueError("clusters and strata must align with differences")
    if n_resamples < 1:
        raise ValueError("n_resamples must be >= 1")
    rng = np.random.default_rng(seed)
    total_sum = np.zeros(n_resamples)
    total_count = np.zeros(n_resamples)
    n_clusters = 0
    for value in np.unique(s):
        mask = s == value
        labels, inverse = np.unique(c[mask], return_inverse=True)
        sums = np.bincount(inverse, weights=d[mask])
        counts = np.bincount(inverse).astype(float)
        picks = rng.integers(0, len(labels), size=(n_resamples, len(labels)))
        total_sum += sums[picks].sum(axis=1)
        total_count += counts[picks].sum(axis=1)
        n_clusters += len(labels)
    return total_sum / total_count, n_clusters


def cluster_bootstrap_mean(
    differences: Any,
    clusters: Any,
    strata: Any,
    *,
    n_resamples: int,
    seed: int,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Percentile CI and two-sided bootstrap p-value from the same resample stream."""
    if not (0 < confidence < 1):
        raise ValueError("confidence must be in (0, 1)")
    d = np.asarray(differences, float).reshape(-1)
    means, n_clusters = cluster_bootstrap_draws(d, clusters, strata, n_resamples=n_resamples, seed=seed)
    tail = (1 - confidence) / 2
    low, high = np.quantile(means, [tail, 1 - tail])
    return {
        "estimate": float(d.mean()),
        "ci_low": float(low),
        "ci_high": float(high),
        "p_two_sided": float(min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean()))),
        "confidence": float(confidence),
        "n": int(d.size),
        "n_clusters": int(n_clusters),
        "n_strata": int(len(np.unique(np.asarray(strata)))),
        "n_resamples": int(n_resamples),
        "seed": int(seed),
        "method": "percentile cluster bootstrap, (project x stratum) clusters resampled within strata (ratio of sums)",
    }
