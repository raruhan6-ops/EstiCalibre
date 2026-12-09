# Study 4 Gate 6: Post-hoc Descriptive Analysis

**Date:** 2026-12-09
**Source:** full run `study4-josse-v1-full-20261209T095506989931Z` (commit `1118da4`, protocol v1.0 with Amendment 1). Primary predictions for population P: n = 1,358 issues in 219 (project × test-year) clusters.
**Status:** **post-hoc and descriptive; none of this is prespecified.** No model was refitted, and no locked result changes. The Gate 5 conclusions stand (`gate5_full_run_results.md`):
- no demonstrated difference between C and A\* (primary);
- C, A\* and A_gate all beat the raw estimate (key secondaries).

> **Data attribution.** Alhamed, M., & Storer, T. (2022). JOSSE dataset. Zenodo. <https://doi.org/10.5281/zenodo.7022735>; described in *Evaluation of Context-Aware Language Models and Experts for Effort Estimation of Software Maintenance Issues*, ICSME 2022, <https://doi.org/10.1109/ICSME55016.2022.00020>.
> All tables and figures are aggregates. Cells with fewer than 30 issues are suppressed.

**How to read this.**
- About 100 subgroup intervals are reported here with no multiplicity adjustment, so some will exclude 0 by chance.
- Many subgroups have few clusters. Single years have 13–26 projects, so their percentile intervals are unstable.
- Treat every finding as a hypothesis, not as evidence.
- The figures reuse Study 2's plotting code, so their axes say "developer estimate". In JOSSE the estimator's identity is unknown; read it as "recorded original estimate".
- The figures show A, A\*, B and C. A_med equals A (Gate 5, §2), and A_gate is in the tables.

## 1. Method

**Code.** `src/effort_estimation/study4/posthoc.py`, tested in `tests/study4/test_study4_posthoc.py`. The test checks the four paired differences, suppression, that no issue-level column is written, and the per-origin model table.

**Inputs.**
- From the full run: `predictions.csv`, `model_selection.json`, `permutation_importance.csv` and `training_size_point_metrics.csv`.
- Issue type, priority and the sub-task flag are joined by issue ID from the hash-verified issue frame. The values are those at the cutoff for Class A, the same as the models used.

**Paired differences.** Positive favours the second condition:
- AE_A\* − AE_C;
- AE_A − AE_C;
- AE_A\* − AE_A_med;
- AE_A − AE_A_gate.

They use the protocol's cluster bootstrap: (project × test-year) clusters resampled within year, 10,000 resamples, seed 20261209.

**Commands.** Tables were made with the run environment; figures were drawn from the tables with system Python, because matplotlib is not installed in the run environment:
```
python -m effort_estimation.study4.posthoc --full-run <full run dir> --out docs/research/study4/gate6 --no-figures
python -m effort_estimation.study4.posthoc --out docs/research/study4/gate6 --figures-only
```

## 2. Findings

### 2.1 All of the gain over the raw estimate comes from estimates above 16 hours

| Estimate | n | MAE: A | MAE: A\* | MAE: B | MAE: C | A − C (95% CI) | A\* − C (95% CI) |
|---|---|---|---|---|---|---|---|
| ≤ 1 h | 293 | 1.24 | 1.26 | 2.57 | 1.30 | −0.06 [−0.10, −0.01] | −0.04 [−0.09, +0.01] |
| 1–2 h | 194 | 1.19 | 1.24 | 2.85 | 1.29 | −0.10 [−0.17, −0.00] | −0.05 [−0.12, +0.03] |
| 2–4 h | 232 | 3.20 | 3.24 | 3.85 | 3.20 | +0.00 [−0.08, +0.13] | +0.04 [−0.02, +0.10] |
| 4–8 h | 183 | 4.36 | 4.54 | 4.63 | 4.53 | −0.17 [−0.48, +0.24] | +0.01 [−0.19, +0.13] |
| 8–16 h | 132 | 6.26 | 7.05 | 8.88 | 6.89 | −0.63 [−1.57, +1.33] | +0.16 [−0.21, +0.33] |
| > 16 h | 324 | 52.17 | 32.53 | 34.08 | 31.45 | **+20.72 [+7.88, +36.81]** | +1.09 [−3.65, +5.33] |

**Estimates up to 16 h (about three-quarters of P):**
- The raw estimate is as accurate as any model, and slightly better than C in the two smallest bins.
- 28% of the issues logged exactly their estimate: 42% of those estimated at ≤ 1 h, and 14% of those above 16 h (`calibration_by_estimate_bin.csv`). For these issues no adjustment can help.

**Estimates above 16 h:**
- Logged time is usually far below the estimate. The median ratio of actual to estimate is 0.46 and the lower quartile 0.08.
- Every calibrated condition shrinks these estimates. A\*'s log slope is 0.80–0.83 at every origin (`origin_models.csv`).
- These issues produce the whole 4.8 h gain of C over A and the 4.6 h gain of A\* over A (Figure 1).

This is the same shape as Study 2: the raw estimate is best for small tasks, and calibration pays off on the large ones.

One open question is whether large JOSSE estimates were often left at a placeholder value, or logged time was incomplete. The data cannot tell these apart.

