# Implementation Plan

## Purpose and current state

The broader research program considered China, NASA93, COCOMO81, Desharnais, Kitchenham, and optional ISBSG validation. Dataset scope and analysis authorization are determined by the dated protocol decisions below, not by this original broad planning scope.

Protocol v0.5 is frozen and complete for 11 retrospective panels across China, NASA93, and Desharnais. The standard panel runs, the CHN-R1 training-data availability experiment, and the 75-hypothesis primary paired analysis are complete and artifact-audited. The paired findings are **post hoc, familywise-adjusted inference** because the family was fixed after test outputs were inspected. Strict ex-ante predictor approval remains zero; all v0.5 results are retrospective.

Current exclusions and deferrals: COCOMO81 and DES-S2 are excluded from v0.5; Kitchenham remains on hold by user direction; ISBSG remains deferred. These are future gates, not blockers to v0.5 completion. The current tracked repository omits raw dataset files; local source copies under `data/raw/` are ignored. Earlier public Git history still contains prior raw-file versions; no history rewrite has been performed. See `docs/execution_review_v0.5.md`, `docs/post_run_audit_v0.5.md`, `DATA_DISTRIBUTION.md`, and `docs/REPOSITORY_DISTRIBUTION_READINESS.md` for current results and distribution decisions.

## Guardrails and decisions to lock before modeling

1. Preserve source files unchanged under `data/raw/`; record source, access date, version, licence, file size, format, and SHA-256.
2. Do not pool datasets. Keep targets in their native units: China, Desharnais, and Kitchenham in person-hours; NASA93 and COCOMO81 in person-months, subject to verification against selected files. Treat ISBSG as optional and separate, with no raw data redistribution unless its terms expressly allow it.
3. Define and approve a data dictionary for every field before confirmatory modeling. Record role, meaning, units, missing codes, category mapping, derivation, target relationship, and availability at the ex-ante prediction moment.
4. Do not automatically delete duplicate or unusual rows. Report them and record adjudication. Keep valid large projects; handle outliers only through documented sensitivity analysis.
5. Split before fitting any preprocessing. Fit imputers, encoders, feature selection, transformations, and tuning within training data only. Keep calibration data solely for calibration and outer test data untouched until final evaluation.
6. Treat conformal guarantees as marginal guarantees under exchangeability, not per-project conditional guarantees. Report calibration sizes and coarse/unstable thresholds on small datasets.
7. Timestamp or version the primary model set, splits, metrics, and tests before inspecting final test results.
8. Review source licences and attribution before redistribution. Do not commit datasets unless their terms permit it.

## Target architecture

```text
data/raw/                  immutable source files
data/processed/            normalized, documented analysis tables
configs/datasets/           per-dataset roles, targets, units, encodings
configs/experiments/        versioned experiment definitions
src/effort_estimation/      import, audit, preprocessing, models, intervals, metrics
app/                        optional Streamlit demonstration
outputs/dataset_audit/      schema, quality, provenance reports
outputs/experiments/        configs, splits, predictions, intervals, metrics
outputs/figures/            manuscript-ready figures
notebooks/                  exploratory work only; no unique pipeline logic
docs/                       decisions, dictionaries, protocol, runbook
```

Keep reusable logic in importable modules and expose batch commands through a CLI. Notebooks may inspect outputs but should call the same pipeline code. Every run should have a configuration identifier and save software version, seed, dataset checksum, feature set, split indices, and output paths.

## Phased implementation

### Phase 0 — Freeze protocol and repository conventions

**Work:** Convert the research questions and hypotheses into a versioned experiment protocol. Define primary metrics, interval levels (80%, 90%), model list, split/repetition strategy, tuning boundaries, paired comparisons, multiplicity handling, and the China training-fraction experiment. Define naming conventions, run IDs, and output schemas. Clarify whether repeated outer evaluation uses repeated holdout or another design, with identical outer splits across paired methods.

**Deliverables:** `docs/analysis_protocol.md`, experiment configuration schema, run manifest schema, and a requirement traceability checklist.

