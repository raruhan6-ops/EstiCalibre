"""Study 4 conditions (protocol §5-§6).

- A, A*: as Study 2 (``AStar`` is reused).
- A_med: median linear regression of log actual on log estimate (``QuantileRegressor``,
  quantile 0.5, alpha 0, HiGHS); back-transformed with exp.
- A_gate: per origin, picks A, A* or A_med by mean inner-validation MAE (hours) over the
  expanding-window time-series split of the fit set; ties go to A, then A*, then A_med.
- B, C: Study 3's model set (histogram gradient boosting, Amendment 1 of Study 3) with
  Study 4's inputs: categoricals one-hot encoded and two numeric inputs (component count,
  sub-task flag), plus log estimate for C. Numeric inputs are scaled for Ridge only.
"""
from __future__ import annotations

from typing import Any
import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import QuantileRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from ..study2.conditions import AStar, Selection, _check_scale, expand_grid, to_hours, to_target
from ..study3.conditions import hist_gradient_boosting, make_regressor

LOG_ESTIMATE = "log_HoursEstimate"
CATEGORICAL = ("Family", "ProjectCode", "IssueType", "Priority")
NUMERIC = ("ComponentCount", "IsSubtask")
GATE_CHOICES = ("A", "A_star", "A_med")   # tie order


def time_ordered(issues: pd.DataFrame) -> pd.DataFrame:
    """Order by order time, ties broken by issue key (protocol §5.1)."""
    return issues.sort_values(["OrderTime", "IssueKey"])


def feature_frame(issues: pd.DataFrame, categorical: list[str], numeric: list[str], *, include_estimate: bool) -> pd.DataFrame:
    missing = [c for c in (*categorical, *numeric) if c not in issues.columns]
    if missing:
        raise ValueError(f"Missing predictor columns: {missing}")
    frame = issues[list(categorical)].astype(str).copy()
    for column in numeric:
        frame[column] = issues[column].astype(float).to_numpy()
    if include_estimate:
        frame[LOG_ESTIMATE] = np.log(issues["HoursEstimate"].astype(float).to_numpy())
    return frame


def preprocessor(categorical: list[str], numeric: list[str], include_estimate: bool, *, scale: bool, min_frequency: int) -> ColumnTransformer:
    dense = list(numeric) + ([LOG_ESTIMATE] if include_estimate else [])
    transformers: list[tuple[str, Any, list[str]]] = [
        ("categorical", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=min_frequency, sparse_output=False), list(categorical))]
    if dense:
        transformers.append(("numeric", StandardScaler() if scale else FunctionTransformer(), dense))
    return ColumnTransformer(transformers, remainder="drop")


def make_pipeline(name: str, params: dict[str, Any], categorical: list[str], numeric: list[str], include_estimate: bool, *,
                  seed: int, min_frequency: int) -> Pipeline:
    return Pipeline([
        ("preprocess", preprocessor(categorical, numeric, include_estimate, scale=name == "ridge", min_frequency=min_frequency)),
        ("model", make_regressor(name, params, seed)),
    ])


def inner_folds(n: int, n_splits: int) -> list[tuple[np.ndarray, np.ndarray]]:
    return list(TimeSeriesSplit(n_splits=n_splits).split(np.zeros((n, 1))))


def select_model(fit_issues: pd.DataFrame, categorical: list[str], numeric: list[str], include_estimate: bool,
                 grids: dict[str, dict[str, list[Any]]], *, n_splits: int, seed: int, min_frequency: int,
                 scale: str = "log") -> Selection:
    """Lowest mean inner-validation MAE (hours) over the expanding-window split of the fit set."""
    ordered = time_ordered(fit_issues)
    X = feature_frame(ordered, categorical, numeric, include_estimate=include_estimate)
    y = ordered["HoursActual"].to_numpy(float)
    target = to_target(y, scale)
    folds = inner_folds(len(ordered), n_splits)
    records, best = [], None
    for name in sorted(grids):
        for params in expand_grid(grids[name]):
            fold_mae = []
            for train_idx, valid_idx in folds:
                pipe = make_pipeline(name, params, categorical, numeric, include_estimate, seed=seed, min_frequency=min_frequency)
                pipe.fit(X.iloc[train_idx], target[train_idx])
                fold_mae.append(float(np.mean(np.abs(y[valid_idx] - to_hours(pipe.predict(X.iloc[valid_idx]), scale)))))
            mean_mae = float(np.mean(fold_mae))
            records.append({"model": name, "params": params, "fold_mae": fold_mae, "mean_mae": mean_mae, "n_folds": len(folds)})
            if best is None or mean_mae < best[0]:
                best = (mean_mae, name, params)
    if best is None:
        raise ValueError("No candidate models were supplied")
    for record in records:
        record["selected"] = record["model"] == best[1] and record["params"] == best[2]
    return Selection(model_name=best[1], params=best[2], cv_records=records)


