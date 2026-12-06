# Study 2 Analysis Protocol: SiP task-level estimation (v1.0, LOCKED)

**Status:** LOCKED by the researcher on 2026-12-06, as drafted, with no changes. The hash and commit are recorded in `Study2_SiP_Protocol_v1.0_lock_record.md`. Any change from here on requires a dated amendment and new run IDs (§13). No estimate-versus-actual metric had been computed on SiP at lock; everything below was fixed using counts, dates and completeness only.
**Prepared:** 2026-12-06
**Governing decisions:** `gate0_study_brief_and_prediction_contract.md` §8 and §8A (D0–D15)
**Data record:** `gate1_release_access_register.md` §3.3; field roles in `gate2_sip_field_audit_register.csv`
**Separation:** independent of the frozen EstiCalibre v0.5 protocol. No v0.5 file, panel, run or result is changed.

## 1. Question and claim

**Primary question:** when a task is estimated, does a model that combines the developer's recorded estimate with other information recorded at that time (Condition C) predict actual task effort more accurately than the developer's estimate after a simple bias correction (Condition A\*)?

**Claim boundary:** one UK software company (Software in Partnership Ltd), tasks estimated 2004–2014. The prediction is made no later than the task's start date, at day precision. The result is not generalised to other organisations or to project-level estimation.

## 2. Data

| Item | Specification |
|---|---|
| Source | SiP dataset, github.com/Derek-Jones/SiP_dataset at commit `fed32c65e974bdcabd417c695508fed05f93c215` |
| Files and hashes | As listed in the Gate 1 register §3.3. The pipeline must verify the SHA-256 of both CSVs before running |
| Reading | `Sip-task-info.csv` with encoding cp1252; `est-act-dates.csv` as ASCII; dates in format `%d-%b-%y` |
| Unit | One task (`TaskNumber`). Per-developer rows are collapsed to one record per task; task-level fields are identical across those rows (verified) |
| Licence | CC BY-NC-ND 4.0. Raw and processed data stay in git-ignored folders. Only code and aggregate results are published. The required attribution goes in every output report |

### 2.1 Population (sample flow, verified 2026-12-06)

| Step | Rule | Tasks |
|---|---|---|
| 0 | Rows in task file | 12,299 rows |
| 1 | One record per task | 10,266 |
| 2 | `StatusCode` in {COMPLETED, FINISHED, RELEASED} (D15) | 8,175 |
| 3 | `StartedOn` present | 8,067 |
| 4 | `EstimateOn` ≤ `StartedOn` (D14 primary) | **8,023** |
| S | Strict-timing sensitivity subset: `EstimateOn` < `StartedOn` | 685 |

The primary population has 18 projects and 20 assignees. `CompletedOn` is present for every task in the population. No task has zero or negative estimated or actual hours.

## 3. Variables

| Role | Fields |
|---|---|
| Target | `HoursActual` (task total hours) |
| Planning baseline | `HoursEstimate` (hours) |
| Primary predictors for B and C | `ProjectCode`, `Category`, `SubCategory`, `RaisedByID`, `AssignedToID` |
| Additional input for C and A\* | `HoursEstimate` |
| Sensitivity-only predictors | `Priority`, `ProjectBreakdownCode` |
| Excluded | `TaskNumber`, `Summary` (free text, deferred), `AuthorisedByID`, `StatusCode` (filter only), `DeveloperID`, `DeveloperHoursActual`, `TaskPerformance`, `DeveloperPerformance`, `StartedOn` (filter only), `CompletedOn` (used only for the label-availability rule in §4), and any count of developers per task (only known once work is logged) |

Calendar features derived from `EstimateOn` are **not** used as predictors. Under a chronological design they would force extrapolation in time.

## 4. Evaluation design: rolling-origin annual evaluation (D13)

Each test year Y is in {2010, 2011, 2012, 2013, 2014}. Its prediction origin is 1 January of Y.

- **Fit set:** tasks with `EstimateOn` before 1 Jan (Y−1) **and** `CompletedOn` before 1 Jan Y, so their actual hours were known at the origin.
- **Calibration set:** tasks with `EstimateOn` in year Y−1 **and** `CompletedOn` before 1 Jan Y.
- **Test set:** tasks with `EstimateOn` in year Y. Every test task is predicted with that year's fitted models.
- Models are refitted at each origin. Calibration tasks never enter model fitting; test tasks never enter fitting, tuning or calibration.

Realised sizes (counts only):

