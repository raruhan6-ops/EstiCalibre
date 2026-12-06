"""Conditions A, A*, B, C and their point/quantile models (protocol §5, §6).

All fitted conditions model log(hours) and back-transform with exp (no smearing),
which targets the conditional median, matching the MAE endpoint.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import Any
import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, QuantileRegressor, Ridge
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

CONDITIONS = ("A", "A_star", "B", "C")
LOG_ESTIMATE = "log_HoursEstimate"
SCALES = ("log", "raw")
RAW_PREDICTION_FLOOR = 0.01  # protocol §10 sensitivity 3: raw-hours predictions clipped at 0.01 h


def _check_scale(scale: str) -> None:
    if scale not in SCALES:
        raise ValueError(f"scale must be one of {SCALES}")


def to_target(hours: np.ndarray, scale: str) -> np.ndarray:
    """Model target: log hours (primary) or raw hours (sensitivity 3)."""
    _check_scale(scale)
    return np.log(hours) if scale == "log" else np.asarray(hours, float)


def to_hours(prediction: np.ndarray, scale: str) -> np.ndarray:
    """Back-transform a model output to hours."""
    _check_scale(scale)
    prediction = np.asarray(prediction, float)
    return np.exp(prediction) if scale == "log" else np.maximum(prediction, RAW_PREDICTION_FLOOR)


def feature_frame(tasks: pd.DataFrame, categorical: list[str], *, include_estimate: bool) -> pd.DataFrame:
    """Return model inputs: categoricals as strings, plus log estimate when requested."""
    missing = sorted(set(categorical) - set(tasks.columns))
    if missing:
        raise ValueError(f"Missing predictor columns: {missing}")
    frame = tasks[categorical].astype(str).copy()
    if include_estimate:
        frame[LOG_ESTIMATE] = np.log(tasks["HoursEstimate"].astype(float))
    return frame


def _preprocessor(categorical: list[str], include_estimate: bool, *, scale: bool, min_frequency: int) -> ColumnTransformer:
    transformers: list[tuple[str, Any, list[str]]] = [
        (
            "categorical",
            OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=min_frequency, sparse_output=False),
            list(categorical),
        )
    ]
    if include_estimate:
        transformers.append(("estimate", StandardScaler() if scale else FunctionTransformer(), [LOG_ESTIMATE]))
    return ColumnTransformer(transformers, remainder="drop")


class DeterministicRandomForest(RandomForestRegressor):
    """Random forest that fits in parallel but predicts single-threaded.

    Parallel prediction accumulates tree outputs in thread-completion order, which changes
    the last floating-point bits between identical runs. Fitting is seeded per tree and is
    deterministic, so only prediction is forced to one thread.
    """

    def predict(self, X):  # noqa: N803
        n_jobs = self.n_jobs
        try:
            self.n_jobs = 1
            return super().predict(X)
        finally:
            self.n_jobs = n_jobs


def make_regressor(name: str, params: dict[str, Any], seed: int) -> Any:
    if name == "ridge":
        return Ridge(**params)
    if name == "random_forest":
        return DeterministicRandomForest(random_state=seed, n_jobs=-1, **params)
    if name == "gradient_boosting":
        return GradientBoostingRegressor(random_state=seed, **params)
    raise ValueError(f"Unknown model name: {name}")


def make_pipeline(
    name: str,
    params: dict[str, Any],
    categorical: list[str],
    include_estimate: bool,
    *,
    seed: int,
    min_frequency: int,
) -> Pipeline:
    return Pipeline(
        [
            ("preprocess", _preprocessor(categorical, include_estimate, scale=name == "ridge", min_frequency=min_frequency)),
            ("model", make_regressor(name, params, seed)),
        ]
    )


def expand_grid(grid: dict[str, list[Any]]) -> list[dict[str, Any]]:
    keys = sorted(grid)
    return [dict(zip(keys, values)) for values in product(*(grid[k] for k in keys))]


@dataclass
class Selection:
    model_name: str
    params: dict[str, Any]
    cv_records: list[dict[str, Any]] = field(default_factory=list)


def time_ordered(tasks: pd.DataFrame) -> pd.DataFrame:
    """Sort by EstimateOn, breaking ties by task ID, for time-series validation."""
    return tasks.assign(_id=tasks.index).sort_values(["EstimateOn", "_id"]).drop(columns="_id")


def select_model(
    fit_tasks: pd.DataFrame,
    categorical: list[str],
    include_estimate: bool,
    grids: dict[str, dict[str, list[Any]]],
    *,
    n_splits: int,
    seed: int,
    min_frequency: int,
    scale: str = "log",
) -> Selection:
    """Pick the (model, params) pair with the lowest MAE in hours (after back-transform)
    under an expanding-window time-series split of the fit set only."""
    ordered = time_ordered(fit_tasks)
    X = feature_frame(ordered, categorical, include_estimate=include_estimate)
    y = ordered["HoursActual"].to_numpy(float)
    target = to_target(y, scale)
    splitter = TimeSeriesSplit(n_splits=n_splits)
    folds = list(splitter.split(X))
    records: list[dict[str, Any]] = []
    best: tuple[float, str, dict[str, Any]] | None = None
    for name in sorted(grids):
        for params in expand_grid(grids[name]):
            fold_mae = []
            for train_idx, valid_idx in folds:
                pipe = make_pipeline(name, params, categorical, include_estimate, seed=seed, min_frequency=min_frequency)
                pipe.fit(X.iloc[train_idx], target[train_idx])
                pred = to_hours(pipe.predict(X.iloc[valid_idx]), scale)
                fold_mae.append(float(np.mean(np.abs(y[valid_idx] - pred))))
            mean_mae = float(np.mean(fold_mae))
            records.append(
                {"model": name, "params": params, "fold_mae": fold_mae, "mean_mae": mean_mae, "n_folds": len(folds)}
            )
            if best is None or mean_mae < best[0]:
                best = (mean_mae, name, params)
    if best is None:
        raise ValueError("No candidate models were supplied")
    for record in records:
        record["selected"] = record["model"] == best[1] and record["params"] == best[2]
    return Selection(model_name=best[1], params=best[2], cv_records=records)


class AStar:
    """Calibrated planning estimate.

    log scale (primary): OLS of log(actual) on log(estimate).
    raw scale (sensitivity 3): OLS of actual on estimate, predictions floored at 0.01 h.
    """

    def __init__(self, scale: str = "log"):
        _check_scale(scale)
        self.scale = scale

    def _x(self, tasks: pd.DataFrame) -> np.ndarray:
        estimate = tasks[["HoursEstimate"]].to_numpy(float)
        return np.log(estimate) if self.scale == "log" else estimate

    def fit(self, tasks: pd.DataFrame) -> "AStar":
        self.model_ = LinearRegression().fit(self._x(tasks), to_target(tasks["HoursActual"].to_numpy(float), self.scale))
        return self

    def predict(self, tasks: pd.DataFrame) -> np.ndarray:
        return to_hours(self.model_.predict(self._x(tasks)), self.scale)

    def coefficients(self) -> dict[str, float]:
        return {"scale": self.scale, "intercept": float(self.model_.intercept_), "slope": float(self.model_.coef_[0])}


class MLCondition:
    """Condition B (no estimate) or C (with log estimate) using a selected model."""

    def __init__(
        self,
        selection: Selection,
        categorical: list[str],
        include_estimate: bool,
        *,
        seed: int,
        min_frequency: int,
        scale: str = "log",
    ):
        _check_scale(scale)
        self.scale = scale
        self.selection = selection
        self.categorical = list(categorical)
        self.include_estimate = include_estimate
        self.seed = seed
        self.min_frequency = min_frequency

    def fit(self, tasks: pd.DataFrame) -> "MLCondition":
        X = feature_frame(tasks, self.categorical, include_estimate=self.include_estimate)
        self.pipeline_ = make_pipeline(
            self.selection.model_name,
            self.selection.params,
            self.categorical,
            self.include_estimate,
            seed=self.seed,
            min_frequency=self.min_frequency,
        ).fit(X, to_target(tasks["HoursActual"].to_numpy(float), self.scale))
        return self

    def features(self, tasks: pd.DataFrame) -> pd.DataFrame:
        return feature_frame(tasks, self.categorical, include_estimate=self.include_estimate)

    def predict_from_features(self, X: pd.DataFrame) -> np.ndarray:
        return to_hours(self.pipeline_.predict(X), self.scale)

    def predict(self, tasks: pd.DataFrame) -> np.ndarray:
        return self.predict_from_features(self.features(tasks))


class QuantilePair:
    """Lower/upper conditional quantile models on log hours (protocol §6)."""

    def __init__(
        self,
        kind: str,
        coverage: float,
        *,
        categorical: list[str] | None = None,
        include_estimate: bool = True,
        gb_params: dict[str, Any] | None = None,
        seed: int = 0,
        min_frequency: int = 10,
    ):
        if kind not in {"linear_estimate", "gradient_boosting"}:
            raise ValueError("kind must be 'linear_estimate' or 'gradient_boosting'")
        self.kind = kind
        self.coverage = coverage
        self.categorical = list(categorical or [])
        self.include_estimate = include_estimate
        self.gb_params = dict(gb_params or {})
        self.seed = seed
        self.min_frequency = min_frequency

    def _inputs(self, tasks: pd.DataFrame) -> Any:
        if self.kind == "linear_estimate":
            return np.log(tasks[["HoursEstimate"]].to_numpy(float))
        return feature_frame(tasks, self.categorical, include_estimate=self.include_estimate)

    def _model(self, quantile: float) -> Any:
        if self.kind == "linear_estimate":
            return QuantileRegressor(quantile=quantile, alpha=0.0, solver="highs")
        return Pipeline(
            [
                ("preprocess", _preprocessor(self.categorical, self.include_estimate, scale=False, min_frequency=self.min_frequency)),
                ("model", GradientBoostingRegressor(loss="quantile", alpha=quantile, random_state=self.seed, **self.gb_params)),
            ]
        )

    def fit(self, tasks: pd.DataFrame) -> "QuantilePair":
        alpha = 1.0 - self.coverage
        X = self._inputs(tasks)
        log_y = np.log(tasks["HoursActual"].to_numpy(float))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.lower_ = self._model(alpha / 2).fit(X, log_y)
            self.upper_ = self._model(1 - alpha / 2).fit(X, log_y)
        self.fit_warnings_ = [f"{w.category.__name__}: {w.message}" for w in caught]
        return self

    def predict_log(self, tasks: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, int]:
        """Return (lower, upper, crossing_count) on the log scale, reordered where crossed."""
        X = self._inputs(tasks)
        lo = np.asarray(self.lower_.predict(X), float)
        hi = np.asarray(self.upper_.predict(X), float)
        crossed = lo > hi
        return np.minimum(lo, hi), np.maximum(lo, hi), int(crossed.sum())
