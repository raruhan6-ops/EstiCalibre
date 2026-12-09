# Study 4 Gate 5b: JOSSE Full Run — Results

**Implements:** Gate 5 (full run) of `Study4_JOSSE_Protocol_v1.0.md`, with Amendment 1 (lock record).
**Run:** `study4-josse-v1-full-20261209T095506989931Z` (git-ignored under `outputs/experiments/study4/`). It references integrity run `study4-josse-v1-integrity-20261209T080103941972Z` (Gate 5a record).
**Reported:** 2026-12-09. Aggregates only (S4-D8); no per-issue rows, text or names are published.

## 1. Provenance

| Item | Value |
|---|---|
| Code, protocol, data | Commit `1118da4`, clean tree. Protocol and data hashes match the lock. The fingerprint is identical to the integrity run |
| Jobs and runtime | 353 jobs, one process, about 1 h 53 min (16:02 to 17:55 local) |
| Reproducibility | These files are byte-identical to the integrity run: `model_selection.json`, `calibration.csv`, `origin_counts.csv`, `origin_membership.csv`, `sample_flow.csv` |
| Integrity checks | All passed |
| Warnings | 22,689 records. All are the same benign scikit-learn threading notice as in Gate 5a. Here they fell in the raw-hours and Class A training jobs rather than the S2 and training-size jobs, which confirms they depend on thread timing. Selections and calibration ranks are byte-identical to the integrity run, so the notice affected nothing |

## 2. Point accuracy (population P, pooled over 12 annual origins, 1,358 test issues)

| Condition | MAE (h) | RMSE (h) | MdAE (h) | Mean absolute log error |
|---|---|---|---|---|
| A: raw estimate | 14.63 | 53.83 | **1.67** | 0.884 |
| A\*: OLS of log actual on log estimate | 10.06 | **36.09** | 2.04 | 0.855 |
| A_med: median regression on the log scale | 14.63 | 53.83 | **1.67** | 0.884 |
| A_gate: A, A\* or A_med chosen by inner validation | 10.69 | 37.63 | 2.00 | 0.858 |
| B: ML without the estimate | 11.24 | 50.09 | 2.92 | 1.152 |
| C: ML with the estimate | **9.79** | 46.83 | 1.86 | **0.848** |

**A_med equals A exactly at every origin.** At all 12 full fits, the median regression of log actual on log estimate has intercept 0 and slope 1. In JOSSE, 27.7% of the P test issues have logged time exactly equal to the estimate, and the training data are similar. So the conditional median of the log ratio is exactly 0, and the linear-programming solution passes through those points.
- This is a property of the data, not an error. It is reproducible, and the inner-fold fits at the 2008 origin, where the subsets are small, do differ slightly from the identity.
- As a result, the key secondary "A_med vs A\*" is in effect "A vs A\*".

**A\* shrinks the estimate.** Its slope on the log scale is 0.80–0.83 at every origin, with intercepts near 0. Large estimates are pulled down; Gate 6 has the details.

**The errors are heavy-tailed.** MAE is 5–8 times MdAE. The largest actual value is 1,440 h, and A's largest estimate is 2,016 h.

## 3. Pre-registered contrasts (population P; positive favours the challenger)

- **Method:** cluster bootstrap with (project × test-year) clusters resampled within year; 219 clusters, 10,000 resamples (protocol §8).
- **Comparisons also reported:** the row-level bootstrap and the Wilcoxon test.

