"""Unit tests for Study 3 data loading, design, history features and inference (Gate 4)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from effort_estimation.study2.conditions import LOG_ESTIMATE
from effort_estimation.study2.intervals_log import log_cqr, log_split_conformal
from effort_estimation.study3.cesaw_data import apply_population, load_cesaw_tasks, parse_timestamps, plan_equals_actual
from effort_estimation.study3.conditions import (
    HISTORY_LOG_PLAN,
    HISTORY_PERSON,
    MLCondition,
    PersonHistory,
    feature_frame,
    select_model,
)
from effort_estimation.study3.design import q1_origins, quarter_code, quarter_from_code, quarterly_origins
from effort_estimation.study3.inference import cluster_bootstrap_draws, cluster_bootstrap_mean

from .conftest import ANOMALIES, UNMAPPED_PROJECT, make_synthetic_cesaw

CATS = ["Organisation", "ProjectCode", "Team", "Person", "Phase", "Process"]


@pytest.fixture
def population(synthetic_cesaw):
    tasks, _ = load_cesaw_tasks(*synthetic_cesaw)
    return apply_population(tasks)


# --------------------------------------------------------------------------- loading and population

def test_loader_maps_canonical_columns_and_units(synthetic_cesaw):
    tasks, meta = load_cesaw_tasks(*synthetic_cesaw)
    raw = pd.read_csv(synthetic_cesaw[0], na_values=[r"\N"])
    assert len(tasks) == len(raw) == meta["rows_task_file"]
    assert tasks.index.name == "RowID" and tasks.index.equals(pd.RangeIndex(len(raw), name="RowID"))
    assert np.allclose(tasks["HoursEstimate"], raw["task_plan_time_minutes"] / 60)
    assert np.allclose(tasks["HoursActual"], raw["task_actual_time_minutes"] / 60)
    assert tasks.loc[5, "EstimateOn"] == pd.Timestamp(raw.loc[5, "task_actual_start_date"])   # ISO fallback
    assert tasks["EstimateOn"].isna().sum() == 1                                                # the \N start
    assert tasks.loc[tasks["ProjectCode"] == str(UNMAPPED_PROJECT), "Organisation"].isna().all()


def test_loader_verifies_hashes(synthetic_cesaw):
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        load_cesaw_tasks(*synthetic_cesaw, task_sha256="0" * 64)


def test_loader_rejects_duplicate_person_task_rows(tmp_path):
    task, time = make_synthetic_cesaw(tmp_path)
    frame = pd.read_csv(task, dtype=str, keep_default_na=False)
    pd.concat([frame, frame.iloc[[10]]]).to_csv(task, index=False)
    with pytest.raises(ValueError, match="not unique"):
        load_cesaw_tasks(task, time)


def test_unparsable_timestamp_raises():
    with pytest.raises(ValueError, match="Unparsable"):
        parse_timestamps(pd.Series(["1/2/2013 10:00", "not a date"]))


def test_population_flow_removes_each_anomaly_once(synthetic_cesaw, population):
    tasks, _ = load_cesaw_tasks(*synthetic_cesaw)
    rows = [step["rows"] for step in population.flow]
    assert rows[0] == len(tasks)
    assert [a - b for a, b in zip(rows, rows[1:])] == [1] * len(ANOMALIES)
    pop = population.tasks
    assert pop["Organisation"].notna().all() and (pop["HoursEstimate"] > 0).all()
    assert (pop["EstimateOn"] <= pop["CompletedOn"]).all() and (pop["EstimateOn"].dt.year >= 2008).all()


def test_single_person_flag(population):
    pop = population.tasks
    people = pop.groupby("PlanItem")["Person"].nunique()
    assert (pop["SinglePerson"].to_numpy(bool) == pop["PlanItem"].map(people).eq(1).to_numpy(bool)).all()
    assert pop["SinglePerson"].any() and not pop["SinglePerson"].all()


def test_plan_equals_actual_is_exact_minutes():
    frame = pd.DataFrame({"PlanMinutes": [30.0, 30.0, 45.0], "ActualMinutes": [30.0, 31.0, 44.0]})
    assert plan_equals_actual(frame).tolist() == [True, False, False]


# --------------------------------------------------------------------------- quarterly design

def test_quarter_codes_round_trip():
    period = pd.Period("2013Q4", freq="Q")
    assert quarter_code(period) == 20134 and quarter_from_code(20134) == period


def test_quarterly_origins_follow_label_availability_rules(population):
    pop = population.tasks
    origins = quarterly_origins(pop, "2014Q1", "2015Q4")
    assert [o.test_year for o in origins] == [20141, 20142, 20143, 20144, 20151, 20152, 20153, 20154]
    for o in origins:
        q = quarter_from_code(o.test_year)
        start, prev, nxt = q.start_time, (q - 1).start_time, (q + 1).start_time
        fit, cal, test = pop.loc[o.fit], pop.loc[o.calibration], pop.loc[o.test]
        assert o.origin_date == start
        assert (fit["EstimateOn"] < prev).all() and (fit["CompletedOn"] < start).all()
        assert cal["EstimateOn"].between(prev, start, inclusive="left").all() and (cal["CompletedOn"] < start).all()
        assert test["EstimateOn"].between(start, nxt, inclusive="left").all()
        # every eligible row is included (sets are exactly the rule, not a subset of it)
        known = pop["CompletedOn"] < start
        assert len(fit) == int(((pop["EstimateOn"] < prev) & known).sum())
        assert len(test) == int(pop["EstimateOn"].between(start, nxt, inclusive="left").sum())
        assert not (set(o.fit) & set(o.calibration) or set(o.fit) & set(o.test) or set(o.calibration) & set(o.test))


def test_q1_origins_selects_first_quarters(population):
    origins = quarterly_origins(population.tasks, "2015Q1", "2016Q4")
    assert [o.test_year for o in q1_origins(origins)] == [20151, 20161]


def test_empty_set_raises(population):
    with pytest.raises(ValueError, match="empty"):
        quarterly_origins(population.tasks, "2008Q1", "2008Q2")


# --------------------------------------------------------------------------- history features and models

def test_person_history_uses_training_rows_only():
    X = np.array([["p1", np.log(2.0)], ["p1", np.log(4.0)], ["p2", np.log(1.0)]], dtype=object)
    y = np.log(np.array([4.0, 4.0, 3.0]))   # log ratios: log 2, 0, log 3
    hist = PersonHistory().fit(X, y)
    out = hist.transform(np.array([["p1", 99.0], ["p2", -5.0], ["new", 0.0]], dtype=object))
    assert out[:, 0].tolist() == [2.0, 1.0, 0.0]
    assert np.allclose(out[:, 1], [np.median([np.log(2.0), 0.0]), np.log(3.0), 0.0])
    assert out[:, 2].tolist() == [0.0, 0.0, 1.0]
    with pytest.raises(ValueError):
        PersonHistory().fit(X)


def test_history_features_do_not_see_test_targets(population):
    pop = population.tasks
    origin = quarterly_origins(pop, "2016Q1", "2016Q1")[0]
    fit, test = pop.loc[origin.fit], pop.loc[origin.test]
    selection = select_model(fit, CATS, True, {"ridge": {"alpha": [1.0]}}, n_splits=2, seed=1, min_frequency=3, history=True)
    model = MLCondition(selection, CATS, True, seed=1, min_frequency=3, history=True).fit(fit)
    before = model.predict(test)
    changed = test.assign(HoursActual=test["HoursActual"] * 1000)   # test targets must not matter
    assert np.allclose(before, model.predict(changed))
    assert set(feature_frame(test, CATS, include_estimate=False, history=True).columns) >= {HISTORY_PERSON, HISTORY_LOG_PLAN}


def test_history_off_matches_study2_conditions(population):
    from effort_estimation.study2.conditions import MLCondition as Study2Condition

    pop = population.tasks
    origin = quarterly_origins(pop, "2016Q1", "2016Q1")[0]
    fit, test = pop.loc[origin.fit], pop.loc[origin.test]
    selection = select_model(fit, CATS, True, {"ridge": {"alpha": [1.0]}}, n_splits=2, seed=1, min_frequency=3)
    ours = MLCondition(selection, CATS, True, seed=1, min_frequency=3).fit(fit).predict(test)
    theirs = Study2Condition(selection, CATS, True, seed=1, min_frequency=3).fit(fit).predict(test)
    assert np.allclose(ours, theirs)
    assert LOG_ESTIMATE in feature_frame(test, CATS, include_estimate=True).columns


def test_unseen_categories_do_not_fail(population):
    pop = population.tasks
    origin = quarterly_origins(pop, "2016Q1", "2016Q1")[0]
    fit = pop.loc[origin.fit]
    fit = fit[fit["ProjectCode"] != "7"]
    test = pop.loc[origin.test].copy()
    test.loc[test.index[:5], ["ProjectCode", "Person", "Phase"]] = ["NEW", "NEW", "NEW"]
    selection = select_model(fit, CATS, False, {"ridge": {"alpha": [1.0]}}, n_splits=2, seed=1, min_frequency=3, history=True)
    pred = MLCondition(selection, CATS, False, seed=1, min_frequency=3, history=True).fit(fit).predict(test)
    assert np.isfinite(pred).all() and (pred > 0).all()


# --------------------------------------------------------------------------- intervals (shared Study 2 code)

def test_log_conformal_rank_and_threshold():
    y_cal = np.exp(np.arange(1, 11) / 10)
    pred_cal = np.ones(10)
    lo, hi, info = log_split_conformal(y_cal, pred_cal, np.array([2.0]), coverage=0.8)
    assert info["rank"] == 9 and np.isclose(info["threshold_log"], 0.9)   # ceil(11 * 0.8) = 9
    assert np.isclose(lo[0], 2 * np.exp(-0.9)) and np.isclose(hi[0], 2 * np.exp(0.9))


def test_log_cqr_correction():
    log_y = np.zeros(10)
    lo, hi, info = log_cqr(np.exp(log_y), np.full(10, -0.5), np.full(10, 0.5), np.array([-1.0]), np.array([1.0]), coverage=0.8)
    assert np.isclose(info["correction_log"], -0.5)
    assert np.isclose(lo[0], np.exp(-0.5)) and np.isclose(hi[0], np.exp(0.5))


# --------------------------------------------------------------------------- inference

def test_cluster_bootstrap_resamples_whole_clusters_within_strata():
    d = np.array([1.0, 1.0, 1.0, 5.0, 5.0, 2.0, 2.0])
    clusters = np.array(["a", "a", "a", "b", "b", "c", "c"])
    strata = np.array([1, 1, 1, 1, 1, 2, 2])
    means, n_clusters = cluster_bootstrap_draws(d, clusters, strata, n_resamples=2000, seed=3)
    assert n_clusters == 3
    # stratum 2 has one cluster, always drawn; stratum 1 draws two of {a (sum 3, n 3), b (sum 10, n 2)}
    possible = {(3 + 3 + 4) / 8, (3 + 10 + 4) / 7, (10 + 10 + 4) / 6}
    assert set(np.round(np.unique(means), 10)) <= {round(v, 10) for v in possible}


def test_cluster_bootstrap_ci_and_p_value_are_deterministic():
    rng = np.random.default_rng(0)
    d = rng.normal(0.5, 1.0, 600)
    clusters = rng.integers(0, 30, 600).astype(str)
    strata = rng.integers(0, 3, 600)
    a = cluster_bootstrap_mean(d, clusters, strata, n_resamples=500, seed=9)
    b = cluster_bootstrap_mean(d, clusters, strata, n_resamples=500, seed=9)
    assert a == b
    assert a["ci_low"] < a["estimate"] < a["ci_high"] and a["ci_low"] > 0 and a["p_two_sided"] < 0.05
    with pytest.raises(ValueError):
        cluster_bootstrap_mean(d, clusters[:-1], strata, n_resamples=10, seed=1)


# --- Amendment 1: histogram gradient boosting -------------------------------------------


def test_hist_gradient_boosting_maps_exact_settings():
    from sklearn.ensemble import HistGradientBoostingRegressor

    from effort_estimation.study3.conditions import hist_gradient_boosting, make_regressor

    model = hist_gradient_boosting({"n_estimators": 300, "learning_rate": 0.05, "max_depth": 3, "min_samples_leaf": 20}, seed=7)
    assert isinstance(model, HistGradientBoostingRegressor)
    assert (model.max_iter, model.learning_rate, model.max_depth, model.min_samples_leaf) == (300, 0.05, 3, 20)
    assert model.early_stopping is False and model.max_leaf_nodes is None and model.random_state == 7
    assert hist_gradient_boosting({"n_estimators": 10}, seed=0).min_samples_leaf == 1
    with pytest.raises(ValueError, match="subsample"):
        hist_gradient_boosting({"subsample": 0.5}, seed=0)
    assert isinstance(make_regressor("gradient_boosting", {"n_estimators": 5}, 0), HistGradientBoostingRegressor)
    assert not isinstance(make_regressor("ridge", {"alpha": 1.0}, 0), HistGradientBoostingRegressor)


def test_quantile_pair_uses_histogram_quantile_boosting():
    from sklearn.ensemble import HistGradientBoostingRegressor

    from effort_estimation.study3.conditions import QuantilePair

    pair = QuantilePair("gradient_boosting", 0.8, categorical=CATS, gb_params={"n_estimators": 5, "max_depth": 2}, seed=3)
    model = pair._model(0.1).named_steps["model"]
    assert isinstance(model, HistGradientBoostingRegressor)
    assert (model.loss, model.quantile, model.max_iter, model.early_stopping) == ("quantile", 0.1, 5, False)
    assert not isinstance(QuantilePair("linear_estimate", 0.8)._model(0.1), HistGradientBoostingRegressor)


# --- seed-free reuse in the seed diagnostics ---------------------------------------------

SEED_TEST_GRIDS = {
    "ridge": {"alpha": [1.0, 10.0]},
    "random_forest": {"n_estimators": [15], "max_depth": [4], "min_samples_leaf": [5]},
    "gradient_boosting": {"n_estimators": [20], "learning_rate": [0.1], "max_depth": [2]},
}


def test_seed_free_models_do_not_depend_on_the_seed(population):
    from effort_estimation.study3.conditions import SEED_FREE_MODELS, QuantilePair, make_pipeline

    pop = population.tasks
    origin = quarterly_origins(pop, "2016Q1", "2016Q1")[0]
    fit, test = pop.loc[origin.fit], pop.loc[origin.test]
    X_fit, X_test = feature_frame(fit, CATS, include_estimate=True), feature_frame(test, CATS, include_estimate=True)
    y = np.log(fit["HoursActual"].to_numpy(float))
    for name in SEED_FREE_MODELS:
        params = {k: v[0] for k, v in SEED_TEST_GRIDS[name].items()}
        a, b = (make_pipeline(name, params, CATS, True, seed=s, min_frequency=3).fit(X_fit, y).predict(X_test) for s in (1, 999))
        assert np.array_equal(a, b), name
    gb = {"n_estimators": 20, "learning_rate": 0.1, "max_depth": 2, "min_samples_leaf": 5}
    one, two = (QuantilePair("gradient_boosting", 0.8, categorical=CATS, gb_params=gb, seed=s, min_frequency=3).fit(fit).predict_log(test)
                for s in (1, 999))
    assert all(np.array_equal(p, q) for p, q in zip(one, two))
    # and the seed-dependent model really does depend on it, so the test can detect a difference
    params = {k: v[0] for k, v in SEED_TEST_GRIDS["random_forest"].items()}
    a, b = (make_pipeline("random_forest", params, CATS, True, seed=s, min_frequency=3).fit(X_fit, y).predict(X_test) for s in (1, 999))
    assert not np.array_equal(a, b)


def test_select_model_with_cached_records_equals_full_refit(population):
    pop = population.tasks
    fit = pop.loc[quarterly_origins(pop, "2016Q1", "2016Q1")[0].fit]
    kwargs = dict(n_splits=3, min_frequency=3)
    primary = select_model(fit, CATS, True, SEED_TEST_GRIDS, seed=1, **kwargs)
    full = select_model(fit, CATS, True, SEED_TEST_GRIDS, seed=2, **kwargs)
    reused = select_model(fit, CATS, True, SEED_TEST_GRIDS, seed=2, cached_records=primary.cv_records, **kwargs)
    assert (reused.model_name, reused.params) == (full.model_name, full.params)
    assert reused.cv_records == full.cv_records


def test_seed_diagnostic_reuse_equals_full_refit(population, small_config):
    from dataclasses import replace

    from effort_estimation.study3.runner import Spec, _origin_outputs

    pop = population.tasks
    config = small_config
    config["models"]["candidate_grids"] = SEED_TEST_GRIDS
    origin = quarterly_origins(pop, "2016Q2", "2016Q2")[0]
    primary_spec = Spec("primary", tuple(CATS), seed=20261207)
    primary = _origin_outputs(pop, origin, config, primary_spec, {"analysis": "primary"})
    spec = replace(primary_spec, name="seed_diagnostics", seed=2)
    label = {"analysis": "seed_diagnostics", "model_seed": 2}
    full = _origin_outputs(pop, origin, config, spec, label)
    reused = _origin_outputs(pop, origin, config, spec, label, reuse=primary)
    for condition in ("A", "A_star", "B", "C"):
        for part in ("cal", "test"):
            assert np.array_equal(full["point"][condition][part], reused["point"][condition][part])
    assert full["intervals"].keys() == reused["intervals"].keys()
    assert all(np.array_equal(full["intervals"][k][i], reused["intervals"][k][i]) for k in full["intervals"] for i in (0, 1))
    assert full["selections"] == reused["selections"] and full["cv_records"] == reused["cv_records"]
    assert pd.DataFrame(full["calibration_rows"]).equals(pd.DataFrame(reused["calibration_rows"]))
    with pytest.raises(ValueError, match="same split"):
        other = quarterly_origins(pop, "2016Q3", "2016Q3")[0]
        _origin_outputs(pop, other, config, spec, label, reuse=primary)
