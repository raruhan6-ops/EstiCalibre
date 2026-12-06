# Study 2 Brief and Prediction Contract (Gate 0)

**Workstream:** Study 2, planning-stage effort estimation, separate from frozen EstiCalibre v0.5
**Implements:** Gate 0 of `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`
**Status:** Decisions D0–D7 approved 2026-12-06 (§8). **Amendment 1 (§8A), 2026-12-06:** the study switches to the free SiP dataset at task level; D9–D15 approved. With ISBSG dropped, D7–D8 apply only to the ISBSG record. This is not a protocol.
**Governance context:** Personal, independent research project (confirmed 2026-12-06). There is no supervisor, coauthor, institution, ethics office or funder; the researcher is the sole approver.
**Prepared:** 2026-12-06

This brief is the document the researcher signs off at Gate 0. It fixes what Study 2 is trying to claim, at which moment, and about what outcome, before any outcome data are analysed. Items marked **DECISION** need an explicit, dated answer from the researcher; the recommended answer is given but is not in force until approved. Because there is no external reviewer, recording each decision with its date before the relevant data are seen is the main safeguard against choosing designs after seeing results.

## 1. Study in one paragraph

Using a historical project-level dataset whose documentation shows which fields are recorded during project planning, Study 2 asks how accurately final project effort can be predicted from information available at the end of planning, and whether machine learning adds value to the planning effort estimate the project team had already produced. It reports point accuracy and prediction-interval quality on identical held-out projects. It is a retrospective analysis of documented planning-stage records, not a prospective trial, and it does not alter, reuse, or reinterpret Study 1 (v0.5) results.

## 2. Prediction contract

| Element | Wording | Status |
|---|---|---|
| Prediction moment (cutoff) | The end of the formal project-planning activity, before the project enters the execution activities, as defined by the exact release's lifecycle/field documentation. | D1 approved 2026-12-06 |
| Unit of analysis | One independent software development or enhancement project. Where the release records one project under several rows (e.g. several functional-size measurements), the project, not the row, is the unit for splitting, evaluation, and bootstrap. | D2 approved 2026-12-06 |
| Population | Projects in the audited release that pass predeclared quality and scope filters. Claims extend only to that filtered population. | Fixed after Gate 2 |
| Target | Final recorded total project work effort in hours, provisionally ISBSG `Summary Work Effort`, restricted to a consistent recorded lifecycle scope. A normalised/derived effort field is not the primary target. | D3 approved 2026-12-06; exact field confirmed at Gate 2 |
| Planning baseline | The release's planning-stage effort estimate, provisionally `Effort estimate`, accepted only if the exact-release dictionary defines it as made during planning, in the same unit and scope as the target. | Gate 2 evidence |
| Eligible predictors | Only fields whose exact-release documentation shows availability at or before the cutoff and that are not derived from execution or outcome information. Process-documented-only fields (evidence Class B) require an explicit "process-documented planning-stage" claim wording. | Gate 2 evidence |
| Excluded by rule | Target; any actual/realised effort, duration, schedule, size-actual, productivity, defects found during execution, final team data, phase-effort actuals, and any field derived from them. | Fixed |

### One-sentence claim

> Using only information that the exact release documents as recorded by the end of project planning, we estimate each held-out project's final recorded work effort, give a prediction interval, and compare both with the planning effort estimate recorded for the same project.

## 3. Conditions and primary contrast

The implementation plan defines three conditions. The review of 2026-12-06 found that the unadjusted planning estimate is a weak comparator, because a hybrid model can beat it simply by correcting the systematic bias typical of planning estimates. This brief therefore adds a fourth condition, A*, a calibrated version of the baseline (approved under D4).

| Condition | Inputs | Fitting | Point prediction | Interval |
|---|---|---|---|---|
| A: Raw planning estimate | Recorded planning estimate | None | The estimate itself | Split-conformal on calibration-set absolute residuals of the raw estimate |
| A*: Calibrated planning estimate | Recorded planning estimate | One-variable model fitted on proper-fit projects only, e.g. linear regression of log effort on log estimate | Back-transformed fitted value | Split-conformal; CQR if quantile fits are stable |
| B: ML without estimate | Other approved planning-stage predictors | Locked model set, proper-fit only | Model prediction | Split-conformal, CQR, quantile regression |
| C: Hybrid | Planning estimate + other approved predictors | As B | Model prediction | As B |

**D4 — primary contrast (approved 2026-12-06).** The single primary contrast is **C versus A\***: does project information add value beyond a bias-corrected planning estimate? C versus A is the **key secondary** contrast, reported for practical interpretability. The brief's earlier "co-primary or key secondary" option is resolved as key secondary, which keeps the primary family to one test. This amends the implementation plan's original "hybrid versus recorded planning estimate" primary contrast. Reason: C versus A alone could credit simple bias correction as "ML value".

**D5 — Condition A interval (approved 2026-12-06).** Condition A gets split-conformal intervals built from the raw estimate's calibration residuals, so research question 4 is defined for every condition.

All conditions use identical project-level proper-fit / calibration / test membership and identical test ordering.

