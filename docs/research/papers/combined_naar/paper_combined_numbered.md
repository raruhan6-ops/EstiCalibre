---
title: "Effort Prediction with Calibrated Uncertainty: A Retrospective Benchmark and Three Prespecified Task-Level Studies"
article_type: Original Research
author1: Rejuan Ahmed Ruhan
affiliation1: "School of Computer Science and Artificial Intelligence, Zhengzhou University, Zhengzhou, China"
author2: Niloy Kanti Dhar
affiliation2: "Department of Mathematics, School of Liberal Arts and Sciences, University of Lynchburg, Lynchburg, Virginia, USA"
correspondence: "Niloy Kanti Dhar, niloydhar2018@gmail.com"
cite_authors: Ruhan RA, Dhar NK
keywords: software effort estimation; prediction intervals; conformal prediction; expert estimate calibration; temporal validation; prespecified analysis
---

# Abstract

**Background:** Software teams usually record an effort estimate before work starts, and machine-learning (ML) estimators are often judged against that raw estimate or against models that leave it out. Prediction intervals are rarely evaluated. We ask how well point predictions and conformal intervals perform on public effort data, and whether task context improves on a recorded estimate once it has been bias-corrected. **Methods:** Study 1 compared five estimators and three interval methods on 11 feature panels of three project-level benchmarks (China, NASA93 and Desharnais) with repeated 60/20/20 holdouts. Its 75 paired tests were fixed after results were seen and are reported as post hoc. Studies 2 to 4 used three public task-level datasets under protocols locked before any outcome was computed. Timing evidence differed: SiP estimates were dated no later than the start day but mostly on that same day, so their order within it is unknown, CESAW plans may have been revised during work, and JOSSE's primary issues were verified as estimated before work began. They used rolling-origin evaluation and compared the raw estimate (A), a log-linear calibration of it (A\*), ML on context only (B) and ML on context plus the estimate (C). **Results:** In Study 1, split-conformal intervals had median coverage of 0.81 at the 80% level, but log-scale linear models produced predictions as large as 3.6 × 10^19 person-hours. No clear improvement of C over A\* was established on SiP (−0.05 h; 95% bootstrap CI −0.26 to +0.18) or JOSSE (+0.27 h; −0.94 to +1.39), although C's point estimate was lower in JOSSE. On CESAW, C improved on A\* (+0.09 h; +0.07 to +0.12) but did not outperform the raw recorded estimate. In JOSSE, C beat the raw estimate, and so did A\*. Calibration helped where large estimates ran high and hurt where they did not. At 80%, intervals around A\* were 24% to 54% narrower than around the raw estimate, with pooled coverage from 0.74 to 0.81. Coverage varied with estimate size, period and organisation. **Conclusions:** Task context added little beyond the recorded estimate. ML evaluations should compare against both the raw and the calibrated estimate, validate in time order, and report interval coverage by subgroup rather than only pooled.

# Introduction

Software effort estimates drive staffing, budgets and delivery dates. Most of them are made by the people who will do the work, and expert judgement is still the usual practice in industry [1, 2]. Research has spent decades asking whether formal models can do better, and the answer has been mixed. Two gaps run through much of this work.

The first gap is uncertainty. A single number says nothing about how far the outcome may fall from it, yet planning decisions depend on that spread. Expert-stated 90% intervals have been reported to contain the actual effort only 60 to 70% of the time (Jørgensen, Teigen and colleagues, as cited in [2]). Model-based intervals, including conformal intervals with finite-sample coverage guarantees [3, 4], appear only occasionally in effort-estimation evaluations [5, 6].

The second gap is the baseline. When ML estimators are compared with recorded estimates, the comparison often has one of three features. The model is scored against the raw estimate, the estimate is left out of the model, or the evaluation uses random cross-validation that ignores when information became available. Each choice can flatter the model. A raw estimate carries systematic bias, such as optimism or rounding, that even a two-parameter regression removes, so a model that "beats the expert" may only be removing that bias. Leaving the estimate out discards the most informative input. Random splits let the model learn from tasks that finished after the one being predicted.

This paper presents four studies from one research programme that address these gaps in sequence. Study 1 compared point estimators and prediction intervals on three commonly used project-level datasets. It demonstrated that conformal intervals can be close to nominal coverage on such data, and that point predictions can be very poor in the tails. It also revealed a limit: an audit of 75 stored fields found none that could be shown to be known at project start, so its results describe retrospective benchmark performance only. Studies 2 to 4 were designed to move past that limit. They use dated task-level records that include a recorded estimate, and each was run under a protocol locked before any outcome was computed. Predictors follow a timing rule for each dataset, based on its field and provenance evidence, and that evidence differs. In SiP, day-level dates show that estimates were recorded no later than the task-start date, but same-day order and later changes to some context fields cannot be ruled out. In CESAW, the recorded plan may include revisions made during work. In JOSSE, issue histories are used to rebuild the estimate and eligible predictor values at a verified point before work began.

Studies 2 to 4 ask a narrower question, one that we believe is more relevant in practice: once the recorded estimate has been bias-corrected, does task context recorded at estimation time add predictive accuracy? They also ask whether calibrated prediction intervals can be attached to these predictions.

The contributions are:

1. A retrospective benchmark of five estimators and three interval methods on 11 panels of three public project-level datasets, with an audited record of every prediction. It shows near-nominal median interval coverage together with extreme point-prediction failures from log-scale linear models.
2. Three prespecified rolling-origin comparisons of the raw estimate, a calibrated estimate, context-only ML and context-plus-estimate ML on public task-level data. In none of the three datasets did ML with context beat the better of the raw and calibrated estimate: no clear improvement over the calibrated estimate was established in SiP or JOSSE, and in CESAW it beat the calibrated estimate but not the raw one.
3. Evidence that whether calibration helps depends on the dataset, explained by the shape of the ratio of actual to estimated effort, and an out-of-time test of a rule that chooses between raw and calibrated estimates by validation.
4. A comparison of interval coverage across all four studies. Pooled coverage was close to nominal in most datasets, but coverage by estimate size, period and organisation differed in ways that no single method fixed.
5. An issue-level timing audit of a public Jira dataset, and an open, tested pipeline for all four studies.

## Background and related work

**Expert estimates and formal models.** Jørgensen reviewed sixteen studies comparing expert judgement with formal effort models and found the expert estimates more accurate in ten of them [2]. Experts did better when models were not calibrated to the organisation using them and when experts knew context that the model did not capture. An earlier review found expert estimation the most common strategy, with no substantial evidence that models are generally better [1]. On the JOSSE dataset used in Study 4, Alhamed and Storer grouped effort into time categories and compared text-based ML classifiers with the recorded estimates [7]. On nine projects the recorded estimates scored a higher mean F-score (0.70) than the best ML model, and the difference was statistically significant (p = 0.046).

**Correcting expert estimates.** Several lines of work adjust an estimate rather than replace it. Jørgensen, Indahl and Sjøberg proposed adjusting analogy-based estimates toward average productivity, a form of regression toward the mean [8]. Sarro and colleagues learned the type and size of experts' past misestimates and used them to adjust new estimates, beating the experts in 31 of 36 cases on 402 industrial projects [9]. A recent preprint compared contextual correction, two-parameter calibration and direct regression on the 4,294 JOSSE issues that carry both an estimate and logged time; the contextual model did not establish lower error than calibration [10]. Another preprint found no reliable gain from combining estimators on four public project datasets [11]. The calibrated estimate used in Studies 2 to 4 (A\*) is the simplest member of this family: a log-linear fit of actual on estimated effort with a slope below 1.

