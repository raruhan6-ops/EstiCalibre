# EstiCalibre — Retrospective Feature Plan

**Version:** 0.1-draft  
**Date:** 2026-12-05  
**Status:** Proposed feature specification; not a protocol freeze or authorization to fit models.  
**Applies to:** China, NASA93, Desharnais; COCOMO81 is a conditional design only while rights/provenance remain on hold.

## 1. Purpose and interpretation

This document converts the completed 75-field documentary timing review into explicit, reproducible feature panels for a retrospective benchmark study. It does **not** approve any strict ex-ante/project-start predictors. The timing register continues to show zero strict ex-ante-approved fields.

Every reported result from these panels must be described as **retrospective held-out prediction from stored historical project attributes**. Do not describe it as a forecast made before project execution, as an estimate available at project initiation, or as an operationally calibrated project-start estimate. Accuracy, feature importance, and correlation do not establish historical measurement time.

The feature panels below distinguish a fixed main retrospective panel from alternative representations and expanded sensitivity panels. A feature can remain `SENSITIVITY ONLY` or `UNRESOLVED` in the temporal audit while being used in a named retrospective benchmark panel; that use does not change its temporal status.

## 2. Dataset execution status

| Dataset | Rights/source status | Retrospective panel status | Execution eligibility |
|---|---|---|---|
| China | Selected local file byte-identical to DASE `chinaOriginal.arff`; 499 × 19; source reuse basis documented | Main and alternate panels specified below | Eligible after protocol v0.5 approval |
| NASA93 | Selected file matches Zenodo record 268419's `nasa93.arff`; 93 × 24; CC BY 4.0 applies to this exact deposit | Main and expanded panels specified below | Eligible after protocol v0.5 approval |
| Desharnais | DASE commit `37945fb` CC0 basis; exact 81 × 12 match after removing redundant local `id`; five `-1` sentinels | Main and alternate panels specified below | Eligible after protocol v0.5 approval |
| COCOMO81 | Exact table match to DASE first numeric block, 63 × 19; upstream rights remain unresolved; project-32 source version provisional | Conditional panel defined for protocol completeness | **Not eligible** until rights and source-version gates are cleared |

Do not pool datasets. Fit and score each benchmark separately and preserve each target's native unit.

## 3. General modelling and feature-handling rules

1. **No strict ex-ante track:** none of these feature panels has been approved for strict project-start analysis.
2. **No target leakage:** targets, IDs, export indices, post-outcome duration and productivity ratios are never predictors.
3. **One representation per construct:** do not include a total and its component parts in the same feature matrix when one is an exact or near-exact aggregate.
4. **Categorical variables:** use one-hot encoding, with unknown-category handling defined in the estimator pipeline. Do not impose ordinal spacing on nominal labels.
5. **Continuous variables:** keep the source values; standardize only for linear/Ridge pipelines, fitted within each training fold. Tree models use unscaled numeric values.
6. **Missing values:** convert documented sentinels to missing only in a derived copy. Imputation, where applicable, is learned within the training fold; never estimate imputers using calibration or test rows.
7. **Target transforms:** raw effort is the primary target scale. `log1p` is a prespecified target-transform sensitivity; inverse-transform predictions with `expm1`, clip only negative predictions to zero, and score in original units.
8. **No silent cleaning:** do not delete valid large projects, replace unusual values, recompute source-derived fields, or change project rows without an explicit versioned decision.
9. **Feature freeze:** the exact columns below must be written to each run manifest before fitting. The run manifest also records source hash, row IDs, panel ID, encoder, imputer, scaler, target transform and seed.

## 4. Proposed retrospective panels for the three cleared datasets

### 4.1 China — target `Effort` (person-hours), raw n=499

**CHN-R1 — main aggregate-size panel**
- `AFP`
- Rationale: one aggregate functional-size representation avoids duplicating the total with all component counts. This is a deliberately narrow baseline.

