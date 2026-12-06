# Study 2 Gate 1 Release and Access Register

**Implements:** Gate 1 of `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`
**Status:** OPEN. Free sample P1 obtained and profiled on 2026-12-06 (inadequate for Gate 2). No purchase and no contact made.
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
