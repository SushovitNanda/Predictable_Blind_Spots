"""Figures 1–4 (§11). Palette: validated categorical slots (blue, orange, aqua); size is also encoded
by marker shape so identity never relies on colour alone."""
from __future__ import annotations

import os
from pathlib import Path

from . import REPO_ROOT

os.environ.setdefault("MPLCONFIGDIR", str(REPO_ROOT / ".mplconfig"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"
TIERS = ["easy", "medium", "hard"]
MARKER = {"small": "o", "large": "s"}

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "lines.linewidth": 2, "lines.markersize": 6,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def _fam_colors(families) -> dict:
    return {f: SLOTS[i % len(SLOTS)] for i, f in enumerate(sorted(set(families)))}


def fig1_sdt(hf_model_tier: pd.DataFrame, model_info: pd.DataFrame, out: Path):
    """(a) Δ = H − F by tier and model with 95% CI; (b) H and F by tier and model."""
    info = model_info.drop_duplicates("model").set_index("model")
    cols = _fam_colors(info.family)
    models = list(info.sort_values(["family", "size"]).index)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    x = np.arange(len(TIERS))
    off = np.linspace(-0.25, 0.25, len(models))
    for i, m in enumerate(models):
        d = hf_model_tier[hf_model_tier.model == m].set_index("tier").reindex(TIERS)
        c, mk = cols[info.loc[m, "family"]], MARKER.get(info.loc[m, "size"], "o")
        axes[0].errorbar(x + off[i], d.delta, yerr=[d.delta - d.delta_lo, d.delta_hi - d.delta],
                         fmt=mk, color=c, ms=5, elinewidth=1, capsize=0, label=m.split("/")[-1])
        axes[1].plot(x, d.H, marker=mk, color=c, lw=1.5)
        axes[1].plot(x, d.F, marker=mk, color=c, lw=1, ls="--", mfc="white")
    for ax in axes:
        ax.set_xticks(x, TIERS)
    axes[0].axhline(0, color=INK2, lw=0.8)
    axes[0].set_ylabel("Δ = H − F (95% CI)")
    axes[0].set_title("(a) Effect of removing a control", loc="left", color=INK)
    axes[1].set_ylabel("detection rate")
    axes[1].set_ylim(-0.02, 1.02)
    axes[1].set_title("(b) H (solid) and F (dashed)", loc="left", color=INK)
    axes[0].legend(fontsize=7, loc="lower left", ncol=2)
    fig.savefig(out)
    plt.close(fig)


def fig2_noise(budget: pd.DataFrame, out: Path):
    d = budget.set_index("tier").reindex(TIERS)
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    x = np.arange(len(TIERS))
    w = 0.26
    for i, (k, lab) in enumerate([("seed", "seed (run-to-run flip rate)"), ("wording", "wording shift"),
                                  ("control", "control effect")]):
        ax.bar(x + (i - 1) * w, d[f"rms_{k}"], width=w - 0.02, color=SLOTS[i], label=lab)
    for j, t in enumerate(TIERS):
        r = d.loc[t, "ratio_wording_to_control"]
        if np.isfinite(r):
            ax.text(j, ax.get_ylim()[1] * 0.98, f"wording/control {r:.2f}", ha="center", va="top", fontsize=7, color=INK2)
    ax.set_xticks(x, TIERS)
    ax.set_ylabel("root-mean-square (probability)")
    ax.set_title("Noise budget by tier", loc="left", color=INK)
    ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(0, -0.15), ncol=3)
    fig.savefig(out)
    plt.close(fig)


def fig3_dependence(fe: dict, cov: pd.DataFrame, out: Path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    classes = ["same_model", "same_family", "diff_family"]
    labels = ["same model", "same family", "different family"]
    phi = fe["phi_adjusted"]
    ci = fe["phi_adjusted_ci"]
    for i, k in enumerate(classes):
        axes[0].errorbar(i, phi[k], yerr=[[phi[k] - ci[k][0]], [ci[k][1] - phi[k]]], fmt="o", color=SLOTS[i],
                         ms=7, elinewidth=1.2)
    axes[0].set_xticks(range(3), labels)
    axes[0].axhline(0, color=INK2, lw=0.8)
    axes[0].set_ylabel("tier-adjusted φ (95% CI)")
    lo, hi = fe["family_excess_ci"]
    axes[0].set_title(f"(a) family excess {fe['family_excess']:.2f} [{lo:.2f}, {hi:.2f}]", loc="left", color=INK)
    c = cov[cov.tier == "all"]
    order = ["same_model", "same_family", "mixed", "diff_family"]
    allcls = [o for o in order if o in set(c.combo_class)]
    pos = {cl: i for i, cl in enumerate(allcls)}
    for j, k in enumerate(sorted(c.k.unique())):
        ck = c[c.k == k].set_index("combo_class")
        ck = ck.loc[[o for o in allcls if o in ck.index]]
        xs = np.array([pos[cl] for cl in ck.index]) + (j - 0.5) * 0.3
        axes[1].bar(xs, ck.coverage, width=0.28, color=SLOTS[j], label=f"{k} runs")
        axes[1].errorbar(xs, ck.coverage, yerr=[ck.coverage - ck.lo, ck.hi - ck.coverage], fmt="none", ecolor=INK2, elinewidth=1)
    axes[1].set_xticks(range(len(allcls)), [a.replace("_", " ") for a in allcls])
    axes[1].set_ylabel("planted flaws found (union)")
    axes[1].set_ylim(0, 1)
    axes[1].set_title("(b) coverage of run combinations", loc="left", color=INK)
    axes[1].legend(fontsize=7)
    fig.savefig(out)
    plt.close(fig)


def fig4_estimators(est: pd.DataFrame, true_N: int, out: Path):
    """est: rows = estimator with N_hat, lo, hi (median over run indices)."""
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    y = np.arange(len(est))
    ax.errorbar(est.N_hat, y, xerr=[est.N_hat - est.lo, est.hi - est.N_hat], fmt="o", color=SLOTS[0], elinewidth=1.2)
    if "S_obs" in est:
        ax.scatter(est.S_obs, y, marker="|", color=INK2, s=80, label="observed (union)")
    ax.axvline(true_N, color=SLOTS[1], lw=1.5, label=f"true count = {true_N}")
    ax.set_yticks(y, est.estimator)
    ax.set_xlabel("estimated number of planted flaws")
    ax.set_title("Completeness estimates vs truth", loc="left", color=INK)
    ax.legend(fontsize=7, loc="lower right")
    fig.savefig(out)
    plt.close(fig)
