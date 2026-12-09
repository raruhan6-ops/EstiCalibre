# Study 2 Gate 5: Integrity Run and Full Run — Results Record

**Date:** 2026-12-06
**Protocol:** `Study2_SiP_Protocol_v1.0.md` (locked; SHA-256 `590369d50491f0f8f6def480b7db4a5ca2f99a5505d4fbe6dccfb7e66b0afe8c`)
**Status:** **Gate 5 complete.** The integrity run passed, then the full run was executed once, as prespecified. No protocol amendment was made, and no analysis was added, removed or rerun after held-out results were seen.

> **Data attribution.** SiP Task Effort Estimation, 2019, Dr Stephen Cullum / Software in Partnership Limited. Licensed under CC BY-NC-ND 4.0. <https://github.com/Derek-Jones/SiP_dataset>; Jones & Cullum (2019), arXiv:1901.01621.
> This record contains aggregate results only. Per-task data and predictions are kept out of the repository, under the git-ignored `outputs/experiments/study2/`.

## 1. Runs and provenance

| | Integrity run | Full run |
|---|---|---|
| Run ID | `study2-sip-v1-integrity-20261206T134819779236Z` | `study2-sip-v1-full-20261206T143857594695Z` |
| Wall time (10 workers) | 44 min | 51 min |
| Outputs | manifest, sample flow, origin counts and membership, model selection, calibration ranks, warnings, integrity checks only | all §14 outputs |
| Integrity checks | 41 analysis runs, all passed | 41 analysis runs, all passed |
| Warnings | 0 | 0 |

Both runs share one fingerprint. The full run checked it against the integrity run before fitting anything.

| Fingerprint field | Value |
|---|---|
| Code commit | `86180a98b9ecd8380ecb0a9422606ddea2abdf81` (tree clean; `--require-clean-tree`) |
| Config | `configs/study2/sip_v1.yaml`, SHA-256 `31d57fd6…4f1360` |
| `Sip-task-info.csv` | SHA-256 `28621aa8…de961a4a` (SiP commit `fed32c65`) |
| `est-act-dates.csv` | SHA-256 `4d5a5ea6…ead1e9` |
| Components | all 10 (primary, strict_timing, seen_projects, project_grouped, raw_hours, extended_predictors, fixed_learner, training_size, importance, seed_diagnostics) |
| Seeds | model 20261206; bootstrap 20261206 |
| Environment | Python 3.13.7, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1, joblib 1.6.0 |

## 2. Integrity run findings (before any held-out result)

- The sample flow matches protocol §2.1 exactly: 10,266 tasks → 8,175 (status) → 8,067 (`StartedOn` present) → 8,023 (`EstimateOn` ≤ `StartedOn`). 1,384 tasks had more than one developer row; every one collapsed consistently.
- Primary fold sizes match protocol §4. Pooled test set: 1,808 tasks.

| Test year | Fit | Calibration | Test | Test tasks in unseen projects | Test tasks with strict timing |
|---|---|---|---|---|---|
| 2010 | 5,919 | 292 | 419 | 139 | 8 |
| 2011 | 6,214 | 410 | 424 | 114 | 9 |
| 2012 | 6,630 | 418 | 321 | 163 | 5 |
| 2013 | 7,057 | 312 | 361 | 48 | 3 |
| 2014 | 7,379 | 352 | 283 | 26 | 0 |

Three design limits were recorded at this point, before the full run:

1. **Strict-timing sensitivity:** only 25 test tasks, with none in 2014.
2. **Unseen projects:** 27% of all test tasks are in projects absent from the fit set, and 51% in 2012.
3. **Project-grouped split:** one project holds about 3,688 tasks (46% of the population), so one of the five folds is that project alone. Fold sizes are uneven: the fit set ranges from 2,541 to 6,347 tasks.

## 3. Primary result (protocol §8)

| Condition | MAE (h) | RMSE (h) | MdAE (h) | Mean abs. log error |
|---|---|---|---|---|
| A — raw estimate | 4.616 | 21.235 | **0.500** | **0.422** |
| A\* — bias-corrected estimate | **4.190** | **13.337** | 0.555 | 0.451 |
| B — ML without estimate | 6.227 | 17.987 | 1.487 | 0.925 |
| C — ML with estimate | 4.237 | 13.503 | 0.568 | 0.457 |

**Primary statistic:** d̄ = mean(AE_A\* − AE_C) = **−0.047 h**. The 95% year-stratified percentile bootstrap interval (10,000 resamples) is **[−0.264, +0.178]**, with n = 1,808 across 5 strata.

**Decision (§8 rule): no demonstrated difference.** The interval includes 0. C was not shown to be more accurate than the bias-corrected developer estimate. The interval excludes a mean gain for C larger than 0.18 h, which is about 4% of A\*'s MAE.

Supporting information:
- Wilcoxon signed-rank test (descriptive): p = 0.070.
- Cluster bootstrap over 49 (project × year) clusters: [−0.270, +0.185], the same conclusion.
- The strict-timing robustness check is reported in §6.

