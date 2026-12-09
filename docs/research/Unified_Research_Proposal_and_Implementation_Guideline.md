# Unified Research Proposal and Complete Implementation Guideline

## Planning-Stage Software Development Effort Estimation with Explainable Machine Learning and Conformal Prediction: A Two-Study Empirical Investigation

**Document purpose:** Integrate the original Research Proposal 9 with the completed EstiCalibre v0.5 retrospective study and a new planning-stage dataset study.

**Document status:** Research design recommendation, not a claim that the new dataset audit or experiments have already been completed.

**Core recommendation:** Preserve EstiCalibre v0.5 as a frozen retrospective study. Add a separate, carefully audited planning-stage validation study using a dataset whose documentation supports the timing of estimates and predictors. Reuse the validated code, models, interval methods, metrics, and audit practices from EstiCalibre, but do not pool incompatible datasets or retroactively change the v0.5 results.

---

# Part I. Executive Research Plan

## 1. The research problem and the proposed solution

The original Proposal 9 aimed to develop an uncertainty-aware software effort estimation framework that would return a central effort estimate, a prediction interval, and an explanation of influential project characteristics. It also proposed studying the effect of limited historical training data and building a practical estimator prototype.

EstiCalibre v0.5 completed a substantial empirical investigation of point prediction and uncertainty methods on historical software effort benchmarks. It used China, NASA93, and Desharnais in 11 retrospective feature panels; evaluated five estimator classes and three interval procedures; and completed a descriptive China training-size experiment. However, the v0.5 manuscript correctly states that the reviewed stored predictors were not verified as available immediately before project execution. It therefore supports retrospective benchmark claims, not validated project-start decision-support claims.

The recommended solution is a two-study research programme:

- **Study 1 — Retrospective benchmark study:** Retain EstiCalibre v0.5 as completed and frozen. Use it to report the behavior and limitations of prediction models and uncertainty methods on historical benchmark panels.
- **Study 2 — Planning-stage validation study:** Conduct a new experiment using a project-level dataset with documented planning-stage estimate fields and subsequently recorded actual effort. ISBSG is the first project-level candidate. The new study must pass a release-specific data and timing audit before the protocol is frozen.
- **Practical artifact — Smart Software Effort Estimator:** Use only the Study 2 model and feature set that pass the evidence audit. The prototype should communicate estimates, uncertainty intervals, explanation, and warnings about unsupported inputs or extrapolation.

The two studies are linked by methods and research questions, but they have different prediction settings and estimands. They must be reported separately and must not be merged into one training table.

## 2. Recommended final title

**Planning-Stage Software Development Effort Estimation with Explainable Machine Learning and Conformal Prediction: A Two-Study Empirical Investigation**

Alternative title for a thesis or umbrella research programme:

**Evidence-Aware Software Development Effort Estimation: Retrospective Benchmarking and Planning-Stage Validation with Explainable Machine Learning and Conformal Prediction**

Use the first title for the new planning-stage paper. Use the second for the combined thesis or programme that contains both studies.

## 3. Research architecture at a glance

| Component | Purpose | Data | Status |
|---|---|---|---|
| Study 1 | Compare point estimators and uncertainty methods retrospectively | China, NASA93, Desharnais; frozen v0.5 panels | Completed; retain unchanged |
| Study 2 | Predict completed-project effort from documented planning-stage data | ISBSG first; subject to release-specific audit and access | Proposed; not yet approved for execution |
| Task-level extension | Test whether methods can transfer to individual task effort | CESAW and/or SiP, analyzed separately | Optional; only after project-level study |
| Prototype | Present planning-stage estimate, interval, and explanation | Study 2 approved model | Proposed |

## 4. The single most important methodological rule

**A field is not a valid planning-stage predictor merely because it appears in a historical project dataset.** Its meaning and timing must be supported by a data dictionary, collection protocol, dated project artifact, or other traceable evidence.

For the new study, define the prediction cutoff explicitly. The recommended operational cutoff is:

> **The end of the formal project-planning activity and before the project enters the execution activities defined by the selected dataset.**

Only variables documented as available by that cutoff may enter the primary planning-stage model. Variables with unclear timing must be excluded from the primary feature set and may be assessed in a separately labelled sensitivity analysis. Variables derived from completed work must not be used as predictors.

For ISBSG, an official field-description document for an older release defines `Size estimate` and `Effort estimate` as estimates made during the Planning activity and defines `Summary Work Effort` as total effort hours recorded against the project. This is promising evidence, but the exact field definitions and availability must be checked against the precise 2026 or other release actually obtained. Do not assume that an older release dictionary automatically proves the definitions or completeness of the current extract.

---

# Part II. Modified Research Proposal

## 5. Proposed abstract

Software development effort estimation supports project planning, budgeting, staffing, and resource allocation. Conventional estimation approaches often return a single effort value, although the actual effort of a future project is uncertain. Machine-learning methods may improve prediction, but their practical value depends on the timing and reliability of their input data, their performance relative to estimates already produced by project teams, and the quality of the uncertainty information they provide.

This research programme investigates software development effort estimation through two connected but distinct empirical studies. Study 1 is a completed retrospective benchmark investigation using China, NASA93, and Desharnais datasets under the frozen EstiCalibre v0.5 protocol. It compares statistical and machine-learning estimators and evaluates split conformal prediction, quantile regression, and conformalized quantile regression. Study 2 is a proposed planning-stage validation study using a project-level dataset whose field definitions and data-collection process support the use of documented planning-stage information. ISBSG is the primary candidate, subject to a release-specific audit of field definitions, project coverage, data quality, access rights, and usable observations. The new study will compare the original planning effort estimate, machine learning without that estimate, and a hybrid model that includes it. Prediction intervals will be evaluated for empirical coverage, width, and interval score. The study will also examine the effect of training-data availability, temporal generalization where dates permit, and the stability of model explanations.