## 4. Endpoints

| Role | Endpoint | Status |
|---|---|---|
| Primary point | Paired difference in absolute error, native hours (MAE difference), on identical test projects | D6 approved 2026-12-06 |
| Key secondary point | Paired difference in absolute log error, `abs(log(actual) − log(pred))`, which is scale-free and not dominated by the largest projects | D6 approved 2026-12-06 |
| Interval | PICP and MPIW reported together; interval score; at 80% and 90% | Plan |
| Descriptive | RMSE, MdAE, tail summary, NMIW with stated denominator | Plan |

Rationale for D6: ISBSG effort is heavily right-skewed, so native-hour MAE is driven by a small number of very large projects. Keep MAE primary for practical meaning, but fix a scale-free secondary before any result is seen, rather than adding one after.

## 5. Research questions (from the plan, with dependencies)

| RQ | Short form | Depends on |
|---|---|---|
| 1 | Accuracy of the recorded planning estimate | Baseline field passes Gate 2 |
| 2 | ML accuracy without the estimate | ≥1 approved predictor besides the estimate |
| 3 | Incremental value of the hybrid | D4 |
| 4 | Interval coverage/width/score trade-offs | D5 |
| 5 | Effect of reduced proper-fit size | Sample size after Gate 2 |
| 6 | Temporal generalisation (conditional) | Valid project dates and enough projects per period |

RQ5 and RQ6 are secondary and are dropped, not weakened, if Gate 2 sample counts cannot support them.

## 6. Data source position

- **Primary candidate:** ISBSG Development & Enhancement.
- **Observed 2026-12-06 from public ISBSG pages (catalogue level only):** the site announces a 2026 release and 13,718 D&E projects; the free-sample link is a file named for an **October 2025 (V4)** release, not the 2026 release; the paid Data Subscription is listed at $3,000 for one year, single-user, 12-month licence, and states that field descriptions are included as a PDF. No academic pricing, sample size, sample terms, or publication/redistribution terms are stated on those pages. See `gate1_release_access_register.md`.
- **Free sample obtained 2026-12-06 (P1):**
  - It is confirmed to be the Oct 2025 V4 release: 30 projects and about 252 fields, with no dictionary and no data-use terms.
  - Its schema includes `Effort estimate`, `Size estimate` and an `Estimate compilation date`, but all of them are empty in all 30 rows. `Summary Work Effort` is complete.
  - So the sample confirms the planning-estimate fields exist but cannot show how complete they are. The completeness of `Effort estimate` in the full data is now the decisive unknown for D7.
- **Consequence:** the free sample and a subscription would very likely be *different releases*. A Gate 2 audit on the sample would not transfer to the paid data without being repeated against that release's dictionary.
- **Fallbacks (not activated):** (a) another release or source passing the same gates; (b) prospective collection; (c) Kitchenham's `First.estimate` is a recorded planning estimate with actual effort, but Kitchenham is **on hold by user direction** and is listed only so the record is complete.

## 7. Governance (Gate 0 tasks 3–4)

| Question | Answer needed from | Status |
|---|---|---|
| Responsible party and data-use authority | Researcher (personal project) | Settled: the researcher is the licensee and is responsible |
| Is ethics/privacy review required? | n/a institutionally | Settled: there is no institutional review. The data are anonymised commercial project records; follow the licence terms and publish only aggregates. If a journal requires an ethics statement, say it is a secondary analysis of anonymised, licensed benchmark data |
| Who may hold raw licensed records; on which machine; retention | Researcher | Proposed: the researcher's workstation only, under git-ignored `data/raw/isbsg/`, never committed or pushed, and deleted if the licence requires it at the end of its term |
| Which derived outputs may be published (aggregates, code, trained models, example rows) | Licence terms (Gate 1) | Open: needs the data-use terms, which are not on the website (see Gate 1, O8) |
| Budget for a subscription | Researcher, personally | Open: about $3,000 per year at list price; no academic pricing found |
| Who may contact ISBSG and about what | Researcher | Open: no contact made yet. Draft questions are in Gate 1 §4 |

## 8. Decision log

Decisions approved by the researcher in one session on 2026-12-06. At that point no Study 2 outcome data had been analysed: the only data seen was the 30-row free sample, whose planning-estimate fields are all empty, and no error metric was computed.

| ID | Decision | Outcome | Date |
|---|---|---|---|
| D0 | Proceed with Study 2 as the route to the planning-stage claim | Approved, under the gated plan | 2026-12-06 |
| D1 | Cutoff wording | Approved as in §2 | 2026-12-06 |
| D2 | Project, not row, as the unit | Approved | 2026-12-06 |
| D3 | Target = recorded total work effort, consistent lifecycle scope | Approved, subject to Gate 2 field confirmation | 2026-12-06 |
| D4 | Primary contrast | Approved: C vs A\* is the sole primary; C vs A is key secondary | 2026-12-06 |
| D5 | Interval for Condition A | Approved: split-conformal on raw-estimate residuals | 2026-12-06 |
| D6 | Endpoints | Approved: MAE difference primary; absolute log error difference key secondary | 2026-12-06 |
| D7 | Data access route | Approved: ask ISBSG about `Effort estimate` completeness and licence terms before any purchase. Approving the route does not itself authorise sending a message | 2026-12-06 |
| D8 | Governance answers in §7 | Open: publication terms and the budget decision are still pending | — |

