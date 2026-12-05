# EstiCalibre Analysis Protocol

**Version:** 0.5<br>
**Protocol date:** 2026-12-05<br>
**Status:** FROZEN — approved for 11 retrospective panels across China, NASA93, and Desharnais only. Strict ex-ante predictors approved: zero. COCOMO81 and DES-S2 excluded.<br>
**Project:** EstiCalibre - Uncertainty-Aware Software Development Effort Estimation Using Explainable Machine Learning and Conformal Prediction.

## 1. Version 0.5 change log

Protocol v0.5 freezes the method settings and approved retrospective scope recorded on 2026-12-05. Approval is documented in `EstiCalibre_Protocol_v0.5_Decision_Log.md` and the user-supplied decision record preserved under `docs/data_dictionaries/references/`.

1. Adds an explicit dataset-level licensing and rights-clearance gate. A public download or a paper's licence is not assumed to license a separate machine-readable dataset.
2. Clarifies Kitchenham's estimation process: the paper describes multiple estimates, one estimate selected as the basis of the client contract/budget, and focuses on the first estimate agreed with the client. The data were collected at various points in the project lifecycle; the paper does not provide a per-row timestamp for the `First.estimate` field in the public mirror.
3. Clarifies that the final Function Point count held in the Kitchenham corporate repository was added at project end; the preliminary Function Point estimates used for effort estimation were not held in that repository. The mirror's `Adjusted.function.points` is therefore not approved as an ex-ante predictor.
4. Records the Kitchenham article's discrepancy between prose referring to actual delivery date and Table 19 / the public mirror labelling the field `Estimated.completion.date`. The field will not be treated as actual completion until this is resolved.
5. Keeps Kitchenham on hold for empirical calculations until the mirror's reuse terms or another authoritative permission basis is confirmed.
6. Records the current workspace snapshots and checksums for all five local candidate datasets: China, NASA93, COCOMO81, Desharnais, and Kitchenham. These are repository snapshot records, not claims about which files were attached to a particular message.
7. Records several additional uploaded files as out of current scope to prevent accidental mixing of task-level and project-level datasets.
8. Preserves the v0.3 model families, split rules, tuning grids, metrics, inference procedures, and China data-availability experiment. No experimental results are added.
9. Incorporates the supplied four-core-dataset feature-timing review v1.1: 75 field records, zero strict ex-ante approvals, explicit sensitivity/retrospective/unresolved decisions, and evidence references. Reconciles its stale NASA93 inventory statement with the current local 93-row, 24-attribute file and hash.
10. Publishes a new consolidated 85-record provenance ledger: the 75 reviewed core fields (including the Desharnais mirror-added `id`) plus 10 separate Kitchenham fields. Kitchenham remains outside the v1.1 review and on hold.
11. Records the v1.2 documentary feature-timing signoff: review complete, 75 fields classified, and still zero strict ex-ante approvals; this is not approval of any predictor.
12. Adds byte-identity checks for the selected China and NASA93 files against the pinned DASE variants, plus the Desharnais sentinel and function-point reconciliation. COCOMO81 Zenodo evidence is recorded as a lead only; its exact-file scope and rights remain unresolved.
13. Records Menzies et al. (2007) as strong published public-domain characterization evidence for the 63-project COC81/Unbox source, without treating it as a formal rights grant or clearing the DASE/local derivative.
14. Freezes 11 retrospective panels across China, NASA93, and Desharnais. COCOMO81 and DES-S2 are excluded; the exact 88 approved dataset/panel/feature entries are in `EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv`.
15. Records schema-only preparation QA and verified Desharnais sentinel handling; authorizes model fitting and confirmatory scoring for approved panels, subject to the test-result handling rule in the decision log.

## 2. Scope and analysis tracks

### 2.1 Core benchmark scope

The source collection contains four core candidate datasets; the frozen v0.5 confirmatory scope includes three:

- China
- NASA93
- Desharnais

COCOMO81 is excluded from v0.5 while its rights and source-version gates remain open. Do not pool the three approved datasets. Their project populations, predictor definitions, collection processes, and effort units differ.

### 2.2 Separate Kitchenham track

Kitchenham is a separate **historical human-estimate-versus-actual comparison**, not a fifth interchangeable benchmark and not a newly trained independent prediction model. It remains excluded from empirical calculations until its dataset reuse terms are verified.