The research will preserve the retrospective and planning-stage estimands separately. It will not pool incompatible project and task datasets or imply that retrospective benchmark results establish project-start performance. The intended contributions are a reproducible comparative evaluation, evidence on the incremental value of machine learning over planning estimates, an assessment of uncertainty calibration under limited data, and an explainable software effort estimation prototype.

**Keywords:** software effort estimation; planning-stage prediction; software project estimation; explainable machine learning; conformal prediction; prediction intervals; quantile regression; data leakage; temporal validation; empirical software engineering.

## 6. Background and motivation

Software projects require estimates of the human effort needed to complete development. Errors in these estimates can affect budgets, schedules, team allocation, and project feasibility. A point estimate alone does not show how much uncertainty surrounds the prediction. Prediction intervals provide a range of plausible effort outcomes, but their usefulness depends on both empirical coverage and width.

The original Proposal 9 focused on comparing uncertainty-estimation methods under limited training data and different project characteristics. It proposed statistical regression, Random Forest, Gradient Boosting, quantile regression, split conformal prediction, conformalized quantile regression, bootstrap intervals, SHAP explanations, and a software prototype.

The completed EstiCalibre v0.5 work established a reproducible retrospective benchmark workflow. It also revealed a central limitation: field names and historical values do not establish when information was available to an estimator. To complete the original practical objective, the next study must use a prediction cutoff and data fields whose availability can be documented.

## 7. Problem statement

There are three related problems:

1. **Prediction quality:** It is not sufficient to compare machine-learning models only with each other. Their accuracy should also be compared with an existing project-planning effort estimate where one is available.
2. **Uncertainty quality:** A useful estimate should communicate the likely error range. Prediction intervals must be assessed for empirical coverage, width, and interval score rather than coverage alone.
3. **Evidence and timing:** Historical software effort datasets often contain project attributes recorded at different lifecycle stages. Using post-planning or post-completion information in a planning-stage model can produce leakage and overstate the model's usefulness.

The research addresses these problems by preserving the completed retrospective study and conducting a new planning-stage validation study with a formal predictor-timing audit.

## 8. Research aim

To develop and empirically evaluate an evidence-aware framework for software development effort estimation that compares planning-stage human estimates with explainable machine-learning predictions and produces calibrated prediction intervals, while also examining retrospective benchmark performance and the effects of limited training data.

## 9. Specific objectives

### Study 1 — Completed retrospective study

1. Preserve and report the frozen EstiCalibre v0.5 results without changing its dataset scope, feature panels, inferential family, or historical outputs.
2. Explain the strengths and limitations of retrospective software effort prediction and uncertainty estimation on small, heterogeneous benchmark datasets.

### Study 2 — New planning-stage validation

3. Identify a project-level dataset with documented planning-stage estimate fields and subsequently recorded actual effort.
4. Audit every candidate predictor for definition, lifecycle timing, missingness, provenance, and leakage risk.
5. Compare an existing planning effort estimate, machine-learning models that do not use that estimate, and a hybrid model that includes it.
6. Compare split conformal prediction, conformalized quantile regression, and ordinary quantile regression for coverage and informativeness.
7. Investigate how reducing the training sample affects prediction error, interval width, and calibration.
8. Evaluate temporal generalization where reliable project dates and sufficient observations are available.
9. Assess the stability and limitations of SHAP explanations.
10. Develop a prototype that presents a point estimate, uncertainty interval, explanation, and data-domain warning using only approved planning-stage inputs.

## 10. Research questions

| ID | Research question | Main evidence |
|---|---|---|
| RQ1 | How do planning-stage machine-learning predictions compare with the original human/project-team effort estimate? | Paired test-project errors for the human baseline, ML-only models, and hybrid model |
| RQ2 | Which uncertainty-estimation method provides the best balance between target coverage and interval informativeness? | PICP, MPIW, NMIW, interval score, and their uncertainty |
| RQ3 | How does the amount of historical training data affect point-prediction accuracy and prediction-interval quality? | Repeated 100%, 75%, 50%, and 25% proper-fit conditions with fixed calibration/test membership per repetition |
| RQ4 | Does planning-stage model performance remain stable when evaluation moves from random holdout to a later chronological period? | Separate chronological train/calibration/test analysis, if dates support it |
| RQ5 | Which planning-stage characteristics influence predictions, and how stable are those explanations across repetitions and datasets? | SHAP summaries, rank stability, direction checks, and subgroup summaries |
| RQ6 | How do the conclusions from the planning-stage study compare conceptually with the retrospective EstiCalibre benchmarks? | Separate, non-pooled synthesis of results and limitations |

## 11. Hypotheses

Hypotheses must be finalized before the new held-out test results are examined. They should not be written as if their outcomes are already known.

| ID | Proposed hypothesis | Testing approach |
|---|---|---|
| H1 | At least one ML-based planning-stage model will have lower absolute prediction error than the original effort estimate baseline. | Paired project-level comparison of absolute errors; report effect size and confidence interval |
| H2 | The hybrid model combining the planning effort estimate with other approved planning-stage predictors will improve prediction accuracy over the effort-estimate baseline. | Paired comparison of hybrid and human-baseline absolute errors |
| H3 | CQR will produce more adaptive intervals than residual split conformal, while empirical coverage remains reasonably close to the nominal level under the evaluated random-split conditions. | Compare interval width and interval score conditional on observed coverage; avoid assuming superiority in advance |
| H4 | Reducing the proper-fit sample will generally worsen point prediction and/or interval informativeness. | Repeated subsampling experiment with calibration and test sets held fixed within repetition |
| H5 | Model performance and interval quality will differ between random-holdout and chronological evaluation if the project population changes over time. | Separate random and temporal holdout analyses; describe rather than presume distribution shift |
| H6 | Explanations of influential predictors will show measurable variation across resamples, and some predictors will be more stable than others. | Rank correlation, top-k overlap, and direction/attribution stability across repeated fits |

For H1 and H2, use a predeclared primary loss measure (recommended: MAE) and a single confirmatory comparison family. Other metrics should be secondary. If multiple models are compared, define the family and multiplicity correction before opening the new test results.

## 12. Expected research contributions

