# Study 4 Gate 2: JOSSE Field and Timing Audit

**Implements:** Gate 2 of the gated plan. Builds on the Gate 1 record and its timing classes (§8 there).
**Status:** **Approved 2026-12-09.** The researcher approved S4-D10, S4-D11, S4-D12, S4-D14 and S4-D15 option (a) (§7) as recommended.
**Prepared:** 2026-12-09
**Result access:** No estimate-versus-actual statistic has been computed. Time Spent was read only for the eligibility rule (> 0) and the actual-against-actual export check at Gate 1.
**Scripts and outputs:**
- `scripts/study4/timing_josse.py`, output `gate2/timing_summary.json`;
- `scripts/study4/audit_josse.py`, output `gate2/audit.json`.

## 1. Timing evidence: summary

| Evidence | Value |
|---|---|
| Estimated issues | 4,294 (Apache 1,164, JBoss 2,123, Spring 1,007) |
| Complete change history | 1,843: Apache 1,162; JBoss 681 (one more JBoss history was truncated) |
| **Class A** (estimate set before the first work, never changed after) | **1,775** in 153 projects (Apache 1,110, JBoss 665) |
| Class C (estimate set or changed after work began) | 54 (2.9% of complete histories) |
| Unverified | 2,465: all Spring, 1,441 JBoss in projects Red Hat no longer serves, 2 restricted Apache issues, and 10 Apache issues without a usable work time |

The rule for the first work is strict: the earliest of the work-log *start* date and the change-history record time. Class A is therefore conservative.

**Timing claim:** for Class A, the estimate is **Class A evidence**: verified per issue that it was in place before any work was logged. Neither SiP nor CESAW reached this.

## 2. Is Class A a selective subset?

Comparison of Class A with the other estimated issues. These are descriptive counts; no outcome is involved.

| | Class A | Not Class A |
|---|---|---|
| Issues / projects | 1,775 / 153 | 2,519 / 90 |
| Family | Apache 63%, JBoss 37% | JBoss 58%, Spring 40%, Apache 2% |
| Estimate (h): 10th / 25th / 50th / 75th / 90th percentile | 0.5 / 2 / 4 / 16 / 40 | 1 / 2 / 4 / 16 / 24 |
| Sub-task share | 11.8% | 21.9% |
| Non-completion resolutions | 5.2% | 4.4% |
| Median size of the issue's project (estimated issues) | 51 | 322 |

**Within each family:**
- **Apache.** Nearly all issues are Class A. The 54 others are too few to matter.
- **JBoss.** Estimate sizes are the same in Class A (665) and the rest (1,458): median 8 h, quartiles 4 h and 16 h. Class A differs in **time and projects**:
  - Class A is concentrated in 2013 and 2018 (2018: 266 issues). The rest is mostly 2005–2014.
  - Class A has fewer sub-tasks (4% against 23%).
  - Class A contains none of the large archived projects (EXOJCR 530, GTNPORTAL 180).

**Conclusion.** The loss is by project and period, not by estimate size. Class A is a fair sample of what was *retrievable*: all of Apache and the JBoss projects still public. It is not a random sample of JOSSE. The claim must be worded accordingly (§6).

The verified-against-all comparison (RQ7) mixes timing with project loss. A third population separates them (S4-D11): all estimated issues in projects whose histories are retrievable.

## 3. Predictors as at the cutoff

**Edits after the cutoff** (share of Class A issues with at least one edit after the estimate was set):

| Field | Share |
|---|---|
| Component | 16.7% |
| Description | 15.5% |
| Summary | 11.1% |
| Priority | 6.8% |
| Issue type | 4.1% |
| Any of type, priority or component | **23.5%** |

The export holds the *final* values. Using them for a test issue would leak information from after the cutoff for about a quarter of Class A. The change-history fetch kept only the *times* of these edits, as S4-D13 required. **S4-D15** decides how to obtain the values at the cutoff (§7).

**Field register:**

