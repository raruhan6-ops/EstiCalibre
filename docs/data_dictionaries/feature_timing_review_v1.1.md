# EstiCalibre — Four-Core-Dataset Feature Timing Review

**Version:** 1.1 — completed source-evidence review  
**Review date:** 2026-12-04  
**Prediction moment:** immediately before project execution begins  
**Scope:** China, NASA93, COCOMO81, Desharnais  
**Decision:** 0 strict ex-ante predictors approved across the four datasets.

## Repository reconciliation note (2026-12-04)

The supplied v1.1 review describes the file inventory available to its author and says NASA93 was not uploaded. The current EstiCalibre workspace does contain `data/raw/nasa93.arff` (93 rows, 24 attributes; SHA-256 `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5`), recorded in `source_register.csv`. The China, COCOMO81, and Desharnais hashes in the review match current local snapshots. The timing decisions below are retained as a four-core-dataset review; this correction does not approve any feature or resolve licensing.

## 1. Executive decision

The field-by-field review is complete for the public source evidence and the uploaded source files available at review time. **No predictor is approved for the strict ex-ante primary feature set.** This does not mean the variables could never be known before execution. It means the reviewed sources do not establish that the *specific stored values* in these historical files were available at the prediction moment.

The audit separates: (a) a field’s conceptual role in an estimation model; (b) its documented definition; (c) evidence that the row-level stored value existed before execution; and (d) dates usable only for ordering completed projects. Only evidence for (c) can support primary ex-ante inclusion.

### Outcome summary

| Dataset | Fields reviewed | Primary-approved | Sensitivity-only | Retrospective-only | Unresolved | Excluded | Target-only |
|---|---:|---:|---:|---:|---:|---:|---:|
| China | 19 | 0 | 9 | 0 | 2 | 7 | 1 |
| NASA93 | 24 | 0 | 1 | 1 | 19 | 2 | 1 |
| COCOMO81 | 19 | 0 | 1 | 0 | 16 | 1 | 1 |
| Desharnais | 13 | 0 | 5 | 2 | 3 | 2 | 1 |
| **Total** | **75** | **0** | **16** | **3** | **40** | **12** | **4** |

The register contains every field in the four-core-dataset schemas reviewed, including the mirror/export `id` column in the 13-column Desharnais CSV. NASA93 was reviewed against its 24-attribute public schema. Its raw file is now present locally and has a recorded checksum; that local snapshot should be used for any later row-level audit.

## 2. Decision rule and evidence grading

The user-supplied Feature Timing Review Worksheet defines the prediction moment as before execution and requires evidence about when the stored value was recorded; a definition alone is insufficient. See the worksheet’s decision rule and field evidence checklist.

- **Primary supported:** source/collection evidence shows that the stored value, or a value of the same kind, existed before execution. None passes.
- **Sensitivity only:** the feature is plausibly informative, but its specific stored value’s measurement phase is unknown or may be retrospective. It may be examined only in a clearly labelled sensitivity/retrospective benchmark, not claimed as strict ex-ante.
- **Retrospective only:** source evidence explicitly identifies completion year, actual duration, or another post-project value. Never use as a predictor for the stated prediction moment; a completion year may be used for chronological ordering where the mapping is valid.
- **Unresolved:** the source leaves the planned/actual status, meaning, or recording time undecided. Keep out of confirmatory primary features.
- **Exclude:** identifier, constant variable, derived/effort-coupled variable, or other invalid predictor.
- **Target only:** actual effort outcome.

For traceability, the CSV adds `source_evidence_class` and `strict_exante_approval_basis` to the original field register. “Model-input semantics” are not temporal proof.

## 3. Local raw-file audit and fingerprints