**CHN-R2 — alternative component-size panel**
- `Input`, `Output`, `Enquiry`, `File`, `Interface`
- Rationale: tests whether disaggregated function-point components add predictive information beyond aggregate AFP. Use this panel instead of CHN-R1, never together with `AFP`.

**CHN-S1 — scope/change extension**
- CHN-R1 plus `Added`, `Changed`, `Deleted`; and separately CHN-R2 plus those three fields.
- Rationale: measures incremental value of the stored scope/change fields. These fields' planned-versus-actual timing is unresolved; label this strictly as a retrospective sensitivity analysis.

**Exclude from every China panel:** `ID`, `PDR_AFP`, `PDR_UFP`, `NPDR_AFP`, `NPDU_UFP`, `N_effort`, `Dev.Type` (constant), `Duration` (planned-versus-actual unresolved), and `Resource` (codebook/timing unresolved). `Effort` is target only.

**Encoding:** all included fields numeric. No categorical encoding in CHN-R1/R2/S1. Any later inclusion of `Resource` requires a new codebook decision and plan version.

### 4.2 NASA93 — target `act_effort` (person-months), n=93

**NASA-R1 — main retrospective COCOMO-I feature panel**
- `mode`
- `rely`, `data`, `cplx`, `time`, `stor`, `virt`, `turn`, `acap`, `aexp`, `pcap`, `vexp`, `lexp`, `modp`, `tool`, `sced`
- `equivphyskloc`
- Rationale: preserves the COCOMO-I project mode, cost-driver rating profile, and recorded size measure used by the historical schema. The dataset does not prove that the stored values were available at project start, so this is retrospective only.

**NASA-S1 — project-descriptor extension**
- NASA-R1 plus `cat2`, `forg`, `center`.
- Rationale: tests whether stored project/application and organizational descriptors add information beyond the COCOMO input profile. `center` remains a nominal code; do not infer a center-name mapping not present in the source.

**NASA-S2 — no-size sensitivity**
- NASA-R1 without `equivphyskloc`.
- Rationale: tests the influence of the recorded-size field, whose estimate-time versus realized status is not established.

**Exclude from predictors:** `recordnumber`, `projectname`, `year`, `act_effort`. `year` is retained only for descriptive completion-year grouping if separately prespecified; it is not a predictor or a project-start timestamp.

**Encoding:** `mode`, all 15 ratings, `cat2`, `forg`, and `center` are categorical and one-hot encoded. `equivphyskloc` is numeric. Do not convert COCOMO rating labels to equally spaced integers.

### 4.3 Desharnais — target `Effort` (person-hours), raw n=81

**DES-R1 — main aggregate function-point panel**
- `PointsNonAdjust`, `Adjustment`, `Language`.
- Rationale: a parsimonious aggregate-size/adjustment panel plus the stored implementation-language descriptor. It avoids including an aggregate together with its component counts. All stored timing remains retrospective/unknown.

**DES-R2 — component function-point alternative**
- `Transactions`, `Entities`, `Adjustment`, `Language`.
- Rationale: tests component size representation in place of `PointsNonAdjust`; do not include `PointsNonAdjust` in this panel.

**DES-S1 — experience/manager descriptor extension**
- DES-R1 plus `TeamExp`, `ManagerExp`.
- Main comparison for this panel uses listwise complete cases (n=77). Sensitivity uses all 81 records with imputation learned inside each proper-fit training fold only. These descriptors remain temporally unresolved; this is not ex-ante prediction.

**DES-S2 — stored adjusted-points sensitivity**
- `PointsAjust` plus `Language` only; do not include `PointsNonAdjust` or `Adjustment` in the same panel.
- Keep this sensitivity disabled until the `PointsAjust` source formula/Project 66 inconsistency is resolved. Do not silently recompute stored values.

**Sentinel transformation:** in a derived analysis copy only, recode `TeamExp == -1` and `ManagerExp == -1` to missing. The five cells occur at TeamExp projects 38 and 44, and ManagerExp projects 38, 66 and 75. DES-R1/R2 do not use these fields and therefore retain n=81; DES-S1 complete-case n=77; all-81 imputation is a separate sensitivity.

