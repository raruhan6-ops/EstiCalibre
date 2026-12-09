# Study 4 Gate 1: JOSSE Access and Profile

**Implements:** S4-D9 (approved 2026-12-09). Download, verify, and profile counts, dates, field structure and estimate timing only.
**Status:** Profile complete. Decision S4-D13 (change-history retrieval) and the deferred S4-D10 to S4-D12 await the researcher.
**Prepared:** 2026-12-09
**Result access:** No estimate-versus-actual statistic was computed. The only comparison involving the target was actual against actual: the sum of exported work-log entries against *Time Spent*, to check for truncation in the export.

## 1. Access

| Item | Value |
|---|---|
| Source | Zenodo record 7022735, v1.0, licence `cc-by-4.0` (checked by the script before download) |
| Archive | `JOSSE_Dataset.zip`, 193,085,891 bytes, md5 matches the published `4673967bed8c9b7ab360bbe0e8d97206` |
| SHA-256 | `d6cf0c893055c875c0f3fe2a685ba6d2e858e02e5fd2b7e3c151b980966ed264` |
| Retrieved | 2026-12-09T00:38:51Z, by `scripts/study4/fetch_josse.py` |
| Location | `data/raw/josse/` (git-ignored). 124 files extracted with path checks; SHA-256 of each in `data/raw/josse/MANIFEST.json` |
| Executed from the archive | Nothing. The bundled `csv_2_sqlite.py` was read, not run |

**Archive contents:**
- `JOSSE_18092020.sqlite3`: one table `case` with 23,186 rows. Columns: id, text (`corpus`), comment and activity counts, `expert_estimated_effort`, `actual_effort`, reference URL. It holds **no dates, project, type or priority**.
- `dataset_replication/raw_data/`: 24 raw Jira CSV exports (19 Apache, 3 JBoss, 2 Spring), exported 2019-05-09/10, plus two small Apache files from September 2020. These hold every Jira field, including the work-log entries.
- The ICSME 2022 paper, a README, and a **`LICENSE.md` with the MIT licence** (copyright 2021 Alhamed and Storer). The Zenodo record gives CC BY 4.0. Both are permissive and require attribution, so this changes nothing in S4-D8. Both will be cited.
- macOS metadata files and a `.git` folder (ignored).

**Conversion script.** `csv_2_sqlite.py` confirms the fields:
- `expert_estimated_effort` = Jira **Original Estimate**;
- `actual_effort` = Jira **Time Spent**, both in seconds.

This confirms S4-D3 and S4-D4 at the field level.

## 2. Profile (aggregates in `gate1/profile.json`)

The analysis uses the raw CSVs, which carry dates and structural fields.

| Family | Issues in CSVs | Time Spent > 0 | Original Estimate > 0 | Both > 0 |
|---|---|---|---|---|
| Apache | 15,876 | 15,875 | 1,164 | 1,164 |
| JBoss | 3,964 | 3,964 | 2,123 | 2,123 |
| Spring | 1,805 | 1,805 | 1,007 | 1,007 |
| **Total** | **21,645** | | | **4,294** |

- **Matches Liu & Liu.** This is exactly their 4,294 issues and their family split. The SQLite file has 1,541 more rows (23,186) than the CSVs, including 35 more estimated issues. These cannot be dated, so they are outside Study 4.
- **No duplicate issue keys.**
- **217 projects, very uneven.**
  - Estimated issues per project: median 3, upper quartile 11, maximum 530.
  - 38 projects have at least 20 estimated issues.
  - The 10 largest projects hold 58% of the issues.
- **Created 2004–2019, unevenly.** By year:

| Year | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| All | 20 | 378 | 262 | 166 | 777 | 585 | 398 | 339 | 245 | 269 | 194 | 80 | 73 | 76 | 354 | 77 |
| Apache + JBoss | 20 | 378 | 259 | 95 | 325 | 360 | 265 | 316 | 177 | 254 | 181 | 76 | 73 | 76 | 354 | 77 |

  Spring stops in 2015, and 2019 covers January to May only.
- **Types and status.** Bug 1,305, Task 1,036, Sub-task 767, Improvement 484, other 702. All 4,294 are resolved or closed. Resolutions are mostly Done, Fixed or Complete; at least 173 are *Won't Fix*, *Cannot Reproduce*, *Out of Date*, *Rejected* or *Won't Do*. 761 have a parent issue.
- **Estimate structure** (estimate values only, never compared with the target):
  - median 4 h, quartiles 2 h and 16 h, range 1 minute to 2,880 h;
  - 88.8% are whole hours.
