# EstiCalibre Analysis Protocol

**Version:** 0.4.1-draft  
**Protocol date:** 2026-12-04  
**Status:** Draft; confirmatory freeze remains open. No models have been fitted and no confirmatory metrics have been calculated.  
**Project:** EstiCalibre - Uncertainty-Aware Software Development Effort Estimation Using Explainable Machine Learning and Conformal Prediction.

## 1. Version 0.4.1 change log

This version updates the v0.3 protocol using the newly uploaded source files, the original Kitchenham et al. (2002) article, and the current source/repository records.

1. Adds an explicit dataset-level licensing and rights-clearance gate. A public download or a paper's licence is not assumed to license a separate machine-readable dataset.
2. Clarifies Kitchenham's estimation process: the paper describes multiple estimates, one estimate selected as the basis of the client contract/budget, and focuses on the first estimate agreed with the client. The data were collected at various points in the project lifecycle; the paper does not provide a per-row timestamp for the `First.estimate` field in the public mirror.
3. Clarifies that the final Function Point count held in the Kitchenham corporate repository was added at project end; the preliminary Function Point estimates used for effort estimation were not held in that repository. The mirror's `Adjusted.function.points` is therefore not approved as an ex-ante predictor.
4. Records the Kitchenham article's discrepancy between prose referring to actual delivery date and Table 19 / the public mirror labelling the field `Estimated.completion.date`. The field will not be treated as actual completion until this is resolved.
5. Keeps Kitchenham on hold for empirical calculations until the mirror's reuse terms or another authoritative permission basis is confirmed.
6. Records the actual uploaded-file snapshots and their checksums for China, COCOMO81, and Desharnais. NASA93 and Kitchenham raw machine-readable files were not included in the uploaded file set inspected for this version.
7. Records several additional uploaded files as out of current scope to prevent accidental mixing of task-level and project-level datasets.
8. Preserves the v0.3 model families, split rules, tuning grids, metrics, inference procedures, and China data-availability experiment. No experimental results are added.
9. Adds a project-32 COCOMO81 cross-check. The uploaded `COCOMO-81.csv` snapshot records `DATA=1.08` and `CPLX=0.85` for project 32. These values match a 1993 Naval Postgraduate School thesis transcription of the COCOMO dataset explicitly attributed to Boehm (1981, p. 496). The PROMISE changelog separately confirms that project 32 DATA/CPLX values were corrected in December 2009 but does not state the corrected values. Because the original Boehm page was not directly inspected, the CSV snapshot is marked **provisional / independently cross-checked**, not primary-source verified, and remains excluded from confirmatory analysis.
10. Keeps both COCOMO81 and Desharnais modeling gated until reuse terms are established for the exact files intended for analysis. A CC BY 4.0 licence on the separate Zenodo `coc81-dem.arff` record is not assumed to cover the GitHub `COCOMO-81.csv` mirror.
11. Reaffirms that the strict ex-ante primary predictor set remains empty; Kitchenham remains on hold; no models have been fitted and no confirmatory results have been inspected.

## 2. Scope and analysis tracks

### 2.1 Core benchmark scope

The four core datasets remain independent retrospective software-effort benchmarks:

- China
- NASA93
- COCOMO81
- Desharnais

Do not pool the four datasets. Their project populations, predictor definitions, collection processes, and effort units differ.

### 2.2 Separate Kitchenham track

Kitchenham is a separate **historical human-estimate-versus-actual comparison**, not a fifth interchangeable benchmark and not a newly trained independent prediction model. It remains excluded from empirical calculations until its dataset reuse terms are verified.

### 2.3 Prediction settings

Keep the following settings distinct in all reports:

**A. Strict ex-ante estimation**  
Predict effort before project execution. Only features with documentary evidence that they were available by the specified prediction time may be included. At v0.4.1, no strict ex-ante predictor set is approved for any of the four core datasets.

**B. Retrospective benchmark prediction**  
A model may be evaluated on historical benchmark fields under an explicitly stated retrospective feature-availability assumption, once the dataset's reuse basis and raw-file provenance are cleared. Such results must not be described as proof of real-world pre-execution prediction when row-level measurement timing is unknown.

**C. Kitchenham historical estimate comparison**  
Compare the recorded historical estimate with actual effort in the same project row, only if dataset reuse permission is confirmed. This is not model training and does not generate prediction intervals.