| Dataset | Local raw file | Observed rows × fields | SHA-256 |
|---|---|---:|---|
| China | `china.arff` | 499 × 19 | `ae9df9c52c5bc5ba03b9732ecc159093f0c500ffa0f3d8260ddd7350f0a22c58` |
| COCOMO81 | `COCOMO-81.csv` | 63 × 19 | `f7deb2ceffcb5f6631899e2439cbde5a0b25e22852f29c9bbe22d2f22435ab78` |
| Desharnais | `Desharnais.csv` | 81 × 13 (CSV includes extra `id`; standard ARFF has 12) | `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64` |
| NASA93 | `data/raw/nasa93.arff` | 93 ? 24 | `bcc97ecc9ab3f0f05da692075288d682478866bf8a7bb2b779b6b8de617d41d5` |

These fingerprints identify the files actually inspected and should be retained in the project manifest. They are not a substitute for a publisher/curator source version or a licence review.

## 4. Dataset-by-dataset field review

### 4.1 China — `china.arff` (499 rows × 19 attributes)

**Provenance evidence.** Bosu (2015, §4.2, p.55) reports 499 projects and 19 attributes, but says the dataset has no usable background: prior papers provided no collection information, and PROMISE curator Tim Menzies confirmed he had received the file in April 2010 without further details. This is direct evidence that the public provenance trail does not establish measurement timing. The 2026 availability-audited reanalysis describes AFP and five component counts as planning-time functional-size variables for its *estimand*, but explicitly says row-level timestamps are unavailable. It places Added/Changed/Deleted in an uncertain-provenance sensitivity, excludes Resource/Duration because planning-time status cannot be verified, and empirically identifies the effort-derived leakage fields. Under EstiCalibre’s stricter field-timing rule, that 2026 assumption does not convert the six size fields into verified primary predictors.

