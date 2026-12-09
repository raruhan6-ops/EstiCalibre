# Retrospective Software Effort Prediction and Uncertainty on Small Historical Benchmarks

**Working manuscript draft**  
**Evidence basis:** frozen EstiCalibre Protocol v0.5 and audited result reports  
**Draft status:** initial full narrative; literature positioning and journal formatting remain to be completed  
**Claim boundary:** retrospective benchmark comparison only. This draft does not claim verified project-start feature availability or operational pre-execution performance.

## Abstract

Software effort prediction studies commonly compare point estimators, while project decisions also depend on the uncertainty around those estimates. This study evaluates point predictions and prediction intervals on three historical software project datasets using a frozen retrospective protocol. The study includes 11 feature panels from China (499 projects), NASA93 (93 projects), and Desharnais (81 projects), with repeated 60/20/20 fitting, calibration, and test partitions over ten seeds. Five estimator classes were evaluated on the raw and `log1p` target scales; interval procedures included split conformal, ordinary quantile regression, and conformalized quantile regression at nominal 80% and 90% coverage. A primary family of 75 paired held-out MAE comparisons was analyzed using project-level aggregation, two-sided Wilcoxon signed-rank tests, and one global Holm adjustment. Because the family was fixed after standard test outputs had been inspected, these inferential results are post hoc rather than prospectively preregistered. Thirty-two of 75 hypotheses remained significant after global adjustment. A separate China training-size experiment evaluated 75%, 50%, and 25% proper-fit subsets and was descriptive. Median split-conformal coverage in that experiment was 0.79 at nominal 80% and 0.89 at nominal 90%; CQR medians were 0.79–0.80 and 0.89–0.90, respectively. `log1p` Linear and Ridge models produced extreme finite extrapolations, including a maximum of 3.574 × 10^19 person-hours in the 25% China condition. The results show why point accuracy, interval coverage, width, and tail behavior should be reported together. Since the reviewed stored predictors have not been verified as available before project execution, findings are limited to retrospective benchmark performance and do not establish project-start decision-support performance.

**Keywords:** software effort estimation; prediction intervals; split conformal prediction; conformalized quantile regression; repeated holdout; retrospective benchmark; uncertainty

## 1. Introduction

Software effort estimates inform staffing, budgeting, scheduling, and project selection. A point estimate alone does not communicate the range of effort values compatible with the available evidence. Prediction intervals can make estimation uncertainty visible, but intervals should be assessed for both empirical coverage and width. On small historical datasets, these properties can vary across partitions and project types, and nominal marginal coverage does not imply reliable conditional coverage for every future project.

This study evaluates point-estimation and interval methods across a set of commonly used historical software effort benchmarks. It examines results across three datasets and 11 prespecified retrospective feature panels, with a separate descriptive analysis of training-data availability for China. The analysis emphasizes traceability: the dataset versions, features, split memberships, predictions, interval endpoints, and run manifests were audited.

The scope is deliberately narrower than operational project-start estimation. A separate field-level timing review found no predictors approved as demonstrably available immediately before project execution. Therefore, this paper treats stored benchmark fields as retrospective historical attributes. It asks how the configured methods performed under the stated historical benchmark protocol; it does not claim that the same values would have been available when a real project estimate was made.

The paper addresses three questions:

1. How do selected point estimators compare on the approved retrospective panels under repeated held-out evaluation?
2. What empirical coverage and interval-width behavior do split conformal and quantile-based intervals show under the same design?
3. In the China primary panel, how do descriptive point and interval summaries vary when the proper-fit sample is reduced while calibration and test memberships remain fixed?

The paired primary-panel inference is reported with an explicit timing disclosure: its 75-test family was fixed after standard test results had been inspected. It is consequently post hoc and familywise adjusted, not untouched confirmatory inference.

## 2. Study scope and estimand

The estimand is retrospective held-out prediction of the recorded effort outcome from the stored historical features specified in each panel. Each dataset is analyzed separately in its native effort unit. The study does not pool datasets.

The prediction-time review defined strict ex-ante timing as immediately before project execution. It found zero strict ex-ante-approved predictors among the 75 reviewed fields in China, NASA93, COCOMO81, and Desharnais. The three datasets used here are therefore benchmark sources for retrospective comparisons only. The COCOMO81 benchmark and the Desharnais `PointsAjust` panel were excluded under the frozen v0.5 scope. Kitchenham remained on hold and ISBSG deferred.

### 2.1 Datasets and panels

| Dataset | Outcome and unit | Projects | Panels included |
|---|---|---:|---|
| China | `Effort`, person-hours | 499 | CHN-R1, CHN-R2, CHN-S1a, CHN-S1b |
| NASA93 | `act_effort`, person-months | 93 | NASA-R1, NASA-S1, NASA-S2 |
| Desharnais | `Effort`, person-hours | 81 | DES-R1, DES-R2, DES-S1-CC, DES-S1-IMP |

