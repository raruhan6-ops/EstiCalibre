# Protocol v0.5 Execution Review

**Review date:** 2026-12-05  
**Scope:** 11 approved retrospective panels; China, NASA93, and Desharnais.  
**Run artifacts:** `outputs/experiments/` (git-ignored; preserve the run folders with the analysis workspace).

## Execution and artifact audit

The frozen batch exited successfully with exit code 0. All 11 approved panel IDs have a run folder and the complete expected artifact set: manifests, split indices, predictions, point and interval metrics, interval bounds, feature importance and rank summaries, fit details, data-quality and dataset-validation reports, row-filter and sentinel reports, and artifact index.

Across the runs there are 1,100 point-metric rows (11 panels × 10 outer seeds × 5 models × 2 target scales), 2,640 interval-metric rows, 125,760 interval records, and 52,400 test predictions. Point metrics, core interval metrics, predictions, and interval bounds are finite; no interval has its lower endpoint above its upper endpoint; prediction keys are unique within panel, seed, model, target scale, and row ID. Source SHA-256 values and configuration SHA-256 values match the files referenced by each manifest. The manifests record protocol 0.5, retrospective analysis, approved panel status, and `strict_ex_ante_approved: false`.

The Desharnais row handling matches the frozen plan: DES-S1-CC drops four incomplete projects and analyzes 77 rows; DES-S1-IMP keeps all 81 rows. All other panels retain their expected source rows (China 499, NASA93 93, Desharnais 81).

The runner emitted NumPy masked-array `invalid value encountered in cast` warnings while writing artifacts. The run nevertheless exited successfully, and the audited point metrics, core interval metrics, predictions, and interval endpoints contain no missing or non-finite values. The 440 missing interval-threshold entries are limited to ordinary-quantile and CQR rows, for which the split-conformal threshold field does not apply; split-conformal threshold entries are present.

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

1. The frozen protocol describes paired project-level MAE differences, 2,000 paired bootstrap resamples, Wilcoxon tests, and Holm adjustment, but it does not enumerate the confirmatory contrast family (which model pairs, whether raw and `log1p` are separate families, or the Holm adjustment scope). No inferential p-values or adjusted p-values are reported here. Any confirmatory inference must follow a written, outcome-independent definition of that family; absent that, keep the pairwise summaries descriptive.
2. Review importance-rank stability, fit details, and data-quality findings across all panels before writing substantive conclusions. Feature importance is associational and may be unstable with correlated features.
3. Add a repository revision or source snapshot identifier for reproducibility. The manifests' `git_revision` is null because the runner does not capture the repository revision; this batch ran with uncommitted workspace changes. Config and dataset hashes are recorded and verified, but they do not identify the full source-code state.
4. COCOMO81 rights clearance and DES-S2 remain excluded. Kitchenham remains on hold; ISBSG remains deferred. Strict ex-ante approvals remain zero.

No protocol settings were changed after opening the test-result artifacts.