### 2.2 Apache drives both the gain and the interval under-coverage

| Family | n | MAE: A | A\* | B | C | A − C (95% CI) | 80% coverage (A\* / C, split conformal) |
|---|---|---|---|---|---|---|---|
| Apache | 760 | 21.33 | 13.15 | 13.57 | 12.81 | +8.51 [+2.92, +18.04] | 0.686 / 0.671 |
| JBoss | 598 | 6.11 | 6.13 | 8.27 | 5.96 | +0.15 [−0.58, +1.30] | 0.814 / 0.813 |

**JBoss:** the raw estimate needs no correction. A, A\* and C are within 0.2 h of each other, and the intervals reach nominal coverage.

**Apache:** this is where the large over-estimates are.
- The intervals miss mainly **below** the lower bound, with actual effort much less than predicted. 22% of Apache issues fall below A\*'s 80% interval, against 10% expected.
- The calibration set is the 300 most recent estimated issues of any family and timing class, so it under-represents this behaviour.

The by-year coverage in Figure 3 swings between 0.57 and 0.86 at 80%. It is lowest in 2012, 2013, 2015, 2017 and 2019, which are years with Apache-heavy test sets.

### 2.3 ML adds little beyond the estimate, and the features rank unstably

- **C ties A\* in almost every subgroup** (`error_by_group.csv`): family, priority, sub-task, seen or unseen project, and "first work within 1 h". Single cells that favour one or the other, such as Improvement issues (+2.98 [+1.15, +5.27] for C, n = 166), are what about 100 unadjusted intervals would produce by chance.
- **B without the estimate** is competitive in some cells, such as Minor priority and Improvement issues. Over all issues it is worse than A\* and C on log error by 0.3, and its intervals are the widest.
- **Permutation importance (C):** the log estimate ranks first in all 12 fits. The other features' ranks are unstable across years: the mean rank correlation between years is low, and some pairs are negative (`importance_stability.json` in the run).
- **Training size:** no condition improves between 25% and 100% of the training data (Gate 5, §5). Little is left for the extra features to learn.

### 2.4 The rules that choose a calibration

- **A_med:** median regression on the log scale returns the identity at every full fit, so A_med equals the raw estimate (Gate 5, §2). The median is not a useful target when over a quarter of the issues logged exactly their estimate.
- **A_gate:** it picked A\* at 10 of 12 origins. At 2008 and 2009 it picked A_med and A, which had the lower validation MAE on the small early training sets.
  - Its test MAE (10.69) falls between A\* (10.06) and A (14.63).
  - So the data-driven choice cost 0.6 h against always using A\*, but still beat the raw estimate by 3.9 h.

## 3. Comparison with Studies 2 and 3

| | Study 2 (SiP) | Study 3 (CESAW) | Study 4 (JOSSE, P) |
|---|---|---|---|
| Unit | task | person-task | issue |
| Test units | 1,808 | 51,729 | 1,358 |
| MAE: A / A\* / C (h) | 4.62 / 4.19 / 4.24 | 1.21 / 1.37 / 1.28 | 14.63 / 10.06 / 9.79 |
| Primary C vs A\* | −0.05 [−0.26, +0.18], no demonstrated difference | +0.09 [+0.07, +0.12], C better | +0.27 [−0.94, +1.39], no demonstrated difference |
| Raw estimate vs C | A\* and C beat A on MAE; A best on MdAE | A beats C | C beats A by 4.8 h |
| Where calibration helps | large tasks | it does not (A\* loses to A) | estimates > 16 h, Apache |

**Across three datasets, the ML condition C never clearly beats the best simple use of the estimate.**
- On SiP and JOSSE, a two-parameter log-linear recalibration (A\*) is as accurate as C.
- On CESAW, C beats A\* only because A\* itself is worse than the raw plan there, and the raw plan beats C.

**Whether to recalibrate depends on the dataset.**
- It helps when large estimates are systematically too high: SiP, and Apache in JOSSE.
- It hurts when estimates are already unbiased: CESAW.

That points to the A_gate idea: choose between the raw and the recalibrated estimate by validation. On JOSSE it recovered most of A\*'s gain.

## 4. Outputs (`docs/research/study4/gate6/`)

| File | Content |
|---|---|
| `error_by_group.csv` | Point-error summaries for six conditions and four paired differences, by year, estimate bin, family, issue type, priority, sub-task, seen project and first-work timing |
| `coverage_by_group.csv` | Split-conformal and CQR coverage and width per group |
| `calibration_by_estimate_bin.csv` | Actual ÷ estimate by estimate bin; share exactly equal; A\* and C adjustment |
| `origin_models.csv` | A\* and A_med coefficients, A_gate choice and validation MAEs, B and C selections per origin |
| `importance_summary.csv` | Permutation importance per condition and feature over the 12 origins |
| `training_size_summary.csv` | MAE by fit fraction (mean and range over 5 seeds) |
| `fig1`–`fig6` | Error and C vs A\* gain by estimate bin; coverage by estimate bin, year and family; calibration by bin; importance |
| `posthoc_manifest.json` | Run ID, fingerprint and output hashes |
