import numpy as np
import pandas as pd
import pytest

@pytest.fixture
def toy_frame():
    return pd.DataFrame({"project_id": ["A", "B", "C", "D"], "size": [1., 3., np.nan, 7.], "team": ["x", "y", None, "x"], "effort": [2., 4., 6., 8.]})
