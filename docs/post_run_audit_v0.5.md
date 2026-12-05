# EstiCalibre v0.5 Post-Run Audit

**Review date:** 2026-12-05
**Scope reviewed:** standard 11-panel retrospective model batch, completed China Section 11 experiment, post hoc primary-panel paired inference, local run artifacts, and supplied post-run summaries.
**Disposition:** the user-directed core analyses are complete. The paired inference is post hoc and familywise-adjusted, not prospective preregistration or untouched confirmatory evidence.

## Executive summary

- All 11 approved feature panels completed their standard point-model, tuning, calibration, and held-out scoring runs.
- The saved standard-run artifacts have 10 outer splits per panel, with non-overlapping fit/calibration/test partitions and the expected sample counts. The importance-stability summary supplied for review has 44 rows and matches the local run-level importance summaries and rank-correlation files.
- Severe but finite predictions occur in `log1p` Linear and Ridge fits on China and NASA93. Exact-split diagnostic refits reproduced the saved predictions. Affected projects lie well outside the training feature range, supporting high-leverage extrapolation after inverse transformation. The original predictions and metrics remain unchanged.
- The China Section 11 experiment is complete under a dated, user-approved plan lock: CHN-R1 (`AFP`) only, all results descriptive. The 300 reduced subsets use the existing full-pool reference after source/configuration/split/output identity checks. All fit sizes and fixed test/calibration memberships passed review. See the detailed [Section 11 report](results/china_training_availability_v0.5.md) and its point/interval summaries.
- The reduced-fit experiment produced more extreme but finite `log1p` Linear/Ridge extrapolations: 217 predictions were at least `1e9` hours, 85 at least `1e12`, and the maximum was `3.574e19` hours. Project 435 remains far outside reduced-subset AFP ranges. Original standard outputs and all new predictions remain unmodified; no upper cap was applied.
- The user formally adopted a 75-test held-out MAE family after standard test results were inspected. Prediction completeness and pairing audits passed; global Holm adjustment retained 32/75 hypotheses at `alpha=0.05`. Results are explicitly post hoc, familywise-adjusted inference. See [the paired-inference report](results/primary_paired_inference_v0.5.md), [all 75 results](results/paired_primary_75_results_v0.5.csv), and [the input audit](results/paired_primary_input_audit_v0.5.json).
- Fit-detail files preserve selected parameters but omit CV scores, realized fold counts, full candidate tables, and a per-fit warning ledger. Historical Git revisions remain uncaptured.

## Standard batch and split audit

The 11 run folders contain 1,100 point-metric rows, 1,100 fit-detail entries, 2,640 interval-metric rows, 125,760 interval records, and 52,400 held-out predictions. Source and config hashes in the manifests match the local files; manifests retain retrospective approval and `strict_ex_ante_approved: false`.

| Dataset / panel group | Fit | Calibration | Test | Analysis rows |
|---|---:|---:|---:|---:|
| China (four panels) | 299 | 100 | 100 | 499 |
| NASA93 (three panels) | 55 | 19 | 19 | 93 |
| Desharnais full-row panels | 48 | 16 | 17 | 81 |
| DES-S1-CC | 45 | 16 | 16 | 77 |

Each panel has ten splits. The saved row-position sets are disjoint within every split, and the sizes are stable across seeds. Desharnais `-1` experience values produce five missing cells in four projects; DES-S1-CC excludes those four projects, while DES-S1-IMP retains and imputes within each fit pipeline.

## Numerical stability: `log1p` linear extrapolation

The key affected predictions were verified in the saved tables and reproduced by fitting the same estimator on the saved fit rows with the stored configuration and selected parameters. The replay is diagnostic only; it does not replace or alter any original run artifact.

| Panel | Model | Seed | Project | Actual effort | Saved prediction | Training-range evidence |
|---|---|---:|---:|---:|---:|---|
| CHN-R1 | Linear | 1004 | 435 | 54,620 hours | 1.554e13 hours | AFP 17,518; fit range 9-3,471; leverage 3.50 |
| CHN-R1 | Ridge | 1004 | 435 | 54,620 hours | 7.387e12 hours | AFP 17,518; fit range 9-3,471; leverage 3.50 |
| CHN-S1a | Linear | 1004 | 435 | 54,620 hours | 1.566e15 hours | AFP 17,518 vs fit max 3,471; Added 13,580 vs fit max 3,155; leverage 9.70 |
| NASA-R1 | Linear | 1001 | 59 | 4,560 person-months | 1.486e11 person-months | standardized `equivphyskloc` 10.705 vs fit max 3.339; leverage 73.99 |
| NASA-S1 | Linear | 1001 | 59 | 4,560 person-months | 9.563e14 person-months | standardized `equivphyskloc` 10.705 vs fit max 3.339; leverage 122.97 |
| NASA-S2 | Linear | 1003 | 59 | 4,560 person-months | 1.731e11 person-months | rare/high-leverage categorical combination; leverage 132.37 |