**Gate:** No confirmatory result may be generated until protocol choices and hypotheses are recorded. Exploratory auditing and descriptive analysis can proceed.

### Phase 1 — Acquire, register, and audit raw data

**Work:** Retain the four core source files unchanged. Kitchenham has a preliminary schema/quality audit but is on hold per user direction; do not advance its license, chronology, or empirical analysis work in the active sequence. Extend or wrap `audit_effort_datasets.py` to report parser details, schema, declared/inferred types, missingness, sentinels, ranges, constants, duplicate rows, repeated identifiers, and suspicious repeated feature/target patterns. Make parser failures actionable. Add row references to duplicate reports. Never silently resolve ambiguities. Do not make licensed ISBSG a dependency.

**Deliverables:** `data/raw/` files; populated `dataset_manifest.csv`; per-dataset overview, column profile, quality/leakage report, and JSON run report under `outputs/dataset_audit/`. Kitchenham is included only after exact-version and licence/source review.

**Gate per dataset:** Confirm exact source/version/hash, target column and unit, positive valid targets, schema, missingness, duplicate findings, category codes, and licensing. A dataset with unresolved target/provenance ambiguity stays exploratory or is excluded from confirmatory modeling.

### Phase 2 — Data dictionaries and feature approval

**Work:** Create one machine-readable configuration and human-readable dictionary per dataset. Assign every column a role: identifier, target, ex-ante predictor, post-outcome, derived, leakage risk, excluded, or unresolved. Record rationale and feature timing. Verify formula-level relationships where leakage is suspected; use cross-row checks, not an illustrative record alone.

**Starting feature decisions to verify against actual files:**

- **China:** target `Effort`; exclude ID, `N_effort`, productivity ratios (`PDR_AFP`, `PDR_UFP`, `NPDR_AFP`, `NPDU_UFP`), and `Duration` from primary ex-ante features. Check `Resource` timing and `Dev.Type` constantness. Compare component and aggregate size representations to avoid redundant AFP/UFP inputs.
- **NASA93:** target `act_effort`; exclude `recordnumber` and `projectname`; reserve `year` for sensitivity analysis; treat categorical characteristics as categorical.
- **COCOMO81:** target `actual`; record project 32 DATA/CPLX as independently cross-checked against Kelly (1993), while retaining provisional full-file provenance and rights status. Exclude identifiers. Compare one-hot driver encoding against documented effort-multiplier mappings; include `dev_mode` categorically when present.
- **Desharnais:** target `Effort`; preserve raw n=81, recode the five documented `-1` experience sentinels in derived data, and define the 77-row complete-case comparison plus all-row fold-imputation sensitivity. Keep the Project 66 `PointsAjust` anomaly flagged without recalculation. Exclude identifiers, `Length`, and `YearEnd` in primary ex-ante analysis. Avoid simultaneous redundant representations such as `PointsNonAdjust` with its component fields; define aggregate and component feature sets.

**Deliverables:** `configs/datasets/*.yaml` (or equivalent), `docs/data_dictionaries/*.md`, and signed-off feature-role exports in audit outputs.

**Gate:** Every column has an explicit decision; no unresolved feature enters a primary model.

### Phase 3 — Normalize data and build leakage-safe preprocessing

**Work:** Implement CSV/ARFF import with raw column preservation and stable row IDs. Normalize blank/null values and documented sentinels into missing values in processed copies. Keep raw files untouched. Build scikit-learn preprocessing pipelines: numeric imputation/scaling as model appropriate, categorical imputation/encoding, and target transforms fit only in training. Validate nonnegative effort predictions and finite outputs. Ensure transformed predictions and intervals return to original units consistently.

**Deliverables:** processed dataset snapshots plus transformation logs; reusable preprocessing module; deterministic split/index saver.

**Gate:** Re-running a configuration and seed reproduces row allocation and transformations; no preprocessing object is fit using calibration/test rows.

### Phase 4 — Point prediction baselines

