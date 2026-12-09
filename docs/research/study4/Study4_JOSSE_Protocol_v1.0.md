# Study 4 Analysis Protocol: JOSSE issue-level estimation with verified estimate timing (v1.0, LOCKED)

**Status:** **LOCKED** by the researcher on 2026-12-09, as drafted, with no changes. The hash and commit are recorded in `Study4_JOSSE_Protocol_v1.0_lock_record.md`. From here on, any change requires a dated amendment and new run IDs (§13). No estimate-versus-actual statistic has been computed on JOSSE by this project. Everything below was fixed using counts, dates, completeness, structure and timing checks only.
**Prepared:** 2026-12-09
**Governing decisions:**
- `gate0_study_brief_and_prediction_contract.md` §9 (S4-D0 to S4-D9);
- `gate1_josse_access_and_profile.md` §4 and §7–8 (S4-D13);
- `gate2_josse_field_and_timing_audit.md` §7 and §9 (S4-D10 to S4-D12, S4-D14, S4-D15).

**Relationship to Studies 2 and 3:** a replication of `docs/research/study3/Study3_CESAW_Protocol_v1.0.md` (with its Amendments 1–2), extended by two calibration conditions and verified estimate timing. Every departure from Study 3 is listed in §15 with its reason.
**Separation:** independent of frozen EstiCalibre v0.5 and of Studies 2 and 3. No earlier file, run or result is changed. Results are never pooled with other studies.

## 1. Question and claim

**Primary question:** on issues whose estimate is verified to precede any logged work, does a model that combines the recorded estimate with other information available at that moment (Condition C) predict logged effort more accurately than the estimate after a simple bias correction (Condition A\*)?

**Claim boundary:**
- **Setting:** open-source Jira issues from Apache and from the JBoss projects still publicly available. Estimates were set 2004–2019; test issues have estimates set 2008–2019.
- **What the estimate is:** Jira's Original Estimate as it stood when first set. Its change history shows it was set before the first work and never changed after work began (timing Class A).
- **Who estimated:** not recorded. The estimate is a *recorded* estimate, not a known expert's.
- **Not generalised** to issues without an estimate, to Spring, to archived JBoss projects, or to other trackers.

> Using only information recorded in the issue tracker when an issue's effort estimate was entered, and verified from its change history to precede any logged work, we predict each held-out issue's logged effort, give a prediction interval, and compare both with that estimate. Data: open-source Jira issues from Apache and from the JBoss projects still publicly available, 2008–2019.

**Prior knowledge (Gate 0, §7).** A published analysis of all 4,294 JOSSE issues (Liu & Liu 2026, preprint) found local calibration more accurate than the raw estimate and than same-input regression. Population S1 (§2.2) is therefore a replication with a known direction. The confirmatory value of Study 4 lies in the timing-verified primary population, in hypotheses H-median and H-gate, and in the interval analysis.

## 2. Data

| Item | Specification |
|---|---|
| Source | Alhamed, M., & Storer, T. (2022). *JOSSE* v1.0. Zenodo, doi 10.5281/zenodo.7022735. Licence CC BY 4.0 (record); the package also carries an MIT licence file |
| Files read | The 24 raw Jira CSV exports in `dataset_replication/raw_data/`. The packaged SQLite file is not used: it has no dates or structural fields |
| Archive hash | SHA-256 `d6cf0c893055c875c0f3fe2a685ba6d2e858e02e5fd2b7e3c151b980966ed264`. The pipeline verifies the archive hash and the per-file hashes in `data/raw/josse/MANIFEST.json` |
| Change histories | Retrieved 2026-12-09 from the public Apache and Red Hat Jira APIs (S4-D13, S4-D15). Files and SHA-256 hashes: `changelogs.jsonl` `895fb3fe…8711`; `field_values.jsonl` `b3943bc7…2255`. Derived files: `timing.csv` and `cutoff_values.csv`. All of these are verified before running. Events after each issue's export time are ignored |
| Reading | CSV as UTF-8 with NUL bytes removed. Repeated columns (Log Work, Component/s) are kept by position. Dates are parsed as `%d/%b/%y %I:%M %p` in the export file's UTC offset |
| Unit | One Jira issue, identified by `Issue key` (unique) |
| Handling | Raw and derived data stay in git-ignored `data/raw/josse/`. Only code, configuration, protocol and aggregate results are published. No per-issue rows, text or names (S4-D8) |

