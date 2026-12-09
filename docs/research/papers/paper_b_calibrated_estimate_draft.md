# Does Task Context Improve on a Calibrated Estimate? Three Prespecified Rolling-Origin Studies of Task Effort Prediction and Prediction Intervals

**Draft v1.0, 2026-12-09.** Paper B of the EstiCalibre programme (Studies 2–4). Not yet submitted.

**Changes from v0.5:**
- v0.5 reported Study 2 (SiP) alone. v1.0 adds Study 3 (CESAW) and Study 4 (JOSSE), and reframes the paper as a three-dataset series under a common question.
- Study 2's results are unchanged.

> **Drafting notes (remove before submission)**
> - **Sources of numbers.** Every number comes from these records:
>   - `docs/research/study2/gate5_results_record.md` and `gate6_posthoc_analysis.md`;
>   - `docs/research/study3/gate5_full_run_results.md` and `gate6_posthoc_analysis.md`;
>   - `docs/research/study4/gate5_full_run_results.md` and `gate6_posthoc_analysis.md`.
>
>   Gate 5 records hold prespecified analyses; Gate 6 records hold post hoc analyses, labelled as such. Re-check against them after any edit.
> - **Citation marks.** ✓ = full text read and the cited claim checked against it; ◐ = claim checked against the abstract only. All related-work sources are now ✓; method references keep ●. The three added in v1.0 (Alhamed & Storer 2022, Montgomery et al. 2022, Choetkiertikul et al. 2019) were read in full on 2026-12-09.
> - **Wording.** "Prespecified" means locked and hash-recorded in the project repository before any outcome on that dataset was computed. No protocol was registered with an external registry. Keep this wording.
> - **Defaults to revisit.** Author and affiliation: to be decided. Venue: drafted at journal length for *Empirical Software Engineering*; *Information and Software Technology* is the alternative. A shorter conference version (for example PROMISE) would keep §5.1–§5.4 and Table 9, and move the per-study detail to an online appendix.

---

## Abstract

**Context.**
- A recorded task estimate is usually the strongest available predictor of software effort.
- Machine-learning (ML) estimators are usually compared against the raw estimate, or against models built without it. They are rarely compared against the estimate after a simple statistical correction.

**Objective.**
- **Primary question:** does a model that combines the recorded estimate with task context recorded at estimation time predict actual effort more accurately than the estimate after a log-scale bias correction?
- **Secondary question:** can calibrated prediction intervals be attached to either prediction?

**Method.** We ran three studies with the same primary question and contrast, each under its own protocol. Each protocol was locked and hash-recorded before any outcome on its dataset was computed.

The datasets were public:

| Study | Dataset | Units | Test units |
|---|---|---|---|
| 2 | SiP: one UK company, 2004–2014 | tasks | 1,808 |
| 3 | CESAW: four organisations using the Team Software Process, 2008–2017 | person-task rows | 51,729 |
| 4 | JOSSE: open-source Jira issues, 2004–2019 | issues whose estimate is verified from change histories to precede any logged work | 1,358 |

The comparison:
- **Design.** Every study used rolling-origin evaluation in which models learn only from outcomes known at each origin.
- **Conditions,** scored on identical units:
  - A: the raw estimate;
  - A\*: an ordinary-least-squares calibration of log actual on log estimate;
  - B: ML on task context only;
  - C: ML on context plus the estimate.
- **Added in Study 4:** a median-regression calibration, and a rule that chooses between the raw and calibrated estimates by validation. Both tested hypotheses raised by Study 3.
- **Intervals** were built by split conformal prediction and conformalised quantile regression (CQR) on the log scale.

**Results.**
- **Primary contrast (C vs A\*):**
  - SiP: no demonstrated difference, −0.05 h [−0.26, +0.18].
  - CESAW: C better by 0.09 h [+0.07, +0.12], about 7% of A\*'s error.
  - JOSSE: no demonstrated difference, +0.27 h [−0.94, +1.39].
- **Does C improve on the best simple use of the estimate?** In none of the three datasets:
  - In CESAW, the raw estimate beat C, because the calibration over-shrank large estimates.
  - In JOSSE, calibrating the large estimates captured almost all of C's gain over the raw estimate.
- **Whether calibration helps depends on the dataset.** It helped where large estimates were systematically too high (SiP; Apache issues in JOSSE). It hurt where estimates were median-unbiased (CESAW).
- **The validation-gated choice** beat the raw estimate on JOSSE by 3.9 h [+1.4, +8.3]. Median regression collapsed to the raw estimate, because 28% of issues logged exactly their estimate.
- **The estimate dominates.** It ranked first in permutation importance in every fit. Context alone (B) was clearly worse wherever the comparison was decisive.
- **Intervals.** Conformal intervals around calibrated estimates were about half as wide as those around the raw estimate. Their pooled coverage ranged from nominal (SiP) to 5–7 points under (JOSSE). Coverage depended on estimate size, year and organisation in different ways in each dataset.

**Conclusion.**
- Across three datasets, task context added little or nothing beyond the recorded estimate.
- A two-parameter calibration helped or hurt depending on the dataset, and choosing it by validation on local history was a safe default.
- Evaluations of ML estimators should include both the raw and the calibrated estimate as baselines, and should report interval coverage by estimate size and over time.

**Keywords:** software effort estimation; expert estimation; calibration; conformal prediction; prediction intervals; temporal validation; prespecified analysis; replication.

---

## 1. Introduction

Effort estimates for software tasks are routinely produced by the people who will do the work. Expert judgement remains the dominant estimation practice in industry, and a long line of research asks whether formal models can do better [Jørgensen 2004 ✓; Jørgensen 2007 ✓; Sarro et al. 2022 ✓].

Comparisons between ML estimators and recorded estimates often have one or more of the following features:
- they use the raw estimate as the baseline;
- they omit the estimate from the model;
- they evaluate with random cross-validation that ignores when information became available.

Each choice can flatter the model:
- A raw estimate carries systematic bias, such as optimism or rounding, that even a two-parameter regression removes. A model that "beats the expert" may only be removing that bias.
- Dropping the estimate discards the single most informative input.
- Random splits allow the model to learn from tasks completed after the one being predicted.

We ask a narrower question, which we think is more useful in practice: **once the recorded estimate has been bias-corrected, does task context recorded at estimation time add predictive accuracy?** We also ask whether calibrated prediction intervals can be attached to these predictions.

A single dataset cannot answer this in general, because estimation practice, recording practice and bias patterns differ between organisations. We therefore ran the same comparison on three public, dated, task-level datasets with different origins:
- **SiP:** one commercial company, where actual hours were booked daily [Jones & Cullum 2019 ✓].
- **CESAW:** four organisations following the Team Software Process, whose plans could be revised during work [Jones & Nichols 2021 ✓].
- **JOSSE:** open-source Jira issues [Alhamed & Storer 2022 ✓]. Change histories allowed us to verify, issue by issue, that the estimate was recorded before any work was logged and never changed afterwards.

The studies were run in sequence, each under a protocol locked before any outcome on its dataset was computed. Hypotheses raised by one study's post hoc analysis were tested prospectively in the next.

The contributions are:
1. **Three prespecified rolling-origin comparisons.** They compare the raw estimate, a calibrated estimate, context-only ML and context-plus-estimate ML, scored on identical units with paired inference. Each was gated by an integrity run before any result could be seen.
2. **A consistent negative result for task context.** In no dataset did ML with context beat the best simple use of the estimate. Where C beat the calibrated estimate (CESAW), the raw estimate beat both.
3. **Evidence that the value of calibration depends on the dataset.** We explain it by the shape of the actual-to-estimate ratio. We also give a prospective test of a validation-gated choice between the raw and calibrated estimates.
4. **A comparison of log-scale split conformal and CQR intervals across three datasets.** Pooled coverage hid size, time and organisation effects that differed between datasets, so no single interval method was best everywhere.
5. **An issue-level timing audit of a public Jira dataset.** It shows how far exported field values differ from their values when the estimate was set. We also give an open, tested pipeline for all three studies.

## 2. Background and related work

### 2.1 Expert estimates versus formal models

Jørgensen reviewed sixteen studies comparing expert judgement with formal effort models [Jørgensen 2007 ✓]. Expert estimates were more accurate on average in ten of them. Two conditions favoured experts:
- models that were not calibrated to the organisation using them;
- context known to the experts but not captured by the model.

