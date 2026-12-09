"""Study 3 model wrappers: Study 2 conditions plus optional person-history features.

Gradient boosting (Amendment 1, 2026-12-07): every "gradient_boosting" model, in the
B/C grid, the fixed learner and the CQR quantile models, is scikit-learn's
``HistGradientBoostingRegressor`` instead of the exact ``GradientBoostingRegressor``
that Study 2 used. ``n_estimators`` maps to ``max_iter``; ``learning_rate``,
``max_depth`` and ``min_samples_leaf`` keep their values (``min_samples_leaf`` defaults
to 1, the exact implementation's default, when the grid does not set it); early
stopping is off, so every fit uses exactly the specified number of trees. The exact
implementation's runtime grows roughly with the square of the fit size on these wide
one-hot inputs (Gate 4 record, section 4).

Apart from gradient boosting, ``history=False`` reproduces ``study2.conditions``.
Sensitivity 4 (protocol §10) adds two person-history features computed by
``PersonHistory``. That transformer learns its statistics in ``fit`` from the training
rows it is given, so inside a scikit-learn pipeline it only ever sees the training
portion of each fit or inner-validation fold.
"""
from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from ..study2.conditions import (
    LOG_ESTIMATE,
    QuantilePair as _Study2QuantilePair,
    Selection,
    _check_scale,
    expand_grid,
    make_regressor as _study2_make_regressor,
    time_ordered,
    to_hours,
    to_target,
)
from ..study2.conditions import _preprocessor as _study2_preprocessor

HISTORY_PERSON = "_history_person"
HISTORY_LOG_PLAN = "_history_log_plan"
HISTORY_OUTPUTS = ("person_completed_tasks", "person_median_log_ratio", "person_unseen")


def hist_gradient_boosting(params: dict[str, Any], seed: int, **extra: Any) -> HistGradientBoostingRegressor:
    """Amendment 1: histogram gradient boosting with the exact implementation's settings."""
    known = {"n_estimators", "learning_rate", "max_depth", "min_samples_leaf"}
    unknown = sorted(set(params) - known)
    if unknown:
        raise ValueError(f"Unsupported gradient boosting parameters: {unknown}")
    return HistGradientBoostingRegressor(
        max_iter=int(params.get("n_estimators", 100)),
        learning_rate=float(params.get("learning_rate", 0.1)),
        max_depth=params.get("max_depth", 3),
        min_samples_leaf=int(params.get("min_samples_leaf", 1)),
        max_leaf_nodes=None,
        early_stopping=False,
        random_state=seed,
        **extra,
    )


def make_regressor(name: str, params: dict[str, Any], seed: int) -> Any:
    """Study 2's regressors, except gradient boosting (Amendment 1)."""
    if name == "gradient_boosting":
        return hist_gradient_boosting(params, seed)
    return _study2_make_regressor(name, params, seed)


class QuantilePair(_Study2QuantilePair):
    """Study 2's CQR quantile models; the B/C models use histogram boosting (Amendment 1)."""

    def _model(self, quantile: float) -> Any:
        if self.kind == "linear_estimate":
            return super()._model(quantile)
        return Pipeline([
            ("preprocess", _study2_preprocessor(self.categorical, self.include_estimate, scale=False, min_frequency=self.min_frequency)),
            ("model", hist_gradient_boosting(self.gb_params, self.seed, loss="quantile", quantile=quantile)),
        ])


class PersonHistory(BaseEstimator, TransformerMixin):
    """Per-person history learned from training rows only (protocol §10 sensitivity 4).

    Input columns: person id and the row's log planned hours. ``fit`` needs ``y`` = log
    actual hours of the training rows. Output per row: the person's number of training
    rows, the person's median log(actual / plan) over those rows (0 if unseen), and an
    unseen indicator. ``transform`` never uses a row's own plan or target.
    """

    def fit(self, X, y=None):  # noqa: N803
        if y is None:
            raise ValueError("PersonHistory needs the log-hours target in fit")
        frame = pd.DataFrame({"person": np.asarray(X)[:, 0].astype(str), "log_plan": np.asarray(X)[:, 1].astype(float)})
        frame["log_ratio"] = np.asarray(y, float) - frame["log_plan"]
        grouped = frame.groupby("person")["log_ratio"]
        self.counts_ = grouped.size().to_dict()
        self.medians_ = grouped.median().to_dict()
        return self

    def transform(self, X):  # noqa: N803
        persons = np.asarray(X)[:, 0].astype(str)
        counts = np.array([self.counts_.get(p, 0) for p in persons], float)
        medians = np.array([self.medians_.get(p, 0.0) for p in persons], float)
        return np.column_stack([counts, medians, (counts == 0).astype(float)])

    def get_feature_names_out(self, input_features=None):
        return np.asarray(HISTORY_OUTPUTS, dtype=object)


def feature_frame(tasks: pd.DataFrame, categorical: list[str], *, include_estimate: bool, history: bool = False) -> pd.DataFrame:
    """Study 2 inputs (categoricals as strings, optional log estimate) plus history inputs."""
    missing = sorted(set(categorical) - set(tasks.columns))
    if missing:
        raise ValueError(f"Missing predictor columns: {missing}")
    frame = tasks[categorical].astype(str).copy()
    if include_estimate:
        frame[LOG_ESTIMATE] = np.log(tasks["HoursEstimate"].astype(float))
    if history:
        frame[HISTORY_PERSON] = tasks["Person"].astype(str).to_numpy()
        frame[HISTORY_LOG_PLAN] = np.log(tasks["HoursEstimate"].astype(float)).to_numpy()
    return frame


