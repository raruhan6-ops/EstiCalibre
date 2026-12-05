# COCOMO81 Data Dictionary (Draft)

Source file: `data/raw/cocomo81.csv`; 63 rows, 19 columns; target `actual`, 0 missing targets. Expected unit: person-months (verify source). No exact duplicate rows.

| Field(s) | Draft role | Decision / issue |
|---|---|---|
| num | Identifier; exclude | Unique project number. |
| dev_mode | Categorical predictor | Three observed development modes. |
| rely, data, cplx, time, stor, virt, turn, acap, aexp, pcap, vexp, lexp, modp, tool, sced | Cost-driver predictors | Stored as numeric multipliers, not ordinal labels. Verify mapping; compare multiplier regression with one-hot multiplier-level categories. |
| loc | Sensitivity-only; exclude primary | Confirm scale (likely thousands of source lines); recorded size may be realized rather than a planning estimate. |
| actual | Target | Expected person-months; verify source units. |

The selected CSV has no missing values or exact duplicate rows. Its 63x19 table also matches the first numeric block in DASE's pinned `coc81_1_1.arff` after mapping `project_id` to `num`; do not mix in that ARFF's second ordinally recoded block. Project 32 is `data=1.08`, `cplx=0.85`, matching Kelly's 1993 NPS thesis transcription of Boehm (1981, p. 496), Appendix A. The DASE match corroborates file identity but is not direct inspection of Boehm's page or an authenticated corrected PROMISE release.

Menzies et al. (2007), *Software Effort Estimation and Conclusion Stability*, identifies COC81 as 63 COCOMO-I records from Boehm (1981), pp. 496–497, names the Unbox source URL, and characterizes the COC81/NASA93 pair as a public-domain COCOMO-style source. Tim Menzies is a co-author and the DASE/PROMISE donor. This is strong published public-domain characterization evidence, not a formal rights grant or complete upstream chain-of-title determination. DASE declares CC0 1.0 at repository level, but authority for upstream COCOMO81 content remains unverified; keep rights and confirmatory gates closed. Zenodo's CC BY 4.0 listing applies to its distinct `coc81-dem.arff` deposit, not automatically to this CSV. See [`cocomo81_project32_evidence.md`](cocomo81_project32_evidence.md) and the licensing review.
