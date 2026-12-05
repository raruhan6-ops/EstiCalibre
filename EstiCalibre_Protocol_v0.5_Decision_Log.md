# EstiCalibre Protocol v0.5 Decision Log

**Decision date:** 2026-12-05
**Decision status:** Approved (recorded in the user-supplied `EstiCalibre_Review_and_Freeze_Decision_Protocol_v0.5.md`)  
**Frozen protocol:** `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`

## Scope and approvals

- Freeze v0.5 for retrospective analyses of China, NASA93, and Desharnais.
- Approve 11 panels: CHN-R1, CHN-R2, CHN-S1a, CHN-S1b, NASA-R1, NASA-S1, NASA-S2, DES-R1, DES-R2, DES-S1-CC, and DES-S1-IMP.
- Primary confirmatory panels: CHN-R1, NASA-R1, DES-R1. The remaining eight are approved secondary/sensitivity panels.
- Approve zero strict ex-ante predictors. All findings are retrospective benchmark results from stored historical attributes.
- Exclude COCOMO81 entirely from v0.5 because rights-holder scope and direct Project 32 source-version verification remain unresolved. This does not clear or assign a license to COCOMO81.
- Exclude DES-S2 because the `PointsAjust` formula/source discrepancy, including Project 66, remains unresolved. Preserve source values and do not recalculate.
- Keep Kitchenham on hold and ISBSG deferred.

## Bibliography and data handling

- Use 1988 as the preferred working year for the Desharnais thesis, while disclosing that the DASE ARFF header says 1989. Primary UQAM catalogue/title-page verification remains outstanding and is not a model-execution gate.
- Preserve the Desharnais raw 81-row CSV. DES-S1-CC is filtered to 77 complete projects after sentinel normalization; DES-S1-IMP retains 81 with imputation learned inside proper-fit folds.
- Maintain exact source checksums, named panel IDs, row IDs, split seeds, preprocessing, and package versions in run manifests.

## Execution boundary

Model fitting, inner tuning, conformal calibration, and confirmatory test scoring are authorized for the 11 approved panels. Complete all fitting, tuning, and calibration work before opening test-result tables. Do not inspect test results early or use them to change the frozen protocol. The feature plan and matrix are versioned at v1.0.

The COCOMO81 rights clarification request remains a draft and has not been sent.

## Section 11 scope decision and plan lock

**Decision date:** 2026-12-05
**Decision status:** Approved by user after the standard test results had been inspected; plan-locked and descriptive, not prospective preregistration.

- Run the China training-data availability experiment on `CHN-R1` only (`AFP`). Exclude `CHN-R2`, `CHN-S1a`, and `CHN-S1b` so fit-fraction effects are not mixed with changing feature representations.
- Retain ten outer seeds (1001-1010), each with a full proper-fit pool as the reference and 75%, 50%, and 25% proper-fit subsets, ten subsampling seeds per reduced fraction, sampled without replacement.
- Reuse the existing standard CHN-R1 full-pool runs as the reference only after verifying source and panel-config hashes, all fit/calibration/test row positions and IDs for each outer seed, and the complete model/target-scale prediction and metric combinations.
- Keep calibration and test projects fixed within each outer repetition; use floor counts with a minimum of two fit rows. This yields 300 reduced training subsets. Do not duplicate full-pool runs.
- Preserve all existing outputs and do not clip or discard extreme finite `log1p` predictions. The prior exact-split diagnostic refits reproduced the CHN-R1 Linear/Ridge values and identified AFP extrapolation beyond the fit range (Project 435 AFP=17,518; fit range 9-3,471; leverage 3.50).
- Report all training-size results descriptively. Do not calculate p-values or significance claims for this experiment.

## Primary paired-comparison family and post hoc analysis lock

**Decision date:** 2026-12-05
**Decision status:** Adopted by user after standard test results were inspected. Report only as **post hoc, familywise-adjusted inference**, not prospective preregistration or untouched confirmatory evidence.

- Endpoint: held-out absolute error / MAE, and only for CHN-R1, NASA-R1, and DES-R1, analysed independently in native effort units.
- Family: 25 hypotheses per primary panel, one global family of 75: all ten pairwise estimator-class contrasts on raw target, all ten on `log1p` target, and five within-estimator raw-versus-`log1p` contrasts. Keep median raw and median `log1p` as separate configurations.
- Pairing: same outer test partitions; compute each project's absolute error on each held-out appearance, then average within project/configuration. Use only projects with complete paired losses. Record project counts and any missing/failed predictions; do not silently remove a failed run.
- Inference: two-sided Wilcoxon signed-rank test on project-level paired losses; report zero-difference handling and tie handling. Report mean/median loss difference A−B, with positive values favoring B, and a 95% percentile paired-project bootstrap interval from 2,000 resamples using shared sampled project indices for both configurations.
- Bootstrap seed rule, fixed before this analysis: `20261205 + family_order` (family order 1–75); record the seed on every result row.
- Multiplicity: one Holm step-down adjustment over all 75 unadjusted p-values at familywise `alpha=0.05`. Do not split Holm adjustment by dataset.
- Descriptive-only scope: all secondary panels, China training fractions, interval methods/metrics, feature importance, RMSE, MdAE, and R-squared. No hypotheses may be added after seeing these results without another dated amendment.
- The enumerated family is 75 hypotheses, correcting the earlier draft's erroneous “72-test” reference.
