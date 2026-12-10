"""Post hoc check of the Table 7 p-values (review of the combined manuscript, 2026-12-10).

Not prespecified. The prespecified p-values invert the percentile bootstrap (twice the smaller
share of resampled means on either side of zero). This script adds a null-based test for the same
contrasts: a paired sign-flip permutation test on the mean difference, flipping the sign of whole
clusters, which is exact under the null that cluster-level differences are symmetric about zero.
Clusters follow each study's primary scheme (SiP: tasks; CESAW: project x quarter; JOSSE:
project x year) and, as a stricter check, whole projects. Holm adjustment is within study, over the
same family as Table 7. Writes aggregates only.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from effort_estimation.inference import holm_adjust  # noqa: E402
from effort_estimation.study2.intervals_log import absolute_log_error  # noqa: E402

RUNS = {
    "SiP": ROOT / "outputs/experiments/study2/study2-sip-v1-full-20261206T143857594695Z",
    "CESAW": ROOT / "outputs/experiments/study3/study3-cesaw-v1-full-20261208T223401578949Z",
    "JOSSE P": ROOT / "outputs/experiments/study4/study4-josse-v1-full-20261209T095506989931Z",
}
FAMILY = {  # (reference, challenger, loss); positive difference favours the challenger
    "SiP": [("A", "C", "ae"), ("A_star", "C", "ale")],
    "CESAW": [("A", "C", "ae"), ("A_star", "C", "ale")],
    "JOSSE P": [("A", "C", "ae"), ("A_star", "C", "ale"), ("A_med", "A_star", "ae"), ("A", "A_gate", "ae")],
}
N_PERM, SEED = 100_000, 20261210
OUT = Path(__file__).parent / "posthoc_review" / "table7_permutation_pvalues.csv"


def loss(frame, cond, kind):
    if kind == "ae":
        return (frame["actual"] - frame[f"pred_{cond}"]).abs().to_numpy()
    return np.asarray(absolute_log_error(frame["actual"], frame[f"pred_{cond}"]))


def sign_flip_p(d, clusters, rng):
    sums = pd.Series(d).groupby(clusters).sum().to_numpy()
    observed = abs(sums.sum())
    count = 0
    for start in range(0, N_PERM, 10_000):
        signs = rng.choice((-1.0, 1.0), size=(min(10_000, N_PERM - start), len(sums)))
        count += int((np.abs(signs @ sums) >= observed - 1e-12).sum())
    return (count + 1) / (N_PERM + 1), len(sums)


rows = []
for study, run in RUNS.items():
    p = pd.read_csv(run / "predictions.csv", low_memory=False)
    p = p[p["analysis"] == "primary"].reset_index(drop=True)
    project = p["ProjectCode"].astype(str)
    primary_clusters = (np.arange(len(p)).astype(str) if study == "SiP"
                        else (project + "|" + p["stratum"].astype(str)).to_numpy())
    rng = np.random.default_rng(SEED)
    study_rows = []
    for ref, cha, kind in FAMILY[study]:
        d = loss(p, ref, kind) - loss(p, cha, kind)
        p_prim, k_prim = sign_flip_p(d, primary_clusters, rng)
        p_proj, k_proj = sign_flip_p(d, project.to_numpy(), rng)
        study_rows.append({"study": study, "contrast": f"{ref} vs {cha}",
                           "loss": "absolute error (h)" if kind == "ae" else "absolute log error",
                           "estimate": float(d.mean()), "clusters_primary": k_prim, "p_perm_primary": p_prim,
                           "projects": k_proj, "p_perm_project": p_proj})
    for key in ("p_perm_primary", "p_perm_project"):
        for r, adj in zip(study_rows, holm_adjust([r[key] for r in study_rows])):
            r[f"holm_{key}"] = float(adj)
    rows += study_rows

out = pd.DataFrame(rows)
out.to_csv(OUT, index=False)
pd.set_option("display.width", 250)
print(out.round(5).to_string())
