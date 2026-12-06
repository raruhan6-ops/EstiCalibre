"""Unit tests for the Study 2 pipeline (Gate 4). Synthetic data only."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from effort_estimation.study2.conditions import AStar, MLCondition, QuantilePair, Selection, select_model, time_ordered
from effort_estimation.study2.design import Origin, check_disjoint, rolling_origins
from effort_estimation.study2.inference import cluster_bootstrap_mean, decision, stratified_bootstrap_mean
from effort_estimation.study2.intervals_log import log_cqr, log_split_conformal
from effort_estimation.study2.sip_data import apply_population, load_sip_tasks, sha256_file

KEEP = ["COMPLETED", "FINISHED", "RELEASED"]


# ----------------------------------------------------------------- loading and population

def test_loader_reads_cp1252_and_collapses_developer_rows(synthetic_sip):
    info, dates = synthetic_sip
    raw = pd.read_csv(info, encoding="cp1252")
    tasks, meta = load_sip_tasks(info, dates)
    assert len(tasks) == raw["TaskNumber"].nunique() == meta["tasks"]
    assert meta["rows_task_info"] == len(raw) > len(tasks)
    assert tasks.index.is_unique
    for excluded in ("DeveloperID", "DeveloperHoursActual", "TaskPerformance", "DeveloperPerformance", "Summary"):
        assert excluded not in tasks.columns
    assert pd.api.types.is_datetime64_any_dtype(tasks["EstimateOn"])


def test_loader_rejects_hash_mismatch(synthetic_sip):
    info, dates = synthetic_sip
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        load_sip_tasks(info, dates, task_info_sha256="0" * 64)
    load_sip_tasks(info, dates, task_info_sha256=sha256_file(info), dates_sha256=sha256_file(dates))


def test_loader_rejects_inconsistent_task_rows(tmp_path, synthetic_sip):
    info, dates = synthetic_sip
    raw = pd.read_csv(info, encoding="cp1252")
    multi = raw["TaskNumber"].value_counts().loc[lambda s: s > 1].index[0]
    row = raw.index[raw["TaskNumber"] == multi][1]
    raw.loc[row, "HoursEstimate"] = raw.loc[row, "HoursEstimate"] + 1
    bad = tmp_path / "bad.csv"
    raw.to_csv(bad, index=False, encoding="cp1252")
    with pytest.raises(ValueError, match="vary within a task"):
        load_sip_tasks(bad, dates)


def test_loader_rejects_developer_hours_not_summing(tmp_path, synthetic_sip):
    info, dates = synthetic_sip
    raw = pd.read_csv(info, encoding="cp1252")
    raw.loc[0, "DeveloperHoursActual"] += 5
    bad = tmp_path / "bad.csv"
    raw.to_csv(bad, index=False, encoding="cp1252")
    with pytest.raises(ValueError, match="summing"):
        load_sip_tasks(bad, dates)


def test_population_flow_and_timing_rules(synthetic_sip):
    tasks, _ = load_sip_tasks(*synthetic_sip)
    primary = apply_population(tasks, keep_statuses=KEEP)
    strict = apply_population(tasks, keep_statuses=KEEP, timing_rule="estimate_before_start")
    assert set(primary.tasks["StatusCode"]) <= set(KEEP)
    assert (primary.tasks["EstimateOn"] <= primary.tasks["StartedOn"]).all()
    assert (strict.tasks["EstimateOn"] < strict.tasks["StartedOn"]).all()
    assert set(strict.tasks.index) < set(primary.tasks.index)
    counts = [step["tasks"] for step in primary.flow]
    assert counts == sorted(counts, reverse=True)
    with pytest.raises(ValueError):
        apply_population(tasks, keep_statuses=KEEP, timing_rule="anything")


# ----------------------------------------------------------------- design

def _toy_tasks() -> pd.DataFrame:
    rows = {
        1: ("2008-03-01", "2008-04-01"),   # fit for 2010
        2: ("2008-12-30", "2010-02-01"),   # estimated 2008 but completed after 1 Jan 2010 -> not label-known for 2010
        3: ("2009-06-01", "2009-07-01"),   # calibration for 2010
        4: ("2009-12-31", "2010-01-05"),   # calibration-year task completed after origin -> excluded for 2010
        5: ("2010-01-01", "2010-02-01"),   # test 2010
        6: ("2010-12-31", None),           # test 2010 even without completion date
    }
    frame = pd.DataFrame(
        {"EstimateOn": [pd.Timestamp(e) for e, _ in rows.values()],
         "CompletedOn": [pd.Timestamp(c) if c else pd.NaT for _, c in rows.values()]},
        index=pd.Index(list(rows), name="TaskNumber"),
    )
    return frame


def test_rolling_origin_label_availability_and_membership():
    (origin,) = rolling_origins(_toy_tasks(), [2010])
    assert list(origin.fit) == [1]
    assert list(origin.calibration) == [3]
    assert list(origin.test) == [5, 6]
    assert origin.origin_date == pd.Timestamp("2010-01-01")


def test_rolling_origins_on_synthetic_data_are_disjoint_and_label_known(synthetic_sip):
    tasks = apply_population(load_sip_tasks(*synthetic_sip)[0], keep_statuses=KEEP).tasks
    origins = rolling_origins(tasks, [2010, 2011, 2012, 2013, 2014])
    all_test = np.concatenate([o.test for o in origins])
    assert len(all_test) == len(set(all_test))
    for o in origins:
        assert (tasks.loc[o.fit, "CompletedOn"] < o.origin_date).all()
        assert (tasks.loc[o.calibration, "CompletedOn"] < o.origin_date).all()
        assert (tasks.loc[o.fit, "EstimateOn"].dt.year < o.test_year - 1).all()
        assert (tasks.loc[o.calibration, "EstimateOn"].dt.year == o.test_year - 1).all()
        assert (tasks.loc[o.test, "EstimateOn"].dt.year == o.test_year).all()


def test_strict_test_subset_keeps_fit_and_calibration_rules(synthetic_sip):
    tasks = load_sip_tasks(*synthetic_sip)[0]
    primary = apply_population(tasks, keep_statuses=KEEP).tasks
    strict = apply_population(tasks, keep_statuses=KEEP, timing_rule="estimate_before_start").tasks
    full = rolling_origins(primary, [2012])[0]
    restricted = rolling_origins(primary, [2012], test_tasks=strict)[0]
    assert np.array_equal(full.fit, restricted.fit) and np.array_equal(full.calibration, restricted.calibration)
    assert set(restricted.test) <= set(full.test)


def test_check_disjoint_raises_on_overlap():
    origin = Origin(2010, pd.Timestamp("2010-01-01"), np.array([1, 2]), np.array([3]), np.array([2, 4]))
    with pytest.raises(ValueError, match="share tasks"):
        check_disjoint(origin)


def test_empty_set_raises():
    with pytest.raises(ValueError, match="empty"):
        rolling_origins(_toy_tasks(), [2016])


# ----------------------------------------------------------------- conditions

def _fit_frame(n=300, seed=0):
    rng = np.random.default_rng(seed)
    est = np.exp(rng.normal(1.5, 0.7, n))
    frame = pd.DataFrame({
        "EstimateOn": pd.Timestamp("2008-01-01") + pd.to_timedelta(rng.integers(0, 700, n), unit="D"),
        "HoursEstimate": est,
        "HoursActual": np.exp(0.3 + 0.8 * np.log(est)),
        "ProjectCode": rng.choice(["P1", "P2", "P3"], n), "Category": rng.choice(["D", "O"], n),
        "SubCategory": rng.choice(["E", "B"], n), "RaisedByID": rng.integers(1, 4, n), "AssignedToID": rng.integers(1, 4, n),
    }, index=pd.Index(np.arange(1000, 1000 + n), name="TaskNumber"))
    return frame


CATS = ["ProjectCode", "Category", "SubCategory", "RaisedByID", "AssignedToID"]


def test_a_star_recovers_known_log_log_relation():
    frame = _fit_frame()
    model = AStar().fit(frame)
    coef = model.coefficients()
    assert coef["intercept"] == pytest.approx(0.3, abs=1e-8)
    assert coef["slope"] == pytest.approx(0.8, abs=1e-8)
    assert np.allclose(model.predict(frame), frame["HoursActual"])


def test_unseen_categories_do_not_fail():
    frame = _fit_frame()
    selection = Selection("ridge", {"alpha": 1.0})
    model = MLCondition(selection, CATS, include_estimate=True, seed=1, min_frequency=5).fit(frame)
    new = frame.head(5).copy()
    new["ProjectCode"] = "NEVER_SEEN"
    new["AssignedToID"] = 999
    pred = model.predict(new)
    assert pred.shape == (5,) and np.isfinite(pred).all() and (pred > 0).all()
    pair = QuantilePair("gradient_boosting", 0.8, categorical=CATS, include_estimate=False,
                        gb_params={"n_estimators": 10, "max_depth": 2}, seed=1, min_frequency=5).fit(frame)
    lo, hi, _ = pair.predict_log(new)
    assert np.isfinite(lo).all() and (lo <= hi).all()


def test_condition_b_never_sees_the_estimate():
    frame = _fit_frame()
    model = MLCondition(Selection("ridge", {"alpha": 1.0}), CATS, include_estimate=False, seed=1, min_frequency=5).fit(frame)
    altered = frame.copy()
    altered["HoursEstimate"] = altered["HoursEstimate"] * 100
    assert np.allclose(model.predict(frame), model.predict(altered))


def test_model_selection_uses_time_ordered_fit_rows_only():
    frame = _fit_frame()
    grids = {"ridge": {"alpha": [0.1, 10.0]}}
    selection = select_model(frame, CATS, True, grids, n_splits=3, seed=1, min_frequency=5)
    assert len(selection.cv_records) == 2
    assert sum(r["selected"] for r in selection.cv_records) == 1
    assert all(r["n_folds"] == 3 for r in selection.cv_records)
    ordered = time_ordered(frame)
    assert ordered["EstimateOn"].is_monotonic_increasing


# ----------------------------------------------------------------- intervals

def test_log_split_conformal_rank_and_threshold_hand_checked():
    # 9 calibration points with log-ratio errors 0.1 ... 0.9; 80% -> rank ceil(10 * 0.8) = 8 -> q = 0.8
    y = np.exp(np.arange(1, 10) / 10)
    pred = np.ones(9)
    lo, hi, info = log_split_conformal(y, pred, [2.0], coverage=0.8)
    assert info["rank"] == 8
    assert info["threshold_log"] == pytest.approx(0.8)
    assert lo[0] == pytest.approx(2 * np.exp(-0.8)) and hi[0] == pytest.approx(2 * np.exp(0.8))


def test_log_split_conformal_unsupported_level_and_bad_inputs():
    with pytest.raises(ValueError, match="No finite"):
        log_split_conformal(np.ones(3), np.ones(3), [1.0], coverage=0.9)
    with pytest.raises(ValueError, match="positive"):
        log_split_conformal([1.0, 0.0], [1.0, 1.0], [1.0], coverage=0.5)


def test_log_cqr_correction_and_inversion_handling():
    log_y = np.log(np.array([1.0, 2.0, 4.0, 8.0]))
    # Wide calibration bounds -> negative correction shrinks intervals.
    lo, hi = log_y - 1.0, log_y + 1.0
    out_lo, out_hi, info = log_cqr(np.exp(log_y), lo, hi, [0.0, 0.0], [0.1, 2.0], coverage=0.5)
    assert info["correction_log"] == pytest.approx(-1.0)
    assert info["inverted_after_correction"] == 1
    assert (out_lo <= out_hi).all()
    assert out_lo[1] == pytest.approx(np.exp(1.0)) and out_hi[1] == pytest.approx(np.exp(1.0))


def test_quantile_pair_reorders_crossings():
    frame = _fit_frame()
    noise = np.exp(np.random.default_rng(4).normal(0, 0.5, len(frame)))
    frame["HoursActual"] = frame["HoursActual"] * noise  # quantiles must differ to be swapped
    pair = QuantilePair("linear_estimate", 0.9).fit(frame)
    pair.lower_, pair.upper_ = pair.upper_, pair.lower_  # force crossing
    lo, hi, crossed = pair.predict_log(frame)
    assert crossed == len(frame) and (lo <= hi).all()


# ----------------------------------------------------------------- inference

def test_stratified_bootstrap_keeps_strata_and_is_exact_for_constants():
    d = np.full(50, 2.5)
    strata = np.repeat([2010, 2011], 25)
    result = stratified_bootstrap_mean(d, strata, n_resamples=200, seed=1)
    assert result["estimate"] == result["ci_low"] == result["ci_high"] == 2.5
    assert result["n_strata"] == 2


def test_stratified_bootstrap_resamples_within_strata():
    # Stratum A all 0, stratum B all 10: any within-stratum resample has mean exactly 5.
    d = np.concatenate([np.zeros(10), np.full(10, 10.0)])
    strata = np.repeat(["A", "B"], 10)
    result = stratified_bootstrap_mean(d, strata, n_resamples=500, seed=3)
    assert result["ci_low"] == pytest.approx(5.0) and result["ci_high"] == pytest.approx(5.0)


def test_stratified_bootstrap_is_reproducible_and_covers_mean():
    rng = np.random.default_rng(0)
    d = rng.normal(1.0, 1.0, 400)
    strata = np.repeat([1, 2, 3, 4], 100)
    a = stratified_bootstrap_mean(d, strata, n_resamples=2000, seed=9)
    b = stratified_bootstrap_mean(d, strata, n_resamples=2000, seed=9)
    assert a == b
    assert a["ci_low"] < d.mean() < a["ci_high"]


def test_cluster_bootstrap_and_decision_rule():
    d = np.array([1.0, 1.0, 3.0, 3.0])
    result = cluster_bootstrap_mean(d, ["p1", "p1", "p2", "p2"], [1, 1, 1, 1], n_resamples=200, seed=2)
    assert result["n_clusters"] == 2 and 1.0 <= result["ci_low"] <= result["ci_high"] <= 3.0
    assert decision(0.1, 2.0) == "C more accurate than A*"
    assert decision(-2.0, -0.1) == "C less accurate than A*"
    assert decision(-1.0, 1.0) == "no demonstrated difference"


# ----------------------------------------------------------------- Part B units

from effort_estimation.study2.conditions import RAW_PREDICTION_FLOOR  # noqa: E402
from effort_estimation.study2.design import project_folds, project_grouped_splits, subsample_fit  # noqa: E402
from effort_estimation.study2.importance import importance_stability, permutation_importance_hours  # noqa: E402


def _grouped_frame():
    sizes = {"P1": 50, "P2": 30, "P3": 20, "P4": 10, "P5": 8, "P6": 5, "P7": 3}
    codes = [p for p, n in sizes.items() for _ in range(n)]
    return pd.DataFrame({"ProjectCode": codes}, index=pd.Index(np.arange(len(codes)), name="TaskNumber"))


def test_project_folds_balance_and_reproducibility():
    frame = _grouped_frame()
    a = project_folds(frame, n_folds=5, seed=11)
    assert a == project_folds(frame, n_folds=5, seed=11)
    assert set(a) == set(frame["ProjectCode"]) and set(a.values()) == set(range(5))
    with pytest.raises(ValueError, match="at least"):
        project_folds(frame.head(10), n_folds=5, seed=1)


def test_project_grouped_splits_keep_projects_together():
    frame = _grouped_frame()
    splits = project_grouped_splits(frame, n_folds=5, seed=3)
    tested = np.concatenate([s.test for s in splits])
    assert sorted(tested) == list(frame.index)
    for s in splits:
        test_projects = set(frame.loc[s.test, "ProjectCode"])
        assert not test_projects & set(frame.loc[s.fit, "ProjectCode"])
        assert not test_projects & set(frame.loc[s.calibration, "ProjectCode"])
        assert len(s.fit) + len(s.calibration) + len(s.test) == len(frame)


def test_subsample_fit_keeps_calibration_and_test():
    origin = Origin(2010, pd.Timestamp("2010-01-01"), np.arange(100), np.arange(100, 120), np.arange(120, 140))
    sub = subsample_fit(origin, fraction=0.25, seed=101)
    assert len(sub.fit) == 25 and set(sub.fit) <= set(origin.fit)
    assert np.array_equal(sub.calibration, origin.calibration) and np.array_equal(sub.test, origin.test)
    assert np.array_equal(sub.fit, subsample_fit(origin, fraction=0.25, seed=101).fit)
    assert not np.array_equal(sub.fit, subsample_fit(origin, fraction=0.25, seed=102).fit)
    with pytest.raises(ValueError):
        subsample_fit(origin, fraction=0, seed=1)


def test_raw_scale_a_star_and_floor():
    frame = _fit_frame()
    frame["HoursActual"] = 2.0 + 1.5 * frame["HoursEstimate"]
    model = AStar("raw").fit(frame)
    assert model.coefficients()["slope"] == pytest.approx(1.5) and model.coefficients()["intercept"] == pytest.approx(2.0)
    tiny = frame.head(1).copy()
    tiny["HoursEstimate"] = 1e-9
    model.model_.intercept_ = -100.0
    assert model.predict(tiny)[0] == RAW_PREDICTION_FLOOR
    with pytest.raises(ValueError):
        AStar("cube")


def test_permutation_importance_detects_the_estimate():
    frame = _fit_frame()
    model = MLCondition(Selection("ridge", {"alpha": 0.01}), CATS, include_estimate=True, seed=1, min_frequency=5).fit(frame)
    table = permutation_importance_hours(model, frame, repetitions=5, seed=1)
    top = table.sort_values("importance_mean", ascending=False).iloc[0]
    assert top["feature"] == "log_HoursEstimate" and top["importance_mean"] > 0
    assert np.isfinite(table[["importance_mean", "importance_std"]].to_numpy()).all()
    table["condition"], table["test_year"] = "C", 2010
    other = table.copy()
    other["test_year"] = 2011
    stability = importance_stability(pd.concat([table, other]))
    assert stability["C"]["pairwise"][0]["spearman_rank_correlation"] == pytest.approx(1.0)
