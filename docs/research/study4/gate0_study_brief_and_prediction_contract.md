# Study 4 Brief and Prediction Contract (Gate 0)

**Workstream:** Study 4, task effort estimation on open-source Jira issues with a recorded estimate (JOSSE). It is separate from frozen EstiCalibre v0.5 and from Studies 2 and 3.
**Implements:** Gate 0 of `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`, as Studies 2 and 3 did. Study 4 was agreed at Study 3's Gate 2 (S3-D14, option (c), 2026-12-07).
**Status:** **Approved 2026-12-09.** The researcher approved decisions S4-D0 to S4-D9 (§9) as recommended. S4-D10 to S4-D12 are deferred until the Gate 1 profile. This is not a protocol.
**Governance context:** Personal, independent research project. The researcher is the sole approver.
**Prepared:** 2026-12-09

This brief fixes what Study 4 claims, at which moment, and about which outcome, before any JOSSE file is downloaded or analysed. So far only public metadata have been read: the Zenodo record, the Glasgow repository entry, and the Liu & Liu (2026) preprint, which analyses JOSSE (§7). No data file has been downloaded.

## 1. Study in one paragraph

Studies 2 and 3 agree that the recorded estimate carries nearly all the predictive information and that task metadata add little to it. They disagree on whether recalibrating the estimate helps: a log-scale calibration helped on SiP's large tasks and hurt on CESAW, where plans were close to median-unbiased (Study 3 Gate 6). Two gaps remain. First, **timing**: SiP's estimates are process-documented and CESAW's plans may have been revised during work, so neither study verifies that the estimate existed before work began. Second, **the calibration question**: whether a calibration step should be applied at all needs a third dataset and an explicit test. Study 4 uses JOSSE, where Jira change histories let the estimate's timing be checked for part of the data, and where the Gate 6 hypotheses can be tested under a locked protocol. Results are reported separately from Studies 2 and 3 and never pooled.

## 2. Data source

| Item | Value (from public metadata, read 2026-12-09) |
|---|---|
| Dataset | *JOSSE: A Software Development Effort Dataset Annotated with Expert Estimates*, Mohammed Alhamed and Tim Storer, University of Glasgow |
| Record | Zenodo, version 1.0, published 2022-08-25. DOI 10.5281/zenodo.7022735 (concept DOI 10.5281/zenodo.7022734). Mirrored as a metadata-only entry at Glasgow Enlighten Research Data, record 1723 |
| Licence | **`cc-by-4.0`** (Zenodo metadata). Attribution is required |
| Files | One archive, `JOSSE_Dataset.zip`, 193,085,891 bytes, md5 `4673967bed8c9b7ab360bbe0e8d97206` |
| Content (record description) | Development and maintenance tasks from the Jira trackers of Apache, JBoss and Spring open-source projects. Every issue has actual effort; 19% also have an expert estimate. Task text is included. The authors describe six data-quality refinement steps |
| Venue | Associated with ICSME 2022 (38th IEEE International Conference on Software Maintenance and Evolution) |
| Not stated in metadata | Exact field names, number of issues, whether change histories and work-log timestamps are included. From Liu & Liu (2026): the estimate is Jira's *Original Estimate*; realised effort is the work logged against the task; Apache and JBoss issues have partial change histories; Spring issues do not |
| Earlier record (not used) | Zenodo 10.5281/zenodo.4459154 (2021, a different concept DOI, 90.8 MB archive), an earlier JOSSE release for crowd planning-poker research. Study 4 uses the 2022 v1.0 record only |

**To confirm at Gate 1:** the archive's own README and licence notes, including any terms carried over from the source Jira instances; the field list; and the issue counts by source family.

## 3. Prediction contract

| Element | Proposed wording | Decision |
|---|---|---|
| Prediction moment (cutoff) | When the Original Estimate is first recorded. That is issue creation if the estimate was present then, or otherwise the change-history event that set it. The cutoff must be before the first work-log event | S4-D1 |
| Unit of analysis | One Jira issue with a positive Original Estimate and positive realised effort. Issues are nested in projects, and projects in source families (Apache, JBoss, Spring). The project is the cluster for inference | S4-D2 |
| Target | Realised effort: the total work logged against the issue, in hours. The field's definition (Jira *Time Spent* or a sum of work logs) is confirmed at Gate 2 | S4-D3 |
| Planning baseline | Original Estimate, in hours | S4-D4 |
| Eligible predictors | Structural fields as they stood at the cutoff, such as project, source family, issue type, priority, component, and creation year. **Task text is not used**, for comparability with Studies 2–3; Liu & Liu found that removing text changed MAE by at most 0.06 h. Fields edited after the cutoff are rebuilt from the change history where possible, or dropped. The final list is set at Gate 2 | Gate 2 |
| Excluded by rule | Target; Time Spent, Remaining Estimate and work-log content; resolution, status and resolution dates (except for ordering); any field edited after the cutoff whose value at the cutoff cannot be recovered | Fixed |

