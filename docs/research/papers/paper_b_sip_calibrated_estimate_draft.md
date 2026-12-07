# Does Task Metadata Improve on a Calibrated Developer Estimate? A Prespecified Rolling-Origin Study of Task Effort Prediction and Prediction Intervals

**Draft v0.4, 2026-12-07** (v0.4: method references added). Paper B of the EstiCalibre programme (Study 2). Not yet submitted.

> **Drafting notes (remove before submission)**
> - Every number comes from `docs/research/study2/gate5_results_record.md` (prespecified analyses) or `gate6_posthoc_analysis.md` (post hoc, labelled as such). Re-check against those records after any edit.
> - Related work was checked against full texts on 2026-12-07 (✓ = read in full, ◐ = abstract only). Two sources remain ◐: Lokan & Mendes (2014) and Liu & Liu (2026). Issue numbers are given only where they could be confirmed; final formatting should follow the target venue's style.
> - "Prespecified" means locked and hash-recorded in the project repository before any outcome was computed. The protocol was **not** registered with an external registry. Keep this wording.
> - Author, affiliation and venue are still to be decided. Candidates: Empirical Software Engineering, Information and Software Technology, or PROMISE.

---

## Abstract

**Context.** Developers' task estimates are often the strongest available predictor of effort. Machine-learning (ML) estimators are usually compared against the raw estimate or against models without it, rarely against the estimate after a simple statistical correction.

**Objective.** To test whether a model that combines the developer's estimate with task metadata recorded at estimation time predicts actual task effort more accurately than the estimate after a log-scale bias correction. A secondary aim was to assess calibrated prediction intervals for both.

**Method.** The study uses the public SiP dataset from one UK software company: 8,023 completed tasks estimated between 2004 and 2014. The design is rolling-origin with five annual test years (2010–2014; 1,808 test tasks). At each origin, models used only tasks whose actual effort was known at that origin. Four conditions were compared on identical tasks:
- A: the raw estimate;
- A\*: an ordinary-least-squares calibration of log actual on log estimate;
- B: ML using metadata only;
- C: ML using metadata plus the estimate.

Intervals were built by split conformal prediction and conformalised quantile regression (CQR) on the log scale. The protocol, including the primary contrast, the decision rule and six sensitivity analyses, was locked and hash-recorded before any outcome was computed. An integrity run gated access to results.

**Results.**
- **Primary contrast:** C did not improve on A\*. The mean absolute error (MAE) of A\* was 4.19 h and that of C 4.24 h. The paired difference was −0.05 h, 95% CI [−0.26, 0.18], a non-significant result that rules out a gain larger than about 4% of MAE.
- **Metadata alone:** B was about 2 h per task worse than A\*.
- **Robustness:** the result held across five seeds and four of six sensitivity analyses. The remaining two are uninformative: a weaker raw-hours baseline, and a 25-task subset.
- **Intervals:** split-conformal intervals reached nominal coverage pooled across years. Post hoc analysis showed they over-cover small tasks and under-cover large ones; CQR reduced this.
- **Data feature:** 36% of test tasks record actual hours exactly equal to the estimate, in line with an earlier report on SiP.

**Conclusion.** In this organisation, a two-parameter correction of the developer's estimate captured essentially all of the accuracy that task metadata and ML could add. Evaluations of ML estimators should include a calibrated-estimate baseline, and should report interval coverage conditional on task size.

**Keywords:** software effort estimation; expert estimation; calibration; conformal prediction; prediction intervals; temporal validation; prespecified analysis.

---

## 1. Introduction

Effort estimates for software tasks are routinely produced by the developers who will do the work. Expert judgement remains the dominant estimation practice in industry, and a long line of research asks whether formal models can do better [Jørgensen 2004 ✓; Jørgensen 2007 ✓; Sarro et al. 2022 ✓].

Comparisons between ML estimators and expert estimates often have one or more of the following features:
- they use the raw expert estimate as the baseline;
- they omit the estimate from the model;
- they evaluate with random cross-validation that ignores when information became available.

Each choice can flatter the model:
- A raw estimate carries systematic bias, such as optimism or rounding, that even a two-parameter regression removes. A model that "beats the expert" may only be removing that bias.
- Dropping the estimate discards the single most informative input.
- Random splits allow the model to learn from tasks completed after the one being predicted.

This study asks a narrower question, which we think is more useful in practice: **once the developer's estimate has been bias-corrected, does task metadata recorded at estimation time add predictive accuracy?** We also ask whether calibrated prediction intervals can be attached to these predictions.

We answer on the SiP dataset, a public record of 10,266 tasks from one UK software company [Jones & Cullum 2019]. It contains, for each task, the developer's estimate, the actual hours, and the dates the task was estimated, started and completed. Those dates allow a design in which each prediction uses only information that existed at the time. The dataset's original analysis fitted actual effort to the estimate in-sample and found project and developer effects [Jones & Cullum 2019]. It did not test whether those effects improve prediction.

The contributions are:
1. A prespecified, rolling-origin comparison of a raw estimate, a calibrated estimate, metadata-only ML and metadata-plus-estimate ML, scored on identical tasks with paired inference.
2. A clear negative result: metadata plus ML did not improve on the calibrated estimate. The confidence interval excludes gains above about 4% of MAE, and the result is robust to learner choice, seeds, predictor set and evaluation design.
3. An evaluation of log-scale split conformal and CQR intervals in a temporal setting. Post hoc analysis shows that pooled coverage hides strong dependence on task size.
4. A size profile of SiP's known exact-match property, in which over a third of tasks record actual hours equal to the estimate [Jones 2022], and a demonstration of how it changes which condition wins under different losses.
5. An open, tested pipeline in which an integrity run must pass before any held-out result can be computed.

