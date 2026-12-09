# EstiCalibre — Updated Temporal Provenance and Field-Level Dataset Register

**Research project:** Uncertainty-Aware Software Development Effort Estimation Using Explainable Machine Learning and Conformal Prediction  
**Version:** 2.0 — temporal-provenance revision  
**Prepared:** 2 December 2026  
**Scope of this update:** Complete field-level registers for NASA93 and Desharnais, corrected time-aware interpretation, data-quality issues, and implementation decisions.

---

## 1. Executive summary

This revision applies a strict predictor-availability rule: a variable may enter the primary *ex-ante* effort-estimation model only when evidence supports that it was available at the defined prediction time. A variable's presence in a benchmark file, its use as an input in a historical COCOMO equation, or its correlation with actual effort does **not** establish that the historical value was recorded before project execution.

The deeper review establishes the following:

1. **NASA93 has project completion-year information** in the released data. The PROMISE page lists the 93-project year distribution. Bosu's time-aware thesis explicitly says the PROMISE years represent project completion years and that project start dates are not available. The raw ARFF comment, however, labels the field `year of development`; this wording conflict must be documented. The field is appropriate for a completion-year chronological split, not as an ex-ante predictor.
2. **Desharnais has `YearEnd`, a completion-year field.** Bosu says only completion year is available and no project start date is provided. The release contains a 1982 `YearEnd` value, while one narrative sentence in the thesis says the projects were undertaken between 1983 and 1988; the thesis's timeliness table reports 1982–1988. Preserve raw values and record the discrepancy rather than altering the record.
3. **Neither dataset provides project start dates.** Completion-year ordering is useful for time-aware evaluation but is not equivalent to a strict chronological split by project start. A project could have started before the training cutoff and completed after it.
4. **NASA93 predictor timestamps remain undocumented.** The COCOMO effort multipliers are model inputs by design, but the NASA93 documentation does not say when the individual ratings were assigned. `equivphyskloc` is described as equivalent physical KLOC; Bosu describes NASA93 size as *estimated* LOC, but the actual estimate date and update history are absent.
5. **Desharnais predictor timestamps remain undocumented for most non-outcome fields.** The documentation defines the fields, but does not establish when TeamExp, ManagerExp, Transactions, Entities, Adjustment, PointsNonAdjust, PointsAjust, or Language were frozen relative to project start.
6. `Length` and `Effort` in Desharnais are actual outcomes. `act_effort` in NASA93 is the actual effort target. They must not be predictors in an ex-ante model.

**Current strict-primary-model decision:** No NASA93 or Desharnais predictor is approved yet on field-level pre-execution timestamp evidence alone. Their completion-year fields can support an explicitly labelled time-aware *proxy* evaluation. Predictor fields remain unresolved until further provenance is supplied.

---

## 2. Operational definitions and decision rules

### 2.1 Prediction-time boundary

For the primary research scenario, define the prediction time as:

> **T0 = the beginning of software project execution, before project work has commenced.**

A field is eligible for the primary predictor set only if a source demonstrates that the recorded value was available at or before T0. If the field's date or reference point is undocumented, classify the timing as **UNKNOWN**.

### 2.2 Status labels

| Label | Meaning | Modeling treatment |
|---|---|---|
| `PLANNED / ESTIMATED` | A prospective value intended to describe the proposed project | Eligible only if evidence confirms it was recorded by T0 |
| `ACTUAL / REALIZED` | A value observed during or after execution | Exclude from an ex-ante predictor set; may be an outcome or later-stage predictor in a different scenario |
| `DERIVED` | Calculated from one or more other fields | Inherits the temporal status of its inputs; derivation does not make it pre-project |
| `DESCRIPTIVE / IDENTIFIER` | A code, ID, or project descriptor | Usually not a predictor; check whether it leaks cohort, organization, or project identity |
| `UNKNOWN` | Documentation does not establish planned/actual status or recording time | Exclude from primary model; sensitivity-only only with an explicitly different scenario and caveat |

### 2.3 Three different temporal concepts

- **Project start date:** when project execution began.
- **Predictor measurement/recording date:** when a feature value was measured, estimated, approved, or frozen.
- **Project completion date:** when the project ended.

Do not substitute the Zenodo upload date, repository donation date, dataset publication date, thesis publication date, or cohort-year range for a field-level measurement timestamp.

### 2.4 Evaluation labels

Use these labels precisely:

- **Strict ex-ante evaluation:** predictor values are verified as available at/before project start; requires a start-date or measurement-time audit.
- **Completion-year chronological proxy:** training projects are ordered by known completion year and tested on later completion years. This is time-aware, but not a strict project-start chronological test.
- **Retrospective benchmark evaluation:** a conventional random/grouped split with no claim that all predictors were available before project execution.

