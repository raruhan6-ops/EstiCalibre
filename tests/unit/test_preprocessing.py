import numpy as np
import pandas as pd
from effort_estimation.preprocessing import make_preprocessor

def test_training_only_numeric_imputation():
    p=make_preprocessor(["size"]); p.fit(pd.DataFrame({"size":[1.,3.,np.nan]}))
    imp=p.named_transformers_["numeric"].named_steps["impute"]
    assert imp.statistics_[0]==2 and p.transform(pd.DataFrame({"size":[9999.]}))[0,0]==9999

def test_categorical_imputation_unknown_category():
    p = make_preprocessor(["team"], ["team"])
    p.fit(pd.DataFrame({"team": ["A", "B", "A"]}))

    result = p.transform(pd.DataFrame({"team": ["unseen"]}))
    if hasattr(result, "toarray"):
        result = result.toarray()

    assert result.shape == (1, 2)
    assert np.allclose(result, [[0.0, 0.0]])


def test_categorical_imputer_learns_most_frequent_value():
    p = make_preprocessor(["team"], ["team"])
    p.fit(pd.DataFrame({"team": ["A", None, "A"]}))

    imputer = p.named_transformers_["categorical"].named_steps["impute"]
    assert imputer.statistics_[0] == "A"
