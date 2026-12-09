# EstiCalibre Project Completeness Review

**Review date:** 2026-12-05
**Repository state reviewed:** `main`, commit `18813aafa2a5b810ad5041369e8bfcac73b98a8e` (`Complete v0.5 post-run analyses`)
**Review type:** Read-only project-wide status, configuration, documentation, source-tree, Git, and artifact review. No files were changed as part of the review other than creation of this report. No tests or experiment runs were launched.

## Executive summary

The **approved v0.5 research analyses are complete**: the 11-panel retrospective batch, the CHN-R1 training-data availability analysis, and the 75-hypothesis primary-panel paired comparison are documented as finished and artifact-audited. The paired results are post hoc and familywise-adjusted, and all results are retrospective. There are no remaining analysis tasks identified inside the approved v0.5 scope.

There are, however, important repository and reproducibility follow-ups. The most urgent issue found in this review is that all five raw dataset files are **tracked in Git**, despite the README saying datasets are not bundled and despite the source register saying COCOMO81 and Kitchenham must not be redistributed while their terms remain unresolved. This needs an explicit repository-distribution decision. The review did not determine whether the GitHub repository is public, nor did it remove files or rewrite history.

Other outstanding items are a missing automated test suite, incomplete historical run provenance and fit-detail records, documentation that still presents excluded COCOMO81 work as an immediate action, and improvements for warning capture in future runs. These are not blockers to the completed v0.5 results, but they matter for maintenance, reproducibility, and clear distribution.

## 1. Project inventory reviewed

The tracked project includes:

- **Python package:** 15 modules under `src/effort_estimation/` covering data loading, roles, preprocessing, split generation, models, metrics, intervals, experiments, diagnostics, inference, figures, reporting, readiness, runner, and CLI.
- **Configuration:** five dataset configs, 11 approved panel configs, and two experiment configs.
- **Research decisions:** frozen v0.5 protocol, dated decision log, approved retrospective feature plan and matrix, field-level temporal provenance registers, source and dataset registers, and feature-risk register.
- **Research reports:** implementation plan/status, feasibility/protocol, source and data dictionaries, execution review, post-run audit, training-size report, and paired-inference report.
- **Analysis code and result summaries:** paired-inference script, 75-row results table, project-loss table, input audit, importance stability summary, and training-size summary tables.
- **Source data:** five tracked files under `data/raw/` (China, NASA93, Desharnais, COCOMO81, Kitchenham).
- **Generated run outputs:** 11 standard panel folders, the CHN-R1 Section 11 run folder, and paired-inference outputs are locally present but ignored by Git. The committed documentation summarizes and audits these artifacts.
- **Supplied references and archives:** retained under `docs/data_dictionaries/references/` and `docs/data_dictionaries/archive/`.
- **Packaging:** `outputs/EstiCalibre_v0.5_PostRun.zip` and `outputs/EstiCalibre_v0.5_essential_files.zip` exist locally and are ignored by Git.

The repository had 126 tracked files before this report was added. The working tree was clean and `main` was synchronized with `origin/main` at the reviewed commit.

## 2. v0.5 scope and completion

| Workstream | Status | Review finding |
|---|---|---|
| Frozen protocol | Complete | v0.5 is frozen for 11 retrospective panels across China, NASA93, and Desharnais. |
| Standard panel runs | Complete | All 11 panels completed point-model fitting, tuning, interval calibration, held-out scoring, diagnostics, and output generation. The execution review reports 1,100 point-metric rows, 2,640 interval-metric rows, 125,760 interval records, and 52,400 predictions. |
| China Section 11 | Complete | CHN-R1 (`AFP`) only; 300 reduced fit subsets across 75%, 50%, and 25% fractions. The full-pool reference and fixed calibration/test memberships were identity-checked. Results are descriptive. |
| Primary paired comparison | Complete | 75 held-out MAE hypotheses across CHN-R1, NASA-R1, and DES-R1; one global Holm adjustment. The audit reports zero missing/failed prediction records and 32 of 75 hypotheses below adjusted 0.05. |
| Importance and data-quality review | Complete | Summaries are recorded in the post-run audit; importance is associational and data-quality flags are non-destructive. |
| Research distribution package | Present locally | ZIPs are ignored by Git. The PostRun package was previously audited for contents and hashes; this review did not recreate or alter either archive. |

### Required interpretation

