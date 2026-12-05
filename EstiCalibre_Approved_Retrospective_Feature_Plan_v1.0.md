# EstiCalibre Approved Retrospective Feature Plan

**Version:** 1.0  
**Approved:** 2026-12-05  
**Protocol:** v0.5 (frozen)  
**Decision record:** `EstiCalibre_Protocol_v0.5_Decision_Log.md`

## Approved scope

This plan authorizes retrospective held-out prediction for China, NASA93, and Desharnais only. The approved matrix contains 11 panels: 3 primary confirmatory panels and 8 secondary/sensitivity panels. Analyze each dataset independently in its native effort unit. COCOMO81 and the Desharnais `PointsAjust` panel DES-S2 are excluded from v0.5.

All feature values are stored historical attributes. Results must be described as retrospective predictions and must not be represented as project-start estimates. Strict ex-ante predictors approved: **zero**.

| Dataset | Primary confirmatory panel | Approved secondary/sensitivity panels |
|---|---|---|
| China (`Effort`, person-hours, n=499) | CHN-R1: `AFP` | CHN-R2: five function-point component fields; CHN-S1a: `AFP` plus `Added`, `Changed`, `Deleted`; CHN-S1b: component fields plus those three scope fields |
| NASA93 (`act_effort`, person-months, n=93) | NASA-R1: `mode`, 15 COCOMO-I ratings, `equivphyskloc` | NASA-S1: adds `cat2`, `forg`, `center`; NASA-S2: removes `equivphyskloc` |
| Desharnais (`Effort`, person-hours, n=81) | DES-R1: `PointsNonAdjust`, `Adjustment`, `Language` | DES-R2: `Transactions`, `Entities`, `Adjustment`, `Language`; DES-S1-CC: adds `TeamExp`, `ManagerExp` on 77 complete cases; DES-S1-IMP: same fields on all 81 rows with fold-contained imputation |

Exact feature membership is defined by [`EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv`](EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv). Do not combine aggregate and component representations in a single panel.

## Processing and modelling rules

- Preserve raw data. Recode only the five Desharnais `-1` experience sentinels in derived analysis data. DES-S1-CC uses listwise complete cases (77 projects); DES-S1-IMP retains all 81 and learns imputation only from each proper-fit fold.
- Exclude identifiers, targets, productivity ratios, post-outcome duration, and any field omitted from the approved panel. Preserve nominal categories and use one-hot encoding; do not impose ordinal spacing on category labels.
- Keep transformations inside the model pipeline. Fit imputation, scaling, and tuning on proper-fit data only. Score point predictions and intervals on the original target scale; log1p is a prespecified sensitivity.
- Use the frozen v0.5 split, tuning, point-model, conformal/quantile interval, metric, and inference rules. Record source checksum, panel ID, row IDs, split seeds, preprocessing, and package versions in each run manifest.
- DES-S2 remains excluded because the source formula and Project 66 discrepancy are unresolved. Preserve the stored `PointsAjust` value; do not reconstruct it.
- COCOMO81 is excluded because its rights and project-32 source-version gates remain open. This is a scope decision, not rights clearance.
- Kitchenham remains on hold; ISBSG remains deferred.

## Execution decision

The v0.5 freeze authorizes fitting the approved three-dataset, 11-panel retrospective study. Complete fitting, inner tuning, and calibration for all approved runs before opening or reviewing test-result tables. Do not use test results to alter features, tuning, or protocol decisions.