### 2.3 Prediction settings

Keep the following settings distinct in all reports:

**A. Strict ex-ante estimation**  
Predict effort before project execution. Only features with documentary evidence that they were available by the specified prediction time may be included. At v0.5, no strict ex-ante predictor set is approved for any of the four core datasets.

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

| Dataset | Target field | Native unit | Commonly reported project count | Local raw file | Current snapshot observation |
|---|---|---:|---:|---|---|
| China | `Effort` | Person-hours | 499 | `data/raw/china.arff` | 499 data rows; 19 attributes |
| NASA93 | `act_effort` | Person-months | 93 | `data/raw/nasa93.arff` | 93 rows; 24 attributes; SHA-256 recorded below |
| COCOMO81 | `actual` | Person-months | 63 | `data/raw/cocomo81.csv` | 63 rows; 19 columns; 0 parser-recognized nulls |
| Desharnais | `Effort` | Person-hours | 81 in selected DASE/PROMISE and local snapshots; collection README says 80 | `data/raw/desharnais.csv` | 81 rows; 13 columns; 5 `-1` sentinel cells across four projects; 77 complete cases |

### 4.2 Separate Kitchenham track

Kitchenham is present locally as `data/raw/kitchenham.arff` (145 rows, 10 attributes; SHA-256 recorded below). It remains a conditional historical estimate comparison and is not a fifth interchangeable model benchmark. New paired estimate metrics remain on hold until dataset reuse terms are verified.

The record counts above are source/version descriptors, not a substitute for checking the exact file used in each run. The selected Desharnais CSV contains 81 project rows and its 81x12 data table matches the pinned DASE/PROMISE ARFF exactly after dropping redundant `id` (= `Project`). The collection README says 80; preserve that documentation discrepancy, but the selected table is now cross-verified. Preserve all 81 raw rows.

### 4.3 Local raw-file snapshot hashes

The following SHA-256 values identify the exact local workspace snapshots audited for v0.5. Recompute them if a file is replaced or downloaded again.

| File | Rows / schema observed | SHA-256 |
|---|---|---|
| `data/raw/china.arff` | 499 rows; 19 attributes | `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58` |
| `data/raw/nasa93.arff` | 93 rows; 24 attributes | `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5` |
| `data/raw/cocomo81.csv` | 63 rows; 19 columns | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` |
| `data/raw/desharnais.csv` | 81 rows; 13 columns | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` |
| `data/raw/kitchenham.arff` | 145 rows; 10 attributes | `0832342b248418cca324cebe77d86d2f90ae223c1119af9360783bdbad0b2ac0` |

The file-level check found no parser-recognized null cells in the local COCOMO81 and Desharnais CSV snapshots. This does **not** establish that all coded values are valid or that there are no sentinel values; numeric codes, zero values, duplicates, and source-specific missing-value conventions still require inspection.

### 4.4 Core source records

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