**Simple baselines.** Effort research has repeatedly found that sophisticated models struggle to beat simple baselines. Whigham, Owen and MacDonell proposed an automatically transformed linear model as a standard baseline [12], and Sarro and Petrozziello proposed a linear-programming baseline [13]. In story-point estimation, a deep-learning model trained on issue text beat mean, median and random baselines on 23,313 issues from 16 open-source Jira projects [14], but a replication found it significantly better than the median baseline in only 8 of 42 cases [15]. The calibrated estimate plays the same role for estimate-based prediction that these baselines play for size-based prediction.

**Time-aware evaluation.** Chronological splits restrict training data to projects completed before the one being predicted. Moving-window studies provide mixed evidence on whether recent data alone predicts better [16, 17], and Bosu, MacDonell and Whigham contend that models should be built only from completed projects [18]. Minku and Yao treat effort estimation as learning in a changing environment [19], and the forecasting literature recommends rolling-origin evaluation with multiple test periods [20]. Field values also change. Jira maintains a history of changes for each issue, and one collection from 16 public Jira instances holds 2.7 million issues and 32 million recorded changes [21]. A model trained on exported values can see information that did not exist when the estimate was made.

**Accuracy measures.** MMRE and pred(25) measure properties of the ratio of estimate to actual rather than accuracy as such [22], and MMRE is biased toward systems that under-estimate [23]. We use absolute error as the primary loss throughout, with absolute log error as a secondary loss in Studies 2 to 4.

**Prediction intervals.** Split conformal prediction gives finite-sample marginal coverage when calibration and test data are exchangeable [3, 4]. Conformalised quantile regression (CQR) combines this with quantile regression so that width can adapt to changing spread [24]. Mondrian conformal predictors calibrate within categories to give coverage within each category [3]. We score intervals with the interval score, which rewards narrow intervals and penalises misses [25]. Conformal predictors built on ridge regression were evaluated on effort data early on [5], and Bayesian and bootstrap intervals have also been studied [6]. Two caveats matter here. Coverage is marginal, not conditional on subgroups, and time-ordered data break exchangeability.

**Size-dependent bias.** Judgement research often reports that small tasks are overestimated and large ones underestimated. Halkjelsvik and Jørgensen point out that this can partly be an artefact of random error, and that its direction depends on how tasks are grouped [26]. Grouping by estimated size, as we do, makes large estimates look like overestimates even without systematic bias. This does not affect prediction, because the estimate is what is known in advance, but the size patterns reported below should not be read as evidence about how people estimate.

# Materials and Methods

## Overview and evidence tiers

The four studies differ in what their results can support, and we keep the difference visible throughout. Study 1 used a frozen protocol for its design, but its family of 75 paired tests was fixed after the standard results had been inspected. Its inferential results are therefore post hoc, familywise-adjusted comparisons, and its other results are descriptive. In Studies 2 to 4, each protocol was locked and its SHA-256 hash committed to the project repository before any quantity involving estimates and actuals was computed on that dataset. "Prespecified" in this paper means exactly that; no protocol was registered with an external registry. Analyses added after results were seen are labelled post hoc wherever they appear.

## Study 1: retrospective project-level benchmark

**Data.** Study 1 used three public project-level datasets, each analysed separately in its own effort unit (Table 1). China has 499 projects with effort in person-hours [27]. NASA93 has 93 projects with effort in person-months [28]. Desharnais has 81 projects with effort in person-hours; four have missing values [29]. Each file was matched byte for byte, or cell for cell, against a pinned copy in the DASE repository [30], and checked by SHA-256 hash at every run. COCOMO81 was excluded because its reuse rights could not be confirmed.

| Dataset | Outcome and unit | Projects | Panels (primary first) |
|---|---|---:|---|
| China | Effort, person-hours | 499 | CHN-R1, CHN-R2, CHN-S1a, CHN-S1b |
| NASA93 | Actual effort, person-months | 93 | NASA-R1, NASA-S1, NASA-S2 |
| Desharnais | Effort, person-hours | 81 | DES-R1, DES-R2, DES-S1-CC, DES-S1-IMP |

*Table 1. Study 1 datasets and feature panels.*

**Panels and timing.** Eleven feature panels were approved: one primary panel and two or three sensitivity panels per dataset. The Desharnais complete-case panel uses 77 projects, and its imputed panel keeps all 81 with imputation fitted inside each training partition. Before modelling, a field-level review classified when each of 75 stored fields in the candidate datasets (including COCOMO81) could have been known. It found none that could be shown to be available immediately before project execution. Study 1's estimand is therefore retrospective: held-out prediction of recorded effort from stored historical attributes.

**Design and models.** Each panel was evaluated with ten repeated 60/20/20 splits into fitting, calibration and test sets (seeds 1001 to 1010). All preprocessing and tuning used the fitting set only. Five estimators were compared: a median baseline, linear regression, ridge regression [31], random forests [32] and gradient boosting [33], implemented in scikit-learn [34]. Each was fitted on raw effort and on a log(1 + effort) scale, with predictions returned to the original unit.

**Intervals.** Split-conformal intervals, uncorrected quantile-regression intervals and CQR intervals were computed at nominal 80% and 90% coverage, using the calibration set for the conformal steps. Intervals were evaluated by empirical coverage (PICP), mean width (MPIW), normalised mean width (MPIW divided by the median effort in the fitting set), and the interval score [25].

**Paired comparisons.** The inferential family had 75 contrasts of mean absolute error (MAE), 25 for each of the primary panels: ten contrasts of model classes on each target scale and five contrasts of raw versus log within a model class. Losses were averaged over each project's held-out appearances, so each project counted only once. Two-sided Wilcoxon signed-rank tests [35] with one Holm adjustment across all 75 p-values [36] were reported with paired-project bootstrap CIs for the mean difference (2,000 resamples) [37].

**Training size.** For CHN-R1 only, the fitting set was subsampled to 75%, 50% and 25% with calibration and test sets fixed, ten subsamples per fraction and seed. This analysis was planned after standard results were seen and is descriptive.

**Audit.** A manifest, split indices, predictions, metrics and interval records are stored in every run folder. An audit checked source and configuration hashes, unique prediction keys, finite values and ordered interval bounds. All predictions were kept; none were clipped.

## Studies 2 to 4: prespecified task-level studies

### Data

The three datasets are public, dated and task-level, and each records an estimate, but the evidence on timing differs (Table 2), so each study used its own timing rule. In SiP, the estimate date shows that the estimate was recorded no later than the task-start date, but most estimates share a date with the start, so their order within the day generally cannot be established. SiP's context fields hold their final values, and later reassignment or reclassification cannot be ruled out. In CESAW, the stored plan may have been revised after work began and the original value is not available, so the analysis concerns the recorded plan rather than a verified original planning estimate. In JOSSE, the primary population uses issue change histories to verify that the estimate was set before the first logged work and never changed afterwards, and to rebuild the estimate and the eligible predictor values as they stood when it was set. Only JOSSE therefore has strong evidence that the estimate preceded the work. Common rules applied to all three. Every data file was checked by SHA-256 hash at every run. Each prediction is made at the recorded estimate. Predictor selection followed the field-level timing and provenance classifications made for each dataset. Where a predictor's value at the estimate time could not be verified, as for SiP's context fields and CESAW's plan, this is kept as a stated limitation rather than treated as confirmed availability before the estimate. Free text, person-level performance fields and all completion information were excluded from the predictors; completion dates were used only to decide which outcomes were known at each origin. Raw data were never committed to the repository, and only aggregate results are published.

