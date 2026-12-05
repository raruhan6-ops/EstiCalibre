# EstiCalibre Analysis Protocol

**Version:** 0.4.4-draft  
**Protocol date:** 2026-12-05  
**Status:** Draft; confirmatory freeze remains open. No models have been fitted and no confirmatory metrics have been calculated.  
**Project:** EstiCalibre - Uncertainty-Aware Software Development Effort Estimation Using Explainable Machine Learning and Conformal Prediction.

## 1. Version 0.4.4 change log

This draft carries forward the source, licensing, feature-timing, split, model, calibration and metric rules established through v0.4.3. The changes in v0.4.4 are:

1. Adds the Menzies et al. (2007) COC81 provenance evidence: the paper identifies COC81 as 63 COCOMO-I records sourced from Boehm (1981), pp. 496–497, and identifies the Unbox CSV. The paper characterizes COCOMO and the paired COC81/NASA93 data source as public domain. This is strong published evidence from a paper co-authored by the PROMISE donor, but not a signed upstream rights declaration; COCOMO81 remains on hold.
2. Clarifies that Zenodo record 268424 displays CC BY 4.0 for its listed `coc81-dem.arff` file (MD5 `646444cc9cf5072f50c946a6869df546`). Its change log says JPL added expected defects and months to create `coc81-dem` in 2010. A 2023 study lists Unbox `COC81` and Zenodo `Coc81-dem` separately. The Zenodo licence is not presumed to cover the DASE or local CSV variant.
3. Adds `EstiCalibre_COCOMO81_Rights_Provenance_Update_v0.2.md`, which records the evidence, limits, and specific rights-holder clarification needed. The Zenodo file remains to be downloaded and compared.
4. Adds `EstiCalibre_Retrospective_Feature_Plan_v0.1-draft.md` and its feature matrix. These specify panel IDs, feature columns, alternatives, encoding, missingness and execution eligibility. They are retrospective panels only; the documentary review remains at zero strict ex-ante-approved predictors.
5. Adds nominal sample/calibration counts for the existing 60/20/20 split. The 90% conformal quantiles for the smaller Desharnais and conditional COCOMO81 samples use the maximum calibration order statistic and are therefore very coarse.
6. Updates the Desharnais thesis-year note. The 1996 IEEE paper and Derek Jones README cite December 1988; a 1995 paper, the DASE ARFF header and a 2024 review cite 1989. The evidence is mixed; no year is selected as definitive pending a primary UQAM thesis title page or catalogue record.
7. Reaffirms that the three cleared datasets may proceed to reproducible analysis preparation after protocol approval; COCOMO81 remains excluded until its rights and project-32 source-version gates are cleared. Kitchenham remains on hold and ISBSG deferred. No models or confirmatory metrics have been run.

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
Predict effort before project execution. Only features with documentary evidence that they were available by the specified prediction time may be included. At v0.4.3, no strict ex-ante predictor set is approved for any of the four core datasets.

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

| Dataset | Target field | Native unit | Selected source/version | Raw file now available | Snapshot observation |
|---|---|---:|---|---|---|
| China | `Effort` | Person-hours | DASE commit `37945fb`, `datasets/effortEstimation/chinaOriginal.arff` | `china.arff` (local) | 499 rows; 19 attributes; local file is byte-identical to DASE `chinaOriginal.arff` |
| NASA93 | `act_effort` | Person-months | DASE commit `37945fb`, `datasets/effortEstimation/nasa93.arff`; byte identity confirmed by Zenodo record 268419 MD5 | `nasa93.arff` (extracted from user-supplied DASE archive) | 93 rows; 24 attributes; exact MD5 match to Zenodo's `nasa93.arff` (not `nasa93-dem.arff`) |
| COCOMO81 | `actual` | Person-months | DASE commit `37945fb`, `datasets/effortEstimation/coc81_1_1.arff`, first numeric block | `COCOMO-81.csv` (local) | 63 rows; 19 columns; first numeric DASE block matches local CSV exactly after ID-column name mapping; rights remain on hold |
| Desharnais | `Effort` | Person-hours | DASE commit `37945fb`, `datasets/effortEstimation/desharnais_1_1.arff` | `Desharnais.csv` (local) | 81 raw rows; 12 dataset attributes; local CSV has one redundant `id` column duplicating `Project`; four projects contain sentinel missing values, leaving 77 complete cases |

The DASE archive is the user-supplied snapshot with full commit `37945fbc20797ce85327dec10591051d7c0a1f6f`. Do not treat similarly named variants as interchangeable: in particular, use `chinaOriginal.arff` as the exact China variant corresponding to the uploaded `china.arff`; use `nasa93.arff` rather than `nasa93-dem.arff`; use the first numeric data block of `coc81_1_1.arff`; and use `desharnais_1_1.arff` for the full 12-attribute Desharnais table.