| Contrast | Loss | Estimate | 95% cluster CI | Cluster p | Holm p | Row-level 95% CI |
|---|---|---|---|---|---|---|
| **Primary: C vs A\*** | absolute error (h) | **+0.27** | **[−0.94, +1.39]** | 0.59 | — | [−0.77, +1.07] |
| Key secondary: C vs A | absolute error (h) | +4.83 | [+1.52, +10.08] | 0.002 | **0.003** | [+2.46, +7.28] |
| Key secondary: C vs A\* | absolute log error | +0.007 | [−0.018, +0.035] | 0.56 | 0.56 | [−0.007, +0.022] |
| Key secondary: A_med vs A\* (A\* reference) | absolute error (h) | −4.57 | [−9.10, −1.93] | < 0.001 | **< 0.001** | [−6.50, −2.84] |
| Key secondary: A_gate vs A | absolute error (h) | +3.94 | [+1.43, +8.26] | < 0.001 | **< 0.001** | [+2.26, +5.81] |
| Descriptive: B vs A | absolute error (h) | +3.39 | [−0.58, +9.65] | 0.11 | | |
| Descriptive: B vs A\* | absolute error (h) | −1.18 | [−3.01, +0.94] | 0.24 | | |

**Primary decision (§8, cluster interval): no demonstrated difference between C and A\*.**
- C has the lower MAE, by 0.27 h, but the interval spans zero, and it does so in both the cluster and row-level bootstraps.
- The Wilcoxon test (p = 0.001) is a test of a different quantity: a location shift in the paired differences, not their mean. It is not the decision basis.

**Key secondaries (Holm over four):**
- C beats the raw estimate by 4.8 h MAE.
- Both calibrations that use the mean on the log scale beat the raw estimate: A\* (= the A_med contrast) by 4.6 h, and A_gate by 3.9 h.
- On the log scale, C and A\* are indistinguishable.

So on JOSSE, recalibrating the estimate captures almost all of the gain, and ML with the estimate adds no demonstrated accuracy beyond it.

**Required caveat (protocol):** The estimator's identity is unknown. Population P is a non-random subset of JOSSE: it lacks Spring and the JBoss projects no longer publicly available (protocol §7).

### 3.1 Populations S1 and S2 (descriptive, protocol §7)

| Population | Test issues | C vs A\* (95% cluster CI) | C vs A | A_gate vs A |
|---|---|---|---|---|
| P (Class A, verified timing) | 1,358 | +0.27 [−0.94, +1.39] | +4.83 [+1.52, +10.08] | +3.94 [+1.43, +8.26] |
| S1 (all eligible) | 3,512 | +0.17 [−0.30, +0.61] | +1.75 [+0.43, +3.69] | +1.36 [+0.36, +2.88] |
| S2 (complete history) | 1,395 | +0.24 [−0.94, +1.36] | +4.40 [+1.18, +9.49] | +3.56 [+1.07, +7.65] |

The pattern is the same in all three populations.

## 4. Intervals (P, pooled)

| Condition, method | 80%: coverage | 80%: mean width (h) | 80%: interval score | 90%: coverage | 90%: mean width (h) | 90%: interval score |
|---|---|---|---|---|---|---|
| A, split conformal (log) | 0.744 | 64.6 | 96.2 | 0.828 | 118.4 | 153.2 |
| A\*, split conformal (log) | 0.742 | 29.9 | 51.3 | 0.831 | 50.8 | 75.4 |
| A\*, CQR (log) | 0.746 | 33.8 | 51.0 | 0.852 | 41.5 | 67.0 |
| A\*, quantile regression (log) | 0.724 | 27.2 | **49.2** | 0.815 | 30.2 | **65.0** |
| A_gate, split conformal (log) | 0.745 | 31.8 | 56.3 | 0.826 | 54.7 | 82.3 |
| B, CQR (log) | 0.843 | 38.6 | 86.8 | 0.918 | 55.3 | 130.6 |
| C, split conformal (log) | 0.733 | 22.7 | 58.8 | 0.837 | 40.0 | 88.6 |
| C, CQR (log) | 0.767 | 26.7 | 54.9 | 0.856 | 41.6 | 83.5 |

**Most methods are under nominal coverage:** by 3–7 points at 80% and 5–8 points at 90%. B is the exception, and its intervals are much wider. The likely cause is a calibration-to-test shift:
- the calibration set is the 300 most recent estimated issues of any timing class;
- P's test issues are the verified subset, mostly Apache.

