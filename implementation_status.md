# Implementation Status

Updated: 2026-12-04

## Current position

The project has a gated modeling pipeline and is in data-source verification and feature-role review. Five raw candidate datasets have been downloaded and schema-audited. No model has been fit. Desharnais data reuse is cleared on the DASE source-record basis with an upstream-rights caveat; COCOMO81 remains rights-gated. The current consolidated 85-record temporal provenance ledger contains no approved strict ex-ante predictors.

**User direction:** Kitchenham-specific licensing follow-up, chronological design/implementation, and empirical analysis are on hold. Continue independent work on the four core datasets.

## Work log

| Date | Phase | Status | Notes / outputs |
|---|---|---|---|
| 2026-12-02 | Plan | Complete | `implementation_plan.md` added. |
| 2026-12-02 | 0 - Analysis protocol | Method settings specified; freeze pending data decisions | Version 0.2 records split seeds/counts, tuning grids, interval score/NMIW denominator, paired inference, Holm adjustment, and importance settings. Four method-design checklist items are checked; provenance, feature-role approval, and final dating remain open. |
| 2026-12-02 | 1 - Acquire and audit data | Audit complete; provenance review open | Four files in `data/raw/`; audit succeeds after fixing SciPy ARFF type lookup. GitHub files pinned to commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` and hashes match pinned downloads. Repository has no license file; redistribution terms unresolved. See `source_register.csv` and `outputs/dataset_audit/`. |
| 2026-12-02 | 2 - Data dictionaries | Candidate sets retained for exploratory runs; strict-primary set empty | Primary candidates are narrowed to function-point components (China), project descriptors/COCOMO ratings (NASA93), mode/effort multipliers (COCOMO81), and experience/language (Desharnais). `EstiCalibre_Complete_Field_Level_Temporal_Provenance_Register.csv` is the authoritative 74-field ledger; `docs/data_dictionaries/feature_timing_review.md` defines the evidence standard. No strict-primary feature approvals have been granted. |
| 2026-12-02 | 3 - Normalize and preprocess | Generic utilities implemented; dataset-specific pipeline gated | Loader, sentinel normalization, validation, preprocessing builder, and split utilities added under `src/effort_estimation/`. No model fitting or dataset-specific transformation has been performed. |
| 2026-12-02 | 4 - Point models | Estimator/metric code implemented; evaluation gated | Median, linear, Ridge, Random Forest, Gradient Boosting, optional log1p target wrapper, tuning grids, nonnegative prediction validation, and native-unit point metrics added. No model has been fit. |
| 2026-12-02 | 5 - Prediction intervals | Core methods/metrics implemented; evaluation gated | Added split-conformal residual intervals, CQR calibration, conditional quantile model builders, and PICP/MPIW/NMIW/interval-score calculation. No calibration or test predictions generated. |
| 2026-12-02 | 6 - China data availability | Sampling utilities integrated in gated runner; evaluation gated | Runner consumes `configs/experiments/china_training_availability.yaml`, holds calibration/test rows fixed, and records fit fraction, subsample, and sample seed in split and metric tables. Config remains draft; no splits or model results generated. |
| 2026-12-02 | 7 - Sensitivity analyses | Draft configs and diagnostics implemented; execution gated | Added dataset-specific sensitivity matrix and mixed-type data-quality diagnostics for duplicates, near duplicates, constants, missing values, and IQR flags. No rows are altered. |
| 2026-12-02 | 8 - Inference and explainability | Helpers and optional runner integration implemented; execution gated | Added paired project-level MAE bootstrap/Wilcoxon comparison, Holm adjustment, held-out permutation importance for tree models, and feature-rank stability summaries. No explanations or inferential results generated. |
| 2026-12-02 | 9 - Reproducibility and reporting | Gated runner, readiness report, artifact writers, and figure builders implemented | Runner checks data/protocol readiness before confirmatory runs, including configured China fit fractions, and saves provenance, split indices, predictions, metrics, and diagnostics. Coverage-width, training-fraction, and interval-example plotters added. No model run launched. |
| 2026-12-02 | 10 - Demonstration app | Deferred | Optional, after stable research pipeline. |
| 2026-12-04 | COCOMO81 project 32 evidence | Independent published cross-check recorded; direct primary-source verification and exact-file reuse rights remain open | Kelly (1993) NPS thesis Appendix A transcribes Boehm (1981, p. 496) project 32 as DATA=1.08 and CPLX=0.85, matching the pinned CSV. Updated the dictionary, source review, active v0.5 protocol, plan, and evidence note. No modeling or tests run. |
| 2026-12-04 | DASE rights follow-up | Preliminary lead narrowed; superseded by snapshot inspection below | The supplied preliminary audit correctly distinguished Desharnais from COCOMO81. At that point the pinned tree was not inspected. |
| 2026-12-04 | DASE snapshot verification | Desharnais analysis/derived-results rights basis recorded; COCOMO81 remains on rights hold | Independently checked supplied archive SHA-256 and CC0 license hash, parsed both DASE ARFFs, and compared normalized rows against local CSVs: Desharnais 972/972 cells match after dropping redundant `id`; COCOMO81 1,197/1,197 cells match the first numeric block. Updated licensing review, protocol, dictionaries, source register, and plan. No raw files changed; no model or test run. |

## Active next actions

1. Resolve COCOMO81's upstream-rights authority for the DASE repository-level CC0 declaration; keep analysis/publication gated until an authoritative basis is established.
2. Continue field-level availability review; the strict-primary feature set remains empty for all four core datasets. Desharnais data rights are cleared on the DASE source-record basis, with upstream caveat.
3. Keep the existing Desharnais `-1` sentinel normalization and 81-row/full versus 77-complete variant explicit in processing configuration and reports; validate the audit outputs against the DASE source metadata before use.
4. Review and freeze protocol v0.5 only after remaining rights, provenance, and feature-role gates are settled.
5. Keep Kitchenham-specific follow-up and empirical/chronological work on hold per user direction.

## Decisions and findings

- Initial outer evaluation proposal: repeated 60/20/20 proper-fit/calibration/test holdout, 10 seeds, subject to feasibility review against final data decisions.
- China scarcity proposal: 100%, 75%, 50%, and 25% of proper-fit pool; 10 subsamples per fraction, holding calibration/test rows fixed within each outer repetition.
- Candidate files: China 499x19, NASA93 93x24, COCOMO81 CSV 63x19, Desharnais CSV 81x13. Audit reports zero exact duplicate rows and zero missing target values in all four.
- The audit initially failed on ARFF files because SciPy exposes `type_name`, not `type`; this was corrected in `audit_effort_datasets.py`.
- GitHub source commit `e3fbd4faa2a5aec94b06535369664c3ebbcbac39` (2025-05-07) is pinned for COCOMO81 and Desharnais; source file bytes match downloaded files. No repository LICENSE file was found.
- China `Dev.Type` is constant (0); `Resource` has four undocumented numeric codes. Desharnais has two `TeamExp=-1` and three `ManagerExp=-1` sentinels. COCOMO81 drivers are stored as numeric multipliers, not ordinal indices.
- China formula check: `PDR_AFP` matches `Effort/AFP` within 0.051 for 499/499 rows; `PDR_UFP` matches `Effort/(Input+Output+Enquiry+File+Interface)` within 0.051 for 497/499; `NPDR_AFP` matches `N_effort/AFP` within 0.051 for 499/499; `NPDU_UFP` matches `N_effort/(Input+Output+Enquiry+File+Interface)` within 0.051 for 497/499. One-decimal rounding is consistent with this tolerance. `N_effort` equals `Effort` in 246/499 rows. Exclude all these fields from the primary `Effort` model.
- PROMISE coc81 change log confirms a December 2009 correction of project 32 DATA/CPLX values and addition of project ID, development mode, and header. Selected CSV row 32 (`data=1.08`, `cplx=0.85`) matches Kelly (1993) NPS thesis Appendix A's transcription of Boehm (1981, p. 496). This independently cross-checks the values; direct primary-source inspection, full-file authentication, and exact-file reuse terms remain open.
- Source review is summarized in `docs/data_dictionaries/source_review.md`. NASA93 unit is explicitly stated on Zenodo. China, COCOMO81, and Desharnais units are supported by published documentation/literature; China Zenodo itself does not state the unit. Feature timing remains unresolved across all datasets.
- Added installable `src` package metadata in `pyproject.toml` and reusable data/preprocessing/split helpers. Utilities are infrastructure only; no model has been fit.
- Added `models.py` and `metrics.py` for the required point estimators and MAE/RMSE/MdAE/R-squared. Hyperparameter grids are deliberately small and intended for proper-fit data only. Predictions are checked for finiteness and clipped at zero by an explicit helper. No experiment has been run because feature timing/protocol gates remain open.
- Added conditional quantile model builders, exact finite-rank split-conformal/CQR interval helpers, interval endpoint validation, and interval metrics. Calibration uses the saved order statistic rank from `conformal_rank`; unsupported sample/coverage pairs raise an explicit error. No interval evaluation has been run.
- Added China training-fraction condition generation and run-manifest/split-index writers in `experiments.py`. Updated the draft protocol to run the 100% fit pool once (avoiding identical duplicate fits) and use 10 recorded subsets for each reduced fraction. No experiment conditions have been materialized or evaluated.
- Added draft robustness definitions in `configs/experiments/robustness.yaml` and `diagnostics.py` for mixed-type near-duplicate patterns, exact duplicate predictors, constants, missingness, target summaries, and IQR review flags. Diagnostics are non-destructive and do not imply feature approval.
- Added `inference.py` for paired per-project absolute-error comparisons, paired project bootstrap intervals, Wilcoxon tests, Holm adjustment, and feature importance rank stability across fits. These utilities require valid, aligned project-level inputs; repeated fold scores must first be aggregated per project.
- Integrated optional held-out permutation importance and rank-stability summaries into the gated runner via `--explain`. This describes fitted models and does not imply causality or permit model selection on the outer test set.
- Added a read-only readiness checker and `esticalibre-readiness` CLI. It checks config/data target/feature consistency, row counts, source-register checksums, license warnings, and protocol freeze checklist status. It reports blockers without approving or altering configurations.
- Generated `outputs/dataset_audit/readiness_report.json`. The first report exposed malformed CSV quoting in `source_register.csv`, which shifted dataset names and hashes. Rewrote the register with a CSV writer, recalculated all four hashes from the local files, and regenerated the report. The current report confirms row counts, targets, and hashes; confirmatory runs remain blocked by unapproved feature timing and the incomplete protocol checklist. The runner now calls readiness checks automatically and requires an explicit exploratory override for draft decisions.
- Specified exact experiment settings in protocol v0.2 and refreshed the readiness report. The checklist now shows four method-design items complete; three remain open for provenance/feature approval and final pre-result dating.
- Historical note (superseded by the 2026-12-04 cross-check below): the accessible PROMISE correction note did not publish exact corrected project-32 values. The later Kelly transcription supplies an independent matching value check, but does not authenticate the selected mirror as a whole. Source review also records that historical data docs do not establish which stored predictors were known at the original estimation date; no full dataset feature set is approved ex ante.
- Applied the conservative recommendation to configs/dictionaries: removed uncertain realized-size fields from primary candidates (`equivphyskloc`, COCOMO `loc`), moved China `AFP`/change counts and Desharnais function-point measures to sensitivities, and retained only plausible planning inputs as candidates. Refreshed readiness and feature-role outputs; all columns have roles and all datasets remain blocked pending timing evidence.
- Added field-role generation to readiness reporting and exported `outputs/dataset_audit/feature_roles.csv`. All observed columns are assigned a role; configured predictors are unapproved candidate fields, not an approved strict-primary set. Columns used in both candidate and sensitivity sets retain the candidate role and carry a sensitivity flag.
- Added `reporting.py` to save predictions, intervals, metrics, diagnostics, paired comparisons, and feature-importance tables plus JSON artifacts and an artifact index. It refuses to overwrite an existing artifact file.
- Added `runner.py` and `cli.py` for repeated-holdout batches. Confirmatory runs require `primary_features_approved: true`; the explicit exploratory override labels outputs as exploratory. Preprocessing/model fitting and tuning use proper-fit data only; calibration is reserved for interval calibration; outer test rows are used only for scoring. The runner writes run provenance, source register metadata, split positions, point and interval predictions/metrics, sentinel counts, and data-quality diagnostics. No datasets were run because timing approval remains unresolved.
- Added `figures.py` plot builders for interval coverage versus width, China metrics by fit fraction, and held-out project interval examples. They consume exported result tables; no figures were generated because no experiments have been run.

## Strategy update — 2026-12-04

- Reviewed the supplied research/data strategy against the Kitchenham paper, public ARFF mirror, Minku's ISBSG Release 10 study, and official ISBSG access policy. See `docs/research_strategy_review_2026-12-04.md`.
- Kitchenham is prioritized for source audit but is not yet acquired or approved for modeling. Its public ARFF lacks a separate observed actual-end-date field; deriving an end date from start plus duration is gated on duration/day-count semantics and row-level validation.
- ISBSG remains optional because access is approval-based and paid/licensed, with restrictions on sharing and data retention. No access request or purchase has been made.
- The implementation plan now distinguishes retrospective benchmarks, date-supported chronology, and strict ex-ante prediction. The strict-primary predictor set remains empty for the original four datasets.
- No models or tests were run for this review.

### Kitchenham source-audit follow-up — 2026-12-04

- Downloaded `kitchenham.arff` from pinned repository commit `c2677b2d63343e80b4cfb024dbbbe1634d88e7e8`; file size 7,877 bytes and SHA-256 `0832342b248418cca324cebe77d86d2f90ae223c1119af9360783bdbad0b2ac0`.
- Audit found 145 rows, 10 attributes, zero exact duplicates, no missing/nonpositive effort targets, 10 missing `Project.type` values, and 3 missing `Estimated.completion.date` values. Project 102 has 113,930 hours and remains in the data for sensitivity analysis.
- Added a Kitchenham candidate config and field dictionary. `Client.code` and `Project.type` remain unapproved exploratory candidates; `First.estimate` is a direct human-estimate comparator, not a predictor for the same outcome.
- Updated the loader to preserve Kitchenham date precision. SciPy cannot parse its string identifier, and its date parser collapsed dates to year precision; the dataset-specific loader reads the declared schema and full `YYYY-MM-DD` values directly. The raw file remains unchanged.
- Added Kitchenham to the source/feature-risk registers and expanded the consolidated provenance CSV to 84 fields across five datasets. The original four-dataset DOCX register is archived as a superseded snapshot.
- Chronology remains gated: actual end is not a field in the public ARFF, `Actual.duration` day-count semantics are not confirmed, and `Estimated.completion.date` is not actual completion. Mirror redistribution terms are also unresolved.
- Refreshed the dataset audit outputs. No model or test was run.
- Added a draft `docs/analysis_protocol.md` v0.3 track for `First.estimate` versus `Actual.effort`, with native-hour point/error metrics, full-145 and project-102 sensitivity summaries, and no interval claim from one estimate per row. It is labeled historical and exploratory; chronology and strict ex-ante modeling remain gated.

### Protocol v0.4 reconciliation — 2026-12-04

- Reconciled the supplied v0.4 draft against the current workspace rather than carrying over its stale statement that NASA93 and Kitchenham raw files were absent. The workspace contains five raw candidates: China, NASA93, COCOMO81, Desharnais, and Kitchenham.
- Updated `docs/analysis_protocol.md` to v0.4-draft with current local snapshot sizes and SHA-256 hashes, source/rights gates, explicit distinctions between retrospective, strict ex-ante, historical-estimate, and chronological analyses, and the current five-dataset/84-field ledger scope.
- Corrected the China rights status to match `source_register.csv`; at this stage the rights-page capture was still pending. The subsequent core dataset rights review below checked China and NASA93 record pages and recorded their CC BY 4.0 metadata. Other mirror dataset terms remain unresolved; do not redistribute them.
- Preserved the Kitchenham conditional analysis design without running its paired metrics. The public mirror's reuse basis and actual-duration semantics remain unresolved; `Estimated.completion.date` is not treated as actual completion.
- Confirmed from the source register that all five local raw-file hashes match their recorded snapshots. No model or test was run. Confirmatory modeling and strict ex-ante feature approval remain gated.

- Earlier status text that described a 74-field, four-dataset ledger was superseded when Kitchenham was added. The prior consolidated CSV contains 84 records; it remains preserved unchanged. Dataset YAMLs explicitly label configured `primary_features` as unapproved candidates for exploratory use only. Earlier NASA93/Desharnais CSVs are archived as superseded snapshots.

### Core dataset rights review — 2026-12-04

- Checked the Rights sections of Zenodo records 268446 (China) and 268419 (NASA93); both list CC BY 4.0. Recorded the evidence, attribution requirements, and limits of that finding in `docs/data_dictionaries/licensing_review.md`.
- Historical note from the initial rights review: no dataset license was identified for either selected Derek Jones mirror copy, so both were gated at that time. The later DASE snapshot review establishes a source-record basis for Desharnais analysis/derived results with caveat; COCOMO81 remains gated. This review does not authorize external contact or resolve underlying ownership.
- Reconciled the Desharnais row-count evidence as a documented discrepancy: the local source snapshot has 81 rows and independent descriptions report 81 projects, while the collection README says 80. Keep all 81 rows and verify against an authoritative source file before confirmatory freeze.
- Updated the v0.4 rights register to distinguish licenses identified for China/NASA93 from unresolved COCOMO81/Desharnais and Kitchenham terms. Feature timing remains unresolved for all four core datasets. No model or test was run.
- Refreshed `outputs/dataset_audit/readiness_report.json` and `outputs/dataset_audit/feature_roles.csv`. Confirmatory readiness remains false: the protocol freeze checklist and dataset feature approvals are still incomplete. The refreshed report records five datasets and their current blockers.

### Four-core-dataset timing review v1.1 — 2026-12-04

- Preserved the supplied review and register originals under `docs/data_dictionaries/references/`. A project copy of the review corrects its point-in-time statement that NASA93 was absent: `data/raw/nasa93.arff` is present locally (93 rows, 24 attributes; matching hash is in `source_register.csv`).
- The review has 75 field decisions across China, NASA93, COCOMO81, and Desharnais, with zero strict ex-ante approvals. It distinguishes sensitivity-only, retrospective-only, unresolved, excluded, and target-only fields. The timing finding does not clear dataset reuse rights.
- Merged those 75 decisions into a new 85-record consolidated ledger while preserving the earlier 84-record CSV unchanged. Matched 74 fields, added the Desharnais CSV's extra mirror/export `id`, and left the 10 Kitchenham records outside this four-dataset review. Kitchenham remains on hold per user direction.
- Updated `docs/analysis_protocol.md` to v0.5-draft and refreshed its feature-timing decisions. No model was fitted and no test was run.
- Refreshed readiness outputs against protocol v0.5; confirmatory runs remain blocked by incomplete source rights/provenance, protocol freeze, and unapproved dataset feature configs.
