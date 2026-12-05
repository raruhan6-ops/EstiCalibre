# China Training Data Availability — Section 11 (v0.5)

**Run date:** 2026-12-05
**Run ID:** `china_training_availability-china-2026-12-05T052742+0000`
**Panel:** CHN-R1 (`AFP` only)
**Disposition:** Completed; descriptive, post-results plan-locked analysis.

## Design and reference

The user selected the primary China panel CHN-R1 only. CHN-R2, CHN-S1a, and CHN-S1b were left out so training fraction is not confounded with a change in feature representation. The frozen design used ten outer seeds (1001–1010), fixed calibration and test memberships within each seed, and 75%, 50%, and 25% samples from each proper-fit pool. Ten samples without replacement were used at each reduced fraction, for 300 reduced fit subsets. Floor rounding of the 299-row proper-fit pool produced fit sizes of 224, 149, and 74 rows. The existing full-pool CHN-R1 runs were used as the reference; no duplicate full-pool fits were performed.

Before fitting, the runner verified the reference source hash, CHN-R1 configuration hash, all fit/calibration/test row positions and IDs for the ten seeds, and all 100 expected seed/model/target-scale prediction and point-metric combinations. It records the reference run's manifest, split, prediction, and metric hashes in the new run manifest.

The scope decision was recorded after the standard test outputs had been inspected. Results here are plan-locked and descriptive, not prospective preregistration. No p-values or significance claims were calculated.

## Artifact audit

The run contains 300 distinct conditions (100 per reduced fraction), 3,000 point-metric rows, 300,000 held-out predictions, 7,200 interval-metric rows, and 720,000 project-level interval records. Fit subsets have the expected sizes, contain no repeated row positions, and are subsets of their outer repetition's proper-fit pool. Calibration and test memberships match the full-pool reference within every outer seed.

All point metrics, predictions, core interval metrics (`PICP`, `MPIW`, `NMIW`, interval score), and interval endpoints checked were finite. Method-specific metadata fields that do not apply to a given interval method may be empty. There were no negative point predictions and no crossed intervals. The run manifest records commit `87ca7adcd081ba0a0daaf6267bfbee8d0dc2983e`, branch `main`, a dirty working tree, the tracked-diff SHA-256, source/config snapshot SHA-256, and dependency-file hashes. Historical full-pool manifests remain unchanged.

Full run artifacts are in the ignored local directory `outputs/experiments/china_training_availability-china-2026-12-05T052742+0000/`. The compact summaries are published alongside this report:

- [Point metrics and paired descriptive deltas against the full-pool reference](china_training_availability_point_summary_v0.5.csv)
- [Interval coverage and width summaries](china_training_availability_interval_summary_v0.5.csv)
- [Counts and maxima for very large finite predictions](china_training_availability_prediction_tails_v0.5.csv)

## Descriptive results

Across most model/fraction combinations, median test MAE changes were modest relative to the full-pool run, but the ordering was not consistently monotone as the fit size decreased. For example, median MAE for raw Linear was 2,844 hours at 75%, 2,864 at 50%, and 2,744 at 25%. Its median delta against the same-seed full-pool MAE was +7, +17, and −59 hours, respectively. These summaries do not establish equivalence or a benefit from reducing the training set.

The `log1p` Linear and Ridge results have extreme right tails. Across the 100 conditions at each fraction, the respective median MAEs (mean MAEs in parentheses) were:

| Fit fraction | Fit rows | Linear MAE, median (mean) | Ridge MAE, median (mean) |
|---:|---:|---:|---:|
| 75% | 224 | 3,070 (2.53e10) | 3,083 (9.20e9) |
| 50% | 149 | 18,744 (2.45e15) | 13,015 (2.35e14) |
| 25% | 74 | 8,348 (3.82e15) | 5,179 (1.12e14) |

The largest prediction was `3.574e19` hours for Project 435 under Linear `log1p`, outer seed 1004, at 25% fit fraction, subsample 7. Project 435 has AFP 17,518; that subset's training AFP range was 32–1,463 and its one-predictor regression leverage was 38.57. The transformed prediction was about 45.02 before `expm1`. This is consistent with severe out-of-range extrapolation. The run retained every prediction; no upper clipping or row deletion was applied. In total, 217 predictions were at least `1e9` hours, including 85 at least `1e12` and 19 at least `1e15`; all were finite.

Median empirical split-conformal coverage across model/scale/seed/subsample rows was 0.79 at nominal 80% and 0.89 at nominal 90% for every fit fraction. CQR medians ranged from 0.79–0.80 and 0.89–0.90. These are descriptive held-out summaries, not guarantees of future coverage.

## Interpretation and remaining gates

Smaller proper-fit pools did not produce a uniform monotone change in median errors. Tail behavior, particularly for `log1p` Linear and Ridge, dominates means and can create astronomical errors when AFP is far outside the fit range. Report medians and tail behavior together; do not use these results to claim that any model is significantly better, or that a smaller pool is equivalent to the full pool.

Section 11 is complete for its recorded CHN-R1 scope. The separate 75-hypothesis primary-panel family has since been analyzed and is documented in [the paired-inference report](primary_paired_inference_v0.5.md). That inference family was fixed after results inspection and is reported as post hoc, familywise-adjusted inference. Strict ex-ante predictors remain zero.
