"""Gate 4 runtime projection for the Study 3 protocol §5.1 runtime rule (synthetic data only).

Times one origin of ``_origin_outputs`` (A*, grid selection for B and C, final fits,
split conformal and CQR) on synthetic rows with CESAW's dimensions at several fit
sizes, fits time = a * n^b, and projects the full job list of the locked design using
the real origin sizes recorded in the protocol (§4). No CESAW data are read.

Usage: python scripts/study3/runtime_projection.py [--sizes 4000 12000 30000] [--known 4000=37.0]
       [--seed-reuse-ratio R] [--n-jobs K --speedup S]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from effort_estimation.study2.design import Origin
from effort_estimation.study3.runner import Spec, _origin_outputs

# Protocol §4: fit and calibration sizes per test quarter (2012Q1-2017Q2), counts only.
FIT_SIZES = [4704, 6022, 7477, 8835, 12970, 17272, 23585, 28101, 30697, 32990, 35173, 37804, 40269, 44023, 45635,
             46762, 48076, 49134, 50541, 52400, 53711, 54845]
TEST_SIZES = [1439, 1353, 4168, 4285, 6339, 4463, 2590, 2290, 2187, 2645, 2436, 3766, 1612, 1118, 1331, 1042, 1411,
              1863, 1303, 1150, 1168, 1770]
Q1_INDEX = [0, 4, 8, 12, 16, 20]


def synthetic_rows(n: int, seed: int = 0) -> pd.DataFrame:
    """Canonical Study 3 columns with CESAW-like cardinalities."""
    rng = np.random.default_rng(seed)
    org = rng.choice(list("ABCD"), n, p=[0.48, 0.14, 0.27, 0.11])
    project = np.array([f"{o}{rng.integers(0, 10)}" for o in org])
    person = np.array([f"{p}_{rng.integers(0, 7)}" for p in project])
    phase = rng.choice([f"ph{i}" for i in range(100)], n, p=np.r_[np.full(20, 0.04), np.full(80, 0.2 / 80)])
    plan = np.exp(rng.normal(0.0, 1.2, n))
    actual = plan * np.exp(rng.normal(0.1, 0.6, n) + (phase == "ph1") * 0.3)
    start = pd.Timestamp("2010-01-01") + pd.to_timedelta(np.sort(rng.integers(0, 365 * 7, n)), unit="D")
    return pd.DataFrame({
        "Organisation": org, "ProjectCode": project, "Team": project, "Person": person, "Phase": phase,
        "Process": org, "HoursEstimate": plan, "HoursActual": actual, "EstimateOn": start,
        "CompletedOn": start + pd.Timedelta(days=1), "Person_": person,
    })


def time_origin(config: dict, n_fit: int, n_cal: int = 1500, n_test: int = 2500, *, history: bool = False) -> float:
    rows = synthetic_rows(n_fit + n_cal + n_test)
    ids = rows.index.to_numpy()
    origin = Origin(1, pd.Timestamp("2015-01-01"), ids[:n_fit], ids[n_fit:n_fit + n_cal], ids[n_fit + n_cal:])
    spec = Spec("timing", tuple(config["variables"]["primary_categorical"]), seed=1, history=history, cqr=not history)
    started = time.perf_counter()
    _origin_outputs(rows, origin, config, spec, {"analysis": "timing"})
    return time.perf_counter() - started


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="configs/study3/cesaw_v1.yaml")
    ap.add_argument("--sizes", type=int, nargs="+", default=[4000, 12000, 30000])
    ap.add_argument("--known", nargs="*", default=[], metavar="N=SECONDS",
                    help="Timings already measured on this machine (e.g. 4000=37.0); those sizes are not re-timed")
    ap.add_argument("--seed-reuse-ratio", type=float, default=1.0,
                    help="Seed-diagnostic origin time with seed-free reuse / primary origin time (parallel_timing.py)")
    ap.add_argument("--speedup", type=float, default=1.0,
                    help="Measured throughput gain of the planned worker count over one worker (parallel_timing.py)")
    ap.add_argument("--n-jobs", type=int, default=1, help="Planned worker processes for the projection")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))

    timings = {int(k): float(v) for k, v in (item.split("=") for item in args.known)}
    for n in args.sizes:
        if n in timings:
            continue
        timings[n] = time_origin(config, n)
        print(f"fit={n:>6}: {timings[n]:8.1f} s", flush=True)
    timings = dict(sorted(timings.items()))
    sizes = np.array(list(timings), float)
    secs = np.array(list(timings.values()), float)
    b, log_a = np.polyfit(np.log(sizes), np.log(secs), 1)
    cost = lambda n: float(np.exp(log_a) * n ** b)  # noqa: E731

    primary = sum(cost(n) for n in FIT_SIZES)
    plan = {
        "primary": primary,
        "raw_hours (no CQR, approx. as primary)": primary,
        "history_predictors (approx. as primary)": primary,
        "fixed_learner (no grid; approx. 15% of primary)": 0.15 * primary,
        "single_person (fit about 73% of primary)": sum(cost(0.73 * n) for n in FIT_SIZES),
        "organisation_a (fit about 48% of primary)": sum(cost(0.48 * n) for n in FIT_SIZES),
        "annual_origins (6 origins)": sum(cost(n) for n in [1809, 6073, 17321, 33005, 44038, 49142]),
        "project_grouped (5 folds, fit about 60% of 57,816)": 5 * cost(0.6 * 57816),
        "training_size (Q1 origins x 3 fractions x 5 seeds)": 5 * sum(cost(f * FIT_SIZES[i]) for i in Q1_INDEX for f in (0.75, 0.5, 0.25)),
        "seed_diagnostics (3 seeds, seed-free fits reused)": 3 * args.seed_reuse_ratio * primary,
    }
    total = sum(plan.values())
    result = {
        "timings_seconds": timings, "fit_model": {"a": float(np.exp(log_a)), "b": float(b)},
        "projection_hours_single_worker": {k: round(v / 3600, 2) for k, v in plan.items()},
        "total_hours_single_worker": round(total / 3600, 1),
        "seed_reuse_ratio": args.seed_reuse_ratio,
        "planned_n_jobs": args.n_jobs,
        "measured_speedup": args.speedup,
        "total_hours_planned_workers": round(total / 3600 / args.speedup, 1),
        "note": "The speed-up is measured on 12,000-row origins (parallel_timing.py), not assumed linear.",
    }
    print(json.dumps(result, indent=2))
    if args.out:
        args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
