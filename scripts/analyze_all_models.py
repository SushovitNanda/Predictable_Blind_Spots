"""Main analysis over every included model (runs/all_models, built by build_all_models.py).

Design: the balanced set (every model, runs 1-2 of each variant). The original six observers' runs 3-5 and the
STRIDE runs are kept for the six-model analysis (analyze.py on runs/) and reported as a sensitivity check.

  python scripts/build_all_models.py capture --policy error      # or intersection / union before hand labels
  python scripts/analyze_all_models.py --policy error

RQ1-RQ3 as in the main plan. RQ4 uses one list per developer (a planted flaw counts as captured by a
developer when any of its models found it at that run index): with ~20 single-model lists the log-linear
models would need 2^20 capture histories. Model comparisons by developer, price tier, open vs closed weights
and parameter count use config/model_metadata.csv.

Output: results/all_models/<policy>/
"""
import argparse

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

import _common  # noqa: F401,E402
from _common import ROOT  # noqa: E402
from blindspots import RESULTS_DIR, RUNS_DIR, analysis, plots  # noqa: E402
from blindspots.dependence import family_excess  # noqa: E402
from blindspots.sdt import TIER_ORDER, hf_table  # noqa: E402

SPEC = "sl5_facility"
ALL = RUNS_DIR / "all_models" / SPEC
SIX = ["openai/gpt-6-luna", "openai/gpt-6.2-sol", "anthropic/claude-haiku-5.5", "anthropic/claude-sonnet-5.5",
       "google/gemini-3.8-flash", "google/gemini-4-hydrogen"]
PRIMARY = {"openai": "#257de0", "anthropic": "#f47230", "google": "#00b894"}
OTHER = "#8a8f98"
MARKER = {"small": "o", "large": "s", "flagship": "D"}


def capture_matrix_by_developer(cap, run):
    """RQ4 lists = developers (any of the developer's models found the flaw at this run index)."""
    c = cap[(cap.prompt == "single") & (cap.state == "removed") & (cap.run == run)]
    key = ["variant", "control", "tier", "category"]
    piv = c.pivot_table(index=key, columns="family", values="detected", aggfunc="max", observed=True)
    # a developer with no run at this index for some variant (failed run) is left out of that run
    # index; dropping the flaws instead would change the true count between run indices
    piv = piv.dropna(axis=1)
    devs = list(piv.columns)
    return piv.to_numpy(dtype=int), piv.index.to_frame(index=False), devs, devs


def label_points(ax, fig, pts, x, y):
    fig.canvas.draw()
    rend, boxes = fig.canvas.get_renderer(), []
    for _, r in pts.sort_values(y, ascending=False).iterrows():
        name = r.model.split("/")[-1].replace(":free", "*")
        for dx, dy, ha, va in ((4, 2, "left", "bottom"), (4, -2, "left", "top"),
                               (-4, 2, "right", "bottom"), (-4, -2, "right", "top")):
            t = ax.annotate(name, (r[x], r[y]), fontsize=6, color="#3c4043", xytext=(dx, dy),
                            textcoords="offset points", ha=ha, va=va)
            bb = t.get_window_extent(rend).expanded(1.02, 1.1)
            if not any(bb.overlaps(b) for b in boxes):
                boxes.append(bb)
                break
            t.remove()
        else:
            ax.annotate(name, (r[x], r[y]), fontsize=6, color="#3c4043", xytext=(4, 2), textcoords="offset points")