## 4. Key secondary endpoints (Holm over two contrasts)

| Contrast | Estimate | 95% CI | Bootstrap p | Holm-adjusted p |
|---|---|---|---|---|
| (a) AE_A − AE_C (h) | +0.378 | [−0.253, +1.223] | 0.310 | 0.354 |
| (b) Abs. log error, A\* − C | −0.0058 | [−0.0144, +0.0026] | 0.177 | 0.354 |

Neither contrast shows a demonstrated difference. For (a), the Wilcoxon test is strongly significant (p ≈ 4 × 10⁻¹⁷), but it is descriptive only and points the other way from the mean. On a typical task the raw estimate A is closer: its MdAE and log error are both lower than C's. C's small mean advantage comes from shrinking A's largest misses; in 2012, for example, A's RMSE is 41.7 h against 17.1 h for C.

## 5. Descriptive results

### 5.1 B versus the estimate

| Contrast (positive favours B) | Estimate (h) | 95% CI |
|---|---|---|
| AE_A − AE_B | −1.611 | [−2.339, −0.771] |
| AE_A\* − AE_B | −2.036 | [−2.433, −1.655] |

Without the developer's estimate, the ML models are clearly worse than the estimate.

### 5.2 Per-year MAE (h)

| Year | A | A\* | B | C |
|---|---|---|---|---|
| 2010 | 5.570 | 5.419 | 8.072 | 5.881 |
| 2011 | 2.816 | 2.905 | 5.282 | 2.980 |
| 2012 | 7.638 | 6.160 | 7.558 | 5.604 |
| 2013 | 4.344 | 3.900 | 5.780 | 3.845 |
| 2014 | 2.820 | 2.434 | 3.969 | 2.640 |

A\* has a lower MAE than C in 2010, 2011 and 2014; C is lower in 2012 and 2013.

### 5.3 Prediction intervals (pooled)

| Condition | Method | 80%: PICP | 80%: MPIW (h) | 80%: Interval score | 90%: PICP | 90%: MPIW (h) | 90%: Interval score |
|---|---|---|---|---|---|---|---|
| A | split conformal (log) | 0.811 | 13.68 | 26.94 | 0.912 | 26.07 | 38.67 |
| A\* | split conformal (log) | 0.805 | 10.35 | 23.17 | 0.908 | 17.99 | 31.59 |
| A\* | CQR (log) | 0.804 | 15.46 | 23.94 | 0.909 | 23.55 | 32.55 |
| A\* | quantile regression | 0.830 | 16.55 | 24.13 | 0.919 | 25.59 | 33.06 |
| B | split conformal (log) | 0.791 | 11.96 | 43.11 | 0.905 | 21.72 | 65.60 |
| B | CQR (log) | 0.785 | 11.41 | 41.85 | 0.912 | 22.43 | 62.76 |
| B | quantile regression | 0.804 | 12.36 | 41.32 | 0.879 | 21.28 | 63.68 |
| C | split conformal (log) | 0.809 | **9.50** | 24.68 | 0.911 | **15.80** | 32.24 |
| C | CQR (log) | 0.817 | 13.06 | 21.58 | 0.907 | 18.48 | 27.53 |
| C | quantile regression | 0.772 | 12.55 | **21.44** | 0.887 | 17.62 | **27.11** |

- Split conformal and CQR reach their nominal level when pooled; uncorrected quantile regression drifts (C at 80%: 0.772).
- C's split-conformal intervals are the narrowest at both levels, and C's quantile-based intervals have the best interval score.

Per-year coverage of split conformal varies with time, which signals drift across years. In 2012 every condition under-covers: 0.70–0.75 at the 80% level and 0.81–0.89 at the 90% level. In 2014 every condition over-covers: 0.87–0.89 at the 80% level. As protocol §6 states, coverage is marginal and assumes exchangeability between years.

### 5.4 Diagnostics (§12)

- All predictions are finite and positive.
- No A\*, B or C prediction falls outside [0.5 × min, 2 × max] of its fit-set target range. One raw estimate (Condition A, 910 h) does, but A is the recorded estimate, not a model.
- B's predictions are compressed: the maximum is 10.1 h, while the largest actual is 221 h.

## 6. Sensitivity analyses (§10; descriptive)

Primary statistic d̄ = AE_A\* − AE_C (h); positive favours C.

| # | Analysis | n | d̄ | 95% CI | Pooled MAE A\* / C |
|---|---|---|---|---|---|
| 1 | Strict timing (estimate before start) | 25 | −1.994 | [−3.879, −0.336] | 13.51 / 15.51 |
| 2 | Project-grouped 5-fold split | 8,023 | +0.051 | [−0.013, +0.112] | 3.88 / 3.83 |
| 3 | Raw-hours models | 1,808 | +0.742 | [+0.461, +1.054] | 5.22 / 4.48 |
| 4 | Extended predictors (+ Priority, ProjectBreakdownCode) | 1,808 | −0.068 | [−0.287, +0.154] | 4.19 / 4.26 |
| 5 | Seen projects only | 1,318 | +0.010 | [−0.206, +0.269] | 3.21 / 3.20 |
| 6 | Fixed learner (gradient boosting, no tuning) | 1,808 | −0.004 | [−0.191, +0.195] | 4.19 / 4.19 |