## 2. Background and related work

*Source status (2026-12-07): ✓ = full text read and the cited claim checked against it; ◐ = checked only via abstract or metadata. Only Lokan & Mendes (2014) and Liu & Liu (2026) remain ◐.*

### 2.1 Expert estimates versus formal models

Jørgensen reviewed sixteen studies comparing expert judgement with formal effort models [Jørgensen 2007 ✓]. Expert estimates were more accurate on average in ten of them. Two conditions favoured experts:
- models that were not calibrated to the organisation using them;
- context known to the experts but not captured by the model.

In the four studies that combined judgement and a model, the combination was about as accurate as the best single method. An earlier review found expert estimation to be the most common strategy in software projects, with no substantial evidence that models are generally better [Jørgensen 2004 ✓]. Expert-stated 90% prediction intervals have been reported to contain the actual effort only 60–70% of the time (Jørgensen, Teigen et al. 2004, as cited in [Jørgensen 2007 ✓]).

Our design takes up both of those conditions. A\* is calibrated to the organisation. Condition C gives a model the expert's estimate together with the recorded context, to test whether that context adds information.

### 2.2 Correcting expert estimates statistically

Several lines of work adjust an expert's estimate rather than replace it:
- **Regression toward the mean (RTM).** Jørgensen, Indahl and Sjøberg proposed adjusting analogy-based estimates toward the productivity of average projects, and found indications that this improves accuracy [Jørgensen, Indahl & Sjøberg 2003 ✓]. They also report that professionals' estimates are already RTM-adjusted to some extent.
- **Learning From Mistakes (LFM).** LFM learns to predict the type, severity and magnitude of experts' past misestimates, then uses those predictions to adjust new estimates [Sarro, Moussa, Petrozziello & Harman 2022 ✓]. On 402 industrial projects, it beat random guessing, the experts and traditional machine learners in 31 of 36 cases.
- **Concurrent preprint (not peer reviewed).** Liu & Liu compare three ways of correcting recorded estimates on 4,294 Jira maintenance tasks: contextual correction, two-parameter local calibration, and direct regression [Liu & Liu 2026 ◐]. In their two prespecified primary comparisons, the contextual model did not achieve lower MAE than calibration on held-out projects or on a sequential split.
- **Combining estimators.** On four public project datasets, a recent preprint found no combination gain that was statistically distinguishable from zero once the overlap between repeated splits was accounted for [Ihsine & Ihsine 2026 ✓]. In the one dataset with a recorded human estimate, equal-weight combination was significantly worse than the human estimate alone (mean test log-MAE 0.455 against 0.239).

A\* is the simplest member of this family: a two-parameter log-linear correction fitted on the organisation's own history. Its slope below 1 makes it an RTM-type adjustment of the estimate itself. Relative to LFM and to contextual correction, our question is whether *any* model that also uses recorded task context beats that minimal correction, when evaluated in time order and under a locked protocol.

### 2.3 Simple baselines

Effort-estimation research has repeatedly found that sophisticated models fail to beat simple baselines:
- Whigham, Owen and MacDonell proposed an automatically transformed linear model (ATLM) as the baseline for all future model comparisons [Whigham et al. 2015 ✓].
- Sarro and Petrozziello proposed a linear-programming baseline, LP4EE, and argued that every new proposal must be benchmarked against accurate and robust baselines [Sarro & Petrozziello 2018 ✓].
- In agile story-point estimation, a replication found that the deep-learning estimator Deep-SE beat the median baseline with statistical significance in only 8 of 42 cases [Tawosi, Moussa & Sarro 2023 ✓].

The calibrated estimate plays the same role for estimate-based prediction that these baselines play for size-based prediction.

### 2.4 Time-aware evaluation

**Chronological evaluation.**
- Chronological splits restrict training data to projects completed before the one being predicted. Moving-window studies give mixed evidence on whether recent data alone predicts better [Lokan & Mendes 2014 ◐].
- Using COCOMO and NASA data, Nguyen et al. found that, given enough calibration data, recently completed projects within short windows gave more accurate estimates than all historical data [Nguyen et al. 2019 ✓].
- Bosu, MacDonell and Whigham argue that models should be built only from projects already completed, preferring recent ones [Bosu et al. 2020 ✓].

**Change over time.** Minku and Yao frame effort estimation as learning in a non-stationary environment, where past models can become more or less useful over time [Minku & Yao 2017 ✓]. In forecasting, Tashman recommends rolling-origin evaluation with recalibrated coefficients and multiple test periods [Tashman 2000 ✓].

**Our design.** We use rolling annual origins with an explicit rule that only labels known by each origin may be used.

### 2.5 Accuracy measures

Kitchenham et al. showed that MMRE and pred(25) measure the spread and kurtosis of the ratio estimate/actual, not accuracy as such, and that MMRE favours prediction systems that minimise overestimates [Kitchenham et al. 2001 ✓]. Shepperd and MacDonell show that MMRE is biased toward prediction systems that under-estimate [Shepperd & MacDonell 2012 ✓]. We therefore use absolute error in hours as the primary loss, and absolute log error as a key secondary loss. §6 shows that these two losses can rank the conditions differently.

### 2.6 Prediction intervals and conformal prediction

