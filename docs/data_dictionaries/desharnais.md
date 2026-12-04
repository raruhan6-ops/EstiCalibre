# Desharnais Data Dictionary (Draft)

Source file: `data/raw/desharnais.csv`; 81 rows, 13 columns; target `Effort`; expected unit: person-hours. Canonical provenance is the DASE commit `37945fbc20797ce85327dec10591051d7c0a1f6f`, file `datasets/effortEstimation/desharnais_1_1.arff` (81x12). The DASE table matches all local CSV cells after removing `id`, which exactly duplicates `Project`. The DASE repository declares CC0 1.0 and the cited study explicitly includes Desharnais in its CC0 statement; analysis and derived-result publication are cleared on this source-record basis, with the upstream-rights caveat. See `licensing_review.md` for hashes and comparison details.

| Field(s) | Draft role | Decision / issue |
|---|---|---|
| id, Project | Identifier/label; exclude | `Project` is the dataset identifier; the local CSV's extra `id` equals `Project` in all 81 rows and is absent from the canonical DASE 12-attribute ARFF. |
| TeamExp, ManagerExp | Categorical predictors after cleaning | Convert `-1` sentinel to missing; currently 2 and 3 such values respectively. Verify category mappings. |
| YearEnd | Completion-time field; exclude primary | Historical completion year, unavailable ex ante. |
| Length | Post-planning/outcome field; exclude primary | Actual project duration. Sensitivity only, clearly labeled. |
| Effort | Target | Expected person-hours; verify source units. |
| Transactions, Entities | Sensitivity-only; exclude primary pending timing evidence | Component-based size representation; establish whether measured from requirements or completed system. |
| PointsNonAdjust | Aggregate alternative | Documented as overlapping component sum; do not combine blindly with components. |
| Adjustment | Sensitivity-only; exclude primary pending timing evidence | Verify definition and availability at estimation time. |
| PointsAjust | Aggregate alternative | Adjusted function-point aggregate; compare as alternative representation. |
| Language | Categorical predictor | Three observed numeric category codes; verify mapping before modeling. |

The CSV parser finds no blank null cells, but the data include documented `-1` missing-value sentinels; four projects are incomplete, leaving 77 complete cases. Preserve all 81 rows and handle sentinels explicitly. Predictor availability at the original estimate date remains unresolved.