For Desharnais, the selected file contains 81 raw records, with `-1` sentinels in `TeamExp` and `ManagerExp` for projects 38, 44, 66, and 75. These four rows leave 77 complete cases. The older Derek Jones README's statement of 80 rows is inconsistent with the actual CSV/ARFF data and is treated as stale metadata; no row is removed to force the count to 80. The local `id` field is redundant and is excluded from model features and row-content comparisons. The thesis-year metadata is inconsistent: the pinned DASE ARFF cites 1989, while the earlier Derek Jones source description used in the audit cites 1988. Preserve this discrepancy and verify the primary thesis catalogue entry before final bibliography freeze.

### 4.2 Uploaded raw-file snapshot hashes

Recompute these values if any file is replaced or downloaded again. These are exact local/source snapshots used for the current audit.

| File | Rows / schema observed | SHA-256 | Additional identity check |
|---|---|---|---|
| `china.arff` | 499 rows; 19 attributes | `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58` | Byte-identical to DASE `chinaOriginal.arff` in commit `37945fb` |
| `nasa93.arff` | 93 rows; 24 attributes | `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5` | MD5 `6bfcb7491cb8c592a7e719a50e086167`, identical to the `nasa93.arff` file checksum displayed in Zenodo record 268419 |
| `COCOMO-81.csv` | 63 rows; 19 columns | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` | Content-identical to the first numeric data block in DASE `coc81_1_1.arff` after mapping `project_id` to `num` |
| `Desharnais.csv` | 81 rows; 13 file columns (12 dataset attributes plus redundant `id`) | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` | Content-identical to DASE `desharnais_1_1.arff` after dropping redundant `id` |

The DASE archive SHA-256 is `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336`; its size is 46,863,593 bytes. DASE source-file SHA-256 values: `chinaOriginal.arff` `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58`; `nasa93.arff` `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`; `coc81_1_1.arff` `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe`; `desharnais_1_1.arff` `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430`.

The parser-level absence of null tokens in a CSV does not establish the absence of source-specific missing sentinels. Desharnais `-1` values are explicitly documented as missing in the ARFF header and must be recoded in an analysis copy only. Preserve the raw snapshot and hash.

### 4.3 Core source records