### 3.1 Timing evidence and the primary population

JOSSE is the first dataset in this programme where the estimate's timing can be **verified per issue**:
- Liu & Liu report that, among the 1,837 issues whose change histories contain work-log events, the estimate was present at creation in 47.7%, set before the first work log in a further 51.6%, and changed after work began in only 0.7%.
- For the other estimated issues, including every Spring issue, timing cannot be checked.

Proposed (S4-D5): two populations, fixed before any outcome is computed.
- **Timing-verified population (primary):** issues whose change history shows the Original Estimate set before the first work-log event and not changed afterwards. Evidence **Class A** (verified), which neither SiP nor CESAW reached.
- **All estimated issues (key secondary):** every eligible issue, with timing Class B or unknown. This is the population Liu & Liu analysed, so it also serves as a replication.

**Selection risk:** the verified population needs work-log events. Issues logged in one lump at the end, or in other ways, may differ systematically. Gate 1 profiles the two populations by counts, dates, sizes of the *estimate* (not the outcome), and source family, so the difference can be described before the lock.

### One-sentence claim (proposed)

> Using only information recorded in the issue tracker when an issue's effort estimate was entered, before any work was logged, we predict each held-out issue's logged effort, give a prediction interval, and compare both with the recorded estimate, on open-source Jira issues from Apache and JBoss whose estimate timing is verified from change histories.

## 4. Conditions, contrasts and endpoints

The core is unchanged from Studies 2 and 3 (their D4–D6), so the studies can be compared.

| Condition | Inputs | Point prediction | Interval |
|---|---|---|---|
| A: raw estimate | Original Estimate | The estimate itself | Split conformal (log) |
| A\*: calibrated estimate | Original Estimate | OLS of log actual on log estimate, back-transformed | Split conformal; CQR via linear quantile regression |
| B: ML without the estimate | Approved predictors | Locked model set (Ridge, Random Forest, histogram gradient boosting, as in Study 3 after Amendment 1) | Split conformal, CQR, quantile regression |
| C: ML with the estimate | Estimate + approved predictors | As B | As B |
| **A_med: median calibration (new)** | Original Estimate | Linear median regression of log actual on log estimate, back-transformed. Because the log is monotone, this targets the conditional median in hours | Split conformal (log) |
| **A_gate: validation-gated choice (new)** | Original Estimate | At each origin, inner rolling validation on the fit data picks A, A\* or A_med (lowest MAE); the chosen rule is applied to the test set | Split conformal (log) |

- **Primary contrast (unchanged, for comparability):** C vs A\*, paired absolute error in hours.
- **Key secondaries (Holm over the set):**
  1. C vs A (absolute error, hours);
  2. C vs A\* (absolute log error);
  3. **H-median:** A_med vs A\*;
  4. **H-gate:** A_gate vs A.

  Items 3 and 4 turn the Study 3 Gate 6 hypotheses into prespecified tests. Gate 6 records them as hypotheses formed on SiP and CESAW, and JOSSE has not been used for that purpose.
- **Intervals:** PICP, MPIW and interval score at 80% and 90%, pooled and by estimate bin (the Gate 6 bins). Conditional coverage by bin is prespecified here, because it is where Studies 2 and 3 disagreed.
- **Inference:** cluster bootstrap with projects as clusters, resampled within time strata, as the primary method (Study 3). Row-level results are reported for comparison. Strata and the split design follow the Gate 1 profile (S4-D10).

## 5. Research questions