| Field | Supported definition / role | Temporal evidence | Decision |
|---|---|---|---|
| `ID` | Sequential project/record identifier (1–499). | No measurement time; identifies a row only. | **EXCLUDE — identifier** |
| `AFP` | Adjusted function-point measure used as a project-size measure. | The dataset documentation identifies it as a function-point size measure but gives no row-level measurement phase or date. Bosu reports that the China dataset has no background/provenance information; PROMISE curator had no further details. | **SENSITIVITY ONLY — timing unknown** |
| `Input` | Function points attributed to input functions. | Public descriptions identify the function-point component but do not say whether the stored count came from requirements/planning or from the delivered system; no per-row timestamp is supplied. | **SENSITIVITY ONLY — timing unknown** |
| `Output` | Function points attributed to external outputs. | Public descriptions identify the function-point component but do not say whether the stored count came from requirements/planning or from the delivered system; no per-row timestamp is supplied. | **SENSITIVITY ONLY — timing unknown** |
| `Enquiry` | Function points attributed to external enquiries. | Public descriptions identify the function-point component but do not say whether the stored count came from requirements/planning or from the delivered system; no per-row timestamp is supplied. | **SENSITIVITY ONLY — timing unknown** |
| `File` | Function points attributed to internal logical files. | Public descriptions identify the function-point component but do not say whether the stored count came from requirements/planning or from the delivered system; no per-row timestamp is supplied. | **SENSITIVITY ONLY — timing unknown** |
| `Interface` | Function points attributed to external interfaces. | Public descriptions identify the function-point component but do not say whether the stored count came from requirements/planning or from the delivered system; no per-row timestamp is supplied. | **SENSITIVITY ONLY — timing unknown** |
| `Added` | Function-point measure associated with functions added. | The 2026 China reanalysis places Added/Changed/Deleted in an uncertain-provenance sensitivity because collection time is undocumented. No source establishes that these counts were forecasts available before execution. | **SENSITIVITY ONLY — timing unresolved** |
| `Changed` | Function-point measure associated with modified functions. | The 2026 China reanalysis places Added/Changed/Deleted in an uncertain-provenance sensitivity because collection time is undocumented. No source establishes that these counts were forecasts available before execution. | **SENSITIVITY ONLY — timing unresolved** |
| `Deleted` | Function-point measure associated with deleted functions. | The 2026 China reanalysis places Added/Changed/Deleted in an uncertain-provenance sensitivity because collection time is undocumented. No source establishes that these counts were forecasts available before execution. | **SENSITIVITY ONLY — timing unresolved** |
| `PDR_AFP` | Productivity delivery rate associated with adjusted function points. | The field is defined as a productivity delivery rate. The uploaded rows show it tracks Effort divided by AFP to rounding in nearly all records. No independent pre-project measurement is documented. | **EXCLUDE — outcome-derived leakage risk** |
| `PDR_UFP` | Productivity delivery rate associated with unadjusted function points. | Defined as a productivity delivery rate; uploaded values track Effort divided by the unadjusted function-point components to rounding in nearly all records. No independent estimate-time evidence. | **EXCLUDE — outcome-derived leakage risk** |
| `NPDR_AFP` | Normalized productivity delivery rate associated with adjusted function points. | Bosu identifies N_effort as a transformation of Effort. Uploaded values track N_effort/AFP to rounding. No independent pre-project timestamp. | **EXCLUDE — outcome-derived leakage risk** |
| `NPDU_UFP` | Normalized productivity delivery rate associated with unadjusted function points. | Bosu identifies N_effort as a transformation of Effort. Uploaded values track N_effort divided by unadjusted function-point components to rounding. | **EXCLUDE — outcome-derived leakage risk** |
| `Resource` | Team/resource type code; the uploaded file has codes 1–4. | A secondary description calls this “team type,” but the code mapping and time of assignment are not documented in the sources reviewed. | **UNRESOLVED — codebook and timing** |
| `Dev.Type` | Development-type field; all 499 uploaded observations are coded 0. | The uploaded file has one unique value (0) for all 499 rows; published data summary also reports the only value as 0. | **EXCLUDE — constant in selected version** |
| `Duration` | Total elapsed time / time spent overall on project completion. | The field is described as duration, but the public dataset descriptions do not establish whether the stored value is a planning estimate or realized elapsed duration. A 2026 reanalysis also excludes it because planned-versus-realized status cannot be verified. | **UNRESOLVED — planned-versus-actual timing unknown** |
| `N_effort` | Normalized effort measure. | Bosu explicitly identifies N_effort as a transformation of Effort. | **EXCLUDE — derived target** |
| `Effort` | Summary work report / actual development effort in person-hours. | The dataset is an effort-estimation benchmark; Effort is the outcome attribute. | **TARGET ONLY** |

**Uploaded-file checks.** The file contains 499 rows and 19 attributes. `Dev.Type` is constant at 0 in all rows; `Resource` has codes 1–4 but the codebook and assignment time are not established. The uploaded records support the expected outcome-coupling of productivity-rate fields; the 2026 reanalysis reports `PDR_AFP ≈ Effort/AFP`, `PDR_UFP ≈ Effort/UFP`, and normalized-rate relations with `N_effort` to the expected rounding tolerance. `N_effort` is described by Bosu as a transformation of Effort. These fields are excluded to prevent target leakage.

**China decision.** AFP/Input/Output/Enquiry/File/Interface are sensitivity-only under an early-functional-size assumption; Added/Changed/Deleted are sensitivity-only because their collection time is undocumented; Resource and Duration remain unresolved; effort-derived fields, IDs, and the constant Dev.Type are excluded; Effort is target only. **No strict ex-ante predictor is approved.**

### 4.2 NASA93 — 93 projects / 24 documented fields

**Provenance evidence.** The NASA93 PROMISE record identifies 93 projects, their year values, NASA collection context, and Jairus Hihn as collector. Bosu (2015, §5.2, pp.90–92) states that the years in the PROMISE version are project completion years and that project start dates are absent. A separate NASA dataset description labels the year field “YEAR finished”; the raw ARFF comment’s wording “year of development” is therefore less precise than the completion-year evidence. Bosu documents the 15 COCOMO-I effort multipliers and their meanings. For size, Bosu describes NASA93’s size as measured in “(estimated) lines of code,” but neither that description nor the field comment specifies the estimate date or phase. The 15 driver labels and ratings are documented, but row-specific assignment timestamps are not.