- China: DASE pinned `chinaOriginal.arff` at [commit `37945fb`](https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/chinaOriginal.arff); the uploaded `china.arff` is byte-identical. The same DASE study identifies China among its four CC0-declared datasets. Zenodo record [268446](https://zenodo.org/records/268446) also displays CC BY 4.0 for its deposit.
- NASA93: DASE pinned `nasa93.arff` at [commit `37945fb`](https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/nasa93.arff); its MD5 is identical to the `nasa93.arff` file listed in Zenodo [record 268419](https://zenodo.org/records/268419), whose Rights metadata lists CC BY 4.0. Do not substitute `nasa93-dem.arff`.
- COCOMO81: DASE pinned `coc81_1_1.arff` at [commit `37945fb`](https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/coc81_1_1.arff); use its first numeric block. Zenodo [record 268424](https://zenodo.org/records/268424) is a distinct source variant `coc81-dem.arff` with CC BY 4.0; do not treat its licence as automatically clearing the DASE/local variant until the actual file and rights relationship are verified.
- Desharnais: DASE pinned `desharnais_1_1.arff` at [commit `37945fb`](https://github.com/danrodgar/DASE/blob/37945fbc20797ce85327dec10591051d7c0a1f6f/datasets/effortEstimation/desharnais_1_1.arff); the local 81-row CSV matches after dropping the redundant `id` column. The DASE header identifies Martin Shepperd as donor, Dan Port as correction contributor, and J.-M. Desharnais's 1989 thesis as original source.

## 5. Dataset licensing, permission, and source-provenance gate

### 5.1 General rule

For each exact file, record the source URL, version or commit, download date, file checksum, rights holder if known, licence text or permission document, permitted research activities, attribution requirements, modification restrictions, and redistribution restrictions.

A repository being public, a file being downloadable, a Zenodo record being labelled open, or a journal article having an open-access licence does not by itself establish the licence of a separately hosted dataset file. A licence attached to a paper is not automatically a licence for the underlying corporate or machine-readable dataset.

Do not redistribute raw, cleaned, or transformed copies unless the applicable terms explicitly allow it. Derived results and figures may be published only where the applicable data terms allow the intended use.

### 5.2 Current licensing register

| Dataset | Evidence currently identified | Status | Required action |
|---|---|---|---|
| China | Local `china.arff` is byte-identical to DASE `chinaOriginal.arff` at commit `37945fb`; the cited 2026 study's four-dataset CC0 statement includes China. Zenodo record 268446 additionally displays CC BY 4.0. | `SOURCE-SPECIFIC REUSE BASIS IDENTIFIED — DASE CC0 / ZENODO CC BY 4.0; ANALYSIS CLEARED` | Preserve the selected file identity, attribution, and both source records; do not imply that this clears unrelated China dataset variants. |
| NASA93 | DASE `nasa93.arff` is 19,746 bytes and has MD5 `6bfcb7491cb8c592a7e719a50e086167`, exactly matching the `nasa93.arff` entry in Zenodo record 268419. The record lists CC BY 4.0. The selected variant is not `nasa93-dem.arff`. | `CC BY 4.0 IDENTIFIED FOR EXACT FILE; ANALYSIS CLEARED WITH ATTRIBUTION` | Cite Tim Menzies / Zenodo DOI 10.5281/zenodo.268419; retain the MD5/byte identity record and use the `nasa93.arff` variant. |
| COCOMO81 | DASE root `LICENSE` contains CC0 1.0 and the DASE file's first numeric block exactly matches local `COCOMO-81.csv`. However, the cited 2026 CC0 study does not list COCOMO81. The ARFF header traces content to Boehm (1981), transcribed by Srinivasan and Fisher, converted/donated by Tim Menzies, and corrected by Dan Port. Separate Zenodo record 268424 names Tim Menzies as creator, lists CC BY 4.0, and contains `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`); that distinct file has not been compared with the DASE/local variant. | `HOLD — UPSTREAM RIGHTS AUTHORITY AND VARIANT SCOPE NOT CONFIRMED` | Obtain a copy of the exact Zenodo `coc81-dem.arff` file and compare its 63-project core table; request written confirmation from Tim Menzies and/or DASE maintainers about the CC BY/CC0 scope and authority over the base COCOMO81 source/database material. Keep modelling and publication of derived COCOMO81 results blocked until a source-specific basis is confirmed. |
| Desharnais | DASE `desharnais_1_1.arff` at commit `37945fb` is covered by the repository root CC0 declaration; the cited 2026 study's four-dataset CC0 statement explicitly includes Desharnais. Its 81 × 12 table matches the local CSV after dropping local `id` duplicate of `Project`. | `CC0 DECLARED — ANALYSIS AND DERIVED RESULTS CLEARED FOR THE EXACT DASE SOURCE; UPSTREAM RIGHTS CAVEAT` | Use the DASE ARFF as canonical source and cite the original thesis/PROMISE donor/corrections. Keep the limited-rights caveat: CC0 only waives rights held by its affirmer. |
| Kitchenham | The 2002 article's CC BY-NC-ND notice covers the article, not automatically the separate machine-readable mirror or underlying corporate data. | `HOLD — DATASET REUSE TERMS UNVERIFIED` | Do not calculate new metrics or redistribute data until an authoritative dataset licence or written permission is obtained. |
| ISBSG | Not part of the four core files; no current file, licence, or data access was established for this project. | `DEFERRED — OUT OF CURRENT SCOPE` | Do not obtain, model, or cite as an included dataset until a separate access/licence and provenance audit is approved. |

Zenodo's own documentation says that the selected licence applies to all files in a deposition, while its policy says uploaders must possess the appropriate rights and that ownership remains with the pre-deposit owners. Accordingly, the CC BY 4.0 status of the one-file `coc81-dem.arff` deposit is a real, source-specific licence declaration for that deposit, but it does not automatically prove that the depositor held rights in all upstream COCOMO81 material or that the licence covers a differently versioned DASE file. CC0 itself is limited to rights held by the affirmer and disclaims responsibility for clearing third-party rights. The conservative COCOMO81 hold therefore remains appropriate.

The DASE repository's root `index.qmd` separately marks the teaching notes CC BY-NC-ND 3.0. That notice is recorded as a scope distinction: it appears to describe the DASE notes/website, while the root `LICENSE` is CC0 1.0; no nested data-specific `LICENSE`, `COPYING`, or `NOTICE` was found. This review does not infer that every upstream dataset contributor's rights were cleared by the root CC0 notice.

**Execution gate:** The selected China, NASA93, and Desharnais source variants have a documented reuse basis for research use subject to their respective licence terms and attribution. COCOMO81 remains excluded from exploratory and confirmatory modelling and from publication of derived COCOMO81 results until its upstream rights authority and exact variant scope are confirmed. Kitchenham remains on hold. ISBSG is deferred.

**DASE commit `37945fb` snapshot verification record:****DASE commit `37945fb` snapshot verification record:** The supplied archive's internal root is `DASE-37945fbc20797ce85327dec10591051d7c0a1f6f/`. Its only licence/copyright-style file is the root `LICENSE`, containing CC0 1.0 Universal; no nested `LICENSE`, `COPYING`, or `NOTICE` file was found. The archive SHA-256 is `2d3716f29f4239ed8e65fa421429e7eafec760d1fc2ed5c058ac23e9749f7336`. The DASE Desharnais file SHA-256 is `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430`; the local `Desharnais.csv` SHA-256 is `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`. The COCOMO81 DASE file SHA-256 is `d921cf94be8ba6f376ae34e084adf48fc3c26624ba1dbdbc0062e3e6a54dcefe`; the local `COCOMO-81.csv` SHA-256 is `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`. The ARFF and CSV hashes differ because formats/schemas differ; exact row-content comparisons and normalizations are recorded in `EstiCalibre_DASE_37945fb_Verification_Report.md` and `EstiCalibre_DASE_37945fb_File_Comparison_Register.csv`.

### 5.2.1 COCOMO81 additional provenance and rights evidence (2026-12-05)

Menzies et al. (2007), *Software Effort Estimation and Conclusion Stability*, identify COC81 as 63 COCOMO-I records sourced from Boehm (1981), pp. 496–497, and cite the Unbox file `coc81modeTypeLangType.csv`. The paper describes COCOMO as a public-domain model with published data and later describes COC81 and NASA93 as a public-domain COCOMO-style data source. Tim Menzies is a co-author of that paper and the donor named in the PROMISE/DASE history. This is strong published public-domain evidence and materially improves the provenance chain; it is not, by itself, a signed rights declaration or proof that all upstream rights were owned/controlled by the repository affirmer.

Zenodo record `10.5281/zenodo.268424` identifies Tim Menzies as creator and displays CC BY 4.0 for its listed file `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`). The record says JPL experts added expected defects and months in March 2010 to create `coc81-dem`. Feizpour et al. (2023) list the Unbox `COC81` CSV and Zenodo `Coc81-dem` as separate dataset entries. The Zenodo licence must be treated as specific to the listed deposit/file, not automatically applied to DASE `coc81_1_1.arff` or local `COCOMO-81.csv`. The file has not yet been downloaded and compared in this environment.

**Decision unchanged: HOLD.** Mark the COCOMO base table `PUBLIC-DOMAIN CHARACTERIZATION — STRONG PUBLISHED EVIDENCE; RIGHTS-HOLDER SCOPE NOT FORMALLY CONFIRMED`. No exploratory or confirmatory COCOMO81 modelling until the exact rights basis and project-32 source-version gate are closed or an explicitly approved protocol amendment removes the dataset from scope.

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

At v0.4.3, the strict ex-ante primary feature set remains empty for China, NASA93, COCOMO81, and Desharnais. Any later model run using candidate fields without timing proof must be labelled as a retrospective benchmark experiment with an explicit availability assumption.

## 8. Dataset-specific candidate features and sensitivities

These are exploratory candidate representations only. None is approved as a strict ex-ante primary feature set.

### 8.1 China

- Target: `Effort` (person-hours).
- Candidate size representations: component fields `Input`, `Output`, `Enquiry`, `File`, `Interface` versus aggregate `AFP`.
- Timing-unverified sensitivity: `Added`, `Changed`, `Deleted`.
- Exclude as predictors: `ID`; `PDR_AFP`, `PDR_UFP`, `NPDR_AFP`, `NPDU_UFP` (effort/productivity-derived); `N_effort` (alternative normalized effort outcome); and fields whose meaning or timing is not cleared, including `Resource`, `Dev.Type`, and `Duration`.
- Confirm the exact formulas for productivity/normalized effort fields and check the raw file against the Zenodo source version.

### 8.2 NASA93

- Target: `act_effort` (person-months); selected raw file `nasa93.arff` (93 rows, 24 attributes; SHA-256 `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`).
- The DASE file's MD5 (`6bfcb7491cb8c592a7e719a50e086167`) matches the `nasa93.arff` file listed in Zenodo record 268419, which displays CC BY 4.0. Cite Tim Menzies and the DOI. Do not substitute `nasa93-dem.arff`.
- Candidate retrospective fields: COCOMO cost-driver ratings and documented project descriptors; their row-level historical recording time remains unresolved.
- Exclude identifiers and target labels.
- Exclude `year` from predictors; use it only for a clearly labelled completion-year chronology/sensitivity analysis because it is not a start-date field.
- Treat `equivphyskloc` as recorded-size sensitivity until it is established whether each value is an estimate-time size or a realized final size.

### 8.3 COCOMO81

- Target: `actual` (person-months).
- Candidate exploratory fields: `dev_mode` and COCOMO effort-multiplier fields.
- Treat `loc` as recorded-size sensitivity until its estimation/measurement time is documented.
- Compare one-hot encoding of multiplier levels with documented numeric multiplier values; do not assume arbitrary ordinal codes are equally spaced.
- Project 32 in the uploaded `COCOMO-81.csv` has `DATA=1.08` and `CPLX=0.85`. These values match the project-32 row in Michael A. Kelly (1993), *A Methodology for Software Cost Estimation Using Machine Learning Techniques*, Appendix A, which labels the 63-project table as drawn from Boehm (1981, p. 496). The PROMISE changelog independently says the original PROMISE file had incorrect project-32 DATA/CPLX values and records a December 2009 correction, but does not publish the replacement values.
- **Version status:** the uploaded CSV (`SHA-256: f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78`) is `PROVISIONAL - INDEPENDENTLY CROSS-CHECKED`. The 1993 transcription is strong corroboration but is not the original Boehm book page; direct inspection of Boehm (1981, p. 496) or an authenticated facsimile remains outstanding. Keep this file version out of confirmatory analysis. Do not alter the raw file; any alternate row values must be separately versioned and documented.
- Modeling gate: no COCOMO81 modeling (exploratory or confirmatory) until reuse terms for this exact CSV are established. The Zenodo record’s CC BY 4.0 metadata is attached to its listed `coc81-dem.arff` record/file; do not assume it covers the separate GitHub `COCOMO-81.csv` mirror without file identity and rights evidence.

### 8.4 Desharnais

- Target: `Effort` (person-hours); canonical source `desharnais_1_1.arff` at DASE commit `37945fb` (81 rows × 12 attributes). The local `Desharnais.csv` is the same 81 × 12 table plus an `id` column identical to `Project`; remove `id` from analysis.
- Raw missing-value convention: the ARFF header explicitly states that `-1` means missing. Five sentinel values occur: `TeamExp=-1` for projects 38 and 44; `ManagerExp=-1` for projects 38, 66, and 75. Four projects (38, 44, 66, 75) are incomplete, leaving 77 complete cases.
- Preserve the original raw file unchanged. In a separate versioned analysis copy, map only these `-1` sentinel values in `TeamExp` and `ManagerExp` to missing. Never treat them as negative experience values.
- Primary data-quality comparison: complete-case results on the 77 rows. Sensitivity: retain all 81 projects and impute within each fitting fold only; learn imputation parameters from the training portion, never from calibration/test rows. Record per-fold sample counts and imputation values.
- Candidate exploratory fields: `TeamExp`, `ManagerExp`, and `Language`, but their stored measurement/planned-versus-actual timing remains unresolved.
- Treat function-point fields (`Transactions`, `Entities`, `PointsNonAdjust`, `Adjustment`, `PointsAjust`) as sensitivity-only until their measurement timing is documented. They are not strict ex-ante approved.
- Exclude `Project` and the local duplicate `id` from predictors. Exclude `YearEnd` as a predictor (completion-year chronology only) and `Length` from ex-ante features because it is actual project duration. `Effort` is target only.
- `PointsNonAdjust = Transactions + Entities` holds for all 81 rows. The candidate formula `PointsNonAdjust × (0.65 + 0.01 × Adjustment)` approximates stored `PointsAjust` within 0.51 for 80/81 rows; Project 66 is stored as 309 versus 310.62 from that formula (residual −1.62 before rounding). The ARFF comment's formula wording is internally inconsistent. Preserve all raw values and flag Project 66; do not silently recalculate `PointsAjust`.
- The selected DASE/PROMISE variant has 81 raw projects, whereas an older Derek Jones README says 80. Treat 81 as the observed raw count and 77 as complete-case count; the README figure is a stale/inconsistent source note, not a direction to delete a row.
- [x] Desharnais source identity, sentinel convention, sentinel locations, 81/77 counts, and duplicate-index handling reconciled.


**Bibliographic discrepancy:** the 1996 IEEE paper and Derek Jones README cite Desharnais's thesis as December 1988; the DASE ARFF and a 2024 review cite 1989. The evidence is genuinely mixed: a 1995 paper cites 1989, while a 1996 IEEE reference and the repository README cite December 1988. No year is selected as definitive until the UQAM title page or primary catalogue record is inspected. Do not freeze the final bibliography until that check is completed. See `EstiCalibre_Desharnais_Thesis_Year_Note_v0.2.md`.

### 8.5 Retrospective feature-panel specification (draft v0.1)

The complete proposed panel specification is maintained separately in `EstiCalibre_Retrospective_Feature_Plan_v0.1-draft.md` and `EstiCalibre_Retrospective_Feature_Matrix_v0.1.csv`. The plan is a retrospective benchmark plan, not a temporal approval. It selects aggregate versus component representations to avoid exact duplication, defines missing-value treatment, encodings and panel-specific exclusions, and records COCOMO81 as conditional/not executable.

The three currently cleared datasets have these proposed panels:

- **China:** main `AFP` aggregate-size panel; alternative `Input`, `Output`, `Enquiry`, `File`, `Interface` component panel; `Added`, `Changed`, `Deleted` only in a separately reported retrospective sensitivity. Exclude `Resource` until its codebook is resolved.
- **NASA93:** main retrospective COCOMO-I panel uses `mode`, the 15 categorical COCOMO driver ratings, and `equivphyskloc`; an expanded panel adds `cat2`, `forg`, and `center`; a no-size sensitivity omits `equivphyskloc`. One-hot encode nominal fields; `year` remains chronology only.
- **Desharnais:** main aggregate panel `PointsNonAdjust`, `Adjustment`, `Language`; component alternative `Transactions`, `Entities`, `Adjustment`, `Language`; extended experience panel adds `TeamExp`, `ManagerExp` with 77 complete cases and a fold-isolated 81-row imputation sensitivity. The questionable `PointsAjust` field remains disabled pending formula/source resolution.
- **COCOMO81:** conditional main panel `dev_mode`, 15 numeric multipliers and `loc`; categorical-multiplier and no-size sensitivities are specified but must not be executed until the rights and project-32 gates pass.

**Interpretation:** all selected feature values remain retrospective stored attributes. Strict ex-ante approved predictors remain zero. Do not claim that a named retrospective panel represents information available at project start.

## 9. Primary models and outcomes for the retrospective benchmarks (execution gated)

**Execution eligibility:** model specifications are shared across the retrospective benchmark design, but initial fitting is eligible only for China, NASA93 and Desharnais after approval of protocol v0.5. COCOMO81 remains blocked and must not be included in exploratory or confirmatory runs until its separate rights and version gates pass.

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

Use repeated random holdout with 60% proper model-fit pool, 20% calibration, and 20% untouched test, repeated for seeds 1001-1010 per dataset. The nominal scikit-learn ceiling counts under test-first splitting are China n=499: fit/calibration/test 299/100/100; NASA93 n=93: 55/19/19; Desharnais n=81: 48/16/17 (or complete-case n=77: 45/16/16); COCOMO81 n=63: 37/13/13 (conditional only). At 90% nominal coverage the calibration order statistic is rank 91/100, 18/19, 16/16, and 13/13 respectively; the smaller-set quantiles are maximally coarse and must be labelled accordingly.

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

## 18. Freeze checklist and v0.5 readiness

### Data and source identity

- [x] Exact source variants and snapshots verified for China, NASA93, COCOMO81, and Desharnais.
- [x] China local `china.arff` byte-matches DASE `chinaOriginal.arff`.
- [x] NASA93 raw file obtained from DASE archive; 93 × 24 schema checked; MD5 matches Zenodo's selected `nasa93.arff` file.
- [x] Desharnais 81-row source identity, four incomplete projects, five `-1` sentinels, 77 complete cases, and duplicate local `id` reconciled.
- [x] COCOMO81 63 × 19 file identity matched to DASE first numeric block.
- [x] COCOMO81 project-32 values independently cross-checked as DATA=1.08 / CPLX=0.85.
- [ ] Inspect Boehm (1981), p. 496 directly or obtain an authenticated facsimile; the selected COCOMO81 snapshot remains provisional/independently cross-checked, not primary-source verified.

### Rights and permission

- [x] China: source-specific DASE CC0 basis (the study's four-dataset statement includes China) and Zenodo 268446 CC BY 4.0 evidence recorded; local file byte-matches DASE `chinaOriginal.arff`.
- [x] NASA93: Zenodo 268419 CC BY 4.0 evidence recorded; DASE raw file MD5 matches the deposit's exact `nasa93.arff` entry.
- [x] Desharnais: DASE root CC0 notice and 2026 study's explicit inclusion of Desharnais in the CC0-declared set recorded; exact 81 × 12 table match established; upstream-rights caveat retained.
- [ ] COCOMO81: obtain authoritative clarification of DASE CC0 authority or verify and rely on an appropriate licensed source variant; Zenodo `coc81-dem.arff` CC BY 4.0 is a distinct, not-yet-compared file, and does not currently clear DASE/local COCOMO81.
- [ ] Kitchenham: verify dataset reuse terms before calculating paired estimate metrics.
- [x] ISBSG remains deferred/out of current scope.
- [ ] Do not redistribute any raw or transformed dataset unless permitted under the applicable terms.

### Temporal provenance and feature roles

- [x] Documentary field-timing review completed for all 75 records across the four core datasets.
- [x] Unknown timing is explicitly retained as `UNRESOLVED`; sensitivity-only and retrospective-only roles are identified; no timing is inferred from field names or predictive performance.
- [x] Strict ex-ante primary feature approval count recorded as **0** across all four datasets.
- [x] Retrospective-only benchmark framing is explicit; any future run must not be described as validation of project-start prediction.
- [ ] Freeze exact feature inclusion lists for each retrospective experiment before confirmatory test metrics are inspected.

### Kitchenham-specific gates

- [ ] Verify dataset reuse terms before computing paired estimate metrics.
- [ ] Preserve all 145 rows in the main descriptive comparison; include project 102 exclusion only as the prespecified sensitivity if analysis is authorized.
- [ ] Keep first-estimate-versus-actual analysis paired/descriptive; do not fit an independent model or prediction interval from one estimate per project.
- [ ] Resolve paper/mirror completion-date label discrepancy before treating any completion date as actual.
- [ ] Verify actual-duration day-count and endpoint conventions before constructing any actual-end-date proxy or chronological split.

### Experimental freeze

- [x] Research questions and model families documented.
- [x] Repetition, subsampling, split-count rules, hyperparameter grids, and inner resampling specified.
- [x] Metric definitions, interval score, NMIW denominator, paired inference, and Holm adjustment specified.
- [ ] Approve a final four-dataset feature inclusion table and scope statement.
- [ ] Resolve COCOMO81 rights and project-32 primary-source provenance (or explicitly remove COCOMO81 from the planned confirmatory scope in a new approved protocol).
- [ ] Record and approve protocol v0.5 before confirmatory test-result inspection.
- [ ] Authorize confirmatory execution only after all applicable gates are passed.

**v0.5 decision:** Do not freeze v0.5 yet. The documentary feature-timing review and source reconciliation can be signed off, but full four-dataset confirmatory scope remains blocked by COCOMO81 rights authority and the provisional project-32 primary-source check. Kitchenham remains a separate hold and is not required for the four-core benchmark; ISBSG is deferred.

## 19. Current execution status

- No predictive models have been fitted under this protocol.
- No confirmatory test metrics have been calculated or inspected.
- China: 499 × 19 local file is byte-identical to DASE `chinaOriginal.arff`; its source-specific rights basis is documented through DASE CC0 study statement and Zenodo 268446 CC BY 4.0 metadata.
- NASA93: selected `nasa93.arff` has been extracted from the user-supplied DASE archive; it has 93 rows × 24 attributes and an MD5 identical to the `nasa93.arff` file in Zenodo 268419, whose record displays CC BY 4.0.
- Desharnais: canonical DASE full-schema file is 81 × 12 and matches the local CSV after dropping duplicate `id`; five `-1` sentinels across four projects yield 77 complete cases. Analysis/derived-results use of the exact DASE file is cleared on the recorded CC0 source basis with an upstream-rights caveat.
- COCOMO81: DASE and local file contents match exactly (63 × 19); DASE root CC0 and separate Zenodo `coc81-dem.arff` CC BY 4.0 lead are documented, but neither currently resolves the rights scope over the exact DASE/local variant. Keep all COCOMO81 modelling and derived-result publication on hold. Project 32 remains provisional pending direct Boehm p.496 inspection.
- Feature-timing review covers 75 field records: 16 sensitivity-only, 40 unresolved, 12 excluded, 3 retrospective-only, and 4 target-only; no strict ex-ante primary predictor is approved.
- Kitchenham's original 2002 paper has been reviewed, but the separate machine-readable dataset reuse terms remain unverified; Kitchenham calculations remain blocked.
- ISBSG is deferred and not included.

This is an updated draft, not a v0.5 freeze. Any later change to rights, source variant, feature roles, or analysis scope must be logged before confirmatory test-result inspection.

## 20. References and source records

1. Kitchenham, B., Pfleeger, S. L., McColl, B., and Eagan, S. (2002). *An empirical study of maintenance and development estimation accuracy*. Journal of Systems and Software, 64(1), 57-77. https://doi.org/10.1016/S0164-1212(02)00021-3. See especially Sections 2-3 and Table 19 for the estimation process, variable timing, and actual versus estimated field descriptions.
2. Kitchenham et al. (2001). *An Empirical Study of Maintenance and Development Projects*. Technical Report TR/SE-0102, identified by the 2002 article as the source publishing the full dataset with Function Point elements and rejected estimates. Its access and reuse terms require separate verification.
3. Fang Hon Yun. (2010). *China: Effort Estimation Dataset*. Zenodo. https://doi.org/10.5281/zenodo.268446.
4. Menzies, T., Port, D., Chen, Z., Hihn, J., and Stukes, S. (2005). *Validation Methods for Calibrating Software Effort Models*. NASA93 source citation as listed by tera-PROMISE. https://openscience.us/repo/effort/cocomo/nasa93.html.
5. Boehm, B. W. (1981). *Software Engineering Economics*. Prentice-Hall. COCOMO81 historical source; see also Zenodo record https://doi.org/10.5281/zenodo.268424 and tera-PROMISE https://openscience.us/repo/effort/cocomo/coc81.html.
6. Desharnais, J.-M. *Analyse statistique de la productivité des projets informatique à partir de la technique des points de fonction*. The DASE ARFF header cites a 1989 University of Montreal master’s thesis; an earlier Derek Jones source description gives 1988. Verify the thesis catalogue record before final bibliographic lock; repository mirror: https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv.
7. Derek Jones, *Software-estimation-datasets* repository and README: https://github.com/Derek-Jones/Software-estimation-datasets. Treat this as a dataset collection/mirror, not a blanket licence for every included file.
8. SiP task dataset licence (optional out-of-scope resource): https://github.com/Derek-Jones/SiP_dataset/blob/master/LICENSE.md.
9. Zenodo help, licences and rights: https://help.zenodo.org/docs/deposit/describe-records/licenses/ and https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record.
10. Kelly, M. A. (1993). *A Methodology for Software Cost Estimation Using Machine Learning Techniques*. Naval Postgraduate School, Master’s thesis. Appendix A labels the 63-project table “COCOMO Data Set (Boehm, 1981, p. 496)” and transcribes project 32 with DATA=1.08 and CPLX=0.85. Publicly accessible thesis copy: https://upload.wikimedia.org/wikipedia/commons/0/0c/A_methodology_for_software_cost_estimation_using_machine_learning_techniques_%28IA_methodologyforso00kell%29.pdf. This is an independent transcription, not direct inspection of the 1981 book page.
11. tera-PROMISE, *coc81 dataset* change log. Records the December 2009 correction to project 32 DATA and CPLX values, without specifying the corrected values in the log: https://openscience.us/repo/effort/cocomo/coc81.html.
12. Zenodo record 10.5281/zenodo.268424. The record identifies Tim Menzies as creator, lists the single file `coc81-dem.arff` (MD5 `646444cc9cf5072f50c946a6869df546`), and displays CC BY 4.0. The listed file has not yet been compared against DASE `coc81_1_1.arff`; do not assume the licence automatically clears a different dataset variant: https://zenodo.org/records/268424.
13. Zenodo record 10.5281/zenodo.268419. It lists `nasa93.arff` (MD5 `6bfcb7491cb8c592a7e719a50e086167`) and `nasa93-dem.arff`; the selected DASE `nasa93.arff` file matches the first file's MD5. The record's Rights metadata identifies CC BY 4.0: https://zenodo.org/records/268419.
14. Zenodo record 10.5281/zenodo.268446, China dataset: https://zenodo.org/records/268446. Its Rights metadata identifies CC BY 4.0; the selected local China file independently byte-matches DASE `chinaOriginal.arff`.
15. Zenodo, General Policies: uploaders must possess appropriate rights; reuse is subject to the deposited file's licence; ownership is not transferred to CERN: https://about.zenodo.org/policies/.
16. Zenodo Developers, record metadata: the selected licence applies to all files in that deposition, not its metadata: https://developers.zenodo.org/.
17. Creative Commons, CC0 1.0 Legal Code: the affirmer applies CC0 only to rights of which they are owner; the legal code disclaims responsibility for third-party rights clearance: https://creativecommons.org/publicdomain/zero/1.0/legalcode.en.
18. Feizpour, E., Tahayori, H., and Sami, A. (2023). *CoBRA without experts: New paradigm for software development effort estimation using COCOMO metrics*. Journal of Software: Evolution and Process, 35(12), e2569. Its data availability statement lists COC81 at Unbox and Coc81-dem at Zenodo; it does not provide a dataset licence: https://doi.org/10.1002/smr.2569.

---

**Protocol v0.4.3-draft ends here.** Confirmatory execution remains blocked until the required data-rights, raw-file provenance, and feature-role gates are closed.


## 21. v0.4.4 current approval status (2026-12-05)

- Retrospective panels specified in draft feature plan v0.1; awaiting protocol v0.5 approval.
- China, NASA93 and Desharnais are eligible for later execution only after protocol approval and reproduction of source/hash checks.
- COCOMO81 remains blocked for both exploratory and confirmatory fitting: published public-domain evidence is strong but not a definitive rights-holder licence/waiver; `coc81-dem.arff` has not been uploaded/compared. Project 32 remains provisional pending Boehm p.496 verification.
- Kitchenham remains on hold at the user's direction; ISBSG deferred.
- Desharnais thesis year: 1988/1989 remains unresolved; primary UQAM verification remains outstanding.
- Strict ex-ante predictors approved: 0.
- No model has been fitted; no confirmatory metric has been calculated; no test results have been inspected.
- **Protocol v0.5 is not frozen or approved.**