**Work:** Implement training-set median, Linear Regression, Ridge, Random Forest, and Gradient Boosting. Keep complexity and search spaces limited for small samples. Tune only inside training data (nested validation or a defined training-only resampling scheme). Compare raw-effort and `log1p` target modeling; transform predictions back and score in native effort units. Clip negative effort predictions only under a predeclared consistent rule and record clipping counts.

**Deliverables:** fitted run artifacts/configuration, per-project predictions, MAE, RMSE, MdAE, and R-squared, plus residual and prediction diagnostics.

**Gate:** All models use identical outer splits per dataset and valid train-only preprocessing; baseline outputs pass finite/nonnegative checks.

### Phase 5 — Prediction intervals

**Work:** Implement ordinary quantile regression, split conformal residual intervals, CQR, and optionally a bootstrap predictive interval that includes outcome-level residual uncertainty. Use calibration rank `k = ceil((m + 1) * (1 - alpha))`; explicitly flag when `k > m` and an exact finite threshold is unavailable. For CQR, use the prescribed conformity score and calibration correction. Produce 80% and 90% intervals as primary outcomes; use 95% only where calibration size supports it and label small-sample limitations.

**Metrics:** PICP, MPIW, NMIW with the denominator stated, and interval score, with point metrics alongside. Record calibration count, rank, threshold, and interval failures per run.

**Deliverables:** per-project lower/upper bounds and interval metadata; interval metric tables and coverage/width plots.

**Gate:** Endpoints finite and ordered; evaluation uses untouched outer tests; nominal level, calibration count, and rank are auditable. No claim of conditional coverage.

### Phase 6 — China training-data availability experiment

**Work:** Use fixed outer test and calibration rows within each repetition. Vary only the proper model-fit sample, with 75%, 50%, and 25% fractions and ten recorded subsamples at each reduced size. The 100% condition is the existing full-pool CHN-R1 run, after source/configuration/split/prediction/metric identities are verified. Apply all tuning and preprocessing within each reduced fit subset. Do not draw calibration or test rows into training. Keep all method comparisons paired on the same splits. User decision dated 2026-12-05 limits the experiment to CHN-R1 (`AFP`); all training-size results are descriptive and plan-locked after standard test outputs were inspected.

**Deliverables:** completed 300-subset run `outputs/experiments/china_training_availability-china-2026-12-05T052742+0000/`, audited sample counts/predictions/intervals/metrics, and descriptive summaries in `docs/results/china_training_availability_v0.5.md` plus its CSV tables. No p-values or inferential claims are included.

**Gate:** Passed. Calibration and test membership is identical across all fractions within an outer repetition; only the fitting subset size changes. All 300 subsets are without replacement and are contained in the proper-fit pool.

### Phase 6B — Chronological evaluation (new strategy track)

**Priority:** Kitchenham chronology is on hold per user direction. ISBSG remains optional and requires approved access plus exact release/date semantics. Use Desharnais `YearEnd` and NASA93 `year` only as explicitly labelled annual-ordering sensitivities. Do not claim chronological validation for China or COCOMO81 without valid project dates.

**Kitchenham design conditions:** `First.estimate` is a direct historical estimate benchmark, not a predictor for a model intended to independently estimate the same outcome. For model development, restrict candidate fields to a clearly labelled retrospective/chronological scenario unless field-level availability is evidenced. The public 10-field ARFF gives `Actual.start.date`, `Actual.duration`, and `Estimated.completion.date`; it does not expose a dedicated observed actual-end-date field. Treat `start + duration` as a derived completion-date proxy only after validating duration semantics, date convention, and row-level consistency. Never silently substitute `Estimated.completion.date` for actual completion.

For each target project, include in its training pool only projects whose completion is established before the target start. Use an expanding historical design; fit all transforms and tuning only on earlier projects. Require a prespecified minimum historical fit size; report ineligible targets. For intervals, calibration projects must also have completed before the target start and remain separate from model fitting. Report unsupported coverage levels when the historical calibration sample cannot support the finite-sample rank. No randomized outer split may be presented as chronological validation.

