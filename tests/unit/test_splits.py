import pytest
from effort_estimation.splits import repeated_holdout_splits, conformal_rank

def test_split_integrity_reproducibility():
    a=repeated_holdout_splits(60,seeds=[123])[0]; b=repeated_holdout_splits(60,seeds=[123])[0]
    assert set(a.fit).isdisjoint(a.calibration) and set(a.fit).isdisjoint(a.test) and set(a.calibration).isdisjoint(a.test)
    assert set(a.fit)|set(a.calibration)|set(a.test)==set(range(60))
    assert (a.fit==b.fit).all() and (a.test==b.test).all()

@pytest.mark.parametrize("kwargs",[dict(n_rows=2,seeds=[1]),dict(n_rows=10,seeds=[1],test_fraction=0),dict(n_rows=10,seeds=[1],test_fraction=.6,calibration_fraction=.4)])
def test_invalid_split(kwargs):
    with pytest.raises(ValueError): repeated_holdout_splits(**kwargs)

def test_conformal_rank(): assert conformal_rank(20,.1)==19
