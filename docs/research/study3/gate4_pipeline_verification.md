# Study 3 Gate 4: Pipeline Implementation and Synthetic Verification

**Implements:** Gate 4 of `Study3_CESAW_Protocol_v1.0.md` (locked 2026-12-07; lock record `Study3_CESAW_Protocol_v1.0_lock_record.md`).
**Prepared:** 2026-12-07
**Result access:** no CESAW model has been run. The only CESAW reads in Gate 4 were the loader and design checks in §2.2, which compute counts only.

## 1. What was built

| File | Implements |
|---|---|
| `configs/study3/cesaw_v1.yaml` | Every protocol-fixed value: data hashes, population rule, predictors, test quarters, annual years, grids, seeds, coverage levels, bootstrap settings, reporting cell size, Q1-only analyses. It carries the locked protocol hash |
| `src/effort_estimation/study3/cesaw_data.py` | §2–§3. Verifies the task and time-log hashes; reads `\N` as missing; parses `m/d/Y H:M` timestamps with an ISO fallback and raises on anything else; maps each project to one organisation (raises if a project has several); enforces the person-task unit (`plan_item_key` + `person_key` unique); maps CESAW fields onto Study 2's canonical columns; applies the six §2.1 filters with a sample flow; adds the single-person flag; provides the outcome-defined plan = actual flag, used only in full mode |
| `src/effort_estimation/study3/design.py` | §4. Quarterly rolling origins with integer strata `YYYYQ`, the label-availability rule, the disjointness check and the Q1-origin selector. The annual (§10.1) and project-grouped (§10.2) designs reuse Study 2's functions |
| `src/effort_estimation/study3/conditions.py` | §5 and §10.4. Study 2's model selection and conditions, extended with an optional `PersonHistory` transformer. Under Amendment 1, every gradient-boosting model (grid, fixed learner, CQR quantile models for B and C) is `HistGradientBoostingRegressor`; everything else reproduces Study 2 (tested) |
| `src/effort_estimation/study3/inference.py` | §8. Cluster bootstrap (project × quarter clusters resampled within quarter, ratio of sums), vectorised, returning the percentile interval and a two-sided p-value from the same resample stream. Study 2's row-level bootstrap, Wilcoxon test and decision rule are reused |
| `src/effort_estimation/study3/runner.py` | §9–§14. Thirteen components (primary, nine sensitivities, training size, importance, seed diagnostics). Integrity mode writes no predictions, metrics, inference, importance, sensitivity results or outcome-defined counts. Full mode needs a passed integrity run with an identical fingerprint. It writes the cluster-bootstrap primary with the row-level comparison, Holm adjustment on cluster p-values for the key secondaries, per-organisation and planned-hours-band summaries (cells ≥ 30), and the required caveat in `inference.json` and the manifest |
| `scripts/study3/runtime_projection.py`, `model_timing.py`, `parallel_timing.py` | §5.1 runtime rule and the §4 timings, on synthetic data only |
| `tests/study3/` | 34 synthetic tests: 24 unit and 10 end-to-end. No real CESAW data are read |

Study 2 components reused unchanged: A\* (`AStar`), quantile models (`QuantilePair`, subclassed so that B and C use histogram boosting), log-scale split conformal and CQR, permutation importance and rank stability, the row-level bootstrap, Wilcoxon, the decision rule, Holm adjustment, provenance helpers, the warning log, point and interval summaries, diagnostics, and the integrity-run gate. No Study 2 file was modified.

## 2. Verification

### 2.1 Synthetic test suite

Full repository suite: **113 passed, 1 skipped** (a Study 2 figure test that needs matplotlib). That is Study 2's 79 tests plus Study 3's 34, all passing under Amendments 1 and 2.

