# Study 2 Gate 6: Post-hoc Descriptive Analysis

**Date:** 2026-12-06
**Source:** full run `study2-sip-v1-full-20261206T143857594695Z` (commit `86180a9`, protocol v1.0 locked). Primary predictions only, n = 1,808.
**Status:** **post-hoc and descriptive. None of this is prespecified.** No model was refitted, and no locked result or decision changes. The primary conclusion stands as recorded in `gate5_results_record.md`: no demonstrated difference between C and A\*.

> **Data attribution.** SiP Task Effort Estimation, 2019, Dr Stephen Cullum / Software in Partnership Limited. Licensed under CC BY-NC-ND 4.0. <https://github.com/Derek-Jones/SiP_dataset>; Jones & Cullum (2019), arXiv:1901.01621.
> All tables and figures are aggregates. Cells with fewer than 30 tasks are suppressed.

**How to read this.**
- The subgroup confidence intervals below come from about 30 unplanned comparisons with no multiplicity adjustment. A few will exclude 0 by chance.
- Treat every finding here as a hypothesis for a future locked study, not as evidence.

## 1. Method

- **Code:** `src/effort_estimation/study2/posthoc.py` (tables) and `posthoc_figures.py` (figures), tested in `tests/study2/test_study2_posthoc.py`.
- **Inputs:** the full run's `predictions.csv`, `model_selection.json` and `permutation_importance.csv`. `Category` and `SubCategory` are joined from the hash-verified SiP files.
- **Outputs:** in `docs/research/study2/gate6/`, with hashes in `posthoc_manifest.json`.
- **Task-size bins** use the developer's estimate (≤1, 1–2, 2–4, 4–8, 8–16, >16 h). The estimate is known when the prediction is made, so the bins are usable in practice. Binning on actual hours would not be.
- **Paired differences** AE_A\* − AE_C use the protocol's year-stratified bootstrap (10,000 resamples, seed 20261206).
- **Run command:**
  ```
  python -m effort_estimation.study2.posthoc --full-run <full run dir> --out docs/research/study2/gate6
  ```
  It was run with system Python 3.13 (pandas 2.2.3, matplotlib 3.10.8). The overall MAE and pooled coverage it reproduces match the full run exactly, and a test checks this.

## 2. Findings

### 2.1 Large tasks dominate the error

| Estimate bin | n | Share of tasks | Share of total AE (A\*) | MAE A | MAE A\* | MAE C | AE_A\* − AE_C, 95% CI |
|---|---|---|---|---|---|---|---|
| ≤1 h | 515 | 28% | 3% | 0.44 | 0.47 | 0.47 | −0.00 [−0.02, 0.01] |
| 1–2 h | 321 | 18% | 3% | 0.71 | 0.73 | 0.79 | −0.07 [−0.11, −0.03] |
| 2–4 h | 408 | 23% | 8% | 1.38 | 1.53 | 1.52 | +0.01 [−0.03, 0.05] |
| 4–8 h | 220 | 12% | 10% | 3.34 | 3.56 | 3.52 | +0.04 [−0.06, 0.14] |
| 8–16 h | 112 | 6% | 10% | 6.76 | 7.00 | 7.08 | −0.07 [−0.39, 0.24] |
| >16 h | 232 | 13% | **65%** | 25.16 | 21.18 | 21.46 | −0.28 [−1.94, 1.43] |

- Tasks estimated above 16 h make up 13% of the test set but 65% of all absolute error, for both A\* and C.
- Every condition's MAE is therefore mostly a statement about large tasks.
- The overall null is the same in every size bin: C's gain over A\* is near zero throughout ([Figure 1](gate6/fig1_error_by_estimate_bin.png)).
- On tasks up to 16 h, the raw estimate A has the lowest MAE. A\* and C beat it only on tasks above 16 h, where they shrink large estimates.

### 2.2 Over a third of tasks are recorded at exactly their estimate

| Estimate bin | ≤1 h | 1–2 h | 2–4 h | 4–8 h | 8–16 h | >16 h | All test tasks |
|---|---|---|---|---|---|---|---|
| Actual = estimate (share) | 45% | 53% | 43% | 30% | 4% | 1% | 36% |

- **Across the population:** the share is 37.5% over all 8,023 tasks, and every estimate year from 2004 to 2014 lies between 25% and 50%.
- **Effect on error metrics:** this explains why the raw estimate has the lowest median error and log error. Any model that adjusts the estimate moves these exact-match tasks off their recorded value, and pays for it in median error.
- **Two readings,** which these data cannot separate:
  - genuinely accurate small-task estimates; or
  - a recording practice, with time booked to match the estimate.
- **Implication:** if the second reading is true, accuracy on small tasks is overstated for every condition, and most of all for A.
- **What this record does:** it is recorded here as a data-quality caveat for Paper B. It is not used to change any analysis.