| | Study 2 (SiP) | Study 3 (CESAW) | Study 4 (JOSSE) |
|---|---|---|---|
| Source | One UK software company, 2004 to 2014 | Four organisations using the Team Software Process, 2008 to 2017 | Apache and JBoss open-source Jira projects, 2004 to 2019 |
| Licence | CC BY-NC-ND 4.0 | CC BY 4.0 | CC BY 4.0 |
| Unit | Task | Person-task row | Issue |
| Population | 8,023 tasks, 18 projects | 57,816 rows, 39 projects | P: 1,775 timing-verified issues, 153 projects |
| Estimate | Developer estimate, recorded no later than the start date (day precision; same-day order unknown) | Recorded plan, possibly revised during work | Original Estimate, verified as set before any logged work and never changed |
| Context predictors | Project, category, subcategory, raiser, assignee | Organisation, project, team, person, phase, process | Family, project, issue type, priority, component count, sub-task flag |
| Origins | Annual, test years 2010 to 2014 (5) | Quarterly, 2012Q1 to 2017Q2 (22) | Annual, test years 2008 to 2019 (12) |
| Test units | 1,808 | 51,729 | 1,358 |
| Primary CI resampling | Row bootstrap within year | Cluster bootstrap, project × quarter (116 clusters) | Cluster bootstrap, project × year (219 clusters) |
| Protocol locked | 2026-12-06 | 2026-12-07 (2 amendments) | 2026-12-09 (1 amendment) |

*Table 2. Design of Studies 2 to 4.*

**SiP** was released with an in-sample analysis by the company's director and an external analyst [38]. About 90% of tasks were estimated and started on the same day, and actuals were entered at the end of each day. We used the version at a pinned repository commit [39]. Starting from 10,266 tasks, we kept completed statuses (8,175), required a start date (8,067) and required the estimate to be recorded no later than the start date (8,023). Tasks worked by several developers were collapsed to one record.

**CESAW** holds plan and time-log records from organisations that used the Team Software Process with the Process Dashboard tool [40, 41]. The unit is one person's plan and logged time for one plan item. From 61,817 rows we kept rows with a positive plan, start and completion dates in order from 2008, a recorded phase and a known organisation (57,816). An audit found that recorded plans can be edited after work begins, which would favour the raw plan over every model.

**JOSSE** collects Jira issues from Apache, JBoss and Spring projects [7, 42]. The estimate is Jira's Original Estimate and the actual is the logged time. We read the 24 raw exports (21,645 issues) and kept the 4,294 issues with a positive estimate and positive logged time. For each, we retrieved the change history from the public Apache and Red Hat Jira instances, ignoring events after the export date, and classified when the estimate was set. The primary population P (1,775 issues) has a complete history, an estimate set before the first logged work, and no change to it afterwards. Fifty-four issues were estimated or re-estimated after work began. No history could be retrieved for Spring or for JBoss projects that Red Hat has since archived (1,441 issues). Two secondary populations were analysed: all 4,294 estimated issues (S1) and the 1,843 issues with a complete history (S2). For P, the estimate, type, priority and component count were rebuilt as they stood when the estimate was set; 318 of the 1,775 issues had at least one of these changed later.

### Evaluation design

Every study used rolling origins. At each origin, models were refitted using only units whose outcome was known by then; test units never entered fitting, tuning or calibration. For SiP, the test set at origin year Y was the tasks estimated in Y, the calibration set those estimated in Y−1 and completed before the origin, and the fitting set those estimated earlier. CESAW used the same scheme with quarters and task start dates. For JOSSE, the training pool was all eligible issues resolved and estimated before the origin; the 300 most recent formed the calibration set and the rest the fitting set. The test set was the P issues whose estimate was set in year Y. Of the 1,358 JOSSE test issues, 987 came from projects absent from the fitting set. Test units are therefore fewer than the population (Table 2): units estimated (SiP, JOSSE) or started (CESAW) before the first test period served only for fitting and calibration, and units outside the test window were not scored. SiP's 1,808 test tasks are those estimated from 2010 to 2014, CESAW's 51,729 rows those started from 2012Q1 to 2017Q2, and JOSSE's 1,358 issues the P issues estimated from 2008 to 2019.

### Conditions

Four conditions were scored on identical test units in every study (Table 3). A\*, B and C were fitted on log hours and back-transformed by exponentiation without a smearing correction. B and C were selected separately at each origin from ridge regression, random forests and gradient boosting over a small fixed grid, using a three-fold expanding-window split inside the fitting set. Categorical inputs were one-hot encoded, and categories seen fewer than ten times were merged into an "infrequent" level.

| Condition | Inputs | Model |
|---|---|---|
| A | Estimate | The recorded estimate itself |
| A\* | Estimate | Least-squares fit of log actual on log estimate |
| A_med (Study 4) | Estimate | Median regression of log actual on log estimate [43] |
| A_gate (Study 4) | Estimate | At each origin, picks A, A\* or A_med by lowest inner-fold MAE; ties go to the simpler rule |
| B | Context | Selected ML model |
| C | Context and log estimate | Selected ML model |

*Table 3. Conditions in Studies 2 to 4.*

A_med and A_gate were added to Study 4 to test two hypotheses from Study 3's post hoc analysis, where A\* had made predictions worse. A log-scale least-squares fit targets the geometric mean, which lay well below the median for large plans. The hypotheses were that a median-targeted calibration would avoid that loss (H-median: A_med beats A\*), and that a calibration applied only when it beats the raw estimate on local history would be safe (H-gate: A_gate beats A).

### Intervals and inference

Intervals at 80% and 90% were built on the log scale. Split conformal used absolute log residuals on the calibration set, which gives multiplicative intervals around each prediction. CQR used linear quantile regression for A\* and gradient-boosting quantile models for B and C. The same quantile models without the conformal correction were also reported. Metrics were as in Study 1.

The primary endpoint in each study was the mean paired difference in absolute error, mean(AE of A\* − AE of C), in hours; positive values favour C. Its 95% bootstrap confidence interval (CI) was a percentile interval from 10,000 resamples [37]. For CESAW and JOSSE, clusters of project × test period were resampled within period [44], because both datasets have strong project effects and row-level intervals would be far too narrow. SiP used row resampling within year, with a project × year cluster bootstrap (49 clusters) as a robustness check. C was called more accurate if the lower bound exceeded zero, less accurate if the upper bound was below zero, and otherwise not demonstrably different. Key secondary endpoints were A versus C in hours, A\* versus C in absolute log error, and in Study 4 H-median and H-gate. Their CIs used the same bootstrap as the primary endpoint. Their prespecified p-values, called tail areas below, were two-sided bootstrap tail areas from the same resamples, twice the smaller share of resampled means on either side of zero, with differences paired by unit. This inverts the percentile CI, so p < 0.05 exactly when the 95% CI excludes zero; it is not a test under a resampled null, and a post hoc permutation test is reported as a check. Holm adjustment was applied within each study, over two contrasts in Studies 2 and 3 and four in Study 4. No adjustment was made across studies, and the studies were not pooled.

