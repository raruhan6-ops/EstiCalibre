"""Point-estimator builders; fitting and evaluation are controlled by callers."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, QuantileRegressor, Ridge
from sklearn.pipeline import Pipeline
from sklearn.compose import TransformedTargetRegressor


MODEL_NAMES = ("median", "linear", "ridge", "random_forest", "gradient_boosting")


def make_point_model(
    model_name: str,
    preprocessor: Any,
    *,
    random_state: int = 0,
    parameters: Mapping[str, Any] | None = None,
    log_target: bool = False,
) -> Any:
    """Build an unfitted model pipeline for a point prediction task.

    Preprocessing stays inside the estimator so cross-validation can refit it
    within each training fold. For ``log_target=True``, the target is trained
    on log1p effort and predictions are inverse-transformed with expm1. Apply
    ``predict_effort`` to enforce the non-negative output domain consistently.
    """
    params = dict(parameters or {})
    if model_name == "median":
        estimator = DummyRegressor(strategy="median", **params)
    elif model_name == "linear":
        estimator = LinearRegression(**params)
    elif model_name == "ridge":
        estimator = Ridge(**params)
    elif model_name == "random_forest":
        estimator = RandomForestRegressor(
            **{
                "n_estimators": 300,
                "max_depth": 6,
                "min_samples_leaf": 2,
                "random_state": random_state,
                "n_jobs": -1,
                **params,
            }
        )
    elif model_name == "gradient_boosting":
        estimator = GradientBoostingRegressor(
            **{
                "n_estimators": 100,
                "learning_rate": 0.05,
                "max_depth": 1,
                "loss": "squared_error",
                "random_state": random_state,
                **params,
            }
        )
    else:
        raise ValueError(f"Unknown model {model_name!r}; expected one of {MODEL_NAMES}")

    pipeline = Pipeline([("preprocessor", preprocessor), ("model", estimator)])
    if not log_target:
        return pipeline
    return TransformedTargetRegressor(
        regressor=pipeline,
        func=np.log1p,
        inverse_func=np.expm1,
        check_inverse=False,
    )


def point_model_grid(model_name: str, *, log_target: bool = False) -> dict[str, list[Any]]:
    """Small candidate grids intended for tuning inside proper fit data only."""
    prefix = "regressor__model__" if log_target else "model__"
    grids: dict[str, dict[str, list[Any]]] = {
        "median": {},
        "linear": {},
        "ridge": {"alpha": [0.1, 1.0, 10.0]},
        "random_forest": {
            "max_depth": [3, 6],
            "min_samples_leaf": [2, 4],
        },
        "gradient_boosting": {
            "n_estimators": [50, 100],
            "learning_rate": [0.03, 0.05],
            "max_depth": [1, 2],
        },
    }
    if model_name not in grids:
        raise ValueError(f"Unknown model {model_name!r}; expected one of {MODEL_NAMES}")
    return {prefix + key: values for key, values in grids[model_name].items()}


def predict_effort(model: Any, features: Any) -> np.ndarray:
    """Predict effort, reject non-finite results, and clip below zero to zero."""
    predictions = np.asarray(model.predict(features), dtype=float).reshape(-1)
    if not np.isfinite(predictions).all():
        raise ValueError("Model returned non-finite effort predictions")
    return np.maximum(predictions, 0.0)


def make_quantile_model(
    quantile: float,
    preprocessor: Any,
    *,
    estimator: str = "linear",
    random_state: int = 0,
) -> Any:
    """Build an unfitted conditional-quantile model for quantile intervals/CQR."""
    if not (0 < quantile < 1):
        raise ValueError("quantile must be strictly between 0 and 1")
    if estimator == "linear":
        regressor = QuantileRegressor(quantile=quantile, alpha=0.0, solver="highs")
    elif estimator == "gradient_boosting":
        regressor = GradientBoostingRegressor(
            loss="quantile",
            alpha=quantile,
            n_estimators=100,
            learning_rate=0.05,
            max_depth=1,
            random_state=random_state,
        )
    else:
        raise ValueError("estimator must be 'linear' or 'gradient_boosting'")
    return Pipeline([("preprocessor", preprocessor), ("model", regressor)])
