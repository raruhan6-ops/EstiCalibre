# Implementation Plan for a Planning-Stage Effort Estimation Study

**Workstream:** Study 2, separate from frozen EstiCalibre v0.5  
**Plan status:** Proposed gated plan; no dataset acquisition, purchase, external contact, or model run authorized by this document  
**Primary candidate:** ISBSG Development and Enhancement data, exact release to be determined by audit  
**Prediction moment:** At the end of formal project planning and before execution begins  
**Prepared:** 2026-12-06

> **Amendment 1 (2026-12-06), data source change.** At the researcher's direction the study must use free data, so the paid ISBSG route is dropped. Study 2 now uses the **SiP** task effort dataset (CC BY-NC-ND 4.0) at **task level**. Its cutoff is the moment the task estimate is recorded, its target is `HoursActual`, and its baseline is `HoursEstimate`. The gate sequence below still applies, read with "release" meaning the pinned SiP commit. The ISBSG-specific text is kept for the record. See `docs/research/study2/gate0_study_brief_and_prediction_contract.md` §8A, `docs/research/study2/gate1_release_access_register.md` §3.3, and `docs/research/study2/gate2_sip_field_audit_register.csv`. D13–D15 were approved on 2026-12-06. Gate 2 is GO for SiP. Gate 3 passed on 2026-12-06: `docs/research/study2/Study2_SiP_Protocol_v1.0.md` was locked as drafted (see `Study2_SiP_Protocol_v1.0_lock_record.md`). Gate 4 passed on 2026-12-06: Part A (primary pipeline) and Part B (training-size, sensitivities 1–6, importance, seed diagnostics), 37 synthetic tests. Gate 5 complete on 2026-12-06: the SiP integrity run passed and the full run was executed once from commit `86180a9`. Primary result: C vs A\* d̄ = −0.047 h, 95% CI [−0.264, +0.178], no demonstrated difference. See `docs/research/study2/gate5_results_record.md`. Gate 6 post-hoc descriptive analysis (not prespecified) recorded on 2026-12-06 in `docs/research/study2/gate6_posthoc_analysis.md`. It finds that large tasks carry about two-thirds of the error, that split-conformal coverage depends on task size (CQR is better there), and that 36% of tasks record actual = estimate. See `docs/research/study2/gate4_pipeline_verification.md`.

> **Study 3 (2026-12-07), second free dataset.** At the researcher's direction a second planning-stage dataset is added: **CESAW** (Nichols 2019, KiltHub doi 10.1184/R1/9922697.v1, CC BY 4.0), 61,817 TSP tasks with planned and actual minutes from three organisations, 2010–2017. Study 3 follows the same gates and reuses Study 2's conditions, primary contrast (C vs A\*) and endpoints, as a replication. Gate 0 brief drafted 2026-12-07 in `docs/research/study3/gate0_study_brief_and_prediction_contract.md`; decisions S3-D0 to S3-D8 approved 2026-12-07. Gate 1 done 2026-12-07: files pinned by SHA-256 and profiled (counts and dates only) in `docs/research/study3/gate1_cesaw_access_and_profile.md`; S3-D9 to S3-D13 (quarterly rolling origin, inclusion filter, organisation handling, unit) approved 2026-12-07. Gate 2 audit 2026-12-07 (`docs/research/study3/gate2_cesaw_field_and_timing_audit.md`): conditional GO. Process Dashboard guidance tells members to correct estimates during the project, so `task_plan_time_minutes` is treated as a possibly revised recorded plan (Class C); S3-D14 approved 2026-12-07 as (c): CESAW continues to Gate 3, and JOSSE follows as Study 4 under its own Gate 0. Gate 3 passed 2026-12-07: `docs/research/study3/Study3_CESAW_Protocol_v1.0.md` locked as drafted (see `Study3_CESAW_Protocol_v1.0_lock_record.md`). Main timing risk: plan values may have been revised by replanning, and the data keep no plan history.

## 1. Purpose and decision boundary

