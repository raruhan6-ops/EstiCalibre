"""Cross-study figures for the combined NAAR paper, drawn from committed Gate 6 aggregates."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)
STUDIES = [("study2", "Study 2: SiP"), ("study3", "Study 3: CESAW"), ("study4", "Study 4: JOSSE P")]
BINS = ["<=1 h", "1-2 h", "2-4 h", "4-8 h", "8-16 h", ">16 h"]
LABELS = ["≤1", "1–2", "2–4", "4–8", "8–16", ">16"]
BLUE, ORANGE, INK, GRID = "#257de0", "#f47230", "#333333", "#d9d9d9"
SERIES = [("A_star", "A* (calibrated estimate)", BLUE, "o", "-"), ("C", "C (ML, context + estimate)", ORANGE, "s", "--")]

plt.rcParams.update({"font.family": "Palatino Linotype", "font.size": 9, "axes.edgecolor": "#888888",
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})

def style(ax, title):
    ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xticks(range(len(BINS)), LABELS)
    ax.set_xlabel("Recorded estimate (hours)")

def bins_of(df):
    df = df[df["group_by"].isin(["estimate_bin", "plan_bin"]) & ~df["suppressed"].astype(bool)]
    return df

# Figure 1: MAE relative to the raw estimate, by estimate bin.
fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.6), sharey=True)
for ax, (s, title) in zip(axes, STUDIES):
    e = bins_of(pd.read_csv(ROOT / f"docs/research/{s}/gate6/error_by_group.csv"))
    raw = e[e.condition == "A"].set_index("group")["mae"]
    for cond, label, color, marker, ls in SERIES:
        v = e[e.condition == cond].set_index("group")["mae"]
        xs = [i for i, b in enumerate(BINS) if b in v.index and b in raw.index]
        ax.plot(xs, [v[BINS[i]] / raw[BINS[i]] for i in xs], color=color, marker=marker, ms=5, lw=2, ls=ls, label=label)
    ax.axhline(1.0, color="#777777", lw=1, ls=":")
    style(ax, title)
axes[0].set_ylabel("MAE ÷ MAE of raw estimate")
axes[1].text(0, 0.97, "raw estimate = 1", fontsize=7.5, color="#555555", va="top")
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.04))
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig(OUT / "fig1_relative_error_by_estimate_bin.png", dpi=300, bbox_inches="tight")

# Figure 2: 80% split-conformal coverage by estimate bin.
fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.6), sharey=True)
for ax, (s, title) in zip(axes, STUDIES):
    c = bins_of(pd.read_csv(ROOT / f"docs/research/{s}/gate6/coverage_by_group.csv"))
    c = c[(c.method == "split_conformal_log") & (c.nominal_coverage == 0.8)]
    for cond, label, color, marker, ls in SERIES:
        v = c[c.condition == cond].set_index("group")["picp"]
        xs = [i for i, b in enumerate(BINS) if b in v.index]
        ax.plot(xs, [v[BINS[i]] for i in xs], color=color, marker=marker, ms=5, lw=2, ls=ls, label=label)
    ax.axhline(0.8, color="#777777", lw=1, ls=":")
    style(ax, title)
axes[0].set_ylabel("Coverage of 80% interval")
axes[0].text(0, 0.805, "nominal 0.80", fontsize=7.5, color="#555555", va="bottom")
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.04))
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig(OUT / "fig2_coverage_by_estimate_bin.png", dpi=300, bbox_inches="tight")
print("ok")