| RQ | Short form |
|---|---|
| 1 | Accuracy of the raw and calibrated estimate (A, A\*, A_med) |
| 2 | ML accuracy without the estimate (B) |
| 3 | **Primary:** does C beat A\*, on issues whose estimate timing is verified? |
| 4 | Does the C-versus-A result hold with verified timing? (CESAW's raw-plan advantage may reflect revised plans) |
| 5 | Does a median-targeted calibration beat the mean-targeted one (H-median)? Does validation-gated calibration beat the raw estimate (H-gate)? |
| 6 | Interval coverage, width and score, pooled and by estimate size |
| 7 | Do the timing-verified results differ from those on all estimated issues? |
| 8 | Comparison with Studies 2 and 3. Descriptive, side by side, never pooled |

## 6. What Study 4 adds, and what it cannot do

- **Adds:** the first per-issue verified estimate timing in the programme; a prespecified test of the Gate 6 calibration hypotheses; a third bias pattern for the "does calibration help?" question.
- **Cannot do:**
  - say who entered the estimates, or what they knew (Liu & Liu: the data "do not identify who entered the estimates");
  - generalise to issues without an estimate. Estimated issues are 18.7% of JOSSE, older (median creation year 2009 against 2018), and from smaller projects;
  - give a large sample: about 4,300 estimated issues in total, and fewer verified ones (Liu & Liu: 1,837 with work-log events).
- **Size and power:** about 1,800 verified issues is similar to Study 2 (1,808 test tasks), whose primary interval was ±0.22 h on a 4.2 h MAE. Gate 1 reports the exact counts, and Gate 3 decides whether the verified population can carry the primary contrast or whether the primary should switch to all estimated issues. That switch must be made before the lock and recorded as S4-D5's outcome.

## 7. Prior knowledge (disclosure)

Study 4 is designed after these JOSSE results were seen. The protocol and paper must state this.

| Source | What is known about JOSSE |
|---|---|
| Liu & Liu (2026), preprint, CC BY 4.0, DOI 10.5281/zenodo.24531049 | On 4,294 JOSSE issues (JBoss 2,123, Apache 1,164, Spring 1,007), held-out-project MAE in person-hours: raw estimate 4.847, global log-linear calibration 4.689, Huber calibration 4.450, same-input LightGBM 4.954, best model without the estimate 6.902. On a sequential split: raw estimate 12.82, log-linear calibration 9.65, LightGBM 9.80. A contextual correction did not establish lower MAE than calibration. Timing statistics as in §3.1 |
| Alhamed & Storer (2022) | Text classifiers predicting effort *classes* against the recorded estimates |
| Studies 2 and 3 (this programme) | Results and the Gate 6 hypotheses |

**Consequence.** On all estimated issues, Study 4 is a **replication** of a published comparison with a known direction: calibration beats the raw estimate on JOSSE, unlike CESAW. The confirmatory value lies in the timing-verified primary population, the new prespecified hypotheses, and the interval analysis. The analysis is still locked before this project computes any JOSSE outcome.

## 8. Governance and data handling

| Question | Proposed answer |
|---|---|
| Responsibility | The researcher (personal project) |
| Ethics | No institutional review. A secondary analysis of public open-source issue-tracker records. Jira user names and any personal data in text fields are not used as predictors and are never published. Person identifiers, if used at all, are hashed |
| Raw data location | Git-ignored `data/raw/josse/`, pinned by SHA-256 at Gate 1 and checked against the Zenodo md5, fetched by a download script |
| What may be published | Code, configuration, protocol, aggregate results and figures. No per-issue rows or text, by default (as in S3-D6) |
| Attribution | Alhamed, M., & Storer, T. (2022). *JOSSE: A Software Development Effort Dataset Annotated with Expert Estimates* (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7022735 (CC BY 4.0) |

## 9. Decision log

| ID | Decision | Recommendation | Outcome |
|---|---|---|---|
| S4-D0 | Run Study 4 on JOSSE (Zenodo 7022735, v1.0), following the gated plan | Approve | Approved 2026-12-09 |
| S4-D1 | Cutoff = when the Original Estimate is first recorded, which must be before the first work log (§3) | Approve | Approved 2026-12-09 |
| S4-D2 | Unit = Jira issue with positive estimate and effort; project as cluster; source family as a grouping | Approve | Approved 2026-12-09 |
| S4-D3 | Target = realised effort in hours, field definition confirmed at Gate 2 | Approve | Approved 2026-12-09 |
| S4-D4 | Baseline = Original Estimate in hours | Approve | Approved 2026-12-09 |
| S4-D5 | Primary population = timing-verified issues (Class A); all estimated issues as key secondary. May switch at Gate 3 on sample size, before the lock (§3.1, §6) | Approve | Approved 2026-12-09 |
| S4-D6 | Conditions and contrasts as §4: Studies 2–3 core plus A_med and A_gate, with H-median and H-gate as Holm-adjusted key secondaries; no task text | Approve | Approved 2026-12-09 |
| S4-D7 | Disclose prior knowledge as §7, and frame Study 4 as a replication plus a timing-verified extension | Approve | Approved 2026-12-09 |
| S4-D8 | Data handling and publication as §8 | Approve | Approved 2026-12-09 |
| S4-D9 | Gate 1 = download `JOSSE_Dataset.zip` (193 MB) from Zenodo, verify the md5, record SHA-256, and profile **counts, dates, field structure and estimate timing only**. No estimate-versus-actual comparison | Approve | Approved 2026-12-09 |

**Decisions deferred to the Gate 1 profile** (no accuracy computed):
- **S4-D10: split design.** For example, rolling origins by estimate date (annual or by half-year), held-out projects, or both. It depends on the date range of the verified population.
- **S4-D11: inclusion filter.** Positive estimate and effort, valid dates, duplicate issue keys, and resolution status.
- **S4-D12: source-family handling.** Apache and JBoss only in the verified population (Spring has no histories); family as a predictor or a stratum.

Any change to S4-D1 to S4-D6 after the Gate 1 profile must be a dated amendment with a reason, made before any held-out result is examined.

## 10. Boundary

With §9 approved, this brief authorises the Gate 1 download and a counts, dates, structure and timing profile only. It authorises no protocol lock or model run. Frozen v0.5 and Studies 2 and 3 are unchanged.
