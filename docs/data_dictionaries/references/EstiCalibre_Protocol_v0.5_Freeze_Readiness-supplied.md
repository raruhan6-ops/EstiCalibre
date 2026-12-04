# EstiCalibre — Protocol v0.5 Freeze Readiness

**Assessment date:** 2026-12-04  
**Decision:** **NOT READY TO FREEZE v0.5**  
**Working protocol:** `EstiCalibre_Analysis_Protocol_v0.4.3-draft.md`  
**Execution status:** No models fitted; no confirmatory metrics calculated.

## 1. Gate matrix

| Gate | Current evidence/state | Status for v0.5 |
|---|---|---|
| China source identity | Local `china.arff` byte-identical to DASE `chinaOriginal.arff`; 499 × 19 | **PASS** |
| China reuse basis | DASE study CC0 statement includes China; Zenodo 268446 also states CC BY 4.0 | **PASS** for selected source, preserve attribution |
| NASA93 source identity | DASE `nasa93.arff`, 93 × 24; MD5 matches Zenodo record 268419's `nasa93.arff` | **PASS** |
| NASA93 reuse basis | Zenodo record 268419 Rights metadata lists CC BY 4.0 | **PASS** for exact `nasa93.arff`, attribute Tim Menzies / DOI |
| Desharnais source identity | 81 × 12 DASE table matches local CSV after dropping duplicate `id`; five `-1` sentinels / 77 complete | **PASS** |
| Desharnais reuse basis | DASE root CC0 and cited study's explicit dataset set includes Desharnais | **PASS** for exact DASE source, retain upstream-rights caveat |
| COCOMO81 source identity | DASE `coc81_1_1.arff` first numeric block matches local 63 × 19 CSV | **PASS** for identity only |
| COCOMO81 rights | DASE root CC0; study's four-data set does not include COCOMO81; Zenodo 268424 CC BY 4.0 applies to distinct `coc81-dem.arff`, not compared | **BLOCKED** |
| COCOMO81 project-32 source validation | DATA=1.08 / CPLX=0.85 independently cross-checked against Kelly (1993) transcription; Boehm 1981 p.496 not directly inspected | **BLOCKED / PROVISIONAL** for confirmatory use |
| Feature-timing review | 75 fields audited; 0 strict ex-ante fields approved | **PASS as documented decision**; strict ex-ante execution is not currently supported |
| Desharnais feature roles | TeamExp/ManagerExp/Language unresolved; FP fields sensitivity-only; YearEnd/Length retrospective | **PASS as explicit restrictions** |
| Kitchenham | Separate article reviewed, dataset reuse still unverified | **HOLD — excluded** |
| ISBSG | Not acquired; separate permissions/access required | **DEFERRED — excluded** |

## 2. Feature-timing sign-off

The documentary review covers China (19 fields), NASA93 (24), COCOMO81 (19), and Desharnais (13), total 75:

- Sensitivity only: 16
- Unresolved: 40
- Excluded: 12
- Retrospective only: 3
- Target only: 4
- Approved strict ex-ante primary predictors: **0**

This is a complete evidence-based classification, not an assertion that early information does not exist. A v0.5 protocol can specify retrospective benchmark experiments, but it cannot claim a validated project-start predictor set without new time-stamped evidence.

## 3. Desharnais reconciliation

The selected raw count is 81, not 80. The README's 80 figure conflicts with the actual DASE/local data file. The 81-row source contains five `-1` missing sentinels in `TeamExp` (projects 38, 44) and `ManagerExp` (38, 66, 75), so the four incomplete projects leave 77 complete cases. The raw file remains immutable; derived analysis copies recode sentinels and perform imputation only inside fitting folds.

The Function Point `PointsAjust` comment/formula anomaly is documented; Project 66 differs from the candidate adjustment relationship. Keep source values unchanged; no formula correction is permitted without a documented source correction.

## 4. COCOMO81 rights resolution path

The strongest additional evidence is Zenodo record 268424:
- Creator: Tim Menzies.
- Rights: CC BY 4.0.
- Listed file: `coc81-dem.arff`, MD5 `646444cc9cf5072f50c946a6869df546`.
- Change history: Menzies donation (2006), project-32 correction (2009), and JPL defect/month additions (2010).

The Zenodo record is a source-specific CC BY declaration for the deposited file. It is not yet evidence that the exact DASE/local COCOMO81 variant is that file's same core data or that all upstream Boehm / Srinivasan-Fisher rights are cleared. The DASE root CC0 cannot exceed the affirmer's own rights. The user's required hold remains justified.

**Next clearance actions:** obtain `coc81-dem.arff` for a byte/row comparison, then seek written confirmation from Tim Menzies or the DASE maintainers that the licence covers the 63-project COCOMO81 base data used in DASE `coc81_1_1.arff` and the selected local CSV. Do not train or report COCOMO81 results before this is resolved.

## 5. Additional bibliographic follow-up

The DASE Desharnais ARFF cites the original thesis as 1989, while an earlier source description gives 1988. This discrepancy should be checked against the University of Montreal thesis catalogue or the thesis title page before the manuscript bibliography is finalized. It is a bibliographic follow-up and does not change the observed 81-row count or the field-timing classifications.

## 6. Exact requirements before v0.5

1. Clear COCOMO81 rights for the exact core data or remove COCOMO81 from the confirmatory scope in an explicitly approved scope change.
2. Resolve the COCOMO81 primary-source project-32 question (Boehm 1981 p.496 or authenticated facsimile), or formally lock the current variant as provisional and exclude project 32 / label the dataset non-confirmatory under a pre-registered alternative.
3. Freeze a field-role matrix for every retrospective experiment, specifying exact columns, coding, excluded fields, transformations, and missing-value handling.
4. Preserve China/NASA93/Desharnais attribution and exact raw hashes; ensure the DASE archive and extracted NASA93 file remain archived.
5. Keep Kitchenham separate and blocked; do not add ISBSG without a separate access/licence review.
6. Approve the full protocol v0.5 before any confirmatory model/test metrics are examined.

## 7. Current execution boundary

- No training or exploratory modelling has been performed under this update.
- No confirmatory metrics, test predictions, prediction intervals, or model rankings have been calculated.
- The next work is rights/provenance clearance and final retrospective feature-role specification—not fitting models yet. A reduced-scope v0.5 covering only the three cleared datasets (China, NASA93, and Desharnais) is possible only after an explicit scope amendment; it is not presumed by this readiness review.
