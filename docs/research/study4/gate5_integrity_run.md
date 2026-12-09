# Study 4 Gate 5a: JOSSE Integrity Run

**Implements:** Gate 5 (integrity step) of `Study4_JOSSE_Protocol_v1.0.md`, with Amendment 1 (lock record).
**Run:** `study4-josse-v1-integrity-20261209T080103941972Z` (git-ignored under `outputs/experiments/study4/`).
**Result access:** integrity mode writes no predictions, metrics, inference, importance or sensitivity results, and none exist. Only the artefacts below were inspected.

## 1. Provenance

| Item | Value |
|---|---|
| Code | commit `1118da4` (Gate 4), clean tree, started with `--require-clean-tree` |
| Protocol hash | `03c19865…9170`, matches the lock |
| Data | archive, `timing.csv`, `cutoff_values.csv`, change-history and field-value files all match the config hashes; all 24 raw CSVs verified against the archive manifest |
| Components | all 16 |
| Jobs | 353, one process |
| Packages | Python 3.13.7, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1, joblib 1.6.0 |
| Runtime | about 1 h 50 min (2026-12-09, 14:10 to 16:01 local), close to the Gate 4 projection of about 1.5 h |

## 2. Checks

| Check | Result |
|---|---|
| Integrity checks (31 analysis variants: finite values, ordered intervals, positive point predictions, paired rows in the same order, unique test rows) | **all passed** |
| Sample flow | 21,645 → 4,294 eligible → 1,775 Class A (P); 1,843 with complete history (S2), as in Gates 1–2 |
| Primary design (P) | 12 annual origins 2008–2019; **1,358** test issues, as locked; smallest fit set 428 (2008); calibration 300 at every origin |
| Population S1 | 12 origins, 3,512 test issues (all eligible issues ordered 2008–2019); the same training sets as P |
| Population S2 | 12 origins, 1,395 test issues; the same training sets as P |
| Completed only / no sub-tasks | 1,282 / 1,161 test issues; calibration 300 at every origin |
| Class A training (sensitivity 4) | smallest fit set 281, smallest calibration set 121 (30% rule) |
| Project-grouped | 5 folds covering all 1,775 Class A issues once as test and once as calibration |
| Test issues from projects absent from the fit set (P) | 987 of 1,358, a count by design, not an outcome |
| CQR | 2,046 calibration records; quantile crossings 24 in calibration and 9 in test, all reordered; no inverted interval |

**Model selections** were counted, not inspected for performance:
- **P, B:** Ridge 7, histogram boosting 5.
- **P, C:** Random Forest 5, Ridge 5, histogram boosting 2.
- **A_gate:** chose A\* at 10 origins, A_med at 1 and A at 1.
- **Fixed learner:** used histogram boosting at every origin, as specified.

**Warnings.** 15,800 records, all one message: scikit-learn's `UserWarning` that `sklearn.utils.parallel.delayed` should be used with `sklearn.utils.parallel.Parallel` to pass thread configuration to workers.
- It comes from the multi-threaded random-forest fits during model B's tuning, and appears only in the population S2 and training-size jobs.
- Its count depends on thread timing, because Python's warning capture is not thread-safe.
- The run uses scikit-learn's default configuration throughout, so there is nothing to pass on. Forest fits are seeded per tree, and predictions are single-threaded (Study 2 `DeterministicRandomForest`).
- It has no effect on any output. It is recorded here and needs no amendment.

## 3. Decision

The integrity run passed. Every count matches the locked protocol and Amendment 1, and the only warning is the benign threading notice above. The full run (Gate 5b) may proceed with the same code commit, config, data and component list. Checkpoints are keyed on the mode, so nothing from the integrity run is reused.

Command (from the repository root, clean tree):

```
python -m effort_estimation.study4.runner --config configs/study4/josse_v1.yaml --mode full --integrity-run outputs/experiments/study4/study4-josse-v1-integrity-20261209T080103941972Z --require-clean-tree
```

Started 2026-12-09 about 16:02 local, under the researcher's standing authorisation.
