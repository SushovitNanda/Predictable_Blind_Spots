"""Model families and sizes (descriptive; added 5 Dec 2026 evening, after the main results).

  python scripts/family_size_analysis.py      # -> results/all_models/family_size/, report figure fig_families.png

Balanced runs (runs 1-2, single prompt) of the 20 models, under the four label rules.
  1. Developer x developer forecast matrix: AUC with which the miss rates of developer A's models rank the misses of
     each model of developer B (mean over B's models). Diagonal: the other models of the same developer.
  2. Size class (price tier) x size class and weights x weights: forecast AUC and tier-adjusted phi, using only
     pairs of models from DIFFERENT developers, so a size effect is not a developer effect in disguise.
  3. Per developer: discrimination and how well the other developers forecast its misses.
No API calls. Intervals bootstrap the 30 controls.
"""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import _common  # noqa: F401
from _common import ROOT
from blindspot_forecast import TIERS, auc_matrix, load, weighted_auc
from blindspots.dependence import TIER_ORDER, PlantedData, _gram

OUT = ROOT / "results" / "all_models" / "family_size"
FIG = ROOT / "results" / "report_assets" / "figures" / "fig_families.png"
B = 1000
RNG = np.random.default_rng(20261206)
DEV_NAME = {"openai": "OpenAI", "anthropic": "Anthropic", "google": "Google", "xai": "xAI", "amazon": "Amazon",
            "baidu": "Baidu", "cohere": "Cohere", "minimax": "MiniMax", "mistral": "Mistral", "moonshot": "Moonshot",
            "nvidia": "NVIDIA", "zai": "Z.ai"}
SIZES = ["small", "large", "flagship"]


def setup(cap):
    rem = cap[cap.state == "removed"]
    controls = sorted(cap.control.unique())
    tier = cap.drop_duplicates("control").set_index("control").tier_i.reindex(controls).to_numpy(float)
    models = cap.drop_duplicates("model").set_index("model")[["family", "price_tier", "weights"]]
    g = rem.groupby(["model", "control"]).detected.agg(["sum", "count"])
    det = g["sum"].unstack().reindex(index=models.index, columns=controls).fillna(0).to_numpy(float)
    n = g["count"].unstack().reindex(index=models.index, columns=controls).fillna(0).to_numpy(float)
    return controls, tier, models, det, n - det


def group_auc(models, det, miss, src_mask_fn, tgt_mask, w, Kcache):
    """Mean over target models of the AUC of the forecasters' miss rate for the target's own misses."""
    vals = []
    for t in np.nonzero(tgt_mask)[0]:
        src = src_mask_fn(t)
        if not src.any():
            continue
        pm, pd_ = (miss[src] * 1).sum(0), det[src].sum(0)
        score = pm / np.maximum(pm + pd_, 1)
        key = score.tobytes()
        K = Kcache.setdefault(key, auc_matrix(score, None))
        if miss[t].sum() and det[t].sum():
            vals.append(weighted_auc(K, miss[t], det[t], w))
    return np.nanmean(vals) if vals else np.nan


def phi_between(pdd, run_group, A, Bg, w):
    """Tier-adjusted phi pooled over run pairs (a in A, b in B) on the same variant, different developers."""
    fam = pdd.runs.family.to_numpy()
    ga = run_group == A
    gb = run_group == Bg
    M = ga[:, None] & gb[None, :] & (fam[:, None] != fam[None, :])
    if A == Bg:
        M = np.triu(M, 1)
    num = va = vb = 0.0
    for v in pdd.variants:
        for t in TIER_ORDER:
            cols = pdd.planted[v] & (pdd.tier == t)
            if cols.sum() < 2:
                continue
            G, valid = _gram(pdd.X[v], cols, w)
            MM = M & valid[:, None] & valid[None, :]
            d = np.diag(G)
            ia, ib = np.nonzero(MM)
            num += G[MM].sum()
            va += d[ia].sum()
            vb += d[ib].sum()
    return num / np.sqrt(va * vb) if va > 0 and vb > 0 else np.nan


def analyse(rule):
    cap = load(rule)
    controls, tier, models, det, miss = setup(cap)
    fam, size, wts = models.family.to_numpy(), models.price_tier.to_numpy(), models.weights.to_numpy()
    idx = np.arange(len(models))
    ones = np.ones(len(controls))
    Kc = {}
    devs = sorted(set(fam), key=lambda d: (models[models.family == d].weights.iloc[0] != "closed", DEV_NAME[d]))
    # 1. developer x developer
    dev = pd.DataFrame(np.nan, index=devs, columns=devs)
    for a in devs:
        for b in devs:
            dev.loc[a, b] = group_auc(models, det, miss,
                                      lambda t, a=a: (fam == a) & (idx != t), fam == b, ones, Kc)
    # per developer: forecast by all other developers
    per_dev = []
    for d in devs:
        m = fam == d
        per_dev.append({"developer": d, "n_models": int(m.sum()), "weights": wts[m][0],
                        "auc_from_other_developers": group_auc(models, det, miss, lambda t, d=d: fam != d, m, ones, Kc)})
    # 2. size x size and weights x weights (forecasters from other developers only), with bootstrap
    pdd = PlantedData(cap)
    run_size = pdd.runs.model.map(models.price_tier).to_numpy()
    run_wts = pdd.runs.model.map(models.weights).to_numpy()

    def pair_tables(w):
        out = {}
        for name, lab, runlab, levels in (("size", size, run_size, SIZES), ("weights", wts, run_wts, ["open", "closed"])):
            for a in levels:
                for b in levels:
                    out[(name, a, b, "auc")] = group_auc(models, det, miss,
                                                         lambda t, a=a: (lab == a) & (fam != fam[t]), lab == b, w, Kc)
                    if levels.index(a) <= levels.index(b):
                        out[(name, a, b, "phi")] = phi_between(pdd, runlab, a, b, w)
        return out
    est = pair_tables(ones)
    boots = [pair_tables(RNG.multinomial(len(controls), ones / len(controls)).astype(float)) for _ in range(B)]
    rows = []
    for k, v in est.items():
        bs = np.array([b[k] for b in boots], float)
        lo, hi = np.nanpercentile(bs, [2.5, 97.5])
        rows.append({"grouping": k[0], "from": k[1], "to": k[2], "measure": k[3], "estimate": v, "lo": lo, "hi": hi})
    pairs = pd.DataFrame(rows)
    return dev, pd.DataFrame(per_dev), pairs