In the four studies that combined judgement and a model, the combination was about as accurate as the best single method. An earlier review found expert estimation to be the most common strategy in software projects, with no substantial evidence that models are generally better [Jørgensen 2004 ✓]. Expert-stated 90% prediction intervals have been reported to contain the actual effort only 60–70% of the time (Jørgensen, Teigen et al. 2004, as cited in [Jørgensen 2007 ✓]).

On JOSSE, Alhamed and Storer compared text-based ML classifiers with the recorded estimates, after grouping effort into time categories from one hour to two weeks [Alhamed & Storer 2022 ✓]. On nine JOSSE projects, the recorded estimates scored a higher mean F-score than the best ML model (0.70), and the difference was statistically significant (ANOVA, p = 0.046). The paper's abstract describes the two as similar.

Our design takes up both of Jørgensen's conditions. A\* is calibrated to the organisation. Condition C gives a model the estimate together with the recorded context, to test whether that context adds information.

### 2.2 Correcting expert estimates statistically

Several lines of work adjust an expert's estimate rather than replace it:
- **Regression toward the mean (RTM).** Jørgensen, Indahl and Sjøberg proposed adjusting analogy-based estimates toward the productivity of average projects, and found indications that this improves accuracy [Jørgensen, Indahl & Sjøberg 2003 ✓]. They also report that professionals' estimates are already RTM-adjusted to some extent.
- **Learning From Mistakes (LFM).** LFM learns to predict the type, severity and magnitude of experts' past misestimates, then uses those predictions to adjust new estimates [Sarro, Moussa, Petrozziello & Harman 2022 ✓]. On 402 industrial projects, it beat random guessing, the experts and traditional machine learners in 31 of 36 cases.
- **Concurrent preprint on JOSSE (not peer reviewed).** Liu & Liu compare three ways of correcting recorded estimates on 4,294 Jira maintenance tasks from 217 projects, the same eligible JOSSE issues as our population S1 (§4.1): contextual correction, two-parameter local calibration, and direct regression [Liu & Liu 2026 ✓]. In their two prespecified primary comparisons, the contextual model did not establish lower MAE than calibration on held-out projects or on a sequential split.
- **Combining estimators.** On four public project datasets, a recent preprint found no combination gain that was statistically distinguishable from zero once the overlap between repeated splits was accounted for [Ihsine & Ihsine 2026 ✓]. In the one dataset with a recorded human estimate, equal-weight combination was significantly worse than the human estimate alone (mean test log-MAE 0.455 against 0.239).

A\* is the simplest member of this family: a two-parameter log-linear correction fitted on the organisation's own history. Its slope below 1 makes it an RTM-type adjustment of the estimate itself.

Relative to this work, we add three things:
- the test of whether *any* model that also uses recorded context beats that minimal correction, in time order and under locked protocols, on three datasets;
- a test of whether the correction should be applied at all;
- for JOSSE, the restriction to issues whose estimate is verified to precede the work.

### 2.3 Simple baselines

Effort-estimation research has repeatedly found that sophisticated models fail to beat simple baselines:
- Whigham, Owen and MacDonell proposed an automatically transformed linear model (ATLM) as the baseline for all future model comparisons [Whigham et al. 2015 ✓].
- Sarro and Petrozziello proposed a linear-programming baseline, LP4EE, and argued that every new proposal must be benchmarked against accurate and robust baselines [Sarro & Petrozziello 2018 ✓].
- In agile story-point estimation, a deep-learning model trained on issue titles and descriptions beat mean, median and random-guess baselines on 23,313 issues from 16 open-source Jira projects, with a split by creation time [Choetkiertikul et al. 2019 ✓]. It was significantly better in 45 of 48 comparisons. A replication found that this estimator, Deep-SE, beat the median baseline with statistical significance in only 8 of 42 cases [Tawosi, Moussa & Sarro 2023 ✓].

The calibrated estimate plays the same role for estimate-based prediction that these baselines play for size-based prediction.

### 2.4 Time-aware evaluation

**Chronological evaluation.**
- Chronological splits restrict training data to projects completed before the one being predicted. Moving-window studies give mixed evidence on whether recent data alone predicts better [Lokan & Mendes 2014 ✓].
- Using COCOMO and NASA data, Nguyen et al. found that, given enough calibration data, recently completed projects within short windows gave more accurate estimates than all historical data [Nguyen et al. 2019 ✓].
- Bosu, MacDonell and Whigham argue that models should be built only from projects already completed, preferring recent ones [Bosu et al. 2020 ✓].

**Change over time.** Minku and Yao frame effort estimation as learning in a non-stationary environment, where past models can become more or less useful over time [Minku & Yao 2017 ✓]. In forecasting, Tashman recommends rolling-origin evaluation with recalibrated coefficients and multiple test periods [Tashman 2000 ✓].

**Our design.** All three studies use rolling origins with an explicit rule that only labels known by each origin may be used.

**Field values that change.** Jira keeps a change history for every issue, and public Jira instances expose it through their API. One collection from 16 public Jira instances holds 2.7 million issues and 32 million recorded changes [Montgomery, Lüders & Maalej 2022 ✓]. Fields such as type, priority and the estimate can be edited after work begins. A model trained on exported values can therefore see information that did not exist when the estimate was made. Study 4 rebuilds each field's value at the moment the estimate was set.

### 2.5 Accuracy measures

Kitchenham et al. showed that MMRE and pred(25) measure the spread and kurtosis of the ratio estimate/actual, not accuracy as such, and that MMRE favours prediction systems that minimise overestimates [Kitchenham et al. 2001 ✓]. Shepperd and MacDonell show that MMRE is biased toward prediction systems that under-estimate [Shepperd & MacDonell 2012 ✓].

We therefore use absolute error in hours as the primary loss, and absolute log error as a key secondary loss. §5 and §6 show that the two can rank the conditions differently.

### 2.6 Prediction intervals and conformal prediction

**Split conformal prediction** gives finite-sample marginal coverage under exchangeability [Vovk, Gammerman & Shafer 2005 ✓; Lei et al. 2018 ✓].
- **CQR** combines conformal prediction with quantile regression so that interval width adapts to heteroscedasticity [Romano, Patterson & Candès 2019 ✓].
- **Mondrian conformal predictors** calibrate separately within categories of a taxonomy, giving validity within each category [Vovk, Gammerman & Shafer 2005 ✓, §4.5].
- **Interval score.** We evaluate intervals with the interval score, which rewards narrow intervals and penalises misses [Gneiting & Raftery 2007 ✓].

**In effort estimation,** conformal predictors built on ridge regression were proposed early on and evaluated on the COCOMO, Desharnais and ISBSG datasets [Papadopoulos, Papatheocharous & Andreou 2009 ✓]. Bayesian and synthetic-bootstrap interval methods have also been studied [Song, Minku & Yao 2019 ✓]. Model-based intervals nevertheless remain rare in effort-estimation evaluations.

**Two caveats apply here.** Coverage is marginal, not conditional. Time-ordered data also break exchangeability. §5.5 shows both effects in all three datasets.

### 2.7 The three datasets and earlier analyses

**SiP** was released with an analysis by the company's director and an external analyst [Jones & Cullum 2019 ✓]. That analysis is in-sample and explanatory; the authors state that prediction was not their aim. Its main findings:
- A log–log fit gives HoursActual ≈ 1.1 × HoursEstimate^0.87, explaining over 70% of the variance.
- Small estimates tend to be exceeded, and larger estimates are biased toward overestimation.
- Project, developer and team-size effects improve in-sample fit only modestly.
- About 90% of tasks were estimated and started on the same day.
- Actuals were entered at the end of the day, with seven hours to account for each day.

A later blog analysis of 8,252 unique tasks reported that 37% of estimates exactly equal the actual [Jones 2022 ✓].

**CESAW** contains plan and time-log records from organisations that used the Team Software Process with the Process Dashboard tool [Jones & Nichols 2021 ✓; Nichols 2019]. The recorded plan is the tool's last value for each plan item, so it may include corrections made after work began. Study 3's claim is therefore about calibrating *recorded* plans.

