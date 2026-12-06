# Study 2 Gate 1 Release and Access Register

**Implements:** Gate 1 of `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`
**Status:** The ISBSG route was dropped on 2026-12-06 (Amendment 1, decision D9); §1–§2 and §3.1 are kept as its record. **The active package is P4, SiP (§3.3)**: obtained, licence read, profiled. Gate 1 is passed for SiP: the exact version is pinned, the terms are read, and inspection is lawful. No purchase was made and no one was contacted.
**Last updated:** 2026-12-06

Gate 1 exits only when the exact release, its matching dictionary, and its terms are identified and lawfully inspectable. Rows below are filled with what is publicly observable now; everything else stays `pending` until a real package is in hand.

## 1. Catalogue observations (public pages, read 2026-12-06)

| # | Observation | Source page | Evidence strength |
|---|---|---|---|
| O1 | Site banner announces a 2026 release of ISBSG data; no release label or date given in the page body. | isbsg.org/development-and-enhancement-data/ | Catalogue claim |
| O2 | "13718 Development & Enhancement projects" from more than 26 countries. | same | Catalogue claim; not a usable-sample count |
| O3 | Demographics report file is named `ISBSG-DE-Data-Demographics-Aug-2026-R1.pdf` (not retrieved). | same | Filename only; suggests the 2026 release label is "Aug 2026 R1" |
| O4 | Free-sample link file is named `ISBSG-DE-Release-Oct-2025-V4-sample.zip`. No registration form shown. Sample size, field list, dictionary, and terms are not stated. | same | Filename only; suggests the sample is from Oct 2025 V4, **not** the 2026 release |
| O5 | Data Subscription: $3,000 for 1 year (currency symbol only); "12-month, single-user license"; includes D&E Excel file, demographics report, and field descriptions PDF, plus Maintenance & Support data. | isbsg.org/product/project-data-subscription/ | Vendor product page |
| O6 | Corporate subscription listed from $7,500/year; a monthly query tool from $15/month. | same | Vendor product page |
| O7 | No academic pricing or academic access programme described; contact route is a Contact Us page / staff email. | isbsg.org/academic-research-projects/ | Absence on three pages only |
| O8 | The website Terms & Conditions page (read 2026-12-06) covers use of the website, liability, refunds and privacy only. It contains no data-use, publication or redistribution licence for the free sample or the subscription data. | isbsg.org/terms-and-conditions/ | Absence of data-use terms on the website terms page |

**Key implication (O3 vs O4):** the free sample and the current subscription data appear to be different releases. Any feasibility audit on the sample must be repeated against the release actually analysed, using that release's own field-descriptions PDF.

## 2. Candidate packages

| Package | Release (claimed) | How obtained | Dictionary included? | Terms known? | Status |
|---|---|---|---|---|---|
| P1 Free D&E sample | Oct 2025 V4 (confirmed in file) | Direct download link | No | No | Downloaded 2026-12-06 with user approval; see §3.1. Feasibility value is limited (see §3.1). |
| P2 Data Subscription | Current at purchase (likely Aug 2026 R1) | Purchase, delivered within ~24 h | Yes (field descriptions PDF, per O5) | Licence type only | Not purchased. Needs Gate 0 budget/governance approval. |
| P3 Older public field descriptions (2017 R1 PDF) | 2017 R1 | Public URL cited in unified guideline | Is itself a dictionary | n/a | Lead only; cannot stand in for P1/P2 dictionary |

## 3. Per-package records

### 3.1 P1 — Free D&E sample (in hand)