| Field | Supported definition / role | Temporal evidence | Decision |
|---|---|---|---|
| `recordnumber` | Unique record identifier; source comment says identifiers are not contiguous because records are a subset of a larger NASA database. | No time information. | **EXCLUDE — identifier** |
| `projectname` | Abbreviated project code/name (e.g. de, erb, gal, hst, slp, spl, X, Y). | No field-specific assignment time. | **EXCLUDE — identifier/label** |
| `cat2` | Application category/type (14 application-type labels are represented). | ARFF defines the value as category of application; no source dates when this classification was assigned. | **UNRESOLVED — candidate descriptor** |
| `forg` | Flight or ground system indicator. | ARFF defines flight/ground; no field-level recording date or phase is given. | **UNRESOLVED — candidate descriptor** |
| `center` | NASA development-center code (1–6). | ARFF defines this as the NASA center; no project-start timestamp for assignment is supplied. | **UNRESOLVED — candidate descriptor** |
| `year` | Year field; ARFF comment calls it “year of development”; Bosu reports that the PROMISE version values correspond to project completion years (citing Lum et al., 2006). | Bosu (2015, §5.2) states the years in the PROMISE NASA93 version are project completion years and that project start dates are absent. A separate NASA data description labels the corresponding field “YEAR finished.” The NASA93 ARFF comment uses the less precise phrase “year of development”; record this as a label discrepancy, not as evidence of a start-year predictor. | **RETROSPECTIVE ONLY — completion-year chronology** |
| `mode` | COCOMO development mode: embedded, organic, or semi-detached. | Mode is a standard COCOMO project classification, but the NASA93 documentation does not date when each historical mode label was assigned. | **UNRESOLVED — candidate COCOMO input** |
| `rely` | Required software reliability. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `data` | Database size. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `cplx` | Product complexity. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `time` | Execution-time constraint. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `stor` | Main-memory/storage constraint. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `virt` | Virtual-machine volatility. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `turn` | Computer turnaround time. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `acap` | Analyst capability. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `aexp` | Application experience. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `pcap` | Programmer capability. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `vexp` | Virtual-machine experience. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `lexp` | Programming-language experience. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `modp` | Use of modern programming practices. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `tool` | Use of software tools. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `sced` | Required development schedule. | Bosu documents these as the 15 mandatory COCOMO effort multipliers and defines their meanings/rating ranges. It does not establish when the stored NASA93 rating for each historical project was assigned. | **UNRESOLVED — COCOMO input semantics only** |
| `equivphyskloc` | Equivalent physical thousands of lines of source code (KLOC). | Bosu (2015, §5.2) describes NASA93 size as measured in “(estimated) lines of code.” The NASA93 ARFF field comment identifies equivalent physical KLOC but does not provide a row-level estimate date or project phase. The available sources therefore support an estimated-size interpretation but do not establish that each stored value existed before execution. | **SENSITIVITY ONLY — estimated-size description, timestamp unresolved** |
| `act_effort` | Actual development effort, measured in person-months; one person-month is documented as 152 person-hours including development and management hours. | Explicitly an actual-effort outcome. | **TARGET ONLY** |

**NASA93 decision.** IDs are excluded. `year` is retrospective completion chronology only, not a predictor; no start dates are documented. `equivphyskloc` has some support as an estimated-size measure, but the estimation stage is unknown, so it remains sensitivity-only. `cat2`, `forg`, `center`, `mode`, and all 15 multiplier fields remain unresolved at the row-level timing standard. `act_effort` is target only. **No strict ex-ante predictor is approved.**

### 4.3 COCOMO81 — uploaded `COCOMO-81.csv` (63 rows × 19 columns)