class MLCondition:
    """Condition B (no estimate) or C (with log estimate)."""

    def __init__(self, selection: Selection, categorical: list[str], numeric: list[str], include_estimate: bool, *,
                 seed: int, min_frequency: int, scale: str = "log"):
        _check_scale(scale)
        self.selection, self.categorical, self.numeric = selection, list(categorical), list(numeric)
        self.include_estimate, self.seed, self.min_frequency, self.scale = include_estimate, seed, min_frequency, scale

    def features(self, issues: pd.DataFrame) -> pd.DataFrame:
        return feature_frame(issues, self.categorical, self.numeric, include_estimate=self.include_estimate)

    def fit(self, issues: pd.DataFrame) -> "MLCondition":
        self.pipeline_ = make_pipeline(self.selection.model_name, self.selection.params, self.categorical, self.numeric,
                                       self.include_estimate, seed=self.seed, min_frequency=self.min_frequency)
        self.pipeline_.fit(self.features(issues), to_target(issues["HoursActual"].to_numpy(float), self.scale))
        return self

    def predict_from_features(self, X: pd.DataFrame) -> np.ndarray:
        return to_hours(self.pipeline_.predict(X), self.scale)

    def predict(self, issues: pd.DataFrame) -> np.ndarray:
        return self.predict_from_features(self.features(issues))


class AMed:
    """Median calibration of the estimate (protocol §5, A_med). Log scale only."""

    def fit(self, issues: pd.DataFrame) -> "AMed":
        x = np.log(issues[["HoursEstimate"]].to_numpy(float))
        y = np.log(issues["HoursActual"].to_numpy(float))
        self.model_ = QuantileRegressor(quantile=0.5, alpha=0.0, solver="highs").fit(x, y)
        return self

    def predict(self, issues: pd.DataFrame) -> np.ndarray:
        return np.exp(self.model_.predict(np.log(issues[["HoursEstimate"]].to_numpy(float))))

    def coefficients(self) -> dict[str, float]:
        return {"intercept": float(self.model_.intercept_), "slope": float(self.model_.coef_[0])}


class EstimateOnly:
    """Condition A: the estimate itself."""

    def fit(self, issues: pd.DataFrame) -> "EstimateOnly":
        return self

    def predict(self, issues: pd.DataFrame) -> np.ndarray:
        return issues["HoursEstimate"].to_numpy(float)


def _rule(name: str):
    return {"A": EstimateOnly, "A_star": lambda: AStar("log"), "A_med": AMed}[name]()


class AGate:
    """Validation-gated choice among A, A* and A_med (protocol §5, A_gate)."""

    def __init__(self, n_splits: int):
        self.n_splits = n_splits

    def fit(self, issues: pd.DataFrame) -> "AGate":
        ordered = time_ordered(issues)
        y = ordered["HoursActual"].to_numpy(float)
        scores: dict[str, list[float]] = {name: [] for name in GATE_CHOICES}
        for train_idx, valid_idx in inner_folds(len(ordered), self.n_splits):
            train, valid = ordered.iloc[train_idx], ordered.iloc[valid_idx]
            for name in GATE_CHOICES:
                pred = _rule(name).fit(train).predict(valid)
                scores[name].append(float(np.mean(np.abs(y[valid_idx] - pred))))
        self.validation_mae_ = {name: float(np.mean(v)) for name, v in scores.items()}
        best = min(self.validation_mae_.values())
        self.choice_ = next(name for name in GATE_CHOICES if self.validation_mae_[name] == best)
        self.rule_ = _rule(self.choice_).fit(issues)
        return self

    def predict(self, issues: pd.DataFrame) -> np.ndarray:
        return self.rule_.predict(issues)


class QuantilePair:
    """CQR quantile models on log hours (protocol §6): linear on log estimate for A*,
    histogram gradient boosting with quantile loss for B and C."""

    def __init__(self, kind: str, coverage: float, *, categorical: list[str] | None = None, numeric: list[str] | None = None,
                 include_estimate: bool = True, gb_params: dict[str, Any] | None = None, seed: int = 0, min_frequency: int = 10):
        if kind not in {"linear_estimate", "gradient_boosting"}:
            raise ValueError("kind must be 'linear_estimate' or 'gradient_boosting'")
        self.kind, self.coverage = kind, coverage
        self.categorical, self.numeric = list(categorical or []), list(numeric or [])
        self.include_estimate, self.gb_params, self.seed, self.min_frequency = include_estimate, dict(gb_params or {}), seed, min_frequency

    def _inputs(self, issues: pd.DataFrame) -> Any:
        if self.kind == "linear_estimate":
            return np.log(issues[["HoursEstimate"]].to_numpy(float))
        return feature_frame(issues, self.categorical, self.numeric, include_estimate=self.include_estimate)

    def _model(self, quantile: float) -> Any:
        if self.kind == "linear_estimate":
            return QuantileRegressor(quantile=quantile, alpha=0.0, solver="highs")
        return Pipeline([
            ("preprocess", preprocessor(self.categorical, self.numeric, self.include_estimate, scale=False, min_frequency=self.min_frequency)),
            ("model", hist_gradient_boosting(self.gb_params, self.seed, loss="quantile", quantile=quantile)),
        ])

    def fit(self, issues: pd.DataFrame) -> "QuantilePair":
        alpha = 1.0 - self.coverage
        X, log_y = self._inputs(issues), np.log(issues["HoursActual"].to_numpy(float))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.lower_ = self._model(alpha / 2).fit(X, log_y)
            self.upper_ = self._model(1 - alpha / 2).fit(X, log_y)
        self.fit_warnings_ = [f"{w.category.__name__}: {w.message}" for w in caught]
        return self

    def predict_log(self, issues: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, int]:
        X = self._inputs(issues)
        lo, hi = np.asarray(self.lower_.predict(X), float), np.asarray(self.upper_.predict(X), float)
        return np.minimum(lo, hi), np.maximum(lo, hi), int((lo > hi).sum())
