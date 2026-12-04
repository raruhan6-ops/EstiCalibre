# NASA93 Data Dictionary (Draft)

Source file: `data/raw/nasa93.arff`; 93 rows, 24 columns; target `act_effort`, 0 missing targets. Expected unit: person-months (verify source). No exact duplicate rows.

| Field(s) | Draft role | Decision / issue |
|---|---|---|
| recordnumber | Identifier; exclude | Project record identifier. |
| projectname | Identifier/label; exclude | Small set of labels; project memorization risk. |
| cat2, forg, center, mode | Candidate categorical predictors | Preserve as nominal; verify definitions/timing and whether observed values were available ex ante. |
| year | Sensitivity only | Historical completion/development year proxy, not primary ex-ante input. |
| rely, data, cplx, time, stor, virt, turn, acap, aexp, pcap, vexp, lexp, modp, tool, sced | Categorical predictors | ARFF declares nominal COCOMO levels (`vl/l/n/h/vh/xh`); mapping and predictor timing to verify. |
| equivphyskloc | Sensitivity-only; exclude primary | Equivalent physical KLOC may be realized size rather than a planning estimate. |
| act_effort | Target | Expected person-months; verify source units. |

All fields have 0 missing values in this file. The ARFF declares six `center` levels, but five occur in the selected observations.
