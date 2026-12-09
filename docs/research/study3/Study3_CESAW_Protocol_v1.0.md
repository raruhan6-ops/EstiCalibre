# Study 3 Analysis Protocol: CESAW task-level estimation (v1.0, LOCKED)

**Status:** LOCKED by the researcher on 2026-12-07, as drafted, with no changes. The hash and commit are recorded in `Study3_CESAW_Protocol_v1.0_lock_record.md`. Any change from here on requires a dated amendment and new run IDs (§13). No planned-versus-actual metric had been computed on CESAW at lock; everything below was fixed using counts, dates, completeness and structure checks only.
**Prepared:** 2026-12-07
**Governing decisions:**
- `gate0_study_brief_and_prediction_contract.md` §8 (S3-D0 to S3-D8);
- `gate1_cesaw_access_and_profile.md` §6 (S3-D9 to S3-D13);
- `gate2_cesaw_field_and_timing_audit.md` §6 (S3-D14).

**Relationship to Study 2:** a replication of `docs/research/study2/Study2_SiP_Protocol_v1.0.md`. Every departure from it is listed in §15 with its reason.
**Separation:** independent of frozen EstiCalibre v0.5 and of Study 2. No earlier file, run or result is changed.

## 1. Question and claim

**Primary question:** does a model that combines a task's recorded planned time with other information from the TSP plan (Condition C) predict logged task effort more accurately than the recorded planned time after a simple bias correction (Condition A\*)?

**Claim boundary:**
- **Setting:** four organisations using TSP and the Process Dashboard; tasks started 2008–2017, test tasks started 2012Q1–2017Q2.
- **What the planned time is:** the tool's last recorded value. It may include corrections made after work began (Gate 2, §1). Results are therefore about calibrating *recorded* plans, not strictly about estimates made before work.
- **Not generalised** to other organisations or to project-level estimation.

## 2. Data

| Item | Specification |
|---|---|
| Source | CESAW Project Data Fact sheets, KiltHub article 9922697 v1, doi 10.1184/R1/9922697.v1 |
| Files and hashes | As listed in `gate1_cesaw_access_and_profile.md` §1. The pipeline verifies the SHA-256 of `CESAW_task_fact.csv` and `CESAW_time_fact.csv` before running |
| Reading | `CESAW_task_fact.csv` with `\N` as missing. Dates parsed as `%m/%d/%Y %H:%M`, falling back to ISO 8601. Timestamps are treated as naive local times |
| Organisation | From `CESAW_time_fact.csv`: the organisation of each `project_key` (unique for every mapped project) |
| Unit (S3-D2, S3-D13) | One person-task row, identified by (`plan_item_key`, `person_key`), which is unique |
| Licence | CC BY 4.0. Raw data stay in git-ignored `data/raw/cesaw/`. By default only code and aggregate results are published (S3-D6) |

### 2.1 Population (S3-D10; counts verified 2026-12-07)

| Step | Rule | Rows |
|---|---|---|
| 0 | Rows in the task file | 61,817 |
| 1 | `task_plan_time_minutes` > 0 | 61,125 |
| 2 | Start and completion timestamps present | 59,736 |
| 3 | Start year ≥ 2008 | 59,735 |
| 4 | Start ≤ completion | 58,125 |
| 5 | Phase present | 58,124 |
| 6 | Organisation known | **57,816** |

The population has 39 projects in four organisations (A 28,006; B 8,187; C 15,718; D 5,907 rows) and 244 people. Logged effort is positive for every row.

## 3. Variables

| Role | Fields |
|---|---|
| Target | `task_actual_time_minutes` / 60 (hours) |
| Planning baseline | `task_plan_time_minutes` / 60 (hours) |
| Primary predictors for B and C | organisation, `project_key`, `team_key`, `person_key`, `phase_short_name`, `process_name` (all categorical) |
| Additional input for C and A\* | log planned hours |
| Sensitivity-only predictors | History features (§10, sensitivity 4) |
| Excluded | `plan_item_key`, `wbs_element_key`, `phase_key` (duplicates the phase name), planned and actual size, all time-log and defect fields, project summaries, and calendar features. Start and completion timestamps are used only for ordering and for the label-availability rule in §4 |

## 4. Evaluation design: quarterly rolling origin (S3-D9)

Test quarters Q run from 2012Q1 to 2017Q2 (22 origins). The prediction origin is 00:00 on the first day of Q. P is the quarter before Q.