**Split conformal prediction** gives finite-sample marginal coverage under exchangeability [Vovk, Gammerman & Shafer 2005 ✓; Lei et al. 2018 ✓].
- **CQR** combines conformal prediction with quantile regression so that interval width adapts to heteroscedasticity [Romano, Patterson & Candès 2019 ✓].
- **Mondrian conformal predictors** calibrate separately within categories of a taxonomy, giving validity within each category [Vovk, Gammerman & Shafer 2005 ✓, §4.5].
- **Interval score.** We evaluate intervals with the interval score, which rewards narrow intervals and penalises misses [Gneiting & Raftery 2007 ✓].

**In effort estimation,** conformal predictors built on ridge regression were proposed early on and evaluated on the COCOMO, Desharnais and ISBSG datasets [Papadopoulos, Papatheocharous & Andreou 2009 ✓]. Bayesian and synthetic-bootstrap interval methods have also been studied [Song, Minku & Yao 2019 ✓]. Model-based intervals nevertheless remain rare in effort-estimation evaluations.

**Two caveats apply here.** Coverage is marginal, not conditional. Time-ordered data also break exchangeability. §5.4 and §5.6 show both effects.

### 2.7 The SiP dataset and earlier analysis

**What the original analysis found.** SiP was released with an analysis by the company's director and an external analyst [Jones & Cullum 2019 ✓]. It is in-sample and explanatory; the authors state that prediction was not their aim. Their main findings:
- A log–log fit gives HoursActual ≈ 1.1 × HoursEstimate^0.87, explaining over 70% of the variance. Small estimates tend to be exceeded and larger estimates are biased toward overestimation.
- Adding project, developer and team-size effects improves in-sample fit, but only modestly.
- Estimates cluster on round numbers and on whole days (7, 14, 21, 28 h).
- About 90% of tasks were estimated and started on the same day.
- Actuals were entered at the end of the day, with seven hours to account for each day.

**Exact matches.** A later blog analysis of 8,252 unique tasks reported that 37% of estimates exactly equal the actual, 30% are underestimates and 33% overestimates [Jones 2022 ✓].

**How our study builds on this.**
- **A\*.** Our A\* has the same functional form as the original in-sample model. We fit it out of sample at each origin and get similar coefficients (slope 0.885–0.890).
- **Our question.** Our contribution is the predictive test that the original analysis did not attempt: does the in-sample explanatory value of project, person and task type turn into out-of-sample accuracy beyond the calibrated estimate?
- **Exact matches.** We report the exact-match rate as a known property of SiP. Our additions are its size profile and its consequences for evaluation metrics.

**Size-dependent bias and how it is measured.** Judgement research often reports that small tasks are overestimated and large ones underestimated. Halkjelsvik and Jørgensen question this finding, because it can partly be a statistical artefact of random error [Halkjelsvik & Jørgensen 2012 ✓]. The direction of the artefact depends on how tasks are grouped:
- grouping by *actual* size makes large tasks look underestimated;
- grouping by *estimated* size, as we do, makes large estimates look like overestimates, even with no systematic bias.

The SiP pattern (small estimates exceeded, large estimates not reached) is what grouping by the estimate would produce. Part of it may therefore be regression toward the mean rather than a behavioural bias. For prediction this does not matter, because the estimate is what is known in advance and A\* corrects for the pattern either way. It does mean the size pattern should not be read as evidence about how developers estimate.

### 2.8 Relation to Study 1

A companion study (Paper A) benchmarks retrospective effort models and intervals on small public project-level datasets, where the timing of predictors cannot be verified. This study differs in four ways: task-level data, dated records, a planning-time prediction contract, and a calibrated-estimate baseline. Its results do not depend on Paper A's.

## 3. Research questions

| RQ | Question | Role |
|---|---|---|
| RQ1 | How accurate is the recorded developer estimate, raw (A) and bias-corrected (A\*)? | Descriptive |
| RQ2 | How accurate is ML using only task metadata recorded at estimation time (B)? | Descriptive |
| RQ3 | Does ML using metadata plus the estimate (C) predict more accurately than the calibrated estimate (A\*)? | **Primary hypothesis** |
| RQ4 | What coverage, width and interval score do split-conformal, CQR and uncorrected quantile intervals achieve for each condition? | Descriptive |
| RQ5 | How does accuracy change when less training history is available? | Descriptive |
| RQ6 | Is performance stable across test years? | Descriptive |

## 4. Method

### 4.1 Data

**Source.** The SiP dataset, version pinned to repository commit `fed32c65` [SiP repository]. Both data files were verified by SHA-256 hash at every run. It is licensed CC BY-NC-ND 4.0. In line with that licence, we publish only code and aggregate results; no per-task data or predictions are redistributed.

**Unit and target.**
- The unit is the task. Multi-developer tasks appear once per developer and were collapsed to one record per task. Task-level fields were verified to be identical across those rows, and developer hours sum to the task total.
- The target is total actual hours (`HoursActual`). The planning baseline is the developer's estimate in hours (`HoursEstimate`).

**Prediction time.** Predictions are made at the moment the estimate is recorded (`EstimateOn`). Predictors were limited to fields recorded by then:
- project, category, subcategory, raiser and assignee;
- plus, in a sensitivity analysis, priority and project breakdown code.

Free-text summaries, developer-level hours, performance fields and all completion information were excluded. `CompletedOn` was used only to decide which tasks' outcomes were known at each origin.

**Population** (Table 1). Starting from 10,266 tasks, we kept completed statuses (COMPLETED, FINISHED, RELEASED; 8,175), required a start date (8,067), and required the estimate to be recorded no later than the start date (8,023). The primary population has 18 projects and 20 assignees.