1. **Retrospective empirical evidence:** A completed and audited comparison of software effort prediction and interval methods on the frozen EstiCalibre v0.5 benchmark scope.
2. **Planning-stage evidence:** A new dataset study in which predictor definitions and timing are audited against a declared planning cutoff.
3. **Incremental-value comparison:** A direct comparison between the original planning effort estimate, ML without that estimate, and a hybrid ML model.
4. **Uncertainty evaluation:** An assessment of coverage, width, interval score, and calibration behavior under data scarcity.
5. **Explainability:** Evidence about the stability and limitations of model explanations rather than a single feature-importance chart.
6. **Practical artifact:** A prototype that only accepts predictors approved for the planning-stage use case and displays uncertainty and out-of-domain warnings.

A claim of novelty must be justified through a focused literature review. It is not sufficient to claim that machine learning, ISBSG, conformal prediction, or SHAP has not previously been used for software effort estimation. Existing studies already use ISBSG and ML methods. The intended distinction should be framed around the audited planning-time information, the direct comparison with an existing effort estimate, uncertainty calibration, data availability, and the combined evidence design—subject to confirmation by the literature review.

---

# Part III. Dataset Strategy and Evidence Audit

## 13. Recommended dataset roles

| Dataset | Unit of analysis | Proposed role | Important qualification |
|---|---|---|---|
| China | Completed software project | Study 1 retrospective benchmark | Do not re-label the existing v0.5 features as project-start predictors |
| NASA93 | Completed software project | Study 1 retrospective benchmark | Historical COCOMO data; timing of individual predictors was not verified for project-start use in v0.5 |
| Desharnais | Completed software project | Study 1 retrospective benchmark | Preserve the approved v0.5 panels and exclusions |
| ISBSG Development & Enhancement | Project/release/sprint records depending on row definition | Primary candidate for Study 2 | Confirm exact release dictionary, actual usable project count, duplicate identifiers, planning fields, actual effort definition, and license |
| CESAW | Individual development task nested in 45 projects | Optional task-level extension | Do not combine task rows with project-level records; handle project/developer clustering |
| SiP | Individual task | Optional task-level replication | Estimate/start/completion dates are date-level; same-day estimate/start is common, so within-day order is not proven |
| JOSSE | Open-source development/maintenance issue or task | Optional future task-level comparison | Expert estimates exist for only a subset (reported as 19%); timing and representativeness need separate audit |

### 13.1 ISBSG — primary project-level candidate

The ISBSG website currently advertises a 2026 Development and Enhancement release containing more than 13,718 project records and a free sample. Its public description lists project descriptions, size and effort attributes, defects, schedule details, effort per phase, architecture, development/enhancement techniques, and platform details.

A publicly accessible ISBSG field-description document for an older release defines:

- `Size estimate` as an estimate of functional size made during the Planning activity.
- `Effort estimate` as an estimate of project effort in hours made during the Planning activity.
- `Summary Work Effort` as total effort in hours recorded against the project.

These definitions make ISBSG a strong candidate. However, because the accessible field-description document is for an older release, obtain and inspect the data dictionary that corresponds exactly to the release downloaded for this project. Record its release label, version/date, source URL, checksum, and terms. If the current dictionary does not preserve the same field definitions, update the protocol before modelling.

**Recommended primary target:** actual recorded project work effort, provisionally `Summary Work Effort`, subject to the exact current release definition and a project-scope audit. Prefer records whose reported project activity scope covers a consistent lifecycle. Do not substitute a normalized or derived effort field without documenting that it may contain normalization or estimation.

**Recommended baseline:** `Effort estimate`, only if the exact downloaded release confirms that it represents a planning-stage estimate for the same project effort scope and measurement unit as the target.

**Recommended secondary predictor:** `Size estimate`, only if the current release dictionary confirms the planning-stage definition and the field is sufficiently complete.

**Critical row-identity check:** Some ISBSG releases describe repeated Project IDs where a project has been recorded under more than one functional size measurement. Determine whether the obtained extract contains this structure. Do not count multiple size-measurement rows for one project as independent projects. Choose one predeclared measurement approach per project or use a project-level clustered analysis.

**Data access:** Start with the free sample and confirm what fields and rows it contains. The current ISBSG subscription page advertises a one-year, single-user data subscription priced at $3,000. Verify current price, currency, academic access, permitted use, and redistribution restrictions directly with ISBSG before budgeting or purchasing.

### 13.2 CESAW — task-level extension

The CESAW dataset paper describes 61,817 tasks from 45 projects conducted using the Team Software Process. The released task information includes planned task time, actual task time, task start and completion timestamps, project/task identifiers, phase information, and work-breakdown-structure identifiers. The paper describes a planning process involving work breakdown and task effort estimation.

CESAW is potentially useful for an additional task-level study. However:

- The unit is a task, not a completed project.
- Tasks are nested in projects and potentially in teams/developers; observations are not independent.
- Splitting individual task rows randomly can put tasks from the same project into both training and test data, creating leakage through project-specific context.
- Use project-grouped evaluation for claims about unseen projects. With only 45 projects, the independent cluster count is modest.
- The planned task-time field and workflow documentation support a planning interpretation, but inspect the data dictionary and underlying process before claiming exact per-task estimate timestamps.

For these reasons, CESAW should be an optional replication or extension, not merged into the ISBSG project-level primary analysis.

### 13.3 SiP — supplementary task-level dataset

The SiP repository includes task estimates, actual effort, project identifiers, and an `est-act-dates.csv` file with `EstimateOn`, `StartedOn`, and `CompletedOn` date fields. The published analysis reports that estimate and start dates are the same day for a large proportion of unique tasks (approximately 88.9% in the inspected analysis).

The presence of these date fields is useful, but dates without time-of-day values do not establish the ordering of an estimate and task start when they occur on the same day. Therefore:

- Use SiP as a supplementary task-level replication, not as the strongest evidence for strict pre-start timing.
- Exclude same-day cases from the strict-timing subset unless other logs establish within-day order.
- Report a sensitivity analysis that includes same-day cases under a weaker timing assumption.
- Check the repository license. The published license is CC BY-NC-ND 4.0, which restricts derivative redistribution. Do not redistribute transformed data unless the license holder permits it.