- **Other fields.**
  - Story Points are almost empty (24 issues).
  - Component is empty for 31%.
  - Sprint is mostly empty.
- **Export integrity (actual against actual).**
  - 4,176 issues have work-log entries in the export. For 4,158 of them, the entries sum to Time Spent. 118 have none.
  - So the export is effectively complete for logged effort.

## 3. Timing: what the export can and cannot show

**Work-log timestamps are present.** Each *Log Work* entry has a date and the seconds logged. The first work log comes this long after creation:

| Quantile | 10% | 25% | 50% | 75% | 90% |
|---|---|---|---|---|---|
| Days | 0.03 | 0.9 | 7.0 | 30 | 112 |

No first log precedes creation. The lowest decile (first log within about 40 minutes) points to issues **created after or while the work was done**. That is a timing risk of its own, separate from estimate revision.

**The export has no change history.** A CSV export holds the *current* Original Estimate, but not when it was set or whether it changed. So the brief's Class A test ("estimate set before the first work log and not changed afterwards") **cannot be done from the dataset as distributed**. Liu & Liu's timing figures must have come from data outside the archive.

**Change histories are publicly retrievable for Apache and JBoss.** I probed the public Jira REST APIs without logging in (`/rest/api/2/issue/<key>?expand=changelog`); only field names and counts were printed:
- The Apache Jira (`issues.apache.org/jira`) and Red Hat Jira (`issues.redhat.com`, the JBoss successor) return changelogs.
- In those changelogs, `timeoriginalestimate` change events have timestamps and old and new values. An issue with no such event had its estimate at creation.
- 2 of 6 sampled issues returned 404 (moved, deleted or restricted).
- The Spring Jira (`jira.spring.io`) no longer serves the API, as expected: Spring moved to GitHub.

## 4. Decision needed: S4-D13, retrieve change histories

| Option | What it means | Effect on Study 4 |
|---|---|---|
| **(a) Retrieve** | Script requests the changelog for each of the 3,287 Apache and JBoss estimated issues from the public APIs. Anonymous, throttled to about 1 request per second, about 1 hour. **Stores only** issue key, creation time, estimate-change events (time, old, new), work-log and time-spent event times, and edit times of type, priority and component. Nothing else: no user names, comments or text. Kept in git-ignored `data/raw/josse/changelog/` with a hash manifest. Events after the 2019/2020 export date are ignored | Keeps the brief as approved: a Class A primary (§3.1), the estimate value *as it stood at the cutoff* as baseline, and predictors as at the cutoff. Issues returning 404 are reported as missing-timing and move to the secondary |
| (b) Do not retrieve | Use the archive only | Timing stays Class B, as in CESAW. S4-D5 must switch the primary to all estimated issues, and Study 4's main reason (verified timing) is lost |

**Recommendation: (a).** It is the reason Study 4 was chosen. The data are public issue-tracker records. The requests send only issue keys, with a generic User-Agent and no personal details. What is stored is restricted as above, under the S4-D8 handling rules. The API returns the current issue state, so a timestamp filter at the export date keeps the population as JOSSE recorded it.

**Caveat:** change histories also include time-spent events, which are actual effort. They will be used only for timing (times), never compared with the estimate before the lock.

## 5. Deferred decisions: proposals for after S4-D13

These are proposals only. They are finalised in the Gate 2 audit, once the changelog counts are known.

- **S4-D10 split.** Expanding-window rolling origins by the cutoff date, one origin per calendar year, with test years 2010–2019. Apache and JBoss give at least 73 issues in every test year. The 2019 test set covers January to May only. A held-out-project split is not proposed as the primary: half the projects have 3 or fewer estimated issues.
- **S4-D11 inclusion.**
  - Keep: positive estimate and Time Spent; a parseable creation date; all resolutions (as Liu & Liu did).
  - Sensitivity: exclude non-completion resolutions, and exclude sub-tasks.
  - Under (a), also require the cutoff to fall before the export date.
- **S4-D12 source family.** Spring cannot enter the timing-verified primary. It stays in the all-estimated secondary, with family as a predictor. Cluster = project; there are many single-issue projects, so the bootstrap resamples projects within test years, as in Study 3.
- **New timing flag.** Sensitivity: exclude issues whose first work log is within 1 hour of creation (likely created after the work), in addition to the Class A rule.

## 6. Boundary

This record authorises nothing beyond S4-D9. Retrieving change histories needs S4-D13. Gate 2 (field and timing audit) follows that decision.