Coverage is lowest:
- for Apache: 0.67–0.69 at 80%, against JBoss at 0.81–0.82;
- for estimates over 16 h: 0.54–0.59.

**Interval scores:** the calibrated-estimate intervals (A\*) have the best scores, and they are about half as wide as intervals around the raw estimate.

## 5. Sensitivities (primary contrast C vs A\*, MAE in hours)

| Analysis | Test issues | C vs A\* (95% cluster CI) | A | A\* | A_gate | B | C |
|---|---|---|---|---|---|---|---|
| Primary | 1,358 | +0.27 [−0.94, +1.39] | 14.63 | 10.06 | 10.69 | 11.24 | 9.79 |
| 1 Completed only | 1,282 | +0.23 [−1.19, +1.51] | 14.58 | 10.18 | 10.84 | 11.46 | 9.96 |
| 2 No sub-tasks | 1,161 | +0.40 [−0.82, +1.51] | 14.14 | 9.34 | 10.11 | 9.86 | 8.94 |
| 3 Not logged at creation | 1,127 | +0.10 [−1.33, +1.34] | 15.34 | 10.77 | 11.40 | 12.32 | 10.67 |
| 4 Class A training only | 1,358 | +0.16 [−0.67, +0.83] | 14.63 | 9.83 | 11.11 | 11.24 | 9.66 |
| 5 Exported values | 1,358 | −0.13 [−1.72, +1.07] | 13.52 | 9.33 | 9.94 | 11.19 | 9.47 |
| 6 Raw hours | 1,358 | +0.36 [−2.04, +2.40] | 14.63 | 11.35 | 10.69 | 16.05 | 10.99 |
| 7 Seen projects | 371 | +0.24 [−0.99, +1.18] | 14.35 | 10.66 | 10.92 | 13.57 | 10.43 |
| 8 Fixed learner | 1,358 | +0.67 [−0.83, +2.41] | 14.63 | 10.06 | 10.69 | 11.44 | 9.39 |
| 9 Project-grouped | 1,775 | +0.37 [−0.10, +0.94] | 12.28 | 9.07 | 9.32 | 9.95 | 8.70 |
| 10 Apache only | 760 | +0.34 [−1.80, +2.44] | 21.33 | 13.15 | 14.26 | 13.57 | 12.81 |

**Across the sensitivities:**
- Every interval for C vs A\* spans zero. C's MAE is lower in 9 of 10, and slightly higher with exported values (sensitivity 5).
- A\* and C beat the raw estimate in every sensitivity.
- With the project-grouped design, A_med departs from the identity (10.32 vs A 12.28). The class-A-only training pools are smaller and contain fewer exact matches.

**Seed diagnostics** (model seeds 1–5): +0.29 [−0.96, +1.44], +0.31 [−0.95, +1.49], +0.30 [−0.96, +1.46], +0.23 [−1.06, +1.40], +0.22 [−1.08, +1.39]. The decision is the same for every seed.

**Training size** (pooled over all 12 origins; mean MAE over subsample seeds 101–105):

| Fit fraction | A\* | B | C |
|---|---|---|---|
| 25% | 10.06 | 11.34 | 9.59 |
| 50% | 10.06 | 11.17 | 9.71 |
| 75% | 10.07 | 11.18 | 9.42 |
| 100% | 10.06 | 11.24 | 9.79 |

None of the three conditions gets more accurate with more training data. A\* needs only a few hundred issues to fix its two coefficients.

**Permutation importance (C):** the log estimate ranks first in all 12 annual fits. Priority and issue type come next, and their rankings are unstable across years.

**A_gate choices** (inner validation): A\* at 10 origins, A_med at 2008 and A at 2009.

## 6. Status

Gate 5 is complete. Next is Gate 6, the post hoc analysis, labelled as such. It covers:
- breakdowns by year, estimate size, family, issue type and project novelty;
- the coverage shift;
- the comparison with Studies 2 and 3.