**Interpretation.**
- Sensitivities 2, 4, 5 and 6 agree with the primary result. Adding predictors, restricting to seen projects, and removing tuning do not change the conclusion.
- Sensitivity 3 favours C, but the reason is a weak reference: a straight-line A\* fitted in hours does poorly, with MAE rising from 4.19 to 5.22 h. C fitted in hours (4.48 h) is still worse than C on the log scale (4.24 h). This sensitivity shows that log-scale calibration matters; it does not show that C is better.
- Sensitivity 1 has 25 tasks across four years, too few to weigh in either direction (see §2).

## 7. Training-data availability (§9; descriptive)

Pooled MAE (h): mean over 10 subsample seeds, with the range in brackets. Calibration and test sets are unchanged.

| Fit fraction | A\* | B | C |
|---|---|---|---|
| 100% (primary) | 4.19 | 6.23 | 4.24 |
| 75% | 4.19 [4.18, 4.22] | 6.25 [6.22, 6.33] | 4.28 [4.20, 4.33] |
| 50% | 4.19 [4.16, 4.21] | 6.22 [6.19, 6.27] | 4.28 [4.15, 4.41] |
| 25% | 4.20 [4.16, 4.26] | 6.24 [6.19, 6.28] | 4.39 [4.26, 4.56] |

A\* uses two parameters and needs very little history. C loses about 0.15 h of MAE at 25% of the fit data, and its results vary more across seeds.

## 8. Explainability (§11; descriptive, not causal)

Permutation importance is the increase in test MAE (h) when one input is shuffled, using 20 shuffles per input, averaged over the 5 test years.

| Condition C | Importance (h) | | Condition B | Importance (h) |
|---|---|---|---|---|
| log HoursEstimate | 4.340 | | SubCategory | 0.270 |
| SubCategory | 0.109 | | AssignedToID | 0.228 |
| RaisedByID | 0.044 | | RaisedByID | 0.153 |
| AssignedToID | 0.036 | | ProjectCode | 0.024 |
| ProjectCode | 0.007 | | Category | 0.021 |
| Category | 0.006 | | | |

- **Rank stability across years:** in C, the estimate ranks first in all 5 years and SubCategory second in all 5. In B, SubCategory, AssignedToID and RaisedByID are the top 3 in all 5 years.
- Nearly all of C's predictive information comes from the developer's estimate.

## 9. Seed diagnostics (§5.1)

Refitting the primary analysis with model seeds 1–5, with selection repeated each time:

| Seed | d̄ (h) | 95% CI | Decision |
|---|---|---|---|
| 1 | −0.091 | [−0.302, +0.120] | no demonstrated difference |
| 2 | −0.091 | [−0.303, +0.118] | no demonstrated difference |
| 3 | −0.089 | [−0.298, +0.119] | no demonstrated difference |
| 4 | −0.097 | [−0.311, +0.115] | no demonstrated difference |
| 5 | −0.092 | [−0.303, +0.119] | no demonstrated difference |

The decision does not depend on the seed. The primary seed (20261206) gives d̄ = −0.047, slightly more favourable to C than the diagnostic seeds.

## 10. Conclusion within the claim boundary

At SiP (one UK company; tasks estimated 2004–2014, test years 2010–2014; each prediction made no later than the task's start date):

1. **Primary question:** a model that adds task metadata to the developer's estimate (C) was **not demonstrated to be more accurate** than the developer's estimate after a simple log-scale bias correction (A\*). The 95% interval for the mean gain is [−0.26, +0.18] h per task.
2. **The developer's estimate is the dominant information.** Models without it (B) are about 2 h per task worse, and in C the estimate accounts for almost all permutation importance.
3. **A\* and C mainly improve the mean, not the typical task.** On median and log-scale error, the raw estimate is best; bias correction helps by shrinking large misses.
4. **Intervals:** split-conformal intervals reach nominal coverage when pooled, but not within every year. C gives the narrowest calibrated intervals; this is descriptive only.

These results do not generalise to other organisations, to project-level estimation, or to settings where no developer estimate exists.

## 11. Limitations

- **Single organisation.** The claim boundary in §1 of the protocol applies.
- **Strict-timing subset:** only 25 test tasks, so whether timing affects the result is unresolved. Most estimates are recorded on the same day as the task starts.
- **Unseen projects** make up a large share of some test years. Sensitivity 5 suggests this does not drive the primary result.
- **Unbalanced project-grouped folds.** One project dominates the data (§2).
- **Year-to-year drift:** per-year interval coverage ranges from 0.70 to 0.89 at the nominal 80% level.
- **Unrecorded variation:** the categorical fields used are coarse, and the free-text Summary was excluded by design.