def _preprocessor(categorical: list[str], include_estimate: bool, *, scale: bool, min_frequency: int, history: bool) -> ColumnTransformer:
    transformers: list[tuple[str, Any, list[str]]] = [
        ("categorical", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=min_frequency, sparse_output=False), list(categorical))
    ]
    if include_estimate:
        transformers.append(("estimate", StandardScaler() if scale else FunctionTransformer(), [LOG_ESTIMATE]))
    if history:
        steps = [("history", PersonHistory())] + ([("scale", StandardScaler())] if scale else [])
        transformers.append(("history", Pipeline(steps), [HISTORY_PERSON, HISTORY_LOG_PLAN]))
    return ColumnTransformer(transformers, remainder="drop")


def make_pipeline(name: str, params: dict[str, Any], categorical: list[str], include_estimate: bool, *,
                  seed: int, min_frequency: int, history: bool = False) -> Pipeline:
    return Pipeline([
        ("preprocess", _preprocessor(categorical, include_estimate, scale=name == "ridge", min_frequency=min_frequency, history=history)),
        ("model", make_regressor(name, params, seed)),
    ])


# Candidate models whose fits do not depend on the random seed: Ridge has no seed, and
# histogram boosting uses its seed only for early stopping (off, Amendment 1) and for
# binning subsamples above 200,000 rows (never reached). Tested in tests/study3.
SEED_FREE_MODELS = frozenset({"ridge", "gradient_boosting"})


def select_model(fit_tasks: pd.DataFrame, categorical: list[str], include_estimate: bool, grids: dict[str, dict[str, list[Any]]], *,
                 n_splits: int, seed: int, min_frequency: int, scale: str = "log", history: bool = False,
                 cached_records: list[dict[str, Any]] | None = None) -> Selection:
    """As ``study2.conditions.select_model``, with optional history features (fitted per fold).

    ``cached_records``: inner-CV records from the same fit set and grid under another seed.
    Their fold errors are reused for seed-free candidates (``SEED_FREE_MODELS``) instead of
    refitting; other candidates are refitted. The selection is identical to a full refit.
    """
    cached = {}
    for record in cached_records or []:
        if record["model"] in SEED_FREE_MODELS:
            cached[(record["model"], json.dumps(record["params"], sort_keys=True))] = record
    ordered = time_ordered(fit_tasks)
    X = feature_frame(ordered, categorical, include_estimate=include_estimate, history=history)
    y = ordered["HoursActual"].to_numpy(float)
    target = to_target(y, scale)
    folds = list(TimeSeriesSplit(n_splits=n_splits).split(X))
    records: list[dict[str, Any]] = []
    best: tuple[float, str, dict[str, Any]] | None = None
    for name in sorted(grids):
        for params in expand_grid(grids[name]):
            hit = cached.get((name, json.dumps(params, sort_keys=True)))
            if hit is not None:
                if hit["n_folds"] != len(folds):
                    raise ValueError("Cached inner-CV records use a different number of folds")
                records.append({"model": name, "params": params, "fold_mae": list(hit["fold_mae"]), "mean_mae": hit["mean_mae"],
                                "n_folds": len(folds)})
                if best is None or hit["mean_mae"] < best[0]:
                    best = (hit["mean_mae"], name, params)
                continue
            fold_mae = []
            for train_idx, valid_idx in folds:
                pipe = make_pipeline(name, params, categorical, include_estimate, seed=seed, min_frequency=min_frequency, history=history)
                pipe.fit(X.iloc[train_idx], target[train_idx])
                pred = to_hours(pipe.predict(X.iloc[valid_idx]), scale)
                fold_mae.append(float(np.mean(np.abs(y[valid_idx] - pred))))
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
    """Condition B or C, as in Study 2, with optional history features."""

    def __init__(self, selection: Selection, categorical: list[str], include_estimate: bool, *, seed: int, min_frequency: int,
                 scale: str = "log", history: bool = False):
        _check_scale(scale)
        self.scale, self.selection, self.categorical = scale, selection, list(categorical)
        self.include_estimate, self.seed, self.min_frequency, self.history = include_estimate, seed, min_frequency, history

    def features(self, tasks: pd.DataFrame) -> pd.DataFrame:
        return feature_frame(tasks, self.categorical, include_estimate=self.include_estimate, history=self.history)

    def fit(self, tasks: pd.DataFrame) -> "MLCondition":
        self.pipeline_ = make_pipeline(self.selection.model_name, self.selection.params, self.categorical, self.include_estimate,
                                       seed=self.seed, min_frequency=self.min_frequency, history=self.history)
        self.pipeline_.fit(self.features(tasks), to_target(tasks["HoursActual"].to_numpy(float), self.scale))
        return self

    def predict_from_features(self, X: pd.DataFrame) -> np.ndarray:
        return to_hours(self.pipeline_.predict(X), self.scale)

    def predict(self, tasks: pd.DataFrame) -> np.ndarray:
        return self.predict_from_features(self.features(tasks))
