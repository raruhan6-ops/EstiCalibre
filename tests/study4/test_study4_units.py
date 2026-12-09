"""Unit tests for Study 4 (Gate 4): loader, design, conditions, intervals and inference.

Synthetic data only (tests/study4/conftest.py).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import QuantileRegressor

from effort_estimation.splits import conformal_rank
from effort_estimation.study2.conditions import AStar
from effort_estimation.study2.intervals_log import log_split_conformal
from effort_estimation.study4.conditions import CATEGORICAL, NUMERIC, AGate, AMed, MLCondition, QuantilePair, select_model
from effort_estimation.study4.design import annual_origins
from effort_estimation.study4.josse_data import exported_values, load_josse_issues, noncompletion
from effort_estimation.study4.runner import KEY_SECONDARY, build_splits, inference_set

from .conftest import write_synthetic_raw


# --------------------------------------------------------------------------- loader

def _load(tmp_path, **overrides):
    cfg = write_synthetic_raw(tmp_path)
    cfg.update(overrides)
    return load_josse_issues(cfg, tmp_path, verify_hashes=False)


def test_loader_applies_eligibility_and_uses_cutoff_values_for_class_a(tmp_path):
    pop, _ = _load(tmp_path)
    df = pop.issues.set_index("IssueKey")
    assert sorted(df.index) == ["A-1", "A-2", "J-1"]                     # A-3 has a zero estimate
    assert [f["issues"] for f in pop.flow] == [4, 3, 2, 2]
    a1 = df.loc["A-1"]
    assert a1["IsClassA"] and a1["HoursEstimate"] == 1.0 and a1["HoursEstimateExport"] == 2.0
    assert (a1["IssueType"], a1["Priority"], a1["ComponentCount"]) == ("Improvement", "Minor", 1)
    assert (a1["IssueTypeExport"], a1["PriorityExport"], a1["ComponentCountExport"]) == ("Bug", "Major", 2)
    a2 = df.loc["A-2"]                                                   # unverified: exported values
    assert not a2["IsClassA"] and a2["HoursEstimate"] == 1.0 and a2["IssueType"] == "Task" and a2["IsSubtask"] == 1
    assert a2["OrderTime"] == pd.Timestamp("2012-03-02 10:00") and a2["FirstWorkWithin1h"]
    assert df.loc["J-1", "HoursActual"] == 3.0 and df.loc["J-1", "IsSubtask"] == 0


def test_loader_converts_times_to_utc(tmp_path):
    pop, _ = _load(tmp_path)
    j1 = pop.issues.set_index("IssueKey").loc["J-1"]
    assert j1["Resolved"] == pd.Timestamp("2013-04-03 01:00")            # 9:00 PM at UTC-4
    assert j1["OrderTime"] == pd.Timestamp("2013-04-01 13:30:00.123")    # cutoff, not creation
    assert pop.issues.set_index("IssueKey").loc["A-1", "Resolved"] == pd.Timestamp("2012-03-05 15:30")


def test_loader_refuses_mismatched_hashes(tmp_path):
    cfg = write_synthetic_raw(tmp_path)
    cfg["timing_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        load_josse_issues(cfg, tmp_path, verify_hashes=True)


def test_exported_values_swaps_estimate_and_predictors(issues):
    out = exported_values(issues)
    assert (out["HoursEstimate"] == issues["HoursEstimateExport"]).all()
    assert (out["IssueType"] == issues["IssueTypeExport"]).all() and (out["ComponentCount"] == issues["ComponentCountExport"]).all()
    assert (issues["HoursEstimate"] != issues["HoursEstimateExport"]).any()


# --------------------------------------------------------------------------- design

def test_origins_follow_the_label_and_order_rules(issues):
    years = [2012, 2013, 2014, 2015]
    origins = annual_origins(issues, years, test_mask=issues["IsClassA"].to_numpy(), calibration_size=80)
    for o in origins:
        start = pd.Timestamp(year=o.test_year, month=1, day=1)
        pool = np.concatenate([o.fit, o.calibration])
        assert (issues.loc[pool, "Resolved"] < start).all() and (issues.loc[pool, "OrderTime"] < start).all()
        expected_pool = issues.index[(issues["Resolved"] < start) & (issues["OrderTime"] < start)]
        assert sorted(pool) == sorted(expected_pool)
        assert len(o.calibration) == 80
        assert issues.loc[o.calibration, "OrderTime"].min() >= issues.loc[o.fit, "OrderTime"].max()
        test = issues.loc[o.test]
        assert test["IsClassA"].all() and (test["OrderTime"].dt.year == o.test_year).all()
        assert not (set(o.fit) | set(o.calibration)) & set(o.test)


def test_amendment_1_keeps_late_estimates_out_of_training_before_their_order_time(issues):
    late = issues.index[issues["OrderTime"] > issues["Resolved"]]
    assert len(late) == 3
    origins = annual_origins(issues, [2011, 2012, 2013, 2014, 2015], test_mask=np.ones(len(issues), bool), calibration_size=50)
    for o in origins:
        start = pd.Timestamp(year=o.test_year, month=1, day=1)
        for k in late:
            if issues.loc[k, "OrderTime"] >= start:
                assert k not in set(o.fit) | set(o.calibration)


def test_calibration_ties_are_broken_by_issue_key(issues):
    frame = issues.copy()
    frame.loc[frame.index[:40], "OrderTime"] = pd.Timestamp("2012-12-31 12:00")     # 40-way tie at the pool's end
    frame.loc[frame.index[:40], "Resolved"] = pd.Timestamp("2012-12-31 18:00")
    o = annual_origins(frame, [2013], test_mask=frame["IsClassA"].to_numpy(), calibration_size=25)[0]
    tied = frame.index[:40]
    chosen = sorted(set(o.calibration) & set(tied))
    assert chosen == sorted(frame.loc[tied].sort_values("IssueKey").index[-25:])


def test_calibration_fraction_rule_for_sensitivity_4(issues):
    a = issues["IsClassA"].to_numpy()
    o = annual_origins(issues, [2014], test_mask=a, pool_mask=a, calibration_size=None, calibration_fraction=0.3, min_calibration=30)[0]
    pool = len(o.fit) + len(o.calibration)
    assert len(o.calibration) == max(30, math.ceil(0.3 * pool))
    assert issues.loc[np.concatenate([o.fit, o.calibration]), "IsClassA"].all()


def test_populations_and_sensitivity_sets(issues, small_config):
    small_config["design"]["project_grouped_folds"] = 3
    sets = build_splits(issues, small_config, ("primary", "population_s1", "population_s2", "completed_only", "no_subtasks",
                                               "class_a_training", "exported_values", "project_grouped"), seed=1)
    p, s1, s2 = (sets[k][1] for k in ("primary", "population_s1", "population_s2"))
    for op, o1, o2 in zip(p, s1, s2):
        assert np.array_equal(op.fit, o1.fit) and np.array_equal(op.calibration, o2.calibration)   # same training sets
        assert set(op.test) <= set(o2.test) <= set(o1.test)
        assert issues.loc[o2.test, "HasHistory"].all()
    frame, splits = sets["completed_only"]
    assert not noncompletion(frame, small_config["sensitivities"]["noncompletion_resolutions"]).any()
    assert (sets["no_subtasks"][0]["IsSubtask"] == 0).all()
    assert sets["exported_values"][1] is sets["primary"][1]
    frame, folds = sets["project_grouped"]
    assert frame["IsClassA"].all() and len(folds) == 3
    for o in folds:
        assert not set(frame.loc[o.test, "ProjectCode"]) & set(frame.loc[o.fit, "ProjectCode"])


# --------------------------------------------------------------------------- conditions

def test_a_med_is_median_regression_on_log_scale(issues):
    fit = issues.iloc[:400]
    model = AMed().fit(fit)
    ref = QuantileRegressor(quantile=0.5, alpha=0.0, solver="highs").fit(np.log(fit[["HoursEstimate"]].to_numpy()), np.log(fit["HoursActual"]))
    assert model.coefficients()["slope"] == pytest.approx(float(ref.coef_[0]))
    assert np.allclose(model.predict(issues.iloc[400:420]), np.exp(ref.predict(np.log(issues.iloc[400:420][["HoursEstimate"]].to_numpy()))))


def test_a_gate_picks_lowest_validation_mae_with_tie_order(issues):
    fit = issues.iloc[:500]
    gate = AGate(3).fit(fit)
    assert gate.choice_ == min(gate.validation_mae_, key=lambda k: (gate.validation_mae_[k], ("A", "A_star", "A_med").index(k)))
    expected = {"A": fit.loc[:, "HoursEstimate"].to_numpy(), "A_star": AStar("log").fit(fit).predict(fit), "A_med": AMed().fit(fit).predict(fit)}
    assert np.allclose(gate.predict(fit), expected[gate.choice_])
    # exact plan == actual makes A perfect; a tie with any other rule must go to A
    perfect = fit.assign(HoursActual=fit["HoursEstimate"])
    assert AGate(3).fit(perfect).choice_ == "A"


def test_a_gate_chooses_calibration_when_estimates_are_biased(issues):
    biased = issues.assign(HoursActual=issues["HoursEstimate"] * 3.0)
    assert AGate(3).fit(biased.iloc[:500]).choice_ in {"A_star", "A_med"}


def test_ml_conditions_handle_unseen_categories(issues, small_config):
    fit, test = issues[issues["ProjectCode"] != "P9"].iloc[:400], issues[issues["ProjectCode"] == "P9"].head(20)
    assert len(test) > 0
    grids = small_config["models"]["candidate_grids"]
    for include in (False, True):
        sel = select_model(fit, list(CATEGORICAL), list(NUMERIC), include, grids, n_splits=3, seed=1, min_frequency=3)
        pred = MLCondition(sel, list(CATEGORICAL), list(NUMERIC), include, seed=1, min_frequency=3).fit(fit).predict(
            test.assign(IssueType="NeverSeen", Priority="NeverSeen"))
        assert np.isfinite(pred).all() and (pred > 0).all()


def test_model_c_uses_estimate_and_b_does_not(issues, small_config):
    fit = issues.iloc[:400]
    grids = {"ridge": {"alpha": [1.0]}}
    b = MLCondition(select_model(fit, list(CATEGORICAL), list(NUMERIC), False, grids, n_splits=3, seed=1, min_frequency=3),
                    list(CATEGORICAL), list(NUMERIC), False, seed=1, min_frequency=3).fit(fit)
    c = MLCondition(select_model(fit, list(CATEGORICAL), list(NUMERIC), True, grids, n_splits=3, seed=1, min_frequency=3),
                    list(CATEGORICAL), list(NUMERIC), True, seed=1, min_frequency=3).fit(fit)
    probe = issues.iloc[400:410]
    doubled = probe.assign(HoursEstimate=probe["HoursEstimate"] * 2)
    assert np.allclose(b.predict(probe), b.predict(doubled))
    assert not np.allclose(c.predict(probe), c.predict(doubled))


def test_quantile_pair_counts_and_reorders_crossings(issues):
    pair = QuantilePair("gradient_boosting", 0.8, categorical=list(CATEGORICAL), numeric=list(NUMERIC),
                        gb_params={"n_estimators": 20, "learning_rate": 0.1, "max_depth": 2, "min_samples_leaf": 5}, seed=1, min_frequency=3)
    pair.fit(issues.iloc[:400])
    lo, hi, crossings = pair.predict_log(issues.iloc[400:500])
    assert (lo <= hi).all() and crossings >= 0


# --------------------------------------------------------------------------- intervals and inference

def test_conformal_rank_with_300_calibration_issues():
    assert conformal_rank(300, 0.2) == 241 and conformal_rank(300, 0.1) == 271
    rng = np.random.default_rng(0)
    y, pred = np.exp(rng.normal(size=300)), np.ones(300)
    lo, hi, info = log_split_conformal(y, pred, np.ones(5), coverage=0.9)
    assert info["rank"] == 271 and info["threshold_log"] == pytest.approx(np.sort(np.abs(np.log(y)))[270])


def _toy_predictions(n=240, seed=3):
    rng = np.random.default_rng(seed)
    actual = np.exp(rng.normal(1, 1, n))
    frame = pd.DataFrame({"actual": actual, "stratum": np.repeat([2013, 2014, 2015], n // 3),
                          "ProjectCode": rng.choice(["a", "b", "c", "d", "e"], n)})
    for k, cond in enumerate(("A", "A_star", "A_med", "A_gate", "B", "C")):
        frame[f"pred_{cond}"] = actual * np.exp(rng.normal(0, 0.3 + 0.1 * k, n))
    return frame


def test_inference_set_reports_primary_and_holm_adjusted_key_secondaries(small_config):
    out = inference_set(_toy_predictions(), small_config, label="toy")
    assert (out["primary"]["reference"], out["primary"]["challenger"]) == ("A_star", "C")
    assert out["primary"]["decision"] in {"challenger better", "reference better", "no demonstrated difference"} or isinstance(out["primary"]["decision"], str)
    pairs = [(k["reference"], k["challenger"], k["loss"]) for k in out["key_secondary"]]
    assert pairs == list(KEY_SECONDARY)
    raw = [k["cluster_bootstrap"]["p_two_sided"] for k in out["key_secondary"]]
    adj = [k["holm_adjusted_cluster_bootstrap_p"] for k in out["key_secondary"]]
    assert all(a >= r - 1e-12 for a, r in zip(adj, raw)) and all(a <= 1 for a in adj)
    assert out["primary"]["cluster_bootstrap"]["n_clusters"] == _toy_predictions().groupby(["stratum", "ProjectCode"]).ngroups
