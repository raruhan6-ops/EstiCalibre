# Ex-ante Feature Timing Evidence Log

**Workstream:** separate follow-up to frozen EstiCalibre v0.5  
**Prediction moment under review:** immediately before project execution begins  
**Current status:** historical-source search closed with negative finding; no predictors approved  
**Last reviewed:** 2026-12-06

## Purpose

This log evaluates whether the specific feature values stored in historical software-effort datasets can be shown to have been available at the stated project-start prediction moment. A feature's usefulness in a cost model, conceptual meaning, or description as an estimate does not by itself establish when its recorded value was known.

This workstream does not change the frozen v0.5 protocol, feature panels, manifests, predictions, or conclusions. The existing field-by-field review remains the baseline; this log adds source follow-up rather than silently changing any timing decision.

## Current decision

No source examined so far changes the existing decision: **zero strict ex-ante predictors are approved**. In particular, the best timing information found for NASA93 concerns project completion years, while the dataset lacks project start dates. That can support retrospective chronological ordering for a different estimand, but it does not show that NASA93's stored feature values were available at project start.

**Negative finding entered 2026-12-06:** based on the completed field-level timing review, the additional source review recorded here, and the user's direction that no supporting evidence can be found, the historical-source search is closed for the reviewed versions of China, NASA93, and Desharnais. No row-level pre-execution snapshots or authoritative collection records have been identified that link the stored candidate values to the defined project-start prediction moment. This is a documented lack of located evidence, not proof that no such records exist in private or unsearched archives. Strict ex-ante approvals remain zero. Reopen only if new, specific source material is produced.

## Source findings

| Dataset / fields | Source evidence found | What it establishes | What it does not establish | Current status |
|---|---|---|---|---|
| NASA93, completion year and general project attributes | Bosu's empirical dataset-quality thesis describes 93 NASA projects undertaken during 1971–1987; it reports that the PROMISE version records project completion years, but says project start dates are absent. It discusses using prior completed projects to model subsequent projects and potentially update estimates for projects already underway. | The completion-year field can support selected retrospective or time-aware analyses, subject to the stated data limitations. | It does not establish the exact date each effort multiplier, size value, mode, or other stored predictor was assigned for each project, nor that those values were available before execution. | No project-start approval. Completion year is retrospective metadata only. |
| NASA93, COCOMO-I effort multipliers and `equivphyskloc` | The NASA93 ARFF describes the schema and the 15 COCOMO-I discrete attributes; Bosu notes that multiplier values were obtained from regression analysis of original COCOMO81 data. | It establishes the COCOMO model semantics and the structure of the published benchmark. | Model-input semantics or a historically estimated LOC label do not establish row-level measurement/assignment time in NASA93. | Existing unresolved / sensitivity decisions remain. |
| China, `AFP` and function-point components | The completed feature-timing review reports that dataset provenance is poor and sources do not give row-level measurement dates or a verified collection phase. Later studies describe the fields and use them for effort estimation. | Field definitions and common retrospective use are documented. | Repeated reuse in prediction studies does not prove the values were captured before execution; the sources do not provide project-level timestamps. | Sensitivity only; no strict ex-ante approval. |
| Desharnais, experience, language, function-point and team fields | Published dataset summaries describe 81 historical projects and field meanings; the timing review records missing planned-versus-actual semantics and value dates for plausible fields. | Variable roles and the benchmark's historical project scope are described. | These secondary summaries do not establish when each value was recorded for each project, or whether language and experience reflect project-start plans/state. | Unresolved or sensitivity-only per existing register. |

## Interpretation

The strongest evidence lead is **not yet a project-start label**. NASA93 completion years can potentially support a separate historical forecasting design in which only projects completed before a cutoff train a model for later projects. This would answer a different question: whether past completed-project records help estimate later projects (and potentially update estimates after work has started). It would not validate a pre-execution predictor set for the same project's inputs.

For the original proposal's project-start claim, row-level evidence is still required: dated estimation sheets, requirements baselines, project plans, archived proposal records, or an authoritative data custodian statement linking the stored predictor values to a pre-execution snapshot. If those records cannot be found, the defensible paths are prospective collection or an explicitly retrospective paper.

## Next evidence actions

1. **NASA93:** trace the cited Lum et al. (2006) source and PROMISE/DASE provenance to see whether any source gives dates for predictor assignment, rather than only completion years. Check whether a NASA custodian/source document or contemporaneous COCOMO worksheets survive. Do not infer predictor timing from COCOMO definitions.
2. **China:** pursue the original dataset source/curator trail for the 499-project table and ask whether archived project-level estimation snapshots exist. Existing reports that repeat field descriptions are not new timing evidence.
3. **Desharnais:** trace the original dataset publication and source organization documentation for data collection protocol or dated project-estimation records. Keep `TeamExp`, `ManagerExp`, and `Language` out of a primary ex-ante panel until planned/observed status and snapshot timing are established.
4. **COCOMO81:** keep excluded from v0.5 for rights and provenance reasons. If reconsidered for a new study, separately establish both data-use authority and per-record input timing; COCOMO's original estimation purpose alone is not sufficient evidence.
5. **Stop/go rule:** if project-level timing evidence is unavailable, record that result and pivot to a time-aware retrospective study or prospective data collection. Do not relax the existing ex-ante standard to make a benchmark fit.

## References reviewed

- Bosu, S. (2015). *Data Quality in Empirical Software Engineering*. University of Otago doctoral thesis, §5.2, especially NASA93 discussion at pp. 89–91. [Repository record and thesis](https://ourarchive.otago.ac.nz/esploro/outputs/doctoral/Data-Quality-in-Empirical-Software-Engineering/9926479903701891). The repository's current signed object URL is temporary; cite the stable thesis record in project outputs.
- NASA93 ARFF schema and comments, `timm/ourmine` mirror. [NASA93 ARFF](https://github.com/timm/ourmine/blob/master/our/arffs/effest/nasa93.arff). This is schema/provenance context, not row-level timing evidence.
- Existing EstiCalibre field-level source review: `docs/data_dictionaries/feature_timing_review_v1.1.md` and `docs/data_dictionaries/feature_timing_register_v1.1.csv`.

## Change control

Any predictor approval requires an appended evidence record identifying the exact field, dataset/version, source page or archived record, what timing it proves, and the reviewer decision. Approval must not be backdated. Any actual ex-ante modeling requires a newly dated protocol and new run IDs, separate from frozen v0.5.
