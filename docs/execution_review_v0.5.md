# Protocol v0.5 Execution Review

**Review date:** 2026-12-05  
**Scope:** 11 approved retrospective panels; China, NASA93, and Desharnais; completed CHN-R1 Section 11 and primary-panel paired analysis.
**Run artifacts:** `outputs/experiments/` (git-ignored; preserve the run folders with the analysis workspace).

## Execution and artifact audit

The standard model batch exited successfully with exit code 0. All 11 approved panel IDs have a run folder and the complete expected standard-run artifact set: manifests, split indices, predictions, point and interval metrics, interval bounds, feature importance and rank summaries, fit details, data-quality and dataset-validation reports, row-filter and sentinel reports, and artifact index. The subsequent China Section 11 data-availability experiment is also complete for the user-approved CHN-R1-only scope; its 300 reduced subsets and descriptive summaries are reported in [`results/china_training_availability_v0.5.md`](results/china_training_availability_v0.5.md).

Across the runs there are 1,100 point-metric rows (11 panels × 10 outer seeds × 5 models × 2 target scales), 2,640 interval-metric rows, 125,760 interval records, and 52,400 test predictions. Point metrics, core interval metrics, predictions, and interval bounds are finite; no interval has its lower endpoint above its upper endpoint; prediction keys are unique within panel, seed, model, target scale, and row ID. Source SHA-256 values and configuration SHA-256 values match the files referenced by each manifest. The manifests record protocol 0.5, retrospective analysis, approved panel status, and `strict_ex_ante_approved: false`.

The Desharnais row handling matches the frozen plan: DES-S1-CC drops four incomplete projects and analyzes 77 rows; DES-S1-IMP keeps all 81 rows. All other panels retain their expected source rows (China 499, NASA93 93, Desharnais 81).

The runner emitted NumPy masked-array `invalid value encountered in cast` warnings while writing artifacts. The run nevertheless exited successfully, and the audited point metrics, core interval metrics, predictions, and interval endpoints contain no missing or non-finite values. The 440 missing interval-threshold entries are limited to ordinary-quantile and CQR rows, for which the split-conformal threshold field does not apply; split-conformal threshold entries are present.

The subsequent detailed review independently reproduced several severe finite predictions from `log1p` Linear/Ridge fits on their saved splits. Their test projects have extreme out-of-training-range predictors and high leverage. See [`post_run_audit_v0.5.md`](post_run_audit_v0.5.md) for exact examples, diagnostic refit results, importance-stability review, data-quality summaries, and remaining actions. The supplied 44-row importance summary matches the local rank and pair-correlation artifacts.

The user later plan-locked a 75-hypothesis primary-panel MAE family after inspecting the test results. All expected prediction records were present and finite; project-level pairing passed with `N=443` (CHN-R1), `N=80` (NASA-R1), and `N=74` (DES-R1). One global Holm adjustment retained 32/75 hypotheses at `alpha=0.05`. This is post hoc, familywise-adjusted inference. See [the paired-inference report](results/primary_paired_inference_v0.5.md) and [the full results table](results/paired_primary_75_results_v0.5.csv).

## Descriptive outcome snapshot

The table gives the model with the lowest median test MAE over the ten outer splits for each panel and target scale. These are descriptive results; they are not a claim of statistical superiority.

| Panel | Raw effort: lowest median MAE | `log1p`: lowest median MAE |
|---|---:|---:|
| CHN-R1 | Random Forest, 2660.9 | Random Forest, 2506.9 |
| CHN-R2 | Random Forest, 2637.2 | Random Forest, 2538.3 |
| CHN-S1a | Random Forest, 2604.9 | Random Forest, 2474.5 |
| CHN-S1b | Linear, 2580.9 | Random Forest, 2504.1 |
| DES-R1 | Ridge, 1855.6 | Linear, 1637.6 |
| DES-R2 | Gradient Boosting, 1827.7 | Linear, 1679.1 |
| DES-S1-CC | Random Forest, 1813.9 | Linear, 1649.1 |
| DES-S1-IMP | Linear, 1997.3 | Linear, 1688.6 |
| NASA-R1 | Ridge, 387.8 | Gradient Boosting, 347.3 |
| NASA-S1 | Ridge, 373.4 | Gradient Boosting, 338.3 |
| NASA-S2 | Ridge, 520.4 | Random Forest, 432.1 |

Median empirical interval coverage across all model/panel/split rows was 0.81 for nominal 80% and 0.92 for nominal 90% split-conformal intervals. Coverage varies substantially by panel and method, especially on the smaller NASA93 and Desharnais test sets; the observed minima can be as low as 0.263 for NASA93 (19 test projects). Treat these as retrospective held-out results, not guarantees of conditional or future-population coverage.

## Remaining analysis and interpretation gates

1. Preserve the post hoc timing disclosure for the paired inference. Holm controls multiplicity within the fixed 75-test family but does not remove result-informed analysis risk. No hypotheses may be added without a further dated amendment.
2. Preserve and disclose the extreme `log1p` Linear/Ridge predictions in both standard and reduced-fit runs. Do not clip or alter outputs. Exact-split refits and subset leverage diagnostics support high-leverage extrapolation as the mechanism.
3. Importance stability and data-quality diagnostics have now been reviewed; details and limitations are in `post_run_audit_v0.5.md`. Fit-detail records still omit CV scores/fold counts/full candidate results/per-fit warning logs. Historical standard-run manifests have null Git revisions; do not backfill them. The Section 11 run records its actual commit and dirty-tree provenance.
4. Keep COCOMO81 and DES-S2 excluded. Kitchenham remains on hold and ISBSG deferred.

No standard-panel model, feature, or tuning setting changed after the test-result artifacts were opened. The Section 11 panel scope was later clarified by a dated, descriptive plan lock, as recorded in `EstiCalibre_Protocol_v0.5_Decision_Log.md`.
