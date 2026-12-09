# Study 4 Gate 4: Pipeline Verification

**Implements:** Gate 4 of the locked protocol (`Study4_JOSSE_Protocol_v1.0.md`, §13 step 1) and the checklist in the lock record.
**Status:** Complete. Pipeline implemented and verified on synthetic data. **No JOSSE model has been run.** The real data were loaded only to confirm counts (§2).
**Prepared:** 2026-12-09

## 1. Code

| Module | Role |
|---|---|
| `src/effort_estimation/study4/josse_data.py` | Loads the raw CSVs, `timing.csv` and `cutoff_values.csv`, after verifying all input hashes. Builds one feature vector per issue: values at the cutoff for Class A, exported values otherwise. Converts times to UTC |
| `src/effort_estimation/study4/design.py` | Annual rolling origins with the 300-issue calibration rule and Amendment 1. Also the fraction rule for sensitivity 4 |
| `src/effort_estimation/study4/conditions.py` | Conditions A, A\*, A_med, A_gate, B and C. Study 4 inputs: four categoricals plus component count and sub-task flag. CQR quantile pairs |
| `src/effort_estimation/study4/runner.py` | Jobs for all 16 components; integrity and full modes; checkpoints; inference (primary, four Holm-adjusted key secondaries, populations S1 and S2); sensitivities; manifest |

**Reused unchanged from Studies 2–3:**
- `AStar` and log-scale split conformal and CQR;
- histogram gradient boosting (Study 3, Amendment 1);
- the project-grouped splits and training-size subsampling;
- the cluster and row-level bootstraps, Wilcoxon and Holm;
- permutation importance;
- the checkpoint store and the integrity-reference check.

## 2. Amendment 1

Loading the real issue frame (counts only) showed 33 eligible issues, 8 of them Class A, whose estimate-set time is after their Resolved time. Under the protocol's wording, such an issue could be both training and test at one origin.

Amendment 1 adds "order time before the origin" to the training-pool rule. It is recorded in the lock record and in the config (`amendments: id 1`), and the runner refuses a config without it. It was made before any JOSSE model run.

**Real-data load check** (counts only):

| Count | Value |
|---|---|
| Rows in the raw CSVs | 21,645 |
| Eligible issues | 4,294 (Apache 1,164; JBoss 2,123; Spring 1,007) |
| Class A | 1,775 |
| With complete history | 1,843 |
| Raw CSV hashes verified against the archive manifest | All 24 |
| Load time | 9 s |

## 3. Tests (`tests/study4/`, synthetic data only)

25 tests, all passing: 17 unit tests and 8 end-to-end tests.

| Checklist item (lock record) | Tests |
|---|---|
| Annual origins; training pool resolved before the origin; 300 most recent as calibration; ties by issue key | `test_origins_follow_the_label_and_order_rules`, `test_calibration_ties_are_broken_by_issue_key` |
| Amendment 1 | `test_amendment_1_keeps_late_estimates_out_of_training_before_their_order_time`, `test_runner_refuses_config_without_amendment_1` |
| No issue in more than one set | `check_disjoint` on every split, plus the origin tests |
| One feature vector per issue (cutoff values for Class A) | `test_loader_applies_eligibility_and_uses_cutoff_values_for_class_a`, `test_full_run_outputs_pairing_and_inference` (test baseline equals the issue's estimate) |
| UTC conversion of exports with different offsets | `test_loader_converts_times_to_utc` |
| Populations P, S1 and S2 | `test_populations_and_sensitivity_sets`. Also in the full run: P lies inside S1 with identical predictions |
| A_med; A_gate and its tie order | `test_a_med_is_median_regression_on_log_scale`, `test_a_gate_picks_lowest_validation_mae_with_tie_order`, `test_a_gate_chooses_calibration_when_estimates_are_biased` |
| Unseen categories | `test_ml_conditions_handle_unseen_categories` |
| C uses the estimate; B does not | `test_model_c_uses_estimate_and_b_does_not` |
| Conformal rank with m = 300 (k = 241 at 80%, 271 at 90%); CQR crossings | `test_conformal_rank_with_300_calibration_issues`, `test_quantile_pair_counts_and_reorders_crossings` |
| Paired alignment of the six conditions | Runner integrity checks in every end-to-end test |
| Cluster bootstrap, row bootstrap, Holm over four | `test_inference_set_reports_primary_and_holm_adjusted_key_secondaries` |
| Sensitivity set construction | `test_populations_and_sensitivity_sets` (completed-only, no sub-tasks, Class A training, exported values, project-grouped); full-run test for the not-logged-at-creation, Apache-only and exported-values sets |
| Hash verification and refusal | `test_loader_refuses_mismatched_hashes`, `test_locked_protocol_hash_matches_config` |
| Result-access rule | `test_integrity_run_writes_no_held_out_outputs` (all 16 components), `test_full_mode_requires_a_matching_integrity_run` |
| Locked values | `test_config_matches_locked_protocol_values` |
| Reproducibility and resuming | `test_runs_are_reproducible`, `test_interrupted_run_resumes_from_checkpoints_with_identical_outputs` |

**Full repository suite:** 139 passed, 1 skipped. The skipped test is a Study 2 figure test that needs matplotlib, which is not installed in the test environment. Studies 2–3 are unaffected.

**Environment:** Python 3.13.7, scikit-learn 1.9.1, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, 12 logical cores.

## 4. Runtime

`scripts/study4/runtime_projection.py` timed one primary job (all six conditions, the full locked grids, CQR at both levels) on synthetic issues of the real size spanning 2004–2019. Output in `gate4/runtime_projection.json`.

| Fit size | Seconds per job |
|---|---|
| 775 | 18.7 |
| 2,367 | 21.4 |
| 3,708 | 23.5 |

- **One primary pass** (12 origins): about 4.2 minutes.
- **All components** (populations, sensitivities, 5 diagnostic seeds, training size): about **1.4 hours** per run, plus a few minutes for importance and bootstraps.
- No runtime amendment is needed.

## 5. Next step

Gate 5:
1. commit the pipeline;
2. run the integrity run on JOSSE (about 1.5 h; manifest, counts, warnings and integrity checks only);
3. audit it;
4. run the full run on the same commit.
