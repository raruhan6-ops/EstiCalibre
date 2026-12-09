# Study 3 Brief and Prediction Contract (Gate 0)

**Workstream:** Study 3, planning-stage task effort estimation on a second free dataset (CESAW). It is separate from frozen EstiCalibre v0.5 and from Study 2.
**Implements:** Gate 0 of `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`, which Study 3 follows as Study 2 did.
**Status:** **Approved 2026-12-07.** The researcher approved decisions S3-D0 to S3-D8 (§8) as recommended. S3-D9 to S3-D12 are deferred until the Gate 1 profile. This is not a protocol.
**Governance context:** Personal, independent research project. The researcher is the sole approver.
**Prepared:** 2026-12-07

This brief fixes what Study 3 claims, at which moment, and about which outcome, before any CESAW data are downloaded or analysed. Until this brief was written, only public metadata had been read: the KiltHub record, the dataset README, and the CESAW paper (Jones & Nichols 2021). No data file has been downloaded.

## 1. Study in one paragraph

Study 2 found, on one company's task records (SiP), that a two-parameter calibration of the developer's own estimate (A\*) was as accurate as machine learning that also used task metadata (C). Study 3 asks whether that finding holds in a different setting: industrial task records from three organisations that used the Team Software Process (TSP), where each task's effort was planned before work on it began. It uses the same conditions, primary contrast, endpoints and interval methods as Study 2, so the two studies can be compared side by side. The results are reported separately and never pooled. It is a retrospective analysis of process-documented planning records, not a prospective trial.

## 2. Data source

| Item | Value |
|---|---|
| Dataset | CESAW Project Data Fact sheets (Composing Effective Software Assurance Workflows), William R. Nichols, Carnegie Mellon University / Software Engineering Institute |
| Record | KiltHub (CMU figshare) article 9922697, version 1, published 2019-10-10. DOI 10.1184/R1/9922697.v1 |
| Licence | **CC BY 4.0** (from the KiltHub API, read 2026-12-07). Attribution is required. Derivatives and redistribution are permitted |
| Files | README.txt, CESAW_task_fact.csv (5.5 MB), CESAW_time_fact.csv (19.6 MB), CESAW_Project_Data.csv, CESAW_project_summary.csv, CESAW_Component_Data.csv, CESAW_size_facts.csv, CESAW_defect_facts.csv. About 32 MB in total |
| Task table (README) | 61,817 rows, 12 variables: `project_key`, `person_key`, `team_key`, `wbs_element_key`, `plan_item_key`, `task_actual_start_date`, `task_actual_complete_date`, `task_actual_time_minutes`, `task_plan_time_minutes`, `phase_key`, `phase_short_name`, `process_name` |
| Setting (paper) | Three organisations (avionics, business intelligence, design automation) using TSP and the Process Dashboard. Implementation 2010–2017 |
| Companion paper | Jones, D. M., & Nichols, W. R. (2021). *The CESAW dataset: a conversation*. arXiv:2106.03679 |

**Known discrepancy (to resolve at Gate 1).** The README says 35 projects. The paper lists 5 + 16 + 15 = 36 projects across the three organisations.

## 3. Prediction contract