This plan describes how to test the original proposal's planning-stage, uncertainty-aware effort estimation contribution after the historical benchmark review found no evidence that the stored predictors in the current China, NASA93, or Desharnais files were available before project execution.

It preserves two distinct studies:

| Study | Question | Status | Required boundary |
|---|---|---|---|
| Study 1 | How do point and interval methods behave on the frozen retrospective benchmark panels? | Completed under v0.5 | Preserve protocol, panels, results, manifests, and claims unchanged. |
| Study 2 | Can planning-stage data predict eventual project effort, and does ML add value to the planning estimate already available at that time? | Proposed | New data audit, estimand, protocol, run IDs, and reporting. Proceed only after all gates pass. |

This plan itself does not prove that ISBSG is suitable. ISBSG's official website currently advertises a 2026 release, more than 13,718 project records, and a free sample. These are catalogue-level statements; they do not show that the obtained release/sample contains the needed fields, exact timing evidence, sufficient complete observations, or usable publication rights. See [ISBSG Development and Enhancement Data](https://www.isbsg.org/development-and-enhancement-data/). Older field dictionaries are leads only and cannot stand in for the dictionary of the exact release analyzed.

## 2. Research objective and questions

### Primary objective

Evaluate effort predictions made using information documented as available at a defined planning-stage cutoff, and quantify whether a machine-learning model improves on the planning effort estimate already recorded for the same project.

### Proposed research questions

1. **Baseline value:** How accurately does the recorded planning effort estimate predict final recorded effort?
2. **ML value without the existing estimate:** How accurately can a model predict final effort using other approved planning-stage fields, without using the recorded planning estimate?
3. **Incremental hybrid value:** Does adding approved planning-stage project information to the recorded planning estimate improve point accuracy and interval quality?
4. **Uncertainty quality:** What empirical coverage, width, and interval-score tradeoffs result from the selected interval methods?
5. **Limited training data:** How do performance and uncertainty summaries vary as the proper-fit sample is reduced, with calibration and test projects held fixed within repetitions?
6. **Temporal generalization (conditional):** If the release contains reliable project chronology and sample sizes support it, how does performance change when training projects precede test projects in time?

The primary point-prediction endpoint should be MAE in native effort units. The primary contrast should be the hybrid model versus the recorded planning-effort baseline, on exactly paired test projects. Secondary endpoints and interval comparisons must be specified before looking at held-out results.

> **Amended 2026-12-06 (Gate 0 decisions D4–D6, `docs/research/study2/gate0_study_brief_and_prediction_contract.md`):** a calibrated planning baseline A\* is added: the recorded estimate rescaled by a one-variable model fitted on proper-fit projects only. The sole primary contrast is now hybrid C versus A\*. C versus the raw estimate A is the key secondary contrast. Condition A receives split-conformal intervals. Paired absolute log error is the key secondary point endpoint. The text above is kept unchanged for the record.

## 3. Prediction contract and eligible fields

Before feature review, define in the protocol:

- **Decision cutoff:** the end of formal project planning and before execution activities begin, operationalized using the source dataset's field definitions and data collection process.
- **Population:** the project types and organizations the released dataset can support; do not imply broader coverage than the data provide.
- **Target:** final recorded total project effort, with the exact field, units, inclusion rules, and quality codes stated.
- **Planning estimate baseline:** the field representing effort estimated at the designated planning stage, if the exact release defines and supplies one.
- **Eligible predictor rule:** a feature is eligible for the primary model only if the exact-release documentation establishes it was available at or before the cutoff and it is not derived from post-cutoff execution/outcome information.

Use three locked model conditions if the audit supports them:

| Condition | Inputs | Interpretation |
|---|---|---|
| A: Planning baseline | Recorded planning effort estimate only; no fitting/tuning of the baseline value | Performance of the estimate already available during planning. |
| B: ML without planning estimate | Other approved planning-stage predictors, excluding the recorded planning estimate | Whether project information supports a new model estimate without the human/planning estimate. |
| C: Hybrid | Planning estimate plus other approved planning-stage predictors | Whether ML adds value over the planning estimate. |