- The paired-comparison family was fixed after test outputs were inspected. Label it **post hoc, familywise-adjusted inference**; do not call it prospectively preregistered or untouched confirmatory evidence.
- Training-size findings, secondary panels, interval comparisons, feature importance, and non-MAE metrics remain descriptive.
- All approved panel results are retrospective. **Strict ex-ante predictors approved: zero.** Do not represent them as project-start predictions.
- Do not clip or remove the extreme but finite `log1p` Linear/Ridge predictions. The saved outputs and targeted exact-split refits support high-leverage extrapolation as the explanation; altered handling would require a dated amendment and new run IDs.

## 3. Incomplete items and risks

### High priority: raw data are committed despite non-redistribution notes

`git ls-files data/raw` confirms that all of these files are tracked in the current branch and therefore present in its committed history:

| File | Recorded rights/status | Review concern |
|---|---|---|
| `data/raw/china.arff` | Exact selected variant has recorded DASE CC0 study basis and Zenodo CC BY 4.0 metadata. | Preserve attribution and variant identity; use must follow the exact-source terms. |
| `data/raw/nasa93.arff` | Exact selected variant has recorded CC BY 4.0 Zenodo basis. | Preserve attribution and exact variant identity. |
| `data/raw/desharnais.csv` | Analysis/derived-results basis recorded through content-equivalent DASE CC0 source, with upstream-rights caveat; original mirror license unspecified. | Existing review says this is a source-record basis, not independent chain-of-title verification. |
| `data/raw/cocomo81.csv` | Rights-holder scope unverified; analysis/publication gate remains closed and v0.5 excludes it. | The source register explicitly says rights are unverified; README says v0.5 does not authorize redistribution. Yet the raw CSV is committed. |
| `data/raw/kitchenham.arff` | Reuse terms unverified; user has put the branch on hold; source register says do not redistribute pending terms review. | Raw ARFF is committed although the branch is on hold and terms remain unverified. |

The README's Quick Start says dataset files are “not bundled with the repository,” but the five raw data files are tracked. That statement is factually inconsistent with the Git tree. The README also states that the repository does not grant data rights and specifically says COCOMO81 redistribution is unauthorized. A tracked file is available to users with access to the repository; this is therefore a material repository-distribution and provenance concern, especially for COCOMO81 and Kitchenham.

**Action:** decide whether the tracked raw files are permitted in this repository. If not, remove them from future tracked content and decide how to address prior Git history and already-pushed copies. A normal deletion in a later commit does not remove old versions from repository history. Confirm the repository's visibility and any distribution obligations before choosing the remedy. No files or history were changed by this review.

### Medium priority: automated verification suite not found

The project specification and implementation plan describe automated checks for parsers, checksums, split separation, train-only preprocessing, conformal finite-sample ranks, metrics, paired alignment, and a synthetic end-to-end run. The current tracked file search found no test files, pytest/tox configuration, or CI workflow. `pyproject.toml` declares runtime dependencies and CLI entry points but no test tooling or test command.

This does not invalidate the already performed artifact audits, but it makes future code changes harder to verify and leaves the plan's automated-verification deliverable unfulfilled. Tests were not run or added as part of this review.

**Action:** add a small, data-independent test suite and documented test command in a future engineering task; include synthetic CSV/ARFF fixtures so licensed benchmark data are not required.

### Medium priority: historical run provenance cannot be reconstructed fully

- The standard 11-panel manifests have `git_revision: null`; the audit explicitly says not to backfill them.
- The later Section 11 run records a commit, branch, dirty-tree state, and tracked-diff/source/config hashes, so its provenance is stronger.
- Standard fit-detail artifacts retain selected parameters but omit CV best scores, realized fold counts, full candidate result tables, and structured per-fit warning/error records.
- The standard batch emitted NumPy masked-array `invalid value encountered in cast` warnings during artifact writing. Audited core numeric results were finite, but the warnings were not logged per fit in the historical outputs.

**Action:** keep historical manifests unchanged and document the limitation. For future runs, record full commit SHA, branch, clean/dirty status and diff or source-snapshot hash, realized CV details, candidate results, and structured warnings.

### Medium priority: implementation plan has stale next-action wording

`implementation_plan.md` still lists resolving COCOMO81 rights as an “Immediate next action” and describes work across the broader original four-dataset program. Current v0.5 decisions explicitly exclude COCOMO81; the user's latest status says excluded/held/deferred branches are follow-up considerations, not blockers to v0.5 completion. This wording can make a finished v0.5 deliverable look unfinished or invite work outside the current scope.

**Action:** revise the plan's current-state and immediate-action sections in a later documentation update to say v0.5 is complete and list COCOMO81, DES-S2, Kitchenham, and ISBSG as gated future work. Preserve dated historical work-log entries as historical records.

### Lower priority: warning and optional predictive-interval follow-ups