### 13.4 JOSSE — optional future source

JOSSE contains JIRA issues from Apache, JBoss, and Spring projects with actual effort annotations; the dataset description reports expert estimates for 19% of issues. This may support a task-level human-estimate comparison for the subset with estimates, but it is not automatically suitable for strict task-start prediction. Check the estimate-generation process, timestamp relationship, missingness mechanism, and target provenance before inclusion.

## 14. Dataset acceptance checklist (go/no-go gate)

Do not begin Study 2 model training until this checklist is completed.

### A. Provenance and release

- [ ] Official source and exact dataset version/release recorded.
- [ ] Download date and file checksum recorded.
- [ ] Data dictionary for that exact release obtained.
- [ ] License and academic use conditions reviewed.
- [ ] Publication, redistribution, and derived-data restrictions recorded.

### B. Unit of analysis and identifiers

- [ ] Unit of analysis is explicitly defined (project, release, sprint, or task).
- [ ] Stable project/task identifier exists or an acceptable grouping method is documented.
- [ ] Duplicate IDs and multiple measurement rows are audited.
- [ ] Repeated tasks/projects are not treated as independent observations without justification.

### C. Timing evidence

- [ ] Prediction cutoff is stated in one sentence.
- [ ] Each candidate predictor has a documented lifecycle-availability stage.
- [ ] Planning-stage estimate fields are verified in the current release dictionary.
- [ ] Project/task start chronology is available or its absence is disclosed.
- [ ] Same-day/ambiguous timestamp cases are quantified.
- [ ] Features recorded during execution or after completion are marked post-event and excluded.

### D. Outcome validity

- [ ] Actual effort target definition is documented.
- [ ] Unit (person-hours, person-days, person-months) is consistent within the primary analysis.
- [ ] Target covers a consistent project/task scope.
- [ ] Target is recorded actual effort rather than an unlabelled normalized estimate.
- [ ] Missing, zero, negative, and implausible effort values are investigated.

### E. Sample feasibility

- [ ] Complete-case counts are reported for all required fields.
- [ ] Missingness is summarized by field and project subgroup.
- [ ] Enough observations remain for proper-fit, calibration, and test partitions.
- [ ] Calibration sample is large enough for the target conformal level; the finite-sample minimum is not mistaken for a stability recommendation.
- [ ] Test sample is large enough for useful coverage uncertainty estimates.
- [ ] If groups/clusters exist, the number of independent projects/teams is reported.

**Go decision:** Approve the dataset for the primary planning-stage study only if provenance, target, timing, unit of analysis, leakage review, and sample feasibility are all documented. Otherwise, either narrow the claim, use a different dataset, or move the source to an explicitly exploratory task-level extension.

## 15. Feature timing register template

Create one row per candidate variable. A recommended CSV/XLSX schema is:

| Column | Meaning |
|---|---|
| `dataset_version` | Exact release/version |
| `field_name` | Original column name |
| `field_definition` | Official definition |
| `source_url` | Link to dictionary or source evidence |
| `availability_stage` | Planning / pre-execution / execution / post-completion / unknown |
| `timestamp_available` | Yes / no / partial |
| `leakage_risk` | None identified / possible / direct |
| `decision` | Primary / sensitivity only / exclude |
| `decision_reason` | Explanation and evidence |
| `reviewer` | Person reviewing the field |
| `review_date` | Date of decision |

Use three evidence classes:

- **Class A — directly documented:** the source states the information is produced during planning or earlier, and the current release dictionary matches.
- **Class B — process-documented but not row-timestamped:** the workflow says the field is generated during planning, but individual record timestamps are not available.
- **Class C — uncertain or post-event:** timing is ambiguous, occurs after the cutoff, or is based on completed-project outcomes.

Primary model features should normally be Class A. Class B may be included only if the study explicitly defines the claim as process-documented planning-stage prediction and includes sensitivity analyses. Class C is excluded from the primary model.

---

# Part IV. Study 2 Methodology

## 16. Prediction scenario and estimand

**Prediction cutoff:** end of formal project planning, before the project enters execution, as defined by the exact data source and its lifecycle fields.

**Prediction target:** actual recorded effort for the defined project scope.

**Estimand:** prediction error and interval quality for a previously unseen project drawn from a population comparable to the evaluated planning-stage data, under the stated random-split assumptions. A separate chronological experiment estimates performance on a later time period when data support it.

Do not call the study prospective data collection unless new estimates are recorded before future project execution. A historical dataset with documented planning-stage fields supports a retrospective analysis of planning-stage predictions, not necessarily a prospective field trial.

## 17. Three prediction conditions

The central experiment should compare these conditions on exactly the same held-out projects:

| Condition | Inputs | What it tests |
|---|---|---|
| A — Human/planning baseline | Original planning `Effort estimate` only | How well the original planning estimate predicts recorded actual effort |
| B — ML-only | Other approved planning-stage project characteristics, excluding `Effort estimate` | Whether ML can estimate effort without using the existing human estimate |
| C — Hybrid | Original planning estimate plus other approved planning-stage characteristics | Whether ML can add value to the planning estimate |

Optional Condition D can be a simple historical median or an approved size/productivity analogy baseline. Do not add many baselines unless they answer a clear research question.

**Fairness requirement:** Conditions A, B, and C must use identical project-level train/calibration/test memberships. Any feature set must be restricted to information approved at the prediction cutoff. The outcome and post-event fields must never be used as predictors.

## 18. Models

### Statistical baselines

1. Training-set median predictor.
2. Linear Regression.
3. Ridge Regression.

### Machine-learning models

4. Random Forest Regression.
5. Gradient Boosting Regression (or a clearly specified Scikit-learn implementation).

Optional additional model: HistGradientBoosting or XGBoost, only if the sample size and feature set justify it. Avoid expanding the model list merely to increase the number of comparisons.

