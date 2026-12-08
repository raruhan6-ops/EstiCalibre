# Study 3 Gate 5b: CESAW Full Run — Results

**Implements:** Gate 5 (full run) of `Study3_CESAW_Protocol_v1.0.md`, with Amendments 1 and 2 (lock record).
**Run:** `study3-cesaw-v1-full-20261208T223401578949Z` (git-ignored under `outputs/experiments/study3/`), referencing integrity run `study3-cesaw-v1-integrity-20261208T073422518000Z` (Gate 5a record).
**Reported:** 2026-12-09. Aggregates only (S3-D6); no per-task data or predictions are published.

## 1. Provenance

| Item | Value |
|---|---|
| Code, protocol, data | commit `e84fa5f`, clean tree; protocol and data hashes match the lock; fingerprint identical to the integrity run |
| Jobs | 299, one worker. Runtime about 13 hours (2026-12-08 15:36–17:50, stopped by the researcher, resumed 19:51 to 06:34 on 12-09 from checkpoints) |
| Reproducibility | `model_selection.json`, `calibration.csv`, `origin_counts.csv`, `origin_membership.csv` and `sample_flow.csv` are byte-identical to the integrity run |
| Integrity checks | all passed |
| Warnings | 2,162 records, all the same scikit-learn `UserWarning` about propagating its configuration to parallel workers, raised during raw-hours tuning (Random Forest with all cores). It does not affect results: the selections and calibration ranks those fits produced are byte-identical to the integrity run, which recorded no warnings. Its absence in the integrity run reflects process state after the resume, not a different computation |

## 2. Point accuracy (pooled over 22 origins, 51,729 test rows)

| Condition | MAE (h) | RMSE (h) | MdAE (h) | Mean absolute log error |
|---|---|---|---|---|
| A: raw plan | **1.206** | **3.594** | 0.333 | **0.750** |
| A\*: OLS of log actual on log plan | 1.368 | 4.056 | 0.346 | 0.788 |
| B: ML without the plan | 1.686 | 4.681 | 0.524 | 1.030 |
| C: ML with the plan | 1.275 | 3.883 | **0.326** | 0.766 |

## 3. Pre-registered contrasts (positive favours the challenger)

Cluster bootstrap with (project × quarter) clusters resampled within quarter, 116 clusters, 10,000 resamples (protocol §8). The row-level bootstrap and Wilcoxon are reported for comparison.

| Contrast | Loss | Estimate | 95% cluster CI | Cluster p | Holm p | Row-level 95% CI |
|---|---|---|---|---|---|---|
| **Primary: C vs A\*** | absolute error (h) | **+0.093** | **[+0.070, +0.118]** | < 0.0001 | — | [+0.085, +0.102] |
| Key secondary: C vs A | absolute error (h) | −0.069 | [−0.093, −0.045] | < 0.0001 | < 0.0001 | [−0.082, −0.056] |
| Key secondary: C vs A\* | absolute log error | +0.022 | [+0.002, +0.039] | 0.031 | 0.031 | [+0.019, +0.025] |
| Descriptive: B vs A | absolute error (h) | −0.480 | [−0.548, −0.415] | | | |
| Descriptive: B vs A\* | absolute error (h) | −0.318 | [−0.352, −0.287] | | | |

**Primary decision (§8, cluster interval): C more accurate than A\*.**

**Key secondary, against the challenger:** the raw plan (A) is more accurate than C, by 0.069 h MAE (Holm-adjusted p < 0.0001). A\* is the least accurate plan-based condition, so on CESAW the linear recalibration of the plan loses accuracy, and C recovers most but not all of the loss. C has the lowest median absolute error, but the raw plan is best on MAE, RMSE and log error.

Required caveat (protocol): comparisons of B with A or A\* are biased against B if plans were corrected during work (Gate 2 audit, section 1). The planned time is the tool's last recorded value. The same possible revision favours A over C, because A uses that value directly.

## 4. Intervals (pooled)

| Condition, method | 80%: coverage | 80%: mean width (h) | 80%: interval score | 90%: coverage | 90%: mean width (h) | 90%: interval score |
|---|---|---|---|---|---|---|
| A, split conformal (log) | 0.790 | 5.89 | 8.55 | 0.892 | 10.54 | 13.30 |
| A\*, split conformal (log) | 0.784 | 3.51 | 7.39 | 0.889 | 6.00 | 10.50 |
| A\*, CQR (log) | 0.785 | 3.00 | 7.55 | 0.887 | 4.55 | 10.66 |
| B, CQR (log) | 0.776 | 4.31 | 10.15 | 0.884 | 6.87 | 14.56 |
| C, split conformal (log) | 0.776 | 3.78 | 7.63 | 0.880 | 6.40 | 11.08 |
| C, CQR (log) | 0.777 | 3.14 | **7.27** | 0.883 | 4.75 | 10.23 |
| C, quantile regression (log) | 0.765 | 3.00 | 7.29 | 0.872 | 4.47 | **10.22** |

Every method is slightly under nominal coverage (by 1–2.5 points for the conformal methods). Plan-based intervals from C and A\* are about half as wide as intervals around the raw plan, with better interval scores.

## 5. Sensitivities (primary contrast C vs A\*, MAE in hours)

| Analysis | Test rows | C vs A\* (95% cluster CI) | MAE: A | A\* | B | C |
|---|---|---|---|---|---|---|
| Primary | 51,729 | +0.093 [+0.070, +0.118] | 1.206 | 1.368 | 1.686 | 1.275 |
| 1 Annual origins | 51,738 | +0.063 [+0.035, +0.092] | 1.206 | 1.393 | 1.780 | 1.329 |
| 2 Project-grouped | 57,816 | +0.103 [+0.073, +0.132] | 1.250 | 1.354 | 1.693 | 1.251 |
| 3 Raw hours | 51,729 | +0.045 [+0.036, +0.054] | 1.206 | 1.333 | 2.068 | 1.288 |
| 4 History features | 51,729 | +0.116 [+0.089, +0.145] | 1.206 | 1.368 | 1.708 | 1.252 |
| 5 Seen projects | 26,810 | +0.122 [+0.096, +0.149] | 1.290 | 1.456 | 1.760 | 1.335 |
| 6 Fixed learner | 51,729 | +0.082 [+0.063, +0.103] | 1.206 | 1.368 | 1.697 | 1.286 |
| 7 Single-person items | 36,358 | +0.101 [+0.071, +0.133] | 1.395 | 1.564 | 1.873 | 1.463 |
| 8 Organisation A only | 22,779 | +0.155 [+0.139, +0.173] | 1.393 | 1.607 | 1.910 | 1.452 |
| 9 Plan = actual removed (bound; outcome-defined) | 47,323 (4,406 removed) | +0.076 [+0.055, +0.098] | 1.318 | 1.417 | 1.696 | 1.342 |

C beats A\* in every sensitivity. The raw plan beats C in every sensitivity except the project-grouped design, where they tie (1.250 vs 1.251).

**Seed diagnostics** (model seeds 1–3): +0.0933 [+0.0704, +0.1184], +0.0927 [+0.0698, +0.1178], +0.0928 [+0.0700, +0.1180]; the decision is the same for every seed.

Further outputs in the run directory, not summarised here: per-organisation and planned-hours-band metrics, training-size curves, and permutation importance (Q1 origins). These belong to the Gate 6 post hoc analysis.

## 6. Status

Gate 5 is complete. Gate 6 (post hoc, labelled as such) is next, including the comparison with Study 2 and what the C-versus-A result means for the planning-stage claim.
