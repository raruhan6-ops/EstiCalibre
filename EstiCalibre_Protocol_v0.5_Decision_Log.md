# EstiCalibre Protocol v0.5 Decision Log

**Decision date:** 2026-12-05  
**Decision status:** Approved (recorded in the user-supplied `EstiCalibre_Review_and_Freeze_Decision_Protocol_v0.5.md`)  
**Frozen protocol:** `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`

## Scope and approvals

- Freeze v0.5 for retrospective analyses of China, NASA93, and Desharnais.
- Approve 11 panels: CHN-R1, CHN-R2, CHN-S1a, CHN-S1b, NASA-R1, NASA-S1, NASA-S2, DES-R1, DES-R2, DES-S1-CC, and DES-S1-IMP.
- Primary confirmatory panels: CHN-R1, NASA-R1, DES-R1. The remaining eight are approved secondary/sensitivity panels.
- Approve zero strict ex-ante predictors. All findings are retrospective benchmark results from stored historical attributes.
- Exclude COCOMO81 entirely from v0.5 because rights-holder scope and direct Project 32 source-version verification remain unresolved. This does not clear or assign a license to COCOMO81.
- Exclude DES-S2 because the `PointsAjust` formula/source discrepancy, including Project 66, remains unresolved. Preserve source values and do not recalculate.
- Keep Kitchenham on hold and ISBSG deferred.

## Bibliography and data handling

- Use 1988 as the preferred working year for the Desharnais thesis, while disclosing that the DASE ARFF header says 1989. Primary UQAM catalogue/title-page verification remains outstanding and is not a model-execution gate.
- Preserve the Desharnais raw 81-row CSV. DES-S1-CC is filtered to 77 complete projects after sentinel normalization; DES-S1-IMP retains 81 with imputation learned inside proper-fit folds.
- Maintain exact source checksums, named panel IDs, row IDs, split seeds, preprocessing, and package versions in run manifests.

## Execution boundary

Model fitting, inner tuning, conformal calibration, and confirmatory test scoring are authorized for the 11 approved panels. Complete all fitting, tuning, and calibration work before opening test-result tables. Do not inspect test results early or use them to change the frozen protocol. The feature plan and matrix are versioned at v1.0.

The COCOMO81 rights clarification request remains a draft and has not been sent.
