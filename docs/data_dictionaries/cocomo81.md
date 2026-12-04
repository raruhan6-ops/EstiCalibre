# COCOMO81 Data Dictionary (Draft)

Source file: `data/raw/cocomo81.csv`; 63 rows, 19 columns; target `actual`, 0 missing targets. Expected unit: person-months (verify source). No exact duplicate rows.

| Field(s) | Draft role | Decision / issue |
|---|---|---|
| num | Identifier; exclude | Unique project number. |
| dev_mode | Categorical predictor | Three observed development modes. |
| rely, data, cplx, time, stor, virt, turn, acap, aexp, pcap, vexp, lexp, modp, tool, sced | Cost-driver predictors | Stored as numeric multipliers, not ordinal labels. Verify mapping; compare multiplier regression with one-hot multiplier-level categories. |
| loc | Sensitivity-only; exclude primary | Confirm scale (likely thousands of source lines); recorded size may be realized rather than a planning estimate. |
| actual | Target | Expected person-months; verify source units. |

The selected CSV has no missing values or exact duplicate rows. Its 63x19 table also matches the first numeric block in DASE's pinned `coc81_1_1.arff` after mapping `project_id` to `num`; do not mix in that ARFF's second ordinally recoded block. Project 32 is `data=1.08`, `cplx=0.85`, matching Kelly's 1993 NPS thesis transcription of Boehm (1981, p. 496), Appendix A. The DASE match corroborates file identity but is not direct inspection of Boehm's page or an authenticated corrected PROMISE release. The DASE repository declares CC0 1.0, but upstream authority for COCOMO81 remains unverified; keep rights and confirmatory gates closed. See [`cocomo81_project32_evidence.md`](cocomo81_project32_evidence.md) and the licensing review.