The primary panels were CHN-R1, NASA-R1, and DES-R1. The eight remaining panels were secondary or sensitivity analyses and are reported descriptively. The Desharnais complete-case panel uses 77 projects; its imputed panel retains all 81 and fits imputation within each training partition. Exact feature membership and processing rules are specified in the frozen retrospective feature plan and matrix.

## 3. Methods

### 3.1 Evaluation design and preprocessing

The standard evaluation used repeated 60/20/20 partitions into proper-fit, calibration, and test sets, with ten outer seeds (1001–1010). Test rows were held out from fitting and calibration. Preprocessing was embedded in model pipelines and learned using proper-fit observations only. Missing-value handling and row filtering followed the frozen panel-specific rules. No dataset was pooled with another.

Five estimator classes were evaluated: median baseline, Linear Regression, Ridge, Random Forest, and Gradient Boosting. Each was run on raw effort and, where configured, a `log1p` target scale, with predictions returned to the native effort scale. Hyperparameter tuning was confined to proper-fit data using the frozen grids and inner cross-validation. The model outputs and metrics are preserved in run artifacts.

### 3.2 Prediction intervals

The standard batch evaluated split-conformal intervals, ordinary quantile regression intervals, and conformalized quantile regression (CQR) at nominal 80% and 90% coverage. Split conformal used a separate calibration partition. Quantile models were trained on proper-fit observations, with calibration used for CQR adjustment. Intervals were constrained to the nonnegative effort domain and checked for finite, ordered endpoints.

The interval metrics included empirical prediction interval coverage probability (PICP), mean prediction interval width (MPIW), normalized mean interval width (NMIW), and interval score. These are empirical held-out summaries. Split-conformal finite-sample guarantees are marginal under exchangeability; they do not ensure conditional coverage for every project and do not guarantee performance under arbitrary distribution shift.

### 3.3 Primary paired comparisons

The primary inferential family comprised 75 held-out MAE contrasts: 25 for each of CHN-R1, NASA-R1, and DES-R1. For each primary panel, the family included ten raw-target model-class pairs, ten `log1p` model-class pairs, and five within-model raw-versus-`log1p` comparisons. The family was fixed after the standard held-out result tables had been inspected. It is reported as post hoc.

Prediction records were checked for completeness and aligned on the project, outer seed, model, and target-transform keys. Absolute losses were averaged across each project's held-out appearances before paired testing, so repeated appearances did not count as independent projects. Two-sided Wilcoxon signed-rank tests used zero-difference removal and average ranks for tied nonzero absolute differences. A single Holm adjustment was applied across all 75 p-values at alpha 0.05. For each contrast, a 2,000-resample paired-project bootstrap percentile interval was computed for the mean loss difference. The Wilcoxon test and bootstrap interval address different summaries and are not interpreted interchangeably.

### 3.4 China training-size analysis

The separate Section 11 experiment used CHN-R1 (`AFP`) only. Ten outer seeds were retained. Within each repetition, calibration and test memberships were fixed while the proper-fit pool was sampled without replacement at 75%, 50%, and 25%. Ten subsamples were generated at each reduced fraction, yielding 300 reduced-fit conditions. The experiment was planned after standard results were inspected and is descriptive, not prospective preregistration. No significance tests were performed for this analysis.

### 3.5 Audit and reproducibility

All 11 standard run folders contained manifests, split indices, predictions, point metrics, interval metrics, interval records, fit details, validation reports, and artifact indexes. The execution audit verified source and configuration hashes, unique prediction keys, finite predictions/metrics/interval endpoints, nonnegative predictions, and ordered interval bounds. Historical manifests were left unchanged. The repository's later maintenance added tests and future-run CV/warning provenance; those maintenance changes do not retroactively supplement historical runs.

## 4. Results

### 4.1 Completed standard batch

The standard batch produced 1,100 point-metric rows, 2,640 interval-metric rows, 125,760 interval records, and 52,400 held-out predictions across the 11 panels. The artifact audit found no missing or duplicate prediction keys and no non-finite core prediction, metric, or interval values. All manifests label the analyses retrospective and record strict ex-ante approval as false.

### 4.2 Paired primary-panel inference

Complete paired-project samples were 443 for CHN-R1, 80 for NASA-R1, and 74 for DES-R1. In total, 46 of 75 unadjusted p-values were below 0.05; after one global Holm adjustment, 32 remained below 0.05.

| Primary panel | Paired projects | Holm-adjusted contrasts below 0.05 |
|---|---:|---:|
| CHN-R1 | 443 | 16 / 25 |
| NASA-R1 | 80 | 12 / 25 |
| DES-R1 | 74 | 4 / 25 |
| **Total** | — | **32 / 75** |

