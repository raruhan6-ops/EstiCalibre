"""Static figures for the Gate 6 post-hoc analysis. Inputs are aggregate tables only."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# Reference categorical palette, fixed order (validated: CVD and normal-vision separation pass;
# three slots sit below 3:1 contrast, so every series also carries a distinct marker and a legend,
# and every figure has a table in the Gate 6 report).
COLORS = {"A": "#257de0", "A_star": "#f47230", "B": "#00b894", "C": "#f2a600"}
MARKERS = {"A": "o", "A_star": "s", "B": "^", "C": "D"}
NAMES = {"A": "A: raw estimate", "A_star": "A*: calibrated estimate", "B": "B: ML without estimate", "C": "C: ML + estimate"}
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e6e6e6"


def _style(ax: plt.Axes) -> None:
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(TEXT_2)
    ax.tick_params(colors=TEXT_2, labelcolor=TEXT, labelsize=8)
    ax.title.set_color(TEXT)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)


def _series(ax, x, y, condition, offset=0.0):
    ax.plot(np.arange(len(x)) + offset, y, color=COLORS[condition], marker=MARKERS[condition], markersize=6,
            linewidth=2, markeredgecolor="white", markeredgewidth=1.5, label=NAMES[condition])


def _save(fig, out_dir: Path, name: str) -> str:
    fig.savefig(out_dir / name, dpi=200, bbox_inches="tight", facecolor="white",
                metadata={"Software": None, "Creation Time": None} if name.endswith(".png") else None)
    plt.close(fig)
    return name


def _ordered(table: pd.DataFrame, group_by: str, order: list[str] | None = None) -> pd.DataFrame:
    part = table[(table["group_by"] == group_by) & ~table["suppressed"].astype(bool)].copy()
    if order is not None:
        part["group"] = pd.Categorical(part["group"], order, ordered=True)
        part = part.sort_values("group")
    return part


def fig_error_by_bin(errors: pd.DataFrame, out_dir: Path, order: list[str]) -> str:
    part = _ordered(errors, "estimate_bin", order)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
    for condition in ("A", "A_star", "B", "C"):
        rows = part[part["condition"] == condition]
        _series(ax1, rows["group"].astype(str), rows["mean_abs_log_error"], condition)
    groups = part[part["condition"] == "A"]["group"].astype(str).tolist()
    ax1.set_xticks(range(len(groups)), groups)
    ax1.set_xlabel("Developer estimate")
    ax1.set_ylabel("Mean absolute log error")
    ax1.set_title("(a) Error by task size", loc="left", fontsize=10)
    ax1.legend(frameon=False, fontsize=8)
    d = part[part["condition"] == "A_star_minus_C"]
    x = np.arange(len(d))
    ax2.axhline(0, color=TEXT_2, linewidth=1)
    ax2.errorbar(x, d["mae"], yerr=[d["mae"] - d["ci_low"], d["ci_high"] - d["mae"]], fmt="s", color=COLORS["A_star"],
                 ecolor=TEXT_2, elinewidth=1.5, capsize=3, markersize=6, markeredgecolor="white")
    ax2.set_xticks(x, d["group"].astype(str))
    ax2.set_xlabel("Developer estimate")
    ax2.set_ylabel("Mean AE(A*) - AE(C), hours\n(positive favours C)")
    ax2.set_title("(b) C vs A* gain by task size, 95% CI", loc="left", fontsize=10)
    for ax in (ax1, ax2):
        _style(ax)
    fig.tight_layout()
    return _save(fig, out_dir, "fig1_error_by_estimate_bin.png")


def _coverage_fig(coverage: pd.DataFrame, out_dir: Path, group_by: str, order: list[str], xlabel: str, name: str, title: str) -> str:
    part = _ordered(coverage, group_by, order)
    part = part[part["method"] == "split_conformal_log"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, level in zip(axes, (0.8, 0.9)):
        rows_level = part[part["nominal_coverage"] == level]
        groups = rows_level[rows_level["condition"] == "A"]["group"].astype(str).tolist()
        ax.axhline(level, color=TEXT_2, linewidth=1, linestyle="--")
        ax.text(len(groups) - 0.6, level + 0.005, f"nominal {level:.0%}", color=TEXT_2, fontsize=8, ha="right", va="bottom")
        for i, condition in enumerate(("A", "A_star", "B", "C")):
            rows = rows_level[rows_level["condition"] == condition]
            _series(ax, rows["group"].astype(str), rows["picp"], condition, offset=(i - 1.5) * 0.06)
        ax.set_xticks(range(len(groups)), groups)
        ax.set_xlabel(xlabel)
        ax.set_title(f"{title}, {level:.0%} split-conformal intervals", loc="left", fontsize=10)
        _style(ax)
    axes[0].set_ylabel("Empirical coverage (PICP)")
    axes[1].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    return _save(fig, out_dir, name)


def fig_calibration(calibration: pd.DataFrame, out_dir: Path) -> str:
    part = calibration[~calibration["suppressed"].astype(bool) & (calibration["estimate_bin"] != "all")]
    x = np.arange(len(part))
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.axhline(1, color=TEXT_2, linewidth=1)
    ax.vlines(x, part["ratio_q25"], part["ratio_q75"], color="#b3b3b3", linewidth=6, label="Actual / estimate, IQR")
    ax.plot(x, part["ratio_median"], "_", color=TEXT, markersize=14, markeredgewidth=2, label="Actual / estimate, median")
    ax.plot(x - 0.18, part["a_star_median_ratio"], MARKERS["A_star"], color=COLORS["A_star"], markersize=6,
            markeredgecolor="white", label="A* prediction / estimate")
    ax.plot(x + 0.18, part["c_median_ratio"], MARKERS["C"], color=COLORS["C"], markersize=6,
            markeredgecolor="white", label="C prediction / estimate (median)")
    ax.set_yscale("log", base=2)
    ax.set_yticks([0.25, 0.5, 1, 2, 4], ["0.25", "0.5", "1", "2", "4"])
    ax.set_xticks(x, part["estimate_bin"])
    ax.set_xlabel("Developer estimate")
    ax.set_ylabel("Ratio to developer estimate (log scale)")
    ax.set_title("Actual effort relative to the developer estimate, by task size", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    _style(ax)
    fig.tight_layout()
    return _save(fig, out_dir, "fig4_calibration_by_estimate_bin.png")


def fig_importance(importance: pd.DataFrame, out_dir: Path) -> str:
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
    for ax, condition in zip(axes, ("C", "B")):
        rows = importance[importance["condition"] == condition].sort_values("mean_over_years")
        y = np.arange(len(rows))
        ax.barh(y, rows["mean_over_years"], color=COLORS[condition], height=0.6)
        ax.hlines(y, rows["min_over_years"], rows["max_over_years"], color=TEXT, linewidth=1.5, label="Range over test years")
        ax.set_yticks(y, rows["feature"])
        ax.set_xlabel("Increase in test MAE when shuffled (hours)")
        ax.set_title(f"{NAMES[condition]}", loc="left", fontsize=10)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        _style(ax)
        ax.grid(axis="y", visible=False)
    axes[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    return _save(fig, out_dir, "fig5_permutation_importance.png")


def make_figures(errors, coverage, calibration, coefficients, importance, out_dir: Path) -> list[str]:
    out_dir = Path(out_dir)
    bins = [str(x) for x in calibration["estimate_bin"] if x != "all"]
    years = sorted(str(x) for x in errors.loc[errors["group_by"] == "stratum", "group"].unique())
    return [
        fig_error_by_bin(errors, out_dir, bins),
        _coverage_fig(coverage, out_dir, "estimate_bin", bins, "Developer estimate", "fig2_coverage_by_estimate_bin.png", "By task size"),
        _coverage_fig(coverage, out_dir, "stratum", years, "Test year", "fig3_coverage_by_year.png", "By year"),
        fig_calibration(calibration, out_dir),
        fig_importance(importance, out_dir),
    ]
