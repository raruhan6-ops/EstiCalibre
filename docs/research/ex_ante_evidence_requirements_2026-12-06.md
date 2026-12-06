# Evidence Needed for a Strict Ex-Ante Effort Estimation Study

**Workstream:** separate from frozen EstiCalibre Protocol v0.5  
**Prediction moment:** immediately before project execution begins  
**Status:** historical evidence search closed with negative finding; no predictor meets the approval rule  
**Prepared:** 2026-12-06

## Executive decision

The immediate task is to determine whether dated, project-linked records can establish that candidate predictor values were known before execution. The current feature-timing review approves **zero strict ex-ante predictors** across China, NASA93, COCOMO81, and Desharnais. Definitions, estimation-model conventions, retrospective predictive accuracy, and project completion years do not prove when the values in these benchmark rows were captured.

Do not start a strict ex-ante model run on the current historical files. The existing field-level review, subsequent source review, and user's conclusion that no evidence can be found support closing the historical evidence search with a negative finding: no row-level pre-execution snapshots or authoritative collection records have been identified for the reviewed files. This does not prove that private or unsearched archives contain no such records; it means they are not available as support for the current paper claim. Frozen v0.5 remains unchanged.

## 1. Claim that the evidence must support

The intended claim is:

> At a defined point immediately before project execution, the model can use only information that was available by that point to estimate the project's eventual total development effort and provide an uncertainty interval.

This statement contains several claims that need evidence:

1. **Decision time:** the prediction moment is defined operationally, not just described as “early.”
2. **Feature identity:** each field has a stable, documented meaning for the dataset version used.
3. **Value availability:** the specific value for a project existed by the prediction moment.
4. **Snapshot integrity:** a later observed or revised value has not replaced the value that was known then.
5. **Outcome timing:** the target is the eventual effort incurred after that prediction moment, not a budget or estimate mislabeled as actual effort.
6. **Evaluation validity:** test projects are evaluated without using their later outcomes or post-start information in training, tuning, preprocessing, calibration, or feature selection.

The evidence threshold is value timing, not merely feature-definition timing. A document saying that KLOC, function points, team experience, or COCOMO cost drivers are useful inputs does not show when the particular stored value was recorded.

## 2. Acceptable evidence

### Strong evidence for a field/project

Examples that can support approval, if tied to the actual study records:

- A dated estimate, proposal, or planning worksheet for the project containing the predictor value.
- A dated requirements or functional-size baseline with a value matching the dataset field, together with a documented mapping to the benchmark row.
- A dated staffing or project plan showing the team/manager experience or other personnel state as known at the prediction moment.
- A version-controlled project record or immutable archive showing the field value and timestamp before execution.
- An authoritative data-custodian statement that specifies the collection procedure and confirms it applies to the exact dataset version and all relevant records. General recollection without record linkage is weaker and should be graded accordingly.

### Supporting but insufficient evidence on its own

- Dataset schema, codebook, or feature definition.
- A paper's description of a field as an estimate or as a model input.
- The original model's intended use (for example, COCOMO's estimation purpose).
- A paper that reuses the same benchmark and labels a set “planning-time” or “early.”
- Project completion year or other chronology metadata.
- A plausible assumption that an organization would normally know the value before starting.
- A correlation or formula showing that a field is informative, or derived from other fields.

These may establish meaning or motivate a hypothesis; they do not establish that the row-level stored value was available when required.

## 3. Evidence record required for every candidate

Keep `docs/data_dictionaries/feature_timing_register_v1.1.csv` as the canonical field inventory. For each candidate field and dataset version, attach or record:

| Required item | What to record |
|---|---|
| Dataset identity | Dataset name, exact filename/variant, source/version, row count, schema, and SHA-256. |
| Field identity | Exact stored field name, definition, units/coding, and any transformations or derived-field formula. |
| Estimand | The precise prediction moment and outcome being estimated. |
| Source identity | Author/organization, document title, version/date, stable URL or archive identifier, page/section/table, and access date. |
| Evidence kind | Definition; collection method; planned-versus-actual status; project-level timestamp; exact value match; chronology only; or custodian statement. Multiple kinds may apply. |
| Record linkage | Project key and a reproducible explanation of how the historical project/field value is matched to the dated source record. Protect confidential identifiers. |
| Timing result | Date of value capture and whether it precedes the frozen prediction moment. Record timezone/precision where relevant. |
| Value match | Exact match, documented transformation, or mismatch between archived snapshot and benchmark value. Do not silently reconcile mismatches. |
| Limits | What the source proves and what it cannot prove, including coverage of projects/fields and missing records. |
| Decision | Approve, sensitivity-only, retrospective-only, unresolved, or exclude; reviewer, review date, and rationale. |

Do not overwrite the earlier review's decisions without an appended, dated evidence record. Any approval applies only to the stated field, exact dataset/version, record coverage, and prediction moment.

## 4. Dataset-specific evidence still needed

### 4.1 NASA93

**Existing boundary:** the timing review and Bosu's thesis describe project completion years but say NASA93 does not provide project start dates. The thesis discusses time-ordered modeling from previously completed projects; that is a different use from proving same-project project-start predictor availability. The effort multipliers and KLOC field are documented structurally, but their recorded assignment dates are not established.

**Required evidence search:**

1. Retrieve and inspect the Lum et al. (2006) source cited for the PROMISE completion-year interpretation. Record whether it provides only completion-year values or includes contemporaneous predictor/estimate records.
2. Trace the NASA93 dataset's source and curation chain to original NASA/JPL collection documentation, codebooks, project estimates, or archived COCOMO worksheets.
3. For each potentially usable field (including `equivphyskloc`, COCOMO ratings, mode, and other descriptors), determine whether the stored value was recorded before execution, during execution, or after completion.
4. Separate project start, estimate date, each predictor snapshot date, and completion date. Do not substitute one date for another.
5. Record the number and fraction of the 93 rows with linked timing evidence. If evidence covers only a subset, define that subset before looking at outcomes and assess whether the selection process biases the sample.

**Current decision:** no project-start predictor approval. Completion year remains retrospective chronology metadata unless new authoritative evidence changes its documented meaning.

### 4.2 Desharnais

**Existing boundary:** the benchmark has historical project fields and a year-end variable, but published descriptions do not establish when stored predictor values were captured. The local timing review reports a discrepancy between a `YearEnd` value coded 1982 and a thesis summary describing the projects as 1983–1988; the original value must be preserved pending authoritative reconciliation.

**Required evidence search:**

1. Trace the original Desharnais thesis/publication and collection protocol for the ten organizations. Identify any preserved estimation forms, project data dictionary, or archived records.
2. Determine whether `TeamExp` and `ManagerExp` refer to experience at prediction time, project start, or later in the project. Seek dated personnel/project records, not only a definition in years.
3. Establish whether `Language` is the planned language at estimation time or the language ultimately used.
4. Find dated requirements/function-point baselines and determine whether `Transactions`, `Entities`, `PointsNonAdjust`, `Adjustment`, and `PointsAjust` match the pre-execution snapshot or completed-system counts.
5. Reconcile the `YearEnd` discrepancy against the exact local file and an authoritative source. Preserve raw values and document any justified mapping; do not recode by assumption.
6. Check the row-level missing experience sentinels and decide how the evidence subset relates to the 77 complete cases and 81 total records. Missingness handling is not a substitute for timing evidence.

**Current decision:** no project-start predictor approval. Experience, language, and size fields remain unresolved or sensitivity-only under the existing register until their value timing and semantics are documented.

### 4.3 China

**Existing boundary:** Bosu's thesis reports that the dataset's original background/provenance information is sparse and that the PROMISE curator had no additional details beyond receipt of the dataset. The 2026 availability-audited reanalysis uses AFP and five function-point components for an early-functional-size estimand, while explicitly acknowledging that row-level timestamps are unavailable. Its operationalization is useful methodological context but does not timestamp the historical records.

