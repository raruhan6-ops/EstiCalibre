import hashlib
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

from effort_estimation.inference import paired_mae_comparison


SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "scripts"
    / "analysis"
    / "paired_primary_inference_v0_5.py"
)
SPEC = importlib.util.spec_from_file_location("paired_primary_inference", SCRIPT)
PAIRING = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PAIRING)


def write_synthetic_pairing_run(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    source = tmp_path / "source.csv"
    source.write_text("project_id,effort\np1,10\np2,20\n", encoding="utf8")
    config = tmp_path / "panel.yaml"
    config.write_text("synthetic: true\n", encoding="utf8")
    manifest = {
        "panel_id": "CHN-R1",
        "protocol_version": "0.5",
        "random_seeds": list(PAIRING.SEEDS),
        "analysis_rows": 2,
        "run_id": "synthetic",
        "source_file": str(source),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "config_file": str(config),
        "config_sha256": hashlib.sha256(config.read_bytes()).hexdigest(),
    }
    (run / "run_manifest.json").write_text(json.dumps(manifest), encoding="utf8")

    predictions = []
    splits = []
    for seed in PAIRING.SEEDS:
        for row_id, actual in [("p1", 10.0), ("p2", 20.0)]:
            splits.append({"outer_seed": seed, "partition": "test", "row_id": row_id})
            for model in PAIRING.MODELS:
                for transform in PAIRING.TRANSFORMS:
                    predictions.append(
                        {
                            "outer_seed": seed,
                            "model": model,
                            "target_transform": transform,
                            "row_id": row_id,
                            "actual": actual,
                            "prediction": actual + 1,
                        }
                    )
    pd.DataFrame(splits).to_csv(run / "split_indices.csv", index=False)
    pd.DataFrame(predictions).to_csv(run / "predictions.csv", index=False)
    return run


def test_paired_mae_comparison():
    result = paired_mae_comparison(
        [10, 20, 30, 40],
        [11, 22, 31, 44],
        [12, 19, 32, 41],
        bootstrap_repetitions=200,
        random_state=42,
    )

    assert result["projects"] == 4
    assert result["bootstrap_repetitions"] == 200
    assert result["mean_difference"] == 0.5


def test_pairing_uses_real_validation_and_aggregation_code(tmp_path):
    run = write_synthetic_pairing_run(tmp_path)

    losses, _ = PAIRING.validate_and_aggregate(run, "CHN-R1")

    assert len(losses) == 2
    assert set(losses.index) == {"p1", "p2"}

    predictions = pd.read_csv(run / "predictions.csv")
    predictions.loc[1, "row_id"] = predictions.loc[0, "row_id"]
    predictions.loc[1, "model"] = predictions.loc[0, "model"]
    predictions.loc[1, "target_transform"] = predictions.loc[0, "target_transform"]
    predictions.to_csv(run / "predictions.csv", index=False)

    with pytest.raises(ValueError, match="Duplicate prediction keys"):
        PAIRING.validate_and_aggregate(run, "CHN-R1")


def test_pairing_rejects_incomplete_prediction_sets(tmp_path):
    run = write_synthetic_pairing_run(tmp_path)
    predictions = pd.read_csv(run / "predictions.csv")
    predictions = predictions.drop(index=0)
    predictions.to_csv(run / "predictions.csv", index=False)

    with pytest.raises(ValueError, match="Missing/extra paired predictions"):
        PAIRING.validate_and_aggregate(run, "CHN-R1")