Any change to D1–D6 after Gate 2 data are seen must be a dated amendment that states the reason, and must happen before any held-out result is examined.

## 8A. Amendment 1 — switch to free data (SiP), 2026-12-06

The researcher directed on 2026-12-06 that the study must use free datasets. The comparison of options is in `free_dataset_options_2026-12-06.md`.

| ID | Decision | Outcome | Date |
|---|---|---|---|
| D9 | Drop the paid ISBSG route | Approved. ISBSG material stays only as a record of the dropped route | 2026-12-06 |
| D10 | Primary dataset | Approved: **SiP** (Software in Partnership task effort data, CC BY-NC-ND 4.0) | 2026-12-06 |
| D11 | Amend D1 and D2 to task level | Approved (wording below) | 2026-12-06 |
| D12 | Kitchenham | Stays on hold | 2026-12-06 |

**D1 as amended (cutoff):** the moment a task's effort estimate is recorded (SiP `EstimateOn`). Only information recorded by then may be a predictor.

**D2 as amended (unit):** one SiP task (`TaskNumber`). SiP stores one row per developer for multi-developer tasks; these are collapsed to one record per task. Tasks are nested in projects (`ProjectCode`), and the split design must respect that nesting (D13).

**D3 as amended (target):** the task's total actual hours, `HoursActual`. The SiP profile shows it is constant across a task's rows and equals the sum of `DeveloperHoursActual`.

**Planning baseline:** `HoursEstimate`, the developer's recorded task estimate in hours. Conditions A, A\*, B and C, the primary contrast (D4), Condition A's interval (D5) and the endpoints (D6) are unchanged.

**Revised claim:** using only information recorded when a task was estimated, we predict the task's actual effort, give a prediction interval, and compare both with the estimate recorded for the same task, in one software company's task records from 2004 to 2014.

### Decisions raised by the SiP profile (D13–D15 approved 2026-12-06)

**Outcomes:**
- **D13:** chronological split by `EstimateOn` is the primary design; a project-grouped split is a sensitivity analysis.
- **D14:** the primary population is tasks estimated on or before their start date. The 786 tasks estimated strictly earlier form a sensitivity subset. The 45 tasks estimated after they started are excluded.
- **D15:** keep COMPLETED, FINISHED and RELEASED; exclude CANCELLED, ESTIMATED, AUTHORISE and TEMPLATE. **CHRONICLE is resolved as excluded** (2026-12-06), following the rule approved with D15. Jones & Cullum (2019, arXiv:1901.01621v1, §2.2.1) give the lifecycle as CREATED → ESTIMATED → AUTHORISE → CHRONICLE → COMPLETED → RELEASED → FINISHED. They define CHRONICLE as the stage in which staff are still recording actuals, and §1.3 reports 1,848 tasks "still under development" at the snapshot, which matches the 1,847 CHRONICLE tasks. Their actual hours are therefore incomplete and cannot serve as a target.

The options as they were presented:

The profile (Gate 1 register §3.3) covered counts and dates only; no accuracy was computed. It shows 10,266 tasks in 20 projects. One project (PC2) holds 40% of tasks, and only 11 projects have at least 100 tasks. The estimate date precedes the start date for 786 tasks, matches it for 9,133, and is later for 45.

| ID | Decision | Options | Recommendation |
|---|---|---|---|
| D13 | Primary split design | (a) **Chronological**: fit on earlier-estimated tasks, calibrate on the next period, test on the latest period, all by `EstimateOn`. (b) Project-grouped random split. (c) Both, one primary | **(a) primary, (b) as sensitivity.** All data come from one company over 11 years, so "estimate future tasks from past ones" is the realistic use, and `EstimateOn` gives a genuine time order. With 20 very unequal projects, a project-grouped split gives unstable test sets: any fold containing PC2 is dominated by it. Under (a), project code is a legitimate predictor because past tasks of the same project are genuinely known at estimate time |
| D14 | Timing population | (a) Primary = tasks with estimate date **on or before** start date (about 9,900); the 786 strictly earlier tasks are a sensitivity subset. (b) Primary = the 786 strict tasks only | **(a)**, with claim wording "estimate recorded no later than the task's start date (date precision)". Option (b) gives too few tasks (61% from PC2, only 6 projects with ≥30 tasks). The 45 tasks estimated after they started are excluded in both options |
| D15 | Task status filter | Which statuses count as completed work with valid actual hours | Keep COMPLETED, FINISHED and RELEASED. Exclude CANCELLED, ESTIMATED, AUTHORISE and TEMPLATE. Treat **CHRONICLE** (1,847 tasks) as unresolved until its meaning is checked in Jones & Cullum (2019) |

## 9. Boundary

This brief authorises no purchase, external contact, protocol lock, or model run. Frozen v0.5 is unchanged.