These findings describe differences within the declared post hoc family. The results do not establish a universal best model. Projects without a held-out appearance in any outer repetition were not in the paired sample: 56 China, 13 NASA93, and 7 Desharnais projects. NASA93 and Desharnais paired samples are small. Models share overlapping training/test partitions, so project losses can remain dependent despite project-level aggregation.

Extreme finite `log1p` Linear and Ridge predictions materially affect mean differences and bootstrap intervals. For example, in CHN-R1 the median absolute difference between `linear/log1p` and `random_forest/log1p` was about 234 person-hours, while the mean difference was about 9.35 × 10^9 person-hours. The predictions were retained without upper clipping or row removal. The signed-rank result and bootstrap interval can therefore tell different stories: the first tests signed ranks, while the latter estimates a mean difference that is sensitive to extreme tails.

### 4.3 China training-size analysis

Proper-fit sizes were 224, 149, and 74 projects at the 75%, 50%, and 25% conditions. Across most model/fraction combinations, median MAE changes were modest relative to the full-pool reference, but ordering was not consistently monotone as fit size decreased. For raw Linear, median MAE was 2,844 hours at 75%, 2,864 at 50%, and 2,744 at 25%; these descriptive summaries do not establish equivalence or benefit from reducing training data.

The `log1p` Linear and Ridge conditions had extreme right tails. At the 25% fit fraction, mean MAE was 3.82 × 10^15 hours for Linear and 1.12 × 10^14 hours for Ridge, far above their respective median MAEs of 8,348 and 5,179 hours. The maximum point prediction was 3.574 × 10^19 hours for Project 435, seed 1004, under `log1p` Linear at 25% fit fraction. That project's AFP was 17,518, compared with 32–1,463 in the sampled proper-fit subset; the prediction reflects severe extrapolation beyond the observed training range. All predictions were retained without clipping.

For split conformal, median empirical coverage across model/scale/seed/subsample rows was 0.79 at nominal 80% and 0.89 at nominal 90% at every fit fraction. CQR median coverage ranged from 0.79–0.80 and 0.89–0.90, respectively. Interval width also varied by method and fit fraction; for example, at 25% fit, median split-conformal MPIW was about 5,011 hours at nominal 80% and 8,424 hours at nominal 90%. These are descriptive results conditional on the observed splits and should not be read as coverage guarantees for future projects.

### 4.4 Feature-importance and secondary-panel findings

Secondary feature panels, the eight-panel descriptive results, interval comparisons, feature-importance rankings, and non-primary point metrics remain descriptive. Importance stability summaries show, among other panel-specific patterns, `equivphyskloc` ranked highly in NASA-R1/NASA-S1 and `PointsNonAdjust` ranked highly in Desharnais primary and complete-case/imputed panels. These rankings are associations within the specified historical datasets; they do not establish causal effects or predictor availability at project start. Full summaries should be drawn from the audited result tables rather than selectively reported in the abstract.

## 5. Discussion

Three conclusions follow from the audited results. First, point-estimation comparisons are sensitive to the loss summary and tail behavior. The extreme finite extrapolations from transformed Linear/Ridge models materially affect mean-based comparisons and demonstrate why median and mean summaries, prediction tails, and input-range checks should be reported together.

Second, interval coverage near the nominal level in the China training-size experiment is encouraging as a descriptive observation, but it does not show that intervals will maintain coverage for new projects. The experiment is based on repeated random splits of a small, historical benchmark, and the reported medians aggregate across fitted conditions. They do not establish conditional coverage by project subgroup or resilience to temporal and organizational distribution shift. Interval width must be considered alongside coverage; a high-coverage interval can be too broad to guide a decision.

Third, project-start availability is not established. The feature timing review found zero strict ex-ante-approved predictors in the reviewed benchmark fields. For NASA93, available timing evidence supports project completion chronology but not the dates on which the specific stored size and effort-multiplier values were known. The current findings therefore address retrospective prediction from recorded historical attributes. They should not be marketed as validated pre-execution decision support.

The post hoc inferential family also limits interpretation. The 75 contrasts were fixed after test results had been examined. Holm adjustment controls multiplicity within that stated family, but does not remove result-informed selection risk. The paired project bootstrap conditions on the observed repeated-holdout predictions and does not incorporate retraining or split-selection uncertainty.

## 6. Threats to validity and limitations

### 6.1 Construct validity

Historical effort fields may not represent identical accounting practices or project phases across datasets. Stored predictor definitions do not guarantee consistent operational measurement. Predictor timing is not verified for project-start use, and the target fields are recorded outcomes in historical benchmark tables.

### 6.2 Internal validity