For these cases, the model predicts on the `log1p` scale and then applies `expm1`. Examples include transformed predictions of 30.375 for CHN-R1, 34.987 for CHN-S1a, and 34.494 for NASA-S1, far above the maximum transformed fit targets (about 10.676 for China and 7.660 for NASA93). The exact source of every coefficient contribution is not fully decomposed, but the out-of-range inputs and leverage values show that the behavior is reproducible linear extrapolation rather than a serialization mismatch.

The frozen protocol requires nonnegative clipping; it does not authorize an upper cap. Do not clip these positive predictions, remove projects, or revise the transform/model grid silently. Keep the original outputs and disclose the instability. Any changed handling or rerun requires a dated protocol amendment and separate run IDs.

## Feature-importance stability

The supplied [`EstiCalibre_Importance_Stability_Summary_v0.5.csv`](results/EstiCalibre_Importance_Stability_Summary_v0.5.csv) has 44 rows. Its panel/model/transform summaries were compared with all local `importance_rank_summary.csv` and `importance_rank_pairs.csv` files; keys and numeric summary fields match within CSV precision.

- **CHN-R1:** the single-feature AFP ranking is necessarily trivial.
- **CHN-R2:** component-field rankings are moderately variable; some split-pair correlations are negative.
- **CHN-S1a:** AFP is consistently top-ranked.
- **CHN-S1b:** Added commonly ranks first, while the remaining ordering is less stable.
- **NASA-R1 and NASA-S1:** `equivphyskloc` is consistently top-ranked; lower ranks vary.
- **NASA-S2:** rankings are least stable among the NASA panels after removing `equivphyskloc`.
- **DES-R1, DES-S1-CC, and DES-S1-IMP:** `PointsNonAdjust` is consistently top-ranked.
- **DES-R2:** the leading component changes between `Entities` and `Transactions` across settings.

Importance is model-specific and associational, not causal. Correlated or substitutable predictors can exchange importance. Do not pool values across datasets or use these held-out explanations to retune models.

## Data-quality review

No panel reports exact duplicate full rows. Equal-predictor groups and near-pair counts below are panel-feature diagnostics, not duplicate project claims. Near-pair counts use the diagnostic's heuristic mixed-type threshold (`distance <= 0.05`). IQR flags are review prompts; no rows were removed or winsorized.

| Panel | Rows | Missing cells | Equal-feature groups | Near pairs | Target IQR flags |
|---|---:|---:|---:|---:|---:|
| CHN-R1 | 499 | 0 | 96 | 7,261 | 54 |
| CHN-R2 | 499 | 0 | 0 | 164 | 54 |
| CHN-S1a | 499 | 0 | 3 | 3,219 | 54 |
| CHN-S1b | 499 | 0 | 0 | 98 | 54 |
| NASA-R1 | 93 | 0 | 1 | 136 | 10 |
| NASA-S1 | 93 | 0 | 1 | 98 | 10 |
| NASA-S2 | 93 | 0 | 15 | 0 | 10 |
| DES-R1 | 81 | 5 sentinels | 0 | 22 | 8 |
| DES-R2 | 81 | 5 sentinels | 0 | 1 | 8 |
| DES-S1-CC | 77 | 0 after filtering | 0 | 2 | 7 |
| DES-S1-IMP | 81 | 5 sentinels before imputation | 0 | 2 | 8 |

The constant China `Dev.Type` field is excluded from the approved panels. Predictor-vector duplicates and near pairs are especially numerous for the one-feature CHN-R1 panel; they do not establish duplicated project records. All diagnostic flags remain non-destructive.

## Fit-detail and reproducibility limitations

The 1,100 `fit_details.json` entries contain estimator, panel, seed, target transform, unit, exploratory flag, and selected `best_params`. They do not contain `GridSearchCV.best_score_`, realized fold count, full `cv_results_`, or structured per-fit warning/error records. The code uses negative MAE, `error_score="raise"`, and three inner folds for these standard fit sizes, but those per-fit facts cannot be reconstructed completely from the saved fit-detail entries alone.

All historical manifests have `git_revision: null`. Do not backfill a commit SHA. Source and configuration hashes, row IDs, split indices/counts, package versions, Python version, and platform are present. Future reruns should capture a full commit SHA, branch, clean-tree state, and a diff/source-snapshot hash when dirty; richer CV and warning logs should also be saved.

## Remaining v0.5 decisions

### China data-availability experiment

