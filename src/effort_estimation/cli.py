"""Command-line entry point for gated batch experiments."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import yaml

from .models import MODEL_NAMES
from .readiness import build_readiness_report
from .runner import run_dataset


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run configured effort-estimation experiments")
    parser.add_argument(
        "--dataset-config",
        action="append",
        dest="configs",
        help="Approved panel YAML config; repeat for multiple panels (default: configs/approved_panels/*.yaml)",
    )
    parser.add_argument("--output-dir", default="outputs/experiments")
    parser.add_argument("--experiment-config", help="Optional experiment YAML, e.g. China fit-fraction design")
    parser.add_argument("--seeds", type=int, nargs="+", default=None)
    parser.add_argument("--models", nargs="+", choices=MODEL_NAMES, default=list(MODEL_NAMES))
    parser.add_argument("--no-log-target", action="store_true")
    parser.add_argument("--explain", action="store_true", help="Compute held-out permutation importance for tree models")
    parser.add_argument("--allow-unapproved-features", action="store_true")
    args = parser.parse_args(argv)

    paths = [Path(path) for path in args.configs] if args.configs else sorted(Path("configs/approved_panels").glob("*.yaml"))
    if not paths:
        parser.error("No dataset configs found")

    configurations = []
    for path in paths:
        if not path.is_file():
            parser.error(f"Dataset config not found: {path}")
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            parser.error(f"Dataset config must be a YAML mapping: {path}")
        configurations.append((path, config))
    if not args.allow_unapproved_features:
        readiness = build_readiness_report([path for path, _ in configurations])
        unapproved_protocol = False
        if args.experiment_config:
            experiment_path = Path(args.experiment_config)
            if not experiment_path.is_file():
                parser.error(f"Experiment config not found: {experiment_path}")
            experiment_spec = yaml.safe_load(experiment_path.read_text(encoding="utf-8"))
            unapproved_protocol = not isinstance(experiment_spec, dict) or experiment_spec.get("status") != "approved"
        if not readiness["ready_for_confirmatory_runs"] or unapproved_protocol:
            blockers = list(readiness["global_blockers"])
            if unapproved_protocol:
                blockers.append("experiment config is not approved")
            parser.error("Confirmatory batch blocked: " + "; ".join(blockers))

    try:
        for path, _ in configurations:
            run_dir = run_dataset(
                path,
                output_dir=args.output_dir,
                seeds=args.seeds,
                models=args.models,
                include_log_target=not args.no_log_target,
                allow_unapproved_features=args.allow_unapproved_features,
                explain=args.explain,
                experiment_config=args.experiment_config,
            )
            print(run_dir)
    except Exception as exc:
        print(f"Experiment batch failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