| Test year | Fit | Calibration | Test | Test tasks whose project is unseen in fit |
|---|---|---|---|---|
| 2010 | 5,919 | 292 | 419 | 139 |
| 2011 | 6,214 | 410 | 424 | 114 |
| 2012 | 6,630 | 418 | 321 | 163 |
| 2013 | 7,057 | 312 | 361 | 48 |
| 2014 | 7,379 | 352 | 283 | 26 |
| **Pooled test** | | | **1,808** | 490 |

**Unseen categories:** test tasks may belong to projects, subcategories or people absent from the fit set. Encoders map these to an all-zero or "infrequent" level and never fail. The count of test tasks with an unseen project is reported per origin. Results split by seen versus unseen project are descriptive only.

Years 2004–2009 are fit and calibration data only; they are never test years.

## 5. Conditions and point models

All conditions are scored on the identical 1,808 test tasks, in identical order.

| Condition | Inputs | Model |
|---|---|---|
| A | `HoursEstimate` | The estimate itself. No fitting |
| A\* | `HoursEstimate` | OLS of log(`HoursActual`) on log(`HoursEstimate`), fitted on the fit set; prediction = exp(intercept + slope × log estimate) |
| B | Primary predictors (§3) | Selected model (§5.1) |
| C | Primary predictors + log(`HoursEstimate`) | Selected model (§5.1) |

**Target scale:** A\*, B and C are fitted to log(`HoursActual`) and back-transformed with exp, with no smearing correction. Exponentiating a conditional mean on the log scale estimates the conditional median, which is the loss-minimiser for the primary MAE endpoint. Fitting on raw hours is a sensitivity analysis (§10).

### 5.1 Model selection for B and C (inside each fit set only)

- **Candidates:**
  - Ridge, with `alpha` in {0.1, 1, 10, 100};
  - Random Forest, 300 trees, with `max_depth` in {6, 12, None} and `min_samples_leaf` in {5, 20};
  - Gradient Boosting, with `n_estimators` in {200, 500}, `learning_rate` in {0.03, 0.1} and `max_depth` in {2, 3}.
- **Validation:** an expanding-window time-series split of the fit set ordered by `EstimateOn`, with 3 folds. The score is back-transformed MAE in hours.
- **Selection:** for each condition, the single best (model, hyperparameter) pair is refitted on the whole fit set. Selection is done separately at each origin, and the chosen pair is recorded.
- **Encoding:** one-hot encoding for categoricals, with `handle_unknown="infrequent_if_exist"` and `min_frequency=10`. Numeric inputs are scaled for Ridge only. All of this is fitted inside each fitting fold.
- **Randomness:** random seed 20261206 for all stochastic learners. A diagnostic rerun with seeds 1–5 reports seed variability only; it does not change the primary result.

## 6. Prediction intervals

Nominal levels are 80% and 90%. For calibration size m, the conformal rank is k = ceil((m+1)(1−α)). All calibration sizes (292 or more) support both levels.

| Method | Applies to | Definition |
|---|---|---|
| Split conformal, log scale (primary interval method) | A, A\*, B, C | Score s = abs(log y − log ŷ) on the calibration set; q = k-th smallest score; interval [ŷ·e^(−q), ŷ·e^(q)] |
| CQR, log scale | A\*, B, C | Lower and upper quantile models at α/2 and 1−α/2, fitted on log hours. A\*: linear quantile regression on log estimate. B and C: Gradient Boosting with quantile loss, fixed at `n_estimators=300`, `learning_rate=0.05`, `max_depth=3`, `min_samples_leaf=20` (not tuned). Standard CQR correction from the calibration set. Crossing quantiles are reordered and counted |
| Uncorrected quantile regression | A\*, B, C | The same quantile models without the conformal correction; reported descriptively |

Coverage is a marginal claim under exchangeability. With the data split by time, exchangeability between calibration year and test year is an assumption, not a guarantee. Per-year coverage is the diagnostic for drift.

## 7. Endpoints

For test task i, AE_X,i = |y_i − ŷ_X,i| in hours.

| Role | Endpoint |
|---|---|
| **Primary** | Mean paired difference d̄ = mean_i(AE_A\*,i − AE_C,i) over the 1,808 pooled test tasks. Positive values favour C (v0.5 sign convention) |
| Key secondary (point) | (a) Mean paired difference AE_A − AE_C. (b) Mean paired difference in absolute log error, abs(log y − log ŷ), for A\* versus C |
| Secondary (descriptive) | MAE, RMSE, MdAE and mean absolute log error for each condition; B versus A and B versus A\*; per-year results |
| Intervals (descriptive) | PICP, MPIW, NMIW (denominator: median `HoursActual` of the fit set at each origin) and interval score at each level, by condition and method, pooled and per year |

## 8. Inference