| Item | Value |
|---|---|
| Package ID | P1-ISBSG-DE-Oct2025V4-sample |
| Exact release label / version | "D&E Corporate Release October 2025 V4", as written in the workbook's cell A2 |
| Source URL | https://www.isbsg.org/wp-content/uploads/2026/02/ISBSG-DE-Release-Oct-2025-V4-sample.zip (linked from the D&E data page) |
| Retrieval date | 2026-12-06T12:07Z; server Last-Modified 2026-02-16 |
| Retrieved by / channel | Researcher's workstation, direct HTTPS download, no registration |
| File inventory | `ISBSG-DE-Release-Oct-2025-V4-sample.zip`, 76,573 bytes, SHA-256 `1410840b84ae34cc4553e41247b3e9e2aeb2c36d3772ee49270e4999662ef438`. It contains one file: `ISBSG D&E - Release Oct 2025 V4 sample.xlsx`, 83,194 bytes, SHA-256 `e705a882f938d48111a69557702db4c00f94689f29da29142e5e026089bbd928` |
| Storage location | `data/raw/isbsg/download/` (zip) and `data/raw/isbsg/extracted/` (xlsx), both git-ignored. The column profile is in `data/raw/isbsg/audit/sample_column_profile.csv`, also git-ignored because it contains example values |
| Matching dictionary | **None included.** The workbook has field and group headers only |
| Licence / terms | **None included in the package.** The website terms cover website use only (O8). Data-use terms for the sample are therefore unknown, so publication is not cleared |
| Structure | One sheet with 30 data rows. Row 3 holds 25 field groups (e.g. Rating, Sizing, Effort, Schedule, **Estimates**, Project team, Costs) and row 4 holds about 252 field names. There is a vendor note that one column lacks the ";" delimiter |
| Row count / unique project count | 30 rows / 30 unique `ISBSG Project ID` values. No duplicates |
| Planning-estimate field present? | **Column present, values absent.** `Effort estimate`, `Size estimate`, their approach/method fields, `Delivery date estimate`, `Cost estimate`, `Estimating tool` and `Estimate compilation date` are empty in all 30 rows |
| Actual-effort target present? | Yes. `Summary Work Effort` is populated in 30/30 rows; `Normalised Work Effort` in 30/30 |
| Other observations | All rows have Data Quality Rating B and Resource Level 1. Development Type takes 2 values, 5 `Project Activity Scope` variants (several exclude requirements and implementation), `Recording Method` is filled in 15/30 rows, `Implementation Date` 16/30 and `Year of Project` 30/30 |
| Adequacy | **Not adequate for Gate 2.** It confirms the schema of this release, including the planning-estimate columns and an `Estimate compilation date` field that may help with timing. It cannot show how complete the estimate fields are, give a usable sample size, or show the dictionary's definitions or the data terms |

**What P1 establishes:**
- The release schema carries planning-estimate fields and an estimate-date field. If that date field is populated in the full data, it could give row-level timing evidence that the plan's Class A/B scheme did not anticipate.
- The free sample cannot answer the Gate 2 questions. Those questions need the full release (P2), its field descriptions PDF, and its licence terms, or a written answer from ISBSG.

### 3.3 P4 — SiP task effort dataset (primary dataset after Amendment 1)