**Provenance evidence.** Bosu (2015, §4.2, p.55) describes the 63-record, 19-attribute calibration data and says the 15 cost drivers are determined based on the characteristics of the proposed application. This supports their intended model-input semantics, but does not establish when the historical values in the uploaded CSV were assigned. The same source states that the LOC size attribute is “measured (or is estimated),” and the CSV has no per-row flag or date to distinguish the two. Minku and Yao (2017, §5.2) report sorting COCOMO81 records by completion year obtained from Boehm’s book; that suggests possible date enrichment, but it requires an auditable project-level crosswalk and does not make a completion year a predictor.

| Field | Supported definition / role | Temporal evidence | Decision |
|---|---|---|---|
| `num` | Project/record number. | No temporal content in the uploaded CSV. The original Boehm book is reported to contain timing information, but this CSV has no date field and no validated row-to-date crosswalk has been attached. | **EXCLUDE — identifier** |
| `dev_mode` | COCOMO development mode: organic, semidetached, or embedded. | Bosu defines the three modes and the COCOMO equation’s mode-specific parameters, but the PROMISE/CSV source does not establish when these historical classifications were assigned. | **UNRESOLVED — candidate COCOMO input** |
| `rely` | Required software reliability multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `data` | Database size multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `cplx` | Product complexity multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `time` | Execution-time constraint multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `stor` | Main-memory constraint multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `virt` | Virtual-machine volatility multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `turn` | Computer turnaround-time multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `acap` | Analyst capability multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `aexp` | Application experience multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `pcap` | Programmer capability multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `vexp` | Virtual-machine experience multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `lexp` | Programming-language experience multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `modp` | Modern programming practices multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `tool` | Software tools usage multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `sced` | Required development schedule multiplier. | Bosu states that the 15 cost drivers are determined from characteristics of the proposed application and defines their multiplier meanings. That supports their role in COCOMO estimation, but the sources reviewed do not establish that the particular stored values in this 63-row calibration CSV were recorded before execution. | **UNRESOLVED — intended model input, stored timing unknown** |
| `loc` | Software size measured or estimated in lines of code / KLOC (dataset literature sometimes describes it as KDSI/LOC depending on version). | Bosu (2015, §4.2) explicitly says the COCOMO81 size attribute is “measured (or is estimated)” in LOC. The 63-row CSV has a single loc column and no per-row provenance flag or date to distinguish estimates from realized counts. | **SENSITIVITY ONLY — measured/estimated status unresolved** |
| `actual` | Actual software development effort, measured in person-months. | Dataset documentation identifies the target as actual effort. | **TARGET ONLY** |

**COCOMO81 decision.** The 15 COCOMO cost-driver meanings and development modes are documented as model inputs, but the stored row-specific rating/classification time is not. `loc` is measured-or-estimated with no per-row distinction, so it remains sensitivity-only. `num` is an identifier; `actual` is target only. Minku and Yao’s completion-year enrichment should be reproduced only from an explicitly documented crosswalk, never inferred from row order. **No strict ex-ante predictor is approved.**

### 4.4 Desharnais — uploaded `Desharnais.csv` (81 rows × 13 columns)

**Provenance evidence.** The standard ARFF schema contains 12 fields; the uploaded CSV adds a leading `id` export/index field. The ARFF comments define `YearEnd`, `Length`, `Effort`, the function-point components and their formulae, and the categorical Language field. Bosu (2015, §5.2, pp.109–110) states that Desharnais, like NASA93, contains only project completion year. The ARFF explicitly calls `Length` actual project schedule in months and notes that it is a dependent variable like actual effort. For the other candidate inputs, the sources define what is counted or categorized but do not state when the stored project values were recorded.