Each study also ran prespecified sensitivity analyses (6, 9 and 10 respectively), including a project-grouped split that ignores time, models fitted on raw hours, test units from projects seen in training, and a fixed learner without selection. Training size was varied by subsampling the fitting set to 75%, 50% and 25%. Permutation importance was computed on test units for B and C.

### Prespecification and access to results

Each protocol was locked after only counts, dates, field completeness and timing classes had been inspected. The pipeline checks the protocol hash at every run. Synthetic-data test suites (37, 34 and 26 tests) covered label-availability rules, set disjointness, unseen-category handling, conformal ranks, pairing and determinism. Access to results was gated in two steps. An integrity run fitted every model but wrote only counts, model choices, warnings and validity checks. A full run could compute outcomes only after the integrity run passed and only with an identical fingerprint of data hashes, protocol hash, configuration hash, code commit and component list. In Studies 3 and 4 the two runs gave byte-identical model selections. Three dated amendments, all made before any model run on the dataset concerned, are listed in the lock records: two in Study 3 for runtime (histogram gradient boosting and a reduced random-forest grid) and one in Study 4 requiring the estimate time to precede the origin in the training pool.

# Results and Discussion

## Study 1: retrospective benchmark (post hoc inference)

The standard batch produced 52,400 held-out predictions across the 11 panels. The audit found no missing or duplicate prediction keys and no non-finite predictions, metrics or interval bounds.

**Paired comparisons.** The paired samples held 443 projects for CHN-R1, 80 for NASA-R1 and 74 for DES-R1; the remaining projects never appeared in a test set. Of the 75 contrasts, 46 had unadjusted p-values below 0.05 and 32 remained below 0.05 after the global Holm adjustment (Table 4). These are differences within a family that was decided upon once the results were observed. They do not identify a best model.

| Primary panel | Paired projects | Contrasts significant after Holm |
|---|---:|---:|
| CHN-R1 | 443 | 16 of 25 |
| NASA-R1 | 80 | 12 of 25 |
| DES-R1 | 74 | 4 of 25 |
| Total | | 32 of 75 |

*Table 4. Study 1 primary-panel paired comparisons (post hoc family).*

**Tail failures.** Linear and ridge models on the log scale produced extreme but finite predictions. In CHN-R1, the median absolute difference between log-scale linear regression and log-scale random forest was about 234 person-hours, while the mean difference was about 9.35 × 10^9 person-hours. In the training-size analysis, the largest prediction was 3.574 × 10^19 person-hours, for a project whose size (17,518 adjusted function points) lay far outside its training subset's range (32 to 1,463). In total 217 predictions reached at least 10^9 hours. Mean-based comparisons involving these models are dominated by a few extrapolations, which is why the Wilcoxon test and the bootstrap interval of the mean can disagree.

**Intervals.** Across all model, panel and split rows of the standard batch, median split-conformal coverage was 0.81 at the nominal 80% level and 0.92 at 90%. Coverage varied widely between rows, especially in the small test sets; the lowest value was 0.263, for a NASA93 split with 19 test projects. In the China training-size analysis, median split-conformal coverage stayed at 0.79 and 0.89 at every fit fraction, and CQR medians stayed between 0.79 and 0.80, and 0.89 and 0.90. Median split-conformal width barely changed with fit size: at 80% it was 4,956 hours with 75% of the fitting set and 5,011 hours with 25%.

**What Study 1 shows.** On these benchmarks, conformal intervals reached roughly their nominal coverage as a median over runs, while point predictions from some standard models could fail by many orders of magnitude. Reporting a mean error without checking the tails would hide this. The study was unable to say whether any of this holds for predictions made before a project starts, because no stored predictor could be shown to be known at that time. Studies 2 to 4 were motivated by that limit.

## Studies 2 to 4: accuracy of the conditions

Table 5 gives pooled test accuracy. The calibration slope of A\* on the log scale was below 1 at every origin in every dataset (SiP 0.885 to 0.890; CESAW 0.81 to 0.93; JOSSE 0.80 to 0.83). With intercept a and slope b, A\* equals the raw estimate at exp(a / (1 − b)) hours, lowers larger estimates and raises smaller ones. The intercepts were 0.04 to 0.06 in SiP and 0.00 to 0.08 in JOSSE, giving crossovers of 1.4 to 1.7 h and 1.0 to 1.6 h. In CESAW they were −0.51 to −0.22, giving crossovers below 0.3 h, so A\* lowered 88% of test plans (66% of SiP and 78% of JOSSE test estimates). Coefficients for every origin are in the repository.

| Dataset | Condition | MAE (h) | RMSE (h) | MdAE (h) | Mean abs. log error |
|---|---|---:|---:|---:|---:|
| SiP (n = 1,808) | A, raw estimate | 4.62 | 21.24 | 0.50 | 0.42 |
| | A\*, calibrated | 4.19 | 13.34 | 0.56 | 0.45 |
| | B, context only | 6.23 | 17.99 | 1.49 | 0.92 |
| | C, context + estimate | 4.24 | 13.50 | 0.57 | 0.46 |
| CESAW (n = 51,729) | A | 1.21 | 3.59 | 0.33 | 0.75 |
| | A\* | 1.37 | 4.06 | 0.35 | 0.79 |
| | B | 1.69 | 4.68 | 0.52 | 1.03 |
| | C | 1.27 | 3.88 | 0.33 | 0.77 |
| JOSSE P (n = 1,358) | A | 14.63 | 53.83 | 1.67 | 0.88 |
| | A\* | 10.06 | 36.09 | 2.04 | 0.86 |
| | A_med | 14.63 | 53.83 | 1.67 | 0.88 |
| | A_gate | 10.69 | 37.63 | 2.00 | 0.86 |
| | B | 11.24 | 50.09 | 2.92 | 1.15 |
| | C | 9.79 | 46.83 | 1.86 | 0.85 |

*Table 5. Pooled test accuracy in Studies 2 to 4.*

In SiP and JOSSE, calibration lowered mean and squared error, while the raw estimate kept the lowest median error. In CESAW the raw estimate had the lowest mean, squared and log error. In JOSSE, median regression returned intercept 0 and slope 1 at all 12 origins, so A_med was identical to the raw estimate: 27.7% of test issues logged exactly their estimate, and the median of the log ratio was zero. Without the estimate, context-only ML (B) was clearly worse than A\* in SiP (−2.04 h [−2.43, −1.66]) and CESAW (−0.32 h [−0.35, −0.29]). In JOSSE it was not distinguishable from A or A\* on MAE but much worse on log error.

## Primary result

| Dataset | A\* − C (h) | 95% bootstrap CI (prespecified) | Whole-project 95% CI (post hoc) | Decision |
|---|---:|---|---|---|
| SiP | −0.047 | [−0.264, +0.178] (rows) | [−0.349, +0.410] (15 projects) | No demonstrated difference |
| CESAW | +0.093 | [+0.070, +0.118] (project × quarter) | [+0.047, +0.134] (38 projects) | C more accurate |
| JOSSE P | +0.267 | [−0.943, +1.389] (project × year) | [−1.018, +1.434] (116 projects) | No demonstrated difference |

*Table 6. Primary contrast: mean paired difference in absolute error, AE of A\* minus AE of C. Positive values favour C. The post hoc column resamples whole projects across all periods.*