| Field | Completeness (Class A) | Timing | Decision (proposed) |
|---|---|---|---|
| Time Spent | 100% | Logged during work | Target only, in hours |
| Original Estimate *at the cutoff* | 100% | Class A, verified | Baseline (A, A\*, A_med, A_gate) and input to C (S4-D14) |
| Created, estimate-set time | 100% | Timestamps | Ordering and origin assignment; never predictors |
| Resolved | 99.9% | Outcome time | Eligibility for fit and calibration only |
| Family (Apache, JBoss, Spring) | 100% | Fixed | Predictor |
| Project key | 100% | Fixed (21 Apache keys moved, mapped to the JOSSE key) | Predictor; an unseen project maps to an "unseen" level |
| Issue type | 100% | Edited after cutoff in 4.1% | Predictor, value at the cutoff (S4-D15); rare levels pooled |
| Priority | 100% | Edited after cutoff in 6.8% | Predictor, value at the cutoff (S4-D15); rare levels pooled |
| Component count | 68.5% non-empty | Edited after cutoff in 16.7% | Predictor: number of components at the cutoff (S4-D15). Component names: excluded, too many levels |
| Sub-task flag (Parent id) | 11.8% | Set at creation | Predictor |
| Days from creation to the estimate | 100% | Known at the cutoff | Predictor (0 when estimated at creation) |
| Labels, Affects Version/s | 22%, 49% | Edits not retrieved | Excluded: values at the cutoff cannot be checked |
| Fix Version/s, Sprint, Due Date, Status, Resolution, votes, watchers, comment and work-log counts | — | Set or grown during or after work | Excluded by rule |
| Story Points | 0.9% | — | Excluded (empty) |
| Assignee, reporter, creator | — | Personal | Excluded and never stored |
| Summary, description, environment | — | Text | Excluded (S4-D6: no task text) |

