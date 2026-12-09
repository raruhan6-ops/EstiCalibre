# Study 3 Gate 2: CESAW Field and Timing Audit

**Implements:** Gate 2 of the planning-stage plan for Study 3. It follows the Gate 0 brief (S3-D0 to S3-D8) and the Gate 1 profile (S3-D9 to S3-D13), all approved 2026-12-07.
**Scope:** field meanings, timing evidence, the unit question, and the predictor list. As in Gate 1, no planned effort was compared with actual effort. Structure checks only compared plan values with other plan values, and actual values with other actual values, within the same plan item.
**Prepared:** 2026-12-07
**Verdict:** **Conditional GO; S3-D14 = (c), approved 2026-12-07.** CESAW can support a replication of the *calibrate-the-recorded-estimate* finding, but **not a planning-stage timing claim as strong as Study 2's**. The researcher must choose how to proceed (S3-D14, §6).

## 1. Timing of the planned time (open item 1)

**Evidence.** The Process Dashboard is the tool the CESAW teams used to collect their data. Its official help says:
- *Managing Your Personal Earned Value Schedule (Team Member)*: when the team plan is merged into a personal schedule, the tool "copied over the initial estimates", and members are told that "when you discover that a task's current time estimate is significantly high or low, you should correct the estimate for that task".
  https://www.processdash.com/static/teamhelp/Topics/ManagingPersonalSched.html
- *Managing the Team Plan* and *Using the Task & Schedule Tool*: after work starts, balancing and earned value use the planned time *remaining*. A frozen copy of the plan exists only if a baseline is saved separately.
  https://www.processdash.com/static/teamhelp/Topics/TeamLeaderManagePlan.html
  https://www.processdash.com/static/help/Topics/Planning/UsingTaskSchedule.html
- Jones & Nichols (2021): teams replanned about quarterly, and Nichols "would expect replanning if a task went way beyond plan".
- SEI's description of the source repository (SEMPR, 2014) rates the task log as having low correctness because it is recorded by hand.

**Finding.** `task_plan_time_minutes` is a single value with no history, taken from the data warehouse. The tool's own guidance is to overwrite a task's estimate during the project when it proves wrong. **The field is therefore most likely the last recorded plan value, which may include corrections made while the task was under way.** Baselines are not in the public export. No outcome-free field identifies which tasks were corrected.

**Evidence class.** This is weaker than Study 2's Class B. Call it **Class C, "recorded plan, possibly revised during execution"**. The tool documents an initial estimate made before work, but the stored value is not shown to be that estimate.

**Consequences for the analysis**
- In-progress corrections pull the plan toward the actual value. Conditions A and A\* therefore look better than a true planning-stage estimate would, and so does C, which also uses the plan.
- The C vs A\* contrast compares two users of the same possibly-corrected field. The bias partly cancels, but its net direction cannot be known.
- B vs A and B vs A\* comparisons are biased against B, so they must not be described as "ML versus the planning estimate" without this caveat.

## 2. Unit: plan items with several people (open item 2)

Of the multi-person rows (candidate population), **86% are inspection or review phases**, against 33% of single-person rows. In TSP, each inspector plans their own inspection time. In most inspection phases the plan is identical across people: 79–94% of rows for code, design, high-level design and identification inspections. This fits a team-set per-inspector plan. Requirements inspections are the exception, at 22%, so people there planned different times.

**Finding.** A row's plan is most plausibly that person's own planned time. The approved unit (S3-D13, person-task row) stands. The single-person sensitivity (42,120 rows) remains.

## 3. Planned size (open item 3)

`CESAW_size_facts.csv` has 12,510 *Plan* records:
- the metrics are Hours 7,189, LOC 4,441, and various page and test-unit counts;
- only 1,805 candidate rows link through `plan_item_key`; 47,374 link only through the work-breakdown element, which several tasks share;
- the size log is hand-recorded, like the task log, and has no timestamp or history.

**Finding.** Planned size is **excluded**. Its timing is no better evidenced than the plan time, its unit is mixed (often hours, which overlap with the baseline), and its task-level linkage is sparse.

## 4. Field register and predictor list (open items 4–5)

