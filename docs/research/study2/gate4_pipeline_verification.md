# Study 2 Gate 4: Pipeline Implementation and Synthetic Verification

**Date:** 2026-12-06
**Protocol:** `Study2_SiP_Protocol_v1.0.md` (locked; SHA-256 `590369d5…afe8c`, checked by the runner at every start)
**Status:** **Gate 4 passed.** Part A (primary-analysis pipeline) and Part B (training-size, sensitivities 1–6, permutation importance, diagnostic seed reruns) are implemented and verified on synthetic data. No SiP model has been run and no SiP outcome metric has been computed.

## 1. What was built

| File | Implements |
|---|---|
| `configs/study2/sip_v1.yaml` | Every protocol-fixed value: data hashes, filters, variables, test years, grids, seeds, coverage levels, bootstrap settings. It carries the locked protocol hash |
| `src/effort_estimation/study2/sip_data.py` | §2–§3. Verifies file hashes; reads the task file as cp1252; checks that task-level fields are identical across per-developer rows and that developer hours sum to the task total; collapses to one row per task; never loads excluded fields; applies the §2.1 filters and records the sample flow |
| `src/effort_estimation/study2/design.py` | §4, §9, §10. Rolling-origin annual sets, with the label-availability rule (`CompletedOn` before the origin) for fit and calibration; checks the three sets don't overlap; project-grouped 5-fold splits (sensitivity 2); seeded fit-set subsampling (§9) |
| `src/effort_estimation/study2/conditions.py` | §5–§6, §10. Conditions A, A\*, B, C on the log or raw-hours scale; model selection inside the fit set by expanding-window time-series validation on back-transformed MAE; one-hot encoding that tolerates unseen categories; quantile models for CQR |
| `src/effort_estimation/study2/importance.py` | §11. Held-out permutation importance (MAE increase in hours) for B and C; rank stability across origins via the v0.5 helper |
| `src/effort_estimation/study2/intervals_log.py` | §6. Log-scale split conformal and log-scale CQR, using the shared v0.5 `conformal_rank` |
| `src/effort_estimation/study2/inference.py` | §8. Year-stratified bootstrap, (project × year) cluster bootstrap, Wilcoxon, decision rule; reuses v0.5 `holm_adjust` |
| `src/effort_estimation/study2/runner.py` | §9–§14. Protocol-hash check; components `primary`, `strict_timing`, `seen_projects`, `project_grouped`, `raw_hours`, `extended_predictors`, `fixed_learner`, `training_size`, `importance`, `seed_diagnostics` (all by default; `primary` is mandatory); `integrity` mode writes no predictions, metrics, inference, importance or sensitivity results for any component; `full` mode is refused unless a passed integrity run with the same data, protocol, config, code commit and component list is supplied; manifest with provenance, attribution and output hashes; optional `--n-jobs` parallelism with results identical to serial |
| `tests/study2/` | 37 synthetic tests; no real SiP data is read |

The v0.5 code is unchanged: Study 2 reuses `conformal_rank` and `holm_adjust` without modifying them.

## 2. Verification

```text
PYTHONPATH=src .venv-test/Scripts/python.exe -m pytest tests -q
76 passed   (39 existing v0.5 tests + 37 Study 2 tests; 148 s)
git diff --check: clean
```

The lock-record checklist is covered as follows:

| Required check (lock record) | Test(s) |
|---|---|
| Label-availability rules for each origin | `test_rolling_origin_label_availability_and_membership`, `test_rolling_origins_on_synthetic_data_are_disjoint_and_label_known` |
| Fit, calibration and test sets don't overlap | `test_check_disjoint_raises_on_overlap`, runner membership check in `test_full_run_primary_outputs_are_paired_and_valid` |
| Unseen-category handling | `test_unseen_categories_do_not_fail` (synthetic data also has a project that first appears in 2013) |
| Log-scale conformal rank and threshold | `test_log_split_conformal_rank_and_threshold_hand_checked`, `test_log_split_conformal_unsupported_level_and_bad_inputs` |
| CQR correction and crossing quantiles | `test_log_cqr_correction_and_inversion_handling`, `test_quantile_pair_reorders_crossings` |
| The four conditions scored on the same tasks in the same order | `test_full_run_primary_outputs_are_paired_and_valid` (includes A = raw estimate exactly), runner `integrity_checks` |
| Bootstrap stratified by year | `test_stratified_bootstrap_*` (exact within-stratum case, reproducibility, coverage) |
| Manifest fields | `test_integrity_run_writes_no_held_out_outputs` |
| Part B components | `test_full_run_all_components` (subset sensitivities equal the primary predictions; grouped split tests every task once with no project in both test and fit/calibration; raw-hours intervals and floor; fixed learner never tunes; training-size fit counts; importance features per condition; seed list; all six sensitivity contrasts), `test_project_folds_balance_and_reproducibility`, `test_project_grouped_splits_keep_projects_together`, `test_subsample_fit_keeps_calibration_and_test`, `test_raw_scale_a_star_and_floor`, `test_permutation_importance_detects_the_estimate`, `test_parallel_and_serial_runs_match` |
| Additional | B never uses the estimate; A\* recovers a known log–log relation; loader rejects hash, row-consistency and hours-sum errors; protocol-hash mismatch blocks a run; full mode is refused without a matching integrity run, or with a different component list; unknown components and runs without `primary` are rejected; repeated runs are bit-identical |