| Field | Supported definition / role | Temporal evidence | Decision |
|---|---|---|---|
| `id` | Extra leading row/index field in the uploaded CSV; not part of the 12-attribute ARFF schema. | Appears to be an export/index field, not a source project measure. | **EXCLUDE — export index** |
| `Project` | Project number / project identifier. | No project-stage measurement meaning. | **EXCLUDE — identifier** |
| `TeamExp` | Development-team experience in years. | Source defines experience in years, but does not say whether it was recorded at project estimation, project start, or later. | **UNRESOLVED — possible ex-ante descriptor** |
| `ManagerExp` | Project-manager experience in years. | Source defines project-manager experience in years but gives no date/phase at which the value was recorded. | **UNRESOLVED — possible ex-ante descriptor** |
| `YearEnd` | Year in which the project ended / completion year. | Bosu explicitly says Desharnais, like NASA93, contains only the year of project completion. Dataset values run 82–88; some summary sources say projects 1983–1988, so the earliest 1982-coded value should be preserved and the discrepancy documented. | **RETROSPECTIVE ONLY — chronology, not predictor** |
| `Length` | Actual project schedule/duration in months. | The ARFF field comment explicitly calls this “Actual project schedule in months” and notes it is a dependent variable like actual effort. | **RETROSPECTIVE ONLY — exclude from ex-ante predictors** |
| `Effort` | Actual project development effort in person-hours. | The ARFF explicitly identifies it as actual effort in person-hours. | **TARGET ONLY** |
| `Transactions` | Number of logical transactions processed / function-point transaction count. | Source defines the transaction count but does not state whether it was estimated from requirements or counted from the completed system. | **SENSITIVITY ONLY — timing unknown** |
| `Entities` | Number of entities in the system data model / function-point entity count. | Source defines the count but does not identify whether it was taken from a pre-execution data model or final implementation. | **SENSITIVITY ONLY — timing unknown** |
| `PointsNonAdjust` | Unadjusted function points; ARFF says this equals Transactions + Entities. | The ARFF documents the arithmetic relationship. That relation establishes derivation, not whether the component counts were known before execution. Uploaded CSV satisfies Transactions + Entities = PointsNonAdjust for all 81 rows. | **SENSITIVITY ONLY — timing unknown** |
| `Adjustment` | Function-point complexity adjustment factor (total processing complexity). | Source defines the factor but does not date when it was assessed. | **SENSITIVITY ONLY — timing unknown** |
| `PointsAjust` | Adjusted function points; ARFF gives formula PointsNonAdjust × (0.65 + 0.01 × Adjustment). | The ARFF documents the adjustment formula, but does not establish whether underlying inputs were pre-project estimates or post-completion counts. | **SENSITIVITY ONLY — timing unknown** |
| `Language` | Programming language used for the project (coded 1–3 in ARFF). | Source says programming language / language used, but does not establish whether the field records a planned selection or actual implemented language, nor when it was entered. | **UNRESOLVED — possible pre-project descriptor** |

**Uploaded-file checks.** The file has 81 rows and 13 columns because of the mirror-added `id`; the canonical ARFF has 12 fields. `TeamExp` has two `-1` values and `ManagerExp` three; four rows have at least one of these missing sentinels. `PointsNonAdjust = Transactions + Entities` holds for all 81 uploaded rows. The ARFF comment for `PointsAjust` appears internally inconsistent: it says the adjustment factor is `0.65 + 0.01 × PointsNonAdjust`, but the uploaded data align within 0.51 for 80/81 rows with `PointsNonAdjust × (0.65 + 0.01 × Adjustment)`; Project 66 differs by 1.62. Preserve the raw values and flag this discrepancy; do not silently recompute the field. These checks concern data consistency, not predictor timing.

**Desharnais decision.** `YearEnd` is retrospective completion chronology; `Length` is actual schedule and retrospective; `Effort` is target. `Transactions`, `Entities`, `PointsNonAdjust`, `Adjustment`, and `PointsAjust` are sensitivity-only because their measurement phase is not stated. `TeamExp`, `ManagerExp`, and `Language` remain unresolved because their value/snapshot timing or planned-versus-actual status is not documented. **No strict ex-ante predictor is approved.**

## 5. Cross-dataset conclusion: supported inputs versus non-primary fields

### What is supported

