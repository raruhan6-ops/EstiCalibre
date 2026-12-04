"""Leakage-safe scikit-learn preprocessing builders."""
from __future__ import annotations

from collections.abc import Sequence

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_preprocessor(
    feature_columns: Sequence[str],
    categorical_columns: Sequence[str] = (),
    *,
    scale_numeric: bool = False,
) -> ColumnTransformer:
    """Create an unfitted column transformer for one feature set.

    Fit this transformer only on the proper model-fitting rows. It accepts a
    dataframe so the configured feature order and names remain explicit.
    """
    features = list(feature_columns)
    categorical = list(categorical_columns)
    unknown = sorted(set(categorical) - set(features))
    if unknown:
        raise ValueError(f"Categorical columns are not in feature_columns: {unknown}")
    numeric = [column for column in features if column not in set(categorical)]

    transformers = []
    if numeric:
        numeric_steps = [("impute", SimpleImputer(strategy="median"))]
        if scale_numeric:
            numeric_steps.append(("scale", StandardScaler()))
        transformers.append(("numeric", Pipeline(numeric_steps), numeric))
    if categorical:
        categorical_pipeline = Pipeline(
            [
                ("impute", SimpleImputer(strategy="most_frequent")),
                ("encode", OneHotEncoder(handle_unknown="ignore")),
            ]
        )
        transformers.append(("categorical", categorical_pipeline, categorical))
    if not transformers:
        raise ValueError("At least one feature column is required")

    return ColumnTransformer(transformers=transformers, remainder="drop", verbose_feature_names_out=True)