**Primary test (one hypothesis; no multiplicity adjustment):**
- **Statistic:** d̄ (§7).
- **Confidence interval:** two-sided 95% percentile bootstrap with 10,000 resamples. Tasks are resampled with replacement within each test year, keeping year sizes fixed, using seed 20261206.
- **Decision rule:** C is concluded more accurate than A\* if the lower bound of the 95% interval is above 0. It is concluded less accurate if the upper bound is below 0. Otherwise there is no demonstrated difference.
- **Also reported:** the two-sided Wilcoxon signed-rank test on the d_i, as descriptive support.
- **Robustness:**
  - A cluster bootstrap that resamples (project × test-year) clusters. Projects are imbalanced, so this is reported as a robustness check, not as the primary interval.
  - The same primary statistic on the strict-timing subset (§10).

**Key secondary endpoints:** 95% bootstrap intervals with the same procedure. Holm adjustment over the two key secondary contrasts (C vs A, and C vs A\* on log error). They are interpreted only if the primary result is reported first.

**Everything else** is descriptive, with intervals but without hypothesis-test claims.

## 9. Training-data availability (RQ5, descriptive)

At each origin, the calibration and test sets stay fixed. Fit sets are drawn as random subsets of the label-known fit set at 75%, 50% and 25% (without replacement, 10 seeds each: 101–110). Model selection (§5.1) is rerun inside each subset. All conditions and interval methods are reported. No inferential claims are made.

## 10. Sensitivity analyses (prespecified, each labelled)

1. **Strict timing:** test tasks restricted to `EstimateOn` < `StartedOn` (fit and calibration rules unchanged).
2. **Project-grouped design:** 5-fold grouped split by `ProjectCode` (fit 60% / calibration 20% / test 20% of projects by task count, seed 20261206), ignoring time (D13 sensitivity).
3. **Raw-hours models:** A\*, B and C fitted on raw hours, with predictions clipped at 0.01 h. Split conformal uses absolute residuals in hours.
4. **Extended predictors:** add `Priority` and `ProjectBreakdownCode` to B and C.
5. **Seen projects only:** test tasks whose project appears in the fit set.
6. **Fixed learner:** C and B with Gradient Boosting fixed at the §6 CQR settings (no selection), to show sensitivity to the selection step.

## 11. Explainability (descriptive)

For the selected B and C models at each origin, report permutation importance on the test set (20 shuffles, increase in MAE) and its rank stability across origins. This is not causal. Importance results are never used to change models.

## 12. Diagnostics and failure rules

- Report the minimum, median, 95th percentile and maximum of predictions and actuals per condition, and count predictions outside [0.5 × min, 2 × max] of the fit-set target range.
- Predictions are not clipped (log models are positive), except in sensitivity 3.
- A non-finite prediction or interval is a pipeline failure: stop, fix, and record an amendment before any held-out metric is viewed.
- Record warnings by stage (fit, tuning, calibration, scoring) and by model.

## 13. Result-access rule

1. Implement the pipeline and pass the synthetic test suite (Gate 4) before any SiP model run.
2. The first SiP run is an integrity run. Only the manifest, counts, warnings and non-finite checks may be viewed; no metric tables.
3. Held-out metrics are opened only after the run-completeness audit passes.
4. Any change after step 2 needs a dated amendment and a new run ID.

## 14. Reproducibility and outputs

- Configuration in `configs/study2/sip_v1.yaml`. Run IDs `study2-sip-v1-<UTC timestamp>`. Outputs go under git-ignored `outputs/experiments/`.
- The manifest records:
  - the SiP commit and file hashes;
  - the code commit and dirty-tree flag;
  - package versions and seeds;
  - origin dates and task IDs per set;
  - the selected models and parameters;
  - inner-validation scores;
  - calibration size, rank and threshold per method and level;
  - warnings;
  - hashes of all output files.
- Per-task predictions and intervals are derived data: keep them locally; never commit or publish them.
- Every report carries this attribution: "SiP Task Effort Estimation, 2019, Dr Stephen Cullum / Software in Partnership Limited. Licensed under CC BY-NC-ND 4.0", with a link to the source repository and a citation of arXiv:1901.01621.

## 15. Lock record

| Item | Value |
|---|---|
| Locked by | The researcher (sole approver, personal project) |
| Lock date | 2026-12-06 |
| Protocol file SHA-256 at lock | Recorded in `Study2_SiP_Protocol_v1.0_lock_record.md`. It is kept outside this file so the hash can refer to the file's own final content |
| Code commit at lock | `65edbd5` (no pipeline code for Study 2 existed at lock) |
| Pre-lock data exposure | Counts, dates, completeness and category coverage of SiP only (Gate 1 §3.3; this protocol §2.1 and §4). No estimate-versus-actual metric computed |