- **Fit set:** rows that started before the start of P **and** were completed before the origin, so their logged effort was known.
- **Calibration set:** rows that started in P **and** were completed before the origin.
- **Test set:** rows that started in Q.
- Models are refitted at each origin. Calibration rows never enter model fitting. Test rows never enter fitting, tuning or calibration.

Realised sizes (counts only):

| Test quarter | Fit | Calibration | Test | Test rows with project unseen in fit |
|---|---|---|---|---|
| 2012Q1 | 4,704 | 1,210 | 1,439 | 452 |
| 2012Q2 | 6,022 | 1,341 | 1,353 | 539 |
| 2012Q3 | 7,477 | 1,275 | 4,168 | 3,492 |
| 2012Q4 | 8,835 | 3,908 | 4,285 | 2,757 |
| 2013Q1 | 12,970 | 3,950 | 6,339 | 3,998 |
| 2013Q2 | 17,272 | 5,896 | 4,463 | 730 |
| 2013Q3 | 23,585 | 4,274 | 2,590 | 1,660 |
| 2013Q4 | 28,101 | 2,400 | 2,290 | 1,398 |
| 2014Q1 | 30,697 | 2,149 | 2,187 | 1,414 |
| 2014Q2 | 32,990 | 2,088 | 2,645 | 1,779 |
| 2014Q3 | 35,173 | 2,326 | 2,436 | 1,745 |
| 2014Q4 | 37,804 | 2,210 | 3,766 | 3,465 |
| 2015Q1 | 40,269 | 3,481 | 1,612 | 1,390 |
| 2015Q2 | 44,023 | 1,509 | 1,118 | 0 |
| 2015Q3 | 45,635 | 1,019 | 1,331 | 9 |
| 2015Q4 | 46,762 | 1,237 | 1,042 | 32 |
| 2016Q1 | 48,076 | 947 | 1,411 | 0 |
| 2016Q2 | 49,134 | 1,255 | 1,863 | 11 |
| 2016Q3 | 50,541 | 1,736 | 1,303 | 48 |
| 2016Q4 | 52,400 | 1,191 | 1,150 | 0 |
| 2017Q1 | 53,711 | 1,034 | 1,168 | 0 |
| 2017Q2 | 54,845 | 1,049 | 1,770 | 0 |
| **Pooled test** | | | **51,729** | 24,919 |

From 2015Q2 onward only organisation A is tested.

**Unseen categories:** test rows may have projects, teams, people or phases that are absent from the fit set. Encoders map these to an all-zero or "infrequent" level and never fail. Results split by seen versus unseen project are descriptive only.

**Calibration-set caveat:** a calibration row must start in P and finish before the origin, so long tasks are under-represented in calibration sets. Coverage on long tasks is reported as a diagnostic (§7).

## 5. Conditions and point models

All conditions are scored on the identical 51,729 test rows, in identical order.

| Condition | Inputs | Model |
|---|---|---|
| A | Planned hours | The plan itself. No fitting |
| A\* | Planned hours | OLS of log actual hours on log planned hours, fitted on the fit set; prediction = exp(intercept + slope × log plan) |
| B | Primary predictors (§3) | Selected model (§5.1) |
| C | Primary predictors + log planned hours | Selected model (§5.1) |

**Target scale:** A\*, B and C are fitted to log hours and back-transformed with exp, with no smearing correction (the conditional median, as in Study 2). Raw-hours fitting is sensitivity 3.

### 5.1 Model selection for B and C (inside each fit set only)

- **Candidates (as in Study 2):**
  - Ridge, with `alpha` in {0.1, 1, 10, 100};
  - Random Forest, 300 trees, with `max_depth` in {6, 12, None} and `min_samples_leaf` in {5, 20};
  - Gradient Boosting, with `n_estimators` in {200, 500}, `learning_rate` in {0.03, 0.1} and `max_depth` in {2, 3}.
- **Validation:** an expanding-window time-series split of the fit set ordered by start timestamp, with 3 folds. The score is back-transformed MAE in hours.
- **Selection:** at each origin and for each condition, the best (model, hyperparameter) pair is refitted on the whole fit set. The chosen pair is recorded.
- **Encoding:** one-hot encoding with `handle_unknown="infrequent_if_exist"` and `min_frequency=10`. Numeric inputs are scaled for Ridge only. Fitted inside each fitting fold.
- **Randomness:** seed 20261207 for all stochastic learners.
- **Runtime rule:** Gate 4 measures runtime on synthetic data of the same size. If the projected full run exceeds 24 hours, the Random Forest grid is reduced to `max_depth` in {12, None} with `min_samples_leaf` = 20. That would be done by dated amendment before the integrity run, which is before any CESAW model output exists.

