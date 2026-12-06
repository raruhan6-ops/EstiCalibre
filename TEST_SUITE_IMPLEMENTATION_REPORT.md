# EstiCalibre Test Suite and Provenance Implementation Report

**Report date:** 2026-12-06  
**Repository:** `C:\Users\Ruhan\Desktop\EstiCalibre`  
**Branch:** `maintenance/add-pytest-suite`  
**Latest committed revision:** `1c00a77` — `Add synthetic pytest suite and CI workflow`

## Executive summary

The repository now has a synthetic-data `pytest` suite, a GitHub Actions workflow, and additional local changes that record model tuning and warnings as run artifacts. The complete suite passes in an isolated Python 3.13 environment: **39 passed**. Current whole-package coverage is **50%**. `git diff --check` also passes.

The original test-suite commit is pushed to the maintenance branch. Subsequent changes—including CV results, structured warnings for main and quantile estimators, and additional tests—remain uncommitted and unpushed. The initial GitHub Actions run on the pushed commit failed, and its job log could not be retrieved through `gh`. No Actions run has verified the later changes.

## Scope and research safeguards

The work is software maintenance using temporary, invented data. The tests do not read benchmark files or make network calls. No frozen v0.5 protocol, historical research output, approved panel, or real raw benchmark dataset has been changed as part of the committed test suite or provenance work.

The local working diff includes an ARFF row-width validation change in `src/effort_estimation/data.py`. **Decision: include it in this maintenance update.** The implementation guide explicitly calls for malformed ARFF and schema-mismatch tests, and SciPy can silently accept extra dense row values. The change validates field count while respecting quoted commas and has targeted synthetic tests. It is relevant to the accepted test-suite scope and does not change research protocol or benchmark content. It remains uncommitted with the rest of the current working diff.

## Implemented test suite

The committed suite and workflow were added in commit `1c00a77`:

- `tests/unit/test_data.py`: CSV/ARFF loading, malformed inputs, missing-value normalization, and row filtering.
- `tests/unit/test_splits.py`: partition disjointness, reproducibility, invalid fractions/row counts, and conformal rank.
- `tests/unit/test_preprocessing.py`: training-only numeric imputation and categorical imputation/unknown-category behavior.
- `tests/unit/test_intervals_metrics.py`: conformal intervals, invalid coverage, interval validation, and point/interval metrics.
- `tests/unit/test_inference.py`: paired MAE comparison and synthetic input to EstiCalibre's production paired validation/aggregation code.
- `tests/integration/test_runner.py`: temporary 60-row synthetic dataset, exploratory runner invocation, output artifacts, manifest and hashes, split membership, predictions, and interval checks.
- `tests/conftest.py`: shared synthetic fixture.
- `pyproject.toml`: `pytest` and `pytest-cov` development extras and pytest configuration.
- `.github/workflows/tests.yml`: Python 3.11 workflow for pushes and pull requests; it installs the project and runs pytest without downloading benchmark data.

The later uncommitted test edits extend this suite with ARFF schema-width cases, additional non-finite interval checks, paired-prediction validation, and CV/warning artifact assertions.

## CV provenance and warning records in the current working diff

Changes in `src/effort_estimation/runner.py` and `src/effort_estimation/reporting.py` add these run outputs:

- **`cv_results.csv`** records candidate-level tuning results. Rows include dataset, outer seed, model, target transform, candidate index and parameters, fold count, scoring method, candidate count, best score, selected parameters, and mean and standard deviation of candidate test scores. Untuned models receive a row marked `not applicable` with zero candidates and empty score fields.
- **`fit_details.json`** now records per-run CV metadata, including whether tuning was applicable, fold count, scoring, candidate count, best score, and selected parameters.
- **`warning_records.json`** records warning category, message, stage, model, seed, and target transform. Quantile estimator records also include the quantile value. Main estimator and quantile fitting warnings use stage `fit`; prediction warnings use `predict`; artifact writer warnings use `artifact_write`.
- **`artifact_index.json`** includes the new CV and warning artifact filenames.

`tests/integration/test_runner.py` includes synthetic checks for the CV columns, untuned-model metadata, artifact index entries, and warning attribution for both main estimators and quantile interval estimators.

## Verification

Latest verification was run from the repository root using an isolated Python 3.13 virtual environment created outside the repository at `C:\Users\Ruhan\AppData\Local\Temp\esticalibre-tests-venv`. The environment has project dependencies, pytest, and pytest-cov installed. Editable installation encountered a Windows access-denied error while updating `src/esticalibre.egg-info`, so the run used `PYTHONPATH=src` to import the working tree without modifying package metadata:

```text
python -m pytest --cov=effort_estimation --cov-report=term-missing -q
39 passed in 14.03s
Total package coverage: 50%
```

Whitespace validation:

```text
git diff --check
passed
```

Coverage increased from the earlier 48% baseline to **50%** after the latest additions. Module coverage is: data 71%, splits 95%, intervals 92%, metrics 91%, preprocessing 88%, runner 59%, and inference 35%. Overall coverage includes application modules outside this test suite's initial scope, which account for most uncovered lines.

The shared Python 3.11 environment was not modified. A first in-repository virtual environment attempt encountered a locked file. The successful isolated environment is external to the repository; only editable package registration failed due the Windows egg-info access issue, so tests used the explicit source import path.

## CI and Git status

The pushed commit's GitHub Actions run is recorded as failed:

- Workflow: **EstiCalibre Tests**
- Run: [GitHub Actions run 47545001437](https://github.com/raruhan6-ops/EstiCalibre/actions/runs/47545001437)
- Commit tested: `1c00a772b7b2df150ec1e2728110786d0cc0487d`
- Status: **failure**

The job log could not be retrieved through the configured `gh` client (`log not found`). The cause remains unknown, and the current uncommitted provenance changes have not been run in GitHub Actions.

At report preparation, the branch was `maintenance/add-pytest-suite`, tracking `origin/maintenance/add-pytest-suite`. The existing tracked working changes were:

```text
 M src/effort_estimation/data.py
 M src/effort_estimation/reporting.py
 M src/effort_estimation/runner.py
 M tests/integration/test_runner.py
 M tests/unit/test_data.py
 M tests/unit/test_inference.py
 M tests/unit/test_intervals_metrics.py
```

These changes were not committed or pushed in this work. The ARFF validation is considered in scope for this update because it closes the malformed ARFF/schema validation acceptance item. The original commit remains at `1c00a77`, and no commit, push, merge, or history rewrite was performed for the new local changes.

## Remaining work

1. Inspect the complete final diff and determine which pre-existing workspace edits should be included in a follow-up commit.
2. If desired, resolve the Windows editable-install egg-info access issue and rerun through `pip install -e .`; the isolated source-tree test run already passes.
3. Diagnose the failed GitHub Actions run using the GitHub UI or another method that exposes its logs.
4. Commit and push the reviewed provenance/test updates to the maintenance branch, then verify the resulting Actions run.
5. Recalculate the coverage report after the final changes.

## Conclusion

The isolated local suite passes all 39 tests at 50% overall package coverage. The runner now includes synthetic coverage for CV provenance and warning attribution through quantile model fits and predictions. The ARFF validator belongs in this maintenance update because it directly supports the guide's malformed-input requirement. The maintenance branch contains the initial test-suite commit, while the latest changes remain only in the working tree. The work is not yet CI-verified or fully finalized on the remote branch.
