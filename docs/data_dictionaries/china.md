# China Data Dictionary (Draft)

Source file: `data/raw/china.arff`; 499 rows, 19 columns; target `Effort`, 0 missing targets. Unit: person-hours, supported by published dataset reviews; Zenodo record itself does not specify units. No exact duplicate rows.

| Field | Draft role | Decision / issue |
|---|---|---|
| ID | Identifier; exclude | Unique row/project identifier. |
| AFP | Sensitivity-only aggregate size | Compare against components; establish whether this is a planned estimate or completed-project measure before primary use. |
| Input, Output, Enquiry, File, Interface | Candidate predictors; timing unresolved | Function-point component measures; establish whether available at project start. |
| Added, Changed, Deleted | Sensitivity-only; exclude primary | May describe realized additions/changes/deletions; require evidence of an estimate-time planned counterpart before primary use. |
| PDR_AFP, PDR_UFP | Leakage risk; exclude | Suspected productivity ratios; verify relation to actual Effort row by row. |
| NPDR_AFP, NPDU_UFP | Leakage risk; exclude | Suspected normalized productivity/effort-derived measures; verify formulas. |
| Resource | Unresolved; exclude pending review | Described as team/resource type; four numeric codes; exact mapping and availability remain unknown. |
| Dev.Type | Constant; exclude | Value is 0 for all 499 observations. |
| Duration | Post-start/outcome field; exclude | Not available for a pre-project estimate. |
| N_effort | Alternate/derived target; exclude | Exclude from `Effort` target model. |
| Effort | Target | Expected person-hours; confirm source units. |

All non-target columns have 0 missing values in this file. `AFP` overlaps function-point component measures; compare predefined representations.