**Required evidence search:**

1. Trace the original donor and PROMISE curator records for the 499-project file, including archived emails, deposit forms, source spreadsheets, collection protocol, or contemporaneous project documents.
2. Determine whether the exact `AFP`, `Input`, `Output`, `Enquiry`, `File`, and `Interface` values match dated requirements/planning baselines for individual projects.
3. Keep `Added`, `Changed`, and `Deleted` separate; seek evidence about their measurement phase instead of assuming they are planning estimates.
4. Keep `Resource`, `Duration`, effort-derived productivity fields, `N_effort`, and outcome-coupled fields governed by the existing exclusions and review. Do not reintroduce them based on predictive performance.
5. If a custodian inquiry is useful, prepare a concise draft identifying exact file hash, fields, and requested evidence; do not send it without explicit authorization.
6. If no source records or row-level timestamp metadata can be located, close with a documented negative finding for this exact file/version.

**Current decision:** AFP and component counts remain sensitivity-only, not strict ex-ante approved. Do not adopt another paper's “strict six” or “early” label as proof of historical measurement timing.

### 4.4 COCOMO81

COCOMO81 remains excluded from frozen v0.5 behind separate data-rights and source-version gates. Do not spend effort on predictor timing until those gates are separately resolved and a new study explicitly reopens the dataset. If reopened, investigate the origin and assignment time of each LOC and cost-driver value for the exact records. COCOMO's model purpose and definitions alone are insufficient.

### 4.5 Kitchenham and ISBSG

Kitchenham remains on hold and ISBSG remains deferred under current project decisions. Do not reopen them as a shortcut to an ex-ante dataset. Any later consideration needs its own authorization, rights/access review, exact dataset-version check, and project-level feature-timing evidence.

## 5. Evidence search procedure and stop rules

For each candidate source, follow this order:

1. Search original papers, theses, data repositories, and cited source documentation.
2. Record exact source version and the relevant page, section, table, or archive object.
3. Classify the claim as definition, collection process, planned/actual status, record-level value timestamp, value match, or chronology only.
4. Map the evidence to the exact local dataset version and relevant project rows.
5. Record contradictions and missing coverage without resolving them by majority vote among papers that may reuse the same data export.
6. Update the evidence log and append to the canonical register only with a dated reviewer decision.
7. Stop searching a source path when it only repeats benchmark schema or model use and provides no timing/collection evidence. Note the negative finding and move to a genuinely independent source trail.

Do not contact data custodians, organizations, or authors on the user's behalf unless specifically authorized. Drafting a message for review is permissible; sending it is a separate action.

## 6. Stop/go decision

### Go: strict ex-ante study may be designed

Proceed to a new protocol only if at least one defensible dataset/panel has:

- a precise prediction moment and target definition;
- evidence that each primary predictor's stored value existed before that moment;
- auditable project/field mapping and sufficient record coverage;
- a principled way to handle records without the required evidence;
- no target leakage or post-moment predictors; and
- rights/access clearance for research use and the planned distribution.

Then date and lock a new protocol, feature list, splits, tuning, interval calibration, outcomes, comparisons, and multiplicity plan before analysis of held-out results. Use new run IDs and a separate results series.

### No-go: strict ex-ante benchmark claim remains unsupported

If the source trail cannot link stored values to pre-execution snapshots, close the search with a negative finding. Keep zero approvals. Choose explicitly between:

1. **Time-aware retrospective forecasting:** train only on projects completed before a cutoff and estimate later projects. State what information about the target project is assumed available and do not call it verified project-start prediction.
2. **Prospective collection:** collect timestamped feature snapshots at the chosen estimation moment and link them to eventual effort outcomes. Define access, privacy, consent, retention, and missing-data procedures before collection.
3. **Retrospective uncertainty paper:** use v0.5 results with accurate retrospective framing and no operational pre-project claim.

## 7. New study design evidence after timing is established

Timing evidence is a prerequisite, not the whole paper. After a valid panel is established, the new study still needs:

- a dated protocol and literature review establishing the research gap;
- baselines and model comparisons justified by the question;
- training-only preprocessing and tuning;
- separate calibration and test data for prediction intervals;
- evaluation of empirical coverage and interval width, by relevant groups only where sample sizes support it;
- uncertainty/limitations that reflect small samples, distribution shift, temporal drift, and any repeated-split dependence;
- complete run manifests, CV results, warning records, split indices, predictions, intervals, and metrics; and
- a distribution and rights plan for datasets and derived artifacts.

Do not claim that nominal split-conformal coverage guarantees conditional coverage for every project or holds under arbitrary distribution shift.

## 8. Immediate work queue after the negative finding

| Order | Task | Evidence artifact | Exit condition |
|---:|---|---|---|
| 1 | Close the historical-source search for current China, NASA93, and Desharnais files unless a specific new archival lead appears. | Negative finding in `ex_ante_feature_timing_evidence_log.md`. | Zero strict ex-ante approvals; no unsupported feature promotion. |
| 2 | Choose between a separately protocolled time-aware retrospective analysis and prospective dated data collection. | User-approved direction and a distinct study brief. | Estimand, data needs, and schedule are explicit; no conflation with project-start evidence. |
| 3 | If prospective collection is selected, draft a collection protocol and data governance plan. | Timestamped feature-snapshot form, outcome linkage plan, privacy/access/retention decisions. | Data collection begins only after approvals and operational access are in place. |
| 4 | If retrospective chronology is selected, evaluate dates and design feasibility before any analysis. | Source-validated date audit and proposed cutoff/split design. | Clearly named retrospective forecasting/update estimand; protocol locked before model runs. |
| 5 | Keep COCOMO81, Kitchenham, and ISBSG gated as above. | Gate status in the workstream log. | No out-of-scope licensing, contact, or dataset action. |

## 9. Relationship to existing project records

- Baseline field inventory and previous decisions: `docs/data_dictionaries/feature_timing_register_v1.1.csv`.
- Existing review: `docs/data_dictionaries/feature_timing_review_v1.1.md`.
- Separate source findings to date: `docs/research/ex_ante_feature_timing_evidence_log.md`.
- Roadmap review supplied 2026-12-06: `EstiCalibre_ExAnte_Feature_Timing_Review_and_Roadmap_2026-12-06.md` (user-provided download; retain original unchanged).
- Frozen research boundary: `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`.

## References

1. Bosu, S. (2015). *Data Quality in Empirical Software Engineering: An Investigation of Time-Aware Models in Software Effort Estimation*. University of Otago doctoral thesis. [Stable repository record](https://ourarchive.otago.ac.nz/esploro/outputs/doctoral/Data-Quality-in-Empirical-Software-Engineering/9926479903701891). Relevant discussion includes China provenance (§4.2, pp. 55–56), NASA93 timing (§5.2, pp. 90–92), and Desharnais timing (dataset discussion around p. 109).
2. Hariyanto, Noersasongko, Marjuni, and Rijati (2026). “Availability-audited Evaluation of Scale-aware Software Effort Estimation: A Fold-isolated Reanalysis.” *International Journal of Intelligent Engineering & Systems*, 19(10), DOI [10.22266/ijies2026.1031.70](https://doi.org/10.22266/ijies2026.1031.70). The supplied roadmap identifies §3.1 and Tables 1–2 as relevant to its early-planning estimand and acknowledgement that row-level timestamps are unavailable; verify the paper directly before relying on it in a manuscript.
3. NASA93 PROMISE dataset record: [NASA93](https://openscience.us/repo/effort/cocomo/nasa93.html).
4. Bosu, MacDonell, and Whigham (2020). “Time-Aware Models for Software Effort Estimation.” [arXiv record](https://arxiv.org/abs/2012.01596).

---

**Boundary:** This document records a negative historical evidence finding and specifies follow-up options. It does not approve predictors, amend protocol v0.5, authorize external contact, or authorize new model runs.