**Deliverables:** source/date semantics audit; chronology eligibility table; saved per-target fit/calibration/test membership; retrospective-versus-chronological metrics; direct `First.estimate` comparison; all-row and outlier-excluded sensitivity.

**Gate:** chronology date meaning and duration-derived completion rules are verified before results; target effort and its own post-outcome fields never enter target predictors.

### Phase 7 — Dataset-specific robustness and diagnostics

Run only prespecified comparisons and label them clearly:

- China component versus aggregate feature sets; confirm exclusion of effort-derived fields.
- NASA93 with/without `year`.
- COCOMO81 one-hot versus documented multiplier encoding.
- Desharnais fold-imputation versus complete cases; primary ex-ante `Length` exclusion versus a separately labeled post-planning sensitivity; component versus aggregate function-point representation.
- Raw versus log effort on each dataset.
- Duplicate/highly similar project review, target and predictor distribution checks, and justified outlier sensitivity.

**Deliverables:** sensitivity configuration/results, data-quality decisions, diagnostics, and a limitations log.

### Phase 8 — Inference and explainability

**Work:** Use paired project-level comparisons for common test predictions. Estimate paired bootstrap confidence intervals for metric differences and apply prespecified paired tests only where the sampling design supports them. Do not treat overlapping repeated-CV folds as independent. Apply multiple-comparison correction where warranted and report effect sizes, assumptions, and adjusted p-values. Keep bootstrap uncertainty for metric comparisons distinct from bootstrap-based predictive intervals; any predictive-interval bootstrap requires a separately specified algorithm, target estimand, and small-sample sensitivity plan before inclusion. For selected tree models, calculate permutation importance or SHAP on clearly specified data; repeat across training samples and report ranking stability. Interpret explanations as fitted-model associations, not causal effects; note correlated-feature ambiguity.

**Deliverables:** comparison tables, confidence intervals/tests, feature-importance distributions and rank stability summaries.

**Gate:** Inferential unit and resampling assumptions are stated and valid; no significance claim is based on pseudo-replicated folds.

### Phase 9 — Batch reporting and reproducibility package

**Work:** Add a non-interactive command to run registered audits and experiments from configuration. Save run metadata, versions, seeds, checksums, split indices, predictions, intervals, metrics, and logs. Generate human-readable summaries and manuscript-ready figures. Provide environment/setup instructions and provenance/licence notices. Keep generated data and model artifacts out of version control when size or licence requires it.

**Expected outputs:**

- `dataset_overview.csv`
- `column_profiles.csv`
- `leakage_and_quality_review.csv`
- `run_report.json`
- `experiment_config.json` and split indices
- `predictions.csv` and `intervals.csv`
- `point_metrics.csv`, `interval_metrics.csv`, `paired_comparisons.csv`
- `feature_importance.csv`, diagnostics, and figures

**Gate:** A clean environment can reproduce a documented run from raw files and config, or report exactly which unavailable source/input prevents it.

### Phase 10 — Optional demonstration app

Build only after the research pipeline is stable. Streamlit accepts a selected dataset/model and validates required fields, numeric ranges, and categories. Display point prediction, unit, interval level and bounds, explanatory factors, data/model/config version, and concise limitations. Support export with a timestamp and provenance. Clearly label this as a research demonstration, not a production or contractual estimator.

**Gate:** UI loads serialized artifacts from the pipeline, rejects invalid/incompatible input, and never presents post-outcome variables as ex-ante inputs.

## Verification and scientific acceptance

The requirements specification calls for verification; implementation should include automated checks for:

- CSV/ARFF reading, ARFF byte/category decoding, and clear parse errors.
- Expected target discovery and unit/config consistency; missing target and invalid target reporting.
- Sentinel normalization, duplicate detection, schema-role completeness, and raw-file checksum stability.
- Train/calibration/test disjointness, deterministic splits, and train-only fit boundaries for preprocessing/tuning.
- Conformal finite-sample rank boundaries, including minimum calibration sizes (4 for 80%, 9 for 90%, 19 for 95%) and `k > m` handling.
- Interval ordering/finiteness, nonnegative effort predictions, inverse target transformation, and metric calculations on hand-checkable examples.
- Paired comparison alignment and multiple-comparison output fields.
- End-to-end smoke run on small synthetic CSV/ARFF fixtures, independent of licensed benchmark data.