| Field | Role | Timing evidence | Decision |
|---|---|---|---|
| `task_actual_time_minutes` | Target (÷ 60 → hours) | Logged during work | Target only |
| `task_plan_time_minutes` | Baseline (A, A\*) and input to C | Class C (§1) | Baseline, with the revised claim wording |
| `task_actual_start_date` | Ordering and origin assignment | Timestamp of first work | Ordering only; never a predictor |
| `task_actual_complete_date` | Fit/calibration eligibility (completed before the origin) | Timestamp | Eligibility only |
| Organisation (from the time log) | Predictor | Fixed before the project | **Approved** (S3-D11) |
| `project_key` | Predictor | Fixed before work | **Approved**; unseen projects map to an "unseen" level |
| `team_key` | Predictor | Team assignment, set at launch | **Approved** |
| `person_key` | Predictor | Task assignment in the team plan; can be reassigned | **Approved, Class B.** Same treatment as Study 2's assignee. The README notes person keys are not consistent across projects, so effectively person-within-project |
| `phase_short_name` | Predictor | Part of the task definition in the plan | **Approved.** 100 levels; rare levels are pooled, with the threshold fixed in the protocol |
| `process_name` | Predictor | Workflow chosen at planning | **Approved** (nearly collinear with organisation) |
| `wbs_element_key`, `plan_item_key` | Identifiers | — | Excluded: too many levels to generalise |
| Planned size | — | §3 | Excluded |
| History features (for example, a person's past completed tasks) | — | Leak-free only if computed from tasks completed before the origin | **Not in the primary analysis**, to keep Study 2's predictor scope. They can be added as a prespecified extended-predictor sensitivity, as in Study 2 |
| All time-log, defect and actual-size fields, and project summaries | — | Execution or outcome information | Excluded by rule |

**Organisation D and the unmapped projects (item 5).** Organisation D (3 projects) is in the released task and time files and in the paper's figures, so it is part of the released data and stays in under S3-D10. The six projects that are absent from the time log have no organisation and are already excluded by S3-D10. That is 389 rows, and the reason is recorded.

## 5. Revised claim wording (if GO)

> Using information recorded in the TSP plan, we predict each held-out task's logged effort, give a prediction interval, and compare both with the task's recorded planned time, in records from four organisations, 2010–2017. The recorded planned time is the tool's final value and may include corrections made after work began, so this is evidence about calibrating *recorded* estimates, not strictly about estimates made before work.

## 6. Decision needed: S3-D14, how to proceed

| Option | What it gives | Cost |
|---|---|---|
| **(a) Continue CESAW with the Class C claim** | A large, multi-organisation replication of "calibrate the recorded estimate". It does not strengthen the strict planning-stage claim | Low: Gates 3–5 reuse the Study 2 pipeline |
| (b) Switch Study 3 to JOSSE | Open-source Jira data whose issue histories let estimate timing be checked for part of the data. Liu & Liu report that among 1,837 traceable tasks only 0.7% had the estimate changed after work began. This strengthens the timing claim | Medium: restart at Gate 0, and the JOSSE estimator's identity is unknown |
| (c) Both: CESAW now, JOSSE as Study 4 | Breadth from CESAW and timing evidence from JOSSE | Highest |

**Decision (approved 2026-12-07): option (c).** The researcher chose to continue CESAW through Gates 3–5 now and to run JOSSE afterwards as Study 4, under its own Gate 0.

**Recommendation (as presented): (c), in sequence.** CESAW is ready to go and answers "does calibration generalise?". JOSSE is the only free candidate found that can partly *verify* estimate timing, which is the gap the researcher wanted to close. If only one is affordable, choose **(b)** if the priority is the planning-stage claim, or **(a)** if the priority is breadth of replication.

**Prespecified sensitivity for (a) or (c): S3-D12, now defined.** No outcome-free marker of revision exists. The protocol should therefore include one **bounding** sensitivity, clearly labelled as defined using outcomes: exclude tasks whose recorded plan exactly equals the logged actual. Such matches are the most likely trace of a plan overwritten with the actual value, as in SiP, where 36% of tasks had actual = estimate. This analysis does not remove the bias. It shows how much the conclusions depend on the most suspicious records.

## 7. Boundary

This audit computes nothing from planned-versus-actual values and locks no protocol. Gate 3 (protocol lock) waits for S3-D14.