All conditions must use identical project-level fit/calibration/test membership. Target, actual effort, post-cutoff size, realized productivity, final team details, actual schedule, defects discovered during execution, and other post-cutoff fields are excluded from predictors. Sensitivity-only fields must remain out of the primary feature set and be clearly labelled if approved for a separately specified sensitivity analysis.

## 4. Gated delivery sequence

### Gate 0 — Confirm study direction and governance

**Tasks**

1. Confirm that Study 2 is the desired route toward the original planning-stage claim, separate from the completed v0.5 study.
2. Confirm the prediction cutoff and target wording with the supervisor/coauthors before dataset filtering.
3. Determine the responsible institution, data owner, access authority, and whether ethics/privacy review is required for the proposed data and intended use.
4. Establish who may access raw restricted records, where they may be stored, and which derived outputs can be shared.

**Exit criteria**

- Written study brief approved by the research supervisor/team.
- Governance, privacy, storage, and ethics requirements identified.
- No dataset purchase or external communication occurs without the appropriate explicit approval.

### Gate 1 — Obtain the exact-release documentation/sample for evaluation

**Tasks**

1. Identify the exact ISBSG release and exact free-sample or research-access package under consideration.
2. Obtain the data dictionary, quality codes, release notes, sample description, data-use licence/terms, and any field-level usage restrictions corresponding to that release.
3. Record the document and data file versions, retrieval dates, checksums where permitted, and provenance.
4. Verify that planning estimate fields and final actual effort are present in the exact package, not merely described in a different release's documentation.
5. Review whether free sample access is adequate for feasibility analysis only or whether the full repository would be required. Do not infer sample size from the public catalogue's total project count.

**Exit criteria**

- Exact release and matching dictionary identified.
- Access terms and redistribution restrictions understood well enough for research planning.
- The sample can be inspected lawfully under the acquired terms.

**Stop condition**

If the data cannot be obtained under acceptable terms, pause this route. Do not begin a model run using an undocumented or mismatched sample.

### Gate 2 — Release-specific data, timing, and rights audit

Create an audit record before developing a feature panel. Include:

1. Exact release/sample ID, version, retrieval date, checksums if allowed, file inventory, and dictionary version.
2. Counts before and after each documented quality filter, with reasons.
3. Project identifiers and their uniqueness; duplicates, repeated project records, or multiple releases of one project must be handled at project level.
4. Target definition, units, missingness, range, quality rating, and whether the field represents actual total effort versus another effort concept.
5. Planning estimate definition, units, quality, missingness, and explicit timing relative to the chosen cutoff.
6. Every candidate predictor's definition, value type, quality code, planned/actual status, cutoff availability, and leakage assessment.
7. Data-rights/access restrictions for analysis, publication of aggregate results, code, trained models, example records, and derived artifacts.
8. The number of eligible projects complete on target, planning baseline, and candidate primary fields; characterize the number available for fit, calibration, and test before selecting splits.
9. Whether the free sample is representative enough for feasibility or is a selected subset that makes generalization claims inappropriate.

Use a release-specific evidence table:

| Field | Definition in exact release | Evidence of planning-stage availability | Quality/missingness | Leakage risk | Primary decision | Evidence citation |
|---|---|---|---|---|---|---|
| planning effort estimate | Pending audit | Pending | Pending | Pending | Pending | Pending |
| actual effort target | Pending audit | Outcome by definition; target only | Pending | Target only | Pending | Pending |
| candidate predictor | Pending audit | Pending | Pending | Pending | Pending | Pending |

**Exit criteria**

- Each primary field has exact-release evidence of semantics and cutoff availability.
- Target and baseline are understood and usable.
- Eligible sample size and quality support the planned partition/calibration design, or a revised design is justified before results are examined.
- Rights permit the planned analysis and publication; raw sharing rules are documented.

**No-go outcomes**

- The exact release does not contain a planning estimate and actual effort with clear definitions.
- The usable sample is too small or selected in a way that defeats a credible project-level fit/calibration/test evaluation.
- The planning estimate or primary predictors have ambiguous timing that cannot be resolved.
- Terms do not permit the intended research use or publication.