Scientific acceptance requires every included dataset to have resolved provenance, target/unit, and defensible primary feature set; all preprocessing and tuning to obey split boundaries; all primary metrics and intervals to be exported per dataset; limitations and assumptions to be reported; and each required experiment to be reproducible from saved configuration and seeds. Excluded or unresolved requirements must have a documented rationale.

## Delivery sequence and decision gates

| Order | Milestone | Exit decision |
|---|---|---|
| 0 | Protocol frozen | Is the primary analysis specified before final results? |
| 1 | Sources audited | Are selected file versions, hashes, targets, units, and licences clear? |
| 2 | Feature roles approved | Is every column classified and primary ex-ante set defensible? |
| 3 | Data pipeline verified | Are transformations deterministic and split-safe? |
| 4 | Point models complete | Are baselines comparable and native-unit metrics valid? |
| 5 | Intervals complete | Are calibration ranks, coverage, width, and limitations reported? |
| 6 | China scarcity complete | Do only fitting sample sizes vary within fixed calibration/test splits? |
| 6B | Chronological study complete | Are date semantics validated and only projects completed before each target start used for fitting/calibration? |
| 7 | Robustness complete | Are dataset-specific sensitivities predeclared and separately labeled? |
| 8 | Inference/explanations complete | Are comparisons paired, uncertainty-aware, and non-causal in interpretation? |
| 9 | Reproducibility package complete | Can a run be audited and reproduced from config and provenance? |
| 10 | Optional app | Does the app faithfully consume research artifacts and disclose context? |

Do not advance a dataset past its gate by silently assuming a source version, unit, mapping, or field timing. Other datasets with cleared gates may proceed independently.

## Follow-up work (not v0.5 completion blockers)

The items below are maintenance or future-research work. They do not reopen v0.5 results or authorize a new analysis.

1. **Reproducibility for future experiments:** record the full Git revision, branch and dirty-tree state; CV folds, scores, and candidate results; and structured warning events that distinguish model-fit warnings from artifact-writing warnings. Preserve historical manifests with null/unrecorded fields; do not backfill unavailable provenance.
2. **Automated verification:** add synthetic-data tests for parsing, split integrity, train-only preprocessing, conformal rank edge cases, metrics, paired inference, and run-manifest outputs before the next substantial release. Add CI after the local test suite is stable.
3. **Research scope gates:** keep COCOMO81 and DES-S2 excluded, Kitchenham on hold, and ISBSG deferred. Resume any branch only after its specific rights/source/timing gates and a separate user decision are satisfied. Strict ex-ante predictors remain unapproved. The ISBSG route is now planned as a separate Study 2 in `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`, with gate documents under `docs/research/study2/`; that plan does not reopen v0.5.
4. **History retention:** the current distribution policy removes raw datasets from the current Git tree but leaves them in earlier public commits. No history rewrite has been performed. Preserve history for now; reconsider a targeted removal only if exact-source rights evidence or a substantiated rights-holder request warrants it, and then use a separately reviewed, coordinated operation.
5. **Research disclosures:** preserve the post hoc timing disclosure for the 75 paired tests, descriptive-only status for training-size and secondary analyses, and the extreme finite `log1p` extrapolation results. Any change to model handling or hypothesis family requires a dated amendment and new run IDs.
6. **Optional work:** bootstrap predictive intervals remain outside v0.5 until separately specified; the existing bootstrap covers paired metric uncertainty. The demonstration application remains deferred.

**On hold per user direction:** Kitchenham licensing follow-up, chronological design/implementation, and estimate-versus-actual calculations. Do not resume this branch unless the user directs it.