---

# 3. NASA93 — dataset profile and complete field register

## 3.1 Identity and source record

| Item | Record |
|---|---|
| Dataset | NASA93 / COCOMO NASA 2 |
| Public record | [Zenodo record 268419](https://zenodo.org/records/268419) |
| DOI | [10.5281/zenodo.268419](https://doi.org/10.5281/zenodo.268419) |
| PROMISE description | [tera-PROMISE NASA93 page](https://openscience.us/repo/effort/cocomo/nasa93.html) |
| Raw ARFF schema mirror | [NASA93 ARFF in timm/ourmine](https://github.com/timm/ourmine/blob/master/our/arffs/effest/nasa93.arff) |
| Observations / attributes | 93 observations; 24 attributes |
| Format | ARFF (`nasa93.arff`) |
| Target | `act_effort` |
| Target unit | Person-months; one person-month = 152 person-hours, including development and management hours |
| Project cohort | Completion years represented from 1971 through 1987 in the PROMISE version, according to Bosu's time-aware reanalysis |
| Start dates | Not available in the dataset, according to Bosu (2015) |
| Missing attributes | The NASA93 ARFF header states that there are no missing attributes |
| Collector named by PROMISE | Jairus Hihn, Jet Propulsion Laboratory / NASA |
| Donation to PROMISE | Donated by Tim Menzies on 8 February 2006 (PROMISE changelog) |

The Zenodo record describes 93 instances and 24 attributes: 15 standard COCOMO-I discrete effort multipliers, seven project descriptors, one LOC measure, and actual effort in person-months. It contains both `nasa93.arff` and a separate `nasa93-dem.arff`; do not silently substitute the derivative `nasa93-dem` version for the standard 24-field `nasa93` file. The PROMISE page notes that a 2010 derivative added expected defect and month information.

### 3.1.1 Completion-year distribution

The PROMISE page reports the following project counts by year:

| Year | Count | Year | Count |
|---:|---:|---:|---:|
| 1971 | 1 | 1980 | 11 |
| 1974 | 1 | 1982 | 13 |
| 1975 | 2 | 1983 | 7 |
| 1976 | 2 | 1984 | 7 |
| 1977 | 10 | 1985 | 6 |
| 1978 | 4 | 1986 | 8 |
| 1979 | 19 | 1987 | 2 |

Total = 93. The PROMISE page describes the cohort as projects from the listed years. Bosu (2015) explicitly interprets these as project completion years and states that project start dates are absent. The raw ARFF comment says “year of development”; preserve this documentation conflict in the audit log. For the EstiCalibre chronology, use the secondary time-aware interpretation (completion year) with a note that the raw field comment is less specific.

## 3.2 NASA93 complete field-level temporal provenance register

**Reading the timing column:** “Unknown” means the available sources reviewed do not establish when the historical value was recorded. A COCOMO variable's intended role in an estimation equation is not sufficient proof of the timestamp of the NASA93 value.

| # | Field | Definition | Planned / actual / derived status | When recorded / timing evidence | Decision for EstiCalibre |
|---:|---|---|---|---|---|
| 1 | `recordnumber` | Unique record identifier. The numbers are non-contiguous because the records shown are a subset of a larger NASA database. | Identifier; not a project measure. | Assigned for database identification; no project measurement date applies. | **Exclude** from predictors. Retain for traceability only. |
| 2 | `projectname` | Coded NASA software-system/project name; values in the ARFF include `de`, `erb`, `gal`, `X`, `hst`, `slp`, `spl`, and `Y`. | Descriptive metadata; not established as a planned project input. | Assignment/recording time not stated. | **Exclude** from the strict primary model. Retain for audit/grouping only; avoid learning project identity. |
| 3 | `cat2` | Application category. The schema lists categories including avionics, application ground, avionics monitoring, batch data processing, communications, data capture, launch processing, mission planning, monitor/control, operating system, real-time data processing, science, simulation, and utility. | Descriptive project classification. | When the category was assigned is not documented. It may be a retrospective classification. | **Unresolved / sensitivity-only** until timing is confirmed. |
| 4 | `forg` | Flight (`f`) or ground (`g`) system indicator. | Descriptive system classification. | Recording/assignment time not stated. | **Unresolved / sensitivity-only**. |
| 5 | `center` | Numeric code for NASA development center; raw schema lists categories 1–6. | Organizational descriptor. | Recording time and code-to-center mapping are not supplied by the raw schema. Bosu describes five development centers, while the code declaration has six category values; check version and codebook. | **Unresolved / sensitivity-only**; preserve as categorical and request the code mapping. |
| 6 | `year` | Raw ARFF comment: “year of development.” PROMISE provides a year-frequency list; Bosu (2015) says the years in the PROMISE version are project completion years. | Completion-year metadata under the time-aware interpretation; not a pre-project feature. | Year only, 1971–1987; no project start date is present. Raw comment and secondary time-aware interpretation differ in wording. | **Use only for completion-year chronological proxy splits. Exclude as predictor.** |
| 7 | `mode` | COCOMO development mode: `organic`, `semidetached`, or `embedded`. COCOMO descriptions characterize organic projects as relatively small teams in familiar environments; embedded projects operate under tightly coupled hardware/software/regulatory/operational constraints; semidetached is intermediate. | Project/model classification. | COCOMO defines the classification, but NASA93 documentation does not state when the value was assigned to each historical project. | **Unresolved / sensitivity-only** until historical assignment timing is documented. |
| 8 | `rely` | Required software reliability effort multiplier. Categories: very low, low, nominal, high, very high, extra high. | COCOMO effort-driver rating; conceptually a required quality characteristic. | NASA93 sources do not state the date on which the rating was assessed or frozen. Model semantics do not prove historical pre-start availability. | **Unresolved / sensitivity-only**. |
| 9 | `data` | Database-size effort multiplier. | COCOMO effort-driver rating. | Assessment date not stated. | **Unresolved / sensitivity-only**. |
| 10 | `cplx` | Product-complexity effort multiplier. | COCOMO effort-driver rating. | Assessment date not stated. | **Unresolved / sensitivity-only**. |
| 11 | `time` | Execution-time constraint effort multiplier. | COCOMO requirement/constraint rating. | Assessment date not stated. | **Unresolved / sensitivity-only**. |
| 12 | `stor` | Main-memory/storage constraint effort multiplier. | COCOMO requirement/constraint rating. | Assessment date not stated. | **Unresolved / sensitivity-only**. |
| 13 | `virt` | Virtual-machine volatility effort multiplier. | COCOMO environment rating. | Assessment date not stated. | **Unresolved / sensitivity-only**. |
| 14 | `turn` | Computer turnaround-time effort multiplier. | COCOMO environment rating. | Assessment date not stated. | **Unresolved / sensitivity-only**. |
| 15 | `acap` | Analyst capability effort multiplier. | Personnel capability rating. | Whether rated at project start, during the project, or retrospectively is not stated. | **Unresolved / sensitivity-only**. |
| 16 | `aexp` | Application/domain experience effort multiplier. | Personnel experience rating. | Reference date for the experience rating is not stated. | **Unresolved / sensitivity-only**. |
| 17 | `pcap` | Programmer capability effort multiplier. | Personnel capability rating. | Rating date and personnel reference point are not stated. | **Unresolved / sensitivity-only**. |
| 18 | `vexp` | Virtual-machine experience effort multiplier. | Personnel/environment experience rating. | Rating date is not stated. | **Unresolved / sensitivity-only**. |
| 19 | `lexp` | Programming-language experience effort multiplier. | Personnel experience rating. | Rating date is not stated. | **Unresolved / sensitivity-only**. |
| 20 | `modp` | Modern programming-practices effort multiplier. | Process-practice rating. | When the practice level was assessed is not stated. | **Unresolved / sensitivity-only**. |
| 21 | `tool` | Use of software tools effort multiplier. | Process/tooling rating. | When tool-use level was assessed is not stated. | **Unresolved / sensitivity-only**. |
| 22 | `sced` | Required development schedule effort multiplier. | Schedule-constraint rating. | Requirement may be established prospectively in COCOMO, but the historical NASA93 field's assessment/freeze date is not documented. | **Unresolved / sensitivity-only**. |
| 23 | `equivphyskloc` | Equivalent physical thousands of lines of source code. Bosu describes the NASA93 size attribute as **estimated** lines of code. | Estimated size measure; not documented as realized LOC. | The estimate date, estimate baseline, estimator, and whether values were updated during execution are not stated. | **Do not include in strict primary ex-ante model until timing is confirmed. Sensitivity-only.** |
| 24 | `act_effort` | Actual development effort in person-months; 1 person-month = 152 person-hours and includes development and management hours. | Actual outcome / target. | Accumulated from work performed; exact accounting-close date not specified. | **Target only. Never use as predictor.** |

### 3.3 NASA93 cost-driver definitions and recording-time interpretation

The 15 multipliers are the standard COCOMO81 inputs. Bosu's thesis defines their semantics and notes that the multipliers were obtained from regression analysis of the original COCOMO81 data. Their intended use in COCOMO does not independently establish the assignment date for the NASA93 historical records.

| NASA93 field | Expanded definition | What the field represents | Timing conclusion |
|---|---|---|---|
| `rely` | Required software reliability | Rating for the reliability requirement of the software | Requirement-like; historical assessment time unknown |
| `data` | Database size | Database-size driver | Historical assessment time unknown |
| `cplx` | Product complexity | Complexity driver | Historical assessment time unknown |
| `time` | Execution-time constraint | Runtime performance constraint | Historical assessment time unknown |
| `stor` | Main-memory constraint | Storage/memory constraint | Historical assessment time unknown |
| `virt` | Virtual-machine volatility | Stability/volatility of the execution environment | Historical assessment time unknown |
| `turn` | Computer turnaround time | Development-environment turnaround constraint | Historical assessment time unknown |
| `acap` | Analyst capability | Analyst capability rating | Snapshot date unknown |
| `aexp` | Application experience | Application/domain experience | Reference date unknown |
| `pcap` | Programmer capability | Programmer capability rating | Snapshot date unknown |
| `vexp` | Virtual-machine experience | Experience with the virtual-machine environment | Reference date unknown |
| `lexp` | Programming-language experience | Experience with the programming language | Reference date unknown |
| `modp` | Modern programming practices | Extent of modern programming practices | Assessment date unknown |
| `tool` | Use of software tools | Availability/use rating for software tools | Assessment date unknown |
| `sced` | Required development schedule | Schedule constraint | Planned in model semantics; historical rating date unknown |

The ARFF encodes these values as categories `vl`, `l`, `n`, `h`, `vh`, `xh`. Do not treat these as equally spaced integers without a justified encoding. If multiplier mapping is used, document the exact COCOMO81 mapping and perform a sensitivity comparison against one-hot encoding.

### 3.4 NASA93 time-aware evaluation: what is and is not justified

**Supported:** A year-ordered experiment in which projects completed in earlier years are used to train a model and projects completed in a later year are used for testing. Bosu (2015) used completion-year grouping and explicitly states no start dates are available.

**Not supported:** A claim that all test projects started after the training cutoff. Without project start dates, a project that completed in a later year may have started before the cutoff. Therefore, name this procedure `completion-year chronological proxy`, not `strict forward-in-time project-start validation`.

**Recommended design:**

1. Preserve the original year field and its source values.
2. Sort/group by completion year; do not use the year as a feature.
3. Use only earlier-completion-year projects in training and later-completion-year projects in test, with a pre-registered minimum training size.
4. Report the number of projects per year and the training/test counts for every split.
5. State the lack of start dates as a threat to temporal validity.

---

# 4. Desharnais — dataset profile and complete field register

## 4.1 Identity and source record

| Item | Record |
|---|---|
| Dataset | Desharnais |
| Original source cited by ARFF | J.-M. Desharnais, 1989, University of Montreal master's thesis, *Analyse statistique de la productivité des projets informatique à partir de la technique des points de fonction* |
| ARFF donor | Martin J. Shepperd |
| Corrections noted in ARFF | Dan Port, with information from Barbara Kitchenham |
| Reference paper | Shepperd & Schofield (1997), “Estimating software project effort using analogies,” IEEE Transactions on Software Engineering, 23(12), 736–743 |
| Public ARFF mirror | [Desharnais ARFF](https://github.com/toniesteves/sw-effort-predictive-analysis/blob/master/Datasets/02.desharnais.arff) |
| Public CSV mirror | [Derek Jones dataset mirror](https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv) |
| Observations / attributes | 81 observations; 12 ARFF attributes |
| Target | `Effort` |
| Target unit | Actual person-hours |
| Date field | `YearEnd` — year the project ended |
| Project period | Bosu describes projects as undertaken between 1983 and 1988; his timeliness table lists 1982–1988, and the released data include a 1982 YearEnd value. Preserve and investigate this discrepancy. |
| Start dates | Not included; Bosu states the dataset contains only project completion year, as with NASA93 |
| Known incomplete projects | 38, 44, 66, 75; the ARFF says these four projects are incomplete and that 77 complete cases are commonly used |

**Format/version warning:** The standard ARFF describes 12 attributes. Some CSV exports add an extra `id` column that is an export/index field; do not treat it as a thirteenth original Desharnais attribute. Use the `Project` field as the dataset's project identifier. Preserve the exact file, version, and hash used.

## 4.2 Desharnais complete field-level temporal provenance register

| # | Field | Definition | Planned / actual / derived status | When recorded / timing evidence | Decision for EstiCalibre |
|---:|---|---|---|---|---|
| 1 | `Project` | Project ID; standard dataset has identifiers 1–81. | Identifier / metadata. | Assigned for dataset traceability; no project measurement date. | **Exclude** from predictors. Retain to trace incomplete projects and source rows. |
| 2 | `TeamExp` | Software team experience, measured in years. | Personnel characteristic; the value may be a measured experience level, but the reference date is unknown. | ARFF defines unit as years. It does not say whether experience is measured at project start, at completion, or at dataset collection. Bosu reports missingness in TeamExp/ManagerExp. | **Unresolved; exclude from strict primary ex-ante model** until the snapshot date is confirmed. Sensitivity-only otherwise. |
| 3 | `ManagerExp` | Project-manager experience, measured in years. | Personnel characteristic; reference point unknown. | Unit is defined, but no measurement date or project-relative reference date is given. | **Unresolved; exclude from strict primary ex-ante model** until the snapshot date is confirmed. |
| 4 | `YearEnd` | Year in which the project ended; categorical/numeric year. The released data include values 82–88, representing 1982–1988. | Actual completion-year metadata. | Known after project completion; the field is available only at year granularity. Bosu states the dataset contains only the completion year and no start date. One thesis narrative gives 1983–1988, while its timeliness table and released data indicate 1982–1988. | **Use only for completion-year chronological proxy evaluation. Exclude as predictor. Preserve the 1982 value and record the discrepancy.** |
| 5 | `Length` | Actual project schedule/duration in months. The ARFF says “Actual project schedule in months” and notes it is a dependent-variable-like outcome alongside actual effort. | Actual post-project measure / separate outcome. | Duration becomes known as the project runs and closes; exact final recording date is not supplied. | **Exclude from ex-ante predictors.** It may be studied as a separate outcome, but not used to estimate effort at project start. |
| 6 | `Effort` | Actual project effort, measured in person-hours. | Actual outcome / target. | Accumulated during execution and known after work is performed; exact accounting-close timestamp is not supplied. | **Target only. Never use as predictor.** |
| 7 | `Transactions` | Count of basic logical transactions in the system; a function-point component. | Functional-size component; planned-versus-realized status unknown. | The data dictionary defines the measure but gives no date, baseline, or statement that it is an estimate at requirements time. | **Unresolved; exclude from strict primary model** until pre-execution measurement is documented. Sensitivity-only otherwise. |
| 8 | `Entities` | Number of entities in the system's data model; a function-point component. | Functional-size component; planned-versus-realized status unknown. | No timestamp or indication whether the count came from an initial model or final system model. | **Unresolved; exclude from strict primary model** until timing is documented. |
| 9 | `PointsNonAdjust` | Unadjusted function-point size. The ARFF defines it as `Transactions + Entities`. | Derived size field. | Derived from fields 7 and 8; therefore cannot be assigned an earlier proven availability time than those components. | **Unresolved.** Do not include until underlying component timing and label version are confirmed. |
| 10 | `Adjustment` | Function-point complexity adjustment factor / Total Processing Complexity (TPC), also called Envergure in related descriptions. It is based on 14 General System Characteristics (GSCs), each rated on a six-point scale in the cited description. | Derived complexity score from ratings. | The 14 source ratings' recording date and whether they were estimated at requirements time or retrospectively are not supplied. | **Unresolved.** Require the dates/reference stage for the GSC ratings before primary inclusion. |
| 11 | `PointsAjust` | Adjusted function-point size. Published definition: `PointsAjust = PointsNonAdjust × (0.65 + 0.01 × Adjustment)`. | Derived size field. | Computed from `PointsNonAdjust` and `Adjustment`; it inherits the timing uncertainty of both. | **Unresolved.** Validate formula and historical labels; exclude from strict primary model until upstream timing is confirmed. |
| 12 | `Language` | Programming language category: 1 = Basic COBOL, 2 = Advanced COBOL, 3 = 4GL. | Technology descriptor; documentation says language used in the project, not explicitly the language planned before execution. | Date of language selection/finalization is not supplied. | **Unresolved; exclude from strict primary model** until it is shown that the field represents the language selected before project execution. Sensitivity-only otherwise. |

## 4.3 Desharnais field-specific data-quality and semantics notes

### A. `YearEnd` is a completion year, not a start year

Bosu's thesis explicitly says `YearEnd` represents project completion date and is not known in advance. The thesis also says Desharnais, like NASA93, contains only the year of project completion. There are no project start dates in the released dataset. Thus `YearEnd` may be used for completion-year time ordering, but not as a predictor in an ex-ante model.

### B. The project-period discrepancy must be retained

The thesis's narrative description says the projects were undertaken between 1983 and 1988. Its timeliness assessment table reports 1982–1988. The public ARFF/CSV mirrors include a record with `YearEnd = 82`, and a dataset viewer reports the range 82–88. Do not silently delete or recode 1982. In the data audit, report both the observed value range and the literature discrepancy, then verify against the original thesis or curator if possible.

### C. Four incomplete cases

The ARFF notes that projects 38, 44, 66, and 75 are incomplete, and says researchers commonly use 77 complete cases. Bosu reports approximately 5% missing values associated with `TeamExp` and `ManagerExp`. Preserve the original 81-case file and produce at least two analysis versions:

- **Version A:** all 81 projects, with missing values handled inside each training fold using a documented imputation procedure;
- **Version B:** 77 complete cases, as a sensitivity analysis.

Do not impute the target `Effort`. Do not impute `YearEnd` without a documented reason. Inspect the exact `-1` codes in the downloaded version and convert only documented missing codes to null.

### D. Function-point label and formula audit

The Desharnais documentation contains a historical naming inconsistency. Bosu notes a swap between `PointsNonAjust` and `PointsAjust`; the ARFF mirror attempts to explain the corrected fields but its formula comment is malformed/ambiguous. An independent field-description source states:

`PointsNonAdjust = Transactions + Entities`

`PointsAjust = PointsNonAdjust × (0.65 + 0.01 × Adjustment)`

For example, in the first released row: Transactions = 253, Entities = 52, so PointsNonAdjust = 305; Adjustment = 34; `305 × (0.65 + 0.34) = 301.95`, which rounds to 302, matching the recorded PointsAjust value. Implement a row-level arithmetic check and do not trust column names alone. Record the exact mirror/version and any failed rows.

### E. Language mapping

Independent dataset descriptions identify the language categories as 1 = Basic COBOL, 2 = Advanced COBOL, 3 = 4GL. Treat `Language` as nominal categorical, not a continuous numeric scale. The code mapping does not establish whether the value was selected before project execution or reflects the final implementation language; timing is still unresolved.

### F. `Length` is not an eligible predictor for the primary scenario

The ARFF describes Length as the actual project schedule in months and explicitly warns that it is dependent-variable-like. It must be excluded from an effort-at-project-start model. It can be retained as a second target in a separate duration-estimation study, or used in a clearly labelled later-stage update scenario only if the prediction time is redefined.

## 4.4 Desharnais time-aware evaluation: what is and is not justified

**Supported:** Order projects by `YearEnd` and test on later completion-year groups, following the time-aware approach described by Bosu (2015).

**Not supported:** Claim that training projects completed before year Y are necessarily all projects that started before the test projects. No start dates are available, so the completion-year split can mix projects whose execution periods overlap.

**Recommended label:** `completion-year chronological proxy`.

Report the number of projects per completion year, train/test groups, and the 1982–1988 range discrepancy. Keep `YearEnd` out of the predictor matrix.

---

# 5. Cross-dataset conclusions for EstiCalibre

| Issue | NASA93 | Desharnais | Implication |
|---|---|---|---|
| Project start dates | Not available | Not available | No strict project-start temporal validation is possible from these files alone |
| Completion-year information | Yes; PROMISE year-frequency table; Bosu interprets it as completion year | Yes; `YearEnd`; Bosu says completion year only | Use completion-year chronological proxy and label it accurately |
| Predictor measurement timestamps | Not field-level documented | Not field-level documented | Do not approve predictor set based solely on feature definitions |
| Size field | `equivphyskloc`; Bosu calls it estimated LOC | Function-point components and derived size | Both require timestamp/baseline evidence |
| Actual effort | `act_effort`, actual person-months | `Effort`, actual person-hours | Target only |
| Post-project duration | Not a separate field in base 24-field register | `Length`, actual months | Exclude Length from ex-ante model |
| Known version/data quality issue | Standard `nasa93.arff` differs from `nasa93-dem`; year label ambiguity | Four incomplete cases; function-point label inconsistency; year range discrepancy | Freeze exact source file and run integrity checks |

## 5.1 Recommended modeling tiers

### Tier 1 — Strict ex-ante model

Only fields for which the project-specific recording time is documented as at/before project start. **At present, no NASA93 or Desharnais predictor is proven to meet this strict rule using the reviewed public documentation.** Do not fill this gap with assumption.

### Tier 2 — Sensitivity model with unresolved historical predictors

Use a clearly labelled retrospective benchmark experiment with selected size and project descriptors, but state that timing is not verified. Results must not be reported as validated early-project estimates. Keep the same test splits across compared algorithms and document all fields included.

### Tier 3 — Completion-year chronological proxy

Use completion-year information for training/test ordering, not as a feature. Describe the absence of start dates and potential overlap between project execution periods. This tier tests temporal drift against project completion cohorts, not strict prospective project-start prediction.

### Separate outcome analysis

For Desharnais, `Length` may be predicted as a separate actual duration outcome, but do not use it as a predictor for effort-at-start. If conducting a later-stage effort update study, define a separate prediction-time boundary such as “after month k” and establish what is known at that checkpoint.

---

# 6. Data acquisition and implementation controls

## 6.1 Freeze the exact files

Recommended source files:

- NASA93: download `nasa93.arff` from [Zenodo 268419](https://zenodo.org/records/268419), not the `nasa93-dem.arff` derivative unless intentionally studying that variant.
- Desharnais: use one ARFF version and preserve its header/comments. A public mirror is [toniesteves/sw-effort-predictive-analysis](https://github.com/toniesteves/sw-effort-predictive-analysis/blob/master/Datasets/02.desharnais.arff). A second mirror is [Derek-Jones/Software-estimation-datasets](https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv).

For each downloaded file, record:

- source URL and access date;
- file name and version/commit;
- SHA-256 hash;
- row count and attribute count;
- raw schema/header;
- any transformation performed;
- license and attribution conditions.

## 6.2 Mandatory validation checks

### NASA93

1. Verify 93 observations and 24 attributes for the intended standard file.
2. Verify `act_effort` is the target and that its unit is person-months.
3. Verify the 15 cost-driver columns and their category values.
4. Verify `equivphyskloc` and whether any alternative NASA93 derivative has been substituted.
5. Compare raw `year` values with the PROMISE year-frequency table; document the raw “year of development” comment versus the completion-year interpretation in Bosu.
6. Verify `recordnumber` uniqueness and non-contiguity; never encode it as a numeric predictor.
7. Check missingness and invalid category codes even though the ARFF header says no missing attributes.

### Desharnais

1. Verify 81 rows and 12 original attributes; identify any extra CSV index column separately.
2. Identify projects 38, 44, 66, and 75 and inspect the documented `-1` missing codes.
3. Verify 77 complete-case subset count without deleting the original file.
4. Validate `YearEnd` observed values, specifically the 1982 record and 1983–1988 narrative discrepancy.
5. Verify `PointsNonAdjust = Transactions + Entities` row by row.
6. Verify the adjusted-point calculation using `PointsAjust = PointsNonAdjust × (0.65 + 0.01 × Adjustment)` and report failed rows.
7. Verify language codes as categorical values 1/2/3; do not treat them as ordinal numeric quantities.
8. Confirm `Length` is excluded from effort-at-start predictor features.

## 6.3 Reproducibility rule

Never overwrite the raw files. Store raw, audited, and model-ready data separately. All imputation, scaling, encoding, feature selection, and transformations must be fitted within the training partition/fold only. The temporal provenance register must be version-controlled alongside the modeling code.

---

# 7. Author/curator clarification register

Send targeted questions rather than a generic request for “the date.” Ask about the individual field, the measurement reference point, and whether a value is estimated or final.

## 7.1 NASA93 questions

1. Was `equivphyskloc` an initial size estimate prepared before project execution, a later revised estimate, or a realized physical LOC count? If estimated, what date or lifecycle checkpoint was used?
2. At what stage were the 15 COCOMO effort multipliers (`rely` through `sced`) assigned: project proposal, requirements baseline, project kickoff, mid-project review, or retrospective reconstruction?
3. Were personnel capability/experience ratings based on staff known at project start or the team that ultimately delivered the project?
4. Does the `year` field mean project completion year for every released record? Why does the raw ARFF comment say “year of development”?
5. What is the mapping from numeric `center` codes to the NASA centers, and why does the ARFF schema declare six codes while the thesis describes five development centers?
6. Are project category, flight/ground classification, and mode based on prospective plans or final system classifications?
7. Are original start dates, measurement dates, or project-level data-collection forms archived?

## 7.2 Desharnais questions

1. Were `Transactions`, `Entities`, and function-point counts produced during requirements analysis, after design, or after project completion?
2. Were `TeamExp` and `ManagerExp` measured at project start, at a later point, or at data collection? What does the years count refer to?
3. Was `Language` the language selected before project start or the final language actually used?
4. At what stage were the 14 General System Characteristics rated and `Adjustment`/`PointsAjust` calculated?
5. Can the project start dates or exact completion dates (not just `YearEnd`) be recovered from the original source records?
6. Why do the thesis narrative and timeliness table differ on whether the first project year is 1982 or 1983? Is project 79's `YearEnd = 82` valid?
7. Can the donor/curator confirm the corrected mapping of `PointsNonAdjust`, `Adjustment`, and `PointsAjust` for the specific ARFF/CSV release?

## 7.3 Contact path

- NASA93: PROMISE identifies the original collector as Jairus Hihn (JPL/NASA) and the donation as Tim Menzies. Begin with the PROMISE curator/contact route and the current JPL/NASA institutional contact route; historical phone/email details on old dataset pages may no longer be current.
- Desharnais: The ARFF identifies donor Martin Shepperd and corrections by Dan Port, with information from Barbara Kitchenham. Begin with the current repository/curator contact and, if possible, the original thesis author/institutional archive.

Do not assume an unanswered email means that a timing claim is true. Record `NO RESPONSE` and retain `UNKNOWN` in the register.

---

# 8. Recommended manuscript wording

The following text can be adapted for the paper's Data and Threats to Validity sections:

> NASA93 and Desharnais provide project completion-year information but do not provide project start dates in the public versions examined. For NASA93, the PROMISE metadata lists project counts by year, and prior time-aware analysis interprets these years as completion years. For Desharnais, the `YearEnd` attribute explicitly denotes the year the project ended. Accordingly, we use completion year only to construct completion-year-ordered evaluation partitions; it is not used as a predictor. These partitions are temporal proxies rather than strict project-start chronological validation because project start dates are unavailable and project execution periods may overlap the year-based cutoff. In addition, the public data dictionaries do not establish the recording time of all predictor fields. We therefore distinguish the intended role of a variable in an estimation model from evidence that its historical value was available at the defined prediction time. Variables with unresolved measurement timing are not described as verified ex-ante predictors.

---

# 9. Sources and references

1. **NASA93 Zenodo record.** Tim Menzies (creator). *nasa93*. Zenodo, 8 February 2008, version 1. DOI: [10.5281/zenodo.268419](https://doi.org/10.5281/zenodo.268419). Includes standard `nasa93.arff` and separate `nasa93-dem.arff`; record notes 93 instances and 24 attributes.
2. **PROMISE NASA93 page.** [tera-PROMISE: nasa93](https://openscience.us/repo/effort/cocomo/nasa93.html). Contains project-year counts, collector attribution, donation/change log, and description of the data.
3. **NASA93 ARFF schema mirror.** [timm/ourmine — nasa93.arff](https://github.com/timm/ourmine/blob/master/our/arffs/effest/nasa93.arff). Contains exact 24 field names, category declarations, and comments on `year`, `equivphyskloc`, and `act_effort`.
4. **Bosu, M. F. (2015).** *Data Quality in Empirical Software Engineering: An Investigation of Time-Aware Models in Software Effort Estimation.* PhD thesis, University of Otago. Particularly relevant: dataset timeliness assessment; NASA93 data description and completion-year interpretation; COCOMO81 effort-multiplier definitions; Desharnais field and completion-year discussion; missingness and label inconsistency observations. The thesis is the key secondary source for the time-aware interpretation and the absence of start dates.
5. **Desharnais dataset ARFF.** [toniesteves/sw-effort-predictive-analysis — 02.desharnais.arff](https://github.com/toniesteves/sw-effort-predictive-analysis/blob/master/Datasets/02.desharnais.arff). Provides 12-field schema, donor/correction history, four incomplete project IDs, field definitions, missing-code note, and sample rows.
6. **Desharnais CSV mirror.** [Derek-Jones/Software-estimation-datasets — Desharnais.csv](https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv). Useful for comparing an export; it includes an extra `id` column that should be treated as an export/index field, not an original ARFF attribute.
7. **Desharnais field-definition cross-check.** [2025 dataset description](https://journals.wnu.edu.sd/index.php/wnjsr/article/download/21/18#page=10). Describes `PointsNonAdjust` as Transactions + Entities, Envergure/Adjustment as the sum of 14 General System Characteristics, the adjusted-points formula, and language codes 1/2/3.
8. **Bosu time-aware thesis excerpts:** NASA93 93 projects, 1971–1987; no start dates; completion years available; size described as estimated LOC; Desharnais 81 projects from ten Canadian organizations, 12 attributes, 77 commonly used complete cases, and only completion year available. These findings are attributed to Bosu (2015), not inferred from prediction performance.

---

## Appendix A — machine-readable companion registers

Companion CSV files are provided with one row per original dataset field:

- `docs/data_dictionaries/archive/EstiCalibre_NASA93_Complete_Field_Temporal_Provenance.csv` (superseded snapshot) — 24 field records.
- `docs/data_dictionaries/archive/EstiCalibre_Desharnais_Complete_Field_Temporal_Provenance.csv` (superseded snapshot) — 12 field records.

Each record includes dataset, field order, field name, definition, field type, planned/actual/derived status, recording-time evidence, primary-model decision, and source evidence.

## Appendix B — final gate before primary model inclusion

A field can be marked `PRIMARY_APPROVED` only when the audit has all of the following:

- A source that defines the field;
- A source that states whether it is planned/estimated or actual/realized;
- A measurement date, baseline date, or lifecycle checkpoint;
- Evidence that the value was available at or before T0;
- Confirmation that it is not derived from the target or post-outcome information;
- A documented version/field-name mapping for the exact raw file used.

If one of these is missing, the field remains `UNKNOWN` and is excluded from the strict primary ex-ante predictor set.