### 2.1 Eligible issues (counts verified at Gates 1–2)

| Step | Rule | Issues |
|---|---|---|
| 0 | Issues in the raw CSVs | 21,645 |
| 1 | Original Estimate > 0 and Time Spent > 0 | **4,294** (Apache 1,164; JBoss 2,123; Spring 1,007), 217 projects |

All 4,294 are resolved or closed. Two have no parseable Resolved date. They can be test issues but never enter fit or calibration sets.

### 2.2 Timing classes and test populations (S4-D5, S4-D11)

| Code | Population | Rule | Issues (all years) | Test issues 2008–2019 |
|---|---|---|---|---|
| **P (primary)** | Timing-verified | Class A in `timing.csv`: complete history; estimate set before the first work; no change at or after the first work | 1,775 | **1,358** |
| S1 | All estimated issues | Every eligible issue | 4,294 | Counted by the pipeline at the integrity run |
| S2 | Retrievable histories | Eligible issues with a complete change history: Class A (1,775), Class C (54), and 14 issues that have a history but no work time | 1,843 | Counted at the integrity run |

**First work** is the earliest of the CSV work-log start dates and the change-history work-log or time-spent event times.

**Order time:** the cutoff (estimate-set time) where it is known; otherwise the creation time.

**S1 and S2.** S1 replicates the Liu & Liu population. Comparing P with S2 isolates the effect of timing verification; comparing S2 with S1 isolates the effect of project loss.

## 3. Variables

Each issue has **one** feature vector and baseline, used whether it is in a training set or a test set:
- **Class A issues:** values at the cutoff, from the change history (S4-D14, S4-D15).
- **All other issues:** the exported values, because nothing better is known.

| Role | Fields |
|---|---|
| Target | Time Spent / 3600 (hours) |
| Planning baseline | Original Estimate at the cutoff / 3600 (hours) for Class A; exported Original Estimate for others |
| Primary predictors for B and C | family (Apache, JBoss, Spring); project key; issue type; priority (categorical); component count; sub-task flag (Parent id present) |
| Additional input for C, A\* and A_med | log estimate hours |
| Ordering and eligibility only | Order time, Resolved |
| Excluded | Everything else: labels, versions, sprint, due date, status, resolution, votes, watchers, comment and work-log counts, story points, all text, and all person fields |

**Rare levels.** Issue type and priority levels with fewer than 10 issues in the fit set fall into the encoder's infrequent level.

## 4. Evaluation design: annual rolling origin (S4-D10)

Test years Y run from 2008 to 2019, giving 12 origins. The origin is 00:00 UTC on 1 January of Y.

- **Training pool:** all 4,294 eligible issues with Resolved earlier than the origin. Their logged effort was known by then.
- **Calibration set:** the 300 training-pool issues with the latest order time. Ties are broken by issue key.
- **Fit set:** the rest of the training pool.
- **Test set (P):** Class A issues whose cutoff falls in Y. For S1 and S2, the issues of that population whose order time falls in Y.
- Models are refitted at each origin. Calibration issues never enter model fitting. Test issues never enter fitting, tuning or calibration at their own origin.

**P test sizes (counts only):**

| 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 250 | 122 | 42 | 43 | 56 | 146 | 82 | 64 | 69 | 60 | 342 | 82 | 1,358 |