**JOSSE** collects Jira issues from Apache, JBoss and Spring projects [Alhamed & Storer 2022 ✓; Alhamed & Storer 2022, dataset]. Its authors report 16,979 issues with logged effort, of which 4,327 also carry an estimate. The estimate is Jira's Original Estimate, and actual effort is the time logged against the issue. The estimator's identity is not recorded. The authors call the estimates expert estimates, but community members they contacted reported no particular estimation procedure.

The dataset authors also checked the issues' activity logs and reported that none showed the estimate field changing after time was logged [Alhamed & Storer 2022 ✓]. Our issue-level audit used the Original Estimate field and the earliest work event of any kind. It classified 54 issues as estimated, or re-estimated, after work began (§4.1). The two checks differ in the field and events they use.

Liu & Liu analysed all 4,294 issues that have both an estimate and logged time, without checking when each estimate was set [Liu & Liu 2026 ✓]. They found local calibration more accurate than the raw estimate. Our population S1 is therefore a replication with a known direction. Study 4's confirmatory value lies in its timing-verified primary population and in the two prespecified hypotheses from Study 3.

**Size-dependent bias and how it is measured.** Judgement research often reports that small tasks are overestimated and large ones underestimated. Halkjelsvik and Jørgensen question this finding, because it can partly be a statistical artefact of random error [Halkjelsvik & Jørgensen 2012 ✓]. The direction of the artefact depends on how tasks are grouped:
- grouping by *actual* size makes large tasks look underestimated;
- grouping by *estimated* size, as we do, makes large estimates look like overestimates, even with no systematic bias.

For prediction this does not matter, because the estimate is what is known in advance. It does mean the size patterns in §5.6 should not be read as evidence about how people estimate.

### 2.8 Relation to Study 1

A companion study (Paper A) benchmarks retrospective effort models and intervals on small public project-level datasets, where the timing of predictors cannot be verified. The present studies differ in four ways:
- task-level data;
- dated records;
- a planning-time prediction contract;
- a calibrated-estimate baseline.

Their results do not depend on Paper A's.

## 3. Research questions

| RQ | Question | Role |
|---|---|---|
| RQ1 | How accurate is the recorded estimate, raw (A) and bias-corrected (A\*)? | Descriptive |
| RQ2 | How accurate is ML using only task context recorded at estimation time (B)? | Descriptive |
| RQ3 | Does ML using context plus the estimate (C) predict more accurately than the calibrated estimate (A\*)? | **Primary hypothesis, tested separately in each study** |
| RQ4 | What coverage, width and interval score do split-conformal, CQR and uncorrected quantile intervals achieve, overall and by estimate size? | Descriptive |
| RQ5 | How does accuracy change with less training history, and across test periods? | Descriptive |
| RQ6 | (Study 4) Does median-regression calibration (A_med) beat A\*? Does a validation-gated choice among A, A\* and A_med (A_gate) beat the raw estimate? | Key secondary hypotheses from Study 3 |
| RQ7 | Do the answers to RQ1–RQ4 agree across the three datasets? | Cross-study, descriptive |

## 4. Method

The three studies share a design. Table 1 lists where they differ, and §4.1–§4.7 give the details.

| | Study 2 (SiP) | Study 3 (CESAW) | Study 4 (JOSSE) |
|---|---|---|---|
| Source | One UK software company | Four TSP organisations | Apache and JBoss open-source Jira projects |
| Licence | CC BY-NC-ND 4.0 | CC BY 4.0 | CC BY 4.0 |
| Unit | Task (developer rows collapsed) | Person-task row | Issue |
| Population | 8,023 tasks, 18 projects | 57,816 rows, 39 projects, 244 people | P: 1,775 timing-verified issues (of 4,294 estimated), 153 projects |
| Estimate | Developer estimate, recorded no later than the start date | Recorded plan, possibly revised during work | Original Estimate, verified set before the first logged work and never changed afterwards |
| Context predictors | Project, category, subcategory, raiser, assignee | Organisation, project, team, person, phase, process | Family, project, issue type, priority, component count, sub-task flag (values at the estimate time) |
| Origins | Annual, test years 2010–2014 (5) | Quarterly, 2012Q1–2017Q2 (22) | Annual, test years 2008–2019 (12) |
| Calibration set | Units estimated in the previous year | Units started in the previous quarter | The 300 most recent completed issues |
| Test units | 1,808 | 51,729 | 1,358 |
| Primary CI | Row bootstrap within year (cluster bootstrap as robustness) | Cluster bootstrap, project × quarter (116 clusters) | Cluster bootstrap, project × year (219 clusters) |
| Extra conditions | — | — | A_med, A_gate |
| Sensitivities | 6 | 9 | 10 |
| Protocol locked | 2026-12-06 | 2026-12-07 (2 amendments) | 2026-12-09 (1 amendment) |

*Table 1. Design of the three studies.*

### 4.1 Data

**Common rules.**
- Every data file was verified by SHA-256 hash at every run.
- Raw data were kept out of the repository. Only code, configuration, protocols and aggregate results are published, and no per-unit rows.
- Predictions are made at the moment the estimate is recorded. Predictors are limited to fields known by then.
- Free text, person-level performance fields and all completion information were excluded from the predictors. Completion dates were used only to decide which outcomes were known at each origin.

**SiP** [Jones & Cullum 2019 ✓; SiP repository, commit `fed32c65`].
- **Unit:** the task. Multi-developer tasks were collapsed to one record; task-level fields were verified to be identical across rows.
- **Target and baseline:** total actual hours, and the developer's estimate in hours.
- **Population:** starting from 10,266 tasks, we kept completed statuses (8,175), required a start date (8,067), and required the estimate to be recorded no later than the start date (8,023).
- **Predictors:** project, category, subcategory, raiser and assignee.

**CESAW** [Nichols 2019; Jones & Nichols 2021 ✓].
- **Unit:** a person-task row: one person's plan and logged time for one plan item.
- **Target and baseline:** logged minutes and planned minutes, converted to hours.
- **Population:** from 61,817 rows, we kept rows with positive plan (61,125), start and completion present (59,736), start year from 2008 (59,735), start no later than completion (58,125), phase present (58,124) and organisation known (57,816).
- **Predictors:** organisation, project, team, person, development phase and process name, all categorical.
- **Timing caveat:** a Gate 2 audit found that recorded plans can be edited after work begins. The comparison of B with A or A\* may therefore be biased against B, and the same revision would favour A over C.

**JOSSE** [Alhamed & Storer 2022, dataset v1.0].
- **Population.** We read the 24 raw Jira exports (21,645 issues) and kept issues with a positive Original Estimate and positive Time Spent: 4,294 issues from 217 projects (Apache 1,164; JBoss 2,123; Spring 1,007).
- **Change histories.** For each eligible issue, we retrieved its change history from the public Apache and Red Hat Jira APIs, ignoring events after the issue's export time. We then classified the timing of its estimate:
  - **Class A (primary population P, 1,775 issues):** a complete history, an estimate set before the first logged work, and no change to it at or after that work. "First work" is the earliest work-log start or time-spent event.
  - **Class C (54 issues):** the estimate was set or changed after work began.
  - **Unverified:** no history could be retrieved. This covers Spring, which has no public history in the dataset's source, and the JBoss projects that Red Hat has since archived (1,441 issues returned "not found").
