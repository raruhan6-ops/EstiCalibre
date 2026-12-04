# EstiCalibre — Desharnais Source and Data Reconciliation

**Date:** 2026-12-04  
**Selected source:** DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, `datasets/effortEstimation/desharnais_1_1.arff`  
**Local file:** `Desharnais.csv`  
**Raw file status:** Preserve unchanged.

## 1. Source identity and row count

The selected DASE ARFF declares 81 instances and 12 attributes. The local CSV contains 81 rows and 13 columns; its first `id` column equals `Project` for all 81 rows. After dropping that redundant `id`, the local 81 × 12 table matches the DASE ARFF in row order and all cell values (972/972; zero mismatches). The different SHA-256 values reflect ARFF versus CSV formatting and the extra local index column.

The older Derek Jones README says 80 rows, but its actual CSV file page shows 82 lines (header plus 81 data rows). The pinned DASE ARFF and local CSV both contain 81 project rows; an independent 2026 study reports 77 complete Desharnais projects after incomplete records are removed. Operational decision: raw n=81; complete-case n=77. Do not delete one row merely to conform to the README's 80 figure.

**Bibliographic note:** the pinned DASE ARFF cites Desharnais's University of Montreal master's thesis as 1989. An earlier Derek Jones source description used in this audit cites 1988. The thesis-year discrepancy remains open pending the primary university catalogue or thesis title page; do not silently normalize the year in the manuscript.

## 2. Missing-value sentinel reconciliation

The DASE ARFF header explicitly states that `-1` indicates missing values. The local CSV has five such sentinel cells:

| Field | Project IDs | Count |
|---|---|---:|
| `TeamExp` | 38, 44 | 2 |
| `ManagerExp` | 38, 66, 75 | 3 |
| **Total** | **Projects 38, 44, 66, 75** | **5** |

Four unique projects are incomplete, so listwise complete-case n=77. The CSV parser reports zero `NaN` cells because the source sentinel is encoded as numeric −1; the raw file is not actually complete.

**Required transformation rule:** leave raw `Desharnais.csv` unchanged. In a new, documented analysis copy only, recode `TeamExp == -1` and `ManagerExp == -1` to missing. The complete-case comparison uses the 77 remaining projects. The all-81 sensitivity must learn any imputation values inside each training fold only; do not compute imputation statistics across the full dataset or use calibration/test rows.

## 3. Function-point arithmetic and source comment

`PointsNonAdjust = Transactions + Entities` for all 81 records.

The ARFF's `PointsAjust` comment is internally inconsistent: it describes the adjustment factor using `PointsNonAdjust`, while the `Adjustment` field is separately described as total processing complexity. A data-consistency check using the candidate formula

`PointsNonAdjust × (0.65 + 0.01 × Adjustment)`

is within 0.51 of the stored integer `PointsAjust` for 80/81 rows. Project 66 is the exception: `PointsNonAdjust=334`, `Adjustment=28`, the formula gives 310.62 (nearest integer 311), but the stored value is 309; residual `stored − unrounded formula = -1.62`. This is a source-data anomaly, not proof that the stored value should be changed.

Preserve `PointsAjust` as supplied, flag Project 66, and document the formula ambiguity. Do not silently recompute the column. The function-point fields remain sensitivity-only due to missing measurement-time evidence, regardless of arithmetic consistency.

## 4. Provenance and rights note

DASE identifies Martin Shepperd as donor, Dan Port as correction contributor (with information from Barbara Kitchenham), and J.-M. Desharnais's 1989 thesis as the original source. The DASE pinned repository has a root CC0 1.0 file; the cited 2026 study explicitly names Desharnais in its four-dataset CC0 statement. The local table match is exact. The selected DASE file is the canonical provenance record for analysis and derived results, subject to the upstream-rights caveat documented in the licensing review.

## 5. Reproducibility fingerprints

- DASE ARFF SHA-256: `6ab4d00a4c3158fbde3372a3f47336e78a8a437e1a9b8558b9074962d0d07430`
- Local CSV SHA-256: `38c5d00053555cbe7f3c10c2b026990ea981612ddefd5a7e0fcf8aa52bc4fd64`
- Local dimensions: 81 × 13
- Canonical dimensions: 81 × 12
- Matched data cells after dropping local `id`: 972/972

**Modelling status:** No model has been fitted and no confirmatory metric has been calculated.