| Step | Tasks |
|---|---|
| Records collapsed to one per task | 10,266 |
| Completed status | 8,175 |
| Start date present | 8,067 |
| Estimate on or before start date (primary population) | **8,023** |
| Estimate strictly before start date (sensitivity subset) | 685 |

*Table 1. Sample flow.*

### 4.2 Evaluation design

**Rolling-origin annual design.** For each test year Y in 2010–2014, the origin is 1 January Y:
- **Fit set:** tasks estimated before Y−1 and completed before the origin.
- **Calibration set:** tasks estimated in Y−1 and completed before the origin.
- **Test set:** all tasks estimated in Y.

Models are refitted at each origin. Test tasks never enter fitting, tuning or calibration (Table 2).

| Test year | Fit | Calibration | Test | Test tasks in projects unseen in fit |
|---|---|---|---|---|
| 2010 | 5,919 | 292 | 419 | 139 |
| 2011 | 6,214 | 410 | 424 | 114 |
| 2012 | 6,630 | 418 | 321 | 163 |
| 2013 | 7,057 | 312 | 361 | 48 |
| 2014 | 7,379 | 352 | 283 | 26 |
| **Pooled** | | | **1,808** | 490 |

*Table 2. Rolling-origin set sizes.*

### 4.3 Conditions

| Condition | Inputs | Model |
|---|---|---|
| A | Estimate | The estimate itself |
| A\* | Estimate | OLS of log actual on log estimate; prediction = exp(fitted value) |
| B | Project, category, subcategory, raiser, assignee | Selected ML model |
| C | B's inputs + log estimate | Selected ML model |

*Table 3. Conditions.*

**Fitting and back-transformation.** A\*, B and C were fitted on log hours and back-transformed by exponentiation, with no smearing correction. This targets the conditional median, which minimises absolute error.

**Model selection for B and C.** At each origin, B and C were selected separately, inside the fit set:
- **Candidates:** ridge regression [Hoerl & Kennard 1970], random forests [Breiman 2001] and gradient boosting [Friedman 2001], over a small fixed grid.
- **Validation:** a three-fold expanding-window split ordered by estimate date, scored on back-transformed MAE.
- **Encoding:** categorical inputs were one-hot encoded, with categories seen fewer than 10 times, or never seen, mapped to an "infrequent" level.
- **Implementation:** Python 3.13.7 with scikit-learn 1.9.1 [Pedregosa et al. 2011], NumPy 2.5.5, pandas 3.1.2 and SciPy 1.18.1, as recorded in the run manifest.

### 4.4 Prediction intervals

Nominal levels were 80% and 90%. Three methods were used, all on the log scale:
- **Split conformal:** absolute log residuals on the calibration set, giving multiplicative intervals [ŷ·e^−q, ŷ·e^q], with q the ⌈(m+1)(1−α)⌉-th smallest score.
- **CQR:** gradient-boosting quantile models for B and C [Friedman 2001], and linear quantile regression for A\* [Koenker & Bassett 1978].
- **Uncorrected quantile regression:** the same quantile models without the conformal correction.

Intervals were evaluated by:
- empirical coverage (PICP);
- mean width (MPIW);
- width normalised by the fit-set median;
- the interval score [Gneiting & Raftery 2007 ✓].

### 4.5 Endpoints and inference

**Primary endpoint.** The mean paired difference d̄ = mean(AE_A\* − AE_C) over the 1,808 test tasks, where AE is absolute error in hours. Positive values favour C.
- **Confidence interval:** a 95% percentile bootstrap [Efron & Tibshirani 1993] with 10,000 resamples, resampling tasks within test years.
- **Decision rule:** C is "more accurate" if the lower bound exceeds 0, "less accurate" if the upper bound is below 0, and otherwise there is "no demonstrated difference".
- **Robustness:** a bootstrap over (project × year) clusters [Field & Welsh 2007].
- **Descriptive support:** a Wilcoxon signed-rank test [Wilcoxon 1945].

**Key secondary endpoints**, with Holm adjustment over the two [Holm 1979]:
- (a) AE_A − AE_C;
- (b) the A\* − C difference in absolute log error.

All other results are descriptive.

### 4.6 Sensitivity, training-size and explainability analyses

Six sensitivity analyses were prespecified:
1. strict timing (estimate strictly before start);
2. a project-grouped 5-fold split ignoring time;
3. models fitted on raw hours;
4. two extra predictors (priority, breakdown code);
5. test tasks from projects seen in training;
6. a fixed gradient-boosting learner without selection.

**Training size (RQ5).** Fit sets were subsampled to 75%, 50% and 25%, with 10 seeds each, keeping calibration and test sets fixed.

**Explainability.** Permutation importance on test tasks (20 shuffles) was reported for B and C, with rank stability across years. Five additional model seeds were run as a diagnostic.

### 4.7 Prespecification and result access

The analysis protocol was locked on 2026-12-06 before any estimate-versus-actual quantity had been computed on SiP. Up to then, only counts, dates and field completeness had been inspected. Its SHA-256 hash was recorded and committed to the project repository; the pipeline checks the hash at every run.

The pipeline was implemented next and verified with 37 synthetic-data tests. These cover:
- label-availability rules and set disjointness;
- unseen-category handling and conformal ranks;
- pairing of conditions, determinism, and the result-access gate.

**Result access** was gated in two steps:
1. An *integrity run* on SiP fitted all models but wrote only counts, warnings and validity checks.
2. Only after it passed could a *full run* compute outcomes, and only with an identical fingerprint: data hashes, protocol hash, configuration hash, clean code commit and component list.

Both runs used commit `86180a9`. There were no protocol amendments, and the full run was executed once.

