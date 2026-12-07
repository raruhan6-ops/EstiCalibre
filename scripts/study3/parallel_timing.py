"""Gate 4 timing for origin-level parallelism and seed-free reuse (synthetic data only).

Runs the same batch of synthetic origins with ``runner._run_jobs`` at several worker
counts and reports wall time, and times one seed-diagnostic origin with and without
seed-free reuse. Each worker's native thread pools are capped at cores // workers.
No CESAW data are read.

Usage: python scripts/study3/parallel_timing.py [--n-fit 12000] [--origins 4] [--workers 1 2 4]
"""
from __future__ import annotations

import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
import time

from joblib import parallel_config
import pandas as pd
import yaml

from effort_estimation.study2.design import Origin
from effort_estimation.study3.runner import Spec, _origin_outputs, _run_jobs
from runtime_projection import synthetic_rows


def make_jobs(config: dict, n_fit: int, n_origins: int, n_cal: int = 1500, n_test: int = 2500) -> list[tuple]:
    spec = Spec("primary", tuple(config["variables"]["primary_categorical"]), seed=1)
    jobs = []
    for k in range(n_origins):
        rows = synthetic_rows(n_fit + n_cal + n_test, seed=k)
        ids = rows.index.to_numpy()
        origin = Origin(k, pd.Timestamp("2015-01-01"), ids[:n_fit], ids[n_fit:n_fit + n_cal], ids[n_fit + n_cal:])
        jobs.append((rows, origin, config, spec, {"analysis": "primary"}))
    return jobs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="configs/study3/cesaw_v1.yaml")
    ap.add_argument("--n-fit", type=int, default=12000)
    ap.add_argument("--origins", type=int, default=4)
    ap.add_argument("--workers", type=int, nargs="+", default=[1, 2, 4])
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    cores = os.cpu_count() or 1
    jobs = make_jobs(config, args.n_fit, args.origins)
    result: dict = {"n_fit": args.n_fit, "origins": args.origins, "cores": cores, "wall_seconds": {}}

    reference = None
    for workers in args.workers:
        started = time.perf_counter()
        if workers == 1:
            outputs = _run_jobs(jobs, 1)
        else:
            with parallel_config(backend="loky", inner_max_num_threads=max(1, cores // workers)):
                outputs = _run_jobs(jobs, workers)
        wall = time.perf_counter() - started
        result["wall_seconds"][workers] = round(wall, 1)
        tests = [out["point"]["C"]["test"] for out in outputs]
        if reference is None:
            reference = tests
        result.setdefault("identical_to_serial", {})[workers] = all((a == b).all() for a, b in zip(reference, tests))
        print(f"workers={workers}: {wall:8.1f} s", flush=True)

    rows, origin, _, spec, label = jobs[0]
    primary = outputs[0]
    diag = replace(spec, name="seed_diagnostics", seed=2)
    for name, reuse in (("seed_diag_full_refit", None), ("seed_diag_with_reuse", primary)):
        started = time.perf_counter()
        _origin_outputs(rows, origin, config, diag, {"analysis": "seed_diagnostics", "model_seed": 2}, reuse)
        result[name + "_seconds"] = round(time.perf_counter() - started, 1)
        print(f"{name}: {result[name + '_seconds']:8.1f} s", flush=True)

    print(json.dumps(result, indent=2))
    if args.out:
        args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
