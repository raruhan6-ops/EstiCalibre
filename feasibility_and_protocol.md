# Dataset Feasibility and Experimental Protocol

## Dataset feasibility summary

| Dataset | Commonly reported records | Target | Unit | Main limitation |
|---|---:|---|---|---|
| China | 499 | `Effort` | Person-hours | Many fields are derived from effort; target leakage is a serious risk |
| Desharnais | 81 (often 77 complete cases) | `Effort` | Person-hours | Four records have missing values in commonly used versions; actual duration and ID fields need exclusion |
| COCOMO81 | 63 | `actual` | Person-months | Small sample; categorical/ordinal coding; source variants differ |
| NASA93 | 93 | `act_effort` | Person-months | Small sample and very old project cohort (1971–1987) |

Record/attribute counts differ across papers because some count identifiers, select feature subsets, or use alternate dataset versions. Report the exact file hash, source, schema, and preprocessing decisions for the version actually analyzed.

## Recommended study design

1. Analyze each dataset separately. Do not concatenate raw records across datasets because project populations, measurements, and units differ.
2. Define the prediction moment as **before project execution begins**. Any field measured only after project completion must be excluded from the primary feature set.
3. Establish a data dictionary for each version, including target units, category mappings, missing-value codes, derived variables, and the time when each predictor becomes available.
4. Use a simple baseline (training-set median), Ridge/Linear Regression, Random Forest, and Gradient Boosting. Keep model complexity limited for the small datasets.
5. Compare ordinary quantile regression, split conformal prediction, and conformalized quantile regression (CQR). Treat bootstrap predictive intervals as a sensitivity baseline, not just the spread of bootstrap predictions.
6. Use repeated outer evaluation splits. Within each outer training portion, reserve a calibration sample for split conformal methods. Keep the outer test fold untouched until prediction.
7. Use nominal 80% and 90% intervals as primary targets. A split-conformal calibration sample of size `m` uses the order statistic `k = ceil((m + 1) * (1 - alpha))`. For a finite order statistic, `k` must not exceed `m`; this requires at least 4 calibration observations for 80%, 9 for 90%, and 19 for 95%. These are mathematical minimums, not recommendations for stable estimates. Small datasets make high-coverage intervals coarse and variable.
8. On China, investigate training-data availability by varying the model-fit sample size while holding the calibration and outer test samples fixed. Repeat subsampling with multiple random seeds.
9. Report MAE, RMSE, MdAE, PICP, MPIW, normalized interval width, and interval score. Avoid relying on MMRE alone.
10. Compare models with paired project-level bootstrap confidence intervals and pre-specified paired tests. Do not treat overlapping repeated-CV fold scores as independent observations.

## Minimum robustness checks

- Complete-case vs training-fold imputation for Desharnais.
- Ex-ante vs post-planning feature set for Desharnais (`Length` excluded vs explicitly included as a non-primary sensitivity analysis).
- China `Effort` target only, excluding every productivity field and `N_effort`; separately document any sensitivity analysis involving `N_effort`.
- COCOMO81 ordinal coding vs one-hot coding for cost-driver levels.
- NASA93 model with and without the `year` field.
- Raw-effort and log-effort modelling, with all predictions transformed back to the original unit before reporting metrics.
- A check for repeated/duplicate feature rows and highly similar projects.

## Decision rule for feasibility

Proceed with all four datasets only if each selected file has a clearly identified target, interpretable units, and a defensible pre-project feature set. Use China as the main data-scarcity experiment. Treat NASA93, COCOMO81, and Desharnais as small-sample replication datasets, not as a pooled training set. If a dataset's target or feature provenance cannot be resolved, retain it only for a clearly labelled exploratory/sensitivity analysis.
