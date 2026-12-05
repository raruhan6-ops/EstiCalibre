# EstiCalibre — Protocol v0.5 Freeze Readiness (updated)

**Assessment date:** 2026-12-05  
**Working protocol:** `EstiCalibre_Analysis_Protocol_v0.4.4-draft.md`  
**Decision:** **NOT FROZEN — retrospective feature panels specified; COCOMO81 rights gate and primary source check open.**  
**Execution status:** No models fitted; no confirmatory metrics calculated.

## 1. Gate status

| Gate | Current result | Status |
|---|---|---|
| China source and reuse | Exact byte match to DASE `chinaOriginal.arff`; selected Zenodo/DASE CC0 evidence recorded | PASS for selected source |
| NASA93 source and reuse | Exact MD5 match to Zenodo 268419 `nasa93.arff`; record CC BY 4.0 | PASS for selected file |
| Desharnais source and reuse | 81 × 12 exact match; DASE root CC0 and study statement names Desharnais | PASS for DASE source, upstream-rights caveat |
| COCOMO81 data identity | 63 × 19 first numeric DASE block matches local CSV | PASS for identity only |
| COCOMO81 rights | 2007 Menzies et al. paper characterizes COC81 and NASA93 as public-domain data; Tim Menzies is co-author/donor. Zenodo 268424 CC BY 4.0 is for distinct listed `coc81-dem.arff`; 2023 paper distinguishes Unbox COC81 from Zenodo Coc81-dem | HOLD — strong published assertion, no explicit source rights grant for exact DASE/local variant; Zenodo variant not compared |
| COCOMO81 project 32 | DATA=1.08/CPLX=0.85 independently transcribed from Kelly 1993; original Boehm p.496 not inspected | PROVISIONAL / BLOCKED for confirmatory use |
| Feature-timing documentary review | 75 fields; 0 strict ex-ante approved | PASS as an audit result, not ex-ante authorization |
| Retrospective feature plan | Main/alternative/sensitivity panels and encodings now specified in v0.1 draft | READY FOR REVIEW; not approved/frozen |
| Desharnais row/sentinel status | n=81 raw; 5 sentinels across four projects; n=77 complete; `PointsAjust` anomaly flagged | PASS with explicit restrictions |
| Desharnais thesis year | Conflicting early sources: 1995 article / DASE / 2024 review cite 1989; 1996 IEEE / repository README cite 1988; primary UQAM record/title page unavailable | UNRESOLVED — resolve before final bibliography freeze |
| Kitchenham | User-directed hold | HOLD |
| ISBSG | Deferred | DEFERRED |

## 2. COCOMO81 rights interpretation

Menzies et al. (2007) gives exact source identity (63 COC81 rows, Boehm pp.496–497, Unbox file path) and publicly characterizes the COC81/NASA93 source as public domain. Because Tim Menzies is also the PROMISE donor named in the source history, this is stronger than an unrelated third-party description. It still does not prove that the author held or represented all rights to waive, or that the DASE CC0 declaration covers upstream Boehm/Fisher/Srinivasan content. Zenodo 268424's CC BY 4.0 applies to the deposited `coc81-dem.arff` variant; the 2010 change log says it was created by adding defect/month fields and a 2023 paper lists it separately from Unbox COC81.

Keep hold until the actual Zenodo file has been compared and direct rights-scope confirmation or an approved institutional/legal determination is recorded. Do not infer license inheritance solely from data identity.

## 3. Retrospective feature plan

`EstiCalibre_Retrospective_Feature_Plan_v0.1-draft.md` and its CSV matrix specify:
- China: AFP aggregate main; component alternative; additions/changes/deletions extension sensitivity.
- NASA93: COCOMO-I mode + 15 categorical drivers + recorded size main; project descriptor extension; no-size sensitivity.
- Desharnais: aggregate FP panel, component alternative, experience/manager extension (complete-case 77; imputed 81 sensitivity), adjusted-points panel disabled until formula anomaly resolved.
- COCOMO81: conditional mode + 15 multipliers + loc panel and coding sensitivities, not executable until rights/version gates close.

All panels are explicitly retrospective. Strict ex-ante remains non-executable (0 approved features).

## 4. Exact requirements before protocol v0.5 approval

1. Decide/record the COCOMO81 rights outcome: written confirmation or sufficiently authoritative rights basis; alternatively formally amend scope to exclude COCOMO81 from v0.5 primary analyses while retaining a documented hold.
2. Resolve the project-32 source-version gate, or freeze the current variant as provisional and exclude COCOMO81 from confirmatory analyses pending an explicit alternative.
3. Approve the feature-plan panels and feature matrix for China, NASA93 and Desharnais; do not use any alternative panel without preregistered panel ID.
4. Resolve the `PointsAjust` issue if DES-S2 is desired; otherwise keep it disabled.
5. Retain 1988/1989 as unresolved; locate a primary UQAM thesis title-page/catalogue reference before final bibliography.
6. Preserve exact raw hashes, derived sentinel-recode instructions, source citations, feature panel ID, row index lists, split seeds, and environment/version metadata.
7. Keep Kitchenham on hold and ISBSG deferred.
8. Approve the resulting version and scope before fitting models or viewing confirmatory metrics.

## 5. Permitted next action

The three cleared datasets may be prepared into reproducible, versioned analysis tables and pipeline code without fitting models. Actual model training and confirmatory scoring should begin only after protocol v0.5 is approved. COCOMO81 is excluded from preparation that might be interpreted as modelling until its rights and version gates are cleared; neutral file/hash/metadata inspection is permitted.