### Human estimate baseline

Use the dataset's planning effort estimate as a prediction in native hours. Evaluate it directly against actual effort. Do not train or tune this baseline.

### Target transformations

- Make raw-effort prediction the primary analysis if models can be fitted adequately.
- Evaluate `log1p(effort)` models as a predeclared sensitivity analysis.
- Back-transform predictions carefully and document the estimand (conditional mean vs median) affected by transformation.
- Inspect predictions for extreme extrapolation, especially outside the feature range of the proper-fit set.
- Do not silently clip extreme predictions. If a nonnegative or bounded prediction rule is used, define it in advance and report unclipped sensitivity results.

## 19. Uncertainty-estimation methods

Recommended core methods:

1. **Ordinary quantile regression:** estimate lower and upper conditional quantiles. This is a useful adaptive baseline but does not automatically guarantee target coverage.
2. **Split conformal prediction:** fit a point model on the proper-fit set, estimate absolute residuals on a separate calibration set, and use the conformal finite-sample order statistic to form a marginal prediction interval under exchangeability.
3. **Conformalized Quantile Regression (CQR):** fit lower and upper quantile models on proper-fit data and calibrate their interval scores on a separate calibration set.

Optional sensitivity method:

4. **Bootstrap predictive intervals:** include only if the implementation captures both model-fitting variability and residual/outcome variability. The spread of bootstrap model predictions alone is not a complete prediction interval.

Recommended nominal levels: 80% and 90%. Include 95% only where the calibration sample and data quality support meaningful evaluation. For every interval, report empirical coverage and width together. A wide interval can achieve high coverage but provide little practical information.

Conformal coverage is marginal under the relevant exchangeability assumptions. It does not promise conditional coverage for every project subgroup and does not automatically remain valid under time or organization distribution shift.

## 20. Evaluation metrics

### Point predictions

- MAE — primary point-loss measure.
- RMSE — emphasizes large errors.
- Median Absolute Error — robust summary under heavy-tailed errors.
- R-squared — secondary descriptive measure; do not use alone.
- Prediction-tail summary — minimum, median, 95th percentile, maximum, and count of extreme predictions.

### Prediction intervals

- PICP — empirical prediction interval coverage probability.
- MPIW — mean prediction interval width.
- NMIW — normalized width, with the denominator defined consistently (recommended median actual effort in the test set, reported with the definition).
- Interval score — proper interval score that penalizes both width and misses.
- Coverage uncertainty — project-level confidence interval or an appropriate binomial/cluster-aware uncertainty summary.

### Comparison with human estimate

For each test project, calculate:

`AE_human = abs(actual_effort - planning_effort_estimate)`

`AE_ML = abs(actual_effort - ML_prediction)`

`AE_hybrid = abs(actual_effort - hybrid_prediction)`

Report paired differences, not only separate aggregate MAEs. A positive improvement should be quantified in the native unit and as a relative change where meaningful.

## 21. Experimental split design

### 21.1 Primary random repeated split

To reuse EstiCalibre's proven structure, begin with repeated 60/20/20 partitions:

- 60% proper-fit/training;
- 20% calibration;
- 20% untouched test.

Use a predeclared list of outer seeds. Ensure test observations are not used for preprocessing, feature selection, hyperparameter tuning, threshold decisions, or calibration. All transformations must be learned on proper-fit data only.

If the audited ISBSG dataset has substantial duplicate project IDs, split and evaluate at the independent project level rather than row level. Do not allow different rows belonging to the same project to cross partitions.

### 21.2 Chronological evaluation

If project dates are sufficiently reliable, run an additional temporal evaluation:

- earlier projects: proper-fit/training;
- intermediate later projects: calibration;
- most recent projects: test.

Choose date cutoffs before examining test performance. Ensure the prediction features themselves are not post-event fields. This experiment is separate from random holdout; do not mix its p-values or metrics into the random-split family without a predeclared analysis plan.

Chronological evaluation is especially valuable because random splits can allow similar historical contexts to appear in both training and test data. However, the temporal experiment may have smaller samples and should be reported with its own uncertainty and limitations.

## 22. Training-data availability experiment

Use a fixed calibration and test set inside each outer repetition. Reduce only the proper-fit pool:

| Condition | Proper-fit sample |
|---|---:|
| T100 | 100% |
| T75 | 75% |
| T50 | 50% |
| T25 | 25% |

Generate multiple random proper-fit subsamples at each reduced level. Record the exact project IDs in every run. The calibration and test members must not change across training-size conditions within the same repetition.

Evaluate:

- MAE, RMSE and median absolute error;
- PICP at 80% and 90%;
- MPIW, NMIW and interval score;
- variability across subsamples;
- count and magnitude of extreme extrapolations.

Do not assume that reducing training data must monotonically increase MAE or interval width. Treat this as an empirical question.

## 23. Explainability analysis

Use SHAP for tree-based models where technically appropriate. Report:

- mean absolute SHAP values;
- feature rank across repeated fits;
- top-k overlap between runs;
- rank correlations between runs;
- dependence plots for a small number of meaningful features;
- explanations for representative predictions, including at least one high-uncertainty case.

SHAP explains the fitted model's associations; it does not prove causal effects. Do not describe a variable as a causal driver simply because it has a large SHAP value.

For the human estimate and hybrid conditions, explicitly discuss whether the planning estimate dominates model explanations and whether additional features make a measurable incremental contribution.

## 24. Statistical inference plan

Write and freeze this plan before examining the new held-out test results.

1. Declare one primary endpoint for point prediction (recommended MAE).
2. Declare the primary comparison (recommended hybrid model vs planning effort estimate baseline).
3. Define the set of model comparisons and interval comparisons.
4. Choose paired testing at the project level. Use the Wilcoxon signed-rank test for paired absolute errors when appropriate; report paired effect sizes and confidence intervals.
5. Use a project-level paired bootstrap for uncertainty in loss differences. Resample projects, not repeated appearances treated as independent rows.
6. Apply Holm adjustment across a predeclared family of confirmatory tests. Keep exploratory comparisons separate and label them exploratory.
7. Do not treat multiple outer-seed predictions for the same project as independent projects. Aggregate by project or use a method that explicitly accounts for repeated/grouped observations.
8. Report raw p-values, adjusted p-values, effect sizes, and confidence intervals. Statistical significance alone does not establish practical value.

