# Study 2 Gate 2 Audit Procedure

**Implements:** Gate 2 of `docs/research/implementation_plan_planning_stage_study_2026-12-06.md`
**Status:** Template. Cannot start until Gate 1 has an exact package and matching dictionary in hand.
**Prepared:** 2026-12-06

## 1. Files

- `gate2_field_audit_register.csv`: one row per field in the exact release. It is pre-seeded with fields known from **older** ISBSG releases. The `lead_note_not_evidence` column records what those older documents suggest. It is never evidence for a decision. Rename rows to the exact field names in the obtained dictionary, add every field the dictionary lists, and delete rows the release does not have.
- This procedure, plus a sample-flow table (§4) filled in at audit time.

## 2. Column rules

| Column | Rule |
|---|---|
| `release_id` | Package ID from `gate1_release_access_register.md`. One release per register copy. |
| `field_definition_exact_release` | Short paraphrase of the dictionary for **this** release, with page/section in `dictionary_citation`. |
| `planned_or_actual` | `planned`, `actual`, `derived`, or `n/a`, as the dictionary states it. Use `unknown` if it does not say. |
| `cutoff_availability_evidence` | What shows the value existed by the end of planning. A field being useful or conventional is not evidence. |
| `evidence_class` | A = dictionary states planning-time production for this release. B = process-documented, no row timestamps. C = ambiguous or post-cutoff. |
| `leakage_risk` | `none`, `possible`, `direct`, or `target`. |
| `primary_decision` | `primary`, `sensitivity_only`, `filter_only`, `chronology_only`, `exclude`, or `unresolved`. Only Class A, or Class B under explicit claim wording, may be `primary`. |

## 3. Audit steps (in order; no outcome modelling at any step)

1. Record file inventory and hashes in the Gate 1 register. Store raw files under `data/raw/isbsg/`, which `.gitignore` already excludes. Never commit them.
2. Map every dictionary field into the register.
3. Check identifier uniqueness and duplicate projects, and decide how a project with several rows is represented (D2 in the Gate 0 brief).
4. Audit the target: units, recorded lifecycle scope, zero/negative/implausible values, and quality rating.
5. Audit the planning baseline: definition, units, same scope as the target, missingness, and timing.
6. Classify each candidate predictor (definition, planned/actual, evidence class, leakage).
7. Fill in the sample flow (§4).
8. Record what the licence terms permit (from Gate 1).
9. Make the go/no-go decision (§5).

Steps 4–5 may compute counts, ranges and missingness of the target and baseline. They must **not** compute the accuracy of the baseline against the target, or any other error metric, because that is a Study 2 result and has to wait until the protocol is locked.

## 4. Sample-flow table

| Step | Filter | Projects remaining | Rows remaining | Reason |
|---|---|---|---|---|
| 0 | All records in package | | | |
| 1 | Data quality rating filter (predeclared) | | | |
| 2 | Consistent recorded effort scope | | | |
| 3 | Target present and valid | | | |
| 4 | Planning estimate present and valid | | | |
| 5 | Complete on candidate primary predictors | | | |
| 6 | One record per project | | | |

Then report the implied fit/calibration/test sizes under a 60/20/20 project-level split. Check that the calibration size gives a stable conformal rank at 80% and 90%; the finite-sample minimum is not enough.

## 5. Go/no-go

Go only if all of the following hold: the exact-release target and planning baseline are defined and compatible; every primary predictor has Class A evidence (or Class B with claim wording); the sample is large enough for the partition design; and the terms permit the intended analysis and publication. Otherwise record the no-go and its reason in the Gate 1 register, and do not relax the timing rule or substitute an older dictionary.