If a no-go condition occurs, document it and consider an alternative release or prospective collection. Do not silently substitute an older data dictionary or relax the timing rule.

### Gate 3 — Lock the new protocol before result access

Only after Gate 2 passes:

1. Write and date a separate Study 2 protocol. Keep all v0.5 documents and historical outputs unchanged.
2. Freeze the prediction cutoff, target, population, exact release, eligibility filters, data-quality rules, field list, and handling of quality ratings/missing fields.
3. Freeze the three primary model conditions and their shared split membership.
4. Specify project-level split design. Use chronological evaluation only if the date field is valid and the remaining data support it; otherwise justify a grouped random split and state its limits.
5. Specify training-only imputation, encoding, scaling, and tuning.
6. Specify a modest model set, tuning grids, inner-fold strategy, seeds, and compute limits.
7. Specify interval methods, coverage levels, calibration sample sizes, metrics, uncertainty intervals, and diagnostic plots.
8. Specify the primary contrast, test, multiplicity scope, bootstrap unit, and all secondary/descriptive analyses.
9. Define policies for extreme predictions, unsupported inputs, extrapolation, and model failures before result inspection.
10. Define model explanation methods and their scope; explanations are model associations, not causal effects.
11. Set new run IDs and manifest fields: release ID/hash where allowed, data-use permissions, configs, field decisions, split IDs, code commit, dependency versions, CV details, warning records, predictions, intervals, and audit hashes.

**Exit criteria**

- Dated protocol and configs reviewed and locked.
- Primary and sensitivity analyses clearly separated.
- No held-out result table has been used to alter features or hypotheses.

### Gate 4 — Pilot pipeline and verify leakage controls

Use a small synthetic dataset first. Do not use held-out ISBSG results to debug or choose methods.

1. Add configuration support for the approved release-specific feature set without changing the v0.5 default configurations.
2. Use fit/calibration/test membership that is identical for Conditions A, B, and C.
3. Verify projects cannot cross partitions if multiple rows map to the same project.
4. Fit all imputation, encoding, scaling, and tuning on proper-fit data only.
5. Check the planning baseline is evaluated directly and not accidentally recalibrated or trained using target outcomes.
6. Check that all outcome and post-cutoff fields are absent from the primary predictors.
7. Exercise interval generation, edge cases, warning/CV artifact records, manifests, and artifact-index output with synthetic fixtures.
8. Test denial of unapproved feature configurations and rights-sensitive raw-data export paths as applicable.

**Exit criteria**

- Synthetic integration run passes and produces auditable artifacts.
- A leakage audit shows all transformations/tuning are fit-contained.
- Baseline/model comparisons pair the same project IDs and ordering.

### Gate 5 — Run Study 2 under the locked protocol

1. Generate and archive split indices before fitting.
2. Run one controlled pilot seed on the audited release; inspect only pipeline integrity and warnings, not comparative outcome results. Record whether the protocol permits this pilot as non-final.
3. If pilot decisions alter the design, document a dated amendment before final result access and create distinct run IDs.
4. Execute the complete locked runs for Conditions A–C and approved interval methods.
5. Save all fit-level CV results, candidate parameters/scores, warnings by stage, predictions, intervals, metrics, split IDs, and provenance.
6. Run the post-fit artifact and pairing audits before inferential summaries.
7. Open the held-out result tables only after the run-completeness audit passes.

**Exit criteria**

- No unexpected missing, duplicate, or non-finite prediction records.
- Same paired projects for baseline and model contrasts.
- Intervals finite and ordered; all calibration/test roles correctly separated.
- All warning records classified by model/stage; unexplained warnings investigated.
- Rights-compliant artifact handling verified.

### Gate 6 — Analyze and report

Primary reporting:

- Baseline, ML-only, and hybrid MAE on the same projects, with a prespecified paired-project uncertainty analysis.
- Prediction interval coverage and width together at each prespecified level.
- Training-size and temporal results as secondary analyses only if locked and sufficiently supported.
- Performance by project subgroups only where sample sizes allow interpretable estimates; avoid overfitting subgroup narratives.
- Model explanations with stability/limitations and no causal claims.
- Sensitivity to data-quality filters and release quality ratings, where prespecified.
- Failure/tail behavior and out-of-range warnings, not just average scores.

Discussion must distinguish statistical uncertainty from prediction intervals, marginal from conditional coverage, and planning-stage evidence from any result lacking verified temporal semantics. State that external validity is limited to the audited release/sample and evaluated population.

### Gate 7 — Paper(s) and prototype

Prepare two connected but separable research outputs:

- **Paper A / Study 1:** v0.5 retrospective benchmark results. Keep all estimates explicitly retrospective and disclose post hoc inference and extreme extrapolations.
- **Paper B / Study 2:** planning-stage study only if Gates 1–6 pass. Its primary comparison is the recorded planning estimate against ML-only and hybrid conditions.
- **Thesis or programme synthesis:** may connect both studies while keeping distinct populations, estimands, protocols, and results.

Build the estimator prototype only after Study 2 establishes an audited feature contract and appropriate validation. The interface should reject unsupported/missing inputs, show the planning cutoff assumptions, provide the point estimate and interval, explain relevant model behavior, and warn when an input is outside the training support. Do not describe it as production-ready absent deployment-appropriate external validation and governance.

## 5. Work packages and artifacts

| Work package | Required artifacts | Owner/approval point |
|---|---|---|
| Study framing | Study 2 brief, prediction contract, research questions | Researcher + supervisor |
| Data access | Exact release inventory, access/license register, storage plan | Researcher + data owner/institution |
| Data audit | Release-specific dictionary map, row/field audit, timing/leakage register, sample-flow diagram | Researcher; review before protocol lock |
| Protocol | Dated protocol, analysis plan, configs, split plan, hypotheses | Research team; freeze before held-out result inspection |
| Engineering | Separate configs, synthetic tests, artifact formats, provenance and warning records | Researcher/software maintainer |
| Execution | Immutable run folders, manifests, splits, CV results, warnings, predictions, intervals, metrics | Automated runner + audit reviewer |
| Reporting | Tables, figures, model explanation audit, limitations, reproducibility instructions | Researcher + supervisor/coauthors |
| Prototype | Validated feature form, inference interface, interval/explanation display, unsupported-input warnings | Only after Study 2 completion and rights review |

## 6. Suggested sequence and schedule

This is a dependency sequence, not a promise that access gates will clear within fixed calendar dates.

| Phase | Work | Gate/output |
|---|---|---|
| 1 | Supervisor decision, prediction contract, ethics/access scoping | Gate 0 approval |
| 2 | Obtain exact-release sample, matching dictionary, and terms | Gate 1 package |
| 3 | Audit fields, timing, quality, sample size, rights | Gate 2 go/no-go decision |
| 4 | Freeze protocol, primary contrast, splits, metrics, and configs | Gate 3 locked Study 2 protocol |
| 5 | Implement isolated config and synthetic leakage/artifact tests | Gate 4 validation |
| 6 | Controlled pipeline pilot, amendments if necessary, full run | Gate 5 audited run |
| 7 | Statistical analysis, report, literature update, supervisor review | Gate 6 completed Study 2 |
| 8 | Paper drafting and optional prototype | Gate 7 deliverables |

Dataset access, academic pricing, approval timelines, and the eligible sample size are unknown until the exact release is reviewed. Plan schedule and budget only after those facts are established.

## 7. Risks and responses