| Element | Proposed wording | Decision |
|---|---|---|
| Prediction moment (cutoff) | Immediately before the first recorded work on the task (`task_actual_start_date`). CESAW has no timestamp for when the plan value was entered, so the cutoff is defined by the process, not by a recorded estimate date | S3-D1 |
| Unit of analysis | One task record in `CESAW_task_fact.csv`. Tasks are nested in projects, and projects in organisations. The project is the cluster for bootstrap. Whether a task can appear in several rows (for example, one per person) is checked at Gate 2 | S3-D2 |
| Target | `task_actual_time_minutes`, the total effort logged against the task, converted to hours (÷ 60) to match Study 2's unit | S3-D3 |
| Planning baseline | `task_plan_time_minutes` in hours: the effort planned for the task. Accepted as a planning-stage estimate on process evidence only (§3.1) | S3-D4 |
| Eligible predictors | Fields that define the planned task: organisation, project, team, person, process phase and process name. History features (for example, a person's past actual/plan ratio) are allowed only if they are computed from tasks **completed** before the cutoff. The final list is set at Gate 2 | Gate 2 |
| Excluded by rule | Target; actual start and completion dates other than for ordering and history; anything from the time-log, defect or size *actual* files that describes the task's own execution; any project-level actual or summary computed over the whole project | Fixed |

### 3.1 Main timing risk: replanning

TSP plans tasks before work starts. The paper also reports that teams replanned roughly quarterly, and that Nichols would "expect replanning if a task went way beyond plan". The data keep no plan history. The recorded `task_plan_time_minutes` may therefore be a revised value, partly informed by work already done. If it is, the planning baseline (A, A\*) and condition C would be advantaged in the same direction, and the C vs A\* contrast is less affected than C vs B.

The evidence class is therefore **process-documented (Class B)**, as with Study 2's main population. Gate 2 must:
1. look for documentation of how the Process Dashboard stores plan time on replanning (overwrite, or keep the original);
2. propose any sensitivity subset that is defined **without** using task outcomes (for example, tasks started soon after a recorded launch or replan point, if such points can be identified); and
3. word the claim accordingly.

### One-sentence claim (proposed)

> Using only information that the TSP planning process records before work on a task begins, we predict each held-out task's logged effort, give a prediction interval, and compare both with the effort planned for the same task, in task records from three organisations, 2010–2017.

## 4. Conditions, primary contrast and endpoints

These are unchanged from Study 2 (its D4–D6), so the studies can be compared.

| Condition | Inputs | Point prediction | Interval |
|---|---|---|---|
| A: raw plan | `task_plan_time` | The plan itself | Split-conformal on calibration residuals of the raw plan |
| A\*: calibrated plan | `task_plan_time` | OLS of log actual on log plan, back-transformed (same estimator as Study 2) | Split-conformal; CQR via linear quantile regression |
| B: ML without the plan | Approved predictors only | Locked model set (Study 2's: ridge, random forest, gradient boosting) | Split-conformal, CQR, uncorrected quantile regression |
| C: ML with the plan | Plan + approved predictors | As B | As B |

- **Primary contrast:** C vs A\*. Paired difference in absolute error, in hours, on identical test tasks.
- **Key secondary:** C vs A (absolute error, hours), and C vs A\* on absolute log error.
- **Intervals:** PICP, MPIW and interval score at 80% and 90%.
- **Inference:** same family as Study 2 (stratified and cluster bootstrap, Holm adjustment for the key secondaries). The stratum and cluster definitions follow the split design chosen at Gate 1–2.

## 5. Research questions

| RQ | Short form | Depends on |
|---|---|---|
| 1 | Accuracy of the raw and calibrated plan (A, A\*) | Baseline passes Gate 2 |
| 2 | ML accuracy without the plan (B) | At least one approved predictor besides the plan |
| 3 | **Primary:** does C beat A\*? | S3-D5 |
| 4 | Interval coverage, width and score | S3-D5 |
| 5 | Effect of less training history | Sample size after Gate 2 |
| 6 | Stability over time and across organisations | Split design (S3-D9) |
| 7 | Does Study 2's finding replicate? A descriptive, side-by-side comparison of the two studies' results. Never pooled | Studies 2 and 3 complete |

## 6. Prior knowledge (disclosure)

Study 3 is designed **after** Study 2's results were seen, and the researcher knows some published CESAW results:
- Jones & Nichols (2021) fit `Actual = 1.5 × Estimate^0.85` (R² about 0.52) across 61,817 tasks, compared with `1.1 × Estimate^0.87` on SiP;
- Liu & Liu (2026, preprint) refitted their models locally on CESAW and report that their contextual model was close to the best estimator there.

Study 3 is therefore a **replication of a known pattern**, not a blind exploration. The analysis is still locked before any CESAW outcome is computed by this project, and that is what makes it confirmatory. The paper must state this history.

## 7. Governance and data handling

| Question | Proposed answer |
|---|---|
| Responsibility | The researcher (personal project) |
| Ethics | No institutional review. A secondary analysis of anonymised, openly licensed data; person keys are anonymous and not consistent across projects (README) |
| Raw data location | Researcher's workstation under git-ignored `data/raw/cesaw/`. Pinned by SHA-256 at Gate 1. Fetched by a download script rather than committed, to keep the repository small |
| What may be published | Code, configuration, protocol, aggregate results and figures. The licence also allows per-task outputs. Default: publish aggregates only, as in Study 2, and decide on per-task outputs at paper time |
| Attribution | Nichols, W. R. (2019). *CESAW Project Data Fact sheets* [Data set]. Carnegie Mellon University. https://doi.org/10.1184/R1/9922697.v1 (CC BY 4.0), plus the companion paper |

## 8. Decision log

| ID | Decision | Recommendation | Outcome |
|---|---|---|---|
| S3-D0 | Run Study 3 on CESAW, following the gated plan | Approve | Approved 2026-12-07 |
| S3-D1 | Cutoff = immediately before the first work on the task (§3) | Approve | Approved 2026-12-07 |
| S3-D2 | Unit = task record, project as cluster; check duplicates at Gate 2 | Approve | Approved 2026-12-07 |
| S3-D3 | Target = `task_actual_time_minutes` in hours | Approve | Approved 2026-12-07 |
| S3-D4 | Baseline = `task_plan_time_minutes` in hours, Class B evidence with the replanning caveat (§3.1) | Approve | Approved 2026-12-07 |
| S3-D5 | Conditions, primary contrast, endpoints and intervals as in Study 2 (§4) | Approve | Approved 2026-12-07 |
| S3-D6 | Data handling and publication as in §7 | Approve | Approved 2026-12-07 |
| S3-D7 | Disclose prior knowledge as in §6 and frame Study 3 as a replication | Approve | Approved 2026-12-07 |
| S3-D8 | Gate 1 = download the 8 files from KiltHub, record SHA-256 hashes, and profile **counts and dates only** (no plan/actual comparison) | Approve | Approved 2026-12-07 |

**Decisions deferred until the Gate 1 profile** (counts and dates only, no accuracy computed):
- **S3-D9: split design.** Options: (a) rolling-origin by task start date, pooled across organisations, with fit tasks completed before each origin (Study 2's rule); (b) project-grouped split; (c) rolling-origin within each organisation. The choice depends on how the three organisations' date ranges overlap.
- **S3-D10: inclusion filter.** For example: plan > 0, actual > 0, completion date present, and start date ≤ completion date. The paper notes placeholder work-breakdown items that were never estimated.
- **S3-D11: organisation handling.** Organisation as a predictor, organisation as a stratum, or per-organisation results as sensitivity analyses.
- **S3-D12: replanning sensitivity** (§3.1), if any outcome-free subset can be defined.

Any change to S3-D1 to S3-D5 after the Gate 1 profile must be a dated amendment with a reason, made before any held-out result is examined.

## 9. Boundary

With §8 approved, this brief authorises the Gate 1 download and a counts-and-dates profile only. It authorises no protocol lock or model run. Frozen v0.5 and Study 2 are unchanged.