| Dataset | Evidence currently identified | Status at v0.5 | Required action |
|---|---|---|---|
| China | Local `china.arff` is byte-identical to DASE `chinaOriginal.arff` at the pinned commit; the study includes China in its four-dataset CC0 statement. Zenodo 268446 also displays CC BY 4.0. | `ANALYSIS CLEARED FOR EXACT FILE; ATTRIBUTION REQUIRED` | Preserve variant identity; cite the DASE commit and Zenodo creator/DOI. Do not extend this to other China variants. |
| NASA93 | Local `nasa93.arff` is byte-identical to pinned DASE `nasa93.arff`; its MD5 matches the exact file listed on Zenodo 268419, which displays CC BY 4.0. | `LICENSE IDENTIFIED - ATTRIBUTION REQUIRED` | Preserve a dated metadata snapshot/export; cite the dataset creator and exact `nasa93.arff` variant; do not substitute `nasa93-dem.arff`. |
| COCOMO81 | The selected GitHub mirror has no root `LICENSE`; the DASE first numeric block matches all 63x19 local cells under its root CC0 declaration. Menzies et al. (2007) identifies the 63-project Unbox COC81 source and describes COC81/NASA93 as a public-domain COCOMO-style data source. This is strong published characterization evidence, but does not formally establish authority for every upstream right or derivative. Zenodo CC BY 4.0 is limited to the separately listed `coc81-dem.arff` until its exact scope is established. | `HOLD - STRONG PUBLISHED PUBLIC-DOMAIN CHARACTERIZATION; RIGHTS SCOPE NOT FORMALLY CONFIRMED` | Record direct rights confirmation or an approved institutional/legal determination; otherwise explicitly exclude COCOMO81 from the approved analysis scope |
| Desharnais | The DASE snapshot at commit `37945fbc20797ce85327dec10591051d7c0a1f6f` has a root CC0 1.0 `LICENSE`; the cited 2026 study explicitly names Desharnais among the DASE-retrieved CC0 datasets. Its `desharnais_1_1.arff` (81x12) matches all local CSV data after dropping redundant `id` (= `Project`). | `DASE CC0 DECLARED - ANALYSIS AND DERIVED RESULTS CLEARED; UPSTREAM RIGHTS CAVEAT` | Cite the DASE commit and PROMISE provenance. Retain the 80-row README discrepancy and do not overstate independent title-chain verification. |
| Kitchenham | The 2002 journal article states CC BY-NC-ND for the article. No separate licence for `kitchenham.arff` or the underlying CSC project records has been verified | `HOLD - DATASET REUSE TERMS UNVERIFIED` | Do not calculate new metrics from the mirror until an authoritative dataset licence or written permission is established |

The current GitHub collection README describes a collection of public software-estimation datasets but does not itself provide one blanket licence covering all datasets in the collection. Rights must be checked per dataset and source.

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

