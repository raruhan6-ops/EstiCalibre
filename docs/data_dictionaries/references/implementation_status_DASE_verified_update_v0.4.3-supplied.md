# EstiCalibre — Implementation Status Update (2026-12-04)

## Completed in this update
- Inspected the full user-supplied DASE archive at commit `37945fbc20797ce85327dec10591051d7c0a1f6f`.
- Confirmed local China `china.arff` is byte-identical to DASE `datasets/effortEstimation/chinaOriginal.arff` (SHA-256 `ae9df9c...`). The DASE study's CC0-declared set includes China; Zenodo 268446 also displays CC BY 4.0.
- Extracted DASE `datasets/effortEstimation/nasa93.arff` to `nasa93.arff`; verified 93 × 24 schema, SHA-256 `bcc97ecc...`, MD5 `6bfcb7491cb8c592a7e719a50e086167`. This MD5 matches the exact `nasa93.arff` file listed in Zenodo 268419, which displays CC BY 4.0. Do not use `nasa93-dem.arff` as a substitute.
- Reconfirmed exact data matches for Desharnais (81 × 12 after removing duplicate local `id`) and COCOMO81 (63 × 19 first numeric block after mapping `project_id` to local `num`).
- Reconciled Desharnais: 81 raw records, five `-1` sentinel values in `TeamExp` / `ManagerExp` across four projects (38, 44, 66, 75), 77 complete cases. The older README's 80-row count is inconsistent/stale and no row is dropped to force it.
- Audited Desharnais `PointsAjust` formula/data: candidate adjusted-FP relationship is within rounding tolerance for 80/81, with Project 66 anomalous; retain source values.
- Completed documentary feature-timing review for 75 fields: 16 sensitivity-only, 40 unresolved, 12 excluded, 3 retrospective-only, 4 target-only; zero strict ex-ante approved.
- Identified CC BY 4.0 Zenodo record 268424 for `coc81-dem.arff`; this is a distinct, not-yet-compared variant and does not clear DASE/local COCOMO81 rights. Keep COCOMO81 on hold.

## Remaining gates
- Obtain and compare Zenodo `coc81-dem.arff`; request written upstream rights/variant-scope confirmation from Tim Menzies and/or DASE maintainers.
- Verify Boehm (1981), p.496 directly or through an authenticated facsimile for project-32 primary-source validation, or formally define a non-confirmatory/provisional treatment in a new approved protocol.
- Freeze the exact retrospective feature inclusion matrix for each model run.
- Kitchenham remains on hold; ISBSG deferred.

## Protocol and execution status
- Updated working protocol: `EstiCalibre_Analysis_Protocol_v0.4.3-draft.md`.
- v0.5 is **not ready to freeze** because COCOMO81 rights and primary-source provenance remain open.
- No models fitted; no confirmatory metrics calculated or inspected.

## Audit artifacts
- `EstiCalibre_Protocol_v0.5_Freeze_Readiness.md`
- `EstiCalibre_Feature_Timing_Signoff_v1.2.md`
- `EstiCalibre_Desharnais_Data_Reconciliation_v1.0.md`
- `licensing_review_DASE_verified_v0.4.3.md`
- `COCOMO81_Rights_Clarification_Request_Draft.md`
