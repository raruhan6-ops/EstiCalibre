# Study 3 Gate 6: Post-hoc Descriptive Analysis

**Date:** 2026-12-09
**Source:** full run `study3-cesaw-v1-full-20261208T223401578949Z` (commit `e84fa5f`, protocol v1.0 with Amendments 1–2). Primary predictions, n = 51,729 person-task rows in 116 (project × quarter) clusters.
**Status:** **post-hoc and descriptive. None of this is prespecified.** No model was refitted, and no locked result changes. The Gate 5 conclusions stand (`gate5_full_run_results.md`): C beats A\* (primary), and the raw plan A beats C (key secondary).

> **Data attribution.** Nichols, W. R. (2019). *CESAW Project Data Fact sheets* [Data set]. Carnegie Mellon University. <https://doi.org/10.1184/R1/9922697.v1>, licensed under CC BY 4.0; with Jones, D. M., & Nichols, W. R. (2021), arXiv:2106.03679.
> All tables and figures are aggregates. Cells with fewer than 30 rows are suppressed.

**How to read this.**
- Over 150 subgroup intervals are reported here with no multiplicity adjustment. Some will exclude 0 by chance.
- With about 52,000 rows, even tiny differences have narrow intervals; within a subgroup the cluster count can be small (12–116), so percentile intervals there are less reliable.
- Treat every finding as a hypothesis for a future locked study, not as evidence.
- "Plan" means the recorded plan time, probably the tool's last-edited value (Gate 2 audit). Figures reuse Study 2's plotting code, so their axes say "developer estimate"; read it as "recorded plan".

## 1. Method