def figure(dev, pairs, path):
    meta = pd.read_csv(ROOT / "results" / "all_models" / "error" / "cmp_by_price_tier_x_tier.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})
    fig.set_layout_engine(None)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.2, top=0.92, wspace=0.28)
    lab = [DEV_NAME[d] for d in dev.index]
    im = ax1.imshow(dev.to_numpy(float), cmap="Blues", vmin=0.5, vmax=1.0)
    for i in range(len(lab)):
        for j in range(len(lab)):
            v = dev.iloc[i, j]
            ax1.text(j, i, "" if np.isnan(v) else f"{v:.2f}".lstrip("0"), ha="center", va="center", fontsize=6.6,
                     color="white" if (not np.isnan(v) and v > 0.85) else "#222")
    ax1.set_xticks(range(len(lab)), lab, rotation=55, ha="right", fontsize=7.5)
    ax1.set_yticks(range(len(lab)), lab, fontsize=7.5)
    n_closed = 4
    for z in (n_closed - 0.5,):
        ax1.axhline(z, color="#444", lw=0.8)
        ax1.axvline(z, color="#444", lw=0.8)
    for x, s in ((1.5, "closed weights"), (7.5, "open weights")):
        ax1.text(x, -0.75, s, ha="center", va="bottom", fontsize=7.5, style="italic")
        ax1.text(len(lab) - 0.4, x, s, ha="left", va="center", fontsize=7.5, style="italic", rotation=270)
    ax1.set_xlabel("target developer (whose misses are forecast)", fontsize=8)
    ax1.set_ylabel("forecasting developer", fontsize=8)
    ax1.set_title("(a) Forecast AUC between developers", fontsize=9.5, pad=16)
    cb = fig.colorbar(im, ax=ax1, fraction=0.04, pad=0.07)
    cb.ax.tick_params(labelsize=7)
    marks = {"small": ("o", "#2a78d6"), "large": ("s", "#eb6f2c"), "flagship": ("D", "#16a37f")}
    xs = {"easy": 0, "medium": 1, "hard": 2}
    for k, (s, (mk, col)) in enumerate(marks.items()):
        d = meta[meta.price_tier == s].assign(x=lambda r: r.tier.map(xs) + (k - 1) * 0.09).sort_values("x")
        ax2.errorbar(d.x, d.delta, yerr=[d.delta - d.delta_lo, d.delta_hi - d.delta], marker=mk, color=col, ms=6,
                     lw=1.8, capsize=0, label=f"{s} ({ {'small': 7, 'large': 11, 'flagship': 2}[s]} models)")
    ax2.set_xticks([0, 1, 2], ["easy", "medium", "hard"])
    ax2.set_xlabel("flaw tier", fontsize=8)
    ax2.set_ylabel(r"margin $\Delta = H - F$ (95% CI)", fontsize=8)
    ax2.set_title("(b) Margin by size class and flaw tier", fontsize=9.5, pad=16)
    ax2.grid(axis="y", color="#e6e6e6")
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, fontsize=7, frameon=False)
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    import sys
    if "--figure-only" in sys.argv:
        dev = pd.read_csv(OUT / "developer_matrix_error.csv", index_col=0)
        figure(dev, None, FIG)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for rule in ("error", "author", "intersection", "union"):
        dev, per_dev, pairs = analyse(rule)
        dev.to_csv(OUT / f"developer_matrix_{rule}.csv")
        per_dev.to_csv(OUT / f"per_developer_{rule}.csv", index=False)
        pairs.to_csv(OUT / f"size_weights_pairs_{rule}.csv", index=False)
        M = dev.to_numpy(float)
        off = M[~np.eye(len(M), dtype=bool)]
        diag = np.diag(M)
        summary[rule] = {"dev_offdiag_mean": float(np.nanmean(off)), "dev_offdiag_min": float(np.nanmin(off)),
                         "dev_offdiag_max": float(np.nanmax(off)), "dev_diag_mean": float(np.nanmean(diag)),
                         "share_offdiag_above_0_8": float(np.nanmean(off > 0.8))}
        print(f"[{rule}] developer matrix: off-diagonal mean {np.nanmean(off):.3f} (min {np.nanmin(off):.2f}, "
              f"max {np.nanmax(off):.2f}, share > .80 {np.nanmean(off > 0.8):.2f}); diagonal mean {np.nanmean(diag):.3f}")
        print(per_dev.round(3).to_string(index=False))
        print(pairs.round(3).to_string(index=False))
        if rule == "error":
            figure(dev, pairs, FIG)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
