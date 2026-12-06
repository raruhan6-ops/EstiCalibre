import numpy as np
import pytest
from effort_estimation.intervals import split_conformal_intervals, validate_intervals
from effort_estimation.metrics import point_metrics, interval_metrics

def test_intervals_valid_and_nonnegative():
    y=np.arange(1,21,dtype=float); lo,hi,info=split_conformal_intervals(y,y-1,[.5,10],coverage=.9)
    assert np.all(lo<=hi) and np.all(lo>=0) and info["rank"]<=info["calibration_count"]

def test_insufficient_calibration_and_reversed_bounds():
    with pytest.raises(ValueError): split_conformal_intervals(np.arange(1,6),np.arange(5),[10],coverage=.9)
    with pytest.raises(ValueError): validate_intervals([10,20],[5,15])

@pytest.mark.parametrize("coverage",[0,1,float("nan")])
def test_invalid_coverage(coverage):
    with pytest.raises(ValueError): split_conformal_intervals([1,2],[1,2],[3],coverage=coverage)

@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), -float("inf")])
def test_validate_intervals_rejects_non_finite_endpoints(invalid):
    with pytest.raises(ValueError, match="finite"):
        validate_intervals([invalid], [1.0])
    with pytest.raises(ValueError, match="finite"):
        validate_intervals([0.0], [invalid])

@pytest.mark.parametrize(
    "actual,lower,upper",
    [
        ([float("nan")], [0.0], [1.0]),
        ([1.0], [float("inf")], [2.0]),
        ([1.0], [0.0], [-float("inf")]),
    ],
)
def test_interval_metrics_reject_non_finite_inputs(actual, lower, upper):
    with pytest.raises(ValueError, match="finite"):
        interval_metrics(
            actual,
            lower,
            upper,
            nominal_coverage=0.9,
            width_normalizer=1.0,
        )

@pytest.mark.parametrize(
    "actual,calibration_prediction,test_prediction",
    [
        ([float("nan"), 2.0], [1.0, 1.0], [1.0]),
        ([1.0, 2.0], [float("inf"), 1.0], [1.0]),
        ([1.0, 2.0], [1.0, 1.0], [-float("inf")]),
    ],
)
def test_split_conformal_rejects_non_finite_inputs(
    actual, calibration_prediction, test_prediction
):
    with pytest.raises(ValueError, match="finite"):
        split_conformal_intervals(
            actual,
            calibration_prediction,
            test_prediction,
            coverage=0.8,
        )

def test_metric_validation():
    assert point_metrics([10,20],[12,17])["mae"]==2.5
    assert point_metrics([10,20],[12,17])["n"]==2
    for args in [([],[]),([1],[1]),([1,2],[1]),([1,float("nan")],[1,2])]:
        with pytest.raises(ValueError): point_metrics(*args)
    with pytest.raises(ValueError): interval_metrics([1],[2],[1],nominal_coverage=.9,width_normalizer=1)
    with pytest.raises(ValueError): interval_metrics([1],[0],[2],nominal_coverage=.9,width_normalizer=0)
    result=interval_metrics([1,10],[0,5],[2,8],nominal_coverage=.9,width_normalizer=10)
    assert result["picp"]==.5