| Risk | Consequence | Response |
|---|---|---|
| The exact release has different fields/timing than an older dictionary | Planning-stage claim invalid or narrower than planned | Use exact-release documents and gate field approval on them. |
| The free sample is selected or too small | Fit/calibration/test and interval evaluation unstable | Treat it as a feasibility sample; seek approved access or stop. Do not extrapolate from catalogue totals. |
| Planning estimates and actual effort have incompatible definitions/units | Invalid baseline comparison | Verify units and transformations; define a justified mapping before protocol lock or reject the dataset. |
| Planning estimates missing for many projects | Paired comparison loses representativeness | Report flow/missingness; define complete-case eligibility before results; reassess feasibility. |
| Duplicate or multiple records per project | Leakage across partitions and false sample size | Identify independent project key; split and bootstrap by project. |
| Rights restrict derived results/model release | Cannot publish or share planned artifacts | Review terms before analysis; separate private raw data from allowed aggregates/code. |
| Nominal conformal coverage fails under drift or heterogeneity | Misleading interval claims | Report calibration assumptions, temporal/subgroup diagnostics where supported, and limits. |
| Small samples invite model/feature over-selection | Optimistic performance and unstable explanations | Keep model set modest, predeclare comparisons, and report uncertainty/stability. |
| Prototype is overclaimed | Users may treat research output as operationally validated | Gate the prototype after evaluation; display applicability and extrapolation limits. |

## 8. Immediate next actions

1. Review and approve (or revise) the Study 2 prediction contract with the supervisor.
2. Identify the exact ISBSG release/sample that could be accessed; obtain its matching field dictionary and terms before any purchase or external contact.
3. Create a private, rights-compliant audit workspace only after access is authorized.
4. Complete Gate 2 using actual release artifacts. Do not assume the older 2017 field definitions apply to the 2026 release.
5. Make and record a go/no-go decision. If ISBSG fails, evaluate a named alternative or prospective collection under the same timing rule rather than falling back to unverified fields in old benchmarks.
6. Only after a go decision, write and lock the separate Study 2 protocol and implementation specification.

No data acquisition, purchase, outreach, ethics submission, protocol approval, or modeling is authorized merely by this plan.

## 9. Relationship to project files

- Original Proposal 9 (supplied as a Word file; kept outside the repository).
- Integrated proposal and implementation guideline: `docs/research/Unified_Research_Proposal_and_Implementation_Guideline.md` and its DOCX counterpart.
- Negative historical feature-timing finding: `docs/research/ex_ante_feature_timing_evidence_log.md`.
- Detailed timing evidence requirements: `docs/research/ex_ante_evidence_requirements_2026-12-06.md`.
- Retrospective manuscript draft: `docs/research/manuscript_draft_retrospective_uncertainty_v0.5.md`.
- Frozen Study 1 boundary: `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`.
- Existing dataset rights/provenance: `source_register.csv` and `DATA_DISTRIBUTION.md`.
- Gate working documents (drafts, 2026-12-06): `docs/research/study2/gate0_study_brief_and_prediction_contract.md` (decisions D0–D8, including a proposed calibrated baseline A* and scale-free secondary endpoint), `docs/research/study2/gate1_release_access_register.md` (catalogue observations; free sample appears to be the Oct 2025 V4 release, not 2026), `docs/research/study2/gate2_audit_procedure.md`, and `docs/research/study2/gate2_field_audit_register.csv`.

## 10. References to verify at execution time

- [ISBSG Development and Enhancement Data](https://www.isbsg.org/development-and-enhancement-data/) — official page currently advertises the 2026 release, 13,718+ projects, and a free sample. These catalogue claims do not establish the sample's timing semantics or eligible count.
- [ISBSG Academic Research Projects](https://www.isbsg.org/academic-research-projects/) — use for literature discovery, not as evidence that the proposed comparison is novel.
- [ISBSG Project Data Subscription](https://www.isbsg.org/product/project-data-subscription/) — official page may require access verification; confirm current terms and academic options directly before planning purchase.
- Older ISBSG field descriptions cited in the unified guideline are preliminary leads only; obtain and cite the dictionary for the actual release.

---

**Decision rule:** Study 2 proceeds only when exact-release documentation, sample quality/size, predictor timing, target compatibility, and data rights all pass review. Otherwise, close the dataset path with a documented negative result and choose a different authorized estimand or prospective collection. Frozen v0.5 remains unchanged in all cases.