The training pool grows from about 730 issues (2008) to about 4,180 (2019). The pipeline records the exact sizes per origin. In 2008, 2011, 2014 and 2017 most test issues come from projects unseen in training. Unseen levels map to the encoder's infrequent or all-zero level and never cause a failure.

## 5. Conditions and point models

All conditions are scored on the identical test issues, in identical order.

| Condition | Inputs | Model (fitted on the fit set) |
|---|---|---|
| A | Estimate | The estimate itself. No fitting |
| A\* | Estimate | OLS of log actual on log estimate; prediction exp(a + b·log e) |
| **A_med** | Estimate | Median (0.5-quantile) linear regression of log actual on log estimate; prediction exp(a + b·log e). `QuantileRegressor(quantile=0.5, alpha=0, solver="highs")` |
| **A_gate** | Estimate | Chooses A, A\* or A_med per origin. Inner validation: the §5.1 expanding-window 3-fold split of the fit set, with A\* and A_med refitted on each training part. Choose the rule with the lowest mean validation MAE (hours) across folds; ties go to the simpler rule in the order A, A\*, A_med. The chosen rule, fitted on the whole fit set, makes the predictions. The choice is recorded |
| B | Primary predictors (§3) | Selected model (§5.1) |
| C | Primary predictors + log estimate | Selected model (§5.1) |

**Target scale.** A\*, A_med, B and C are fitted to log hours and back-transformed with exp, without smearing.

### 5.1 Model selection for B and C (inside each fit set only)

- **Candidates:** the Study 3 set after its Amendments 1–2, except that the full Study 2 Random Forest grid is restored:
  - Ridge, with `alpha` in {0.1, 1, 10, 100};
  - Random Forest, 300 trees, with `max_depth` in {6, 12, None} and `min_samples_leaf` in {5, 20};
  - histogram gradient boosting (`HistGradientBoostingRegressor`), with `max_iter` in {200, 500}, `learning_rate` in {0.03, 0.1} and `max_depth` in {2, 3}. Other settings: `min_samples_leaf=1`, `max_leaf_nodes=None`, `early_stopping=False`.
- **Validation:** an expanding-window time-series split of the fit set ordered by order time, with 3 folds. The score is back-transformed MAE in hours.
- **Selection:** the best (model, hyperparameter) pair per origin and condition is refitted on the whole fit set. The choice is recorded.
- **Encoding:** one-hot encoding with `handle_unknown="infrequent_if_exist"` and `min_frequency=10`. Numeric inputs are scaled for Ridge only. Fitted inside each fold.
- **Seed:** 20261209.

## 6. Prediction intervals

Nominal levels are 80% and 90%. The conformal rank is k = ceil((m+1)(1−α)), with m = 300.

| Method | Applies to | Definition |
|---|---|---|
| Split conformal, log scale (primary interval method) | A, A\*, A_med, A_gate, B, C | s = abs(log y − log ŷ); q = k-th smallest calibration score; interval [ŷ·e^(−q), ŷ·e^(q)] |
| CQR, log scale | A\*, B, C | As in Study 3. A\*: linear quantile regression on log estimate. B and C: histogram gradient boosting with quantile loss (`max_iter=300`, `learning_rate=0.05`, `max_depth=3`, `min_samples_leaf=20`), not tuned. Standard correction; crossings reordered and counted |
| Uncorrected quantile regression | A\*, B, C | Descriptive |

Coverage is marginal under exchangeability, which a time-ordered split does not guarantee. Per-year coverage is the drift diagnostic.

## 7. Endpoints

For test issue i, AE_X,i = |y_i − ŷ_X,i| in hours. All endpoints are on population P unless stated.

