<div align="center">

# EstiCalibre

### Statistics and data science on software engineering data

Uncertainty-aware effort prediction for software tasks, using conformal intervals, bootstrap inference and prespecified studies, in a tested and reproducible Python pipeline.

<br>

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white)
![Protocol v0.5](https://img.shields.io/badge/protocol-v0.5%20frozen-4051b5)
![Approved panels](https://img.shields.io/badge/approved%20panels-11-238636)
![Studies 2-4](https://img.shields.io/badge/studies%202--4-complete-238636)

</div>

EstiCalibre is an applied statistics and data science project on a software engineering problem: predicting how long software work will take, and how sure we can be. The data come from software projects and issue trackers. The analysis uses statistical learning, conformal prediction and resampling inference. The code is built with software engineering practice: tests, CI, versioned configuration and auditable runs.

It has two parts:

1. **Study 1 (protocol v0.5).** A retrospective benchmark on three project-level datasets: China, NASA93 and Desharnais. It is complete. Most of this README describes it.
2. **Studies 2–4.** Three prespecified rolling-origin studies at task level: SiP, CESAW and JOSSE. They ask whether ML models using task context beat a recorded estimate after a simple log-scale bias correction. All three are complete and are written up as Paper B. See [Studies 2–4](#studies-24-calibrated-estimate-vs-task-context).

> [!IMPORTANT]
> **Study 1. The standard 11-panel v0.5 model batch, the CHN-R1 Section 11 training-data availability experiment, and the 75-comparison primary-panel analysis are complete.** Training-size results remain descriptive. The paired inference was fixed after test outputs were inspected, so it is reported only as **post hoc, familywise-adjusted inference**—not prospective preregistration or untouched confirmatory evidence. This is a retrospective benchmark study: every included predictor is a stored historical attribute. **No strict ex-ante predictors are approved**, so results must not be presented as estimates made at project start.

---

## Contents

- [Methods at a glance](#methods-at-a-glance)
- [Studies 2–4: calibrated estimate vs task context](#studies-24-calibrated-estimate-vs-task-context)
- [Study scope](#study-scope)
- [Methods](#methods)
- [Current status and results](#current-status-and-results)
- [Quick start](#quick-start)
- [Data and provenance](#data-and-provenance)
- [Tests](#tests)
- [Code licensing](#code-licensing)
- [Repository map](#repository-map)
- [Research safeguards](#research-safeguards)

## Methods at a glance

| Statistics and data science | Software engineering |
|---|---|
| **Prediction intervals.** Split conformal and conformalised quantile regression (CQR), on the raw and log scales, with coverage checked by subgroup. [`intervals.py`](src/effort_estimation/intervals.py), [`study2/intervals_log.py`](src/effort_estimation/study2/intervals_log.py) | **Domain.** Effort prediction for software tasks and Jira issues, using issue-tracker change histories to establish what was known at estimation time. [`scripts/study4/`](scripts/study4/) |
| **Inference.** Cluster and stratified bootstrap of paired error differences, Wilcoxon tests and Holm adjustment. [`study2/inference.py`](src/effort_estimation/study2/inference.py), [`study3/inference.py`](src/effort_estimation/study3/inference.py), [`inference.py`](src/effort_estimation/inference.py) | **Package and CLI.** An installable package (`pyproject.toml`) with command-line runners for each study. [`src/effort_estimation/`](src/effort_estimation/) |
| **Models.** Log-scale OLS and median (quantile) regression to calibrate the estimate, tree ensembles with inner-fold tuning, and a rule that picks the calibration by validation error. [`study4/conditions.py`](src/effort_estimation/study4/conditions.py) | **Testing and CI.** 140 tests on synthetic data, run by GitHub Actions on every push. [`tests/`](tests/), [`.github/workflows/tests.yml`](.github/workflows/tests.yml) |
| **Validation design.** Rolling-origin (time-ordered) evaluation by year or quarter, so models only see the past. [`study3/design.py`](src/effort_estimation/study3/design.py), [`study4/design.py`](src/effort_estimation/study4/design.py) | **Reproducibility.** Locked, hash-recorded protocols and configs; an integrity run whose fingerprint the full run must match; checkpointed, resumable runs. [`study3/runner.py`](src/effort_estimation/study3/runner.py) |
| **Interpretation.** Permutation importance in hours, with stability across origins. [`study2/importance.py`](src/effort_estimation/study2/importance.py) | **Data engineering.** Rate-limited fetchers, checksummed sources, licence and provenance registers. [`source_register.csv`](source_register.csv), [`DATA_DISTRIBUTION.md`](DATA_DISTRIBUTION.md) |
| **Data quality and privacy.** Leakage and timing audits per field, and suppression of group cells under 30 in published tables. [`docs/research/study4/gate2_josse_field_and_timing_audit.md`](docs/research/study4/gate2_josse_field_and_timing_audit.md) | **Change control.** Gated workflow with dated protocol amendments, and post hoc work labelled as such. [`configs/study4/josse_v1.yaml`](configs/study4/josse_v1.yaml) |

## Studies 2–4: calibrated estimate vs task context

Each study had a protocol that was locked and hash-recorded before any outcome on its dataset was computed. Each then passed the same gates:

| Gate | What happens |
|---|---|
| 0–2 | Study brief, then data access and licence, then a field and timing audit |
| 3 | Protocol locked |
| 4 | Pipeline checked on synthetic data |
| 5 | Integrity run (no metrics), then a full run that must match it |
| 6 | Post hoc analysis, labelled as such |

| Study | Dataset (licence) | Unit | Primary contrast: C (ML with the estimate) vs A\* (log-calibrated estimate) | Records |
|---|---|---|---|---|
| 2 | [SiP](https://github.com/Derek-Jones/SiP_dataset) (CC BY-NC-ND 4.0) | task | −0.05 h [−0.26, +0.18]: no demonstrated difference | [protocol](docs/research/study2/Study2_SiP_Protocol_v1.0.md), [results](docs/research/study2/gate5_results_record.md), [post hoc](docs/research/study2/gate6_posthoc_analysis.md) |
| 3 | [CESAW](https://doi.org/10.1184/R1/9922697.v1) (CC BY 4.0) | task | +0.09 h [+0.07, +0.12]: C more accurate, by a small margin | [protocol](docs/research/study3/Study3_CESAW_Protocol_v1.0.md), [results](docs/research/study3/gate5_full_run_results.md), [post hoc](docs/research/study3/gate6_posthoc_analysis.md) |
| 4 | [JOSSE](https://doi.org/10.5281/zenodo.7022735) (CC BY 4.0) | Jira issue | +0.27 h [−0.94, +1.39]: no demonstrated difference | [protocol](docs/research/study4/Study4_JOSSE_Protocol_v1.0.md), [results](docs/research/study4/gate5_full_run_results.md), [post hoc](docs/research/study4/gate6_posthoc_analysis.md) |

*Positive values favour C. Intervals are 95% bootstrap intervals; see each record for the resampling unit.*

Across the three datasets, ML never clearly beat the best simple use of the estimate. Calibration helped only where large estimates were biased high. The draft write-up is [Paper B](docs/research/papers/paper_b_calibrated_estimate_draft.md); it has not been submitted.

**Published outputs are aggregates only.** No per-task or per-issue rows, text or names are committed, and group cells with fewer than 30 units are suppressed. Run outputs stay in the git-ignored `outputs/experiments/`.

### Reproducing a study

Obtain the dataset into `data/raw/<dataset>/` as described in each study's Gate 1 record. The CESAW and JOSSE fetch scripts are in `scripts/study3/` and `scripts/study4/`. For JOSSE, `scripts/study4/fetch_changelogs.py` also retrieves issue change histories from the public Apache and Red Hat Jira instances, at about one request per second. Then:

```powershell
python -m effort_estimation.study4.runner --mode integrity
python -m effort_estimation.study4.runner --mode full --integrity-run outputs/experiments/study4/<integrity-run-dir>
python -m effort_estimation.study4.posthoc --help
```

Studies 2 and 3 use the same commands with `study2` or `study3`. A full run refuses to start unless the integrity run passed and the data and configuration fingerprints match. Full runs take hours; Studies 3 and 4 resume from checkpoints if interrupted.

## Study scope

The frozen v0.5 study evaluates **three datasets independently**. Their project populations, predictors, and effort units differ, so results are not pooled across datasets.

| Dataset | Target and sample | Approved panels |
|---|---|---|
| **China** | `Effort`, person-hours; **499 projects** | **CHN-R1** (primary, aggregate AFP); CHN-R2, CHN-S1a, CHN-S1b (feature sensitivities) |
| **NASA93** | `act_effort`, person-months; **93 projects** | **NASA-R1** (primary); NASA-S1, NASA-S2 (descriptor and size-feature sensitivities) |
| **Desharnais** | `Effort`, person-hours; **81 projects** | **DES-R1** (primary); DES-R2, DES-S1-CC (77 complete cases), DES-S1-IMP (81 projects with fold-contained imputation) |

The exact feature membership is recorded in the [approved feature matrix](EstiCalibre_Approved_Retrospective_Feature_Matrix_v1.0.csv) and [feature plan](EstiCalibre_Approved_Retrospective_Feature_Plan_v1.0.md).

### Outside v0.5

| Dataset or panel | Status | Reason |
|---|---|---|
| COCOMO81 | Excluded | Rights and source-version questions remain open. |
| DES-S2 | Excluded | The `PointsAjust` source discrepancy remains unresolved. |
| Kitchenham | On hold | Reuse-term and chronology questions remain unresolved. |
| ISBSG | Deferred | Access and terms have not been established. |

## Methods

EstiCalibre evaluates point predictions and prediction intervals while preserving a reproducible record of each run.

### Evaluation design

- Repeated **60/20/20 holdouts** for model fitting, interval calibration, and held-out evaluation, using seeds `1001`-`1010`.
- Median, linear, Ridge, Random Forest, and Gradient Boosting point models.
- Raw-effort and prespecified `log1p` target variants are scored in native effort units.
- Split-conformal and quantile-based prediction intervals at nominal **80%** and **90%** coverage.
- Train-only preprocessing and tuning.

### Evaluation metrics

| Point predictions | Prediction intervals |
|---|---|
| MAE | Empirical coverage (PICP) |
| RMSE | Mean interval width (MPIW) |
| Median absolute error | Normalized mean interval width (NMIW) |
| R-squared | Interval score |

### Reproducibility

Each run records manifests, split membership, row IDs, data/configuration hashes, and package versions. Historical standard-run manifests do not contain Git revisions; this limitation is documented and must not be backfilled. Future runs should capture the full commit and working-tree state, CV details, and per-fit warnings.

### Analysis pipeline

```mermaid
flowchart LR
    A[Local source data] --> B[Validate schema and hashes]
    B --> C[Approved panel config]
    C --> D[Fit and tune<br/>60%]
    C --> E[Calibrate intervals<br/>20%]
    C --> F[Held-out evaluation<br/>20%]
    D --> G[Predictions and intervals]
    E --> G
    F --> G
    G --> H[Metrics and run artifacts]
```

The frozen specification is [EstiCalibre Analysis Protocol v0.5](EstiCalibre_Analysis_Protocol_v0.5_FROZEN.md). Its approval and scope decisions are summarized in the [decision log](EstiCalibre_Protocol_v0.5_Decision_Log.md).

## Current status and results

<details open>
<summary><strong>Execution status: standard batch, Section 11, and primary paired analysis complete</strong></summary>

A post-run audit checked run artifacts, source/configuration hashes, row filters, finite metrics and predictions, and interval bounds. The CHN-R1 fit-fraction experiment followed the frozen Section 11 design with ten outer seeds and ten subsamples at each reduced fraction; its results are descriptive. The 75 primary-panel MAE contrasts use one global Holm adjustment; since the family was fixed after test outputs were inspected, the results are post hoc and familywise-adjusted. Extreme but finite `log1p` Linear/Ridge extrapolations occur in both standard and reduced-fit runs and are retained without upper clipping. See the [execution review](docs/execution_review_v0.5.md), [post-run audit](docs/post_run_audit_v0.5.md), [China training-availability report](docs/results/china_training_availability_v0.5.md), and [paired-inference report](docs/results/primary_paired_inference_v0.5.md).

</details>

### Statistical interpretation

The 75-test primary-panel family was fixed after the standard held-out results had been inspected. Results are **post hoc, familywise-adjusted inference**, not prospective preregistration or untouched confirmatory evidence. One global Holm adjustment retained 32 of 75 hypotheses at `alpha=0.05`; see the [paired-inference report](docs/results/primary_paired_inference_v0.5.md) and full [results table](docs/results/paired_primary_75_results_v0.5.csv). Secondary-panel and training-size comparisons remain descriptive.

> [!NOTE]
> Run outputs are excluded from Git. Keep the generated `outputs/experiments/` folders with the analysis workspace when reproducing or reviewing the saved results.

## Quick start

### 1. Install

From the repository root, create an environment and install the package:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

**Requirement:** Python 3.11 or newer. The package entry points are `esticalibre-run` and `esticalibre-readiness`.

### 2. Acquire permitted source data locally

**Raw benchmark datasets are excluded from the current tree after the distribution-cleanup change and must not be committed in new changes.** Important: earlier public commits still contain the five previously tracked snapshots unless and until a separately approved Git-history rewrite is completed. A normal clone that includes history may therefore still contain those older blobs. Review [`DATA_DISTRIBUTION.md`](DATA_DISTRIBUTION.md) before cloning for redistribution, creating a source archive, or acquiring data. Use only exact approved source variants and retain the listed checksums and attribution.

The v0.5 local paths expected by the readiness configuration are:

```text
data/raw/china.arff
data/raw/nasa93.arff
data/raw/desharnais.csv
```

China and NASA93 have exact Zenodo source records and variant-specific rights notes in the source register. For Desharnais, the v0.5 CSV mirror does not carry an independently identified licence; the documented analysis/derived-results basis is the content-equivalent DASE source, with an upstream-rights caveat. Do not assume that a publicly accessible mirror is licensed. Obtain a copy on a basis that permits your intended use, and document any conversion from the canonical DASE ARFF before using the CSV path. If you cannot establish a permitted basis for the exact copy, do not use or redistribute that mirror.

**COCOMO81 and Kitchenham are not v0.5 inputs.** COCOMO81 is excluded and its exact rights scope remains unresolved; Kitchenham is on hold and its reuse terms remain unverified. ISBSG is deferred. If historical local copies already exist, the distribution script preserves them on disk while removing them from Git tracking. Keep them ignored and out of active v0.5 configurations; preferably store archival copies outside `data/raw/` so there is no ambiguity about executable inputs.

The `data/raw/` directory is intentionally ignored by Git. The readiness command checks the local files against the expected hashes in the source register; a matching hash establishes file identity, not a licence.

### 3. Check readiness

```powershell
esticalibre-readiness `
  --out outputs/dataset_audit/readiness_report.json `
  --roles-out outputs/dataset_audit/feature_roles.csv
```

### 4. Run the approved panels

The default command discovers all 11 configurations under `configs/approved_panels/`. `--explain` enables held-out permutation importance for tree models.

**Run all approved panels:**

```powershell
esticalibre-run --explain
```

**Run one approved panel:**

```powershell
esticalibre-run `
  --dataset-config configs/approved_panels/chn-r1.yaml `
  --explain
```

> [!WARNING]
> The full batch is computationally intensive. Each run creates a timestamped directory under `outputs/experiments/`, including metrics, predictions, intervals, fit details, diagnostics, and a manifest. Do not compare partial outputs as though they were a completed batch.

## Data and provenance

[`source_register.csv`](source_register.csv) records exact source URLs, selected variants, retrieval details, SHA-256 checksums, and rights notes. The more detailed [`dataset rights and reuse review`](docs/data_dictionaries/licensing_review.md) distinguishes analysis clearance, derived-results publication, and redistribution. These are not interchangeable permissions.

The intended current-tree distribution contains source code, configurations, documentation, metadata, checksums, and non-raw research summaries, but no raw benchmark datasets. Earlier public Git commits still contain the five previously tracked raw snapshots until any separately approved history cleanup is completed; see [`DATA_DISTRIBUTION.md`](DATA_DISTRIBUTION.md). The repository does not grant rights to any dataset; users must check the terms for the exact copy and intended activity before acquisition, use, or redistribution.

## Tests

```powershell
python -m pip install -e ".[dev,figures]"
python -m pytest
```

The tests use synthetic data only, so they run without any raw dataset. GitHub Actions runs them on every push.

## Code licensing

EstiCalibre's code is licensed under the [MIT License](LICENSE), copyright © 2026 Rejuan Ahmed Ruhan. This licence applies to the project code; it does not grant rights to any dataset. Review each dataset's exact source terms separately before acquiring, using, or redistributing its data.

## Repository map

```text
configs/approved_panels/   Frozen YAML configuration for the 11 approved Study 1 panels
configs/datasets/          Study 1 dataset schemas and candidate feature definitions
configs/study2..4/         Locked study configurations, including dated amendments
data/raw/                  Local source data only; ignored by Git; not distributed
data/processed/            Local derived data; excluded from Git
docs/                      Study 1 protocol, execution review, provenance, and decisions
docs/research/             Studies 2-4 gate records and aggregate results; Paper B draft
docs/archives/             Superseded drafts, planning documents, and point-in-time reviews
outputs/experiments/       Generated run artifacts; excluded from Git
outputs/dataset_audit/     Study 1 dataset audit and readiness reports
scripts/                   Study 1 paired inference; Studies 3-4 fetch, audit and timing scripts
src/effort_estimation/     Study 1 pipeline; study2/, study3/, study4/ subpackages
tests/                     Synthetic-data tests for every study
```

### Additional project records

- [Implementation plan](implementation_plan.md)
- [Implementation status](implementation_status.md)
- [Dataset manifest](dataset_manifest.csv)
- [Temporal provenance register](EstiCalibre_Complete_Field_Level_Temporal_Provenance_Register_v1.1.csv)
- [Feature risk register](feature_risk_register.csv)
- [Data distribution policy](DATA_DISTRIBUTION.md)

## Research safeguards

1. Describe all v0.5 results as **retrospective**; do not call them project-start or strict ex-ante predictions.
2. Preserve local source files unchanged. Keep only the three approved v0.5 input variants in the ignored `data/raw/` paths used by the approved configurations. If historical COCOMO81 or Kitchenham copies already exist, keep them ignored and outside active configurations; preferably move archival copies outside `data/raw/` after confirming a backup. The untracking script does not delete local copies. Normalize documented Desharnais `-1` experience sentinels only in derived analysis copies; DES-S1-CC and DES-S1-IMP are distinct approved handling panels.
3. Keep data splits, feature sets, and model preprocessing fixed to the frozen protocol. Any design change requires a versioned amendment.
4. Treat permutation importance as a model association, not a causal explanation. Correlated predictors can share or obscure importance.
5. Conformal coverage is marginal under exchangeability; it is not a guarantee of conditional coverage for every project or of future performance under distribution shift.
6. Never commit raw benchmark data, credentials, restricted artifacts, or unlicensed copies to this repository.

---

<div align="center">

**EstiCalibre | Protocol v0.5 | Retrospective benchmark study**

</div>