**D. Chronological modelling**  
Deferred until a valid chronological membership rule can be established from documented dates. Completion year, estimated completion date, or a calculated end-date proxy must not be silently substituted for verified project start/end dates.

## 3. Research questions

1. How do point-prediction methods compare on each core dataset under a retrospective benchmark setting?
2. How do prediction-interval methods trade empirical coverage against interval width and interval score?
3. How does the amount of model-fitting data affect point and interval performance on China?
4. How sensitive are results to dataset-specific feature representations, missing-data handling, and historical fields?
5. How stable are predictive feature explanations across repeated fits?
6. As a separate optional analysis, how accurate was the recorded Kitchenham historical estimate compared with actual effort, if the dataset reuse gate is passed?

## 4. Dataset scope, target variables, and current raw-file inventory

### 4.1 Core datasets

| Dataset | Target field | Native unit | Commonly reported project count | Raw file received in this conversation | Current snapshot observation |
|---|---|---:|---:|---|---|
| China | `Effort` | Person-hours | 499 | `china.arff` | 499 data rows; 19 attributes |
| NASA93 | `act_effort` | Person-months | 93 | No NASA93 raw file received | Source/version and raw schema still to be audited |
| COCOMO81 | `actual` | Person-months | 63 | `COCOMO-81.csv` | 63 rows; 19 columns; 0 parser-recognized nulls |
| Desharnais | `Effort` | Person-hours | 80 or 81 depending on source/version | `Desharnais.csv` | 81 rows; 13 columns; 0 parser-recognized nulls |

The record counts above are source/version descriptors, not a substitute for checking the exact file used in each run. The Desharnais mirror README describes 80 rows, while the uploaded CSV contains 81 rows. This version/row-count difference must be resolved or explicitly documented before freezing the dataset.

### 4.2 Uploaded raw-file snapshot hashes

The following SHA-256 values identify the exact uploaded snapshots inspected at v0.4. Recompute them if a file is replaced or downloaded again.

| File | Rows / schema observed | SHA-256 |
|---|---|---|
| `china.arff` | 499 rows; 19 attributes | `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58` |
| `COCOMO-81.csv` | 63 rows; 19 columns | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` |
| `Desharnais.csv` | 81 rows; 13 columns | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` |

The file-level check found no parser-recognized null cells in the uploaded COCOMO81 and Desharnais CSVs. This does **not** establish that all coded values are valid or that there are no sentinel values; numeric codes, zero values, duplicates, and source-specific missing-value conventions still require inspection.

### 4.3 Core source records