The user's 2026-12-05 decision resolves the scope: run CHN-R1 (`AFP`) only; do not combine the three secondary feature sensitivities with the primary training-size comparison. Retain ten outer seeds, the existing full proper-fit CHN-R1 runs as reference, and 75%, 50%, and 25% reduced subsets with ten subsamples each, sampled without replacement. Calibration and test memberships remain fixed within each outer repetition. This is a post-results plan-locked descriptive analysis, not a prospective preregistration; no significance tests are planned.

Before the new run, an identity gate verified the existing full-pool reference: the source and CHN-R1 config hashes match; all ten seeds have identical regenerated fit/calibration/test row positions and IDs; and all 100 expected seed/model/target-scale combinations have predictions and point metrics. The prior exact-split diagnostic investigation was rechecked: seed 1004 Project 435 has AFP 17,518 against a fit range of 9-3,471, with leverage 3.50; the saved Linear (`1.554e13`) and Ridge (`7.387e12`) predictions remain untouched.

The completed run has 100 conditions at each fit fraction (75%, 50%, 25%), with 224, 149, and 74 fit rows, respectively. It produced 3,000 point metric rows, 300,000 predictions, 7,200 interval-metric rows, and 720,000 interval records. All checked numeric outputs are finite; predictions are nonnegative; intervals are not crossed. Calibration/test membership is fixed within each outer seed and the fit samples are without replacement. The largest new prediction is Project 435, seed 1004, 25% fraction, subsample 7: `3.574e19` hours from `log1p` Linear. Its subset AFP range is 32–1,463 versus test AFP 17,518 (one-feature leverage 38.57). These remain finite high-leverage extrapolations and were retained without clipping. Descriptive metric and interval tables are in `docs/results/` and the full local artifact set is under `outputs/experiments/china_training_availability-china-2026-12-05T052742+0000/`.

The run manifest records the commit, branch, dirty-tree state, tracked-diff hash, source/config snapshot hash, dependency-file hashes, and hashes/identity of the full-pool reference. No historical run manifest was backfilled.

### Paired-comparison family

The user adopted the exact 75-test held-out MAE family on 2026-12-05: 25 hypotheses each for CHN-R1, NASA-R1, and DES-R1, comprising ten raw model-class pairs, ten `log1p` model-class pairs, and five within-estimator transform pairs. One Holm step-down adjustment was applied to all 75 two-sided Wilcoxon signed-rank p-values. The analysis used project-level mean absolute losses across held-out appearances, complete paired projects only, and 2,000 paired-project bootstrap resamples for each mean difference. The global Holm procedure rejected 32 hypotheses at `alpha=0.05` (CHN-R1: 16, NASA-R1: 12, DES-R1: 4).

Input audits found zero missing, duplicate, failed, or non-finite prediction records among expected test predictions. Complete paired samples were 443 China projects, 80 NASA93 projects, and 74 Desharnais projects; projects never appearing in any outer test set were counted and excluded. Zero differences were removed under Wilcox handling; tied nonzero absolute differences received average ranks. The CSV records per-contrast zero counts, tie counts, p-values, Holm values, paired N, mean/median difference, bootstrap interval, and seed. The complete method, timing disclosure, and limitations are in `docs/results/primary_paired_inference_v0.5.md`.

This family was locked after test-output inspection, so do not describe the p-values as prospectively preregistered or untouched confirmatory evidence. Holm adjustment addresses multiplicity within the declared family but not result-informed analytical choices. Secondary panels, training fractions, interval methods, feature importance, and other metrics remain descriptive.

## Action register

| Priority | Item | State | Next action |
|---|---|---|---|
| Complete | China fit-fraction experiment | CHN-R1 only; 300 reduced subsets audited | Keep its results descriptive and disclose high-leverage `log1p` tails. |
| High | Extreme `log1p` linear predictions | Reproduced; high-leverage extrapolation confirmed | Preserve original results, document affected runs, and decide whether a versioned sensitivity/rerun is warranted. |
| Complete | Paired inference | 75-hypothesis family audited; 32 global Holm rejections | Preserve post hoc timing disclosure; no family expansion without a further dated amendment. |
| High | Fit-detail trace | Selected parameters only | Retain limitation; record CV results/folds and per-fit warnings on future runs. |
| High | Historical source revision | Null in standard-run manifests | Do not backfill; current Section 11 run captures Git and dirty-tree provenance. |
| Medium | Data quality and importance | Reviewed; flags retained | Keep diagnostics descriptive and non-causal; no row removal. |
| Out of v0.5 | COCOMO81, DES-S2, Kitchenham, ISBSG | Excluded/held/deferred | Reassess only under the relevant evidence gates and a later protocol decision. |
