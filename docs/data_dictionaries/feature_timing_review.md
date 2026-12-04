# Feature Timing Review Worksheet

## Decision rule

The prediction moment is **before project execution begins**. For a field to enter the primary feature set, record evidence that its value (or a value of the same kind) existed at that moment. A field description alone is insufficient. For example, "function-point count" identifies a measurement but does not say whether the count was estimated from requirements or computed from the completed system.

Use these decisions:

- **Primary candidate:** source or collection documentation establishes that the stored value is an estimate-time input.
- **Sensitivity only:** plausibly useful, but the stored measurement time is unclear or may be after project start.
- **Exclude:** identifier, target-derived field, completion/outcome measure, or otherwise unavailable at the stated prediction moment.
- **Unresolved:** evidence is insufficient to decide. Unresolved fields stay out of confirmatory primary features.

## Evidence to collect for each field

1. Find the original dataset codebook, source paper, collection protocol, or archived dataset description. Prefer the source record and original study over papers that only reuse the data.
2. Identify the exact definition of the field in the selected file version.
3. Look for explicit timing words: *estimated*, *planned*, *at project start*, *actual*, *completed*, *final*, or *measured*. Record the field's measurement date or phase if given.
4. Distinguish a predictor's general usefulness in COCOMO/function-point estimation from evidence about when this dataset's stored value was recorded.
5. If documentation is silent, check the original research authors or dataset curators for the collection protocol. Do not infer timing from a low correlation, high correlation, or model performance.
6. Save the source URL/DOI, page or section, a short paraphrase, decision, reviewer, and date in the table below. If no source answers the question, record that search and leave the field unresolved.

## Field review queue

| Dataset / field group | Current treatment | Question to resolve | Evidence that would support primary use |
|---|---|---|---|
| China: `Input`, `Output`, `Enquiry`, `File`, `Interface` | Candidate primary; unresolved | Are these counts estimated from requirements before execution, or counted from delivered software? | Source collection protocol explicitly dates counts at estimation/planning, or labels them as planned estimates. |
| China: `AFP` | Aggregate-size sensitivity | Is AFP a planned/estimated adjusted function-point count or a final measured count? | Same as above, plus the AFP adjustment procedure used at estimate time. |
| China: `Added`, `Changed`, `Deleted` | Sensitivity only | Do these represent expected project scope or changes observed during execution/completion? | Definition and collection timing show they were forecast before execution. Otherwise exclude from ex-ante analysis. |
| China: `Resource` | Excluded | What do numeric codes 1-4 mean, and are they planned resource/team assignments? | Code mapping and explicit project-start availability. |
| NASA93: `cat2`, `forg`, `center`, `mode`, COCOMO drivers | Candidate primary; unresolved | Were these project descriptors/driver ratings assigned at estimation time or retrospectively? | Dataset protocol or source study identifies them as estimate-time COCOMO inputs. |
| NASA93: `equivphyskloc` | Sensitivity only | Does it represent estimated size or realized physical KLOC? | Field definition explicitly says estimated KLOC available before execution. |
| COCOMO81: `dev_mode` and 15 effort multipliers | Candidate primary; unresolved | Are the stored mode and ratings the inputs used to make the original estimate, or retrospective classifications? | Source says they were the COCOMO inputs recorded before execution. |
| COCOMO81: `loc` | Sensitivity only | Is this estimated KLOC or final measured source size? | Field definition explicitly says planned/estimated KLOC at the estimation date. |
| Desharnais: `TeamExp`, `ManagerExp`, `Language` | Candidate primary; unresolved | Are experience and language values recorded as of estimation, or later? | Collection protocol states team/manager experience and selected language were known at the estimation moment. |
| Desharnais: `Transactions`, `Entities`, `Adjustment`, `PointsNonAdjust`, `PointsAjust` | Sensitivity only | Were these derived from requirements before coding, or counted/calculated from the completed system? | Documentation dates the analysis and function-point values before execution and gives the estimation procedure. |
| Any dataset: `Length`, `Duration`, `YearEnd`, `year` | Excluded or sensitivity only | Does this describe completion or a known planning value? | Only a documented planned duration could be considered in a separate early-planning setting; actual duration/completion year stays out. |

## Evidence log

Add one row per reviewed field group. Keep source references precise enough for another researcher to find the same statement.

| Dataset / fields | Source URL / DOI and location | Timing evidence found | Decision | Reviewer / date |
|---|---|---|---|---|
|  |  |  | unresolved |  |

## Current source limits

- The [China Zenodo record](https://zenodo.org/records/268446) describes the file as FunctionPoints metrics, but does not state whether individual counts were planned estimates or realized counts.
- The [NASA93 Zenodo record](https://zenodo.org/records/268419) describes the 93 projects, COCOMO attributes, LOC measure, and actual effort target; it does not specify when each recorded input was measured.
- The [NASA93 PROMISE page](https://openscience.us/repo/effort/cocomo/nasa93.html) documents the historical cohort and data source, but not predictor measurement timestamps.
- The [COCOMO81 PROMISE page](https://openscience.us/repo/effort/cocomo/coc81.html) documents dataset corrections and COCOMO context, but does not establish that the CSV's stored LOC and ratings are estimate-time values.
- The Desharnais ARFF notes identify `Length` as duration and warn about its use as an independent variable, but the other function-point fields still need a source-backed measurement-time decision.

Until evidence is added to the evidence log, retain the current false approval flags and do not run confirmatory models.