| Role | Endpoint |
|---|---|
| **Primary** | d̄ = mean_i(AE_A\*,i − AE_C,i) over the 1,358 P test issues. Positive values favour C |
| Key secondary (Holm over the four) | (a) AE_A − AE_C; (b) the A\*-minus-C difference in absolute log error; (c) **H-median:** AE_A\* − AE_A_med; (d) **H-gate:** AE_A − AE_A_gate. Positive values favour the second-named condition in each |
| **Intervals (prespecified, descriptive)** | PICP, MPIW, NMIW (median fit-set actual as denominator) and interval score, by condition, method and level, pooled and per year. **Conditional coverage by estimate bin** (≤1, 1–2, 2–4, 4–8, 8–16, >16 h) for split conformal and CQR, which is where Studies 2 and 3 disagreed |
| Secondary (descriptive) | MAE, RMSE, MdAE and mean absolute log error per condition; B versus A and A\*; per-year and per-family results (cells ≥ 30 issues); A_gate's choices per origin |
| Populations S1 and S2 | The primary and key secondary contrasts with cluster-bootstrap intervals, descriptive; RQ7 compares P, S2 and S1 |

**Caveat required in every report.** The estimator's identity is unknown. P is a non-random subset of JOSSE: it lacks Spring and the archived JBoss projects.

## 8. Inference

**Primary test** (one hypothesis; no multiplicity adjustment):
- **Statistic:** d̄.
- **Confidence interval (primary): cluster bootstrap.**
  - Two-sided 95% percentile interval from 10,000 resamples.
  - Clusters are (project × test year) cells, 219 in P. They are resampled with replacement within each test year.
  - Seed 20261209.
- **Decision rule:**
  - C is more accurate than A\* if the lower bound is above 0.
  - C is less accurate if the upper bound is below 0.
  - Otherwise there is no demonstrated difference.
- **Also reported:** the row-level bootstrap stratified by test year, and a two-sided Wilcoxon signed-rank test (descriptive).

**Key secondary endpoints:** intervals from the same cluster bootstrap. Holm-adjusted bootstrap p-values over the four contrasts, computed as in Study 3. They are interpreted only after the primary result.

**Everything else** is descriptive.

## 9. Training-data availability (RQ, descriptive)

At all 12 origins:
- calibration and test sets stay fixed;
- fit sets are random subsets at 75%, 50% and 25%, with 5 seeds (101–105);
- model selection is rerun in each subset.

All conditions and interval methods are reported, with no inferential claims.

## 10. Sensitivity analyses (prespecified, each labelled)

1. **Completed work only:** exclude issues with a non-completion resolution (Won't Fix, Cannot Reproduce, Out of Date, Rejected, Won't Do, Duplicate, Incomplete, Invalid, Not a Problem, Abandoned, Obsolete, Deferred, Later, Workaround) from training and test.
2. **No sub-tasks:** exclude issues with a parent from training and test.
3. **Not logged at creation:** exclude from the test set the P issues whose first work is within 1 hour of creation (14.6% of Class A). Training unchanged.
4. **Class A training only:** the training pool is restricted to Class A issues, with the calibration set as the most recent 30% of the pool (at least 30 issues).
5. **Exported values:** P test issues use the exported estimate and predictors instead of the values at the cutoff. Shows the size of the leakage that S4-D14 and S4-D15 avoid.
6. **Raw-hours models:** A\*, B and C fitted on raw hours, with predictions clipped at 0.01 h. Split conformal uses absolute residuals in hours.
7. **Seen projects only:** P test issues whose project appears in the fit set.
8. **Fixed learner:** B and C with histogram gradient boosting fixed at the §6 CQR settings.
9. **Project-grouped design:** a 5-fold grouped split by project over the Class A issues. Fit, calibration and test take about 60%, 20% and 20% of projects; seed 20261209; time ignored. This is comparable with Liu & Liu's held-out-project result.
10. **Apache only:** P restricted to Apache test issues (JBoss P is dominated by one project in 2018).

## 11. Explainability (descriptive)

Permutation importance for the selected B and C models at all 12 origins: 20 shuffles, measured as the increase in MAE on the test set. Rank stability is reported. This is not causal, and the results never change the models.

## 12. Diagnostics and failure rules