| Item | Value |
|---|---|
| Package ID | P4-SiP-fed32c6 |
| Source | https://github.com/Derek-Jones/SiP_dataset, pinned at commit `fed32c65e974bdcabd417c695508fed05f93c215` (2026-10-06, "Added LICENSE.md file") |
| Retrieval | 2026-12-06T12:21Z, raw.githubusercontent.com at the pinned commit |
| Files (bytes, SHA-256) | `Sip-task-info.csv` 1,699,689 `28621aa8b0ce05c270085a78e96a4d37f1bb39c1a5d260059ff3c197de961a4a`; `est-act-dates.csv` 409,164 `4d5a5ea633969dd782ab3d6b2b0c6cf2fcc65d9bb1c22f332ac7d9abf5ead1e9`; `LICENSE.md` `12058cb83e65ea2a3010c376b817cd95c027093fe2e01a7a790169b96e94745c`; `README.md` `b5b78d2cfa3c9d0307e73f481ab726353b11ef60064e9dbc9e4e523db4ba1f5a`; `code/Sip-task-info.R` `759e4db933ba72c63de585005c458f88824ac8e5aefcaad2bf49974af451e2c5`; `code/README.md` `7f94806a8e8bb8c32300e1721cc28a1a51c1182cf02146e8abd2ba81c0569b42` |
| Encoding | `Sip-task-info.csv` is Windows-1252 and fails to read as UTF-8; `est-act-dates.csv` is ASCII. Dates use the format `dd-Mon-yy` |
| Storage | `data/raw/sip/` (git-ignored) |
| Licence | **CC BY-NC-ND 4.0** (LICENSE.md). Analysis and publication of findings are explicitly permitted. Non-commercial use only. **No distribution of modified or derived versions of the dataset**, so processed tables must never be committed or published; publish code and aggregate results only. Attribution text is required: "SiP Task Effort Estimation, 2019, Dr Stephen Cullum / Software in Partnership Limited. Licensed under CC BY-NC-ND 4.0", with a link to the repository and a citation of arXiv:1901.01621. Re-identification attempts are prohibited. The README asks users to tell the authors when the data is used in a paper |
| Dictionary | No formal dictionary. Field meanings come from Jones & Cullum (2019), arXiv:1901.01621v1 (HTML version), read 2026-12-06. The opening sections were read verbatim; later sections only as a summary. Established: the status lifecycle (§2.2.1); CHRONICLE means actuals are still being recorded; the estimate is made by the responsible developer and "locked" on approval before work starts (§1.1). Still unconfirmed: that the stored estimate is the original value; the meaning of TEMPLATE; whether Priority changed over time |
| Structure | 12,299 rows × 17 columns, describing **10,266 unique tasks**. A multi-developer task has one row per developer; task-level fields are identical across those rows, and `DeveloperHoursActual` sums to `HoursActual` for all 1,384 multi-row tasks. `est-act-dates.csv` has the same 12,299 rows, with dates identical within each task |
| Projects / people | 20 projects (`ProjectCode`), 77 breakdown codes, 22 developers. Tasks per project are very unequal: PC2 4,126, PC18 2,299, PC9 1,255; 11 projects have ≥100 tasks |
| Estimate / target | `HoursEstimate` and `HoursActual` are complete for all tasks, with no zero or negative values |
| Dates | `EstimateOn` complete for all tasks, covering 2004-02-26 to 2014-12-05; `StartedOn` missing for 302 tasks; `CompletedOn` missing for 2,070 |
| Estimate vs start order (tasks with a start date, n = 9,964) | earlier: **786**; same day: **9,133 (91.7%)**; later: **45** |
| Strict subset (estimate earlier) | 786 tasks in 16 projects, 61% from PC2; 6 projects have ≥30 such tasks; median gap 5 days |
| Status | COMPLETED 4,049; FINISHED 3,867; CHRONICLE 1,847; RELEASED 259; CANCELLED 166; ESTIMATED 75; AUTHORISE 2; TEMPLATE 1 |
| Not computed | No estimate-versus-actual error or accuracy statistic has been calculated. That is a Study 2 result and waits until the protocol is locked |
| Adequacy | **Adequate for Study 2 at task level**, subject to decisions D13–D15 and the field audit in `gate2_sip_field_audit_register.csv` |
| Gate 2 outcome (2026-12-06) | **GO.** Target and baseline are defined and compatible (hours, task scope). The baseline has process-documented pre-work timing, from the locked estimate and `EstimateOn`. The primary population is 8,023 tasks. The rolling-origin design gives 1,808 test tasks with calibration sets of 292 or more per origin. The licence permits analysis and publication. Remaining limitations: day-precision timing for 91.7% of tasks; predictor values are snapshots that may postdate estimation (Class B); the stored estimate is not confirmed to be the original. Sample flow and design are in `Study2_SiP_Protocol_v1.0.md` (locked 2026-12-06) §2.1 and §4 |

### 3.2 Template for further packages

Copy this block per package.

| Item | Value |
|---|---|
| Package ID | pending |
| Exact release label / version | pending |
| Retrieval date | pending |
| Retrieved by / channel | pending |
| File inventory (name, bytes, SHA-256) | pending |
| Matching dictionary (title, release, date, SHA-256) | pending |
| Release notes / quality-rating guide | pending |
| Licence / terms document (title, date, SHA-256 or archived copy location) | pending |
| Permitted: analysis | pending |
| Permitted: publishing aggregate results | pending |
| Permitted: publishing code | pending |
| Permitted: publishing trained models | pending |
| Permitted: showing example records | pending |
| Storage location (outside Git tree) | pending |
| Planning-estimate field present in this package? | pending |
| Actual-effort target present in this package? | pending |
| Row count / unique project count | pending |
| Adequacy: feasibility only, or sufficient for Study 2 | pending |

## 4. Open questions for ISBSG (draft only — do not send without approval)

1. Which release is the current free D&E sample drawn from, how many projects/fields does it contain, and under what terms may it be used in academic research and reported?
2. Does the subscription's field-descriptions PDF for the current release define `Effort estimate` / `Size estimate` as made during the Planning activity, as the 2017 R1 descriptions did?
3. What do the licence terms permit for a doctoral/academic publication: aggregate results, code, trained model release, illustrative rows?
4. Is there academic or student pricing?
5. In the current release, what share of D&E projects have a non-empty `Effort estimate`? Is `Estimate compilation date` defined as the date the planning estimate was made, and how often is it populated?
6. Do the subscription's licence terms exist as a document that can be reviewed before purchase?

## 5. Gate 1 exit checklist

- [ ] Exact release and matching dictionary identified (not inferred from filenames)
- [ ] Terms/licence document read and archived
- [ ] Planning estimate and actual effort confirmed present in the exact package
- [ ] Package adequacy decided: feasibility-only vs sufficient
- [ ] Inspection is lawful under the acquired terms
- [ ] Storage plan in place (raw data outside the Git working tree)
