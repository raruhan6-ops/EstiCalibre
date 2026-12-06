"""Paired inference for Study 2 (protocol §7, §8).

Sign convention (v0.5): d_i = loss_reference_i - loss_challenger_i; positive favours the challenger.
"""
from __future__ import annotations

from typing import Any

import numpy as np
from scipy.stats import wilcoxon

from ..inference import holm_adjust  # noqa: F401  (re-exported for the key secondary family)


def _vector(name: str, values: Any) -> np.ndarray:
    array = np.asarray(values, dtype=float).reshape(-1)
    if array.size == 0 or not np.isfinite(array).all():
        raise ValueError(f"{name} must be a non-empty vector of finite values")
    return array


def stratified_bootstrap_mean(
    differences: Any,
    strata: Any,
    *,
    n_resamples: int,
    seed: int,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Percentile CI for the mean difference, resampling items with replacement within
    each stratum so stratum sizes stay fixed (protocol §8: strata = test years)."""
    d = _vector("differences", differences)
    s = np.asarray(strata).reshape(-1)
    if s.shape != d.shape:
        raise ValueError("strata must align with differences")
    if n_resamples < 1 or not (0 < confidence < 1):
        raise ValueError("n_resamples must be >= 1 and confidence in (0, 1)")
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(s == value) for value in np.unique(s)]
    totals = np.zeros(n_resamples)
    for idx in groups:
        draws = rng.integers(0, len(idx), size=(n_resamples, len(idx)))
        totals += d[idx][draws].sum(axis=1)
    means = totals / d.size
    tail = (1 - confidence) / 2
    low, high = np.quantile(means, [tail, 1 - tail])
    return {
        "estimate": float(d.mean()),
        "ci_low": float(low),
        "ci_high": float(high),
        "confidence": float(confidence),
        "n": int(d.size),
        "n_strata": len(groups),
        "n_resamples": int(n_resamples),
        "seed": int(seed),
        "method": "percentile bootstrap, items resampled within strata",
    }


def cluster_bootstrap_mean(
    differences: Any,
    clusters: Any,
    strata: Any,
    *,
    n_resamples: int,
    seed: int,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Robustness CI: resample whole clusters (project x year) with replacement within each stratum."""
    d = _vector("differences", differences)
    c = np.asarray(clusters).reshape(-1)
    s = np.asarray(strata).reshape(-1)
    if c.shape != d.shape or s.shape != d.shape:
        raise ValueError("clusters and strata must align with differences")
    rng = np.random.default_rng(seed)
    per_stratum = []
    for value in np.unique(s):
        mask = s == value
        labels = np.unique(c[mask])
        sums = np.array([d[mask & (c == label)].sum() for label in labels])
        counts = np.array([(mask & (c == label)).sum() for label in labels])
        per_stratum.append((sums, counts))
    means = np.empty(n_resamples)
    for b in range(n_resamples):
        total, count = 0.0, 0
        for sums, counts in per_stratum:
            pick = rng.integers(0, len(sums), size=len(sums))
            total += sums[pick].sum()
            count += counts[pick].sum()
        means[b] = total / count
    tail = (1 - confidence) / 2
    low, high = np.quantile(means, [tail, 1 - tail])
    return {
        "estimate": float(d.mean()),
        "ci_low": float(low),
        "ci_high": float(high),
        "confidence": float(confidence),
        "n": int(d.size),
        "n_clusters": int(sum(len(s_) for s_, _ in per_stratum)),
        "n_resamples": int(n_resamples),
        "seed": int(seed),
        "method": "percentile cluster bootstrap, clusters resampled within strata (ratio of sums)",
    }


def decision(ci_low: float, ci_high: float) -> str:
    """Protocol §8 rule for the primary contrast (positive favours C)."""
    if ci_low > 0:
        return "C more accurate than A*"
    if ci_high < 0:
        return "C less accurate than A*"
    return "no demonstrated difference"


def wilcoxon_two_sided(differences: Any) -> dict[str, float]:
    d = _vector("differences", differences)
    if np.all(d == 0):
        return {"statistic": float("nan"), "p_value": 1.0}
    result = wilcoxon(d, alternative="two-sided", zero_method="wilcox")
    return {"statistic": float(result.statistic), "p_value": float(result.pvalue)}