For temporal evaluation, use separate descriptive or predeclared inference. Do not claim conformal validity under arbitrary distribution shift.

---

# Part V. How the Two Studies Are Combined

## 25. What can and cannot be combined

### Can be combined at the research-programme level

- The overall motivation: accurate effort estimates need uncertainty information.
- The statistical methods and software implementations.
- The audit and reproducibility framework.
- The common metric definitions.
- The discussion of model instability, feature timing, calibration, and external validity.
- The thesis-level conclusion about what retrospective evidence and planning-stage evidence each establish.

### Must remain separate

- Raw datasets and training tables.
- Project-level and task-level target variables.
- Dataset-specific effort units and definitions.
- Test partitions and inferential families.
- MAE/RMSE values across incompatible populations.
- Claims about project-start performance.

Do not average the MAEs of China, NASA93, Desharnais, ISBSG, CESAW, and SiP into one overall score. Their units, observation units, populations, feature definitions, and prediction cutoffs differ. Present separate results and then write a qualitative synthesis.

## 26. How to use the completed EstiCalibre evidence

Use Study 1 to motivate and inform Study 2:

- The v0.5 audit practices become the template for the new run manifests.
- The v0.5 extreme `log1p` Linear/Ridge extrapolations motivate prediction-tail and out-of-domain checks.
- The v0.5 calibration-sample discussion motivates explicit planning for calibration size.
- The v0.5 post hoc inferential family motivates a strictly predeclared confirmatory family in Study 2.
- The v0.5 feature-timing limitation motivates the new prediction-time evidence register.

Do not modify the frozen v0.5 results to make the studies appear more comparable. Any corrected or supplemental analysis of v0.5 must be recorded as a separate, versioned analysis and must not silently rewrite the frozen protocol.

## 27. Thesis and publication structure

### Recommended thesis structure

1. Introduction and unified research problem.
2. Related work: software effort estimation, planning estimates, probabilistic prediction, conformal prediction, and explainability.
3. Study 1: Retrospective EstiCalibre v0.5 benchmark study.
4. Study 2: Planning-stage dataset audit and empirical validation.
5. Smart Software Effort Estimator: architecture, implementation, and demonstration.
6. Cross-study discussion, threats to validity, and conclusion.

### Recommended publication strategy

- **Paper A:** Retrospective Software Effort Prediction and Uncertainty on Small Historical Benchmarks. Complete the remaining bibliography, tables, and venue formatting; retain retrospective-only claims.
- **Paper B:** Planning-Stage Software Development Effort Estimation with Explainable Machine Learning and Conformal Prediction. Submit only after Study 2 has passed the data audit and experiments.
- **Software artifact:** Publish the code and prototype only when dataset rights and artifact redistribution rules permit it. Keep raw restricted data out of public repositories.

Whether Paper A and Paper B should ultimately be submitted separately depends on the supervisor's advice and the target journal's novelty/scope requirements. Do not split one dataset's results into multiple papers merely to increase publication count.

---

# Part VI. Software Implementation Guideline

## 28. Recommended technology stack

| Component | Recommended technology | Purpose |
|---|---|---|
| Programming language | Python | Main implementation |
| Data manipulation | pandas, NumPy | Dataset loading, cleaning, validation |
| Statistical analysis | SciPy, statsmodels | Tests, intervals, descriptive analysis |
| Machine learning | scikit-learn | Pipelines, regression, ensembles, cross-validation |
| Quantile models | scikit-learn or statsmodels | Conditional quantile prediction |
| Conformal prediction | MAPIE or a reviewed implementation | Split conformal and CQR |
| Explainability | SHAP | Feature attribution and stability |
| Visualization | Matplotlib, Plotly | Diagnostics and figures |
| Prototype interface | Streamlit | Interactive estimation interface |
| Experiment tracking | MLflow or structured run manifests | Model/run provenance |
| Version control | Git | Code, protocol, and manuscript versioning |

A normal laptop should be sufficient for the proposed models on the public benchmark sizes. Large GPU infrastructure is not a requirement for the core project.

## 29. Proposed repository structure

```text
software-effort-research/
├── README.md
├── pyproject.toml
├── configs/
│   ├── study1_esticalibre_v05.yaml
│   ├── study2_isbsg_planning.yaml
│   └── model_grids.yaml
├── data/
│   ├── raw/                 # ignored; never commit restricted raw data
│   ├── interim/
│   ├── processed/
│   └── data_manifest/
├── docs/
│   ├── unified_research_protocol.md
│   ├── feature_timing_register.csv
│   ├── dataset_rights_register.md
│   └── decision_log.md
├── src/
│   ├── data/
│   │   ├── loaders.py
│   │   ├── validators.py
│   │   ├── duplicate_audit.py
│   │   └── timing_audit.py
│   ├── preprocessing/
│   │   ├── pipelines.py
│   │   └── feature_sets.py
│   ├── models/
│   │   ├── baselines.py
│   │   ├── regression.py
│   │   └── ensembles.py
│   ├── uncertainty/
│   │   ├── split_conformal.py
│   │   ├── quantile.py
│   │   ├── cqr.py
│   │   └── interval_metrics.py
│   ├── explainability/
│   │   ├── shap_analysis.py
│   │   └── stability.py
│   ├── evaluation/
│   │   ├── point_metrics.py
│   │   ├── paired_tests.py
│   │   ├── bootstrap.py
│   │   └── temporal_validation.py
│   └── app/
│       ├── streamlit_app.py
│       └── prediction_service.py
├── experiments/
│   ├── study1_frozen_reference/
│   └── study2_planning_stage/
├── reports/
│   ├── dataset_audit/
│   ├── diagnostics/
│   ├── results/
│   └── figures/
├── tests/
│   ├── test_data_validation.py
│   ├── test_no_leakage.py
│   ├── test_split_integrity.py
│   ├── test_conformal_quantiles.py
│   ├── test_interval_ordering.py
│   └── test_prediction_domain.py
└── manuscript/
    ├── paper_a_retrospective.md
    ├── paper_b_planning_stage.md
    └── references.bib
```