| Required check (lock record) | Test(s) |
|---|---|
| Quarterly origins and label-availability rules | `test_quarterly_origins_follow_label_availability_rules` (each set equals exactly the rule's row set, not just a subset), `test_quarter_codes_round_trip`, `test_empty_set_raises` |
| No row in more than one set | Same test; Study 2's `check_disjoint` runs on every split |
| Person-task unit key | `test_loader_rejects_duplicate_person_task_rows`, `test_single_person_flag` |
| Unseen-category handling | `test_unseen_categories_do_not_fail` (unseen project, person and phase, with history features on); the synthetic data also have a project that first appears in 2016 |
| Log-scale conformal rank and threshold | `test_log_conformal_rank_and_threshold` (hand-checked: rank 9 of 10 at 80%) |
| CQR correction | `test_log_cqr_correction` (hand-checked) |
| Paired alignment of the four conditions | `test_full_run_outputs_paired_conditions_and_cluster_primary` (test rows equal the integrity-run membership), runner `integrity_checks` on every analysis |
| Cluster bootstrap and row-level comparison | `test_cluster_bootstrap_resamples_whole_clusters_within_strata` (every resampled mean is one of the hand-enumerated cluster combinations), `test_cluster_bootstrap_ci_and_p_value_are_deterministic`; the runner test checks that the decision is based on the cluster interval |
| Leak-free history features | `test_person_history_uses_training_rows_only` (hand-checked counts and medians), `test_history_features_do_not_see_test_targets` (multiplying test targets by 1,000 leaves predictions unchanged) |
| Manifest fields, including the file-hash check | `test_integrity_run_writes_no_held_out_or_outcome_defined_outputs`, `test_loader_verifies_hashes`, `test_locked_protocol_hash_matches_config`, `test_config_matches_locked_protocol_values` |
| Runtime projection | §4 |
| Amendment 1 | `test_hist_gradient_boosting_maps_exact_settings` (settings mapping, no early stopping, unknown settings raise), `test_quantile_pair_uses_histogram_quantile_boosting`, `test_runner_refuses_config_without_amendment_1` |
| Additional | Loader maps units exactly (minutes ÷ 60) and parses the ISO fallback; each of the six population steps removes exactly its planted anomaly; history-off output equals Study 2's `MLCondition`; full mode is refused without a matching integrity run or with a different component list; the organisation-A design tests only organisation A; importance runs on Q1 origins only; plan = actual is labelled as a bounding sensitivity; repeated full runs are identical |

### 2.2 Loader and design on the real data (counts only)

Run once to confirm that the code reproduces the locked counts. No model was fitted and no plan was compared with any actual.

| Quantity | Protocol | Code |
|---|---|---|
| Sample flow | 61,817 → 61,125 → 59,736 → 59,735 → 58,125 → 58,124 → 57,816 | identical |
| Projects / people | 39 / 244 | identical |
| Origins / pooled test rows / unseen-project test rows | 22 / 51,729 / 24,919 | identical |
| Fit, calibration and test sizes at 2012Q1, 2012Q2, 2012Q3 and 2017Q2 | as in §4 | identical |
| Single-person rows | 42,120 | identical |
| Sensitivity designs | — | single-person: 22 origins, 36,358 test rows, smallest calibration set 445; organisation A: 22 origins, 22,779 test rows, smallest calibration set 342. Every set is non-empty |

**Erratum (descriptive count, no rule affected).** Protocol §2.1 gives the population by organisation as A 28,006 and B 8,187, but those figures add up to 57,818, not the 57,816 total. They came from the Gate 1 profile's simpler filter, which kept the year-16 row (organisation A) and the row with missing phase (organisation B). Under the six-step rule the counts are **A 28,005, B 8,186, C 15,718, D 5,907**. The total, every rule and every other count are unchanged, so no amendment is needed. The erratum is recorded in the lock record.

## 3. Implementation choices where the protocol is silent

1. **Planned-hours bands for interval coverage (§7):** ≤1, 1–2, 2–4, 4–8, 8–16 and >16 h. These are Study 2's Gate 6 estimate bins, used so the two studies can be compared. Cells with fewer than 30 rows are suppressed.
2. **CQR in the history sensitivity (§10.4):** not computed. The protocol fixes CQR inputs as the primary predictors, so the history sensitivity reports split-conformal intervals only.
3. **History statistics within the training rows:** a person's median log ratio includes each training row's own value when the model is fitted. This is standard target encoding: it affects only the in-sample fit and never uses test or validation targets.
4. **Missing process name:** none remain after the §2.1 filters. The code fills any with the level `missing`.
5. **Cluster-bootstrap p-value for the Holm step:** Study 2 used row-level p-values. Study 3 uses cluster-bootstrap p-values, consistent with §8 ("95% intervals from the same cluster bootstrap"). The row-level contrast is still reported for comparison.
6. **Strata codes:** quarters are stored as integers `YYYYQ` (20121 = 2012Q1) so they fit Study 2's `Origin` record unchanged.

## 4. Runtime projection (§5.1 rule)

All timings are on synthetic data with CESAW's dimensions (`scripts/study3/`), on the 12-core machine that will run Gate 5. No CESAW data were read.

**4.1 Locked design, exact gradient boosting.** One origin took 127.8 s at 4,000 fit rows, 1,158.7 s at 12,000 and 6,220.3 s at 30,000 (time ∝ n^1.93), projecting to about 500 hours on one worker. Per-model timing at 12,000 rows (`model_timing.py`) put about 79% of the cost in the exact `GradientBoostingRegressor` (16–69 s per grid fit, 38 s per quantile fit), whose cost grows roughly with n² on the wide one-hot inputs. → **Amendment 1** (histogram gradient boosting; lock record).

**4.2 After Amendment 1.** One origin: 48.9 s at 4,000 rows, 307.2 s at 12,000, 1,533.5 s at 30,000, 4,109.0 s at 55,000 (time ∝ n^1.70). Projected total 109.6 hours on one worker (primary 12.5 h; seed diagnostics 37.5 h; training size 16.6 h; raw hours 12.5 h; history 12.5 h; the rest about 18 h). Still over 24 hours, so the pre-agreed §5.1 reduction applies. → **Amendment 2** (Random Forest grid {12, None} × {20}; lock record).

**4.3 After Amendment 2.** One origin: 37.0 s at 4,000 rows and 152.2 s at 12,000 (half the 307.2 s before). The runtime rule has no further step, and the design is otherwise run as locked.

**4.4 Engineering changes (no protocol change; outputs identical, tested).**

| Change | Measured effect | Test |
|---|---|---|
| Seed diagnostics reuse the primary's seed-free fits (Ridge and histogram-boosting inner-CV errors; CQR quantile models) and refit only what depends on the seed (Random Forest, final models, A\*) | One 12,000-row seed-diagnostic origin: 148.9 s refitting everything, 69.8 s with reuse (ratio 0.47) | `test_seed_free_models_do_not_depend_on_the_seed`, `test_select_model_with_cached_records_equals_full_refit`, `test_seed_diagnostic_reuse_equals_full_refit` |
| Per-job checkpoints so an interrupted run resumes (keyed on data, protocol and config hashes, mode, source code and package versions; deleted when the run finishes) | Protects against loss of a multi-day run | `test_interrupted_run_resumes_from_checkpoints_with_identical_outputs`, `test_checkpoints_are_not_reused_across_modes_or_configs` |

**Parallel origins: not used.** Four 12,000-row origins took 589.5 s serially, 513.4 s with 2 workers and 554.8 s with 4 (each worker's threads capped at cores ÷ workers). The gain is at most 1.15× because Random Forest and histogram boosting already use all cores. The parallel outputs were also not bit-identical to the serial ones (different thread counts change floating-point summation order). Gate 5 therefore runs with one worker (`--n-jobs 1`), which is the reference configuration.

**4.5 Projected Gate 5 runtime.** Scaling the 4.2 projection by the measured Amendment 2 ratio (0.50) and the seed-diagnostic ratio (0.47): about **45 hours per run on one worker** (primary about 6 h, seed diagnostics about 9 h). This is approximate because the Random Forest share grows with fit size. The integrity run's real runtime will be recorded in the Gate 5 record. Integrity and full runs are separate computations: checkpoints are keyed on the mode and are never reused from the integrity run in the full run.

## 5. Next steps

Gate 5: commit the Gate 4 code and record, then run the CESAW integrity run from the clean committed tree. Only the manifest, counts, warnings and non-finite checks are inspected; after that comes the full run.