Analyses added after results were seen are reported separately in §5.6 and labelled post hoc. The protocol was not registered with an external registry. The repository history is the record of prespecification.

## 5. Results

### 5.1 Accuracy of the conditions (RQ1, RQ2)

| Condition | MAE (h) | RMSE (h) | MdAE (h) | Mean abs. log error |
|---|---|---|---|---|
| A — raw estimate | 4.62 | 21.24 | **0.50** | **0.42** |
| A\* — calibrated estimate | **4.19** | **13.34** | 0.56 | 0.45 |
| B — ML, metadata only | 6.23 | 17.99 | 1.49 | 0.93 |
| C — ML, metadata + estimate | 4.24 | 13.50 | 0.57 | 0.46 |

*Table 4. Pooled test accuracy (n = 1,808).*

**A\* fit.** A\*'s log-scale fit was almost identical at every origin: slope 0.885–0.890, intercept 0.04–0.06. This model shrinks estimates above about 1.5 h toward smaller values.

**Mean versus typical-task accuracy.** Calibration lowered mean and squared error relative to the raw estimate. On median and log error, the raw estimate was best (§5.6).

**B.** Without the estimate, metadata-only ML was clearly worse than the estimate:
- AE_A\* − AE_B = −2.04 h, 95% CI [−2.43, −1.66];
- AE_A − AE_B = −1.61 h, [−2.34, −0.77].

### 5.2 Primary result (RQ3)

| | Estimate | 95% CI |
|---|---|---|
| d̄ = mean(AE_A\* − AE_C), h | **−0.047** | [−0.264, 0.178] |
| Cluster bootstrap (49 project × year clusters) | −0.047 | [−0.270, 0.185] |
| Wilcoxon signed-rank (descriptive) | p = 0.070 | |

*Table 5. Primary contrast. Positive favours C.*

**Decision: no demonstrated difference.**
- C was not shown to be more accurate than the calibrated estimate.
- The upper confidence limit, 0.18 h, is about 4% of A\*'s MAE.
- Any gain C offers on mean absolute error is therefore small at most, and C may be slightly worse.

**Key secondary endpoints:**
- (a) C against the raw estimate: +0.38 h, [−0.25, 1.22], Holm-adjusted p = 0.35.
- (b) A\* against C on absolute log error: −0.006, [−0.014, 0.003], Holm-adjusted p = 0.35.

Neither shows a demonstrated difference. For (a), the signed-rank test is strongly significant (p ≈ 4 × 10⁻¹⁷), while the mean difference is not. The medians indicate that the raw estimate is closer on a typical task, whereas C's mean advantage comes from shrinking the raw estimate's largest misses.

**Robustness to seeds.** Refitting with five other model seeds gave d̄ between −0.097 and −0.089, with "no demonstrated difference" each time.

### 5.3 Sensitivity analyses

| # | Analysis | n | d̄ (h) | 95% CI |
|---|---|---|---|---|
| — | Primary | 1,808 | −0.05 | [−0.26, 0.18] |
| 1 | Strict timing | 25 | −1.99 | [−3.88, −0.34] |
| 2 | Project-grouped split | 8,023 | +0.05 | [−0.01, 0.11] |
| 3 | Raw-hours models | 1,808 | +0.74 | [0.46, 1.05] |
| 4 | Extended predictors | 1,808 | −0.07 | [−0.29, 0.15] |
| 5 | Seen projects only | 1,318 | +0.01 | [−0.21, 0.27] |
| 6 | Fixed learner | 1,808 | −0.00 | [−0.19, 0.20] |

*Table 6. Sensitivity analyses (descriptive).*

- **Agreeing analyses:** sensitivities 2, 4, 5 and 6 agree with the primary result.
- **Sensitivity 3 favours C,** but only because the baseline weakens: a straight-line calibration fitted in raw hours performs poorly (A\* MAE 5.22 h). C fitted in hours (4.48 h) is itself worse than C on the log scale (4.24 h). This sensitivity shows that log-scale calibration matters; it does not show that C is better.
- **Sensitivity 1** has only 25 test tasks across four years, because nearly all SiP estimates are recorded on the day the task starts. It cannot inform the comparison.

### 5.4 Prediction intervals (RQ4)

| Condition | Method | 80%: PICP | 80%: MPIW (h) | 90%: PICP | 90%: MPIW (h) | 90%: Interval score |
|---|---|---|---|---|---|---|
| A | Split conformal | 0.81 | 13.7 | 0.91 | 26.1 | 38.7 |
| A\* | Split conformal | 0.81 | 10.4 | 0.91 | 18.0 | 31.6 |
| A\* | CQR | 0.80 | 15.5 | 0.91 | 23.5 | 32.5 |
| B | Split conformal | 0.79 | 12.0 | 0.91 | 21.7 | 65.6 |
| C | Split conformal | 0.81 | **9.5** | 0.91 | **15.8** | 32.2 |
| C | CQR | 0.82 | 13.1 | 0.91 | 18.5 | 27.5 |
| C | Uncorrected QR | 0.77 | 12.6 | 0.89 | 17.6 | **27.1** |

*Table 7. Pooled interval performance (selection of methods; full table in the Gate 5 record).*

**Pooled coverage.** Conformal methods achieved close to nominal coverage pooled over years. C's split-conformal intervals were the narrowest at both levels. The uncorrected quantile intervals under-covered.

**Per-year coverage.** It varied ([Figure 3](../study2/gate6/fig3_coverage_by_year.png)). In 2012, every condition fell to 0.70–0.75 at the 80% level. 2012 is also the year with the most test tasks in previously unseen projects (51%). This is consistent with the exchangeability assumption failing between adjacent years.