In SiP the prespecified project × year cluster bootstrap gave [−0.270, +0.185], and resampling whole projects, so that a project's tasks in different periods move together, widened every interval but changed no decision (Table 6). The decisions also held for every model seed tried (five in SiP and JOSSE, three in CESAW) and across each study's own sensitivity analyses. Two exceptions have design explanations. SiP's strict-timing analysis had only 25 test tasks, because nearly all SiP estimates share a date with the task start. Its raw-hours analysis favoured C only because a straight-line calibration in hours is a weak baseline. In JOSSE every sensitivity interval spanned zero. In JOSSE the Wilcoxon test was significant (p = 0.001) while the mean difference was not: the typical paired difference shifted slightly toward C, but the mean gain was not established.

## Secondary endpoints

| Dataset | Contrast (positive favours second) | Loss | Estimate | 95% bootstrap CI | Holm-adjusted tail area |
|---|---|---|---:|---|---:|
| SiP | A vs C | Absolute error (h) | +0.38 | [−0.25, +1.22] | 0.35 |
| | A\* vs C | Absolute log error | −0.006 | [−0.014, +0.003] | 0.35 |
| CESAW | A vs C | Absolute error (h) | −0.069 | [−0.093, −0.045] | < 0.0001 |
| | A\* vs C | Absolute log error | +0.022 | [+0.002, +0.039] | 0.031 |
| JOSSE P | A vs C | Absolute error (h) | +4.83 | [+1.52, +10.08] | 0.003 |
| | A\* vs C | Absolute log error | +0.007 | [−0.018, +0.035] | 0.56 |
| | A\* vs A_med (H-median) | Absolute error (h) | −4.57 | [−9.10, −1.93] | < 0.001 |
| | A vs A_gate (H-gate) | Absolute error (h) | +3.94 | [+1.43, +8.26] | < 0.001 |

*Table 7. Key secondary contrasts in Studies 2 to 4. CIs and tail areas use each study's primary resampling scheme. The last column gives Holm-adjusted (within study) two-sided bootstrap tail areas that invert the percentile CI; they are not null-based tests; a post hoc permutation check follows.*

Against the raw estimate, C showed no demonstrated difference in SiP, lost in CESAW, and won by 4.8 h in JOSSE, about a third of the raw estimate's error. In CESAW, then, C's primary win over A\* was a win over a calibration that made things worse. H-median was refuted: A\* beat A_med by 4.6 h, which in JOSSE is the same as A\* beating the raw estimate. H-gate was supported: A_gate beat the raw estimate by 3.9 h. It chose A\* at 10 of 12 origins and lost 0.6 h against always using A\*, all of it at the two earliest origins, where training sets were small. In JOSSE's secondary populations the pattern was the same: C versus A\* was +0.17 h [−0.30, +0.61] in S1 and +0.24 h [−0.94, +1.36] in S2, and calibration beat the raw estimate in both. Restricting to timing-verified issues did not change any conclusion.

**Post hoc check of the tail areas.** Because the bootstrap tail areas only invert the CIs, we also tested each Table 7 contrast with a paired sign-flip permutation test of the mean difference (100,000 permutations). It flips the sign of whole clusters under each study's primary scheme and assumes that clusters are independent and that cluster-level differences are symmetric about zero under the null. Because projects recur across periods, project × period clusters may not be fully independent, so we also flipped whole projects. Holm adjustment was within study, over the same family. Every decision in Table 7 was unchanged (Holm p: SiP 0.38 and 0.36; CESAW < 0.001 and 0.028; JOSSE 0.002, 0.65, < 0.001 and < 0.001). Flipping whole projects instead left every decision unchanged except CESAW's A\* versus C on log error (Holm p = 0.17), so that contrast should not be read as established.

## Prediction intervals

| Dataset | Condition, method | 80% PICP | 80% MPIW (h) | 90% PICP | 90% MPIW (h) | 90% interval score |
|---|---|---:|---:|---:|---:|---:|
| SiP | A, split conformal | 0.81 | 13.7 | 0.91 | 26.1 | 38.7 |
| | A\*, split conformal | 0.81 | 10.4 | 0.91 | 18.0 | 31.6 |
| | C, split conformal | 0.81 | 9.5 | 0.91 | 15.8 | 32.2 |
| | C, CQR | 0.82 | 13.1 | 0.91 | 18.5 | 27.5 |
| CESAW | A, split conformal | 0.79 | 5.89 | 0.89 | 10.54 | 13.30 |
| | A\*, split conformal | 0.78 | 3.51 | 0.89 | 6.00 | 10.50 |
| | C, split conformal | 0.78 | 3.78 | 0.88 | 6.40 | 11.08 |
| | C, CQR | 0.78 | 3.14 | 0.88 | 4.75 | 10.23 |
| JOSSE P | A, split conformal | 0.74 | 64.6 | 0.83 | 118.4 | 153.2 |
| | A\*, split conformal | 0.74 | 29.9 | 0.83 | 50.8 | 75.4 |
| | A\*, CQR | 0.75 | 33.8 | 0.85 | 41.5 | 67.0 |
| | C, split conformal | 0.73 | 22.7 | 0.84 | 40.0 | 88.6 |
| | C, CQR | 0.77 | 26.7 | 0.86 | 41.6 | 83.5 |

*Table 8. Pooled interval performance in Studies 2 to 4 (selected rows).*

Conformal intervals around a calibrated or model-based estimate were narrower than around the raw estimate, with similar coverage and better interval scores, but by how much varied. At 80%, intervals around A\* were 24% narrower in SiP, 40% in CESAW and 54% in JOSSE (31%, 43% and 57% at 90%). Pooled coverage was nominal in SiP, one to two and a half points under in CESAW, and three to seven points under at 80% in JOSSE. Uncorrected quantile intervals scored well but under-covered in every dataset. The method with the best interval score differed between datasets.

## Post hoc analyses (not prespecified)

The analyses in this section were added after each study's results were seen. They involve several hundred subgroup estimates without multiplicity adjustment and should be read as hypotheses.

**Where the gain over the raw estimate comes from.** Up to an estimate of 16 hours, the raw estimate was as accurate as any model in all three datasets, and usually slightly better (Figure 1). Calibration mattered only for large estimates, and its effect there depended on the data. In SiP, large estimates overran the outcome (median actual ÷ estimate 0.77 above 16 h), and shrinking them helped. In CESAW, plans were close to median-unbiased at every size (median ratio 0.90 to 1.00), but the ratio was skewed to the left, so the geometric mean that log least squares targets lay well below the median. A\* shrank large plans to about 0.47 times the plan where the median actual was 1.00 times the plan, and calibration hurt. In JOSSE, large estimates usually exceeded the logged time by far (median ratio 0.46 above 16 h), and the gain was concentrated in Apache: A minus C was +8.5 h [+2.9, +18.0] for Apache and +0.15 h [−0.58, +1.30] for JBoss.

![Fig. 1: Mean absolute error (MAE) of the calibrated estimate (A\*) and of ML with context and the estimate (C), divided by the MAE of the raw estimate, by size of the recorded estimate. Values below 1 beat the raw estimate. Post hoc, descriptive.](figures/fig1_relative_error_by_estimate_bin.png)

**Exact matches.** The share of units whose actual equalled the estimate was 36% in SiP, 8.5% in CESAW and 28% in JOSSE, highest for small estimates. Any adjustment moves these units away from their recorded value, which explains why the raw estimate keeps the lowest median error in SiP and JOSSE and why median regression in JOSSE returned the identity. We cannot tell whether exact matches reflect accurate estimation or a habit of booking time to match the estimate; for SiP, end-of-day booking makes the second plausible [38].