- **Code:** `src/effort_estimation/study3/posthoc.py`, tested in `tests/study3/test_study3_posthoc.py` (reproduces the full run's pooled MAE and primary contrast; checks suppression and that no row-level column is written). Figures use `study2/posthoc_figures.py` unchanged.
- **Inputs:** the full run's `predictions.csv`, `model_selection.json`, `permutation_importance.csv` and `training_size_point_metrics.csv`. Phase and process are joined by row ID from the hash-verified CESAW files.
- **Paired differences:** AE_A\* − AE_C and AE_A − AE_C (positive favours C), with the protocol's cluster bootstrap ((project × quarter) clusters resampled within quarter; 10,000 resamples, seed 20261207).
- **Plan bins** use the recorded plan (≤1, 1–2, 2–4, 4–8, 8–16, >16 h), as in Study 2.
- **Run commands:** tables with the run environment (Python 3.13.7, pandas 3.1.2); figures from the tables with system Python (matplotlib 3.10.8), because the run environment has no matplotlib and the older pandas cannot read CESAW's raw timestamps:
  ```
  python -m effort_estimation.study3.posthoc --full-run <full run dir> --out docs/research/study3/gate6 --no-figures
  python -m effort_estimation.study3.posthoc --out docs/research/study3/gate6 --figures-only
  ```

## 2. Findings

### 2.1 The plan's advantage over C grows with task size

| Plan bin | n | Share of rows | MAE A | MAE A\* | MAE B | MAE C | AE_A\* − AE_C | AE_A − AE_C |
|---|---|---|---|---|---|---|---|---|
| ≤1 h | 31,711 | 61% | 0.474 | 0.479 | 0.616 | 0.476 | +0.003 [−0.002, +0.008] | −0.002 [−0.009, +0.005] |
| 1–2 h | 8,484 | 16% | 1.283 | 1.316 | 1.414 | 1.293 | +0.023 [+0.005, +0.042] | −0.009 [−0.031, +0.012] |
| 2–4 h | 5,860 | 11% | 2.010 | 2.163 | 2.471 | 2.045 | +0.117 [+0.083, +0.153] | −0.035 [−0.077, +0.006] |
| 4–8 h | 3,531 | 7% | 3.322 | 3.838 | 4.595 | 3.452 | +0.386 [+0.310, +0.466] | −0.130 [−0.263, −0.014] |
| 8–16 h | 1,706 | 3% | 5.339 | 6.921 | 9.135 | 5.899 | +1.022 [+0.700, +1.302] | −0.560 [−0.780, −0.333] |
| >16 h | 437 | 1% | 8.766 | 14.580 | 21.448 | 12.900 | +1.680 [+0.938, +2.400] | −4.134 [−5.399, −2.770] |

- **Small tasks:** up to 4 h (88% of rows), A, A\* and C are within 0.04 h of each other, and C and A are indistinguishable.
- **Large tasks:** from 4 h up, A\* is clearly worst of the three, C recovers part of A\*'s loss, and the raw plan is best. Above 16 h, C's MAE is 4.1 h worse than the plan's ([Figure 1](gate6/fig1_error_by_estimate_bin.png)).
- Unlike SiP, error is not concentrated in large tasks: tasks above 16 h carry 6% of the plan's total absolute error (SiP: 65%).

### 2.2 Why recalibration hurts here: the models predict the geometric mean, the plan sits near the median

| Plan bin | Actual ÷ plan: median | IQR | Geometric mean | A\* ÷ plan (median) | C ÷ plan (median) | Actual = plan |
|---|---|---|---|---|---|---|
| ≤1 h | 1.00 | 0.53–1.59 | 0.93 | 0.86 | 0.86 | 9% |
| 1–2 h | 0.90 | 0.44–1.30 | 0.75 | 0.71 | 0.69 | 7% |
| 2–4 h | 0.90 | 0.45–1.26 | 0.73 | 0.64 | 0.68 | 6% |
| 4–8 h | 0.95 | 0.52–1.24 | 0.74 | 0.58 | 0.70 | 7% |
| 8–16 h | 0.97 | 0.55–1.16 | 0.73 | 0.52 | 0.73 | 10% |
| >16 h | 1.00 | 0.67–1.10 | 0.75 | 0.47 | 0.61 | 17% |
| All | 0.98 | 0.50–1.43 | 0.85 | 0.76 | 0.79 | 8.5% |

- **The plan is close to median-unbiased at every size.** The median actual ÷ plan is 0.90–1.00 in every bin ([Figure 4](gate6/fig4_calibration_by_estimate_bin.png)).
- **The ratio is left-skewed.** Many tasks finish far under plan (lower quartile about 0.5), so the geometric mean (about 0.73–0.75 above 1 h) lies well below the median.
- **A\* fits the geometric mean, with attenuation.** Its log-scale OLS predicts the mean log actual, which is below the median. Its slope is 0.81–0.93 (mean 0.85; intercept −0.51 to −0.22), so it shrinks large plans further: to 0.47 × plan above 16 h, where the median actual is 1.00 × plan. This is the pattern expected when the plan carries noise (regression attenuation), and it costs most in hours on large tasks.
- **C does the same, less strongly.** C is also trained on log hours and under-predicts large tasks (0.61 × plan above 16 h; 77% of those tasks are under-predicted by C, against 35% by the plan).
- **Contrast with SiP.** In SiP the median ratio was also 1.00 for small tasks, but large estimates really were overestimates (median 0.77 above 16 h), so shrinking large estimates helped there. The same model class corrects a real bias in SiP and invents one in CESAW.
- **Exact matches are rare:** 8.5% of CESAW rows have actual = plan (SiP: 36%), so the exact-match recording artefact of Study 2 is not what drives CESAW's result.
- **Hypothesis, not a finding:** a calibration that targets the conditional median in hours (for example, median regression of actual on plan), or one that is only applied when it beats the raw plan on the team's own history, might avoid this loss. Testing that needs a new locked protocol on data not yet used for this purpose.

### 2.3 Intervals: coverage is fairly flat across sizes; time and organisation matter more

80% intervals, empirical coverage (PICP). SC = split conformal; CQR = conformalised quantile regression; both on the log scale.

| Plan bin | A SC | A\* SC | A\* CQR | C SC | C CQR |
|---|---|---|---|---|---|
| ≤1 h | 0.78 | 0.78 | 0.79 | 0.77 | 0.77 |
| 1–2 h | 0.79 | 0.79 | 0.78 | 0.77 | 0.79 |
| 2–4 h | 0.79 | 0.79 | 0.77 | 0.78 | 0.77 |
| 4–8 h | 0.82 | 0.80 | 0.77 | 0.80 | 0.78 |
| 8–16 h | 0.84 | 0.83 | 0.77 | 0.82 | 0.79 |
| >16 h | 0.89 | 0.83 | **0.67** | 0.80 | 0.77 |

- **Split conformal** is roughly flat across sizes, slightly over-covering large tasks ([Figure 2](gate6/fig2_coverage_by_plan_bin.png)). This is the opposite of SiP, where it covered only about 61% of tasks above 16 h.
- **CQR** does not improve on split conformal here. It under-covers large tasks, most for A\* (0.67 above 16 h), and its misses above 16 h are mostly on the high side (C CQR: 19% above, 4% below), consistent with §2.2's downward bias. **The Study 2 recommendation to prefer CQR therefore does not replicate.**
- **By quarter,** C's 80% split-conformal coverage ranges from 0.63 (2012Q3) to 0.84 ([Figure 3](gate6/fig3_coverage_by_quarter.png)), so marginal coverage depends on how similar each quarter is to the one before.
- **By organisation** (C, 80% SC): A 0.80, B 0.84, C 0.72, D 0.75 ([Figure 6](gate6/fig6_coverage_by_organisation.png)). One pooled calibration set does not give each organisation its nominal coverage.
- **Unseen projects** are slightly under-covered (C SC 0.75 against 0.80 for seen projects).

### 2.4 Subgroups (descriptive; many comparisons)

Paired differences (h), 95% cluster CI; positive favours C.

| Group | n | Clusters | MAE A / A\* / C | AE_A\* − AE_C | AE_A − AE_C |
|---|---|---|---|---|---|
| Organisation A | 22,779 | 35 | 1.393 / 1.603 / 1.448 | +0.155 [+0.136, +0.177] | −0.056 [−0.069, −0.041] |
| Organisation B | 7,379 | 34 | 1.195 / 1.547 / 1.413 | +0.135 [+0.089, +0.184] | −0.218 [−0.285, −0.158] |
| Organisation C | 15,664 | 35 | 1.065 / 1.115 / 1.088 | +0.027 [−0.005, +0.062] | −0.023 [−0.055, +0.010] |
| Organisation D | 5,907 | 12 | 0.876 / 0.909 / 0.929 | −0.020 [−0.047, +0.007] | −0.053 [−0.095, −0.001] |
| Single-person items | 36,358 | 114 | 1.395 / 1.542 / 1.450 | +0.092 [+0.064, +0.121] | −0.056 [−0.085, −0.026] |
| Multi-person items | 15,371 | 97 | 0.760 / 0.957 / 0.859 | +0.097 [+0.067, +0.131] | −0.100 [−0.135, −0.070] |
| Seen projects | 26,810 | 43 | 1.290 / 1.456 / 1.335 | +0.122 [+0.096, +0.149] | −0.045 [−0.067, −0.019] |
| Unseen projects | 24,919 | 73 | 1.116 / 1.273 / 1.210 | +0.063 [+0.032, +0.098] | −0.095 [−0.131, −0.062] |

- **No subgroup where C beats the plan:** every point estimate of AE_A − AE_C is negative; in organisation C the interval includes 0.
- **C versus A\*:** C is ahead or level everywhere except organisation D, where the interval includes 0.
- **Process** largely repeats organisation (Process-A is organisation A; Process-D is organisation D); the TSP(SM) process (21,653 rows) shows the same pattern (+0.056 against A\*, −0.080 against A).
- **Phase** (58 phases with n ≥ 30): the sign of AE_A − AE_C varies (27 favour C, 31 favour A), and in inspection phases the plan is often much better (requirements inspection, MAE 0.25 for A against 0.36 for C). The phase intervals rest on few clusters and many comparisons, so this is not reported further.

### 2.5 Training-data availability and explainability

Pooled MAE over the six Q1 test quarters (training-size runs refit on a random subset of the fit set; mean over 5 seeds, range in brackets):

| Fit fraction | A | A\* | B | C |
|---|---|---|---|---|
| 100% (primary) | 1.167 | 1.308 | 1.625 | 1.249 |
| 75% | 1.167 | 1.308 [1.307, 1.309] | 1.627 [1.618, 1.640] | 1.224 [1.218, 1.230] |
| 50% | 1.167 | 1.306 [1.304, 1.308] | 1.627 [1.617, 1.640] | 1.237 [1.228, 1.259] |
| 25% | 1.167 | 1.309 [1.305, 1.313] | 1.642 [1.622, 1.653] | 1.244 [1.227, 1.270] |

- Neither A\* nor C gains from more history. C at 75% to 25% of the fit data is no worse, and slightly better, than C on all of it (the 100% row is a single run with the primary seed). The fit sets are already large (4,700–55,000 rows), so data volume is not what limits C.

**Permutation importance** (increase in test MAE when shuffled, hours; mean over the six Q1 origins, range in brackets; [Figure 5](gate6/fig5_permutation_importance.png)):
- **C:** log plan 1.06 [0.60, 1.60]; phase 0.10; person 0.03; everything else ≤ 0.01.
- **B:** phase 0.41 [0.12, 0.94]; person 0.03; everything else ≤ 0.01.
- As in SiP, C depends almost entirely on the plan, and the metadata adds little. These are associations, not causes.

## 3. Study 2 and Study 3 together

| | Study 2 (SiP) | Study 3 (CESAW) |
|---|---|---|
| Test rows, clusters | 1,808 tasks; 49 project × year | 51,729 person-task rows; 116 project × quarter |
| Timing class of the estimate | recorded no later than the start date | recorded plan, possibly revised |
| MAE A / A\* / B / C (h) | 4.62 / **4.19** / 6.23 / 4.24 | **1.21** / 1.37 / 1.69 / 1.27 |
| Primary C vs A\* | no demonstrated difference (−0.05 [−0.26, +0.18]) | C better (+0.09 [+0.07, +0.12]) |
| Key secondary C vs A | no demonstrated difference (+0.38 [−0.25, +1.22]) | **plan better** (−0.07 [−0.09, −0.05]) |
| B (no plan) vs plan | much worse | much worse |
| Best typical-task accuracy (MdAE / log error) | raw plan | raw plan on log error; C on MdAE by 0.01 h |
| Large-task behaviour | estimates above 16 h overrun the outcome (median ratio 0.77); shrinking helps | plans are median-unbiased at every size; shrinking hurts |
| Plan-based intervals | near nominal pooled; C's quantile intervals best interval score | slightly under nominal; C's CQR best interval score |
| Conditional coverage | split conformal under-covers large tasks; CQR fixes it | split conformal flat across sizes; CQR under-covers large tasks |

**What replicates across both datasets:**
1. **The plan carries nearly all the predictive information.** Without it (B), ML is much worse in both. With it, metadata adds little: C ≈ A\* in SiP, and in CESAW C's gain over A\* comes mostly from shrinking large plans less than A\* does (§2.2), not from metadata (importance in §2.5).
2. **Plan-based intervals are useful.** In both datasets, conformal intervals around the plan-based models are much narrower than intervals around the raw plan, with similar pooled coverage, and C's quantile-based intervals have the best interval scores.

**What does not replicate:**
3. **Whether recalibrating the plan helps depends on that dataset's bias pattern.** A single log-linear (A\*) or log-scale ML (C) correction helped in SiP's large tasks and hurt in CESAW's. A tool cannot assume one direction in advance.
4. **Which interval method gives the best conditional coverage** (CQR in SiP, split conformal in CESAW).

## 4. What this means for Paper B and the prototype

1. **Reframe the claim.** The two studies do not support "ML calibration improves on the plan". They support: (a) the recorded plan is the dominant predictor, and adding task metadata to it gives little or no gain; (b) a calibration step can help or hurt depending on the dataset's bias, so it must be validated on local history; (c) calibrated prediction intervals around the plan are the robust contribution.
2. **Report CESAW's primary result honestly.** C beats A\* as pre-registered, but the key secondary shows the raw plan beats both. Both must appear together, with the CESAW timing caveat (a revised plan favours A).
3. **Prototype recommendation (changes Study 2's):**
   - **Point estimate:** show the plan itself by default. Offer a calibrated estimate only when it beats the raw plan on that team's own history (rolling-origin check).
   - **Interval:** a conformal interval around the plan-based estimate, with the method chosen by checking conditional coverage on local history rather than fixed in advance; warn when a team or organisation has little calibration history.
4. **Hypotheses for a future locked study:** median-targeted calibration (§2.2); validation-gated selection between the plan and a calibration; Mondrian conformal intervals by organisation or plan bin. Study 4 (JOSSE) could test some of these under its own protocol, because it has not been used for this purpose.

## 5. Files

| File | Content |
|---|---|
| `gate6/error_by_group.csv` | MAE, MdAE, P90 AE, mean absolute log error, share off by more than 2× and 5×, share under-predicted, top-5% share of AE; per group and condition; AE_A\* − AE_C and AE_A − AE_C with cluster-bootstrap CIs |
| `gate6/coverage_by_group.csv` | PICP, share above and below, MPIW, median width ÷ plan; per group, condition, method and level |
| `gate6/calibration_by_plan_bin.csv` | Actual ÷ plan summaries; share actual = plan; A\* and C ratios |
| `gate6/a_star_coefficients.csv` | A\* intercept and slope per test quarter; selected B and C learners |
| `gate6/importance_summary.csv` | Permutation importance, mean and range over the Q1 origins |
| `gate6/training_size_summary.csv` | Pooled MAE over Q1 origins by fit fraction, mean and range over seeds |
| `gate6/fig1`–`fig6` | Figures (PNG, 200 dpi) |
| `gate6/posthoc_manifest.json` | Source run, fingerprint, settings, output hashes |
