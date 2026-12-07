"""Gate 4 per-model timing for Study 3 (synthetic data only; no CESAW data are read).

Times one fit (and one prediction on 2,500 rows) of every model a Study 3 origin uses,
at several training sizes, on synthetic rows with CESAW's dimensions:
- each grid candidate for B and C (Ridge, Random Forest, Gradient Boosting);
- the fixed quantile Gradient Boosting used by CQR for B and C;
- the linear quantile regression (HiGHS) used by CQR for A*;
- the one-hot preprocessing on its own.

Per origin, the selection step fits every candidate on 3 expanding folds (about n/4,
n/2 and 3n/4 rows) for both B and C, then refits the chosen one on n rows; CQR fits 2
quantile models x 2 coverage levels for each of A*, B and C.

This script deliberately times the exact ``GradientBoostingRegressor`` (via Study 2's
``make_pipeline``), as specified before Amendment 1; it is the evidence for that amendment.

Usage: python scripts/study3/model_timing.py [--sizes 4000 12000] [--out FILE.json]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import yaml
from sklearn.linear_model import QuantileRegressor

from effort_estimation.study2.conditions import _preprocessor, expand_grid, make_pipeline
from effort_estimation.study3.conditions import feature_frame

from runtime_projection import synthetic_rows  # same synthetic generator as the projection

CATS = ["Organisation", "ProjectCode", "Team", "Person", "Phase", "Process"]


def timed(fn) -> float:
    start = time.perf_counter()
    fn()
    return time.perf_counter() - start


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="configs/study3/cesaw_v1.yaml")
    ap.add_argument("--sizes", type=int, nargs="+", default=[4000, 12000])
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    grids, qgb = config["models"]["candidate_grids"], config["models"]["quantile_gradient_boosting"]
    min_freq = int(config["models"]["encoder_min_frequency"])

    results = []
    for n in args.sizes:
        rows = synthetic_rows(n + 2500, seed=1)
        train, test = rows.iloc[:n], rows.iloc[n:]
        X, Xt = feature_frame(train, CATS, include_estimate=True), feature_frame(test, CATS, include_estimate=True)
        y = np.log(train["HoursActual"].to_numpy(float))

        def record(family: str, label: str, fit_s: float, predict_s: float = 0.0) -> None:
            results.append({"n": n, "family": family, "model": label, "fit_s": round(fit_s, 2), "predict_s": round(predict_s, 2)})
            print(f"n={n:>6} {family:<22} {label:<55} fit {fit_s:8.1f}s  predict {predict_s:6.1f}s", flush=True)

        pre = _preprocessor(CATS, True, scale=False, min_frequency=min_freq)
        record("preprocess", "one-hot + log estimate", timed(lambda: pre.fit_transform(X)))
        for name in sorted(grids):
            for params in expand_grid(grids[name]):
                pipe = make_pipeline(name, params, CATS, True, seed=1, min_frequency=min_freq)
                fit_s = timed(lambda: pipe.fit(X, y))
                record(name, json.dumps(params, sort_keys=True), fit_s, timed(lambda: pipe.predict(Xt)))
        for q in (0.05, 0.95):
            from sklearn.ensemble import GradientBoostingRegressor
            from sklearn.pipeline import Pipeline
            pipe = Pipeline([("preprocess", _preprocessor(CATS, True, scale=False, min_frequency=min_freq)),
                             ("model", GradientBoostingRegressor(loss="quantile", alpha=q, random_state=1, **qgb))])
            record("quantile_gb (CQR B/C)", f"alpha={q}", timed(lambda: pipe.fit(X, y)), timed(lambda: pipe.predict(Xt)))
            log_plan = np.log(train[["HoursEstimate"]].to_numpy(float))
            qr = QuantileRegressor(quantile=q, alpha=0.0, solver="highs")
            record("linear_qr (CQR A*)", f"quantile={q}", timed(lambda: qr.fit(log_plan, y)))

    if args.out:
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