SiP is a task-level dataset measured in hours, not a directly interchangeable large-project benchmark. It is not added to the v0.5 core scope. If considered later, treat it as a separate task-level study, retain attribution, do not redistribute modified data, and document its own temporal and feature-availability rules.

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
- Add a prespecified sensitivity excluding project 102 (
 = 144`), since the original article presents analyses both with and without that outlier. Do not delete project 102 from the raw file or main descriptive table.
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

At v0.5, no strict ex-ante predictor set is approved for any dataset. The frozen retrospective panels do not change that status. The completed review and field-level decisions are in `docs/data_dictionaries/feature_timing_review_v1.1.md`, `docs/data_dictionaries/feature_timing_register_v1.1.csv`, and the documentary signoff supplied as `docs/data_dictionaries/references/EstiCalibre_Feature_Timing_Signoff_v1.2-supplied.md`; the consolidated 85-record ledger is `EstiCalibre_Complete_Field_Level_Temporal_Provenance_Register_v1.1.csv`. The 75 reviewed core fields have no strict ex-ante approvals; the 10 Kitchenham records are outside this review and remain on hold. Any later model run using candidate fields without timing proof must be labelled as a retrospective benchmark experiment with an explicit availability assumption.

## 8. Dataset-specific candidate features and sensitivities

These are exploratory candidate representations only. None is approved as a strict ex-ante primary feature set.

### 8.1 China

- Target: `Effort` (person-hours).
- The six functional-size fields (`AFP`, `Input`, `Output`, `Enquiry`, `File`, `Interface`) are sensitivity-only: their definitions are documented, but the stored values have no row-level measurement date.
- Keep `Added`, `Changed`, and `Deleted` sensitivity-only because their collection time is undocumented. Keep `Resource` and `Duration` unresolved; `Dev.Type` is constant in the selected version.
- Exclude `ID`; effort/productivity-derived `PDR_AFP`, `PDR_UFP`, `NPDR_AFP`, `NPDU_UFP`; and `N_effort` (an alternative normalized outcome).
- Confirm the exact formulas for productivity/normalized effort fields and check the raw file against the Zenodo source version.

### 8.2 NASA93

- Target: `act_effort` (person-months).
- Keep COCOMO cost-driver ratings and project descriptors unresolved: the sources document meanings but not assignment time for stored NASA93 values.
- Exclude identifiers and target labels.
- Exclude identifiers. `year` is completion-year metadata and may be used only for a clearly labelled retrospective chronological ordering.
- Treat `equivphyskloc` as sensitivity-only: sources describe estimated size but do not establish the estimate phase or row-level timing.
- The local `nasa93.arff` snapshot is present and hashed; this does not establish predictor timing or rights beyond the Zenodo record license.

### 8.3 COCOMO81

- Target: `actual` (person-months).
- Keep `dev_mode` and the 15 COCOMO effort multipliers unresolved; the record file does not establish when the values were assigned.
- Keep `loc` sensitivity-only: source documentation says measured or estimated without a per-row distinction.
- Compare one-hot encoding of multiplier levels with documented numeric multiplier values; do not assume arbitrary ordinal codes are equally spaced.
- Project 32 DATA/CPLX (`1.08`/`0.85`) match Kelly's 1993 NPS thesis transcription of Boehm (1981, p. 496), Appendix A. Record this as an independent published cross-check; direct inspection of Boehm p. 496 or an authenticated corrected PROMISE file remains outstanding. Keep the CSV provisional and gated on exact-file rights, provenance, and feature-timing decisions.

### 8.4 Desharnais

- Target: `Effort` (person-hours).
- Keep `TeamExp`, `ManagerExp`, and `Language` unresolved until the stored values' dates/phase are established.
- Treat function-point fields (`Transactions`, `Entities`, `PointsNonAdjust`, `Adjustment`, `PointsAjust`) as sensitivity-only; their measurement timing is undocumented.
- Exclude `Project` and the CSV mirror/export `id` from prediction.
- `YearEnd` is completion-year chronology only. Exclude `Length` from ex-ante analysis because the ARFF defines it as actual schedule; any later-stage use must be separately labelled.
- Compare component-based function-point fields with aggregate `PointsAjust` representations.
- Compare training-fold imputation with complete-case analysis. Inspect zero and other coded values; zero parser-recognized nulls does not prove absence of sentinel missing values.
- Preserve all 81 raw Desharnais rows. Recode `TeamExp=-1` for projects 38 and 44, and `ManagerExp=-1` for projects 38, 66, and 75, as missing in derived copies. The complete-case population is 77 rows; any all-81-row imputation sensitivity must fit imputation within each training fold and apply it to held-out rows without leakage.
- `PointsNonAdjust = Transactions + Entities` for all 81 rows. Candidate `PointsAjust = PointsNonAdjust * (0.65 + 0.01 * Adjustment)` agrees within 0.51 of the stored integer for 80/81 rows. Project 66 stores 309 versus candidate 310.62 (residual -1.62); preserve the source value, flag the anomaly, and do not recalculate it.
- The collection README's 80-row statement remains a source discrepancy, but the selected 81-row content is cross-verified against DASE/PROMISE. Keep predictor timing unresolved.

### 8.5 Frozen retrospective feature panels

The approved feature plan is `EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md`; exact feature membership is `EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv`. The 11 approved panels contain 88 dataset/panel/feature entries. All panels use stored historical values and must be labelled retrospective; they confer no strict ex-ante approvals. COCOMO81 and DES-S2 are excluded from frozen v0.5.

| Dataset | Main panel | Alternative/sensitivity panels | Preparation status |
|---|---|---|---|
| China | **CHN-R1:** `AFP` | CHN-R2, CHN-S1a, CHN-S1b | Approved under v0.5 |
| NASA93 | **NASA-R1:** mode, 15 categorical COCOMO-I ratings, `equivphyskloc` | NASA-S1, NASA-S2 | Approved under v0.5 |
| Desharnais | **DES-R1:** `PointsNonAdjust`, `Adjustment`, `Language` | DES-R2, DES-S1-CC (77 complete cases), DES-S1-IMP (81 rows; fold-contained imputation) | Approved under v0.5 |
| COCOMO81 | None | COC-R1, COC-S1, COC-S2 excluded | Out of scope; rights/version gates remain open |

Common controls: exclude identifiers, targets, productivity ratios, and disallowed post-outcome fields; use one-hot encoding for nominal categories; fit imputation/scaling within proper-fit folds; record panel ID, source hash, row IDs, transforms, and seed in each run manifest. The frozen decision log defines the test-result handling rule.

## 9. Primary models and outcomes for the three approved retrospective benchmarks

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
- Gradient Boosting: 
_estimators` in `{50, 100}`, `learning_rate` in `{0.03, 0.05}`, and `max_depth` in `{1, 2}`.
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
- COCOMO81 sensitivity panels are excluded from v0.5; no COCOMO81-derived analysis or results are authorized under this freeze.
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

- [x] Freeze exact raw-file versions, checksums, targets, units, and row counts for the approved three-dataset scope (China, NASA93, Desharnais); record all five local candidate snapshots in `source_register.csv`.
- [x] Record the selected NASA93 `nasa93.arff` exact-file identity and CC BY 4.0 attribution requirements.
- [x] Verify the selected Desharnais 81x12 data against DASE/PROMISE after dropping redundant `id`; preserve the raw 81-row source and document the 80-row README discrepancy.
- [x] Record the Desharnais 1988 working bibliography year and disclose the DASE 1989 header discrepancy; primary UQAM verification is pending and is not an execution gate.
- [x] Exclude COCOMO81 from v0.5 because rights-holder scope and direct Project 32 source-version verification are unresolved; do not interpret exclusion as rights clearance.
- [x] Record the China/NASA93 selected-file rights and exact variant decisions in the licensing review.
- [x] Record Desharnais DASE CC0 source basis and upstream-rights caveat.
- [x] Keep Kitchenham on hold and exclude it from v0.5 computations.
- [x] Do not redistribute raw or transformed datasets unless applicable terms permit it.

### Temporal provenance and feature roles

- [x] Complete and record the 75-field documentary timing review; strict ex-ante predictors approved: zero.
- [x] Approve the exact 11 retrospective panels for China, NASA93, and Desharnais in `EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md` and matrix v1.0.
- [x] Label every result retrospective; do not claim project-start availability or operational ex-ante prediction.
- [x] Preserve aggregate/component alternatives as separate panels and exclude target-derived or post-outcome fields.
- [x] Keep DES-S2 excluded until the `PointsAjust` formula/source issue is resolved; preserve Project 66's stored value.
- [x] Keep all COCOMO81 panels excluded under v0.5.

### Kitchenham-specific gates

- [x] Keep dataset reuse terms unresolved and paired metrics on hold.
- [x] Preserve the date-label discrepancy and duration-convention uncertainty; do not conduct Kitchenham chronology or estimate-versus-actual calculations under this freeze.

### Experimental freeze

- [x] Research questions, model families, split seeds/counts, tuning grids, interval methods, metrics, inference, and sensitivity rules are specified in v0.5.
- [x] Dataset-specific panel configurations match the approved matrix, preserve row IDs, and keep preprocessing within proper-fit folds.
- [x] Protocol v0.5 and its 2026-12-05 approval decision are recorded.
- [x] Authorize confirmatory retrospective fitting, tuning, calibration, and scoring for the 11 approved panels only.
- [x] Complete all fitting, tuning, and calibration work before opening/reviewing test-result tables; do not use test results to change the frozen design.

## 19. Frozen execution status

- Protocol v0.5 is frozen for China, NASA93, and Desharnais; the approved matrix has 11 panels and 88 field entries.
- COCOMO81 and DES-S2 are excluded. Kitchenham remains on hold; ISBSG remains deferred.
- Strict ex-ante primary feature sets remain unapproved; all authorized runs are retrospective.
- Desharnais raw n=81 is preserved. DES-S1-CC uses 77 complete rows; DES-S1-IMP uses all 81 with fold-contained imputation. The sentinel-recoded local copy is git-ignored and reproducible from raw data/config.
- No predictive models have been fitted and no confirmatory metrics have been calculated at the time of this freeze.
- The test-result handling rule above remains in effect throughout execution.

---

**Protocol v0.5 is frozen.** Any change to approved datasets, panels, features, tuning, splits, calibration, or metrics requires a versioned protocol amendment before affected test-result tables are reviewed.
## 20. References and source records

1. Kitchenham, B., Pfleeger, S. L., McColl, B., and Eagan, S. (2002). *An empirical study of maintenance and development estimation accuracy*. Journal of Systems and Software, 64(1), 57-77. https://doi.org/10.1016/S0164-1212(02)00021-3. See especially Sections 2-3 and Table 19 for the estimation process, variable timing, and actual versus estimated field descriptions.
2. Kitchenham et al. (2001). *An Empirical Study of Maintenance and Development Projects*. Technical Report TR/SE-0102, identified by the 2002 article as the source publishing the full dataset with Function Point elements and rejected estimates. Its access and reuse terms require separate verification.
3. Fang Hon Yun. (2010). *China: Effort Estimation Dataset*. Zenodo. https://doi.org/10.5281/zenodo.268446.
4. Menzies, T., Port, D., Chen, Z., Hihn, J., and Stukes, S. (2005). *Validation Methods for Calibrating Software Effort Models*. NASA93 source citation as listed by tera-PROMISE. https://openscience.us/repo/effort/cocomo/nasa93.html.
5. Boehm, B. W. (1981). *Software Engineering Economics*. Prentice-Hall. COCOMO81 historical source; see also Zenodo record https://doi.org/10.5281/zenodo.268424 and tera-PROMISE https://openscience.us/repo/effort/cocomo/coc81.html.
6. Desharnais, J.-M. (1988, preferred working year; DASE header cites 1989, primary UQAM verification pending). *Analyse Statistique de la Productivite des Projets de Developpement en Informatique a Partir de la Technique des Points de Fonction*. MSc thesis, Universite du Quebec a Montreal; DASE header cites 1989 while the Derek Jones README cites 1988; repository mirror: https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv.
7. Derek Jones, *Software-estimation-datasets* repository and README: https://github.com/Derek-Jones/Software-estimation-datasets. Treat this as a dataset collection/mirror, not a blanket licence for every included file.
8. SiP task dataset licence (optional out-of-scope resource): https://github.com/Derek-Jones/SiP_dataset/blob/master/LICENSE.md.
9. Zenodo help, licences and rights: https://help.zenodo.org/docs/deposit/describe-records/licenses/ and https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record.
10. Bosu, M. F. (2015). *Data Quality in Empirical Software Engineering*. PhD thesis, University of Otago. Dataset-specific provenance and chronology review, cited in the supplied feature timing review: https://ourarchive.otago.ac.nz/esploro/outputs/doctoral/Data-Quality-in-Empirical-Software-Engineering/9926479903701891.
11. Hariyanto, A., Noersasongko, E., Marjuni, A., and Rijati, N. (2026). *Availability-audited Evaluation of Scale-aware Software Effort Estimation: A Fold-isolated Reanalysis*. DOI: https://doi.org/10.22266/ijies2026.1031.70. Used only for the China availability audit and leakage evidence; its planning-time estimand does not establish row-level source timestamps.
12. Rodríguez, D., and Dolado, J. *DASE: Data analysis in software engineering (book and dataset repository)*. DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f`; root CC0 1.0 declaration. The Desharnais file is used as the canonical source record after exact content comparison with the local CSV; COCOMO81 remains rights-gated pending upstream-authority confirmation. https://github.com/danrodrgar/DASE/tree/37945fbc20797ce85327dec10591051d7c0a1f6f.
13. Ihsine, A., and Ihsine, S. (2026). *When Does Combining Software-Effort Estimates Help? Evidence from Four Public Project Datasets*. arXiv:2611.06948. Its availability statement identifies four DASE CC0 datasets, including China and Desharnais but not COCOMO81. https://doi.org/10.48550/arXiv.2611.06948.
14. Zenodo record 268424, `coc81-dem.arff`, CC BY 4.0 metadata and file listing; exact scope for the selected COCOMO81 CSV remains unresolved. https://zenodo.org/records/268424.
15. Menzies, T., Jalali, O., Hihn, J., Baker, D., and Lum, K. (2007). *Software Effort Estimation and Conclusion Stability*. Appendix A identifies 63-row COC81 as sourced from Boehm (1981), pp. 496–497, gives the Unbox URL, and characterizes the COC81/NASA93 pair as a public-domain COCOMO-style data source. This is published characterization evidence, not a formal license/rightsholder grant. https://citeseerx.ist.psu.edu/document?doi=2de9231bb09a00f6d4b9fda5abdfb5d5f416658a&repid=rep1&type=pdf.
16. Feizpour, E., Tahayori, H., and Sami, A. (2023). *CoBRA without experts: New paradigm for software development effort estimation using COCOMO metrics*. Its data-availability statement distinguishes Unbox `COC81` from Zenodo `Coc81-dem`. https://doi.org/10.1002/smr.2569.

---

**Protocol v0.5 is frozen for the approved three-dataset, 11-panel retrospective study. COCOMO81 and DES-S2 are excluded.**