### 5.5 Training-data availability (RQ5) and explainability

**Training size.** Reducing the fit set to 25% left A\*'s MAE unchanged (4.20 h), as expected for a two-parameter model. C's MAE rose to 4.39 h (range over seeds 4.26–4.56), and B's stayed at about 6.2 h.

**Permutation importance.** In C, the log estimate ranked first in every year: shuffling it raised MAE by 3.4–4.9 h. The next input, subcategory, contributed at most 0.28 h ([Figure 5](../study2/gate6/fig5_permutation_importance.png)). In B, subcategory, assignee and raiser were the top three inputs in every year.

### 5.6 Post hoc descriptive analysis (not prespecified)

The following analyses were added after the results above were seen. They involve about 30 subgroup intervals without multiplicity adjustment, so they are hypotheses, not findings.

**Large tasks dominate the error.**
- Tasks with estimates above 16 h are 13% of the test set but account for 65% of total absolute error under both A\* and C.
- The A\* − C difference was close to zero in every estimate-size bin ([Figure 1](../study2/gate6/fig1_error_by_estimate_bin.png)).
- The raw estimate had the lowest MAE in every bin up to 16 h. Calibration helped only above 16 h.

**Many actuals equal the estimate.**
- 36% of test tasks, and 37.5% of the population, record actual hours exactly equal to the estimate. This agrees with the 37% reported earlier for 8,252 SiP tasks [Jones 2022].
- The share is 43–53% for tasks estimated at 4 h or less, and 25–50% in every year from 2004 to 2014.
- This explains why the raw estimate has the lowest median and log error: any adjustment moves these tasks away from their recorded value.
- We cannot tell whether this reflects accurate small-task estimation or a recording practice in which time was booked to match the estimate. The original analysis notes that actuals were entered at the end of the day and that seven hours had to be accounted for daily [Jones & Cullum 2019]. That makes booking to the estimate plausible, but does not show it.

**Bias depends on task size** ([Figure 4](../study2/gate6/fig4_calibration_by_estimate_bin.png)).
- The geometric mean of actual ÷ estimate is about 1.08–1.10 for tasks up to 4 h and 0.55 for tasks above 16 h.
- A\*'s single log-linear line over-corrects mid-sized tasks and under-corrects the largest.
- Because tasks are grouped by their estimate, part of this pattern is expected from random error alone (regression toward the mean; §2.7). It describes what a predictor must correct, not necessarily how developers estimate.

**Interval coverage depends on task size** ([Figure 2](../study2/gate6/fig2_coverage_by_estimate_bin.png)).
- Split-conformal intervals have constant multiplicative width. Above 16 h they covered about 61% of actuals at the nominal 80% level and 72–74% at 90%, while over-covering tasks of 2 h or less.
- CQR reduced the dependence: for A\* and C above 16 h it reached 0.75–0.78 at 80% and 0.87 at 90%.
- Coverage was also lower for tasks in unseen projects (0.72 at 80%) and for development tasks. Both groups contain more large tasks.

**Subgroups.** By year, project novelty, category and subcategory (n ≥ 30), the sign of d̄ was mixed. The number of intervals excluding zero was about what chance would produce.

## 6. Discussion

**The calibrated estimate is a strong baseline.** In this company, two parameters fitted to the history of estimates and actuals matched a tuned ML model that also saw the project, task type and people involved.

The importance results explain why. Once the estimate is known, the metadata carries little additional information about effort. Without the estimate, metadata alone is far worse: the developer's estimate already encodes most of what the categorical fields could tell a model, and more.

If a study reports that ML "beats the expert" against the raw estimate, part of that gain may simply be bias correction. This complements work that improves expert estimates by learning their errors [Sarro et al. 2022 ✓]: in SiP, a two-parameter version of that idea already captured the available gain. A concurrent task-level study on Jira data reached a similar conclusion for contextual correction versus calibration [Liu & Liu 2026 ◐]. Here, C's mean advantage over the raw estimate (+0.38 h) is about the same as A\*'s (+0.43 h). We recommend that comparisons of ML estimators with expert estimates include a calibrated-estimate baseline.

**Mean and typical-task accuracy disagree.** Calibration improved mean and squared error but worsened median and log error. Under a skewed effort distribution, the choice of loss changes the winner. The primary endpoint (absolute error in hours) weights large tasks heavily, and those tasks hold most of the error. The exact-match phenomenon makes the disagreement sharper. Readers interested in typical-task accuracy will reach a different practical conclusion than readers interested in total hours.

**Intervals.** Log-scale split conformal around a calibrated estimate is simple and achieved pooled nominal coverage. Pooled coverage is a marginal property, however, and hid a strong size dependence: the intervals were too narrow for exactly the large tasks that matter most for planning.

CQR largely corrected this at the cost of wider intervals. Size-conditional (Mondrian) conformal prediction by estimate bin is a natural candidate for future work. Year-to-year coverage drift is a reminder that temporal data break the exchangeability on which conformal guarantees rest.

**Practical implications.** For an organisation with a history of estimates and actuals, a cheap and transparent tool is to:
1. fit A\* on its own history;
2. report a CQR interval around it;
3. flag large estimates and new projects, where intervals are least reliable.

ML on task metadata is not justified by these data. This echoes the repeated finding that simple baselines are hard to beat in effort estimation (§2.3).

## 7. Threats to validity