## 30. Minimum audit and software tests

- Dataset checksum and version verification.
- Stable ID uniqueness and duplicate-project checks.
- No project or task group crosses train/calibration/test when a grouped split is required.
- No post-cutoff features enter primary models.
- Preprocessing is fitted only on proper-fit data.
- Calibration observations are not used to fit the base model (for split conformal).
- Test observations are never used for fitting, tuning, feature selection, or calibration.
- Prediction intervals have finite, ordered endpoints.
- Effort predictions and interval endpoints are nonnegative if that constraint is part of the model specification.
- Extreme extrapolation and out-of-range input warnings are recorded.
- Run manifests contain code/config hashes, dataset version/hash, seed, split IDs, feature set, model settings, metrics, and artifact paths.
- Failed or incomplete runs are retained in the audit log and not silently omitted.

## 31. Prototype design

The Smart Software Effort Estimator should contain:

### Input page

- Project profile and application characteristics that are approved at the planning cutoff.
- Functional size estimate and estimation method, if included in the audited feature set.
- Existing planning effort estimate, if included in the selected model condition.
- Clear units and definitions for every input.

### Model page

- Select approved model condition: human baseline, ML-only, or hybrid.
- Display model version and training data scope.
- Validate required fields and refuse unsupported/missing feature combinations.

### Results page

- Predicted effort in the agreed unit.
- Nominal 80% and/or 90% prediction interval.
- Short explanation of influential input values.
- Warning if the input is outside the training-data range or differs materially from the training population.
- Model limitations and the fact that interval coverage is marginal, not guaranteed for every subgroup or under arbitrary distribution shift.

### Evaluation page (research mode)

- Dataset and model comparison charts.
- Point metrics and interval metrics.
- Calibration plots and interval-width summaries.
- Explanation stability summaries.

Do not present the application as a production-ready estimator until the planning-stage study has passed external or temporal validation appropriate to its intended use.

---

# Part VII. Work Plan and Decision Gates

## 32. Recommended six-month schedule

| Period | Activities | Deliverables / gate |
|---|---|---|
| Weeks 1–2 | Freeze EstiCalibre v0.5 as Study 1; inventory code, artifacts, data rights, and manuscript gaps | Frozen Study 1 release and audit checklist |
| Weeks 3–4 | Obtain ISBSG free sample and exact field dictionary; examine CESAW/SiP docs as alternatives | Dataset provenance and rights register |
| Weeks 5–6 | Complete row-level ISBSG audit: field completeness, IDs, duplicates, target, units, timing, missingness | **Gate 1: approve or reject ISBSG for primary Study 2** |
| Weeks 7–8 | Freeze cutoff, feature sets, target, RQs, hypotheses, split plan, primary comparisons, and analysis family | **Gate 2: freeze Study 2 protocol before test analysis** |
| Weeks 9–10 | Implement cleaning, feature pipelines, baseline and statistical models | Validated preprocessing and baseline outputs |
| Weeks 11–12 | Train ML models and tune within proper-fit data only | Model comparison results |
| Weeks 13–14 | Implement split conformal, quantile regression, and CQR | Interval prediction outputs and tests |
| Weeks 15–16 | Training-size and temporal experiments | Robustness and generalization results |
| Weeks 17–18 | SHAP analysis and explanation stability | Explanation report |
| Weeks 19–20 | Statistical inference, figures, audit, and error analysis | Complete Study 2 results package |
| Weeks 21–22 | Build and test Streamlit prototype using approved feature sets | Demonstrable application |
| Weeks 23–24 | Write Paper B / thesis chapter; finish Paper A bibliography and venue formatting; supervisor review | Submission-ready drafts subject to review |

If ISBSG access is delayed or the free sample is not adequate, do not pretend the dataset audit is complete. Use the decision gate to either request academic access, revise the project to a justified task-level extension, or collect a genuinely prospective dataset with supervisor and ethics approval.

## 33. Immediate next actions

1. Download the ISBSG free sample and the data dictionary corresponding to the same release.
2. Record the exact fields for planning estimate, planning size estimate, actual recorded effort, project activity scope, lifecycle dates, quality flags, and project identifier.
3. Count usable rows and unique projects after applying a documented target and feature completeness rule.
4. Determine whether the same project appears multiple times because of multiple sizing measures.
5. Create the feature timing register and classify every candidate feature A/B/C.
6. Produce a one-page go/no-go report for supervisor approval.
7. Only then freeze Study 2's protocol and begin modelling.

## 34. Submission checklist

### Research validity

- [ ] Study 1 and Study 2 estimands are separately stated.
- [ ] No retrospective v0.5 results are described as project-start validated.
- [ ] Prediction cutoff is operationally defined.
- [ ] Every primary predictor has timing evidence.
- [ ] Outcome is actual effort with a consistent scope and unit.
- [ ] Dataset license and distribution rules are followed.
- [ ] Leakage, duplicate projects, and cluster dependence are addressed.
- [ ] Test results were not used to select the final protocol or feature set.
- [ ] Statistical comparison family and Holm scope were fixed before test inspection.
- [ ] Interval coverage and width are both reported.
- [ ] Extreme predictions and extrapolation are reported transparently.
- [ ] SHAP is interpreted as model explanation, not causation.
- [ ] Random and chronological validation are not conflated.

### Reproducibility

- [ ] Dataset version, hashes, scripts, configuration, and seeds are recorded.
- [ ] Splits and project memberships are archived.
- [ ] Model settings and preprocessing are recorded.
- [ ] Predictions, intervals, metrics, and validation logs are archived.
- [ ] Raw restricted datasets are not committed publicly.
- [ ] All figures and tables can be regenerated from archived outputs.

