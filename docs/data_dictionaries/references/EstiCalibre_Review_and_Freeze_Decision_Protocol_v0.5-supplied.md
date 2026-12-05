# EstiCalibre — Review and Freeze Decision

**Status:** Approved  
**Protocol:** v0.5  
**Date:** December 5, 2026

## Executive decision

**Recommendation: approve the revised 11-panel retrospective study and retain the three-dataset scope.**

The decisions are recorded in the following project files:

- `EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md`
- `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`
- `EstiCalibre_Protocol_v0.5_Decision_Log.md`

The original 15-panel proposal has been reduced by excluding the three COCOMO81 panels and DES-S2.

## 1. Retrospective feature plan: approved

The approved plan contains 11 panels across China, NASA93, and Desharnais.

| Dataset | Primary confirmatory panel | Approved secondary / sensitivity panels |
|---|---|---|
| **China** | **CHN-R1:** `AFP` | **CHN-R2:** five component fields; **CHN-S1a:** `AFP` plus `Added`, `Changed`, and `Deleted`; **CHN-S1b:** component fields plus those three scope fields |
| **NASA93** | **NASA-R1:** `mode`, 15 COCOMO ratings, and `equivphyskloc` | **NASA-S1:** adds `cat2`, `forg`, and `center`; **NASA-S2:** removes `equivphyskloc` |
| **Desharnais** | **DES-R1:** `PointsNonAdjust`, `Adjustment`, and `Language` | **DES-R2:** `Transactions`, `Entities`, `Adjustment`, and `Language`; **DES-S1-CC:** experience extension on 77 complete cases; **DES-S1-IMP:** same extension on all 81 rows with fold-contained imputation |

The feature representations are sensible: aggregate and component size measures are alternatives, not simultaneous predictors. The China scope-change fields and NASA93 recorded attributes remain retrospective features; their inclusion does not establish that they were available at project start.

Supporting files:

- `EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md`
- `EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv`

**Strict ex-ante predictors approved: zero.** Every result must be described as retrospective benchmark prediction from stored historical attributes, not as project-start forecasting or operational estimation.

## 2. COCOMO81: explicitly excluded

The recommendation is to exclude COCOMO81 from v0.5 rather than claim that its rights and source-version questions have been settled.

The available evidence is meaningful but incomplete:

- The 2007 research paper strengthens the argument that the COCOMO81 source was regarded as public-domain data. It is not, however, a formal rights declaration for the exact DASE/local 63-project table. 【turn549337view0】
- Zenodo record 268424 lists CC BY 4.0 for `coc81-dem.arff`. That is a distinct deposit, so its licence cannot automatically be applied to the selected DASE/local variant. 【turn969310view0】
- PROMISE's change log confirms that Project 32's `DATA` and `CPLX` values were corrected in December 2009, but does not give the corrected values. 【turn602034view0】

The local project's Project 32 values remain independently cross-checked, not directly verified against Boehm (1981), page 496. Both gates therefore remain open outside the approved study.

**Decision:** exclude `COC-R1`, `COC-S1`, and `COC-S2`. No COCOMO81 fitting, metrics, or COCOMO81-derived study claims are permitted under v0.5. Re-entry requires a new protocol amendment and appropriate rights and source-version evidence.

Supporting file: `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`.

## 3. Desharnais `PointsAjust`: DES-S2 excluded

The diagnostic does not justify repairing or silently reconstructing this field.

The candidate calculation is:

\[
\operatorname{round}\left(\text{PointsNonAdjust}\times(0.65+0.01\times\text{Adjustment})\right)
\]

It reproduces 80 of the 81 stored values. Project 66 is the exception: `PointsNonAdjust = 334`, `Adjustment = 28`, and the formula gives 310.62, which rounds to 311, while the stored `PointsAjust` value is 309. The source's formula comment also appears to confuse field labels. 【turn330021view3】

The cause of the Project 66 discrepancy is not established. Preserve the raw value; do not remove the project or replace the field with a reconstructed value.

**Decision:** `DES-S2` remains excluded. `DES-R1`, `DES-R2`, `DES-S1-CC`, and `DES-S1-IMP` do not use `PointsAjust`, so the issue does not block those panels.

Supporting file: `EstiCalibre_Desharnais_PointsAjust_Diagnostic_v0.1.md`.

## 4. Desharnais thesis citation: primary record still unlocated

The exact thesis title and an individual UQAM catalogue record were searched for, but no original title page or primary UQAM catalogue entry was located that conclusively establishes the year.

The evidence remains mixed:

- The 1996 IEEE paper's reference list cites December 1988. 【turn274403search3】
- Derek Jones's dataset README also gives December 1988. 【turn274403search2】
- The DASE ARFF header and a 2024 systematic review use 1989. 【turn274403search0】

UQAM's library guidance explains that Archipel's retrospective thesis coverage starts in 2006 and directs researchers to older printed thesis records and catalogue resources. This provides a credible route for further verification, but it is not itself a record for this thesis. 【turn591081view0】 【turn549337view2】

**Bibliographic decision:** retain **1988 as the preferred working year**, explicitly noting that the DASE ARFF header gives 1989 and primary UQAM verification remains pending.

This is a bibliography caveat, not a dataset or model-execution gate. It should not delay the study freeze.

Supporting file: `EstiCalibre_Desharnais_Thesis_Year_Note_v0.3.md`.

## 5. Protocol freeze and execution scope

**Frozen protocol:** v0.5 — China, NASA93, and Desharnais only.

| Item | Frozen decision |
|---|---|
| Approved datasets | China, NASA93, Desharnais |
| Primary panels | `CHN-R1`, `NASA-R1`, `DES-R1` |
| Secondary panels | `CHN-R2`, `CHN-S1a`, `CHN-S1b`, `NASA-S1`, `NASA-S2`, `DES-R2`, `DES-S1-CC`, `DES-S1-IMP` |
| COCOMO81 | Excluded |
| DES-S2 | Excluded |
| Strict ex-ante predictors | 0 approved |
| Kitchenham | On hold |
| ISBSG | Deferred |

The frozen protocol authorizes model fitting, conformal calibration, confirmatory metrics, and reproducibility review for the approved datasets and panels. Each dataset must be analysed independently, preserving its native target unit.

Run manifests must record:

- Source checksums
- Panel IDs
- Row IDs
- Split seeds
- Preprocessing details
- Package versions

Supporting files:

- `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`
- `EstiCalibre_Protocol_v0.5_Decision_Log.md`

### Execution status

The freeze is recorded, but the saved implementation status says that no models have yet been fitted and no confirmatory metrics have yet been calculated.

**The next phase is the preregistered model runs under v0.5.** Keep the test results unopened until fitting, tuning, and calibration are complete. Kitchenham remains on hold, and ISBSG remains outside the study scope.

Supporting file: `implementation_status_EstiCalibre_v0.5.md`.

---

## Final approval statement

EstiCalibre Protocol v0.5 is approved for the 11-panel retrospective study using China, NASA93, and Desharnais. COCOMO81 and DES-S2 are excluded; strict ex-ante predictors remain unapproved. The Desharnais thesis year is provisionally cited as 1988 with the 1989 source-header discrepancy disclosed. Execution may proceed for the approved panels, with datasets analysed independently and test results kept unopened until fitting, tuning, and calibration are complete.