- China: Fang Hon Yun, [China: Effort Estimation Dataset, Zenodo DOI 10.5281/zenodo.268446](https://zenodo.org/records/268446).
- NASA93: tera-PROMISE [NASA93 dataset page](https://openscience.us/repo/effort/cocomo/nasa93.html); source paper listed by the repository: Menzies et al., *Validation Methods for Calibrating Software Effort Models* (2005).
- COCOMO81: [Zenodo DOI 10.5281/zenodo.268424](https://zenodo.org/records/268424) and tera-PROMISE [COC81 page](https://openscience.us/repo/effort/cocomo/coc81.html). Record which exact variant/file is used (`coc81`, `coc81-dem`, `coc81lnh`, or a mirror CSV); do not treat them as interchangeable.
- Desharnais: [Derek Jones repository CSV mirror](https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv), with the original thesis cited in the repository README.

## 5. Dataset licensing, permission, and source-provenance gate

### 5.1 General rule

For each exact file, record the source URL, version or commit, download date, file checksum, rights holder if known, licence text or permission document, permitted research activities, attribution requirements, modification restrictions, and redistribution restrictions.

A repository being public, a file being downloadable, a Zenodo record being labelled open, or a journal article having an open-access licence does not by itself establish the licence of a separately hosted dataset file. A licence attached to a paper is not automatically a licence for the underlying corporate or machine-readable dataset.

Do not redistribute raw, cleaned, or transformed copies unless the applicable terms explicitly allow it. Derived results and figures may be published only where the applicable data terms allow the intended use.

### 5.2 Current licensing register

| Dataset | Evidence currently identified | Status at v0.4 | Required action |
|---|---|---|---|
| China | Zenodo record identifies the creator and dataset, but the licence/right statement has not been captured and verified in this audit | `REVIEW - RIGHTS NOT YET VERIFIED` | Inspect the record's Rights field and applicable file terms; save a licence snapshot or obtain permission if no licence is stated |
| NASA93 | PROMISE documentation and source paper identified; dataset-specific reuse terms not yet documented in the project register | `REVIEW - RIGHTS NOT YET VERIFIED` | Inspect the authoritative download record and any source-specific terms; save evidence |
| COCOMO81 | PROMISE changelog documents a December 2009 correction; Zenodo DOI 10.5281/zenodo.268424 displays CC BY 4.0 for its `coc81-dem.arff` file. The exact uploaded `COCOMO-81.csv` is a separate GitHub mirror file and is not shown to be covered by that Zenodo licence | `HOLD - EXACT FILE REUSE TERMS UNVERIFIED` | Establish reuse terms for the exact CSV or switch to an explicitly licensed source file after confirming file identity, schema, and row-level equivalence; retain file-level evidence |
| Desharnais | GitHub mirror identifies Desharnais (1988) thesis as source; no dataset-specific licence or permission for the mirrored CSV has been identified | `HOLD - EXACT FILE REUSE TERMS UNVERIFIED` | Establish rights for the exact CSV or obtain permission from the relevant rights holder; resolve source/version and 80-versus-81 row discrepancy; save evidence |
| Kitchenham | The 2002 journal article states CC BY-NC-ND for the article. No separate licence for `kitchenham.arff` or the underlying CSC project records has been verified | `HOLD - DATASET REUSE TERMS UNVERIFIED` | Do not calculate new metrics from the mirror until an authoritative dataset licence or written permission is established |

The current GitHub collection README describes a collection of public software-estimation datasets but does not itself provide one blanket licence covering all datasets in the collection. Rights must be checked per dataset and source.

**Execution gate:** COCOMO81 and Desharnais are not approved for exploratory or confirmatory modeling until reuse terms for the exact files used are established. The presence of a related licensed record or a public GitHub download is not enough. Kitchenham remains on hold under its separate gate.

### 5.3 Kitchenham licensing decision

The uploaded Kitchenham et al. (2002) article carries a CC BY-NC-ND notice. This applies to the article. It does not by itself settle reuse rights for the separate GitHub ARFF mirror or the original CSC records.

The article states that the full corporate dataset, including Function Point elements and rejected estimates, was published in Kitchenham et al. (2001), technical report `TR/SE-0102`. That report is an alternative source to investigate, but its own access and reuse terms must also be checked. Do not assume that locating the report resolves licensing unless its terms are explicit.

Until the exact dataset reuse basis is confirmed:

- Do not calculate new Kitchenham MAE, RMSE, MdAE, or signed-error results.
- Do not redistribute the raw ARFF or a transformed copy.
- The published 2002 article may be cited and discussed under its own applicable terms.
- Keep the paired-data analysis design documented but unexecuted.

### 5.4 SiP dataset - out-of-scope, separately licensed candidate

The uploaded `1901.01621v1.pdf` / `renzo-main.pdf` materials concern the SiP task-effort dataset. The separate SiP dataset repository publishes a dataset-specific CC BY-NC-ND 4.0 licence and describes permitted non-commercial academic research, benchmarking, analysis, and publication of derived findings, subject to the licence conditions. Redistribution of modified/derivative dataset files and commercial use are restricted.

SiP is a task-level dataset measured in hours, not a directly interchangeable large-project benchmark. It is not added to the v0.4 core scope. If considered later, treat it as a separate task-level study, retain attribution, do not redistribute modified data, and document its own temporal and feature-availability rules.

The uploaded `all-tasks.csv` and `renzo-pomodoro.csv` files are byte-identical (same SHA-256), contain 17,764 rows and 7 columns, and match the Renzo Pomodoro schema with estimates/actuals in Pomodoros. They are not the SiP project/task data files and are not included in EstiCalibre's current software-project effort analysis.

### 5.5 Other uploaded material outside the current scope

- `Huijgens492.zip`: candidate project dataset package containing CSV, PDF, and XLSX material. Do not add it to the core analysis until its source, licence, exact schema, units, measurement timing, and target definitions receive a separate audit.
- `Automatically detecting the scopes of source code comments.pdf`: unrelated to software effort estimation; excluded.
- Renzo Pomodoro data: task-level personal Pomodoro observations; excluded from the project-level effort benchmark.

## 6. Kitchenham historical-estimate benchmark (conditional, not currently executable)

### 6.1 What the original paper supports

Kitchenham et al. (2002) analyze 145 maintenance and development projects from one outsourcing company. The paper describes a standard estimation process that usually produced two or more estimates, from which the project manager and independent estimator selected one to form the client contract and project budget. The paper calls this the selected estimate and discusses the first estimate agreed with the client.

The paper also states that data were entered at various times during the project lifecycle. Estimated effort was collected earlier than estimated duration. At project end, the independent estimator added actual hours, actual delivery date, final Function Point count, and other project-specific attributes.

The paper explicitly states that preliminary Function Point estimates used in the estimation process were not held in the corporate database; the Function Point values held in the database were actual values from completed projects. Therefore, the mirror's `Adjusted.function.points` must not be treated as an ex-ante predictor.

The paper supports a **historical estimate accuracy comparison**. The public mirror does not provide a separate per-row timestamp for each `First.estimate`; therefore, do not claim row-by-row timestamp verification or use it to establish a new independent ex-ante model.

### 6.2 Conditional paired comparison design

Only after dataset reuse terms are verified:

- Compare `First.estimate` with `Actual.effort` within the same project row.
- Use native hours.
- Report MAE, RMSE, median absolute error (MdAE), and mean signed error.
- Define signed error as `First.estimate - Actual.effort`; positive values indicate overestimation and negative values indicate underestimation.
- Retain all 145 audited rows in the main descriptive comparison, including project 102.
- Add a prespecified sensitivity excluding project 102 (`n = 144`), since the original article presents analyses both with and without that outlier. Do not delete project 102 from the raw file or main descriptive table.
- Report missing/invalid row handling transparently; do not silently drop records.
- Do not call this a newly trained model or compare it as if it were a model trained on an independent training set.
- Do not construct prediction intervals or claim calibrated coverage from one recorded estimate per project.
- Do not use `First.estimate`, `Actual.effort`, actual duration, final adjusted function points, or completion-date fields as predictors in an independent effort model.

### 6.3 Kitchenham timing and chronology restrictions

- The paper describes estimates as generally made when a project is conceived and describes the selected/first estimate agreed with the client as the budget basis. This is source-level process evidence, not a per-row estimate timestamp in the mirror.
- The paper states that final Function Point counts and actual hours were added at project end. Exclude `Adjusted.function.points` from any strict ex-ante model.
- The paper's Table 19 labels the date field `Estimated completion date`, and the public mirror uses `Estimated.completion.date`; prose in the paper also refers to actual delivery date. Record this documentation mismatch. Do not relabel the mirror field as actual completion.
- Table 19 labels `Actual.duration` in days, but the exact day-count convention (calendar versus working days, inclusivity of endpoints, and treatment of pauses) is not established in the material reviewed.
- No chronological split may be constructed from `Actual.start.date + Actual.duration` until the duration convention and endpoint logic are independently verified.
- `Estimated.completion.date` must not be treated as observed actual completion.

## 7. Predictor temporal availability and data leakage policy

Every candidate field must have a field-level provenance record containing:

1. Dataset and exact field name.
2. Definition and unit.
3. Status: planned, estimated, actual, derived, identifier, or unknown.
4. Recording/measurement time: before execution, during execution, after completion, or unknown.
5. Exact source reference supporting the definition and timing.
6. Prediction-time availability decision.
7. Model role: approved primary, sensitivity-only, excluded, or unresolved.
8. Reviewer decision and date.

Rules:

- `APPROVED PRIMARY` requires evidence that the value was available by the defined prediction time.
- `SENSITIVITY ONLY` is allowed only for explicitly labelled retrospective or later-stage prediction scenarios; it must not be described as strict ex-ante.
- `EXCLUDED` includes target-derived fields, identifiers, post-outcome fields, and fields proven unavailable at the prediction time.
- `UNRESOLVED` means timing evidence is silent or contradictory. Unresolved fields are not primary predictors.
- Predictive accuracy, correlation, or model feature importance cannot establish when a field was measured.
- Dataset publication date, upload date, study year, project completion year, and a field name are not substitutes for predictor measurement timestamps.

At v0.4.1, the strict ex-ante primary feature set remains empty for China, NASA93, COCOMO81, and Desharnais. Any later model run using candidate fields without timing proof must be labelled as a retrospective benchmark experiment with an explicit availability assumption.

## 8. Dataset-specific candidate features and sensitivities

These are exploratory candidate representations only. None is approved as a strict ex-ante primary feature set.

### 8.1 China

- Target: `Effort` (person-hours).
- Candidate size representations: component fields `Input`, `Output`, `Enquiry`, `File`, `Interface` versus aggregate `AFP`.
- Timing-unverified sensitivity: `Added`, `Changed`, `Deleted`.
- Exclude as predictors: `ID`; `PDR_AFP`, `PDR_UFP`, `NPDR_AFP`, `NPDU_UFP` (effort/productivity-derived); `N_effort` (alternative normalized effort outcome); and fields whose meaning or timing is not cleared, including `Resource`, `Dev.Type`, and `Duration`.
- Confirm the exact formulas for productivity/normalized effort fields and check the raw file against the Zenodo source version.

### 8.2 NASA93

- Target: `act_effort` (person-months).
- Candidate exploratory fields: COCOMO cost-driver ratings and documented project descriptors.
- Exclude identifiers and target labels.
- Exclude `year` from the primary candidate representation; it may be used only for a clearly labelled chronology/sensitivity analysis if its semantics are confirmed.
- Treat `equivphyskloc` as recorded-size sensitivity until it is established whether the value is an estimate-time size or a realized final size.
- Obtain and hash the NASA93 raw file before any computation.

### 8.3 COCOMO81

- Target: `actual` (person-months).
- Candidate exploratory fields: `dev_mode` and COCOMO effort-multiplier fields.
- Treat `loc` as recorded-size sensitivity until its estimation/measurement time is documented.
- Compare one-hot encoding of multiplier levels with documented numeric multiplier values; do not assume arbitrary ordinal codes are equally spaced.
- Project 32 in the uploaded `COCOMO-81.csv` has `DATA=1.08` and `CPLX=0.85`. These values match the project-32 row in Michael A. Kelly (1993), *A Methodology for Software Cost Estimation Using Machine Learning Techniques*, Appendix A, which labels the 63-project table as drawn from Boehm (1981, p. 496). The PROMISE changelog independently says the original PROMISE file had incorrect project-32 DATA/CPLX values and records a December 2009 correction, but does not publish the replacement values.
- **Version status:** the uploaded CSV (`SHA-256: f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`) is `PROVISIONAL - INDEPENDENTLY CROSS-CHECKED`. The 1993 transcription is strong corroboration but is not the original Boehm book page; direct inspection of Boehm (1981, p. 496) or an authenticated facsimile remains outstanding. Keep this file version out of confirmatory analysis. Do not alter the raw file; any alternate row values must be separately versioned and documented.
- Modeling gate: no COCOMO81 modeling (exploratory or confirmatory) until reuse terms for this exact CSV are established. The Zenodo record’s CC BY 4.0 metadata is attached to its listed `coc81-dem.arff` record/file; do not assume it covers the separate GitHub `COCOMO-81.csv` mirror without file identity and rights evidence.

### 8.4 Desharnais

- Target: `Effort` (person-hours).
- Candidate exploratory fields: `TeamExp`, `ManagerExp`, and `Language`, subject to field timing verification.
- Treat function-point fields (`Transactions`, `Entities`, `PointsNonAdjust`, `Adjustment`, `PointsAjust`) as sensitivity-only until their measurement timing is documented.
- Exclude `Project` and `id` identifiers.
- Exclude `Length` from strict ex-ante analysis because it is a realized duration; a later-stage scenario including it must be separately labelled.
- Compare component-based function-point fields with aggregate `PointsAjust` representations.
- Compare training-fold imputation with complete-case analysis. Inspect zero and other coded values; zero parser-recognized nulls does not prove absence of sentinel missing values.
- Resolve the 80-versus-81 observation discrepancy between repository documentation and the uploaded CSV before freezing the version.

## 9. Primary models and outcomes for the four retrospective benchmarks

### 9.1 Point models

- Training-set median baseline.
- Linear Regression.
- Ridge Regression.
- Random Forest Regression.
- Gradient Boosting Regression.

Use restricted, documented hyperparameter tuning only within the proper model-fit data.

### 9.2 Interval methods

- Ordinary conditional quantile intervals.
- Split conformal residual intervals.
- Conformalized Quantile Regression (CQR).

Primary nominal coverage levels: 80% and 90%. Exclude 95% from primary evaluation because the smaller datasets produce calibration ranks that may be unsupported or maximally coarse.

Bootstrap predictive intervals remain deferred from this protocol version.

### 9.3 Metrics

Point prediction metrics:

- MAE
- RMSE
- MdAE
- R-squared

Prediction interval metrics:

- PICP
- MPIW
- Normalized mean interval width (NMIW)
- Interval score

Report metrics in original effort units and include the relevant sample counts. MMRE is not a primary metric.

## 10. Outer evaluation, calibration, and tuning

Use repeated random holdout with 60% proper model-fit pool, 20% calibration, and 20% untouched test, repeated for seeds 1001-1010 per dataset.

- Split the test set first, then calibration from the remaining rows.
- Use scikit-learn ceiling behavior for realized counts and save positional row indices.
- Keep outer partitions identical across compared methods.
- If the realized calibration count cannot support a requested level (`ceil((m + 1) * (1 - alpha)) <= m` must hold), report the split/level as unsupported; do not invent a threshold.
- Small calibration samples must be flagged as producing coarse quantiles.

Hyperparameter selection uses only proper-fit rows, with shuffled K-fold and the outer seed: 3 folds, or 2 when the fit subset is too small for 3. Optimize negative MAE.

Candidate grids:

- Ridge: `alpha` in `{0.1, 1, 10}`.
- Random Forest: `max_depth` in `{3, 6}` and `min_samples_leaf` in `{2, 4}`, with 300 trees.
- Gradient Boosting: `n_estimators` in `{50, 100}`, `learning_rate` in `{0.03, 0.05}`, and `max_depth` in `{1, 2}`.
- Training-set median and unregularized Linear Regression: no tuning.

Fit imputation, encoding, scaling, and target transforms within each fitting fold or subset. Calibration rows are used only for interval calibration; test rows are used only for final scoring and descriptive held-out explanations.

## 11. China data-availability experiment

Within each outer repetition, hold calibration and test rows fixed. Use the full proper-fit pool once, then subsample that pool to 75%, 50%, and 25%, with 10 recorded subsampling seeds per reduced fraction.

- Repeating the full pool would create duplicate fits and is omitted.
- Sample without replacement.
- Use floor counts with a minimum of two fit rows.
- Record actual fit, calibration, and test counts.
- All preprocessing and tuning are confined to the selected fit subset.

## 12. Feature and data sensitivity analyses

- China: component-size versus aggregate `AFP`; `Added`, `Changed`, and `Deleted` timing-unverified sensitivity only; exclude effort-derived ratios and identifiers.
- NASA93: candidate project descriptors and COCOMO ratings; examine `equivphyskloc` only as recorded-size sensitivity pending timing evidence.
- COCOMO81: compare one-hot multiplier categories with documented numeric multipliers; examine `loc` as recorded-size sensitivity pending timing evidence.
- Desharnais: compare imputation versus complete cases and component versus aggregate Function Point representations; exclude `Length` from ex-ante scenarios.
- All datasets: raw effort versus `log1p` target modelling; inverse-transform and score in original units.
- Review duplicates, near-duplicates, distributions, outliers, and data quality. Do not automatically remove valid large projects.

## 13. Metric and output conventions

- Clip point predictions below zero to zero after inverse target transformation; apply consistently and record the rule.
- Use the median effort of the proper-fit subset as the NMIW denominator for each run. Record the denominator; it must be positive.
- Use the standard interval score at miscoverage `alpha`: interval width plus `2/alpha` times the distance below/above the interval for a miss.
- Fit raw and `log1p` point models, inverse-transform with `expm1` before clipping and scoring.
- Quantile interval models are fit on raw effort in this version.
- If fitted lower/upper quantiles cross, reorder each pair by pointwise minimum/maximum before ordinary quantile scoring and CQR calibration; record crossing counts.
- Plot error bars across repeated splits as descriptive standard deviations, not confidence intervals.

## 14. Inference and explainability

For MAE comparisons, report paired project-level loss differences as `MAE(A) - MAE(B)`, so positive values favor B. Report:

- Mean and median paired differences.
- A 95% percentile paired project bootstrap interval with 2,000 resamples.
- A two-sided Wilcoxon signed-rank test.
- Holm adjustment over the prespecified family of comparisons.

If a project appears in multiple repeated holdouts, aggregate its paired losses across appearances before resampling projects. Do not treat repeated split scores as independent projects.

For Random Forest and Gradient Boosting, calculate held-out permutation importance using 20 shuffles per feature, scoring the increase in MAE, and repeat across fits. Summarize mean rank, rank standard deviation, top-five frequency, and pairwise Spearman rank correlations. Importance describes the fitted model and is not causal; correlated features limit attribution. Do not use held-out importance to retune models.

## 15. Conformal interpretation

Split conformal and CQR coverage claims are marginal finite-sample claims under exchangeability. They do not guarantee conditional coverage for every project or coverage under arbitrary distribution shift.

Record calibration size, conformity score, finite rank, threshold/correction, and unsupported split/level. Highlight coarse thresholds on small datasets. Do not describe nominal coverage as guaranteed in every subgroup or in future populations that differ from the calibration data.

## 16. Software and research reproducibility requirements

- Preserve original raw files unchanged.
- Store file hashes, source URLs, download dates, version identifiers, and licence evidence.
- Keep raw, cleaned, and model-ready files in separate directories.
- Keep all preprocessing and model selection inside training folds.
- Record random seeds, package versions, model parameters, row indices, and output hashes.
- Preserve scripts/notebooks used to produce every table and figure.
- Do not commit restricted raw files to a public repository.
- Publish code and non-restricted outputs only after checking dataset licences and applicable terms.
- Mark every result table as exploratory or confirmatory.

## 17. Uploaded-file inventory outside the core analysis

The following uploaded items were identified but are not part of the current four-dataset benchmark scope:

| Uploaded item | Observed description | Protocol treatment |
|---|---|---|
| `all-tasks.csv` | Byte-identical to `renzo-pomodoro.csv`; 17,764 rows, 7 columns; task estimates/actuals in Pomodoros | Exclude from project-level effort analysis |
| `renzo-pomodoro.csv` | Renzo Pomodoro task-level data | Exclude from project-level effort analysis |
| `renzo-main.pdf`, `1901.01621v1.pdf` | SiP task-effort paper materials | Keep as optional task-level literature; separate dataset files would be needed for a SiP study |
| `Huijgens492.zip` | Contains CSV, PDF, and XLSX material for a candidate dataset | Hold for a separate rights, schema, target, and timing audit |
| `Automatically detecting the scopes of source code comments.pdf` | Source-code comment scope detection research | Out of scope |

Do not mistake the uploaded Renzo Pomodoro CSV for the SiP data. They have different schemas, units, and source descriptions.

## 18. Freeze checklist

### Data and rights

- [ ] Confirm exact raw-file versions, checksums, targets, units, and row counts for all four core datasets.
- [ ] Obtain and audit the NASA93 raw file.
- [ ] Resolve Desharnais 80-versus-81 row/version discrepancy.
- [x] Cross-check uploaded COCOMO81 project 32 against the 1993 published transcription of Boehm (1981, p. 496): DATA=1.08 and CPLX=0.85 match.
- [ ] Inspect Boehm (1981, p. 496) directly or obtain an authenticated facsimile; until then the uploaded CSV snapshot remains provisional and excluded from confirmatory analysis.
- [ ] Record an authoritative licence or written permission basis for China.
- [ ] Record an authoritative licence or written permission basis for NASA93.
- [ ] Record an authoritative licence or written permission basis for the exact COCOMO-81.csv file; no COCOMO81 modeling until cleared.
- [ ] Record an authoritative licence or written permission basis for the exact Desharnais.csv file; no Desharnais modeling until cleared.
- [ ] Keep Kitchenham excluded from calculations until rights for the separate ARFF/mirror or original dataset are established.
- [ ] Do not redistribute any raw or transformed dataset without permission under the applicable terms.

### Temporal provenance and feature roles

- [ ] Review every field-level temporal provenance record.
- [ ] Resolve feature definitions and measurement timing where documentary evidence exists.
- [ ] Keep unknown timing as `UNRESOLVED`; do not infer timing from predictive performance.
- [ ] Approve strict ex-ante primary feature roles only where evidence supports availability at the stated prediction time (currently none).
- [ ] Label any use of unverified features as retrospective benchmark analysis, not strict ex-ante estimation.

### Kitchenham-specific gates

- [ ] Verify dataset reuse terms before computing the paired estimate metrics.
- [ ] Preserve all 145 rows in the main descriptive comparison; include project 102 exclusion only as the prespecified sensitivity if the analysis is authorized.
- [ ] Keep the first-estimate-versus-actual analysis descriptive/paired; do not fit an independent model or prediction interval from one estimate per project.
- [ ] Resolve the paper/mirror completion-date label discrepancy before treating any completion date as actual.
- [ ] Verify actual-duration day-count and endpoint conventions before constructing any actual-end-date proxy or chronological split.

### Experimental freeze

- [x] Research questions and model families documented.
- [x] Repetition, subsampling, and split-count rules recorded.
- [x] Hyperparameter grids and inner resampling specified.
- [x] Metric definitions, interval score, and NMIW denominator specified.
- [x] Paired inference and Holm adjustment specified.
- [ ] Protocol version/date recorded and approved before confirmatory test-result inspection.
- [ ] Confirmatory execution authorized after all applicable data, rights, and feature gates are passed.

## 19. Current execution status

- No predictive models have been fitted under this protocol.
- No confirmatory test metrics have been calculated.
- The three uploaded core files (China, COCOMO81, Desharnais) have had basic file-level schema/count/hash inspection only; this is not a complete data-quality or rights audit.
- NASA93 raw data has not been supplied in the current file set inspected.
- Kitchenham's original 2002 paper has been reviewed, but the separate mirror/dataset reuse terms remain unverified; Kitchenham empirical calculations remain blocked.
- Strict ex-ante primary feature sets remain unapproved for all four core datasets.

The protocol is intentionally conservative. It separates what the source documentation establishes from unresolved file licensing, measurement-timing, and chronology questions. Any change to these decisions must be recorded in a new protocol version before confirmatory results are inspected.

## 20. References and source records

1. Kitchenham, B., Pfleeger, S. L., McColl, B., and Eagan, S. (2002). *An empirical study of maintenance and development estimation accuracy*. Journal of Systems and Software, 64(1), 57-77. https://doi.org/10.1016/S0164-1212(02)00021-3. See especially Sections 2-3 and Table 19 for the estimation process, variable timing, and actual versus estimated field descriptions.
2. Kitchenham et al. (2001). *An Empirical Study of Maintenance and Development Projects*. Technical Report TR/SE-0102, identified by the 2002 article as the source publishing the full dataset with Function Point elements and rejected estimates. Its access and reuse terms require separate verification.
3. Fang Hon Yun. (2010). *China: Effort Estimation Dataset*. Zenodo. https://doi.org/10.5281/zenodo.268446.
4. Menzies, T., Port, D., Chen, Z., Hihn, J., and Stukes, S. (2005). *Validation Methods for Calibrating Software Effort Models*. NASA93 source citation as listed by tera-PROMISE. https://openscience.us/repo/effort/cocomo/nasa93.html.
5. Boehm, B. W. (1981). *Software Engineering Economics*. Prentice-Hall. COCOMO81 historical source; see also Zenodo record https://doi.org/10.5281/zenodo.268424 and tera-PROMISE https://openscience.us/repo/effort/cocomo/coc81.html.
6. Desharnais, J.-M. (1988). *Analyse Statistique de la Productivite des Projets de Developpement en Informatique a Partir de la Technique des Points de Fonction*. MSc thesis, Universite du Quebec a Montreal; repository mirror: https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv.
7. Derek Jones, *Software-estimation-datasets* repository and README: https://github.com/Derek-Jones/Software-estimation-datasets. Treat this as a dataset collection/mirror, not a blanket licence for every included file.
8. SiP task dataset licence (optional out-of-scope resource): https://github.com/Derek-Jones/SiP_dataset/blob/master/LICENSE.md.
9. Zenodo help, licences and rights: https://help.zenodo.org/docs/deposit/describe-records/licenses/ and https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record.
10. Kelly, M. A. (1993). *A Methodology for Software Cost Estimation Using Machine Learning Techniques*. Naval Postgraduate School, Master’s thesis. Appendix A labels the 63-project table “COCOMO Data Set (Boehm, 1981, p. 496)” and transcribes project 32 with DATA=1.08 and CPLX=0.85. Publicly accessible thesis copy: https://upload.wikimedia.org/wikipedia/commons/0/0c/A_methodology_for_software_cost_estimation_using_machine_learning_techniques_%28IA_methodologyforso00kell%29.pdf. This is an independent transcription, not direct inspection of the 1981 book page.
11. tera-PROMISE, *coc81 dataset* change log. Records the December 2009 correction to project 32 DATA and CPLX values, without specifying the corrected values in the log: https://openscience.us/repo/effort/cocomo/coc81.html.
12. Zenodo record 10.5281/zenodo.268424. The record displays CC BY 4.0 for the listed `coc81-dem.arff` file; this protocol does not assume that licence automatically applies to the distinct GitHub `COCOMO-81.csv` mirror: https://zenodo.org/records/268424.

---

**Protocol v0.4.1-draft ends here.** Confirmatory execution remains blocked until the required data-rights, raw-file provenance, and feature-role gates are closed.

