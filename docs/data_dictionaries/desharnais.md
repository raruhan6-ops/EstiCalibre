# Desharnais Data Dictionary (Draft)

Source file: `data/raw/desharnais.csv`; 81 rows, 13 columns; target `Effort`, 0 missing targets. Expected unit: person-hours (verify source). No exact duplicate rows.

| Field(s) | Draft role | Decision / issue |
|---|---|---|
| id, Project | Identifier/label; exclude | Each is unique in the selected CSV. Confirm the mirror's field provenance. |
| TeamExp, ManagerExp | Categorical predictors after cleaning | Convert `-1` sentinel to missing; currently 2 and 3 such values respectively. Verify category mappings. |
| YearEnd | Completion-time field; exclude primary | Historical completion year, unavailable ex ante. |
| Length | Post-planning/outcome field; exclude primary | Actual project duration. Sensitivity only, clearly labeled. |
| Effort | Target | Expected person-hours; verify source units. |
| Transactions, Entities | Sensitivity-only; exclude primary pending timing evidence | Component-based size representation; establish whether measured from requirements or completed system. |
| PointsNonAdjust | Aggregate alternative | Documented as overlapping component sum; do not combine blindly with components. |
| Adjustment | Sensitivity-only; exclude primary pending timing evidence | Verify definition and availability at estimation time. |
| PointsAjust | Aggregate alternative | Adjusted function-point aggregate; compare as alternative representation. |
| Language | Categorical predictor | Three observed numeric category codes; verify mapping before modeling. |

The file contains no nulls, but `TeamExp` and `ManagerExp` include documented `-1` sentinels. Confirm the commonly reported four incomplete rows against source documentation and this export.
