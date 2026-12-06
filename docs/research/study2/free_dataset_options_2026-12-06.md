# Free Dataset Options for Study 2

**Prepared:** 2026-12-06
**Trigger:** The researcher's direction (2026-12-06) that the research must be completed with free datasets. The paid ISBSG route (about $3,000 per year) is therefore set aside. The ISBSG free sample cannot support Study 2, because its estimate fields are empty in all 30 rows.
**Status:** Decided 2026-12-06: SiP selected (D9–D12, Gate 0 brief §8A). SiP was downloaded and profiled on the same day.

## 1. What Study 2 needs from a dataset

1. A recorded **estimate made before the work**: effort, or something convertible to it.
2. The **actual effort** for the same unit of work.
3. Evidence about **when** the estimate was made, ideally per row.
4. Enough units to split into fit, calibration and test sets at the level of independent groups.
5. A **licence that allows research analysis and publication of aggregate results** at no cost.

## 2. Key finding

There is no free, clearly licensed, **project-level** dataset with recorded planning effort estimates that is anywhere near ISBSG's scale. The free datasets that have both estimates and actuals are mostly **task- or issue-level**. Switching to free data therefore means either:
- **(a)** changing Study 2's unit of analysis from projects to tasks, analysed in groups by project; or
- **(b)** using the single small project-level option, Kitchenham, whose rights are unverified and which is on hold by your earlier direction.

## 3. Candidates

| Dataset | Unit / size | Estimate → actual | Timing evidence | Licence (as found) | Fit for Study 2 |
|---|---|---|---|---|---|
| **SiP** (Software in Partnership; Jones & Cullum 2019) | Tasks, about 10,100 rows, multiple projects | Estimated → actual person-hours per task | `est-act-dates.csv` has date-level estimate, start and completion dates. The earlier review noted about 89% of tasks have the estimate and start on the same day, so the within-day order is unproven | **CC BY-NC-ND 4.0.** The licence file explicitly permits analysing the data and publishing findings; it bars commercial use and redistributing modified data. Attribution is required | **Strongest free option.** It has a clear licence, real per-row estimate dates and a useful size. Can't publish a cleaned copy, but code and aggregate results are fine |
| **CESAW** (Jones & Nichols 2021; Team Software Process data) | 61,817 tasks in 45 projects (203,621 time-log records) | Planned → actual task hours | Start/end timestamps per time log. Plans are made in TSP planning before tasks begin (process-documented, Class B) | **No data licence found.** The arXiv paper is CC BY 4.0, but the paper's licence doesn't cover the data | Strong replication candidate if the licence is clarified. Only 45 independent projects |
| **Kitchenham** (Kitchenham et al. 2002) | 145 projects | `First.estimate` → actual hours | Actual start date; estimate timing per row not proven | **Unverified.** The public mirror has no licence file | The only free **project-level** match, but small. **On hold by user direction**; this is listed so the record is complete, not as a recommendation to resume |
| **JOSSE** (Glasgow, 2022) | Jira issues from Apache, JBoss and Spring | Expert estimates (planning poker) → actual effort. Only about **19%** of issues have estimates | Not stated | Search snippet says CC BY 4.0; **not verified** (Zenodo page timed out) | Possible secondary source. The estimated subset may be self-selected |
| **TAWOS** (UCL, 2022) | 458,232 Jira issues in 39 projects | **Story points**, not hours → actual effort exists only as derived time proxies (resolution/in-progress time) | Good: a `SP Estimation Date` field, plus flags for changes after estimation | Apache 2.0, with terms of use saying "research purposes only" | Weak: the "actual effort" is a time proxy, not recorded effort |
| **Renzo Pomodoro** (Jones 2019) | 17,764 personal tasks | Pomodoro counts, estimated → actual | Not stated | None stated | One person's tasks; doesn't generalise. Not recommended |
| **EBSPM / Huijgens** (4TU, 2017) | About 350–490 projects, 4 companies | Functional size and actual cost/effort; a planned-effort field is **not confirmed** | Not stated | 4TU General Terms of Use (not CC); text not verified | Unclear: may contain size only, not effort estimates. Would need inspection |

Not suitable (no estimate field, only size): China, NASA93, Desharnais, COCOMO81, Maxwell, Albrecht, Finnish, Miyazaki, UCP, Valdes-Souto, Subbiah. These are the retrospective benchmarks already covered by Study 1.

## 4. Recommendation

**Primary: SiP. Replication: CESAW, if its licence can be confirmed.**

- Study 2 becomes a **task-level, estimate-time** study: "Given the information recorded when a task was estimated, can ML improve on the developer's own estimate of the task's actual effort, and how well-calibrated are the intervals?"
- Every Gate 0 design decision carries over:
  - conditions A, A*, B and C;
  - C vs A* as the primary contrast;
  - MAE plus log error;
  - conformal intervals for every condition.
- What changes is the unit (D2 becomes "task, split by project") and the cutoff wording (D1 becomes "when the task estimate is recorded").
- Splits and bootstrap must be grouped by project (and by developer where recorded). With task data this is essential: random task-level splits leak project context.
- Strict timing subset: tasks whose estimate date is **before** the start date. Tasks estimated and started on the same day become a separately labelled sensitivity analysis, as the unified guideline already specifies.
- The unified guideline already lists SiP and CESAW as task-level extensions, so this choice stays within the existing research design rather than abandoning it.

**What you give up:** the claim becomes about task-level estimates in the organisations that supplied the data, not about whole projects at the end of planning. Paper B's title and claims would change accordingly. Study 1 (v0.5) is unaffected.

## 5. Decisions needed

| ID | Decision | Recommendation |
|---|---|---|
| D9 | Drop the paid ISBSG route | Yes (researcher direction 2026-12-06) |
| D10 | Primary free dataset | SiP |
| D11 | Amend D1/D2 to a task-level cutoff and unit | Yes; record as a dated amendment |
| D12 | Kitchenham | Keep on hold unless you choose otherwise |

## Sources

- [Derek Jones, Software-estimation-datasets (GitHub)](https://github.com/Derek-Jones/Software-estimation-datasets)
- [SiP dataset and LICENSE.md (GitHub)](https://github.com/Derek-Jones/SiP_dataset)
- [Jones & Nichols, The CESAW dataset (arXiv 2106.03679)](https://arxiv.org/abs/2106.03679)
- [JOSSE (University of Glasgow record)](https://researchdata.gla.ac.uk/1723) · [JOSSE (Zenodo)](https://zenodo.org/records/4459154)
- [TAWOS (GitHub)](https://github.com/solar-group/tawos) · [TAWOS paper (arXiv 2202.00979)](https://ar5iv.arxiv.org/html/2202.00979)
- [EBSPM Research Repository (4TU.ResearchData)](https://data.4tu.nl/datasets/45d8eb4c-2fea-467f-8504-22035e087aa1)
- [SDEE and Developer Activity dataset (IEEE DataPort)](https://ieee-dataport.org/documents/software-development-effort-estimation-sdee-and-developer-activity-information-dataset) — seen in search; effort metrics from GitHub repositories, not reviewed further