**Construct validity.**
- `HoursActual` is recorded effort, and the 36% exact-match share suggests some actuals may be bookings to the estimate rather than measurements. If so, error is understated for all conditions, most of all for the raw estimate.
- The prediction moment is the estimate date, at day precision. Nearly all estimates share a date with the task start (about 90%, as also reported in [Jones & Cullum 2019]). The company's workflow locked the estimate once the client approved the task [Jones & Cullum 2019], which argues against later revision. We still cannot verify the order of events within a day.

**Internal validity.**
- Leakage was controlled by the label-availability rule, by fitting and tuning inside each origin, and by synthetic tests.
- The integrity-run gate and protocol hash limit analytic flexibility. They cannot exclude choices made during protocol drafting, which was informed by counts and dates but not outcomes.
- The study was carried out by a single researcher, and there was no external registration.

**Statistical conclusion validity.**
- The primary claim rests on one prespecified contrast with a bootstrap stratified by year. Tasks within projects are not independent; the cluster bootstrap gave the same conclusion, but it rests on only 49 clusters with very unequal sizes.
- Post hoc results are descriptive.
- The strict-timing and project-grouped sensitivities have the design limits described in §5.3 and §5.6.

**External validity.**
- One small company, mostly short tasks, and the years 2004–2014.
- The result says nothing about project-level estimation, other organisations, or teams whose estimates are less informative.
- Replication on other dated, licensed task datasets is needed. CESAW is a candidate if its data licence can be clarified.

## 8. Conclusion

At SiP, combining task metadata with the developer's estimate in a tuned ML model did not predict task effort more accurately than the estimate after a two-parameter log-scale correction. The 95% interval for the gain was −0.26 to +0.18 hours per task.

The developer's estimate carried almost all the usable information. Large tasks carried most of the error. Calibrated intervals needed to adapt to task size to be reliable where they matter.

We encourage future evaluations to:
- compare against a calibrated estimate, not just the raw one;
- validate in time order;
- report interval coverage conditional on task size, not only pooled.

## Data, code and materials availability

- **Code:** the pipeline, configuration, locked protocol, synthetic tests and all aggregate result records are in the EstiCalibre repository *[URL and archived DOI to be added]*.
  - Protocol: `docs/research/study2/Study2_SiP_Protocol_v1.0.md`, SHA-256 `590369d5…afe8c`.
  - Pipeline: `src/effort_estimation/study2/`.
  - Results: `docs/research/study2/gate5_results_record.md` and `gate6_posthoc_analysis.md`.
- **Data:** the SiP data are not redistributed. They can be obtained from the original repository at the pinned commit.
- **Attribution:** SiP Task Effort Estimation, 2019, Dr Stephen Cullum / Software in Partnership Limited. Licensed under CC BY-NC-ND 4.0. https://github.com/Derek-Jones/SiP_dataset; Jones & Cullum (2019), arXiv:1901.01621.

## Ethics

The study uses a public, anonymised dataset under its licence terms. People appear only as numeric identifiers, and no attempt was made to identify them. Results are reported in aggregate only.

## References

*Verification status, 2026-12-07.*
- ✓ means the full text was read from a local copy and the claim the draft cites it for was checked against it. DOIs come from Crossref or from the article itself.
- ◐ means the source was checked only by its abstract or metadata.
- ● marks a standard method reference, cited only for the method or software used. Its bibliographic details were confirmed via Crossref or the publisher page, but the full text was not re-read.
- Local copies of the PDFs are kept in `docs/research/References/`, which is git-ignored because of publisher copyright.

