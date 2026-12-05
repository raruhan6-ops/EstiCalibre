# Primary-panel paired inference — Protocol v0.5

**Analysis lock:** 2026-12-05, after the standard held-out results had been inspected.
**Status:** **Post hoc, familywise-adjusted inference**; not prospectively preregistered or untouched confirmatory evidence.
**Family:** 75 held-out MAE hypotheses; one global Holm adjustment; `alpha = 0.05`.

## Audit and pairing

The saved standard prediction tables for CHN-R1, NASA-R1, and DES-R1 were checked against their run manifests and split-index tables. Source/configuration hashes matched. Every expected seed/model/target-scale/test-project prediction was present and finite, with no duplicate keys, failed predictions, or missing paired records. Paired losses are absolute errors averaged over each project's held-out appearances, so repeated appearances are not treated as independent projects.

| Primary panel | Unit | Complete paired projects | Projects never held out | Expected / observed prediction records | Missing or failed records |
|---|---|---:|---:|---:|---:|
| CHN-R1 | person-hours | 443 | 56 | 10,000 / 10,000 | 0 |
| NASA-R1 | person-months | 80 | 13 | 1,900 / 1,900 | 0 |
| DES-R1 | person-hours | 74 | 7 | 1,700 / 1,700 | 0 |

Projects never assigned to any outer test set have no held-out losses and therefore are not part of that panel's paired sample. No project with an observed held-out appearance was dropped. The median raw and median `log1p` configurations were tested separately.

## Method

The family contains, for each primary panel, ten raw-target estimator-class pairs, ten `log1p` estimator-class pairs, and five within-estimator raw-versus-`log1p` pairs. It includes all five classes: median, Linear, Ridge, Random Forest, and Gradient Boosting. The 75 unadjusted p-values received one global Holm step-down adjustment. No secondary panel, training fraction, interval method, other metric, or feature-importance result entered this family.

For every contrast, the paired difference is project loss A minus project loss B; positive values favor B. Two-sided Wilcoxon signed-rank tests use `zero_method="wilcox"` (exact zero differences removed), average ranks for ties in absolute nonzero differences, and the approximate normal method without continuity correction. Results report 2,000 paired-project percentile bootstrap resamples of the **mean** loss difference; the same sampled project indices are applied to both configurations. Bootstrap seeds are `20261205 + family_order` for family order 1–75.

## Results

There were 46 unadjusted p-values below 0.05; **32 of 75** remained below 0.05 after the single global Holm adjustment.

| Panel | Holm-adjusted results below 0.05 |
|---|---:|
| CHN-R1 | 16 / 25 |
| NASA-R1 | 12 / 25 |
| DES-R1 | 4 / 25 |

The complete table gives, for all 75 hypotheses, paired-project count, mean and median loss differences, two-sided unadjusted p-value, global Holm-adjusted p-value, zero/tie counts, bootstrap seed, and 95% percentile interval for the mean difference: [paired_primary_75_results_v0.5.csv](paired_primary_75_results_v0.5.csv). Project-level configuration losses are available in [paired_primary_project_losses_v0.5.csv](paired_primary_project_losses_v0.5.csv); input completeness checks are in [paired_primary_input_audit_v0.5.json](paired_primary_input_audit_v0.5.json). The reproducible analysis is [paired_primary_inference_v0_5.py](../../scripts/analysis/paired_primary_inference_v0_5.py).

The signed-rank test and the reported bootstrap interval concern different summaries: the test uses signed ranks of project-level differences, while the interval estimates the mean difference. Consequently, a Holm-significant signed-rank result need not have a percentile interval for the mean that excludes zero. Read both columns; do not treat them as interchangeable.

Extreme finite `log1p` Linear/Ridge predictions materially affect mean differences and their bootstrap intervals. For example, CHN-R1's median absolute difference for `linear/log1p` versus `random_forest/log1p` is about 234 hours, while its mean difference is about `9.35e9` hours. The saved point predictions were not clipped or removed; see the [Section 11 report](china_training_availability_v0.5.md) and [post-run audit](../post_run_audit_v0.5.md). Holm adjustment controls multiplicity within this declared family but does not remove result-informed analytical-choice risk.

## Limitations and scope

Wilcoxon signed-rank inference assumes independent paired units and, for a location-shift interpretation, a reasonably symmetric distribution of paired differences. Project-level aggregation avoids counting repeated appearances as independent, but projects' losses can still be dependent because models share overlapping training and test partitions. NASA-R1 and DES-R1 also have relatively small paired samples. The project bootstrap resamples projects conditional on the observed repeated-holdout predictions; it does not capture retraining or split-selection uncertainty.

All eight secondary panels, China training-size fractions, interval comparisons/metrics, importance rankings, and RMSE/MdAE/R-squared comparisons remain descriptive. No additional hypotheses were added after seeing these results. Any expansion requires a further dated amendment and must be labelled post hoc.