## 6. Prediction intervals

These are as in Study 2. Nominal levels are 80% and 90%, and the conformal rank is k = ceil((m+1)(1−α)). Every calibration set (947 rows or more) supports both levels.

| Method | Applies to | Definition |
|---|---|---|
| Split conformal, log scale (primary interval method) | A, A\*, B, C | Score s = abs(log y − log ŷ); q = k-th smallest calibration score; interval [ŷ·e^(−q), ŷ·e^(q)] |
| CQR, log scale | A\*, B, C | Quantile models at α/2 and 1−α/2 on log hours. A\*: linear quantile regression on log plan. B and C: Gradient Boosting with quantile loss, `n_estimators=300`, `learning_rate=0.05`, `max_depth=3`, `min_samples_leaf=20` (not tuned). Standard CQR correction. Crossing quantiles are reordered and counted |
| Uncorrected quantile regression | A\*, B, C | The same quantile models without correction; descriptive |

Coverage is marginal under exchangeability, which a time-ordered split does not guarantee. Per-quarter coverage is the drift diagnostic.

## 7. Endpoints

For test row i, AE_X,i = |y_i − ŷ_X,i| in hours.

| Role | Endpoint |
|---|---|
| **Primary** | d̄ = mean_i(AE_A\*,i − AE_C,i) over the 51,729 pooled test rows. Positive values favour C |
| Key secondary (point) | (a) Mean paired difference AE_A − AE_C. (b) Mean paired difference in absolute log error, A\* versus C |
| Secondary (descriptive) | MAE, RMSE, MdAE and mean absolute log error per condition; B versus A and B versus A\*; per-quarter and per-organisation results (cells ≥ 30 rows, S3-D11) |
| Intervals (descriptive) | PICP, MPIW, NMIW (denominator: median actual hours of the fit set at each origin) and interval score, by condition, method and level, pooled and per quarter, with coverage by planned-hours band |

**Caveat required in every report.** Comparisons of B with A or A\* are biased against B if plans were corrected during work (Gate 2, §1).

## 8. Inference

**Primary test (one hypothesis; no multiplicity adjustment):**
- **Statistic:** d̄ (§7).
- **Confidence interval (primary): cluster bootstrap.**
  - Two-sided 95% percentile interval from 10,000 resamples.
  - Clusters are (project × test quarter) cells. Clusters are resampled with replacement within each test quarter, so the number of clusters per quarter stays fixed.
  - Seed 20261207.
- **Decision rule:**
  - C is concluded more accurate than A\* if the lower bound of the interval is above 0.
  - C is concluded less accurate if the upper bound is below 0.
  - Otherwise there is no demonstrated difference.
- **Also reported:**
  - the row-level bootstrap stratified by test quarter, which is Study 2's primary method, kept for comparison;
  - the two-sided Wilcoxon signed-rank test on the d_i, as descriptive support.

**Key secondary endpoints:** 95% intervals from the same cluster bootstrap. Holm adjustment over the two key secondary contrasts. They are interpreted only after the primary result.

**Everything else** is descriptive.

## 9. Training-data availability (RQ5, descriptive)

**Origins used:** only the six Q1 origins (2012Q1 to 2017Q1), to limit compute (§15).

At each of those origins:
- the calibration and test sets stay fixed;
- fit sets are random subsets at 75%, 50% and 25%, with 5 seeds each (101–105);
- model selection (§5.1) is rerun inside each subset.

All conditions and interval methods are reported. No inferential claims are made.

## 10. Sensitivity analyses (prespecified, each labelled)