Although preprocessing and tuning were confined to proper-fit data and calibration was separated from test data, repeated random holdouts create overlapping project memberships and fitted models. Project-level paired aggregation avoids counting multiple appearances as separate independent observations, but dependence can remain. The primary inferential family was formed after result inspection.

Extreme transformed-target predictions are valid finite outputs of the configured models, but they reflect high-leverage extrapolation and dominate some mean-based summaries. They were retained as required by the frozen protocol; conclusions sensitive to them must be qualified.

### 6.3 Statistical conclusion validity

The primary paired samples are modest for NASA93 and Desharnais. Wilcoxon signed-rank inference relies on assumptions about paired differences; bootstrap intervals estimate mean differences and are themselves sensitive to extreme losses. Split-conformal coverage is marginal under exchangeability and may not hold under distribution shift. Secondary panels, training-size outcomes, interval metrics, and feature-importance results are descriptive rather than hypothesis-tested.

### 6.4 External validity

The benchmarks are small and historically dated. Results may not generalize to modern development processes, organizations, project types, or estimation workflows. No strict project-start feature set has been established. Thus, the study does not estimate operational performance for contemporary projects using verified pre-execution information.

### 6.5 Reproducibility and data access

Run artifacts and hashes were audited, but older standard-run manifests have incomplete Git provenance and do not contain the newly implemented candidate-level CV/warning records. These historical omissions are documented and were not backfilled. Any distribution of raw datasets or derived materials must respect dataset rights and repository distribution decisions.

## 7. Conclusion

This retrospective benchmark study evaluated five point-estimator classes, raw and `log1p` target scales, three interval procedures, 11 feature panels, and a descriptive China training-size experiment. In the post hoc primary family, 32 of 75 paired MAE contrasts remained significant after one global Holm adjustment. The China training-size analysis showed near-nominal median empirical coverage for split conformal and CQR across fit fractions, alongside substantial variation in interval width and extreme extrapolation by `log1p` Linear/Ridge models.

The practical interpretation is bounded. The work characterizes retrospective performance on the specified historical datasets. Because the reviewed predictors have not been verified as available immediately before project execution, it does not establish the original proposal's full pre-project uncertainty-aware decision-support claim. That claim requires dated predictor snapshots linked to projects and outcomes, likely through new prospective collection if historical records cannot be recovered. Frozen v0.5 remains the completed retrospective study; any such extension requires a separate protocol and run series.

## Data, code, and materials availability

The analysis code, configurations, protocol, and compact result reports are maintained in the EstiCalibre repository. Large run folders are local/ignored outputs and should be archived with the research workspace before public release. Raw dataset redistribution is subject to the dataset-specific rights and source-register decisions. Do not publish data or artifacts until the distribution review is resolved.

## Ethics and data governance

This analysis uses historical project benchmark records and did not involve new human-subject data collection. A prospective follow-up would require its own access, privacy, consent, retention, and governance review before data collection.

## Author notes and required finalization

This is a research manuscript draft, not a submission-ready paper. Before submission:

1. Complete a systematic literature positioning review and state the specific novel contribution relative to prior software-effort interval and time-aware estimation work.
2. Populate full per-panel point-metric and interval tables from audited result artifacts; this draft intentionally does not invent missing aggregate values.
3. Decide which secondary/descriptive tables belong in the main paper versus supplement without changing the frozen inferential family.
4. Add exact bibliographic records for every protocol/source citation and verify all dataset and method references.
5. Resolve data redistribution and artifact archiving permissions.
6. Align the title, abstract, figures, and conclusions with the retrospective-only estimand. Do not use “pre-project,” “project-start,” or “decision support” as validated performance claims.
7. Obtain supervisor/coauthor review and format to the selected venue's requirements.

## References and source records

The final bibliography should be generated from the references and source records in the frozen protocol, feature-timing review, and result reports. At minimum, include the original dataset sources, the precise PROMISE/DASE file versions, cited software effort estimation literature, and primary method references for conformal prediction, quantile intervals, and paired statistical comparisons. The exact bibliographic metadata and venue citation style remain to be verified before submission.

### Repository source documents

- Frozen protocol: [`EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`](../../EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md)
- Approved retrospective feature plan: [`EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md`](../../EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md)
- Execution review: [`execution_review_v0.5.md`](../execution_review_v0.5.md)
- Post-run audit: [`post_run_audit_v0.5.md`](../post_run_audit_v0.5.md)
- Primary paired inference: [`primary_paired_inference_v0.5.md`](../results/primary_paired_inference_v0.5.md)
- China training-size analysis: [`china_training_availability_v0.5.md`](../results/china_training_availability_v0.5.md)
- Feature timing review: [`feature_timing_review_v1.1.md`](../data_dictionaries/feature_timing_review_v1.1.md)

