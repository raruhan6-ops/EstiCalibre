<div align="center">

# EstiCalibre

### Uncertainty-aware software effort estimation

An auditable research pipeline for retrospective effort prediction, prediction intervals, and feature-level analysis.

<br>

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white)
![Protocol v0.5](https://img.shields.io/badge/protocol-v0.5%20frozen-4051b5)
![Approved panels](https://img.shields.io/badge/approved%20panels-11-238636)

</div>

> [!IMPORTANT]
> **The standard 11-panel v0.5 model batch, the CHN-R1 Section 11 training-data availability experiment, and the 75-comparison primary-panel analysis are complete.** Training-size results remain descriptive. The paired inference was fixed after test outputs were inspected, so it is reported only as **post hoc, familywise-adjusted inference**—not prospective preregistration or untouched confirmatory evidence. This is a retrospective benchmark study: every included predictor is a stored historical attribute. **No strict ex-ante predictors are approved**, so results must not be presented as estimates made at project start.

---

## Contents

- [Study scope](#study-scope)
- [Methods](#methods)
- [Current status and results](#current-status-and-results)
- [Quick start](#quick-start)
- [Data and provenance](#data-and-provenance)
- [Code licensing](#code-licensing)
- [Repository map](#repository-map)
- [Research safeguards](#research-safeguards)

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

## Code licensing

EstiCalibre's code is licensed under the [MIT License](LICENSE), copyright © 2026 Rejuan Ahmed Ruhan. This licence applies to the project code; it does not grant rights to any dataset. Review each dataset's exact source terms separately before acquiring, using, or redistributing its data.

## Repository map

```text
configs/approved_panels/   Frozen YAML configuration for the 11 approved panels
configs/datasets/          Dataset schemas and candidate feature definitions
data/raw/                  Local source data only; ignored by Git; not distributed
data/processed/            Local derived data; excluded from Git
docs/                      Protocol, execution review, provenance, and decisions
outputs/experiments/       Generated run artifacts; excluded from Git
outputs/dataset_audit/     Dataset audit and readiness reports
src/effort_estimation/     Data, models, intervals, inference, diagnostics, and CLI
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
