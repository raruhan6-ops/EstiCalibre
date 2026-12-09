"""Project the Study 4 full-run runtime from synthetic data of the real size (Gate 4).

Times one primary job (all six conditions, full locked grids, CQR at both levels) at a
small, a middle and the largest origin size, on synthetic JOSSE-shaped issues spanning
2004-2019 (no real data), then projects the total over all jobs of the locked config by
linear interpolation in fit size.

Usage: python scripts/study4/runtime_projection.py [--n 4300]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tests"))

from study4.conftest import make_synthetic_issues  # noqa: E402

from effort_estimation.study4.runner import Spec, _origin_outputs, build_splits  # noqa: E402
from effort_estimation.study4.runner import ALL_COMPONENTS  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=4300)
    a = ap.parse_args(argv)
    config = yaml.safe_load((REPO / "configs/study4/josse_v1.yaml").read_text(encoding="utf-8"))
    issues = make_synthetic_issues(a.n, first_year=2004, last_year=2019)
    seed = int(config["models"]["random_seed"])
    sets = build_splits(issues, config, ("primary",), seed)
    origins = sets["primary"][1]
    pick = [origins[0], origins[len(origins) // 2], origins[-1]]
    timings = []
    for o in pick:
        t = time.perf_counter()
        _origin_outputs(issues, o, config, Spec("primary", seed=seed), {"analysis": "timing"})
        timings.append((len(o.fit), time.perf_counter() - t))
        print(f"fit {len(o.fit):5d}: {timings[-1][1]:7.1f} s", flush=True)
    xs, ys = zip(*timings)
    per_origin = [float(np.interp(len(o.fit), xs, ys)) for o in origins]
    primary = sum(per_origin)
    # jobs per locked component, as multiples of the primary pass (refits over all 12 origins)
    passes = {"primary": 1, "population_s1": 1, "population_s2": 1, "completed_only": 0.95, "no_subtasks": 0.85,
              "class_a_training": 0.4, "exported_values": 1, "raw_hours": 0.9, "fixed_learner": 0.15,
              "project_grouped": 5 / 12 * 0.6, "seed_diagnostics": 5,
              "training_size": sum(f for f in config["training_size"]["fractions"]) * len(config["training_size"]["seeds"])}
    total = primary * sum(passes.values())
    result = {"timings_fit_size_seconds": timings, "primary_pass_hours": primary / 3600, "passes": passes,
              "projected_total_hours": total / 3600, "components": list(ALL_COMPONENTS)}
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
