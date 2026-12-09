# Study 3 Protocol v1.0 Lock Record

| Item | Value |
|---|---|
| Protocol | `docs/research/study3/Study3_CESAW_Protocol_v1.0.md` |
| Decision | Locked as drafted, with no changes, by the researcher (sole approver) |
| Lock time | 2026-12-07T04:11:09Z |
| Protocol SHA-256 at lock | `a22811a6e1bcb22457e7fa3d81ad1a190e06f2113ea872b664a860220924006e` |
| Hash basis | Bytes of the file as written, with LF line endings. Git on this machine may check the file out with CRLF line endings, which would produce a different hash. To verify, hash the blob as stored in Git (`git show <commit>:docs/research/study3/Study3_CESAW_Protocol_v1.0.md`), which keeps LF |
| Repository HEAD at lock | `6271ae6904a571544d00498847b55f55e6608ec5` (Gate 0–2 records and data scripts; no Study 3 pipeline code existed) |
| Governing decisions | S3-D0 to S3-D14: Gate 0 brief §8, Gate 1 record §6, Gate 2 audit §6 |
| Data version | CESAW, KiltHub article 9922697 v1 (doi 10.1184/R1/9922697.v1); file hashes in `gate1_cesaw_access_and_profile.md` §1 |
| Pre-lock data exposure | Counts, dates, completeness and structure checks only. Structure checks compared plan values with plan values, and actual values with actual values, within the same plan item, never plan with actual. No planned-versus-actual error, accuracy or performance statistic was computed on CESAW before the lock. Published aggregate CESAW fits (Jones & Nichols 2021; Liu & Liu 2026) were known and are disclosed in the Gate 0 brief §6 |

## Next gate

Gate 4: implement the protocol in isolated Study 3 configuration and code, reusing Study 2 components where they apply. Before any CESAW model run, it must pass a synthetic test suite covering:
- quarterly origin assignment and the label-availability rules (fit: started before P and completed before the origin; calibration: started in P and completed before the origin);
- no row appearing in more than one of fit, calibration and test;
- the person-task unit key and its uniqueness;
- unseen-category handling;
- log-scale conformal rank and threshold;
- CQR correction and handling of crossing quantiles;
- paired alignment of the four conditions;
- the primary cluster bootstrap (project × quarter clusters, resampled within quarter) and the comparison row-level bootstrap;
- leak-free history features for sensitivity 4;
- manifest fields, including the CESAW file-hash check;
- a runtime projection for the §5.1 runtime rule.

## Amendments

### Amendment 1 (2026-12-07): histogram gradient boosting

| Item | Value |
|---|---|
| Approved | By the researcher on 2026-12-07, at Gate 4, before any CESAW model run (no integrity or full run existed) |
| Affects | Protocol §5.1 (the gradient-boosting candidates for B and C, and sensitivity 6's fixed learner) and §6 (the CQR quantile models for B and C) |
| Change | Every gradient-boosting model uses scikit-learn's `HistGradientBoostingRegressor` in place of the exact `GradientBoostingRegressor`. `n_estimators` maps to `max_iter`. `learning_rate`, `max_depth` and `min_samples_leaf` keep their protocol values; where the grid sets no `min_samples_leaf`, it is 1, the exact implementation's default. `max_leaf_nodes` is unset, so depth is the only limit, as before. Early stopping is off, so each fit uses exactly the specified number of trees. Quantile models use `loss="quantile"` |
| Unchanged | All grids and fixed settings, Ridge, Random Forest, A\*, the linear quantile regression for A\*, intervals, endpoints, inference, sensitivities and seeds. The protocol text and its SHA-256 are unchanged; the config records the amendment (`amendments`, `models.gradient_boosting_implementation`) and the runner refuses a config without it |
| Reason | Gate 4 timing on synthetic data with CESAW's dimensions found that the exact implementation's fit time grows roughly with the square of the fit size on the wide one-hot inputs (68.7 s against 6.8 s for one 500-tree, depth-3 fit at 12,000 versus 4,000 rows). The locked design projected to about 500 hours on one worker, far past the §5.1 24-hour rule. The pre-agreed Random Forest reduction could save only about 5%, because gradient boosting was about 80% of the cost. The histogram implementation fits the same model class at 3.0 s for that fit and scales roughly linearly (9.1 s at 55,000 rows) |
| Expected effect on results | Small. The inputs are 0/1 one-hot columns, for which 255-bin histograms lose nothing; only log planned hours is binned (255 quantile bins). It is a departure from Study 2's exact implementation and is reported as such |
| Evidence | `gate4_pipeline_verification.md` §4; `scripts/study3/model_timing.py`; `scripts/study3/runtime_projection.py` |

### Amendment 2 (2026-12-07): Random Forest grid reduced under the §5.1 runtime rule

| Item | Value |
|---|---|
| Approved | Pre-approved by the researcher on 2026-12-07 as conditional on the projection; applied at Gate 4, before any CESAW model run |
| Affects | Protocol §5.1, the Random Forest candidates for B and C |
| Change | The grid becomes `max_depth` in {12, None} with `min_samples_leaf` = 20 (300 trees), exactly the reduction §5.1 specifies. It was `max_depth` in {6, 12, None} with `min_samples_leaf` in {5, 20} |
| Reason | With Amendment 1 in place, the Gate 4 projection on synthetic data of CESAW's size was 109.6 hours on one worker (one origin: 48.9 s at 4,000 fit rows, 307.2 s at 12,000, 1,533.5 s at 30,000, 4,109.0 s at 55,000; time ∝ n^1.70), over the 24-hour rule. One 12,000-row origin with the reduced grid took 152.4 s |
| Unchanged | Everything else, including Amendment 1 |
| Evidence | `gate4_pipeline_verification.md` §4 |

## Errata (descriptive counts only; no rule changed)

| Date | Location | Erratum |
|---|---|---|
| 2026-12-07 | Protocol §2.1, population by organisation | The protocol gives A 28,006 and B 8,187, but these add up to 57,818, not the stated total of 57,816. They came from the Gate 1 profile's simpler filter. Under the six-step rule they are **A 28,005, B 8,186** (C 15,718, D 5,907 unchanged). Found at Gate 4 by reproducing the counts with the pipeline loader; see `gate4_pipeline_verification.md` §2.2 |