def scatter(df, x, y, xlabel, ylabel, title, path, logx=False):
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    for _, r in df.iterrows():
        ax.scatter(r[x], r[y], marker=MARKER.get(r.price_tier, "o"), color=PRIMARY.get(r.family, OTHER), s=40,
                   edgecolor="white", linewidth=1, zorder=3)
    if logx:
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    label_points(ax, fig, df, x, y)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.25, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    h = [plt.Line2D([], [], color=v, marker="o", ls="", label=k) for k, v in PRIMARY.items()]
    h += [plt.Line2D([], [], color=OTHER, marker="o", ls="", label="other developers")]
    h += [plt.Line2D([], [], color="#3c4043", marker=m, ls="", mfc="none", label=s) for s, m in MARKER.items()]
    ax.legend(handles=h, fontsize=7, loc="best", ncol=2)
    ax.set_title(title, fontsize=9, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", default="error", choices=["error", "intersection", "union"])
    ap.add_argument("--max-run", type=int, default=2, help="balanced design: runs 1..max-run for every model")
    ap.add_argument("--B", type=int, default=2000)
    ap.add_argument("--n-perm", type=int, default=5000)
    ap.add_argument("--B-rq4", type=int, default=300)
    a = ap.parse_args()
    out = RESULTS_DIR / "all_models" / (a.policy if a.max_run == 2 else f"{a.policy}_runs1-{a.max_run}")
    out.mkdir(parents=True, exist_ok=True)

    cap = pd.read_csv(ALL / f"capture_{a.policy}.csv")
    runs = pd.read_csv(ALL / f"run_summary_{a.policy}.csv")
    cap = cap[(cap.prompt == "single") & (cap.run <= a.max_run)].copy()
    runs = runs[(runs.prompt == "single") & (runs.run <= a.max_run)]
    meta = pd.read_csv(ROOT / "config" / "model_metadata.csv").set_index("model")
    cap["price_tier"] = cap.model.map(meta.price_tier)
    cap["weights"] = cap.model.map(meta.weights)
    print(f"{cap.model.nunique()} models, {cap.family.nunique()} developers, "
          f"{runs.shape[0]} runs (runs 1-{a.max_run}), policy {a.policy}")

    # RQ1-RQ4 with the main-plan code; RQ4 lists pooled by developer
    analysis.capture_matrix = capture_matrix_by_developer
    res = analysis.run_all(cap, out, a.B, a.n_perm, a.B_rq4, make_figs=False)
    bud = pd.read_csv(out / "rq2_noise_budget.csv")
    cov = pd.read_csv(out / "rq3_union_coverage.csv")
    summ = pd.read_csv(out / "rq4_summary.csv")
    fe = family_excess(cap, B=min(a.B, 1000))
    plots.fig2_noise(bud, out / "fig2_noise.png")
    plots.fig3_dependence(fe, cov, out / "fig3_dependence.png")
    if len(summ):
        plots.fig4_estimators(summ, int(summ.true_N.iloc[0]), out / "fig4_estimators.png")

    # model comparisons
    B = min(a.B, 1000)
    by_model = hf_table(cap, ["family", "price_tier", "weights", "model"], B=B)
    vol = runs.groupby("model").n_threats.mean().rename("threats_per_run")
    by_model = by_model.set_index("model").join(vol).join(meta[["total_params_B", "active_params_B"]]).reset_index()
    by_model.to_csv(out / "cmp_by_model.csv", index=False)
    tables = {}
    for name, keys in (("developer", ["family"]), ("price_tier", ["price_tier"]), ("weights", ["weights"]),
                       ("price_tier_x_tier", ["price_tier", "tier"]), ("weights_x_tier", ["weights", "tier"]),
                       ("developer_x_tier", ["family", "tier"])):
        t = hf_table(cap, keys, B=B)
        t.to_csv(out / f"cmp_by_{name}.csv", index=False)
        tables[name] = t
    rH, pH = spearmanr(by_model.threats_per_run, by_model.H)
    rF, pF = spearmanr(by_model.threats_per_run, by_model.F)
    rD, pD = spearmanr(by_model.threats_per_run, by_model.d_prime)
    op = by_model.dropna(subset=["active_params_B"])
    rA = spearmanr(op.active_params_B, op.d_prime) if len(op) >= 4 else (np.nan, np.nan)

    scatter(by_model, "F", "H", "F: false alarms on intact controls", "H: detection of removed controls",
            "All observer models (" + {"error": "final labels", "intersection": "both matchers agree", "union": "either matcher"}[a.policy] + "; * = free endpoint)", out / "fig1_H_vs_F.png")
    scatter(by_model, "threats_per_run", "d_prime", "threats per run", "d′ (discrimination)",
            "Output volume vs discrimination", out / "fig5_volume_dprime.png")
    if len(op) >= 3:
        scatter(op, "active_params_B", "d_prime", "active parameters (B, log scale)", "d′ (discrimination)",
                "Open-weight models with published sizes", out / "fig6_params_dprime.png", logx=True)
    # tier profile by price tier
    t = tables["price_tier_x_tier"]
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for i, tier_ in enumerate(["small", "large", "flagship"]):
        d = t[t.price_tier == tier_].set_index("tier").reindex(TIER_ORDER)
        if d.delta.isna().all():
            continue
        x = np.arange(3) + (i - 1) * 0.08
        ax.errorbar(x, d.delta, yerr=[d.delta - d.delta_lo, d.delta_hi - d.delta], marker=MARKER[tier_], color=plots.SLOTS[i],
                    lw=1.5, capsize=0, label=tier_)
    ax.set_xticks(range(3), TIER_ORDER)
    ax.set_ylabel("Δ = H − F (95% CI)")
    ax.set_title("Detection margin by flaw tier and price tier", fontsize=9, loc="left")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.25, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "fig7_tier_by_price_tier.png", dpi=200)
    plt.close(fig)

    # six-model subset on the same balanced runs (comparability with the six-model analysis)
    fe6 = family_excess(cap[cap.model.isin(SIX)], B=B)
    cols = ["H", "F", "delta", "delta_lo", "delta_hi", "d_prime", "c"]
    L = [(out / "summary.md").read_text(encoding="utf-8"), "",
         "## Model comparisons (descriptive, cluster-bootstrap CIs over controls)", "",
         "### Per model", "",
         by_model[["family", "price_tier", "weights", "model", *cols, "threats_per_run"]]
         .sort_values(["family", "price_tier"]).round(3).to_markdown(index=False), "",
         *[x for name in ("developer", "price_tier", "weights", "price_tier_x_tier", "weights_x_tier")
           for x in (f"### By {name.replace('_x_', ' × ')}", "", tables[name].round(3).to_markdown(index=False), "")],
         "### Output volume", "",
         f"Spearman over models: threats per run vs H {rH:.2f} (p {pH:.3f}), vs F {rF:.2f} (p {pF:.3f}), "
         f"vs d′ {rD:.2f} (p {pD:.3f}).",
         f"Open-weight models with published active parameters (n = {len(op)}): Spearman(active params, d′) = "
         f"{rA[0]:.2f} (p {rA[1]:.3f}).", "",
         "### Family excess: all models vs the original six (same balanced runs)", "",
         f"- all models: {fe['family_excess']:.3f} [{fe['family_excess_ci'][0]:.3f}, {fe['family_excess_ci'][1]:.3f}], p {fe['H3_p']:.3f}",
         f"- original six: {fe6['family_excess']:.3f} [{fe6['family_excess_ci'][0]:.3f}, {fe6['family_excess_ci'][1]:.3f}], p {fe6['H3_p']:.3f}"]
    (out / "summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"written to {out}")


if __name__ == "__main__":
    main()
