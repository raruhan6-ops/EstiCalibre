# Study 3 Gate 5a: CESAW Integrity Run

**Implements:** Gate 5 (integrity step) of `Study3_CESAW_Protocol_v1.0.md`, with Amendments 1 and 2 (lock record).
**Run:** `study3-cesaw-v1-integrity-20261208T073422518000Z` (git-ignored under `outputs/experiments/study3/`).
**Result access:** integrity mode writes no predictions, metrics, inference, importance, sensitivity results or outcome-defined counts, and none exist. Only the artefacts below were inspected.

## 1. Provenance

| Item | Value |
|---|---|
| Code | commit `e84fa5f` (Gate 4), clean tree, started with `--require-clean-tree` |
| Protocol hash | `a22811a6…006e`, matches the lock |
| Data hashes | task `0edeb388…`, time `4d26674c…`, match the config |
| Components | all 13 (primary, nine sensitivities, training size, importance, seed diagnostics) |
| Jobs | 299, one worker (`--n-jobs 1`); seed diagnostics reused the primary's seed-free fits |
| Packages | Python 3.13.7, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1, joblib 1.6.0 |
| Runtime | about 13.7 hours of compute: 2026-12-07 23:17 to 12-08 05:57, stopped by the researcher, then resumed from checkpoints 08:31 to 15:34. The resumed run reused 113 finished jobs and recomputed only the one that was in progress |

The real runtime was about a third of the Gate 4 projection of about 45 hours (Gate 4 record §4.5). Origins on CESAW fit faster than on the synthetic data of the same size.

## 2. Checks

| Check | Result |
|---|---|
| Integrity checks (27 analysis variants: finite values, ordered intervals, positive point predictions, paired rows in the same order, unique test rows) | **all passed** |
| Warnings | **none** (0 records) |
| Sample flow | 61,817 → 61,125 → 59,736 → 59,735 → 58,125 → 58,124 → 57,816, as locked |
| Primary design | 22 origins, 51,729 pooled test rows, smallest fit set 4,704, smallest calibration set 947, as locked |
| Single-person design | 22 origins, 36,358 test rows, smallest calibration set 445, as in Gate 4 |
| Organisation A design | 22 origins, 22,779 test rows, smallest calibration set 342, as in Gate 4 |
| Annual design | 6 origins, 51,738 test rows, smallest calibration set 4,105 |
| Project-grouped design | 5 folds covering all 57,816 rows once as test and once as calibration |
| CQR | 1,530 calibration records; quantile crossings: 2 in calibration and 1 in test, all reordered; no interval inverted after correction |

**Model selections (counted, not inspected for performance).** Every analysis chose among all three candidate families. In the primary analysis, B chose Random Forest 11 times, histogram boosting 8 times and Ridge 3 times; C chose histogram boosting 16 times and Random Forest 6 times. The fixed learner used gradient boosting at every origin, as specified.

## 3. Decision

The integrity run passed with no warnings, and every count matches the locked protocol. The full run (Gate 5b) may proceed with the same code commit, config, data and component list. It is a separate computation: checkpoints are keyed on the mode, so nothing from the integrity run is reused.

Command (from the repository root, clean tree):

```
python -m effort_estimation.study3.runner --config configs/study3/cesaw_v1.yaml --mode full --integrity-run outputs/experiments/study3/study3-cesaw-v1-integrity-20261208T073422518000Z --n-jobs 1 --require-clean-tree
```

Expected runtime: about 14 hours.