These are as in Study 3:
- prediction and actual ranges per condition;
- counts of predictions outside [0.5 × min, 2 × max] of the fit-set target;
- a non-finite prediction or interval is a pipeline failure: stop, fix, and record an amendment before any held-out metric is viewed;
- warnings recorded by stage and model.

**Seed diagnostics:** the full primary design is rerun with seeds 1–5, and the per-seed primary contrast is reported.

## 13. Result-access rule

1. Implement the pipeline and pass a synthetic test suite (Gate 4) before any JOSSE model run.
2. The first JOSSE run is an integrity run. Only the manifest, counts, warnings and non-finite checks may be viewed; no metric tables.
3. Held-out metrics are opened only after the run-completeness audit passes.
4. Any change after step 2 needs a dated amendment and a new run ID.

## 14. Reproducibility and outputs

- Configuration in `configs/study4/josse_v1.yaml`. Run IDs `study4-josse-v1-<UTC timestamp>`. Outputs under git-ignored `outputs/experiments/study4/`.
- The manifest records: data and derived-file hashes; code commit and dirty-tree flag; package versions; seeds; origin dates and issue keys per set; selected models and parameters; A_gate choices; inner-validation scores; calibration rank and threshold per method and level; warnings; output-file hashes.
- Per-issue predictions stay local.
- **Attribution in every report:** Alhamed, M., & Storer, T. (2022). *JOSSE: A Software Development Effort Dataset Annotated with Expert Estimates* (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7022735 (CC BY 4.0). Change histories from the public Apache Software Foundation and Red Hat Jira instances, retrieved 2026-12-09.

## 15. Departures from the Study 3 protocol

| Item | Study 3 | Study 4 | Reason |
|---|---|---|---|
| Estimate timing | Recorded plan, possibly revised (Class B/C) | Verified per issue from change histories (Class A) | Purpose of Study 4 (Gate 0) |
| Predictor values | As recorded | Values at the cutoff for Class A | Gate 2, §3 and §9: 18% of Class A had changed values |
| Unit | Person-task row | Jira issue | Data structure |
| Origins | Quarterly, 22 | Annual, 12 | Only 1,775 Class A issues over 16 years |
| Training pool | Same population as the test | All estimated issues, while test = Class A | Class A-only calibration sets would be 16–49 in some years (Gate 2, §5). Sensitivity 4 trains on Class A only |
| Calibration set | Previous quarter | The 300 most recent completed issues | Previous-year sets would be 45–68 in 2016–2018 |
| Conditions | A, A\*, B, C | Adds A_med and A_gate | Study 3 Gate 6 hypotheses, prespecified here (S4-D6) |
| Key secondaries | Two | Four, Holm | Adds H-median and H-gate |
| Populations | One | P, plus S1 and S2 | Separate timing verification from project loss (S4-D11) |
| Random Forest grid | Reduced (Amendment 2) | Full Study 2 grid | Small data; the Amendment 2 runtime reason does not apply |
| Seeds, importance | Seeds 1–3; Q1 origins; 10 shuffles | Seeds 1–5; all origins; 20 shuffles | Small data (Study 2 settings) |
| Sensitivities | Nine | Ten, as §10 | Gates 1–2 |

## 16. Lock record

| Item | Value |
|---|---|
| Locked by | The researcher (sole approver, personal project) |
| Lock date | 2026-12-09 |
| Protocol SHA-256 at lock | Recorded in `Study4_JOSSE_Protocol_v1.0_lock_record.md` |
| Code commit at lock | `6f6992c` (data, timing and audit scripts only; no Study 4 pipeline code existed at lock) |
| Pre-lock data exposure | Counts, dates, completeness, structure and timing checks of JOSSE only (Gates 1–2). The only computation involving the target was actual against actual: work-log sum against Time Spent. No estimate-versus-actual metric was computed. Published JOSSE results by Liu & Liu (2026) are known (Gate 0, §7) |