**Exclude from predictors:** local `id`, `Project`, `YearEnd`, `Length`, `PointsAjust` from DES-R1/R2/DES-S1, and `Effort` (target only). `YearEnd` is completion chronology only; `Length` is actual duration. `PointsAjust` remains a flagged sensitivity as above.

**Encoding:** `Language` is categorical one-hot; `PointsNonAdjust`, `Adjustment`, `Transactions`, `Entities`, `TeamExp`, and `ManagerExp` are numeric. Do not treat `-1` as a valid low-experience value.

## 5. Conditional COCOMO81 panel — not executable yet

Target `actual` (person-months), n=63.

**COC-R1 — conditional COCOMO-I retrospective panel**
- `dev_mode`, `rely`, `data`, `cplx`, `time`, `stor`, `virt`, `turn`, `acap`, `aexp`, `pcap`, `vexp`, `lexp`, `modp`, `tool`, `sced`, `loc`.
- Main stored representation: numeric multiplier values as supplied in the exact CSV for the 15 effort multipliers; `dev_mode` one-hot; `loc` numeric.
- **COC-S1:** alternative one-hot representation in which each observed multiplier value is treated as a nominal category; `dev_mode` also one-hot.
- `loc` may be omitted in COC-S2 sensitivity because its estimated-versus-realized status is unresolved.
- Exclude `num` and target `actual` from predictors.

**Execution restriction:** do not create derived training inputs, fit exploratory/confirmatory models, or compute COCOMO metrics until both (a) rights for the exact 63-project base table are cleared and (b) the project-32/version gate is resolved or explicitly handled by a newly approved protocol amendment. The feature plan does not waive either gate.

## 6. Outer-split feasibility preview (not a run result)

Using the current 60% proper-fit / 20% calibration / 20% test design and scikit-learn ceiling behavior (test split first; calibration = 25% of remaining rows), nominal per-split counts are:

| Dataset / panel | n | Proper-fit | Calibration | Test | 90% conformal rank `ceil((m+1)*0.90)` |
|---|---:|---:|---:|---:|---:|
| China | 499 | 299 | 100 | 100 | 91 |
| NASA93 | 93 | 55 | 19 | 19 | 18 |
| Desharnais DES-R1/R2 | 81 | 48 | 16 | 17 | 16 |
| Desharnais DES-S1 complete-case | 77 | 45 | 16 | 16 | 16 |
| COCOMO81 (conditional only) | 63 | 37 | 13 | 13 | 13 |

These counts show that a finite 90% split-conformal order statistic is mathematically available for the nominal sample sizes, but the smaller datasets use the maximum observed calibration residual (rank `m`) for 90% coverage. This is an extremely coarse threshold and must be reported as such. Exact counts can vary only if the split implementation or sample eligibility changes; the split manifest must record actual counts for each seed.

## 7. Execution gates and stop rules

- This feature plan is a draft and does not freeze protocol v0.5.
- Before any confirmatory run, approve a protocol version that includes this exact matrix and the unchanged model, split, calibration, tuning, metric, inference and sensitivity rules.
- The initial executable research scope can be China, NASA93 and Desharnais only after v0.5 is formally approved. COCOMO81 remains excluded unless its rights and version gates pass or the scope is explicitly changed.
- Kitchenham remains on hold at the user's direction; ISBSG remains deferred.
- Strict ex-ante analysis remains not executable (approved predictors = 0).
- Do not inspect test results or calculate model comparisons before protocol approval.

## 8. Source and bibliography note

The Desharnais thesis-year discrepancy remains unresolved. A 1995 paper cites 1989; a 1996 IEEE paper and the Derek Jones README cite December 1988; the DASE ARFF and a 2024 review cite 1989. Do not select a definitive year until the primary UQAM title page or catalogue record is inspected. See `EstiCalibre_Desharnais_Thesis_Year_Note_v0.2.md`.