- Bosu, M. F., MacDonell, S. G., & Whigham, P. A. (2020). Time-aware models for software effort estimation. In *Proc. 32nd Int. Conf. on Software Engineering and Knowledge Engineering (SEKE 2020)*, 164–167. https://doi.org/10.18293/SEKE2020-083 (also arXiv:2012.01596) ✓
- Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324 ●
- Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC. https://doi.org/10.1201/9780429246593 ●
- Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B*, 69(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x ●
- Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *The Annals of Statistics*, 29(5), 1189–1232. https://doi.org/10.1214/aos/1013203451 ●
- Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association*, 102(477), 359–378. https://doi.org/10.1198/016214506000001437 ✓
- Halkjelsvik, T., & Jørgensen, M. (2012). From origami to software development: A review of studies on judgment-based predictions of performance time. *Psychological Bulletin*, 138(2), 238–271. https://doi.org/10.1037/a0025996 ✓
- Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics*, 12(1), 55–67. https://doi.org/10.1080/00401706.1970.10488634 ●
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6, 65–70. (no DOI) ✓
- Ihsine, A., & Ihsine, S. (2026). When does combining software-effort estimates help? Evidence from four public project datasets. arXiv:2611.06948 (preprint). https://doi.org/10.48550/arXiv.2611.06948 ✓
- Jones, D. M. (2022, June 19). Over/under estimation factor for "most estimates". *The Shape of Code* (blog). https://shape-of-code.com/2022/06/19/over-under-estimation-factor-for-most-estimates/ ✓
- Jones, D. M., & Cullum, S. (2019). A conversation around the analysis of the SiP effort estimation dataset. arXiv:1901.01621. https://doi.org/10.48550/arXiv.1901.01621 ✓
- Jones, D. M., & Nichols, W. R. (2021). The CESAW dataset: a conversation. arXiv:2106.03679. https://doi.org/10.48550/arXiv.2106.03679 ✓
- Jørgensen, M. (2004). A review of studies on expert estimation of software development effort. *Journal of Systems and Software*, 70, 37–60. https://doi.org/10.1016/S0164-1212(02)00156-5 ✓ (author's version read)
- Jørgensen, M. (2007). Forecasting of software development work effort: Evidence on expert judgement and formal models. *International Journal of Forecasting*, 23, 449–462. https://doi.org/10.1016/j.ijforecast.2007.05.008 ✓
- Jørgensen, M., Indahl, U., & Sjøberg, D. (2003). Software effort estimation by analogy and "regression toward the mean". *Journal of Systems and Software*, 68, 253–262. https://doi.org/10.1016/S0164-1212(03)00066-9 ✓
- Kitchenham, B. A., Pickard, L. M., MacDonell, S. G., & Shepperd, M. J. (2001). What accuracy statistics really measure. *IEE Proceedings – Software*, 148(3), 81–85. https://doi.org/10.1049/ip-sen:20010506 ✓
- Koenker, R., & Bassett, G. (1978). Regression quantiles. *Econometrica*, 46(1), 33–50. https://doi.org/10.2307/1913643 ● (verify end page)
- Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J., & Wasserman, L. (2018). Distribution-free predictive inference for regression. *Journal of the American Statistical Association*, 113, 1094–1111. https://doi.org/10.1080/01621459.2017.1307116 ✓
- Liu, Y., & Liu, Z. (2026). Correcting recorded software effort estimates: An empirical comparison of contextual correction, local calibration, and direct regression. Zenodo preprint (not peer reviewed). https://doi.org/10.5281/zenodo.24531049 ◐ (abstract only; full text not in the local folder)
- Lokan, C., & Mendes, E. (2014). Investigating the use of duration-based moving windows to improve software effort prediction: A replicated study. *Information and Software Technology*, 56(9), 1063–1075. https://doi.org/10.1016/j.infsof.2014.02.008 ◐ (the local file of the same name is Nguyen et al. 2019, not this paper)
- Minku, L. L., & Yao, X. (2017). Which models of the past are relevant to the present? A software effort estimation approach to exploiting useful past models. *Automated Software Engineering*, 24, 499–542. https://doi.org/10.1007/s10515-016-0209-7 ✓
- Nguyen, V., Huynh, T., Boehm, B., Huang, L., & Truong, T. (2019). Investigating the use of duration-based windows and estimation by analogy for COCOMO. *Journal of Software: Evolution and Process*. https://doi.org/10.1002/smr.2176 ✓ (verify volume and article number)
- Papadopoulos, H., Papatheocharous, E., & Andreou, A. S. (2009). Reliable confidence intervals for software effort estimation. In *AIAI-2009 Workshops Proceedings*, 211–220. (no DOI found) ✓
- Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12(85), 2825–2830. (no DOI; https://jmlr.org/papers/v12/pedregosa11a.html) ●
- Romano, Y., Patterson, E., & Candès, E. J. (2019). Conformalized quantile regression. In *Advances in Neural Information Processing Systems 32 (NeurIPS 2019)*. (no DOI) ✓
- Sarro, F., & Petrozziello, A. (2018). Linear programming as a baseline for software effort estimation. *ACM Transactions on Software Engineering and Methodology*, 27(3), Article 12. https://doi.org/10.1145/3234940 ✓
- Sarro, F., Moussa, R., Petrozziello, A., & Harman, M. (2022). Learning from mistakes: Machine learning enhanced human expert effort estimates. *IEEE Transactions on Software Engineering*, 48, 1868–1882. https://doi.org/10.1109/TSE.2020.3040793 ✓
- Shepperd, M., & MacDonell, S. (2012). Evaluating prediction systems in software project estimation. *Information and Software Technology*, 54, 820–827. https://doi.org/10.1016/j.infsof.2011.12.008 ✓
- SiP dataset repository. https://github.com/Derek-Jones/SiP_dataset (commit `fed32c65e974bdcabd417c695508fed05f93c215`). ✓
- Song, L., Minku, L. L., & Yao, X. (2019). Software effort interval prediction via Bayesian inference and synthetic bootstrap resampling. *ACM Transactions on Software Engineering and Methodology*, 28(1), Article 5. https://doi.org/10.1145/3295700 ✓
- Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting*, 16, 437–450. https://doi.org/10.1016/S0169-2070(00)00065-0 ✓
- Tawosi, V., Moussa, R., & Sarro, F. (2023). Agile effort estimation: Have we solved the problem yet? Insights from a replication study. *IEEE Transactions on Software Engineering*, 49(4), 2677–2697. https://doi.org/10.1109/TSE.2022.3228739 ✓
- Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer. https://doi.org/10.1007/b106715 ✓
- Whigham, P. A., Owen, C. A., & MacDonell, S. G. (2015). A baseline model for software effort estimation. *ACM Transactions on Software Engineering and Methodology*, 24(3), Article 20. https://doi.org/10.1145/2738037 ✓
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83. https://doi.org/10.2307/3001968 ● (verify end page)

---

### Appendix A. Figures
1. [Error by estimate size and the C vs A\* gain by size](../study2/gate6/fig1_error_by_estimate_bin.png)
2. [Split-conformal coverage by estimate size](../study2/gate6/fig2_coverage_by_estimate_bin.png)
3. [Split-conformal coverage by test year](../study2/gate6/fig3_coverage_by_year.png)
4. [Actual ÷ estimate by size, with A\* and C adjustments](../study2/gate6/fig4_calibration_by_estimate_bin.png)
5. [Permutation importance for C and B](../study2/gate6/fig5_permutation_importance.png)

Figures 1, 2 and 4 come from the post hoc analysis (§5.6); Figure 3 shows the prespecified per-year coverage; Figure 5 is prespecified.
