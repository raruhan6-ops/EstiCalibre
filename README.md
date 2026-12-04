# Uncertainty Aware Software Effort Estimation

Research project to compare effort prediction and prediction intervals on the China, NASA93, COCOMO81, Desharnais, and Kitchenham datasets. Analyze each dataset separately and in its documented effort unit. Keep retrospective benchmarks, chronology studies, and strict ex-ante estimation as separate prediction scenarios; strict ex-ante claims require evidence that each predictor was available at the estimate time.

## Project status

The repository contains a gated research pipeline and five audited candidate datasets under `data/raw/`; see `source_register.csv` and `outputs/dataset_audit/`. No model has been fit. China and NASA93 Zenodo records list CC BY 4.0; reuse terms for the COCOMO81, Desharnais, and Kitchenham mirror files remain unresolved. See `docs/data_dictionaries/licensing_review.md`. The current consolidated temporal ledger is `EstiCalibre_Complete_Field_Level_Temporal_Provenance_Register_v1.1.csv` (85 field records: 75 four-core-dataset timing decisions plus 10 Kitchenham records, still on hold). The previous 84-record ledger is preserved unchanged. The older formatted DOCX register covers only the original four datasets and is archived as a superseded snapshot. The current strict ex-ante primary predictor set is empty. YAML `primary_features` are unapproved candidate sets retained only for explicitly exploratory runs; confirmatory modeling remains gated until field timing and feature roles are approved.

## Structure

```text
data/raw/                 Original downloads, unchanged
data/processed/           Derived analysis tables
notebooks/                Inspection and analysis notebooks
src/effort_estimation/    Reusable research pipeline
app/                      Optional Streamlit demonstration
outputs/dataset_audit/    Generated audit reports
outputs/experiments/      Configurations, predictions, and metrics
outputs/figures/          Manuscript figures
audit_effort_datasets.py  Initial raw-data audit
implementation_plan.md   Staged implementation and acceptance plan
implementation_status.md Ongoing phase tracker and decisions
source_register.csv      Download provenance and checksums
configs/datasets/        Draft dataset-specific feature configurations
docs/data_dictionaries/  Draft field definitions and decisions
src/effort_estimation/    Reusable data, model, interval, diagnostic, inference, and report utilities
```

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
```

The batch runner is gated on dataset feature approval. Once the dataset configs have been reviewed, run a selected dataset with:

```powershell
esticalibre-run --dataset-config configs/datasets/china.yaml
```

An explicit `--allow-unapproved-features` option marks a run exploratory in its outputs; it does not make the feature set suitable for confirmatory claims. Add `--explain` to compute held-out permutation importance for Random Forest and Gradient Boosting fits.

Check outstanding confirmatory-run gates with:

```powershell
esticalibre-readiness --out outputs/dataset_audit/readiness_report.json --roles-out outputs/dataset_audit/feature_roles.csv
```

The draft China data-availability design is selected with:

```powershell
esticalibre-run --dataset-config configs/datasets/china.yaml --experiment-config configs/experiments/china_training_availability.yaml
```

This config is still marked `draft`, so the runner blocks it for confirmatory use until the protocol and feature timing are approved.

Place original source files under `data/raw/`. Accepted names include `china`, `nasa93`, `cocomo81` (or `cocomo-81`, `COCOMO-81`, `coc81`), and `desharnais`, with `.csv` or `.arff` extensions.

Run the initial audit:

```powershell
python audit_effort_datasets.py --data-dir data/raw --out-dir outputs/dataset_audit
```

The output includes dataset overview, column profiles, a preliminary risk review, and a JSON run report. The raw files remain unchanged. Risks are prompts for human review, not automatic feature-selection decisions.

## Dataset sources

- China: [Zenodo 268446](https://zenodo.org/records/268446)
- NASA93: [tera-PROMISE](https://openscience.us/repo/effort/cocomo/nasa93.html), [Zenodo 268419](https://zenodo.org/records/268419)
- COCOMO81: [tera-PROMISE](https://openscience.us/repo/effort/cocomo/coc81.html), [Zenodo 268424](https://zenodo.org/records/268424)
- Desharnais: [CSV mirror](https://github.com/Derek-Jones/Software-estimation-datasets/blob/main/Desharnais.csv); verify provenance and cite the original dataset description in research outputs.

Record the actual source URL, access date, version, license, local filename, and SHA-256 for every file used. Current checksums and candidate source choices are recorded in `source_register.csv`; per-dataset rights evidence and unresolved terms are tracked in `docs/data_dictionaries/licensing_review.md`.

## Initial feature cautions

- China: keep all six functional-size fields (`AFP`, `Input`, `Output`, `Enquiry`, `File`, `Interface`) and `Added`/`Changed`/`Deleted` as sensitivity-only because row-level timing is unknown; keep `Resource` and `Duration` unresolved; exclude identifiers, effort-derived fields, `N_effort`, and constant `Dev.Type`.
- NASA93: keep COCOMO ratings and project descriptors unresolved; treat `equivphyskloc` as sensitivity-only and `year` as completion-year chronology; exclude identifiers.
- COCOMO81: keep `dev_mode` and effort multipliers unresolved; use `loc` only as a sensitivity pending its measured-versus-estimated status. Project 32 source correction also remains provisional.
- Desharnais: keep `TeamExp`, `ManagerExp`, and `Language` unresolved; function-point fields sensitivity-only; `YearEnd` completion-year chronology; exclude actual `Length`, `Project`, and mirror-added `id` from ex-ante predictors. Recode documented `-1` experience values as missing.

See [analysis_protocol.md](docs/analysis_protocol.md), [feature_timing_review_v1.1.md](docs/data_dictionaries/feature_timing_review_v1.1.md), [licensing_review.md](docs/data_dictionaries/licensing_review.md), [dataset_manifest.csv](dataset_manifest.csv), and [feature_risk_register.csv](feature_risk_register.csv) for the current protocol, timing decisions, source rights, and feature risks. The complete requirements document remains the authoritative build checklist.