- **Two secondary populations:**
  - S1: all 4,294 estimated issues (Liu & Liu's population);
  - S2: the 1,843 issues with a complete history.
- **Values at the estimate time.** For Class A issues, the estimate, type, priority and component count were rebuilt as they stood when the estimate was set. 318 of 1,775 Class A issues had at least one of these values changed before the export, including 132 whose estimate was later edited. All other issues use the exported values.
- **Predictors:** repository family, project key, issue type, priority, component count and a sub-task flag.

### 4.2 Evaluation design

**Rolling origins.** In every study, models are refitted at each origin from units whose outcome was known by the origin. Test units never enter fitting, tuning or calibration.

| Study | Origin | Fit set | Calibration set | Test set |
|---|---|---|---|---|
| SiP | 1 January of year Y | Estimated before Y−1, completed before the origin | Estimated in Y−1, completed before the origin | Estimated in Y |
| CESAW | First day of quarter Q | Started before the previous quarter, completed before the origin | Started in the previous quarter, completed before the origin | Started in Q |
| JOSSE | 1 January of year Y (UTC) | Rest of the training pool | The 300 pool issues with the latest estimate time (ties by issue key) | Class A issues whose estimate was set in Y |

For JOSSE, the training pool is all eligible issues resolved before the origin whose estimate time is also before the origin (Amendment 1, §4.7). It deliberately includes unverified issues, so that calibration sets stay large. Sensitivity 4 trains on Class A issues only.

**Set sizes.**
- **SiP:** fit sets of 5,919–7,379 tasks; calibration 292–418; test 283–424 per year.
- **CESAW:** fit sets of 4,704–54,845 rows; calibration 947–5,896; test 1,042–6,339 per quarter. From 2015Q2 onward only one organisation is tested.
- **JOSSE:** fit sets of 428–3,875 issues; calibration 300; test 42–342 per year. 987 of the 1,358 P test issues come from projects absent from the fit set.

### 4.3 Conditions

| Condition | Inputs | Model |
|---|---|---|
| A | Estimate | The estimate itself |
| A\* | Estimate | OLS of log actual on log estimate; prediction = exp(fitted value) |
| A_med (Study 4) | Estimate | Linear median regression of log actual on log estimate [Koenker & Bassett 1978] |
| A_gate (Study 4) | Estimate | Per origin, chooses A, A\* or A_med by lowest mean MAE over three expanding-window inner folds; ties go to the simpler rule |
| B | Context predictors | Selected ML model |
| C | Context predictors + log estimate | Selected ML model |

*Table 2. Conditions.*

**Fitting and back-transformation.** A\*, A_med, B and C were fitted on log hours and back-transformed by exponentiation, with no smearing correction.

**Model selection for B and C.** At each origin, B and C were selected separately, inside the fit set:
- **Candidates:** ridge regression [Hoerl & Kennard 1970], random forests [Breiman 2001] and gradient boosting [Friedman 2001], over a small fixed grid.
- **Validation:** a three-fold expanding-window split ordered by estimate time, scored on back-transformed MAE.
- **Encoding:** categorical inputs were one-hot encoded. Categories seen fewer than 10 times, or never seen, were mapped to an "infrequent" level.
- **Gradient boosting:**
  - Study 2 used scikit-learn's exact implementation.
  - Studies 3 and 4 used its histogram implementation, under Study 3's Amendment 1, made for runtime.
  - Study 3 also used a reduced random-forest grid (its Amendment 2).
- **Implementation:** Python 3.13.7 with scikit-learn 1.9.1 [Pedregosa et al. 2011], NumPy 2.5.5, pandas 3.1.2 and SciPy 1.18.1 in all three studies.

**Why A_med and A_gate.** Study 3's post hoc analysis found that A\* hurt on CESAW. Its log-scale fit targets the geometric mean, which lay well below the median for large plans. Two hypotheses followed:
- a median-targeted calibration would avoid that loss (H-median: A_med beats A\*);
- a calibration applied only when it beats the raw estimate on local history would be safe (H-gate: A_gate beats A).

Study 4 prespecified both as key secondary endpoints.

### 4.4 Prediction intervals

Nominal levels were 80% and 90%. Three methods were used, all on the log scale:
- **Split conformal:** absolute log residuals on the calibration set, giving multiplicative intervals [ŷ·e^−q, ŷ·e^q], with q the ⌈(m+1)(1−α)⌉-th smallest score. This applies to every condition.
- **CQR:** linear quantile regression for A\* [Koenker & Bassett 1978], and gradient-boosting quantile models for B and C [Friedman 2001].
- **Uncorrected quantile regression:** the same quantile models without the conformal correction.

Intervals were evaluated by:
- empirical coverage (PICP);
- mean width (MPIW);
- width normalised by the fit-set median;
- the interval score [Gneiting & Raftery 2007 ✓].

### 4.5 Endpoints and inference

**Primary endpoint (each study).** The mean paired difference d̄ = mean(AE_A\* − AE_C) over the test units, where AE is absolute error in hours. Positive values favour C.

**Confidence interval.** A 95% percentile bootstrap with 10,000 resamples [Efron & Tibshirani 1993].
- **SiP:** resampling tasks within test years. Its (project × year) cluster bootstrap [Field & Welsh 2007] is reported as robustness.
- **CESAW and JOSSE:** the cluster bootstrap is primary. Clusters are (project × test period) cells, resampled within period. Both datasets have strong project effects, and CESAW has about 52,000 rows, so row-level intervals would be far too narrow.

**Decision rule.**
- C is "more accurate" if the lower bound exceeds 0.
- C is "less accurate" if the upper bound is below 0.
- Otherwise there is "no demonstrated difference".

A Wilcoxon signed-rank test [Wilcoxon 1945] is reported as descriptive support.

**Key secondary endpoints,** with Holm adjustment within each study [Holm 1979]:
- (a) AE_A − AE_C;
- (b) the A\* − C difference in absolute log error;
- (Study 4 only) (c) H-median, AE_A\* − AE_A_med; and (d) H-gate, AE_A − AE_A_gate.

**No adjustment across studies.** Each study answers the same question on its own data. We report them side by side and do not pool them (§5.7).

All other results are descriptive.

### 4.6 Sensitivity, training-size and explainability analyses

**Prespecified sensitivity analyses:**
- **Common to all studies:**
  - a project-grouped split that ignores time;
  - models fitted on raw hours;
  - test units from projects seen in training;
  - a fixed gradient-boosting learner without selection.
- **SiP:**
  - strict timing (estimate strictly before start);
  - two extra predictors.
- **CESAW:**
  - annual origins;
  - person-history features;
  - single-person items;
  - one organisation only;
  - an outcome-defined bound that removes test rows whose plan equals the actual.
- **JOSSE:**
  - completed work only;
  - no sub-tasks;
  - excluding issues whose first work came within an hour of creation;
  - Class-A-only training;
  - exported instead of reconstructed values;
  - Apache only.

**Training size.** Fit sets were subsampled to 75%, 50% and 25%, keeping calibration and test sets fixed. SiP used 10 seeds at all origins; CESAW 5 seeds at the six first-quarter origins; JOSSE 5 seeds at all origins.

**Explainability.** Permutation importance on test units was reported for B and C, with rank stability across origins. Extra model seeds were run as a diagnostic: 1–5 in SiP and JOSSE, 1–3 in CESAW.

### 4.7 Prespecification and result access

**Sequence.** Each protocol was locked before any estimate-versus-actual quantity had been computed on its dataset. Up to then, only counts, dates, field completeness and timing classes had been inspected. Its SHA-256 hash was committed to the project repository, and the pipeline checks it at every run. The locks and synthetic test suites were:

| Study | Locked | Synthetic-data tests |
|---|---|---|
| 2 | 2026-12-06 | 37 |
| 3 | 2026-12-07 | 34 |
| 4 | 2026-12-09 | 26 |

The tests cover:
- label-availability rules and set disjointness;
- unseen-category handling and conformal ranks;
- pairing of conditions and determinism;
- the result-access gate;
- for JOSSE, UTC conversion and the value reconstruction.

**Result access** was gated in two steps:
1. An *integrity run* fitted all models but wrote only counts, model choices, warnings and validity checks.
2. Only after it passed could a *full run* compute outcomes, and only with an identical fingerprint: data hashes, protocol hash, configuration hash, clean code commit and component list.

In Studies 3 and 4, the integrity and full runs produced byte-identical model selections and calibration ranks. Study 2's record does not include that comparison.

**Amendments.** All were dated, recorded in the lock records and made before any model run on that dataset:
- **Study 3, Amendment 1:** histogram gradient boosting, because the exact implementation projected to about 500 hours of runtime.
- **Study 3, Amendment 2:** the reduced random-forest grid, pre-agreed in the protocol as the runtime fallback.
- **Study 4, Amendment 1:** the training pool also requires the estimate time to precede the origin. Without it, 33 issues whose estimate was recorded after resolution could have been both training and test units at one origin.

Study 2 had no amendments. Each full run was executed once. Study 3's full run was stopped once and resumed from its checkpoints.

**Not prespecified.** Analyses added after results were seen are reported in §5.6 and labelled post hoc. Studies 3 and 4 were designed with knowledge of the earlier studies' results. This is how H-median and H-gate arose, and it is why each study's confirmatory claim rests only on its own locked protocol.

## 5. Results

### 5.1 Accuracy of the conditions (RQ1, RQ2)

| Dataset | Condition | MAE (h) | RMSE (h) | MdAE (h) | Mean abs. log error |
|---|---|---|---|---|---|
| SiP (n = 1,808) | A — raw estimate | 4.62 | 21.24 | **0.50** | **0.42** |
| | A\* — calibrated estimate | **4.19** | **13.34** | 0.56 | 0.45 |
| | B — ML, context only | 6.23 | 17.99 | 1.49 | 0.93 |
| | C — ML, context + estimate | 4.24 | 13.50 | 0.57 | 0.46 |
| CESAW (n = 51,729) | A | **1.21** | **3.59** | 0.33 | **0.75** |
| | A\* | 1.37 | 4.06 | 0.35 | 0.79 |
| | B | 1.69 | 4.68 | 0.52 | 1.03 |
| | C | 1.28 | 3.88 | **0.33** | 0.77 |
| JOSSE P (n = 1,358) | A | 14.63 | 53.83 | **1.67** | 0.88 |
| | A\* | 10.06 | **36.09** | 2.04 | 0.86 |
| | A_med | 14.63 | 53.83 | **1.67** | 0.88 |
| | A_gate | 10.69 | 37.63 | 2.00 | 0.86 |
| | B | 11.24 | 50.09 | 2.92 | 1.15 |
| | C | **9.79** | 46.83 | 1.86 | **0.85** |

*Table 3. Pooled test accuracy. CESAW's MdAE is 0.333 h for A and 0.326 h for C.*

**Calibration fits.** A\*'s log-scale slope was below 1 at every origin in every dataset:
- SiP: 0.885–0.890;
- CESAW: 0.81–0.93;
- JOSSE: 0.80–0.83.

So A\* always shrinks large estimates. Whether that helps depends on the data (§5.6).

**Mean versus typical-task accuracy.** In SiP and JOSSE, calibration lowered mean and squared error relative to the raw estimate, while the raw estimate kept the lowest median error. In CESAW the raw estimate was best on mean, squared and log error.

**A_med is the raw estimate in JOSSE.** At all 12 origins, median regression returned intercept 0 and slope 1. 27.7% of P test issues logged time exactly equal to their estimate, and training data are similar. So the conditional median of the log ratio is exactly zero, and the linear-programming solution passes through those points.

**B.** Without the estimate, context-only ML was clearly worse than A\* in SiP and CESAW:
- SiP: −2.04 h [−2.43, −1.66];
- CESAW: −0.32 h [−0.35, −0.29].

In JOSSE it was not distinguishable from either A or A\* on MAE, and much worse on log error (1.15 against 0.86).

### 5.2 Primary result (RQ3)

| Dataset | d̄ = mean(AE_A\* − AE_C), h | 95% CI (primary) | Row-level 95% CI | Wilcoxon p | Decision |
|---|---|---|---|---|---|
| SiP | −0.047 | [−0.264, +0.178] (row) | — | 0.070 | No demonstrated difference |
| CESAW | **+0.093** | [+0.070, +0.118] (cluster) | [+0.085, +0.102] | — | **C more accurate** |
| JOSSE P | +0.267 | [−0.943, +1.389] (cluster) | [−0.773, +1.072] | 0.001 | No demonstrated difference |

*Table 4. Primary contrast. Positive favours C. SiP's cluster bootstrap over 49 clusters gives [−0.270, +0.185].*

**Each primary result was robust to model seed:**
- SiP, five seeds: −0.097 to −0.089;
- CESAW, three seeds: +0.093 each;
- JOSSE, five seeds: +0.22 to +0.31.

The decision was the same for every seed.

**JOSSE's Wilcoxon test.** It is significant (p = 0.001), while the mean difference is not. The two test different quantities: the Wilcoxon test detects a shift in the typical paired difference, and the primary endpoint is the mean. They point the same way (C slightly ahead) but disagree on whether the gain is established.

### 5.3 Key secondary endpoints

| Dataset | Contrast (positive favours second) | Loss | Estimate | 95% CI | Holm p |
|---|---|---|---|---|---|
| SiP | A vs C | absolute error (h) | +0.38 | [−0.25, +1.22] | 0.35 |
| | A\* vs C | absolute log error | −0.006 | [−0.014, +0.003] | 0.35 |
| CESAW | A vs C | absolute error (h) | **−0.069** | [−0.093, −0.045] | < 0.0001 |
| | A\* vs C | absolute log error | +0.022 | [+0.002, +0.039] | 0.031 |
| JOSSE P | A vs C | absolute error (h) | **+4.83** | [+1.52, +10.08] | 0.003 |
| | A\* vs C | absolute log error | +0.007 | [−0.018, +0.035] | 0.56 |
| | A\* vs A_med (H-median) | absolute error (h) | **−4.57** | [−9.10, −1.93] | < 0.001 |
| | A vs A_gate (H-gate) | absolute error (h) | **+3.94** | [+1.43, +8.26] | < 0.001 |

*Table 5. Key secondary contrasts. CIs are row-level for SiP and cluster for CESAW and JOSSE.*

**C against the raw estimate:**
- **SiP:** no demonstrated difference. The signed-rank test is strongly significant (p ≈ 4 × 10⁻¹⁷) in favour of the raw estimate, while the mean difference favours C. The raw estimate is closer on a typical task, and C's mean advantage comes from shrinking the raw estimate's largest misses.
- **CESAW:** the raw estimate is more accurate than C. C's primary win over A\* is therefore a win over a calibration that hurt.
- **JOSSE:** C is more accurate than the raw estimate by 4.8 h, about a third of the raw estimate's MAE.

**H-median is refuted.** A\* beat A_med by 4.6 h. Because A_med equals A in JOSSE, this is the same as A\* beating the raw estimate.

**H-gate is supported.** A_gate beat the raw estimate by 3.9 h. It chose A\* at 10 of 12 origins, A_med at 2008 and A at 2009. Its MAE (10.69 h) was 0.6 h worse than always using A\* (10.06 h). The two early origins, with small training sets, cost it that difference.

**Populations S1 and S2 (JOSSE, descriptive).**

| Population | Test issues | C vs A\* | C vs A | A_gate vs A |
|---|---|---|---|---|
| P (timing-verified) | 1,358 | +0.27 [−0.94, +1.39] | +4.83 [+1.52, +10.08] | +3.94 [+1.43, +8.26] |
| S1 (all estimated) | 3,512 | +0.17 [−0.30, +0.61] | +1.75 [+0.43, +3.69] | +1.36 [+0.36, +2.88] |
| S2 (complete history) | 1,395 | +0.24 [−0.94, +1.36] | +4.40 [+1.18, +9.49] | +3.56 [+1.07, +7.65] |

The pattern is the same in all three populations. Restricting to timing-verified issues did not change the conclusions. S1 replicates the direction Liu & Liu reported: calibration beats the raw estimate, and context does not beat calibration.

### 5.4 Sensitivity analyses

| Dataset | Analysis | n | C vs A\* (h) | 95% CI |
|---|---|---|---|---|
| SiP | Primary | 1,808 | −0.05 | [−0.26, +0.18] |
| | Strict timing | 25 | −1.99 | [−3.88, −0.34] |
| | Project-grouped | 8,023 | +0.05 | [−0.01, +0.11] |
| | Raw-hours models | 1,808 | +0.74 | [+0.46, +1.05] |
| | Extended predictors | 1,808 | −0.07 | [−0.29, +0.15] |
| | Seen projects | 1,318 | +0.01 | [−0.21, +0.27] |
| | Fixed learner | 1,808 | −0.00 | [−0.19, +0.20] |
| CESAW | Primary | 51,729 | +0.093 | [+0.070, +0.118] |
| | Annual origins | 51,738 | +0.063 | [+0.035, +0.092] |
| | Project-grouped | 57,816 | +0.103 | [+0.073, +0.132] |
| | Raw-hours models | 51,729 | +0.045 | [+0.036, +0.054] |
| | History features | 51,729 | +0.116 | [+0.089, +0.145] |
| | Seen projects | 26,810 | +0.122 | [+0.096, +0.149] |
| | Fixed learner | 51,729 | +0.082 | [+0.063, +0.103] |
| | Single-person items | 36,358 | +0.101 | [+0.071, +0.133] |
| | Organisation A only | 22,779 | +0.155 | [+0.139, +0.173] |
| | Plan = actual removed (bound) | 47,323 | +0.076 | [+0.055, +0.098] |
| JOSSE P | Primary | 1,358 | +0.27 | [−0.94, +1.39] |
| | Completed only | 1,282 | +0.23 | [−1.19, +1.51] |
| | No sub-tasks | 1,161 | +0.40 | [−0.82, +1.51] |
| | Not logged at creation | 1,127 | +0.10 | [−1.33, +1.34] |
| | Class A training only | 1,358 | +0.16 | [−0.67, +0.83] |
| | Exported values | 1,358 | −0.13 | [−1.72, +1.07] |
| | Raw-hours models | 1,358 | +0.36 | [−2.04, +2.40] |
| | Seen projects | 371 | +0.24 | [−0.99, +1.18] |
| | Fixed learner | 1,358 | +0.67 | [−0.83, +2.41] |
| | Project-grouped | 1,775 | +0.37 | [−0.10, +0.94] |
| | Apache only | 760 | +0.34 | [−1.80, +2.44] |

*Table 6. Sensitivity analyses (descriptive). Positive favours C.*

**Each study's primary decision held across its own sensitivities.** The exceptions have design explanations:
- **SiP strict timing** has only 25 test tasks, because nearly all SiP estimates share a date with the task start. It cannot inform the comparison.
- **SiP raw-hours models** favour C only because a straight-line calibration in hours is a weak baseline (A\* MAE 5.22 h).

**CESAW.** C beat A\* in every sensitivity. The raw estimate beat C in every sensitivity except the project-grouped design, where they tied (1.250 against 1.251 h).

**JOSSE.** Every interval spans zero, and C's MAE is lower in 9 of 10. The exported-values sensitivity, in which test issues carry their later-edited values, is the one exception.

### 5.5 Prediction intervals (RQ4)

| Dataset | Condition, method | 80%: PICP | 80%: MPIW (h) | 90%: PICP | 90%: MPIW (h) | 90%: interval score |
|---|---|---|---|---|---|---|
| SiP | A, split conformal | 0.81 | 13.7 | 0.91 | 26.1 | 38.7 |
| | A\*, split conformal | 0.81 | 10.4 | 0.91 | 18.0 | 31.6 |
| | C, split conformal | 0.81 | **9.5** | 0.91 | **15.8** | 32.2 |
| | C, CQR | 0.82 | 13.1 | 0.91 | 18.5 | 27.5 |
| | C, uncorrected QR | 0.77 | 12.6 | 0.89 | 17.6 | **27.1** |
| CESAW | A, split conformal | 0.79 | 5.89 | 0.89 | 10.54 | 13.30 |
| | A\*, split conformal | 0.78 | 3.51 | 0.89 | 6.00 | 10.50 |
| | C, split conformal | 0.78 | 3.78 | 0.88 | 6.40 | 11.08 |
| | C, CQR | 0.78 | 3.14 | 0.88 | 4.75 | 10.23 |
| | C, uncorrected QR | 0.77 | **3.00** | 0.87 | **4.47** | **10.22** |
| JOSSE P | A, split conformal | 0.74 | 64.6 | 0.83 | 118.4 | 153.2 |
| | A\*, split conformal | 0.74 | 29.9 | 0.83 | 50.8 | 75.4 |
| | A\*, CQR | 0.75 | 33.8 | 0.85 | 41.5 | 67.0 |
| | A\*, uncorrected QR | 0.72 | 27.2 | 0.82 | **30.2** | **65.0** |
| | C, split conformal | 0.73 | **22.7** | 0.84 | 40.0 | 88.6 |
| | C, CQR | 0.77 | 26.7 | 0.86 | 41.6 | 83.5 |

*Table 7. Pooled interval performance (selection; full tables in each study's Gate 5 record).*

**Width.** In every dataset, conformal intervals around the calibrated or model-based estimates were about half as wide as those around the raw estimate, with similar coverage. They also had better interval scores.

**Pooled coverage** depended on the dataset:
- **SiP:** nominal for the conformal methods.
- **CESAW:** 1–2.5 points under.
- **JOSSE:** 3–7 points under at 80% and 5–8 points under at 90%.

In JOSSE, the 300-issue calibration set mixes timing classes and families, while P's test issues are mostly Apache. Context-only B over-covered there (0.84 at 80%), with much wider intervals.

**The interval method with the best score also differed:**
- SiP: C's quantile intervals;
- CESAW: C's quantile intervals;
- JOSSE: A\*'s quantile intervals.

Uncorrected quantile regression scored well but under-covered in every dataset.

### 5.6 Post hoc descriptive analysis (not prespecified)

These analyses were added after each study's results were seen. Together they involve several hundred subgroup intervals without multiplicity adjustment. They are hypotheses, not findings.

**Where the gain over the raw estimate comes from** ([Figures 1a–c](#appendix-a-figures)).

| Estimate bin | SiP: A / A\* / C MAE | CESAW: A / A\* / C MAE | JOSSE: A / A\* / C MAE |
|---|---|---|---|
| ≤ 1 h | raw best | 0.47 / 0.48 / 0.48 | 1.24 / 1.26 / 1.30 |
| 1–4 h | raw best | 1.28–2.01 / 1.32–2.16 / 1.29–2.05 | 1.19–3.20 / 1.24–3.24 / 1.29–3.20 |
| 4–16 h | raw best | 3.32–5.34 / 3.84–6.92 / 3.45–5.90 | 4.36–6.26 / 4.54–7.05 / 4.53–6.89 |
| > 16 h | calibration helps | 8.77 / 14.58 / 12.90 | 52.17 / 32.53 / 31.45 |
| Share of test units > 16 h | 13% | 1% | 24% |

*Table 8. Accuracy by estimate size. SiP's exact values are in its Gate 6 record: raw lowest MAE in every bin up to 16 h; calibration helped only above 16 h.*

**Up to 16 h,** the raw estimate was as accurate as any model in all three datasets, and usually slightly better. Calibration mattered only for large estimates, and its sign there depended on the data:
- **SiP:** large estimates overran the outcome, with a median actual ÷ estimate of 0.77 above 16 h. Shrinking them helped.
- **CESAW:** plans were close to median-unbiased at every size, with a median ratio of 0.90–1.00. But the ratio was left-skewed, with a lower quartile near 0.5, so the geometric mean that log-OLS targets lay well below the median. A\* shrank large plans to about 0.47 × plan, and C to 0.61, where the median actual was 1.00 × plan. Calibration hurt.
- **JOSSE:** large estimates were usually far above the logged time, with a median ratio of 0.46 and a lower quartile of 0.08 above 16 h. The gain was concentrated in Apache: A − C was +8.5 h [+2.9, +18.0] for Apache and +0.15 h [−0.58, +1.30] for JBoss. Calibration helped.

**Exact matches.** The share of units whose actual equals the estimate was:
- SiP: 36%;
- CESAW: 8.5%;
- JOSSE: 28%.

In SiP and JOSSE the share was highest for small estimates (SiP 43–53% up to 4 h; JOSSE 42% at ≤ 1 h). This explains why the raw estimate has the lowest median error in those datasets: any adjustment moves these units away from their recorded value. It also explains why median regression in JOSSE returned the identity.

We cannot tell whether exact matches reflect accurate estimation or a practice of booking time to match the estimate. For SiP, actuals were entered at the end of the day with seven hours to account for [Jones & Cullum 2019 ✓], which makes booking plausible.

**Conditional coverage.**
- **SiP:** split-conformal intervals under-covered tasks above 16 h (about 61% at 80%) and over-covered small tasks. CQR reduced this, reaching 0.75–0.78 above 16 h.
- **CESAW:** split conformal was roughly flat across sizes. CQR under-covered large tasks (A\* 0.67 above 16 h). Coverage varied more by organisation (0.72–0.84 for C at 80%) and by quarter (0.63–0.84).
- **JOSSE:** coverage was lowest for estimates above 16 h (0.54–0.59 at 80%) and for Apache (0.67–0.69, against 0.81–0.82 for JBoss). Misses fell mainly below the lower bound: actual effort far less than predicted.

So the Study 2 recommendation to prefer CQR did not replicate. No interval method gave reliable conditional coverage everywhere.

**Training size and importance.**
- **Training size.** Reducing the fit set to 25% left A\* unchanged in all three datasets. C lost a little accuracy in SiP (4.24 → 4.39 h) and none in CESAW or JOSSE.
- **Importance.** In C, the log estimate ranked first in every fit in every dataset. The next context input added at most 0.28 h in SiP and 0.10 h in CESAW. In JOSSE, the ranks of the context inputs were unstable across years.

### 5.7 Across the three studies (RQ7)

| | SiP | CESAW | JOSSE P |
|---|---|---|---|
| Estimate | developer estimate, set no later than start | recorded plan, possibly revised | Original Estimate, verified before any work |
| MAE A / A\* / C (h) | 4.62 / **4.19** / 4.24 | **1.21** / 1.37 / 1.28 | 14.63 / 10.06 / **9.79** |
| C vs A\*, h (% of A\*'s MAE) | −0.05 (−1%) [−6%, +4%] | +0.09 (+7%) [+5%, +9%] | +0.27 (+3%) [−9%, +14%] |
| C vs A, h | +0.38 [−0.25, +1.22] | −0.07 [−0.09, −0.05] | +4.83 [+1.52, +10.08] |
| Best of A, A\* by MAE | A\* | A | A\* |
| Does C beat the better of A and A\*? | no demonstrated difference | no (A beats C) | no demonstrated difference |
| Median actual ÷ estimate above 16 h | 0.77 | 1.00 | 0.46 |
| Actual = estimate | 36% | 8.5% | 28% |
| Pooled 80% coverage (split conformal, A\* / C) | 0.81 / 0.81 | 0.78 / 0.78 | 0.74 / 0.73 |

*Table 9. The three studies side by side. Percentages divide the contrast and its CI bounds by A\*'s MAE. This scaling is post hoc and ignores uncertainty in the denominator.*

**What replicates:**
1. **The estimate carries nearly all the predictive information.** It ranked first in importance in every fit, and context alone (B) was clearly worse wherever the comparison was decisive. In no dataset did ML with context beat the better of the raw and calibrated estimates.
2. **Small estimates should be left alone.** Up to 16 h, no model improved on the raw estimate in any dataset.
3. **Intervals around a calibrated or model-based estimate are much narrower** than around the raw estimate, at similar coverage.

**What does not replicate:**
4. **Whether to calibrate.** A single log-linear correction helped where large estimates ran high (SiP, JOSSE) and hurt where they did not (CESAW). The sign is a property of each dataset's ratio distribution.
5. **The primary contrast itself.** C beat A\* only in CESAW, where A\* was the weaker baseline.
6. **Which interval method gives the best conditional coverage.**

## 6. Discussion

**The recorded estimate is the baseline to beat, and context barely moves it.**
- Across three datasets with different organisations, estimation practices and recording tools, a tuned ML model that saw the project, task type, people or phase never clearly beat the best simple use of the estimate.
- The importance results explain why. Once the estimate is known, the categorical context carries little additional information about effort. Without the estimate, context alone is far worse.
- This matches the long-standing finding that simple baselines are hard to beat in effort estimation (§2.3). It also agrees with Liu & Liu's result on the same JOSSE issues [Liu & Liu 2026 ✓].

**Calibration should be validated, not assumed.**
- If a study reports that ML "beats the expert" against the raw estimate, part of that gain may simply be bias correction. In JOSSE, C's 4.8 h advantage over the raw estimate was almost entirely matched by A\*.
- Bias correction is not always a gain, though. In CESAW, the same two-parameter model made predictions worse, because log-scale least squares targets the geometric mean. When the ratio of actual to estimate is left-skewed, that mean sits below the median, so the correction systematically under-predicts large tasks.
- A tool therefore cannot know in advance whether to apply a calibration. Study 4's prospective test of a validation-gated choice (A_gate) supports a simple rule: apply the calibration only if it beats the raw estimate on the team's own recent history. On JOSSE this kept most of the gain and cost 0.6 h at two early origins, where the history was short.
- Median regression was not the answer. With many exact matches it simply reproduced the raw estimate.

**Mean and typical-task accuracy disagree.**
- In SiP and JOSSE, calibration improved mean and squared error but worsened median error, and the raw estimate kept the lowest median error.
- Under a skewed effort distribution, the choice of loss changes the winner. The primary endpoint, absolute error in hours, weights large tasks heavily.
- Readers interested in typical-task accuracy will reach a different practical conclusion than readers interested in total hours.

**Intervals.**
- Log-scale conformal intervals around a calibrated estimate are simple, and much narrower than intervals around the raw estimate.
- Their pooled coverage, however, ranged from nominal to 7 points under. Coverage depended on estimate size (SiP, JOSSE), organisation and time period (CESAW), and family (JOSSE).
- Two causes recur: calibration sets that differ from the test units (in time, organisation or family), and multiplicative intervals that cannot adapt to how spread varies with size.
- Mondrian conformal prediction by estimate bin, organisation or family is the natural next step. Coverage should always be reported conditionally, not only pooled.

**Timing verification.**
- Restricting JOSSE to issues whose estimate verifiably preceded the work did not change the conclusions (P, S2 and S1 agree).
- Using exported field values instead of values at the estimate time also changed the primary contrast by less than its uncertainty.
- So in this dataset, timing leakage was not driving the results. Still, 18% of verified issues had a predictor or estimate edited after the estimate was set, and only the change history reveals that.

**Practical implications.** For an organisation with a history of estimates and actuals, a cheap and transparent tool is to:
1. keep the recorded estimate as the default prediction;
2. fit a log-linear calibration on its own history, and use it only where it beats the raw estimate in a rolling check, in practice mostly for large estimates;
3. attach a conformal interval, checking its coverage on recent history by estimate size and team;
4. flag large estimates and new projects, where both point predictions and intervals are least reliable.

ML on task context is not justified by these data.

## 7. Threats to validity

**Construct validity.**
- **Recorded, not measured.** Actual effort is recorded effort. High exact-match shares (SiP 36%, JOSSE 28%) suggest that some actuals may be bookings to the estimate rather than measurements. If so, error is understated for all conditions, most of all for the raw estimate.
- **Timing of the estimate.**
  - In SiP it is known only to the day. About 90% of estimates share a date with the task start [Jones & Cullum 2019 ✓].
  - In CESAW, plans may have been revised after work began, which favours the raw plan over every model.
  - In JOSSE, timing was verified from change histories retrieved in 2026, ignoring events after the 2019 export. A history could in principle have been altered in between; we found no sign of that.
- **Who estimated** is not recorded in JOSSE.

**Internal validity.**
- **Leakage controls:**
  - label-availability rules;
  - fitting and tuning inside each origin;
  - for JOSSE, rebuilding predictor values as they stood at the estimate time;
  - synthetic tests.
- **Limits of the controls.** The integrity-run gate and protocol hashes limit analytic flexibility. They cannot exclude choices made during protocol drafting, which was informed by counts, dates and timing classes but not by outcomes.
- **Sequential design.** Studies 3 and 4 were drafted with knowledge of the earlier studies' results. Each confirmatory claim rests on its own dataset only.
- **Single researcher.** All three studies were carried out by one researcher, with no external registration.

**Statistical conclusion validity.**
- Each study has one prespecified primary contrast. There is no adjustment across studies, and we do not pool them.
- Cluster bootstraps rest on unequal clusters: 49 in SiP, 116 in CESAW and 219 in JOSSE, many of them small.
- JOSSE's heavy-tailed errors (MAE 5–8 times MdAE) make its mean contrasts imprecise, with interval widths of about 2.3 h.
- Post hoc results are descriptive.

**External validity.**
- **Three datasets, all public, all historical (2004–2019).** One small company, four TSP organisations, and a set of open-source projects.
- **JOSSE's P is not a random sample.** It is a non-random subset: Apache plus the JBoss projects still public, without Spring. Public Jira instances also change: Montgomery et al. found two of their 16 instances gone between their May 2021 download and January 2022 update [Montgomery, Lüders & Maalej 2022 ✓]. Their 2021–2022 snapshot of the Red Hat Jira might still hold histories for the JBoss projects later archived, which a future analysis could use.
- **Scope.** The results say nothing about project-level estimation, story points, or organisations whose estimates are less informative.

## 8. Conclusion

On three public datasets, combining task context with the recorded estimate in a tuned ML model never predicted task effort clearly better than the best simple use of that estimate:
- **SiP:** C tied the calibrated estimate, −0.05 h [−0.26, +0.18].
- **CESAW:** C beat the calibrated estimate by 0.09 h, but lost to the raw plan by 0.07 h.
- **JOSSE:** on issues whose estimate verifiably preceded the work, C tied the calibrated estimate, +0.27 h [−0.94, +1.39].

The estimate carried almost all of the usable information. Calibration helped in two datasets and hurt in the third. A validation-gated choice between the raw and calibrated estimate was a safe default in a prospective test. Calibrated intervals were much narrower than intervals around the raw estimate, but their coverage depended on task size, time and organisation in ways that differed between datasets.

We encourage future evaluations to:
- compare against both the raw and the calibrated estimate;
- validate in time order, with predictor values as they stood when the estimate was made;
- report interval coverage conditional on estimate size and over time, not only pooled.

## Data, code and materials availability

**Code:** the pipelines, configurations, locked protocols, lock records with amendments, synthetic tests and all aggregate result records are in the EstiCalibre repository *[URL and archived DOI to be added]*.
- **Study 2:** protocol `docs/research/study2/Study2_SiP_Protocol_v1.0.md`, SHA-256 `590369d5…afe8c`; code `src/effort_estimation/study2/`.
- **Study 3:** protocol `docs/research/study3/Study3_CESAW_Protocol_v1.0.md`, SHA-256 `a22811a6…006e`; code `src/effort_estimation/study3/`.
- **Study 4:** protocol `docs/research/study4/Study4_JOSSE_Protocol_v1.0.md`, SHA-256 `03c19865…9170`; code `src/effort_estimation/study4/`. The scripts that retrieve change histories and derive the timing classes are in `scripts/study4/`.

**Data:** none of the three datasets is redistributed. They can be obtained from their sources:
- **SiP:** SiP Task Effort Estimation, 2019, Dr Stephen Cullum / Software in Partnership Limited, CC BY-NC-ND 4.0. https://github.com/Derek-Jones/SiP_dataset (commit `fed32c65`); Jones & Cullum (2019).
- **CESAW:** Nichols, W. R. (2019). CESAW Project Data Fact sheets. Carnegie Mellon University, CC BY 4.0. https://doi.org/10.1184/R1/9922697.v1; Jones & Nichols (2021).
- **JOSSE:** Alhamed, M., & Storer, T. (2022). JOSSE v1.0. Zenodo, CC BY 4.0. https://doi.org/10.5281/zenodo.7022735. Change histories come from the public Apache (issues.apache.org) and Red Hat (issues.redhat.com) Jira instances.

## Ethics

The studies use public datasets under their licence terms:
- People appear only as numeric identifiers in SiP and CESAW. No person field was used in JOSSE.
- No attempt was made to identify individuals.
- Change histories were retrieved from public endpoints at about one request per second, with a generic client name.
- Results are reported in aggregate only, with cells under 30 units suppressed.

## References

*Verification status, 2026-12-09.*
- ✓ means the full text was read from a local copy and the claim the draft cites it for was checked against it. DOIs come from Crossref, DataCite or the article itself.
- ◐ means the cited claim was checked only against the abstract. No source currently has this mark.
- ● marks a standard method reference, cited only for the method or software used. Its bibliographic details were confirmed via Crossref or the publisher page, but the full text was not re-read.
- Local copies of the PDFs are kept in `docs/research/References/`, which is git-ignored because of publisher copyright.

- Alhamed, M., & Storer, T. (2022). Evaluation of context-aware language models and experts for effort estimation of software maintenance issues. In *2022 IEEE International Conference on Software Maintenance and Evolution (ICSME)*, 129–138. https://doi.org/10.1109/ICSME55016.2022.00020 ✓
- Alhamed, M., & Storer, T. (2022). *JOSSE: A software development effort dataset annotated with expert estimates* (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7022735 (DataCite-verified)
- Bosu, M. F., MacDonell, S. G., & Whigham, P. A. (2020). Time-aware models for software effort estimation. In *Proc. 32nd Int. Conf. on Software Engineering and Knowledge Engineering (SEKE 2020)*, 164–167. https://doi.org/10.18293/SEKE2020-083 (also arXiv:2012.01596) ✓
- Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324 ●
- Choetkiertikul, M., Dam, H. K., Tran, T., Pham, T., Ghose, A., & Menzies, T. (2019). A deep learning model for estimating story points. *IEEE Transactions on Software Engineering*, 45(7), 637–656. https://doi.org/10.1109/TSE.2018.2792473 ✓ (local copy is the accepted version; volume and pages from Crossref)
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
- Koenker, R., & Bassett, G. (1978). Regression quantiles. *Econometrica*, 46(1), 33–50. https://doi.org/10.2307/1913643 ●
- Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J., & Wasserman, L. (2018). Distribution-free predictive inference for regression. *Journal of the American Statistical Association*, 113, 1094–1111. https://doi.org/10.1080/01621459.2017.1307116 ✓
- Liu, Y., & Liu, Z. (2026). Correcting recorded software effort estimates: An empirical comparison of contextual correction, local calibration, and direct regression. Zenodo preprint (not peer reviewed). Version 1, 25 November 2026. https://doi.org/10.5281/zenodo.24531049 ✓
- Lokan, C., & Mendes, E. (2014). Investigating the use of duration-based moving windows to improve software effort prediction: A replicated study. *Information and Software Technology*, 56(9), 1063–1075. https://doi.org/10.1016/j.infsof.2014.02.008 ✓ (local copy is the in-press version; volume and pages from Crossref)
- Minku, L. L., & Yao, X. (2017). Which models of the past are relevant to the present? A software effort estimation approach to exploiting useful past models. *Automated Software Engineering*, 24, 499–542. https://doi.org/10.1007/s10515-016-0209-7 ✓
- Montgomery, L., Lüders, C., & Maalej, W. (2022). An alternative issue tracking dataset of public Jira repositories. In *Proc. 19th Int. Conf. on Mining Software Repositories (MSR 2022)*, 73–77. https://doi.org/10.1145/3524842.3528486 ✓
- Nguyen, V., Huynh, T., Boehm, B., Huang, L., & Truong, T. (2019). Investigating the use of duration-based windows and estimation by analogy for COCOMO. *Journal of Software: Evolution and Process*. https://doi.org/10.1002/smr.2176 ✓ (verify volume and article number)
- Nichols, W. R. (2019). *CESAW Project Data Fact sheets* [Data set]. Carnegie Mellon University. https://doi.org/10.1184/R1/9922697.v1 (DataCite-verified)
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
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83. https://doi.org/10.2307/3001968 ●

---

### Appendix A. Figures

Figures reuse one plotting module, so their axes say "developer estimate". For CESAW read "recorded plan", and for JOSSE "recorded Original Estimate".

| Figure | SiP (Study 2) | CESAW (Study 3) | JOSSE (Study 4) |
|---|---|---|---|
| 1. Error by estimate size and the C vs A\* gain by size | [1a](../study2/gate6/fig1_error_by_estimate_bin.png) | [1b](../study3/gate6/fig1_error_by_estimate_bin.png) | [1c](../study4/gate6/fig1_error_by_estimate_bin.png) |
| 2. Split-conformal and CQR coverage by estimate size | [2a](../study2/gate6/fig2_coverage_by_estimate_bin.png) | [2b](../study3/gate6/fig2_coverage_by_plan_bin.png) | [2c](../study4/gate6/fig2_coverage_by_estimate_bin.png) |
| 3. Coverage by test period | [3a](../study2/gate6/fig3_coverage_by_year.png) | [3b](../study3/gate6/fig3_coverage_by_quarter.png) | [3c](../study4/gate6/fig3_coverage_by_year.png) |
| 4. Actual ÷ estimate by size, with A\* and C adjustments | [4a](../study2/gate6/fig4_calibration_by_estimate_bin.png) | [4b](../study3/gate6/fig4_calibration_by_estimate_bin.png) | [4c](../study4/gate6/fig4_calibration_by_estimate_bin.png) |
| 5. Permutation importance for C and B | [5a](../study2/gate6/fig5_permutation_importance.png) | [5b](../study3/gate6/fig5_permutation_importance.png) | [5c](../study4/gate6/fig5_permutation_importance.png) |
| 6. Coverage by organisation or family | — | [6b](../study3/gate6/fig6_coverage_by_organisation.png) | [6c](../study4/gate6/fig6_coverage_by_family.png) |

Figures 1, 2 and 4 come from the post hoc analyses (§5.6). Figure 3 shows the prespecified per-period coverage. Figure 5 is prespecified.