### 2.3 Size-dependent bias that one log-linear correction cannot capture

| Estimate bin | Actual ÷ estimate: geometric mean | Median | IQR | A\* ÷ estimate (median) | C ÷ estimate (median) |
|---|---|---|---|---|---|
| ≤1 h | 1.10 | 1.00 | 0.83–1.25 | 1.06 | 1.09 |
| 1–2 h | 1.08 | 1.00 | 1.00–1.13 | 0.98 | 1.05 |
| 2–4 h | 1.08 | 1.00 | 1.00–1.28 | 0.92 | 1.03 |
| 4–8 h | 0.95 | 1.00 | 0.73–1.14 | 0.85 | 0.93 |
| 8–16 h | 0.85 | 0.98 | 0.66–1.36 | 0.78 | 0.86 |
| >16 h | 0.55 | 0.77 | 0.34–1.17 | 0.71 | 0.64 |

- **What the bias looks like:** small tasks overrun their estimate by about 8–10% on the geometric mean. Tasks above 16 h finish in about 55% of the estimated hours ([Figure 4](gate6/fig4_calibration_by_estimate_bin.png)).
- **How A\* handles it:** A\* is a single straight line on the log scale.
  - Its slope is 0.885–0.890 in every year, and its intercept is 0.04–0.06.
  - So it shrinks every estimate above about 1.5 h. That over-corrects 2–8 h tasks (0.85–0.92 against an observed 0.95–1.08) and under-corrects tasks above 16 h (0.71 against 0.55).
- **How C handles it:** C follows the observed pattern more closely in every bin, but this did not turn into a lower MAE.
- **Hypothesis for future work, not a finding:** a non-linear calibration of the estimate alone, such as piecewise or isotonic on log estimate, might beat both A\* and C. Testing it would need a new locked protocol on data not yet used for this purpose.

### 2.4 Interval coverage depends strongly on task size

Split-conformal intervals have a constant width on the log scale. They reach nominal coverage when pooled (§5.3 of the Gate 5 record) by **over-covering small tasks and under-covering large ones** ([Figure 2](gate6/fig2_coverage_by_estimate_bin.png)):

| Estimate bin | 80% A\* SC | 80% C SC | 80% A\* CQR | 80% C CQR | 90% A\* SC | 90% C SC | 90% A\* CQR | 90% C CQR |
|---|---|---|---|---|---|---|---|---|
| ≤1 h | 0.85 | 0.86 | 0.76 | 0.80 | 0.94 | 0.95 | 0.88 | 0.89 |
| 1–2 h | 0.87 | 0.89 | 0.84 | 0.81 | 0.95 | 0.97 | 0.94 | 0.90 |
| 2–4 h | 0.82 | 0.83 | 0.82 | 0.83 | 0.92 | 0.93 | 0.92 | 0.92 |
| 4–8 h | 0.81 | 0.81 | 0.87 | 0.86 | 0.94 | 0.93 | 0.95 | 0.95 |
| 8–16 h | 0.74 | 0.71 | 0.87 | 0.86 | 0.89 | 0.86 | 0.91 | 0.92 |
| >16 h | **0.62** | **0.61** | 0.75 | 0.78 | **0.74** | **0.72** | 0.87 | 0.87 |

SC = split conformal; CQR = conformalised quantile regression; both on the log scale.

- **Large tasks:** for tasks above 16 h, the nominal 80% split-conformal interval covers only about 61% of actuals. Misses fall on both sides: for A\*, 14% lie above the interval and 25% below it.
- **CQR:** its width adapts to task size, which removes most of the size dependence for A\* and C. Above 16 h it reaches 0.75–0.78 at the 80% level and 0.87 at the 90% level.
- **The trade-off:** CQR's pooled intervals are wider in hours (Gate 5 §5.3), because the extra width goes to large tasks. It also under-covers small tasks (≤1 h, A\* at 80%: 0.76).
- **B:** its coverage spreads most widely across sizes. Above 16 h it covers 0.42 at the 80% level.

**Other groupings** (80% split conformal, A\* / C):

| Group | n | PICP A\* | PICP C | CQR PICP A\* | CQR PICP C |
|---|---|---|---|---|---|
| Seen project | 1,318 | 0.84 | 0.84 | 0.83 | 0.83 |
| Unseen project | 490 | **0.72** | **0.72** | 0.74 | 0.78 |
| Development | 910 | 0.76 | 0.76 | 0.76 | 0.79 |
| Management | 663 | 0.85 | 0.86 | 0.85 | 0.85 |
| Operational | 235 | 0.87 | 0.87 | 0.87 | 0.86 |