The sources support the *definitions and roles* of many fields: function-point size components in China and Desharnais; COCOMO ratings, project modes, and size in NASA93/COCOMO81; experience and language descriptors in Desharnais. They also support several retrospective roles: NASA93 and Desharnais completion-year fields; Desharnais actual Length; actual effort targets; China productivity ratios and `N_effort` are outcome-coupled. These are supported field facts, not approvals for strict pre-execution use.

### What is not supported

No field in any of the four files has a source-backed row-level measurement date or collection statement showing that the stored value was available before execution. The strongest near-candidates are: (i) China’s six functional-size fields, which a 2026 reanalysis treats as an early-planning feature set but acknowledges have no row-level timestamps; (ii) NASA93 `equivphyskloc`, which a source describes as estimated LOC but does not date; and (iii) COCOMO81 cost drivers, which are model-input concepts based on proposed-application characteristics but lack row-specific assignment timing. These remain non-primary.

### Final decision matrix

| Dataset | Most promising candidates | Why not primary? | Retrospective fields |
|---|---|---|---|
| China | AFP, Input, Output, Enquiry, File, Interface | 2026 reanalysis acknowledges record-level timestamps unavailable; early-planning role is an assumption, not row-level provenance. | Duration unresolved; Effort target; outcome-derived rates excluded. |
| NASA93 | COCOMO drivers; `equivphyskloc` | Driver assignment dates absent; size is described as estimated but estimate phase is unknown. | `year` = completion-year chronology; `act_effort` target. |
| COCOMO81 | 15 drivers, `dev_mode`, `loc` | Driver timing not shown; LOC may be measured or estimated with no row-level flag. | `actual` target; completion-year mapping possible only with verified crosswalk. |
| Desharnais | TeamExp, ManagerExp, Language, function-point fields | Snapshot/measurement times not given. | `YearEnd` completion year; `Length` actual schedule; `Effort` target. |

## 6. Chronology review (separate from feature timing)

- **China:** no project start/completion date field or usable date evidence was identified in the reviewed file/source trail; no chronology split is approved.
- **NASA93:** completion year is documented; start dates are absent. A completion-year split can support retrospective future-year testing but is not a start-date split and does not validate predictor snapshots.
- **COCOMO81:** uploaded CSV has no date field. Minku and Yao (2017, §5.2) report sorting PROMISE COCOMO81 observations by completion year from Boehm’s book. A date-enriched version may be constructed only after recording a reproducible project-identifier-to-book-record crosswalk. Do not map by row order alone.
- **Desharnais:** `YearEnd` is completion year. Bosu says the dataset has only the year of completion. The uploaded file includes codes 82–88; other summaries describe projects as 1983–1988. Preserve the raw values and record the 1982/1983 discrepancy rather than silently shifting values.

Completion-year chronology can support “train on projects completed earlier, test on projects completed later” as a retrospective benchmark protocol. It does not establish that every feature of the test project was measured at project start.

## 7. Required protocol and implementation changes

1. Keep the strict ex-ante primary feature lists empty for all four datasets until a field-specific source proves project-start availability.
2. Label the China six-size group as sensitivity-only under an explicitly stated early-planning assumption; cite the 2026 paper’s caveat that row-level timestamps are unavailable.
3. Keep China Added/Changed/Deleted sensitivity-only; keep Resource and Duration unresolved; exclude effort-derived productivity rates, N_effort, ID, and constant Dev.Type.
4. Keep NASA93 COCOMO ratings and project descriptors unresolved; keep `equivphyskloc` sensitivity-only pending a dated measurement source; use `year` only for completion-year chronology.
5. Keep COCOMO81 `dev_mode` and 15 drivers unresolved; keep `loc` sensitivity-only because the source says measured or estimated without a row-level distinction. Investigate the Boehm completion-year crosswalk independently.
6. Keep Desharnais TeamExp, ManagerExp, and Language unresolved; function-point components/aggregates sensitivity-only; YearEnd and Length retrospective; Effort target.
7. If retrospective experiments are conducted, define their estimand honestly as benchmark prediction from stored historical attributes under explicit availability assumptions. Do not label results as validated pre-execution performance.
8. Keep licensing review separate from timing review. This document makes no licence determination.
9. No confirmatory strict ex-ante modelling is authorized by this review. If the research team chooses a retrospective benchmark analysis, pre-register that as a separate scenario before test-result inspection.

