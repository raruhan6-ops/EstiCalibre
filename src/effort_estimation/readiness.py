"""Read-only gate report for dataset and protocol readiness."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

import pandas as pd
import yaml

from .data import load_dataset, validate_dataset
from .experiments import sha256_file
from .roles import feature_role_register


def build_readiness_report(
    dataset_configs: Sequence[str | Path],
    *,
    source_register: str | Path = "source_register.csv",
    protocol_file: str | Path = "docs/analysis_protocol.md",
) -> dict[str, Any]:
    """Check config/schema/provenance and list blockers without changing files."""
    register_path = Path(source_register)
    registry = pd.read_csv(register_path) if register_path.is_file() else pd.DataFrame()
    protocol_path = Path(protocol_file)
    protocol_text = protocol_path.read_text(encoding="utf-8") if protocol_path.is_file() else ""
    unchecked = [line.strip() for line in protocol_text.splitlines() if line.strip().startswith("- [ ]")]
    protocol_complete = bool(protocol_text) and not unchecked

    datasets = []
    for config_file in dataset_configs:
        config_path = Path(config_file)
        blockers: list[str] = []
        warnings: list[str] = []
        entry: dict[str, Any] = {"config_file": str(config_path)}
        if not config_path.is_file():
            datasets.append({**entry, "ready": False, "blockers": ["dataset config file is missing"], "warnings": []})
            continue
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            datasets.append({**entry, "ready": False, "blockers": ["dataset config is not a YAML mapping"], "warnings": []})
            continue

        dataset = str(config.get("dataset", ""))
        entry.update({
            "dataset": dataset,
            "target": config.get("target"),
            "unit": config.get("unit"),
            "primary_features_approved": bool(config.get("primary_features_approved", False)),
            "feature_set_status": config.get("feature_set_status", "unspecified"),
            "provenance_register": config.get("provenance_register"),
            "feature_timing_status": config.get("feature_timing_status", "unspecified"),
        })
        if not entry["primary_features_approved"]:
            blockers.append("primary feature roles/timing are not approved")
        if config.get("feature_set_status") != "approved":
            blockers.append("configured predictors are an unapproved candidate set, not a strict-primary feature set")
        if config.get("status", "draft") != "approved":
            warnings.append("dataset config is still marked draft")

        data_path = Path(config.get("file", ""))
        entry["data_file"] = str(data_path)
        if not data_path.is_file():
            blockers.append("configured dataset file is missing")
        else:
            try:
                frame, _ = load_dataset(data_path)
                entry["feature_roles"] = feature_role_register(config, list(frame.columns))
                unclassified = [item["column"] for item in entry["feature_roles"] if item["role"] == "unclassified"]
                if unclassified:
                    blockers.append(f"columns have no assigned feature role: {unclassified}")
                target = str(config.get("target", ""))
                if target not in frame:
                    blockers.append(f"configured target {target!r} is absent from data")
                else:
                    validation = validate_dataset(frame, target=target, expected_rows=config.get("rows_expected"))
                    entry["rows"] = validation["rows"]
                    entry["columns"] = validation["columns"]
                    entry["target_valid"] = not bool(validation["invalid_target_rows"])
                    if validation["invalid_target_rows"]:
                        blockers.append("target has missing, nonnumeric, nonfinite, or nonpositive values")
                    if not validation["row_count_matches"]:
                        blockers.append("dataset row count differs from expected_rows")
                features = list(config.get("primary_features", []))
                missing_features = [feature for feature in features if feature not in frame]
                if missing_features:
                    blockers.append(f"configured predictors absent from data: {missing_features}")
                if config.get("target") in features:
                    blockers.append("target is included in primary_features")
                overlap = set(config.get("excluded", {})).intersection(features)
                if overlap:
                    blockers.append(f"excluded fields are also primary predictors: {sorted(overlap)}")
            except Exception as exc:
                blockers.append(f"dataset could not be inspected: {exc}")

        matches = pd.DataFrame()
        if not registry.empty and "dataset" in registry:
            matches = registry.loc[registry["dataset"].astype(str).str.casefold() == dataset.casefold()]
        if matches.empty:
            blockers.append("dataset has no source-register entry")
        else:
            source_row = matches.iloc[0].where(pd.notna(matches.iloc[0]), None).to_dict()
            entry["source_register"] = source_row
            if data_path.is_file():
                actual_hash = sha256_file(data_path)
                entry["actual_sha256"] = actual_hash
                registered_hash = source_row.get("sha256")
                if not registered_hash:
                    blockers.append("source-register SHA-256 is missing")
                elif str(registered_hash).casefold() != actual_hash.casefold():
                    blockers.append("source-register SHA-256 does not match local file")
            if not source_row.get("license") or str(source_row["license"]).casefold() in {"unverified", "unknown", ""}:
                warnings.append("source license/redistribution terms are unverified")

        entry["ready"] = not blockers
        entry["blockers"] = blockers
        entry["warnings"] = warnings
        datasets.append(entry)

    global_blockers = []
    if not protocol_complete:
        global_blockers.append("analysis protocol freeze checklist is incomplete")
    if any(not item.get("ready", False) for item in datasets):
        global_blockers.append("one or more dataset configurations are not ready")
    return {
        "protocol_file": str(protocol_path),
        "protocol_freeze_checklist_complete": protocol_complete,
        "unchecked_protocol_items": unchecked,
        "datasets": datasets,
        "ready_for_confirmatory_runs": not global_blockers,
        "global_blockers": global_blockers,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Report readiness blockers for confirmatory modeling")
    parser.add_argument("--configs", nargs="+", default=None)
    parser.add_argument("--source-register", default="source_register.csv")
    parser.add_argument("--protocol", default="docs/analysis_protocol.md")
    parser.add_argument("--out", default=None, help="Optional JSON output path")
    parser.add_argument("--roles-out", default=None, help="Optional per-column feature-role CSV path")
    args = parser.parse_args(argv)
    configs = args.configs or [str(path) for path in sorted(Path("configs/datasets").glob("*.yaml"))]
    report = build_readiness_report(configs, source_register=args.source_register, protocol_file=args.protocol)
    serialized = json.dumps(report, indent=2, sort_keys=True, default=str)
    if args.out:
        destination = Path(args.out)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(serialized, encoding="utf-8")
    if args.roles_out:
        role_rows = [
            role
            for dataset in report["datasets"]
            for role in dataset.get("feature_roles", [])
        ]
        roles_destination = Path(args.roles_out)
        roles_destination.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(role_rows).to_csv(roles_destination, index=False)
    print(serialized)
    return 0 if report["ready_for_confirmatory_runs"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