History features (for example, the project's past mean estimate) are not in the primary analysis, keeping Studies 2–3's scope.

## 4. Target and baseline

**Target.** Time Spent at export, in hours. All 4,294 issues are resolved or closed, and the exported work-log entries sum to Time Spent for 4,158 of the 4,176 issues with entries (Gate 1). Two Class A issues have no parseable Resolved date and cannot enter fit or calibration sets. They can still be test issues.

**Baseline (S4-D14).** For Class A, the estimate *at the cutoff*, taken from the change history. It differs from the exported value for 141 issues with complete histories (8%). For unverified issues, the exported value is the only one available. This refines S4-D4 ("Original Estimate in hours") and must be recorded as its resolution.

## 5. Evaluation design (S4-D10)

**Annual rolling origins**, test years 2008–2019 (12 origins). The origin is 1 January of the test year.

| Set | Rule |
|---|---|
| Test (primary) | Class A issues whose cutoff falls in the test year |
| Test (secondary populations) | All estimated issues, or all estimated issues in retrievable projects, with the cutoff (or, if unknown, the creation time) in the test year |
| Fit and calibration | **All estimated issues** (any timing class, all families) resolved before the origin. The most recent 300 by cutoff (or creation) time form the calibration set; the rest form the fit set |

**Why the training sets use all estimated issues.**
- Class A alone gives calibration sets of only 16–49 issues in five of the twelve years.
- Training on completed issues uses only information available at the origin, whatever their estimate timing.
- This keeps fit and calibration **identical** across the primary and secondary populations, so the populations differ only in their test issues.
- **Risk:** some training estimates may have been revised during work. The evidence suggests few (Class C is 2.9% where it can be checked).
- **Sensitivity:** train on Class A only.

**Why 300 calibration issues, not the previous year.** Previous-year calibration sets would have 45–68 issues in 2016–2018. A fixed 300 keeps conformal quantiles stable and is still recent: it spans about one to three years, depending on the period.

**Primary test counts (Class A, by year):**

| 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 250 | 122 | 42 | 43 | 56 | 146 | 82 | 64 | 69 | 60 | 342 | 82 | **1,358** |

- Class A issues from 2004–2007 (417) only ever train.
- Training issues resolved before the origin grow from about 730 (2008) to about 4,180 (2019).
- **Unseen projects:** in four test years, more than half the test issues come from projects not seen in training (2008: 95%; 2011: 91%; 2014: 63%; 2017: 60%).
- **Concentration:** 2018 is dominated by one project (AEROGEAR, 183 of 342).

**Inference.** As in Study 3:
- primary: a cluster bootstrap with (project × test year) clusters, resampled within test year;
- row-level bootstrap as a comparison;
- 1,358 test issues in 219 clusters.

The expected precision is similar to Study 2's 1,808 test tasks, but the intervals will be wider: clusters are uneven, and JOSSE's effort distribution is heavier-tailed (Liu & Liu report RMSE about 3 times MAE).

## 6. Revised claim wording

> Using only information recorded in the issue tracker when an issue's effort estimate was entered, and verified from its change history to precede any logged work, we predict each held-out issue's logged effort, give a prediction interval, and compare both with that estimate. Data: open-source Jira issues from Apache and from the JBoss projects still publicly available, 2008–2019.

## 7. Decisions needed

| ID | Decision | Recommendation | Outcome |
|---|---|---|---|
| **S4-D10** | Evaluation design as §5: annual origins 2008–2019; test = Class A by cutoff year; fit and calibration from all estimated issues resolved before the origin, calibration = the most recent 300 | Approve | Approved 2026-12-09 |
| **S4-D11** | Inclusion: all 4,294 estimated issues are eligible for training; primary test = Class A. Secondary test populations: (i) all estimated issues, which is the Liu & Liu replication; (ii) all estimated issues in retrievable projects, which separates timing from project loss. Prespecified sensitivities: exclude non-completion resolutions; exclude sub-tasks; exclude issues with first work within 1 h of creation (14.6% of Class A); train on Class A only | Approve | Approved 2026-12-09 |
| **S4-D12** | Family is a predictor. Spring enters training and secondary population (i) only. Clusters are project × test year | Approve | Approved 2026-12-09 |
| **S4-D14** | Baseline = Original Estimate at the cutoff (from the history for Class A; the exported value otherwise). This resolves S4-D4 | Approve | Approved 2026-12-09 |
| **S4-D15** | Predictor values at the cutoff for type, priority and component count. **(a)** Fetch the old and new *values* of these three fields only, for the issues with such edits. About 420 Class A issues, roughly 30–40 minutes at the same throttle. The values are category names, not personal data. This is an addendum to S4-D13's storage rule. **(b)** Use the exported values, with a sensitivity excluding the 23.5% of Class A issues edited after the cutoff | **(a)**. It avoids leakage in the primary analysis at small cost. Under (b), the primary would knowingly use post-cutoff values for a quarter of the test issues | Approved 2026-12-09: (a) |

Under (a), training issues keep their exported values. They are complete before the origin, so their final values are legitimate information at that point.

## 8. Boundary

With §7 approved, the next step is the Study 4 protocol draft and lock (Gate 3). Under S4-D15 (a), the value fetch and an updated audit come first. No accuracy has been or will be computed before the lock.

## 9. S4-D15 (a) carried out (2026-12-09)

`scripts/study4/fetch_field_values.py` retrieved the type, priority and component *values* for the 418 Class A issues with edits after the cutoff. All 418 came back with complete histories. It then reconstructed the values at the cutoff for all 1,775 Class A issues. Only category names and event times are stored.

| Item | Count |
|---|---|
| Class A issues with no structural edit after the cutoff (exported values used) | 1,357 |
| Reconstructed from the history | 418 (none missing) |
| Value at the cutoff differs from the export: issue type | 65 |
| Value at the cutoff differs from the export: priority | 101 |
| Value at the cutoff differs from the export: component count | 194 |
| Value at the cutoff differs from the export: any of the three | **318** (17.9% of Class A) |

The other 100 edited issues had edits that ended at the same value. Outputs are git-ignored:

| File | SHA-256 |
|---|---|
| `data/raw/josse/changelog/field_values.jsonl` | `b3943bc7c390c108d2f2da99decbdf777e155a637fe06cbb2fa14cbe8cb22255` |
| `data/raw/josse/derived/cutoff_values.csv` | `788f81d3f451e440a9ca518aba0bae347b705f8ea4003699a0a749d4d9fdae31` |

Gate 2 is complete. Next: the Study 4 protocol draft (Gate 3).