- **Unseen projects and Development tasks** are under-covered by every method. Both groups contain more large tasks (estimate above 16 h: 22% of unseen-project tasks against 9% of seen; 17% of Development tasks against 7–10% for the other categories), so these patterns overlap with the size effect and are not independent of it.
- **By year,** coverage dips in 2012 for every condition ([Figure 3](gate6/fig3_coverage_by_year.png)). 2012 also has the highest share of unseen-project test tasks (51%; see the Gate 5 record).

### 2.5 Subgroups (descriptive; many comparisons)

AE_A\* − AE_C (h), year-stratified 95% CI; positive favours C. Only groups with n ≥ 30 are shown; nine small SubCategories were suppressed.

| Group | n | d̄ | 95% CI |
|---|---|---|---|
| 2010 | 419 | −0.46 | [−1.00, −0.08] |
| 2011 | 424 | −0.07 | [−0.22, 0.06] |
| 2012 | 321 | +0.56 | [−0.19, 1.45] |
| 2013 | 361 | +0.05 | [−0.47, 0.66] |
| 2014 | 283 | −0.21 | [−0.47, −0.00] |
| Seen / unseen project | 1,318 / 490 | +0.01 / −0.20 | [−0.21, 0.27] / [−0.74, 0.26] |
| Development / Management / Operational | 910 / 663 / 235 | −0.03 / −0.02 / −0.20 | all CIs include 0 |
| SubCategory: Support | 348 | +0.37 | [0.04, 0.70] |
| SubCategory: Progress Meeting | 33 | +0.31 | [0.19, 0.42] |
| SubCategory: General Documentation | 130 | −0.48 | [−0.87, −0.09] |
| Other 11 SubCategories (n ≥ 30) | 33–283 | −0.88 to +0.53 | all CIs include 0 |

- **Signs are mixed:** C does worse in 2010 and 2014 and better in 2012. The sign also differs across subgroups, with no consistent pattern.
- **Expected by chance:** with about 30 intervals (§2.1 and this table), 1–2 that exclude 0 would be expected even if there were no real differences. Six do: five in this table (2010, the borderline 2014, and three SubCategories) plus the 1–2 h bin in §2.1, which favours A\*.
- **Conclusion:** there is no evidence of a subgroup where C reliably beats A\*.

### 2.6 Explainability

- **C** depends almost entirely on the estimate ([Figure 5](gate6/fig5_permutation_importance.png); note the different x-axis scales). Shuffling it raises MAE by 3.4–4.9 h depending on year. The next input, SubCategory, adds at most 0.28 h.
- **B,** without the estimate, relies on SubCategory, AssignedToID and RaisedByID, at 0.1–0.5 h each. Its MAE is still about 2 h worse.
- These are descriptive associations, not causes.

## 3. What this means for Paper B and the prototype

1. **Headline unchanged.** Adding task metadata to a bias-corrected estimate gives no demonstrated gain. This holds in every size bin and every main subgroup.
2. **The open problem is large tasks.** They carry about two-thirds of the error. All conditions under-cover them with constant-width intervals, and a single log-linear correction mis-shrinks them.
3. **Prototype recommendation:**
   - **Interval:** use CQR around the calibrated estimate, not plain split conformal. Pooled coverage is similar, but conditional coverage on large tasks is much better (about 0.87 against 0.72 at the 90% level).
   - **Point estimate:** stays A\*.
   - **Warnings:** show one when the estimate exceeds 16 h, since coverage is weaker there, and one for projects with no history.
4. **Data caveat for Paper B.** The 36–38% share of exact matches between actual and estimate must be disclosed, with both readings. If it reflects recording practice, small-task accuracy is overstated for all conditions.
5. **Future locked study (hypothesis only).** Test a non-linear estimate calibration, and size-conditional or Mondrian conformal intervals by estimate bin. It would need a new protocol and either a later SiP extract or a different dataset, because these data have now been seen for this purpose.

## 4. Files

| File | Content |
|---|---|
| `gate6/error_by_group.csv` | MAE, MdAE, P90 AE, mean absolute log error, share off by more than 2× and 5×, share underestimated, top-5% share of AE; per group and condition; AE_A\* − AE_C with CI |
| `gate6/coverage_by_group.csv` | PICP, share above and below the interval, MPIW, median width ÷ estimate; per group, condition, method and level (split conformal and CQR) |
| `gate6/calibration_by_estimate_bin.csv` | Actual ÷ estimate ratio summaries; share of actual = estimate; A\* and C ratios |
| `gate6/a_star_coefficients.csv` | A\* intercept and slope per test year; selected B and C learners |
| `gate6/importance_summary.csv` | Permutation importance mean and range over test years |
| `gate6/fig1`–`fig5` | Figures 1–5 (PNG, 200 dpi) |
| `gate6/posthoc_manifest.json` | Source run, fingerprint, settings, output hashes |