1. **Annual origins (Study 2's design):** test years 2012–2017 with Study 2's annual fit, calibration and test rules. 2017 is a partial year, January to July.
2. **Project-grouped design:** 5-fold grouped split by `project_key`. Each fold assigns about 60% / 20% / 20% of rows to fit / calibration / test by project, with seed 20261207. Time is ignored.
3. **Raw-hours models:** A\*, B and C fitted on raw hours, with predictions clipped at 0.01 h. Split conformal uses absolute residuals in hours.
4. **Extended predictors (history):** add, for B and C, two features per row:
   - the person's number of completed tasks;
   - the person's median log(actual / plan) over completed tasks, with unseen people set to 0 and flagged by an indicator.

   Both are computed only from the training portion of each fit or inner-validation fold.
5. **Seen projects only:** test rows whose project appears in the fit set.
6. **Fixed learner:** B and C with Gradient Boosting fixed at the §6 CQR settings, with no selection.
7. **Single-person items (S3-D13):** restricted to rows whose `plan_item_key` has a single person (42,120 rows in the population) in fit, calibration and test.
8. **Organisation A only (S3-D11):** the whole design restricted to organisation A, the only one spanning the full period.
9. **Bounding, outcome-defined (S3-D12):** test rows whose recorded plan equals the logged actual exactly (to the minute) are removed from scoring; fitting and calibration are unchanged. Because it is defined using outcomes, it bounds how much the conclusions depend on the rows most likely to have been overwritten. It is not an unbiased estimate.

## 11. Explainability (descriptive)

For the selected B and C models at the six Q1 origins, report permutation importance on the test set (10 shuffles, increase in MAE) and its rank stability across those origins. This is not causal, and the results never change the models.

## 12. Diagnostics and failure rules

These are as in Study 2:
- report prediction and actual ranges per condition;
- count predictions outside [0.5 × min, 2 × max] of the fit-set target range;
- a non-finite prediction or interval is a pipeline failure: stop, fix, and record an amendment before any held-out metric is viewed;
- record warnings by stage and model.

**Seed diagnostics:** the full primary design is rerun with seeds 1–3. Only the per-seed primary contrast is reported.

## 13. Result-access rule

1. Implement the pipeline and pass a synthetic test suite (Gate 4) before any CESAW model run.
2. The first CESAW run is an integrity run. Only the manifest, counts, warnings and non-finite checks may be viewed; no metric tables.
3. Held-out metrics are opened only after the run-completeness audit passes.
4. Any change after step 2 needs a dated amendment and a new run ID.

## 14. Reproducibility and outputs

- Configuration in `configs/study3/cesaw_v1.yaml`. Run IDs `study3-cesaw-v1-<UTC timestamp>`. Outputs go under git-ignored `outputs/experiments/`.
- The manifest records:
  - CESAW file hashes;
  - the code commit and dirty-tree flag;
  - package versions and seeds;
  - origin dates and row IDs per set;
  - the selected models and parameters;
  - inner-validation scores;
  - calibration size, rank and threshold per method and level;
  - warnings;
  - hashes of all output files.
- Per-row predictions and intervals stay local by default (S3-D6), although the licence would allow publication.
- Every report carries this attribution: Nichols, W. R. (2019). *CESAW Project Data Fact sheets* [Data set]. Carnegie Mellon University. https://doi.org/10.1184/R1/9922697.v1, licensed under CC BY 4.0; together with Jones, D. M., & Nichols, W. R. (2021), arXiv:2106.03679.

## 15. Departures from the Study 2 protocol

| Item | Study 2 | Study 3 | Reason |
|---|---|---|---|
| Unit | Task, per-developer rows collapsed | Person-task row | Each person's row has its own plan and logged effort, mostly in inspections (Gate 2, §2) |
| Origins | Annual, 5 | Quarterly, 22 | CESAW projects last months. Annual origins leave 76–100% of test rows in unseen projects (Gate 1, §5). Quarterly also matches the TSP replanning horizon |
| Primary interval | Row-level bootstrap stratified by year; cluster bootstrap as robustness | Cluster bootstrap (project × quarter) primary; row-level as comparison | About 52,000 test rows with shared plan items and project effects: row-level intervals would be far too narrow |
| Training size, importance | All origins, 10 seeds, 20 shuffles | Q1 origins, 5 seeds, 10 shuffles | Compute: fit sets up to 55,000 rows across 22 origins |
| Seed diagnostics | Seeds 1–5 | Seeds 1–3 | Compute |
| Sensitivities | 6 | 9 (adds single-person, organisation A, plan = actual bound; history replaces Priority/breakdown) | Gate 1–2 decisions S3-D11 to S3-D13 |
| Claim | Estimate recorded no later than the start date | Recorded plan, possibly revised | Gate 2, §1 |

## 16. Lock record

| Item | Value |
|---|---|
| Locked by | The researcher (sole approver, personal project) |
| Lock date | 2026-12-07 |
| Protocol SHA-256 at lock | Recorded in `Study3_CESAW_Protocol_v1.0_lock_record.md`, kept outside this file so the hash can refer to the file's own final content |
| Code commit at lock | `6271ae6` (data scripts only; no Study 3 pipeline code existed at lock) |
| Pre-lock data exposure | Counts, dates, completeness and structure checks of CESAW only (Gates 1–2). No planned-versus-actual metric computed. Published aggregate CESAW fits are known (Gate 0 brief, §6) |
