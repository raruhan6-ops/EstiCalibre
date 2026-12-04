# Dataset Dictionary Decisions — Draft

These schema-grounded decisions are conservative candidates, not final source-verified feature approvals. No dataset is approved for confirmatory ex-ante modeling yet. The per-field register is generated in `outputs/dataset_audit/feature_roles.csv`.

## China (`china.arff`)

Target `Effort`; person-hours is supported by published dataset reviews, although Zenodo does not state the unit. `Dev.Type` is constant at 0; exclude it. `Resource` has four numeric codes with unresolved meaning/timing; exclude it. Use the five function-point components (`Input`, `Output`, `Enquiry`, `File`, `Interface`) as the candidate component representation. Treat `AFP` as the separate aggregate-size sensitivity. Keep `Added`, `Changed`, and `Deleted` out of the primary set; their values may describe realized changes, so use only as a labeled sensitivity if useful.

Exclude `ID`, `PDR_AFP`, `PDR_UFP`, `NPDR_AFP`, `NPDU_UFP`, `N_effort`, and `Duration`. Row checks found `PDR_AFP` within 0.051 of `Effort/AFP` on 499/499 rows, `PDR_UFP` within 0.051 of `Effort/(Input+Output+Enquiry+File+Interface)` on 497/499, `NPDR_AFP` within 0.051 of `N_effort/AFP` on 499/499, and `NPDU_UFP` within 0.051 of `N_effort/(Input+Output+Enquiry+File+Interface)` on 497/499. This tolerance is consistent with one-decimal rounding. `N_effort` equals `Effort` on 246/499 rows. All are excluded from the primary `Effort` model.

## NASA93 (`nasa93.arff`)

Target `act_effort`; Zenodo states person-months. Exclude `recordnumber`, `projectname`, and `year` from primary features. Candidate primary fields are project descriptors (`cat2`, `forg`, `center`), `mode`, and the 15 categorical COCOMO driver ratings. Preserve nominal encodings. Keep `equivphyskloc` out of the primary set because the record does not establish it is a planning estimate; it is a recorded-size sensitivity. Verify field timing before approval.

## COCOMO81 (`cocomo81.csv`)

Target `actual`; person-months is supported by benchmark sources. Exclude `num` and `loc` from primary features; treat `loc` as a recorded-size sensitivity pending timing evidence. Candidate primary fields are `dev_mode` and the 15 cost-driver multiplier fields. The selected CSV stores numeric multiplier values, not ordinal level codes; compare numeric multiplier use with one-hot observed levels. Project 32 has `data=1.08`, `cplx=0.85`, matching Kelly's 1993 NPS thesis transcription of Boehm (1981, p. 496), Appendix A. This independently published cross-check strengthens the version evidence, but the Boehm page and authenticated corrected PROMISE file have not been directly inspected. Keep version status provisional and the dataset excluded from confirmatory use.

## Desharnais (`desharnais.csv`)

Target `Effort`; person-hours is supported by dataset documentation and literature. Canonical source record is DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, file `datasets/effortEstimation/desharnais_1_1.arff`. It matches the local CSV's 81x12 table after dropping `id`, which duplicates `Project` on all rows. The DASE root CC0 1.0 declaration plus the cited study's explicit inclusion of Desharnais establishes the project-level basis for analysis and derived-result publication; retain the upstream-rights caveat. Exclude `id`, `Project`, `YearEnd`, `Length`, and `PointsNonAdjust` from the primary set. Candidate fields remain unapproved pending prediction-time evidence. Convert documented `-1` codes in the experience fields to missing: TeamExp projects 38/44, ManagerExp projects 38/66/75; this yields 77 complete cases. Keep raw 81 rows. `PointsNonAdjust` equals `Transactions + Entities` in all rows. The candidate PointsAjust arithmetic has one discrepancy (Project 66: stored 309 vs calculated 310.62); preserve and flag the stored value. Avoid redundant simultaneous representations.

## Cross-cutting open decisions

- No source currently proves that all candidate predictor values were available at the original estimate date. Keep every `primary_features_approved` flag false until field timing is justified.
- Preserve categorical variables as categorical unless an authoritative mapping supports another encoding.
- Do not remove duplicates or outliers automatically.
- Desharnais content has a documented DASE CC0 1.0 source basis: pinned `desharnais_1_1.arff` matches all 81x12 data cells of the local CSV after dropping redundant `id` (= `Project`); the cited 2026 study also explicitly includes Desharnais in its DASE CC0 statement. Analysis and derived-result publication are cleared on this source-record basis, retaining the upstream-rights caveat. COCOMO81's DASE root CC0 declaration is recorded, but the cited study does not include it and upstream rights authority remains unverified; keep COCOMO81 gated.
- Freeze source versions, units, field timing, feature roles, and protocol date before confirmatory evaluation.