**Conditional coverage.** Pooled coverage hid large differences (Figure 2). In SiP, split-conformal intervals covered about 61% of tasks above 16 h at the 80% level and over-covered small tasks; CQR raised large-task coverage to 0.75 to 0.78. In CESAW, coverage varied more by organisation (0.72 to 0.84 for C at 80%) and by quarter (0.63 to 0.84) than by size. In JOSSE, coverage was lowest for estimates above 16 h (0.54 to 0.59 at 80%) and for Apache (0.67 to 0.69, against 0.81 to 0.82 for JBoss), and most misses fell below the lower bound.

![Fig. 2: Coverage of 80% split-conformal intervals around A\* and C, by size of the recorded estimate. The dotted line marks nominal coverage. Post hoc, descriptive.](figures/fig2_coverage_by_estimate_bin.png)

**Seen and unseen projects.** C's advantage over A\* did not depend on having seen the project in training. For test units from projects absent from the fitting set, A\* minus C was −0.20 h [−0.70, +0.41] in SiP (490 tasks), +0.06 h [+0.02, +0.12] in CESAW (24,919 rows) and +0.28 h [−1.57, +1.96] in JOSSE (987 issues); for seen projects it was +0.01 h [−0.17, +0.78], +0.12 h [+0.06, +0.18] and +0.24 h [−1.02, +1.02]. Intervals resample whole projects; the SiP unseen group has only six projects. Project and person identifiers carried little weight in C: permuting any one of them raised MAE by at most 2.3% (CESAW person), against 46% to 104% for the log estimate.

**Training size and importance.** Cutting the fitting set to 25% left A\* unchanged in all three datasets and cost C little (SiP 4.24 to 4.39 h) or nothing. In C, the log estimate ranked first in permutation importance in every fit in every dataset.

## Across the four studies

| | Study 1 (3 benchmarks) | Study 2: SiP | Study 3: CESAW | Study 4: JOSSE P |
|---|---|---|---|---|
| Unit | Project | Task | Person-task | Issue |
| Evidence tier | Post hoc inference, descriptive otherwise | Prespecified | Prespecified | Prespecified |
| Recorded estimate available | No | Yes (no later than start day) | Yes (may be revised) | Yes (timing verified) |
| How 80% coverage is summarised | Median of per-run coverage over model × panel × split | Pooled over test units, around A\* | Pooled over test units, around A\* | Pooled over test units, around A\* |
| 80% split-conformal coverage | 0.81 | 0.81 | 0.78 | 0.74 |
| Where coverage failed | Small test sets | Large estimates | Organisations, quarters | Large estimates, Apache |
| C vs A\* (h) | Not applicable | −0.05 [−0.26, +0.18] | +0.09 [+0.07, +0.12] | +0.27 [−0.94, +1.39] |
| Best simple use of the estimate | Not applicable | A\* | A | A\* |

*Table 9. The four studies side by side. Study 1 and Studies 2 to 4 summarise coverage differently, so the coverage row is not a like-for-like comparison.*

Three findings repeat across the studies. First, average conformal coverage (a median over runs in Study 1, pooled over test units in Studies 2 to 4) was close to nominal in three of the four studies, but it was never a good guide to coverage for a given kind of unit: small test sets in Study 1, large estimates in SiP and JOSSE, and organisations and periods in CESAW. Second, in all three task-level datasets the recorded estimate carried nearly all of the predictive information. ML with context never beat the better of the raw and calibrated estimate, and context alone was clearly worse wherever the comparison was decisive. Third, mean and median accuracy often picked different winners. In Study 1 a handful of extrapolations drove mean differences; in SiP and JOSSE calibration lowered mean error but raised median error.

Two findings do not repeat. Whether calibration helps depends on the dataset: it helped where large estimates ran high (SiP and JOSSE) and hurt where they did not (CESAW). Which interval method gave the best conditional coverage also differed, so the CQR advantage seen in SiP did not carry over.

## Discussion

**The recorded estimate is the baseline to beat.** Across three task-level datasets from different kinds of organisation, a tuned ML model that saw the project, task type, people or phase never clearly beat the best simple use of the estimate. The importance results explain why: once the estimate is known, the categorical context carries little extra information about effort. This agrees with the long-standing difficulty of beating simple baselines in effort estimation [12, 13] and with Liu and Liu's result on the same JOSSE issues [10].

**Calibration should be validated, not assumed.** If a study reports that ML beats the expert against the raw estimate, part of that gain may be bias correction. In JOSSE, C's 4.8 h advantage over the raw estimate was almost entirely matched by A\*. Bias correction is not always a gain, though. In CESAW the same two-parameter model made predictions worse, because log-scale least squares targets the geometric mean, and when the ratio of actual to estimate is skewed to the left, that mean sits below the median. A tool cannot know in advance which case it faces. Study 4's out-of-time evaluation gives encouraging evidence for a simple rule: apply the calibration only if it beats the raw estimate on the team's own recent history. That evidence comes from one dataset, and the rule needs testing in other organisations before it can be recommended as a general default.

**Intervals need conditional checks.** Log-scale conformal intervals around a calibrated estimate are easy to build and narrower than intervals around the raw estimate, by 24% to 54% at 80% in these data. Pooled coverage, however, ranged from nominal to seven points under, and subgroup coverage fell much lower. Two causes recur: calibration sets that differ from the test units in time, organisation or family, and multiplicative intervals that cannot follow how spread changes with size. Mondrian conformal prediction by estimate size, organisation or family is a natural next step [3]. Study 1 adds a further warning: near-nominal coverage can sit alongside point predictions that are wrong by many orders of magnitude, so interval results and point-prediction tails should be reported together.

**Timing.** Restricting JOSSE to issues whose estimate verifiably preceded the work did not change the conclusions, and using exported field values instead of values at the estimate time moved the primary contrast by less than its uncertainty. Timing leakage did not drive these results. Still, 18% of verified issues had a predictor or the estimate edited after the estimate was set, and only the change history revealed it. Study 1 could not check timing at all, which is the main reason its results are limited to retrospective benchmarking.

**Practical use.** For an organisation with a history of estimates and actuals, a cheap and transparent approach is to keep the recorded estimate as the default, fit a log-linear calibration on its own history and use it only where it beats the raw estimate in a rolling check (in practice mostly for large estimates), attach a conformal interval whose coverage is checked on recent history by estimate size and team, and flag large estimates and new projects, where both points and intervals are least reliable. These data do not justify ML on task context.

## Threats to validity

**Construct validity.** Actual effort is recorded effort. The high shares of exact matches in SiP and JOSSE suggest that some actuals may be bookings to the estimate; if so, error is understated for every condition and most for the raw estimate. In SiP the estimate time is known only to the day and context fields hold their final values, and in CESAW plans may have been revised after work began. In Study 1, effort fields may follow different accounting practices across datasets.

**Internal validity.** Fitting and tuning were confined to training data in every study, and in JOSSE predictor values were rebuilt as they stood at the estimate time. The integrity-run gate and protocol hashes restrict analytic flexibility in Studies 2 to 4 but cannot exclude choices made during the drafting of the protocols, which used counts, dates and timing classes but not outcomes. Studies 3 and 4 were designed with knowledge of earlier results, so each confirmatory claim rests on its own dataset. Study 1's inferential family was chosen after results were seen; Holm adjustment controls multiplicity within it but not the risk of result-informed choices. Each protocol was locked by R.A.R., as its lock record states, and none was registered externally.