## 8. Sources and evidence locations

### China
- Zenodo dataset record: https://zenodo.org/records/268446
- Uploaded/source ARFF mirror: https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/china.arff
- Bosu (2015), §4.2, p.55 (499 rows; absent provenance; curator had no background information): https://ourarchive.otago.ac.nz/esploro/outputs/doctoral/Data-Quality-in-Empirical-Software-Engineering/9926479903701891
- Hariyanto et al. (2026), “Availability-audited Evaluation of Scale-aware Software Effort Estimation: A Fold-isolated Reanalysis,” DOI https://doi.org/10.22266/ijies2026.1031.70, especially §3.1 and Tables 1–2: distinguishes plausible early-planning functional-size features from unavailable row-level timestamps; documents uncertain change counts and effort-derived leakage.

### NASA93
- Zenodo record: https://zenodo.org/records/268419
- PROMISE dataset page (collector and year listing): https://openscience.us/repo/effort/cocomo/nasa93.html
- NASA93 ARFF field comments: https://github.com/timm/ourmine/blob/master/our/arffs/effest/nasa93.arff
- Bosu (2015), §5.2, pp.90–92: completion years; no start dates; COCOMO attribute/size/effort descriptions.
- Sarcia, Basili & Cantone (2008), NASA dataset description, Table 4; labels the year field “YEAR finished”: https://www.cs.umd.edu/~basili/publications/technical/T141.pdf

### COCOMO81
- PROMISE COCOMO81 page: https://openscience.us/repo/effort/cocomo/coc81.html
- Uploaded CSV source mirror: https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/COCOMO-81.csv
- Bosu (2015), §4.2, p.55; §5.2, pp.90–92: 63 records, 15 drivers based on proposed-application characteristics; LOC measured or estimated.
- Minku & Yao (2017), §5.2: reports COCOMO81 observations sorted by completion year from Boehm’s book: https://doi.org/10.1007/s10515-016-0209-7

### Desharnais
- Public ARFF comments and schema: https://github.com/yy2111/Software-Effort-Estimation/blob/master/Datasets/02.desharnais.arff
- Alternative ARFF mirror: https://github.com/toniesteves/sw-effort-predictive-analysis/blob/master/Datasets/02.desharnais.arff
- Uploaded CSV mirror: `Desharnais.csv` (13 columns, includes mirror-added `id`).
- Bosu (2015), §4.2, p.56; §5.2, pp.109–110: 81 records, 12 attributes, four missing records, completion-year chronology.

### User-supplied governing worksheet
- `feature_timing_review.md`, especially “Decision rule” and “Evidence to collect for each field.” This review follows the worksheet’s requirement not to infer temporal availability from a variable definition or model performance.

## 9. Freeze decision

**Feature timing review completed for the public source evidence reviewed: 75 field records across four datasets. Strict ex-ante predictors approved: 0.** The result is not an empirical claim that the datasets have no potentially early information; it is a provenance conclusion that the sources do not demonstrate the necessary project-start availability of the stored values. Confirmatory strict ex-ante runs remain blocked. Retrospective benchmark experiments may proceed only if separately specified, licensed, and described without ex-ante claims.

**Review register:** `feature_timing_register_v1.1.csv` (source copy preserved under `references/`).

**Consolidated ledger:** `../../EstiCalibre_Complete_Field_Level_Temporal_Provenance_Register_v1.1.csv` includes this four-dataset timing review plus the separate Kitchenham records. Kitchenham is outside this review scope and remains on hold.