- Improve CV-result and warning capture in future runs, as above.
- Bootstrap predictive intervals remain outside frozen v0.5; the existing bootstrap estimates paired metric uncertainty and is not a predictive-interval method.
- The optional demonstration application was deferred until after the research pipeline; no app is present. It is not a v0.5 completion requirement.

## 4. Dataset and scope decisions

| Dataset/panel | Current status | Remaining gate, if resumed |
|---|---|---|
| China, NASA93, Desharnais approved panels | Included and analyzed retrospectively | Strict ex-ante timing remains unapproved; any future ex-ante study needs new availability evidence and protocol decisions. |
| COCOMO81 | Excluded from v0.5 | Resolve exact reuse rights/provenance and any remaining source/version/feature-timing questions before future analysis. Its raw file's Git tracking also needs the distribution decision above. |
| DES-S2 | Excluded | Resolve the `PointsAjust` source/formula discrepancy, including Project 66, before reconsideration; retain source values meanwhile. |
| Kitchenham | On hold by user direction | Do not resume licensing, chronology, or empirical work unless directed. Reuse terms and chronology semantics remain open. |
| ISBSG | Deferred | Requires access approval, acceptable terms/budget, and sample dictionary review. |

These are not unfinished v0.5 analyses; they are explicit scope exclusions or future gates.

## 5. Documentation and packaging findings

1. **README/data mismatch:** README says raw dataset files are not bundled, but all five are tracked in Git. Correct either the repository contents or the statement after resolving rights/distribution.
2. **Plan/status mismatch:** implementation plan's immediate COCOMO81 action is stale relative to the frozen exclusion and latest v0.5 completion status.
3. **Historical entries:** older work-log rows and archived/reference drafts describe work as pending because they record earlier dates. They are historical evidence and should not be mistaken for current status. Avoid rewriting them as though they were current.
4. **Output availability:** large run artifacts and both ZIPs are excluded from Git. A fresh checkout will not contain them; README correctly tells reviewers to preserve local experiment folders, but a reproducibility handoff must include the audited package/artifacts through an approved storage route.
5. **No CI/test instructions:** README gives install/readiness/run instructions but does not provide an automated test workflow because no test suite/configuration was found.

## 6. Recommended action orde

1. **Resolve data distribution:** confirm repository visibility and decide whether the tracked COCOMO81 and Kitchenham snapshots (and the other exact variants) may remain in repository history. Correct the README's “not bundled” claim consistently with the decision.
2. **Mark v0.5 complete in the plan:** align `implementation_plan.md` current-state/next-actions with the approved three-dataset scope and move excluded/held/deferred branches to future gates.
3. **Improve future-run provenance:** add CV results/fold counts, per-fit warnings, Git revision and dirty-tree/source-diff provenance to run artifacts; do not rewrite historical manifests.
4. **Add automated tests:** use synthetic fixtures and cover core parsing, split/preprocessing boundaries, interval edge cases, metrics, and paired inference.
5. **Keep research caveats attached to every handoff:** post hoc family, retrospective-only predictors, descriptive Section 11, and extreme finite predictions.

## 7. Overall disposition

**v0.5 research scope: complete.** No additional v0.5 model runs or hypothesis tests are identified as necessary.
**Repository: needs follow-up before an unqualified distribution claim.** Raw data are committed while two files have unresolved reuse rights and the README says data are not bundled.
**Reproducibility: usable with documented limitations.** Audits and manifests provide substantial traceability, but historical Git revisions and fit-level CV/warning details are incomplete.
**Future research: explicitly gated.** Strict ex-ante prediction is not approved; COCOMO81/DES-S2 remain excluded, Kitchenham remains on hold, and ISBSG remains deferred.

## Reviewed records

- `README.md`, `.gitignore`, `pyproject.toml`, `source_register.csv`
- `implementation_plan.md`, `implementation_status.md`
- `EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md`, `EstiCalibre_Protocol_v0.5_Decision_Log.md`
- `EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md`, `EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv`
- `docs/execution_review_v0.5.md`, `docs/post_run_audit_v0.5.md`
- `docs/results/primary_paired_inference_v0.5.md` and its CSV/JSON outputs
- `docs/results/china_training_availability_v0.5.md` and its summary tables
- `docs/data_dictionaries/licensing_review.md`, `docs/data_dictionaries/source_review.md`, dataset dictionaries, and feature timing review
- Tracked source/config inventory, raw-data tracking state, Git branch/commit state, and local output/package presence

The review was read-only with respect to the existing project. It did not execute the model runner, install dependencies, run tests, alter dataset files, rebuild ZIPs, or modify Git history.