### Manuscript quality

- [ ] Literature review identifies prior ISBSG, software-effort interval, and planning-estimate research.
- [ ] Novelty claim is narrowly and accurately stated.
- [ ] All dataset counts are based on the exact audited release, not marketing totals.
- [ ] Results tables report actual computed values only.
- [ ] Limitations discuss small samples, dataset age, temporal shift, and data access.
- [ ] Supervisor/coauthor reviews are complete.

---

# Part VIII. Risks, Limitations, and Research Integrity

## 35. Main risks and mitigations

| Risk | Why it matters | Mitigation |
|---|---|---|
| Current ISBSG dictionary differs from older public field descriptions | Planning-stage claim could be overstated | Verify exact release dictionary and document every field |
| Free sample has too few complete rows | Calibration/test estimates may be unstable | Request academic access or choose a suitable alternative; do not extrapolate from sample count |
| Duplicate project IDs across sizing methods | Pseudoreplication and leakage | Select one measure per project or use project-clustered design |
| Inconsistent project effort scope | Target comparisons become misleading | Filter to consistent scope and report activity coverage and recording method |
| Human estimate and actual effort have different lifecycle coverage | Baseline comparison is invalid | Verify both definitions and restrict to matching scopes |
| Task datasets used as if they were project datasets | Wrong estimand and dependence | Analyze CESAW/SiP separately at task level with grouped splits |
| Same-day estimate/start in SiP | Sequence cannot be inferred from date alone | Exclude ambiguous cases from strict-timing analysis; sensitivity analysis only |
| Temporal distribution shift | Conformal coverage may fail outside exchangeability | Separate chronological validation and report empirical coverage with caveats |
| Extreme extrapolations | Mean metrics may be dominated | Predefine diagnostics, report tails, and avoid silent clipping |
| ISBSG subscription/license restrictions | Publication or sharing may violate rights | Review license, obtain written clarification, and keep raw data private |

## 36. Claims the research may and may not make

### Appropriate claims if supported by the new audit and results

- The study evaluates planning-stage estimates and documented planning-stage predictors.
- The hybrid model improves or does not improve upon the existing effort estimate on the evaluated test set.
- The intervals achieve a reported level of empirical coverage on the evaluated distribution.
- Prediction accuracy and interval informativeness change under the evaluated training-size conditions.
- Feature attribution identifies associations learned by the fitted models.

### Claims to avoid unless new evidence directly supports them

- The model is proven to work for every project or organization.
- The model guarantees 90% coverage for each individual project.
- The model is production-ready or validated for all contemporary software projects.
- SHAP identifies causal drivers of effort.
- The current ISBSG 2026 release has the exact field definitions of the older data dictionary without checking it.
- The random split result establishes temporal generalization.
- Retrospective China/NASA93/Desharnais benchmark results prove pre-execution performance.

---

# Part IX. References and Official Resources

The following are starting sources for the dataset and data-governance audit. Verify exact version, metadata, and access rules when downloading any data.

1. **ISBSG — Development and Enhancement Data.** Current repository overview; advertises the 2026 release, 13,718+ projects, repository content, and a free sample. https://www.isbsg.org/development-and-enhancement-data/
2. **ISBSG — Field Descriptions, 2017 R1.** Older public field dictionary defining planning-stage size/effort estimates and recorded Summary Work Effort. This is useful evidence but must not substitute for the exact dictionary of the release used. https://isbsg.org/wp-content/uploads/2017/05/e.-ISBSG-Release-2017-R1-Field-Descriptions.pdf
3. **ISBSG — Data Subscription.** Current subscription information, including the advertised one-year single-user subscription and included data dictionaries. Verify price, currency, academic access and license before purchase. https://www.isbsg.org/product/project-data-subscription/
4. **ISBSG — Academic Research Projects.** Examples of prior academic research using ISBSG, relevant to novelty positioning. https://www.isbsg.org/academic-research-projects/
5. Jones, D. M., & Nichols, W. R. (2021). **The CESAW dataset: a conversation.** arXiv:2106.03679. https://arxiv.org/abs/2106.03679
6. **SiP Dataset Repository.** Dataset and analysis code, including estimate/start/completion date handling. https://github.com/Derek-Jones/SiP_dataset
7. **SiP Dataset License.** CC BY-NC-ND 4.0 terms; review before redistributing transformations. https://github.com/Derek-Jones/SiP_dataset/blob/master/LICENSE.md
8. Alhamed, M., & Storer, T. (2022). **JOSSE: A Software Development Effort Dataset Annotated with Expert Estimates.** Zenodo record 10.5281/zenodo.7022735. https://zenodo.org/records/7022735
9. **EstiCalibre v0.5 frozen analysis protocol and manuscript artifacts.** Use the exact repository versions recorded in the EstiCalibre workspace; preserve the frozen v0.5 protocol and run outputs.

## Notes on evidence status

- The ISBSG repository size and sample availability are claims from the current official repository page.
- The specific planning-stage definitions quoted in this guideline are from an older public ISBSG field-description document. The current release must be checked before Study 2 is approved.
- CESAW's task count and project count are based on its published dataset description. Its task-level design is not equivalent to project-level ISBSG.
- SiP's date fields are documented in its repository code. Date-level equality does not reveal within-day ordering.
- No new dataset has yet been downloaded, audited, or approved by this guideline. No results are invented or implied.

---

# Final Recommendation

The most defensible path is to preserve EstiCalibre v0.5 unchanged, then run a new planning-stage validation study centered on ISBSG only if the exact release-level audit succeeds. Compare the recorded planning effort estimate, an ML model without that estimate, and a hybrid model that includes it. Reuse the EstiCalibre methods and audit infrastructure, but predeclare a new protocol and a new inferential family. Keep CESAW and SiP as separate task-level extensions rather than pooling them with project-level data.

This approach completes the original research direction while retaining the real contribution of the work already done. It also makes the central claim testable: **does explainable machine learning with calibrated uncertainty add measurable value beyond the estimate already made during project planning?**