**Statistical conclusion validity.** Study 1's NASA93 and Desharnais paired samples are small, and repeated holdouts share projects across splits. In Studies 2 to 4, cluster bootstraps rest on unequal clusters (116 in CESAW and 219 in JOSSE, and 49 in SiP's robustness check), and JOSSE's heavy-tailed errors make its mean contrasts imprecise. Projects recur across periods, so project × period clusters can understate uncertainty; a post hoc bootstrap over whole projects gave wider intervals and the same decisions, though SiP has only 15 test projects. The post hoc sign-flip permutation check also assumes that the flipped clusters are independent. Flipping whole projects is the more conservative version, and under it CESAW's secondary A\* versus C contrast on log error was no longer significant (permutation Holm p = 0.17, against a tail area of 0.031 in Table 7). Post hoc results are descriptive.

**External validity.** All datasets are public and historical. Study 1's benchmarks are small and old. Studies 2 to 4 are conducted on one small company, four Team Software Process organisations and a collection of open-source projects; JOSSE's primary population is therefore not a random sample, since Spring and the archived JBoss projects lack any history that can be retrieved. The task-level results say nothing about story points or about organisations whose estimates carry less information.

# Conclusion

Four studies on six public datasets examined point predictions and prediction intervals for software effort. On project-level benchmarks, conformal intervals reached about their nominal coverage as a median over runs, but some standard point models failed by many orders of magnitude, and no predictor could be shown to be known at project start. On three task-level datasets with recorded estimates and locked protocols, ML that combined task context with the estimate never predicted effort clearly better than the better of the raw and calibrated estimate. No clear improvement over the calibrated estimate was established in SiP or JOSSE, and in CESAW it beat the calibrated estimate but not the raw one. Only JOSSE showed issue by issue that the estimate preceded the work; in SiP the order is known to the day, and CESAW plans may have been revised. Calibration helped in two datasets and hurt in the third, and in JOSSE's out-of-time evaluation, choosing it by validation on local history kept most of calibration's gain (3.9 of 4.6 h), a rule that still needs testing in other organisations. Intervals around a calibrated estimate were 24% to 54% narrower than around the raw estimate at 80%, but their coverage depended on estimate size, period and organisation in ways that differed between datasets. Future evaluations should compare against both the raw and the calibrated estimate, validate in time order with predictor values as they stood when the estimate was made, and report interval coverage by subgroup as well as pooled. Mondrian conformal intervals and prospective collection of dated project-level predictors are the next steps.

# Back matter

**Author Contributions:** Rejuan Ahmed Ruhan was responsible for software development, methodology, formal analysis, validation of results and preparation of the original manuscript. Niloy Kanti Dhar was responsible for data curation, statistical evaluation, literature review, reference compilation and manuscript preparation, including review and editing. Both authors contributed to the analysis and interpretation of the results and approved the final manuscript.

**Approval:** All authors have read and approved the submitted version of the manuscript.

**Funding:** This research received no external funding.

**Institutional Review Board Statement:** Not applicable. The studies used public datasets under their licence terms. People appear only as numeric identifiers in SiP and CESAW, no person field was used from JOSSE, and no attempt was made to identify individuals.

**Informed Consent Statement:** Not applicable.

**Data Availability Statement:** Code, configurations, locked protocols with their SHA-256 hashes, synthetic tests and aggregate results for all four studies are maintained at https://github.com/raruhan6-ops/EstiCalibre and archived on Zenodo at https://doi.org/10.5281/zenodo.25050558. Raw data are not available for redistribution but can be obtained from their sources: China [27], NASA93 [28], Desharnais via DASE [30], SiP [39], CESAW [40] and JOSSE [42]. JOSSE change histories are derived from the public Jira instances of the Apache and Red Hat projects (issues.apache.org and issues.redhat.com). Study 1 point and interval results for each panel, model and scale are provided in Supplementary Tables S1 and S2, and the data, protocol and configuration hashes, code commit and software versions for each run are provided in Supplementary Table S3. Full result records for Studies 2 to 4, A\* coefficients for every origin and the post hoc checks reported here are in the same repository and archive. Published tables contain aggregates only, with groups of fewer than 30 units suppressed.