**Determinism fix found by testing:** Random Forest predictions summed in parallel differed in the last floating-point bits between identical runs. Forests now fit in parallel but predict single-threaded (`DeterministicRandomForest`), and repeated full runs are bit-identical.

## 3. Implementation choices where the protocol is silent

None of these changes anything the protocol fixes; each fills a detail it leaves open. They are recorded here so they are fixed before any SiP result exists.

1. **CQR intervals inverted by a negative correction** collapse to their midpoint (zero width), and the count is reported as `inverted_after_correction`.
2. **Holm adjustment for the two key secondary contrasts** uses two-sided bootstrap p-values from the same year-stratified resamples: 2 × the smaller of P(mean\* ≤ 0) and P(mean\* ≥ 0). Bootstrap intervals and Wilcoxon p-values are also reported.
3. **Pooled NMIW** is the mean over test tasks of (width ÷ median `HoursActual` of that origin's fit set).
4. **Unseen categories** map to the encoder's "infrequent" level when one exists; otherwise to all-zeros (`handle_unknown="infrequent_if_exist"`).
5. **A\* quantile model:** linear `QuantileRegressor` on log estimate (`alpha=0`, HiGHS solver).
6. **Inner validation order:** fit set sorted by `EstimateOn`, ties broken by `TaskNumber`; scikit-learn `TimeSeriesSplit(3)`.
7. **Wilcoxon:** two-sided, `zero_method="wilcox"`; reported as 1.0 if all differences are zero.

Part B choices:

8. **Strict-timing (sens. 1) and seen-projects (sens. 5)** are subsets of the primary test predictions, scored with the same fitted models; no refit. Seen project = the task's `ProjectCode` appears in that origin's fit set.
9. **Project-grouped split (sens. 2):** projects are shuffled with the study seed, then assigned largest-first to the currently lightest of 5 folds. Fold *k* is the test set, fold *k*+1 (mod 5) the calibration set, the rest the fit set. No time ordering; inner model selection still uses `TimeSeriesSplit` on the fit set.
10. **Raw-hours models (sens. 3):** only the target scale changes. C still takes the log estimate as an input; A\* regresses `HoursActual` on `HoursEstimate`; predictions are floored at 0.01 h. Intervals use split conformal on absolute hour residuals (v0.5 function, lower bound clipped at 0); CQR is not run on this scale.
11. **Fixed learner (sens. 6):** gradient boosting with the protocol's fixed quantile-GB settings (300 trees, learning rate 0.05, depth 3, leaf 20), no inner tuning.
12. **Training size (§9):** subsample size max(2, ⌊*n*·fraction⌋), drawn without replacement from the label-known fit set with seeds 101–110; calibration and test sets unchanged.
13. **Permutation importance (§11):** 20 shuffles per input column on each origin's test tasks, using the primary selected B and C models; importance = mean increase in MAE (hours). Stability = Spearman rank correlation across origins and top-3 overlap.
14. **Seed diagnostics (§5.1):** the primary analysis is refitted with model seeds 1–5 (selection repeated); only the per-seed primary contrast (C vs A\*: estimate, 95% CI, decision) is reported; it is never used to choose a result.
15. **Parallelism:** `--n-jobs` runs independent origin×analysis jobs in joblib `loky` worker processes; results are byte-identical to a serial run (tested).

## 4. Part B

Implemented and tested (§1–§3). The earlier `not_implemented_in_this_run` manifest field is gone: the manifest now lists the `components` actually run, and that list is part of the integrity fingerprint.

## 5. Next steps

1. Commit the Gate 4 code, so the integrity run is tied to a clean commit.
2. Gate 5 step 1: run the SiP integrity run (`python -m effort_estimation.study2.runner --mode integrity --require-clean-tree`) from a committed tree, and inspect only the manifest, counts, warnings and checks.
3. Gate 5 step 2: the full run, referencing the passed integrity run.
