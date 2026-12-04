# EstiCalibre — Feature-Timing Review Sign-off

**Review date:** 2026-12-04  
**Status:** Documentary review complete for the currently available source evidence.  
**Coverage:** Four core datasets; 75 field-level entries.  
**Strict ex-ante predictors approved:** 0.

## 1. Final status

The review has inspected the available dataset headers, codebooks, cited studies, provenance notes, and temporal descriptions. No source establishes a row-level recording time or confirms that the stored candidate predictor values were available before project execution. The review is therefore complete as a documentary audit, but many fields appropriately remain unresolved or sensitivity-only. It does not prove that the datasets contain no information that could have been available early; it means the current sources do not establish that fact.

| Dataset | Fields reviewed | Sensitivity only | Unresolved | Excluded | Retrospective only | Target only | Strict ex-ante approved |
|---|---:|---:|---:|---:|---:|---:|---:|
| China | 19 | 9 | 2 | 7 | 0 | 1 | 0 |
| NASA93 | 24 | 1 | 19 | 2 | 1 | 1 | 0 |
| COCOMO81 | 19 | 1 | 16 | 1 | 0 | 1 | 0 |
| Desharnais | 13 | 5 | 3 | 2 | 2 | 1 | 0 |
| **Total** | **75** | **16** | **40** | **12** | **3** | **4** | **0** |

## 2. Decisions to carry into protocol v0.5

- **China:** `AFP`, `Input`, `Output`, `Enquiry`, `File`, and `Interface` remain sensitivity-only because timestamps are absent; `Added`, `Changed`, and `Deleted` remain sensitivity-only because planned/actual status is unclear. Target-derived productivity fields and identifiers are excluded; `Resource` remains unresolved; `Duration` is not approved as a strict ex-ante feature.
- **NASA93:** COCOMO cost-driver ratings and project descriptors remain unresolved for historical recording time. `equivphyskloc` remains sensitivity-only until estimate-time versus realized size is established. `year` is a completion-year chronology field, not a predictor. `act_effort` is target only.
- **COCOMO81:** `dev_mode` and stored cost-driver ratings remain unresolved for row-level timing. `loc` remains sensitivity-only because the source describes it as measured or estimated without a per-record flag. `num` is an identifier and `actual` is target only.
- **Desharnais:** `TeamExp`, `ManagerExp`, and `Language` remain unresolved; the five function-point fields remain sensitivity-only. `YearEnd` is completion-year chronology only; `Length` is actual duration; `Effort` is target only. `Project` and local duplicate `id` are excluded.

## 3. Permitted interpretation

The existing planned model families may be studied as **retrospective benchmark predictions from stored historical attributes**, once each dataset's rights/source gates pass and a fixed feature-inclusion plan is frozen. Such results must not be described as strict project-start or ex-ante prediction. No feature importance result or model accuracy result may be used to retrofit a timing approval.

Strict ex-ante analysis remains unexecutable on the current evidence. If new timestamped sources or original estimate sheets become available, update the relevant fields individually, preserve the prior decision, cite the new evidence, and issue a new version before model runs.

## 4. Related source metadata note

The timing register records a separate Desharnais bibliography discrepancy: the pinned DASE ARFF cites the thesis as 1989, while an earlier Derek Jones source description used in the audit gives 1988. This does not change the field-timing classifications, but the primary thesis catalogue/title page should be checked before the manuscript bibliography is frozen.

## 5. Source register

The complete 75-row field register is `EstiCalibre_Four_Dataset_Feature_Timing_Register_v1.1.csv`; the detailed source-by-source narrative is `EstiCalibre_Four_Dataset_Feature_Timing_Review_v1.1.md`. This sign-off is an executive status summary and does not replace those field-level records.

**Execution note:** This review did not fit models or calculate predictive metrics. It signs off the documentary classification only; it does not approve a strict ex-ante predictor set.