**Use of Generative AI:** Generative AI (Anthropic's Claude) was used to assist with software development, analysis scripting and manuscript preparation. Rejuan Ahmed Ruhan and Niloy Kanti Dhar designed the studies, established the research protocols, made the methodological and analytical decisions, verified the results against the archived records and reviewed the manuscript. Both authors take full responsibility for the accuracy, integrity and content of the work.

**Acknowledgments:** Not applicable.

**Conflicts of Interest:** The authors declare no conflict of interest.

# About the authors

**Rejuan Ahmed Ruhan** is a final-year undergraduate in Software Engineering at the School of Computer Science and Artificial Intelligence, Zhengzhou University, China. For this work Ruhan built and tested the EstiCalibre analysis pipeline, ran and verified the analyses, and co-wrote the manuscript. Research interests include software effort estimation, empirical software engineering and reproducible machine-learning pipelines.

**Niloy Kanti Dhar** is an undergraduate in the Department of Mathematics, School of Liberal Arts and Sciences, at the University of Lynchburg, Virginia, USA, with a double major in Statistics and Data Science and Mathematics. For this work Dhar prepared the datasets, led the statistical evaluation, compiled the references and co-wrote the manuscript. Research interests include statistical learning, uncertainty quantification and applied data analysis.

# References

[1] Jørgensen M. A review of studies on expert estimation of software development effort. Journal of Systems and Software, 2004; 70:37–60. doi: https://doi.org/10.1016/S0164-1212(02)00156-5
[2] Jørgensen M. Forecasting of software development work effort: Evidence on expert judgement and formal models. International Journal of Forecasting, 2007; 23:449–462. doi: https://doi.org/10.1016/j.ijforecast.2007.05.008
[3] Vovk V, Gammerman A, Shafer G. Algorithmic Learning in a Random World. New York: Springer, 2005. doi: https://doi.org/10.1007/b106715
[4] Lei J, G'Sell M, Rinaldo A, Tibshirani RJ, Wasserman L. Distribution-free predictive inference for regression. Journal of the American Statistical Association, 2018; 113:1094–1111. doi: https://doi.org/10.1080/01621459.2017.1307116
[5] Papadopoulos H, Papatheocharous E, Andreou AS. Reliable confidence intervals for software effort estimation. In: Proceedings of the AIAI-2009 Workshops, 2009; 211–220.
[6] Song L, Minku LL, Yao X. Software effort interval prediction via Bayesian inference and synthetic bootstrap resampling. ACM Transactions on Software Engineering and Methodology, 2019; 28(1):Article 5. doi: https://doi.org/10.1145/3295700
[7] Alhamed M, Storer T. Evaluation of context-aware language models and experts for effort estimation of software maintenance issues. In: 2022 IEEE International Conference on Software Maintenance and Evolution (ICSME), 2022; 129–138. doi: https://doi.org/10.1109/ICSME55016.2022.00020
[8] Jørgensen M, Indahl U, Sjøberg D. Software effort estimation by analogy and "regression toward the mean". Journal of Systems and Software, 2003; 68:253–262. doi: https://doi.org/10.1016/S0164-1212(03)00066-9
[9] Sarro F, Moussa R, Petrozziello A, Harman M. Learning from mistakes: Machine learning enhanced human expert effort estimates. IEEE Transactions on Software Engineering, 2022; 48:1868–1882. doi: https://doi.org/10.1109/TSE.2020.3040793
[10] Liu Y, Liu Z. Correcting recorded software effort estimates: An empirical comparison of contextual correction, local calibration, and direct regression. Zenodo preprint (not peer reviewed), version 1, 2026. doi: https://doi.org/10.5281/zenodo.24531049
[11] Ihsine A, Ihsine S. When does combining software-effort estimates help? Evidence from four public project datasets. arXiv preprint arXiv:2611.06948, 2026. doi: https://doi.org/10.48550/arXiv.2611.06948
[12] Whigham PA, Owen CA, MacDonell SG. A baseline model for software effort estimation. ACM Transactions on Software Engineering and Methodology, 2015; 24(3):Article 20. doi: https://doi.org/10.1145/2738037
[13] Sarro F, Petrozziello A. Linear programming as a baseline for software effort estimation. ACM Transactions on Software Engineering and Methodology, 2018; 27(3):Article 12. doi: https://doi.org/10.1145/3234940
[14] Choetkiertikul M, Dam HK, Tran T, Pham T, Ghose A, Menzies T. A deep learning model for estimating story points. IEEE Transactions on Software Engineering, 2019; 45(7):637–656. doi: https://doi.org/10.1109/TSE.2018.2792473
[15] Tawosi V, Moussa R, Sarro F. Agile effort estimation: Have we solved the problem yet? Insights from a replication study. IEEE Transactions on Software Engineering, 2023; 49(4):2677–2697. doi: https://doi.org/10.1109/TSE.2022.3228739
[16] Lokan C, Mendes E. Investigating the use of duration-based moving windows to improve software effort prediction: A replicated study. Information and Software Technology, 2014; 56(9):1063–1075. doi: https://doi.org/10.1016/j.infsof.2014.02.008
[17] Nguyen V, Huynh T, Boehm B, Huang L, Truong T. Investigating the use of duration-based windows and estimation by analogy for COCOMO. Journal of Software: Evolution and Process, 2019. doi: https://doi.org/10.1002/smr.2176
[18] Bosu MF, MacDonell SG, Whigham PA. Time-aware models for software effort estimation. In: Proceedings of the 32nd International Conference on Software Engineering and Knowledge Engineering (SEKE 2020), 2020; 164–167. doi: https://doi.org/10.18293/SEKE2020-083
[19] Minku LL, Yao X. Which models of the past are relevant to the present? A software effort estimation approach to exploiting useful past models. Automated Software Engineering, 2017; 24:499–542. doi: https://doi.org/10.1007/s10515-016-0209-7
[20] Tashman LJ. Out-of-sample tests of forecasting accuracy: An analysis and review. International Journal of Forecasting, 2000; 16:437–450. doi: https://doi.org/10.1016/S0169-2070(00)00065-0
[21] Montgomery L, Lüders C, Maalej W. An alternative issue tracking dataset of public Jira repositories. In: Proceedings of the 19th International Conference on Mining Software Repositories (MSR 2022), 2022; 73–77. doi: https://doi.org/10.1145/3524842.3528486
[22] Kitchenham BA, Pickard LM, MacDonell SG, Shepperd MJ. What accuracy statistics really measure. IEE Proceedings – Software, 2001; 148(3):81–85. doi: https://doi.org/10.1049/ip-sen:20010506
[23] Shepperd M, MacDonell S. Evaluating prediction systems in software project estimation. Information and Software Technology, 2012; 54:820–827. doi: https://doi.org/10.1016/j.infsof.2011.12.008
[24] Romano Y, Patterson E, Candès EJ. Conformalized quantile regression. In: Advances in Neural Information Processing Systems 32 (NeurIPS 2019), 2019.
[25] Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association, 2007; 102(477):359–378. doi: https://doi.org/10.1198/016214506000001437
[26] Halkjelsvik T, Jørgensen M. From origami to software development: A review of studies on judgment-based predictions of performance time. Psychological Bulletin, 2012; 138(2):238–271. doi: https://doi.org/10.1037/a0025996
[27] Yun FH. China: Effort Estimation Dataset [Data set]. Zenodo, 2010. doi: https://doi.org/10.5281/zenodo.268446
[28] Menzies T. Nasa93 [Data set]. Zenodo, 2008. doi: https://doi.org/10.5281/zenodo.268419
[29] Desharnais JM. Analyse statistique de la productivité des projets informatique à partir de la technique des points de fonction. Master's thesis, Université du Québec à Montréal, 1989.
[30] DASE: Data Analysis in Software Engineering, effort-estimation datasets. GitHub repository danrodgar/DASE, commit 37945fbc20797ce85327dec10591051d7c0a1f6f. https://github.com/danrodgar/DASE
[31] Hoerl AE, Kennard RW. Ridge regression: Biased estimation for nonorthogonal problems. Technometrics, 1970; 12(1):55–67. doi: https://doi.org/10.1080/00401706.1970.10488634
[32] Breiman L. Random forests. Machine Learning, 2001; 45(1):5–32. doi: https://doi.org/10.1023/A:1010933404324
[33] Friedman JH. Greedy function approximation: A gradient boosting machine. The Annals of Statistics, 2001; 29(5):1189–1232. doi: https://doi.org/10.1214/aos/1013203451
[34] Pedregosa F, Varoquaux G, Gramfort A, et al. Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 2011; 12:2825–2830.
[35] Wilcoxon F. Individual comparisons by ranking methods. Biometrics Bulletin, 1945; 1(6):80–83. doi: https://doi.org/10.2307/3001968
[36] Holm S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics, 1979; 6:65–70.
[37] Efron B, Tibshirani RJ. An Introduction to the Bootstrap. New York: Chapman & Hall/CRC, 1993. doi: https://doi.org/10.1201/9780429246593
[38] Jones DM, Cullum S. A conversation around the analysis of the SiP effort estimation dataset. arXiv preprint arXiv:1901.01621, 2019. doi: https://doi.org/10.48550/arXiv.1901.01621
[39] Cullum S, Software in Partnership Ltd. SiP task effort estimation dataset [Data set]. GitHub repository Derek-Jones/SiP_dataset, commit fed32c65e974bdcabd417c695508fed05f93c215, 2019. https://github.com/Derek-Jones/SiP_dataset
[40] Nichols WR. CESAW Project Data Fact sheets [Data set]. Carnegie Mellon University, 2019. doi: https://doi.org/10.1184/R1/9922697.v1
[41] Jones DM, Nichols WR. The CESAW dataset: a conversation. arXiv preprint arXiv:2106.03679, 2021. doi: https://doi.org/10.48550/arXiv.2106.03679
[42] Alhamed M, Storer T. JOSSE: A software development effort dataset annotated with expert estimates (Version 1.0) [Data set]. Zenodo, 2022. doi: https://doi.org/10.5281/zenodo.7022735
[43] Koenker R, Bassett G. Regression quantiles. Econometrica, 1978; 46(1):33–50. doi: https://doi.org/10.2307/1913643
[44] Field CA, Welsh AH. Bootstrapping clustered data. Journal of the Royal Statistical Society: Series B, 2007; 69(3):369–390. doi: https://doi.org/10.1111/j.1467-9868.2007.00593.x
