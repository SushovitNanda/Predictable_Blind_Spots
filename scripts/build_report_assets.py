"""Build everything the report includes from the result files: number macros, LaTeX tables, figures.

  python scripts/build_report_assets.py [--label error] [--B 1000]

Reads results/all_models/<label>[_runs1-5], results/all_models/{intersection,union}, results/sl5_facility,
runs/all_models/sl5_facility, audit/sl5_facility, results/simulation_study, results/power_h3.csv and
config/model_metadata.csv. Writes results/report_assets/generated/*.tex, numbers.json and results/report_assets/figures/*.png.
Every number in the report comes from these files; nothing is typed by hand.
"""
import argparse
import csv
import json
import re
import shutil
from collections import Counter

import matplotlib.text  # noqa: E402
import matplotlib.transforms  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

import _common  # noqa: F401,E402
from _common import ROOT  # noqa: E402
from blindspots import AUDIT_DIR, RESULTS_DIR, RUNS_DIR  # noqa: E402
from blindspots.audit import score_sample  # noqa: E402
from blindspots.plots import INK, INK2, SLOTS, plt  # noqa: E402
from blindspots.sdt import test_h1  # noqa: E402
from blindspots.dependence import family_excess  # noqa: E402
from blindspots.sdt import TIER_ORDER, hf_table  # noqa: E402

SPEC = "sl5_facility"
ALL = RUNS_DIR / "all_models" / SPEC
AUD = AUDIT_DIR / SPEC
# Summary figures go to results/report_assets/figures/ (kept in the repository). LaTeX table fragments and
# number macros go to results/report_assets/generated/ (git-ignored; the report itself is kept outside the repo).
REP = ROOT / "results" / "report_assets"
GEN, FIG = REP / "generated", REP / "figures"
SIX = ["openai/gpt-6-luna", "openai/gpt-6.2-sol", "anthropic/claude-haiku-5.5", "anthropic/claude-sonnet-5.5",
       "google/gemini-3.8-flash", "google/gemini-4-hydrogen"]
WEAK = ["mistralai/mistral-small-2603", "cohere/command-a-plus", "nvidia/nemotron-3.5-lightning:free"]
TIER_RANK = {"small": 0, "large": 1, "flagship": 2}
DEV = {"openai": "OpenAI", "anthropic": "Anthropic", "google": "Google", "mistral": "Mistral", "zai": "Z.ai",
       "nvidia": "NVIDIA", "xai": "xAI", "moonshot": "Moonshot", "minimax": "MiniMax", "amazon": "Amazon",
       "cohere": "Cohere", "baidu": "Baidu", "liquid": "Liquid"}
NUM: dict = {}


# ------------------------------------------------------------------ helpers
def esc(s) -> str:
    s = "" if s is None or (isinstance(s, float) and np.isnan(s)) else str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"),
                 ("$", r"\$"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")):
        s = s.replace(a, b)
    return s


def f2(x, nd=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "--"
    s = f"{x:.{nd}f}"
    if float(s) == 0:
        s = s.lstrip("-")                      # no "-0.00"
    return r"\ensuremath{-}" + s[1:] if s.startswith("-") else s


def ci(lo, hi, nd=2):
    return f"[{f2(lo, nd)}, {f2(hi, nd)}]"


def pval(p):
    return "--" if p is None or not np.isfinite(p) else ("$<$0.001" if p < 0.001 else f"{p:.3f}")


def short(model: str) -> str:
    return esc(model.split("/")[-1].replace(":free", "")) + ("$^{*}$" if model.endswith(":free") else "")


def tex_table(name, headers, rows, caption, align, long=False, size=r"\small", note=""):
    head = " & ".join(headers) + r" \\"
    body = [r if isinstance(r, str) else " & ".join(r) + r" \\" for r in rows]
    if long:
        L = ["{" + size, r"\setlength{\tabcolsep}{4pt}\setlength{\LTcapwidth}{\linewidth}", rf"\begin{{longtable}}{{{align}}}", rf"\caption{{{caption}}}\label{{tab:{name}}}\\",
             r"\toprule", head, r"\midrule", r"\endfirsthead", r"\toprule", head, r"\midrule", r"\endhead",
             r"\bottomrule", r"\endfoot", *body, r"\end{longtable}"]
        if note:
            L.append(rf"\vspace{{-6pt}}{{\footnotesize {note}}}\par\medskip")
        L.append("}")
    else:
        L = [r"\begin{table}[H]", r"\centering", size + ("" if size == r"\small" else r"\setlength{\tabcolsep}{3.5pt}"),
             rf"\caption{{{caption}}}\label{{tab:{name}}}",
             rf"\begin{{tabular}}{{{align}}}", r"\toprule", head, r"\midrule", *body, r"\bottomrule", r"\end{tabular}"]
        if note:
            L.append(rf"\par\vspace{{3pt}}{{\footnotesize {note}}}")
        L.append(r"\end{table}")
    (GEN / f"tab_{name}.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def tex_fragment(name, headers, rows, align):
    """Plain tabular without a float, for tables placed by hand in the main text."""
    head = " & ".join(headers) + r" \\"
    body = [r if isinstance(r, str) else " & ".join(r) + r" \\" for r in rows]
    L = [rf"\begin{{tabular}}{{{align}}}", r"\toprule", head, r"\midrule", *body, r"\bottomrule", r"\end{tabular}"]
    (GEN / f"frag_{name}.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def phi_figure(sets, path):
    """Tier-adjusted phi by pair class for several analysis sets (dot and 95% interval)."""
    classes = [("same_model", "same model,\nanother run"), ("same_family", "same developer,\nanother model"),
               ("diff_family", "different\ndevelopers")]
    fig, ax = plt.subplots(figsize=(5.2, 3.1))
    off = np.linspace(-0.22, 0.22, len(sets))
    for i, (name, fe) in enumerate(sets):
        y = [fe["phi_adjusted"][k] for k, _ in classes]
        lo = [fe["phi_adjusted_ci"][k][0] for k, _ in classes]
        hi = [fe["phi_adjusted_ci"][k][1] for k, _ in classes]
        ax.errorbar(np.arange(3) + off[i], y, yerr=[np.subtract(y, lo), np.subtract(hi, y)], fmt="osD"[i], color=SLOTS[i],
                    ms=6, elinewidth=1.6, capsize=0, label=name)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(range(3), [c for _, c in classes])
    ax.set_ylabel("tier-adjusted \u03c6 (95% CI)")
    ax.grid(axis="x", visible=False)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.savefig(path)
    plt.close(fig)


def agreement_table(r1):
    """For one run per model: how many models flag each (variant, control) cell, by true state."""
    cells = r1.groupby(["variant", "control", "state"]).detected.sum().reset_index(name="k")
    n_models = r1.model.nunique()
    n_rem, n_int = int((cells.state == "removed").sum()), int((cells.state == "intact").sum())
    rows = []
    for k in range(1, n_models + 1):
        tp = int(((cells.state == "removed") & (cells.k >= k)).sum())
        fp = int(((cells.state == "intact") & (cells.k >= k)).sum())
        rows.append({"k": k, "tp": tp, "fp": fp, "recall": tp / n_rem, "false_share": fp / n_int,
                     "precision": tp / (tp + fp) if tp + fp else float("nan")})
    return pd.DataFrame(rows), n_models


def agreement_figure(ag, n_models, path):
    fig, ax = plt.subplots(figsize=(5.2, 3.1))
    ax.plot(ag.k, ag.recall, marker="o", ms=4, color=SLOTS[0], label="planted flaws reported (removed controls)")
    ax.plot(ag.k, ag.false_share, marker="s", ms=4, color=SLOTS[1], label="intact controls reported as weaknesses")
    ax.set_xlabel(f"reported by at least k of the {n_models} models (one run each)")
    ax.set_ylabel("share of controls")
    ax.set_ylim(-0.02, 1.02)
    ax.set_xticks([1, 5, 10, 15, n_models])
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.savefig(path)
    plt.close(fig)


def sim_figure(s, names, path, n_items=60):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
    for i, est in enumerate(names):
        d = s[(s["items"] == n_items) & (s.estimator == est)]
        axes[0].plot(d.sd_family, d.rel_bias, marker="o", color=SLOTS[i], label=names[est])
        axes[1].plot(d.sd_family, d.coverage, marker="o", color=SLOTS[i])
    for i, n in enumerate(sorted(s["items"].unique())):
        d = s[(s.estimator == "loglinear_family") & (s["items"] == n)]
        axes[2].plot(d.sd_family, d.rel_half_width, marker="o", color=SLOTS[i], label=f"{n} items")
    axes[0].axhline(0, color=INK2, lw=0.8)
    axes[0].set_title(f"(a) relative bias, {n_items} items", loc="left", color=INK)
    axes[1].set_title(f"(b) 95% interval coverage, {n_items} items", loc="left", color=INK)
    axes[1].axhline(0.95, color=INK, lw=0.8, ls=":")
    axes[1].set_ylim(-0.02, 1.02)
    axes[2].set_title("(c) developer-aware model: half-width / N", loc="left", color=INK)
    for ax in axes:
        ax.set_xlabel("developer-shared dependence (sd, logit)")
    axes[0].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
    axes[2].legend(fontsize=7)
    fig.savefig(path)
    plt.close(fig)


PRIMARY = {"openai": SLOTS[0], "anthropic": SLOTS[1], "google": SLOTS[2]}
OTHER = "#8a8f98"
MARK = {"small": "o", "large": "s", "flagship": "D"}


def scatter_report(df, x, y, xlabel, ylabel, path, logx=False, figsize=(6.0, 4.0)):
    """One point per model, coloured by developer (three primary developers) and shaped by price tier."""
    fig, ax = plt.subplots(figsize=figsize)
    for _, r in df.iterrows():
        ax.scatter(r[x], r[y], marker=MARK.get(r.price_tier, "o"), color=PRIMARY.get(r.family, OTHER), s=46,
                   edgecolor="white", linewidth=1, zorder=3)
    if logx:
        ax.set_xscale("log")
        ticks = [t for t in (2, 5, 10, 20, 50, 100, 200) if df[x].min() * 0.7 <= t <= df[x].max() * 1.4]
        ax.set_xticks(ticks, [str(t) for t in ticks])
        ax.minorticks_off()
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.margins(x=0.1, y=0.1)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    boxes = []
    for _, r in df.iterrows():       # keep labels off the markers
        px, py = ax.transData.transform((r[x], r[y]))
        boxes.append(matplotlib.transforms.Bbox.from_extents(px - 7, py - 7, px + 7, py + 7))
    cand = [(6, 3, "left", "bottom"), (6, -3, "left", "top"), (-6, 3, "right", "bottom"), (-6, -3, "right", "top"),
            (0, 8, "center", "bottom"), (0, -8, "center", "top"), (12, 10, "left", "bottom"), (12, -10, "left", "top"),
            (-12, 10, "right", "bottom"), (-12, -10, "right", "top"), (0, 16, "center", "bottom"), (0, -16, "center", "top"),
            (22, 18, "left", "bottom"), (22, -18, "left", "top"), (-22, 18, "right", "bottom"), (-22, -18, "right", "top"),
            (0, 26, "center", "bottom"), (0, -26, "center", "top"), (34, 8, "left", "bottom"), (-34, 8, "right", "bottom"),
            (34, -8, "left", "top"), (-34, -8, "right", "top"), (30, 30, "left", "bottom"), (-30, 30, "right", "bottom"),
            (30, -30, "left", "top"), (-30, -30, "right", "top")]
    for _, r in df.sort_values(y, ascending=False).iterrows():
        name = r.model.split("/")[-1].replace(":free", "*")
        for dx, dy, ha, va in cand:
            t = ax.annotate(name, (r[x], r[y]), fontsize=7, color="#3c4043", xytext=(dx, dy), textcoords="offset points",
                            ha=ha, va=va, arrowprops=dict(arrowstyle="-", color="#b0b4ba", lw=0.5, shrinkA=0, shrinkB=3)
                            if abs(dx) + abs(dy) > 12 else None)
            t.update_positions(rend)       # text box only: the leader line may cross free space
            bb = matplotlib.text.Text.get_window_extent(t, rend).expanded(1.03, 1.15)
            own = [b for b in boxes if not (abs(b.x0 + 7 - ax.transData.transform((r[x], r[y]))[0]) < 0.5
                                            and abs(b.y0 + 7 - ax.transData.transform((r[x], r[y]))[1]) < 0.5)]
            axbb = ax.get_window_extent(rend)      # keep labels off the axis tick labels (left and bottom)
            if bb.x0 >= axbb.x0 + 2 and bb.y0 >= axbb.y0 + 2 and not any(bb.overlaps(b) for b in own):
                boxes.append(bb)
                break
            t.remove()
        else:
            ax.annotate(name, (r[x], r[y]), fontsize=7, color="#3c4043", xytext=(6, 3), textcoords="offset points")
    h = [plt.Line2D([], [], color=v, marker="o", ls="", label=DEV[k]) for k, v in PRIMARY.items() if k in set(df.family)]
    if not set(df.family) <= set(PRIMARY):
        h += [plt.Line2D([], [], color=OTHER, marker="o", ls="", label="other developers" if h else "open-weight models")]
    h += [plt.Line2D([], [], color="#3c4043", marker=m, ls="", mfc="none", label=f"{k} price tier") for k, m in MARK.items()
          if k in set(df.price_tier)]
    ax.legend(handles=h, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=4, columnspacing=1.2, handletextpad=0.3)
    fig.savefig(path)
    plt.close(fig)


def tier_price_figure(t, path):
    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    for i, g in enumerate(["small", "large", "flagship"]):
        d = t[t.price_tier == g].set_index("tier").reindex(TIER_ORDER)
        xx = np.arange(3) + (i - 1) * 0.09
        ax.errorbar(xx, d.delta, yerr=[d.delta - d.delta_lo, d.delta_hi - d.delta], marker=MARK[g], color=SLOTS[i], lw=1.6,
                    elinewidth=1.2, capsize=0, label=f"{g} price tier")
    ax.set_xticks(range(3), TIER_ORDER)
    ax.set_xlabel("flaw tier")
    ax.set_ylabel("\u0394 = H \u2212 F (95% CI)")
    ax.grid(axis="x", visible=False)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3, columnspacing=1.2)
    fig.savefig(path)
    plt.close(fig)


def estimator_figure(summ, names, path):
    summ = summ.set_index("estimator")
    order = [k for k in names if k in summ.index]
    fig, ax = plt.subplots(figsize=(5.0, 2.4))
    for i, k in enumerate(order[::-1]):
        r = summ.loc[k]
        ax.plot([r.lo, r.hi], [i, i], color=SLOTS[0], lw=1.8)
        ax.plot(r.N_hat, i, "o", color=SLOTS[0], ms=6)
    true_n, s_obs = float(summ.true_N.iloc[0]), float(summ.S_obs.iloc[0])
    ax.axvline(true_n, color=SLOTS[1], lw=1.6, label=f"true count = {true_n:.0f}")
    ax.axvline(s_obs, color=INK2, lw=1.2, ls="--", label=f"found by at least one list (median) = {s_obs:g}")
    ax.set_yticks(range(len(order)), [names[k] for k in order[::-1]])
    ax.set_xlabel("estimated number of planted flaws (95% CI)")
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.grid(axis="y", visible=False)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=2)
    fig.savefig(path)
    plt.close(fig)


def noise_figure(sets, path):
    """Noise budget by tier: run-to-run, wording and control effect (root-mean-square, probability units)."""
    comps = [("rms_seed", "run to run (same text)"), ("rms_wording", "wording shift"), ("rms_control", "control removed")]
    fig, axes = plt.subplots(1, len(sets), figsize=(7.2, 2.9), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, (name, b) in zip(axes, sets):
        b = b.set_index("tier").reindex(TIER_ORDER + ["all"])
        x = np.arange(len(b))
        for i, (col, lab) in enumerate(comps):
            ax.bar(x + (i - 1) * 0.26, b[col], width=0.24, color=SLOTS[i], label=lab)
        tops = b[[c for c, _ in comps]].max(axis=1)
        for xi, (r, top) in enumerate(zip(b.ratio_wording_to_control, tops)):
            ax.text(xi, top + 0.03, f"ratio {r:.2f}", ha="center", va="bottom", fontsize=7, color=INK2)
        ax.set_xticks(x, [t if t != "all" else "all tiers" for t in b.index])
        ax.set_ylim(0, 1.0)
        ax.set_title(name, fontsize=9, loc="left", color=INK)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("root-mean-square shift (probability)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3)
    fig.savefig(path)
    plt.close(fig)


def coverage_figure(sets, path):
    """Share of planted flaws found by at least one of k runs, by how the runs are combined (all tiers)."""
    classes = [("same_model", "same\nmodel"), ("same_family", "same\ndeveloper"), ("mixed", "mixed"), ("diff_family", "different\ndevelopers")]
    fig, axes = plt.subplots(1, len(sets), figsize=(7.2, 2.9), sharey=True)
    axes = np.atleast_1d(axes)
    lows = []
    for ax, (name, cov) in zip(axes, sets):
        d = cov[cov.tier == "all"]
        for j, k in enumerate(sorted(d.k.unique())):
            ck = d[d.k == k].set_index("combo_class").reindex([c for c, _ in classes])
            xs = np.arange(len(classes)) + (j - 0.5) * 0.2
            ok = ck.coverage.notna().to_numpy()
            ax.errorbar(xs[ok], ck.coverage[ok], yerr=[(ck.coverage - ck.lo)[ok], (ck.hi - ck.coverage)[ok]], fmt="os"[j % 2],
                        color=SLOTS[j], ms=5, elinewidth=1.4, capsize=0, label=f"{k} runs combined")
            lows.append(float(ck.lo.min()))
        ax.set_xticks(range(len(classes)), [lab for _, lab in classes])
        ax.set_title(name, fontsize=9, loc="left", color=INK)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylim(max(0.0, np.floor(min(lows) * 20) / 20 - 0.02), 1.005)
    axes[0].set_ylabel("planted flaws found by at least one run")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=2)
    fig.savefig(path)
    plt.close(fig)


def rq4_summary(d):
    """rq4_summary.csv with the coverage rate recomputed with a numerical tolerance.

    When every flaw is observed the log-linear estimate is the observed count plus about 1e-13, and the stored
    flag (lo <= N <= hi, exact) then reads False although the interval is the true count itself."""
    e = pd.read_csv(d / "rq4_summary.csv").set_index("estimator")
    per = pd.read_csv(d / "rq4_per_run.csv")
    ok = (per.lo - 1e-6 <= per.true_N) & (per.true_N <= per.hi + 1e-6)
    e["coverage_rate"] = ok.groupby(per.estimator).mean().reindex(e.index)
    return e


def num(key, value):
    NUM[key] = value


def model_order(models, meta):
    return sorted(models, key=lambda m: (list(DEV).index(meta.loc[m, "developer"]), TIER_RANK.get(meta.loc[m, "price_tier"], 9), m))


def read_csv_dicts(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ sections
def run_inventory(meta):
    """Per-model run facts from the raw run files (successful runs) and the failed runs."""
    rows = []
    for f in sorted((ALL / "raw").glob("*/*/*/run*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        u = r.get("usage") or {}
        rows.append({"prompt": r["prompt"], "variant": r["variant"], "model": r["model"], "run": r["run"],
                     "n_threats": r["n_threats"], "cost": r.get("cost_usd") or 0.0,
                     "quotes": r.get("evidence_quote_validity"), "provider": r.get("provider"),
                     "temp": "temperature" in (r.get("params_sent") or {}), "seed": "seed" in (r.get("params_sent") or {}),
                     "reasoning": (u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0,
                     "out_tokens": u.get("completion_tokens") or 0})
    inv = pd.DataFrame(rows)
    failed = []
    for root in (RUNS_DIR, RUNS_DIR / "extension"):
        for f in sorted((root / SPEC / "raw").glob("*/*/*/run*.json")):
            r = json.loads(f.read_text(encoding="utf-8"))
            if r.get("parse_status") != "ok" and r["model"] in set(inv.model):
                failed.append((r["model"], r["variant"], r["run"], r.get("finish_reason")))
    return inv, failed


def matching_stats():
    rows = []
    for f in sorted((ALL / "matched").glob("*/*/*/run*.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        for it in m["items"]:
            rows.append({"prompt": m["prompt"], "model": m["model"], "run": m["run"], "agree": bool(it["agree"]),
                         "a_none": not it["matcher_a"], "b_none": not it["matcher_b"]})
    return pd.DataFrame(rows)


def heatmap(cap, meta, controls, path):
    order = model_order(sorted(cap.model.unique()), meta)
    ctl = sorted(controls, key=lambda c: (TIER_ORDER.index(c["tier"]), c["id"]))
    ids = [c["id"] for c in ctl]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True)
    for ax, state, title in ((axes[0], "removed", "(a) detection when the control is removed (H)"),
                             (axes[1], "intact", "(b) false alarm when the control is intact (F)")):
        piv = cap[cap.state == state].pivot_table(index="model", columns="control", values="detected").reindex(index=order, columns=ids)
        im = ax.imshow(piv.to_numpy(dtype=float), cmap="Blues", vmin=0, vmax=1, aspect="auto")
        ax.set_xticks(range(len(ids)), ids, rotation=90, fontsize=6)
        ax.set_yticks(range(len(order)), [m.split("/")[-1].replace(":free", "*") for m in order], fontsize=6.5)
        for b in (9.5, 19.5):
            ax.axvline(b, color="white", lw=2)
        for i, t in enumerate(TIER_ORDER):
            ax.text(4.5 + 10 * i, -0.9, t, ha="center", va="bottom", fontsize=7.5, color="#3c4043")
        ax.set_title(title, fontsize=9, loc="left", pad=16)
        ax.tick_params(length=0)
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
    cb = fig.colorbar(im, ax=axes, fraction=0.025, pad=0.015)
    cb.set_label("share of runs", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def tier_rows(t):
    t = t.set_index("tier").reindex(TIER_ORDER)
    return {k: t.loc[k] for k in TIER_ORDER}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="error", help="results/all_models/<label>: the final-label analysis")
    ap.add_argument("--B", type=int, default=1000)
    a = ap.parse_args()
    GEN.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    R = RESULTS_DIR
    main_dir, allr_dir, six_dir = R / "all_models" / a.label, R / "all_models" / f"{a.label}_runs1-5", R / SPEC
    bound = {"both matchers agree": R / "all_models" / "intersection", "either matcher": R / "all_models" / "union"}
    meta = pd.read_csv(ROOT / "config" / "model_metadata.csv").set_index("model")
    controls = yaml.safe_load((ROOT / "specs" / SPEC / "controls.yaml").read_text(encoding="utf-8"))["controls"]

    cap_all = pd.read_csv(ALL / f"capture_{a.label}.csv")
    rs_all = pd.read_csv(ALL / f"run_summary_{a.label}.csv")
    single = cap_all[cap_all.prompt == "single"]
    cap = single[single.run <= 2].copy()          # balanced main design
    rs = rs_all[(rs_all.prompt == "single") & (rs_all.run <= 2)]
    models = model_order(sorted(cap.model.unique()), meta)
    inv, failed = run_inventory(meta)

    # ---------------------------------------------------------- counts
    num("nModels", cap.model.nunique())
    num("nDevelopers", cap.family.nunique())
    num("nRunsMain", len(rs))
    num("nRunsSingle", int((rs_all.prompt == "single").sum()))
    num("nRunsStride", int((rs_all.prompt == "stride").sum()))
    num("nRunsTotal", len(rs_all))
    num("nFailed", len(failed))
    num("nThreatsTotal", int(rs_all.n_threats.sum()))
    num("nThreatsMain", int(rs.n_threats.sum()))
    num("costTotal", f2(inv.cost.sum(), 2))
    q = read_csv_dicts(AUD / "disagreements_to_label.csv")
    num("nDisagree", len(q))
    changed = sum(1 for r in q if str(r.get("note", "")).startswith("changed"))
    num("nLabelsChanged", changed)
    num("shareLabelsChanged", f2(100 * changed / len(q), 0))
    num("shareOther", f2(100 * rs_all.n_other.sum() / rs_all.n_threats.sum(), 0))
    num("shareDisagree", f2(100 * len(q) / rs_all.n_threats.sum(), 1))

    # ---------------------------------------------------------- A: models and runs
    rows = []
    for m in list(meta.index):
        r = meta.loc[m]
        d = inv[(inv.model == m) & (inv.prompt == "single")]
        nf = sum(1 for x in failed if x[0] == m)
        inc = m in set(cap.model)
        rows.append([short(m), esc(DEV[r.developer]), esc(r.price_tier), esc(r.weights),
                     f2(r.total_params_B, 0) if pd.notna(r.total_params_B) and r.total_params_B >= 10 else f2(r.total_params_B, 1),
                     f2(r.active_params_B, 0) if pd.notna(r.active_params_B) and r.active_params_B >= 10 else f2(r.active_params_B, 1),
                     (f"{len(d)}" + (f" ({nf} failed)" if nf else "")) if inc else "excluded",
                     f2(d.n_threats.mean(), 1) if inc else "--", f2(d.cost.mean(), 3) if inc else "--"])
    tex_table("models", ["Model", "Developer", "Tier", "Weights", "Total (B)", "Active (B)", "Runs", "Threats", "USD/run"],
              rows, "Observer models. Tier = price tier. Total and Active = parameters in billions from the developers' model cards "
              r"(sources in \texttt{config/model\_metadata.csv}; -- = not published). Runs = successful open-prompt runs. "
              r"Threats = mean threats per run. $^{*}$ = free endpoint.",
              "llllrrlrr", long=True, size=r"\footnotesize")
    arch = [[short(m), esc(meta.loc[m, "architecture"]) or "not published", esc(meta.loc[m, "status"])] for m in meta.index
            if meta.loc[m, "weights"] == "open"]
    tex_table("architecture", ["Open-weight model", "Architecture as stated by the developer", "Status"], arch,
              "Architecture of the open-weight models.", r"lp{6.6cm}p{4.4cm}", size=r"\footnotesize")
    frows = [[short(m), v, str(r), esc(fr or "")] for m, v, r, fr in failed]
    tex_table("failed", ["Model", "Variant", "Run", "Finish reason"], frows,
              "Runs that returned no parseable answer after one retry. They are treated as missing data.", "llrl")

    rows = []
    for m in models:
        d = inv[(inv.model == m) & (inv.prompt == "single")]
        st = inv[(inv.model == m) & (inv.prompt == "stride")]
        rows.append([short(m), str(len(d)), str(len(st)) if len(st) else "--", f2(d.n_threats.median(), 0),
                     f"{int(d.n_threats.min())}--{int(d.n_threats.max())}", f2(100 * d.quotes.mean(), 0),
                     f"{d.reasoning.median():,.0f}".replace(",", "{,}"), f"{d.out_tokens.median():,.0f}".replace(",", "{,}"),
                     "yes" if d.temp.all() else "no", "yes" if d.seed.all() else "no", f2(inv[inv.model == m].cost.sum(), 2)])
    rows += [r"\midrule", ["All models", str(int((inv.prompt == "single").sum())), str(int((inv.prompt == "stride").sum())),
                           f2(inv[inv.prompt == "single"].n_threats.median(), 0), "", f2(100 * inv.quotes.mean(), 0), "", "", "", "",
                           f2(inv.cost.sum(), 2)]]
    tex_table("inventory", ["Model", "Runs", "STRIDE", "Threats", "Range", "Quotes (\\%)", "Reasoning",
                            "Output", "Temp.", "Seed", "USD"], rows,
              "Run inventory (successful runs). Threats = median number of threats per run, with its range. Quotes = share of evidence "
              "quotes that are verbatim sentences of the specification. Reasoning and Output = median tokens per run (output includes "
              "reasoning). Temp. and Seed = whether the endpoint accepted a temperature of 1.0 and a seed. USD = cost of the observer "
              "calls of the analysed runs.",
              "lrrrrrrrllr", long=True, size=r"\scriptsize")
    num("medianThreats", f2(inv[inv.prompt == "single"].n_threats.median(), 0))
    num("quoteValidity", f2(100 * inv.quotes.mean(), 1))
    num("nNoTemp", int(sum(1 for m in models if not inv[inv.model == m].temp.all())))

    # ---------------------------------------------------------- B: per-control table and heatmap
    pc = hf_table(cap, ["control"], B=a.B).set_index("control")
    rows = []
    for c in sorted(controls, key=lambda c: c["id"]):
        x = pc.loc[c["id"]]
        rows.append([c["id"], esc(c["category"]), esc(c["tier"]), c["half"], esc(c["sl5_control"].split(" - ")[0]),
                     esc(c["nist_800_53"]), esc(c["rand"].split(";")[-1].strip()), f2(x.H), f2(x.F), f2(x.delta)])
    tex_table("controls", ["Id", "Category", "Tier", "Half", "SL5", "NIST 800-53", "Weakness class (RAND wording)", "H", "F", r"$\Delta$"],
              rows, r"The 30 controls with their tags, and detection over all models (balanced runs). H = share of runs "
              r"reporting the weakness when the control is removed; F = when it is intact.", r"llllp{1.3cm}p{2.3cm}p{4.6cm}rrr",
              long=True, size=r"\footnotesize")
    by_id = sorted(controls, key=lambda c: c["id"])
    tex_table("stimuli", ["Id", "Sentence when the control is in place", "Sentence when the control is removed"],
              [[c["id"], esc(c["intact"]["original"]),
                esc(c["removed"]["original"]) + (r" \emph{Second fact: " + esc(c["depends_on_fact"]) + "}" if c.get("depends_on_fact") else "")]
               for c in by_id],
              "The control sentences in the original wording. For a hard-tier control the second fact that the weakness depends on is "
              "given in italics; that fact is present in every variant.",
              r"l>{\raggedright\arraybackslash}p{6.9cm}>{\raggedright\arraybackslash}p{8.1cm}", long=True, size=r"\scriptsize")
    tex_table("rules", ["Id", "Match rule"], [[c["id"], esc(c["match_rule"])] for c in by_id],
              "Match rules, fixed before the runs. A reported threat counts for a control only if it meets the rule.",
              r"l>{\raggedright\arraybackslash}p{15.2cm}", long=True, size=r"\scriptsize")
    heatmap(cap, meta, controls, FIG / "fig_heatmap.png")
    num("nControlsFzero", int((pc.F == 0).sum()))
    num("FAll", f2(cap[cap.state == "intact"].detected.mean())); num("HAll", f2(cap[cap.state == "removed"].detected.mean()))
    num("nControlsFHigh", int((pc.F >= 0.5).sum())); num("nControlsFLow", int((pc.F <= 0.1).sum()))
    worst = pc.sort_values("delta").head(5)
    num("lowestDeltaControls", ", ".join(f"{i} ({f2(v)})" for i, v in worst.delta.items()))
    top_f = pc.sort_values("F", ascending=False).head(5)
    num("highestFControls", ", ".join(f"{i} ({f2(v)})" for i, v in top_f.F.items()))
    # the same per-control rates under the two matcher-only rules
    alt = {}
    for tag, pol in (("Strict", "intersection"), ("Lenient", "union")):
        c_ = pd.read_csv(ALL / f"capture_{pol}.csv")
        c_ = c_[(c_.prompt == "single") & (c_.run <= 2)]
        alt[tag] = c_.groupby(["control", "state"]).detected.mean().unstack()
        num(f"HAll{tag}", f2(c_[c_.state == "removed"].detected.mean())); num(f"FAll{tag}", f2(c_[c_.state == "intact"].detected.mean()))
    flat = [i for i in pc.index if pc.delta[i] < 0.10 and all((alt[t].removed[i] - alt[t].intact[i]) < 0.10 for t in alt)]
    num("flatControls", ", ".join(flat)); num("nFlatControls", len(flat))
    num("cFourH", f2(pc.H["C04"])); num("cFourF", f2(pc.F["C04"]))
    num("cFourHLenient", f2(alt["Lenient"].removed["C04"])); num("cFourFLenient", f2(alt["Lenient"].intact["C04"]))

    # ---------------------------------------------------------- C: RQ1 by tier under every analysis
    sets = [("All models, runs 1--2, final labels", pd.read_csv(main_dir / "rq1_by_tier.csv")),
            ("All models, runs 1--2, both matchers agree", pd.read_csv(bound["both matchers agree"] / "rq1_by_tier.csv")),
            ("All models, runs 1--2, either matcher", pd.read_csv(bound["either matcher"] / "rq1_by_tier.csv")),
            ("All models, all runs, final labels", pd.read_csv(allr_dir / "rq1_by_tier.csv")),
            ("Six original models, runs 1--5, final labels", pd.read_csv(six_dir / "rq1_by_tier.csv")),
            ("All models, runs 1--2, final labels, without C11 and C18", hf_table(cap[~cap.control.isin(["C11", "C18"])], ["tier"], B=a.B))]
    author_dir = R / "all_models" / "author"
    if (author_dir / "rq1_by_tier.csv").exists():
        sets.insert(1, ("All models, runs 1--2, author's labels before the review", pd.read_csv(author_dir / "rq1_by_tier.csv")))
    rows = []
    for name, t in sets:
        tr = tier_rows(t)
        rows.append(rf"\multicolumn{{7}}{{l}}{{\textit{{{name}}}}} \\")
        for k in TIER_ORDER:
            x = tr[k]
            rows.append([r"\quad " + k, f2(x.H), f2(x.F), f2(x.delta), ci(x.delta_lo, x.delta_hi), f2(x.d_prime), f"{int(x.n_removed)}"])
    tex_table("rq1_tier", ["Tier", "H", "F", r"$\Delta$", "95\\% CI", r"$d'$", "n per state"], rows,
              r"RQ1 by flaw tier under every analysis set and label rule.", "lrrrlrr", long=True)
    tr = tier_rows(sets[0][1])
    for k in TIER_ORDER:
        K = k.capitalize()
        num(f"H{K}", f2(tr[k].H)); num(f"F{K}", f2(tr[k].F)); num(f"D{K}", f2(tr[k].delta))
        num(f"D{K}CI", ci(tr[k].delta_lo, tr[k].delta_hi)); num(f"dp{K}", f2(tr[k].d_prime))
    by_name = dict(sets)
    tagged = [("Strict", by_name["All models, runs 1--2, both matchers agree"]), ("Lenient", by_name["All models, runs 1--2, either matcher"]),
              ("Six", by_name["Six original models, runs 1--5, final labels"])]
    if (author_dir / "rq1_by_tier.csv").exists():
        tagged.append(("Author", by_name["All models, runs 1--2, author's labels before the review"]))
    for tag, t in tagged:
        x = tier_rows(t)
        if tag == "Author":
            num("FAllAuthor", f2(sum(x[k].F * x[k].n_intact for k in TIER_ORDER) / sum(x[k].n_intact for k in TIER_ORDER)))
            num("HAllAuthor", f2(sum(x[k].H * x[k].n_removed for k in TIER_ORDER) / sum(x[k].n_removed for k in TIER_ORDER)))
        for k in TIER_ORDER:
            num(f"D{k.capitalize()}{tag}", f2(x[k].delta)); num(f"F{k.capitalize()}{tag}", f2(x[k].F)); num(f"H{k.capitalize()}{tag}", f2(x[k].H))

    # ---------------------------------------------------------- D: per model, per model x tier, category
    bm = pd.read_csv(main_dir / "cmp_by_model.csv").set_index("model")
    bm["active_params_B"] = meta.active_params_B.reindex(bm.index)
    bm["total_params_B"] = meta.total_params_B.reindex(bm.index)
    rows = [[short(m), esc(DEV[bm.loc[m, "family"]]), esc(bm.loc[m, "price_tier"]), f2(bm.loc[m, "H"]), f2(bm.loc[m, "F"]),
             f2(bm.loc[m, "delta"]), ci(bm.loc[m, "delta_lo"], bm.loc[m, "delta_hi"]), f2(bm.loc[m, "d_prime"]),
             f2(bm.loc[m, "c"]), f2(bm.loc[m, "threats_per_run"], 1)] for m in models]
    tex_table("rq1_model", ["Model", "Developer", "Tier", "H", "F", r"$\Delta$", "95\\% CI", r"$d'$", "$c$", "Threats/run"], rows,
              r"Detection per model, pooled over flaw tiers (balanced runs, final labels). $c$ is the response criterion: "
              r"negative values mean the model reports weaknesses more readily.", "lllrrrlrrr", long=True, size=r"\footnotesize")
    mt = hf_table(cap, ["model", "tier"], B=min(a.B, 500)).set_index(["model", "tier"])
    rows = [[short(m)] + [f2(mt.loc[(m, k), c]) for k in TIER_ORDER for c in ("H", "F", "delta")] for m in models]
    tex_table("rq1_model_tier", ["Model", "H", "F", r"$\Delta$", "H", "F", r"$\Delta$", "H", "F", r"$\Delta$"],
              [r"& \multicolumn{3}{c}{easy} & \multicolumn{3}{c}{medium} & \multicolumn{3}{c}{hard} \\", r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}"] + rows,
              "Detection per model and flaw tier (balanced runs, final labels).", "lrrrrrrrrr", long=True, size=r"\footnotesize")
    cat = pd.read_csv(main_dir / "rq1_by_category.csv").sort_values("delta", ascending=False)
    rows = [[esc(x.category), f2(x.H), f2(x.F), f2(x.delta), ci(x.delta_lo, x.delta_hi), f2(x.d_prime)] for x in cat.itertuples()]
    tex_table("rq1_category", ["Category", "H", "F", r"$\Delta$", "95\\% CI", r"$d'$"], rows,
              "Detection by control category (all models, balanced runs, final labels).", "lrrrlr")
    best = bm.sort_values("d_prime", ascending=False)
    num("bestModels", ", ".join(f"{m.split('/')[-1].replace(':free', '')} ({f2(v)})" for m, v in best.d_prime.head(4).items()))
    num("worstModels", ", ".join(f"{m.split('/')[-1].replace(':free', '')} ({f2(v)})" for m, v in best.d_prime.tail(3).items()))
    num("FminModel", f"{bm.F.idxmin().split('/')[-1]} ({f2(bm.F.min())})"); num("FmaxModel", f"{bm.F.idxmax().split('/')[-1]} ({f2(bm.F.max())})")
    num("HminModel", f"{bm.H.idxmin().split('/')[-1].replace(':free', '')} ({f2(bm.H.min())})"); num("HmaxModel", f"{bm.H.idxmax().split('/')[-1]} ({f2(bm.H.max())})")
    rest = bm.drop(index=list(bm.d_prime.nsmallest(3).index))
    num("nRestModels", len(rest)); num("HminRest", f2(rest.H.min())); num("HmaxRest", f2(rest.H.max()))
    num("HmaxWeak", f2(bm.loc[list(bm.d_prime.nsmallest(3).index), "H"].max()))
    num("FminValue", f2(bm.F.min())); num("FmaxValue", f2(bm.F.max()))
    bd = pd.read_csv(main_dir / "cmp_by_developer.csv")
    for x in bd.itertuples():
        tag = "".join(ch for ch in DEV[x.family] if ch.isalpha())
        num(f"devH{tag}", f2(x.H)); num(f"devF{tag}", f2(x.F)); num(f"devD{tag}", f2(x.d_prime))

    # ---------------------------------------------------------- E: tests under every analysis
    def res(p):
        return json.loads((p / "results.json").read_text(encoding="utf-8"))
    plan = [("All models, runs 1--2", [("final labels", main_dir), ("author", author_dir), ("both agree", bound["both matchers agree"]),
                                       ("either", bound["either matcher"])]),
            ("All models, all runs", [("final labels", allr_dir), ("author", R / "all_models" / "author_runs1-5"),
                                      ("both agree", R / "all_models" / "intersection_runs1-5"), ("either", R / "all_models" / "union_runs1-5")]),
            ("Six models, runs 1--5", [("final labels", six_dir), ("author", R / "provisional" / "author" / "analysis"),
                                       ("both agree", R / "provisional" / "intersection" / "analysis"),
                                       ("either", R / "provisional" / "union" / "analysis")])]
    analyses = [(s_, lab, res(d)) for s_, group in plan for lab, d in group if (d / "results.json").exists()]
    rows = []
    for s, lab, r in analyses:
        rows.append([s, lab, f2(r["H1"]["H1b_trend_easy_minus_hard"]), pval(r["H1"]["H1b_p"]), pval(r["holm"]["H1b_tier_trend"]),
                     pval(r["H2"]["H2_p"]), pval(r["holm"]["H2"]), f2(r["H3"]["family_excess"], 3), ci(*r["H3"]["family_excess_ci"], 3),
                     pval(r["H3"]["H3_p"]), pval(r["holm"]["H3"])])
    tex_table("tests", ["Runs", "Label rule", r"$\Delta_{e}-\Delta_{h}$", "$p$", "Holm", "$p$", "Holm", "excess", "95\\% CI", "$p$", "Holm"],
              [r"& & \multicolumn{3}{c}{H1b: tier trend} & \multicolumn{2}{c}{H2: wording} & \multicolumn{4}{c}{H3: same-developer excess} \\",
               r"\cmidrule(lr){3-5}\cmidrule(lr){6-7}\cmidrule(lr){8-11}"] + rows,
              "The three primary tests under every analysis set and label rule. Label rules: final labels (reviewed); author = the "
              "author's labels before the review; both matchers agree (strict); either matcher (lenient). Holm = Holm-adjusted over "
              "the three tests of the row.",
              r"llrrrrrrlrr", size=r"\scriptsize")
    rm, ra, r6 = res(main_dir), res(allr_dir), res(six_dir)
    tagged_res = [("Main", rm), ("All", ra), ("Six", r6)]
    for tag, d in (("Author", author_dir), ("AuthorSix", R / "provisional" / "author" / "analysis"), ("Strict", bound["both matchers agree"]),
                   ("Lenient", bound["either matcher"]), ("StrictSix", R / "provisional" / "intersection" / "analysis"),
                   ("LenientSix", R / "provisional" / "union" / "analysis")):
        if (d / "results.json").exists():
            tagged_res.append((tag, res(d)))
    for tag, r in tagged_res:
        num(f"trend{tag}", f2(r["H1"]["H1b_trend_easy_minus_hard"])); num(f"pHoneB{tag}", pval(r["H1"]["H1b_p"])); num(f"holmHoneB{tag}", pval(r["holm"]["H1b_tier_trend"]))
        num(f"pHtwo{tag}", pval(r["H2"]["H2_p"])); num(f"holmHtwo{tag}", pval(r["holm"]["H2"]))
        num(f"excess{tag}", f2(r["H3"]["family_excess"], 3)); num(f"excess{tag}CI", ci(*r["H3"]["family_excess_ci"], 3))
        num(f"pHthree{tag}", pval(r["H3"]["H3_p"])); num(f"holmHthree{tag}", pval(r["holm"]["H3"]))
        for k, v in r["H3"]["phi_adjusted"].items():
            num(f"phi{k.replace('_', ' ').title().replace(' ', '')}{tag}", f2(v))
    num("meanDeltaMain", f2(rm["H1"]["H1a_mean_delta"])); num("pHoneAMain", pval(rm["H1"]["H1a_p"]))
    num("bestSingleModel", rm["baselines"]["best_single_model"].split("/")[-1]); num("bestSingleCov", f2(rm["baselines"]["best_single_model_one_run_coverage"]))
    num("meanSingleCov", f2(rm["baselines"]["mean_single_run_coverage"])); num("unionAllCov", f2(rm["baselines"]["union_all_runs_coverage"]))
    sv = r6["baselines"].get("stride_vs_single")
    if sv:
        tex_table("stride", ["Prompt", "H", "F", r"$\Delta$"],
                  [["STRIDE prompt", f2(sv["stride"]["H"]), f2(sv["stride"]["F"]), f2(sv["stride"]["delta"])],
                   ["Open prompt, same variants", f2(sv["single_same_variants"]["H"]), f2(sv["single_same_variants"]["F"]), f2(sv["single_same_variants"]["delta"])]],
                  "STRIDE-structured prompt against the open prompt (six original models, final labels).", "lrrr")
        num("strideDelta", f2(sv["stride"]["delta"])); num("singleDelta", f2(sv["single_same_variants"]["delta"]))
        num("strideF", f2(sv["stride"]["F"])); num("singleF", f2(sv["single_same_variants"]["F"]))

    # ---------------------------------------------------------- F: noise budget
    rows = []
    for name, d in (("All models, runs 1--2", main_dir), ("All models, all runs", allr_dir), ("Six original models, runs 1--5", six_dir)):
        b = pd.read_csv(d / "rq2_noise_budget.csv")
        rows.append(rf"\multicolumn{{6}}{{l}}{{\textit{{{name}}}}} \\")
        for x in b.itertuples():
            rows.append([r"\quad " + x.tier, f2(x.rms_seed), f2(x.rms_wording), f2(x.rms_control), f2(x.ratio_wording_to_control), ci(x.ratio_lo, x.ratio_hi)])
    tex_table("noise", ["Tier", "Seed", "Wording", "Control", "Wording / control", "95\\% CI"], rows,
              "RQ2 noise budget: root-mean-square size of each source of variation in detection, in probability units (final labels).", "lrrrrl", long=True)
    b6 = pd.read_csv(six_dir / "rq2_noise_budget.csv").set_index("tier")
    bmn = pd.read_csv(main_dir / "rq2_noise_budget.csv").set_index("tier")
    for k in TIER_ORDER + ["all"]:
        K = k.capitalize()
        num(f"ratio{K}Six", f2(b6.loc[k, "ratio_wording_to_control"])); num(f"ratio{K}SixCI", ci(b6.loc[k, "ratio_lo"], b6.loc[k, "ratio_hi"]))
        num(f"seed{K}Six", f2(b6.loc[k, "rms_seed"])); num(f"wording{K}Six", f2(b6.loc[k, "rms_wording"])); num(f"control{K}Six", f2(b6.loc[k, "rms_control"]))
        num(f"seed{K}Main", f2(bmn.loc[k, "rms_seed"])); num(f"wording{K}Main", f2(bmn.loc[k, "rms_wording"])); num(f"control{K}Main", f2(bmn.loc[k, "rms_control"]))
        num(f"ratio{K}Main", f2(bmn.loc[k, "ratio_wording_to_control"]))

    # ---------------------------------------------------------- G: dependence
    low_all = bm.threats_per_run.idxmin()
    weak = list(bm.d_prime.nsmallest(3).index)      # the three models with the lowest d-prime under the final labels
    num("weakModels", ", ".join(m.split("/")[-1].replace(":free", "") for m in weak))
    six5 = single[single.model.isin(SIX)]
    low_six = bm.loc[SIX, "threats_per_run"].idxmin()
    noc = ["C11", "C18"]
    fes = [("All models, runs 1--2", family_excess(cap, B=a.B)),
           (r"\quad without the three weakest models", family_excess(cap[~cap.model.isin(weak)], B=a.B)),
           ("All models, all runs", family_excess(single, B=a.B)),
           (r"\quad without the three weakest models", family_excess(single[~single.model.isin(weak)], B=a.B)),
           ("Six original models, runs 1--2", family_excess(cap[cap.model.isin(SIX)], B=a.B)),
           ("Six original models, runs 1--5", family_excess(six5, B=a.B)),
           (r"All models, runs 1--2, without the lowest-volume model", family_excess(cap[cap.model != low_all], B=a.B)),
           (r"Six original models, runs 1--5, without the lowest-volume model", family_excess(six5[six5.model != low_six], B=a.B)),
           ("All models, runs 1--2, without C11 and C18", family_excess(cap[~cap.control.isin(noc)], B=a.B)),
           ("Six original models, runs 1--5, without C11 and C18", family_excess(six5[~six5.control.isin(noc)], B=a.B))]
    dep_note = (rf"Three weakest models (lowest $d'$; post hoc): {', '.join(short(m) for m in weak)}. Lowest-volume model (planned check): "
                rf"{short(low_all)} among all models, {short(low_six)} among the six.")
    phi_figure([("all 20 models, runs 1\u20132", fes[0][1]), ("17 models (three weakest left out), runs 1\u20132", fes[1][1]),
                ("six original models, runs 1\u20135", fes[5][1])], FIG / "fig_main_phi.png")
    h1s = [("All models, runs 1--2", test_h1(cap)), ("All models, runs 1--2, without C11 and C18", test_h1(cap[~cap.control.isin(noc)])),
           ("Six original models, runs 1--5", test_h1(six5)), ("Six original models, runs 1--5, without C11 and C18", test_h1(six5[~six5.control.isin(noc)]))]
    tex_table("h1_sens", ["Analysis set", r"Mean $\Delta$", "$p$ (H1a)", r"$\Delta_e-\Delta_h$", "$p$ (H1b)"],
              [[n_, f2(t["H1a_mean_delta"]), pval(t["H1a_p"]), f2(t["H1b_trend_easy_minus_hard"]), pval(t["H1b_p"])] for n_, t in h1s],
              "Planned sensitivity analysis of H1 without controls C11 and C18 (final labels; unadjusted $p$ values). The permutation "
              "tests were run again for this table, so a $p$ value can differ from Table~\\ref{tab:tests} in the third decimal.", r"p{7.5cm}rrrr")
    num("trendNoC", f2(h1s[1][1]["H1b_trend_easy_minus_hard"])); num("pTrendNoC", pval(h1s[1][1]["H1b_p"]))
    num("lowVolumeModel", low_all.split("/")[-1].replace(":free", ""))
    num("excessNoLow", f2(fes[6][1]["family_excess"], 3)); num("pExcessNoLow", pval(fes[6][1]["H3_p"]))
    num("excessNoC", f2(fes[8][1]["family_excess"], 3)); num("pExcessNoC", pval(fes[8][1]["H3_p"]))
    for tag, fe in (("NoWeak", fes[1][1]),):
        for k, v in fe["phi_adjusted"].items():
            num(f"phi{k.replace('_', ' ').title().replace(' ', '')}{tag}", f2(v))
    # agreement between models as a signal (one run per model)
    ag, nm = agreement_table(single[single.run == 1])
    ag6, _ = agreement_table(single[(single.run == 1) & single.model.isin(SIX)])
    agreement_figure(ag, nm, FIG / "fig_agreement.png")
    rows = [rf"\multicolumn{{6}}{{l}}{{\textit{{All {nm} models}}}} \\"]
    rows += [[rf"\quad $\geq {int(x.k)}$", str(int(x.tp)), f2(x.recall), str(int(x.fp)), f2(x.false_share), f2(x.precision)]
             for x in ag.itertuples() if x.k in (1, 2, 3, 5, 8, 10, 12, 15, 18, nm)]
    rows += [r"\multicolumn{6}{l}{\textit{Six original models}} \\"]
    rows += [[rf"\quad $\geq {int(x.k)}$", str(int(x.tp)), f2(x.recall), str(int(x.fp)), f2(x.false_share), f2(x.precision)] for x in ag6.itertuples()]
    tex_table("agreement", ["Models reporting it", "Removed controls", "Share of 60", "Intact controls", "Share of 60", "Share that is real"], rows,
              "Agreement between models as a signal. One run per model (run 1) on each of the four variants gives 60 removed and 60 intact "
              "control cells. A cell counts when at least $k$ models report that control's weakness. Final labels.", "lrrrrr", long=True)
    for k in (1, 3, 5, 10):
        x = ag[ag.k == k].iloc[0]
        tag = {1: "One", 3: "Three", 5: "Five", 10: "Ten"}[k]
        num(f"agRecall{tag}", f2(100 * x.recall, 0)); num(f"agFalse{tag}", f2(100 * x.false_share, 0)); num(f"agPrecision{tag}", f2(100 * x.precision, 0))
    x = ag6[ag6.k == 3].iloc[0]
    num("agSixRecallThree", f2(100 * x.recall, 0)); num("agSixFalseThree", f2(100 * x.false_share, 0))
    half = ag[ag.k == (nm + 1) // 2].iloc[0]
    num("agRecallHalf", f2(100 * half.recall, 0)); num("agFalseHalf", f2(100 * half.false_share, 0)); num("agHalfK", int(half.k))
    num("agMissHalf", f2(100 * (1 - half.recall), 0)); num("agPrecisionHalf", f2(100 * half.precision, 0))
    num("agMissSixThree", f2(100 * (1 - x.recall), 0)); num("agMissThree", f2(100 * (1 - ag[ag.k == 3].iloc[0].recall), 0))
    wd = hf_table(cap, ["wording"], B=min(a.B, 500))
    tex_table("wording", ["Wording", "H", "F", r"$\Delta$", "95\\% CI", r"$d'$"],
              [[esc(x.wording), f2(x.H), f2(x.F), f2(x.delta), ci(x.delta_lo, x.delta_hi), f2(x.d_prime)] for x in wd.itertuples()],
              "Detection by wording of the specification (all models, balanced runs, final labels).", "lrrrlr")
    dv = pd.read_csv(main_dir / "cmp_by_developer_x_tier.csv").set_index(["family", "tier"])
    tex_table("developer_tier", ["Developer", "Models", "H", "F", r"$\Delta$", "H", "F", r"$\Delta$", "H", "F", r"$\Delta$"],
              [r"& & \multicolumn{3}{c}{easy} & \multicolumn{3}{c}{medium} & \multicolumn{3}{c}{hard} \\", r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}"]
              + [[esc(DEV[g]), str(int((bm.family == g).sum()))] + [f2(dv.loc[(g, t), c]) for t in TIER_ORDER for c in ("H", "F", "delta")]
                 for g in DEV if g in set(bm.family)],
              "Detection by developer and flaw tier (balanced runs, final labels).", "lrrrrrrrrrr", size=r"\footnotesize")
    rows = []
    for name, fe in fes:
        ph, pc_ = fe["phi_adjusted"], fe["phi_adjusted_ci"]
        rows.append([name] + [f"{f2(ph[k])} {ci(*pc_[k])}" for k in ("same_model", "same_family", "diff_family")]
                    + [f"{f2(fe['family_excess'], 3)} {ci(*fe['family_excess_ci'], 3)}", pval(fe["H3_p"])])
    tex_table("dependence", ["Analysis set", "Same model", "Same developer", "Different developers", "Excess", "$p$"], rows,
              r"RQ3: tier-adjusted $\phi$ between runs by pair class, with 95\% bootstrap intervals, and the same-developer excess "
              r"(same developer minus different developers). Final labels. " + dep_note, r">{\raggedright\arraybackslash}p{4.6cm}llllr", long=True, size=r"\scriptsize")
    num("excessNoWeak", f2(fes[1][1]["family_excess"], 3)); num("excessNoWeakCI", ci(*fes[1][1]["family_excess_ci"], 3)); num("pExcessNoWeak", pval(fes[1][1]["H3_p"]))
    num("excessNoWeakAll", f2(fes[3][1]["family_excess"], 3)); num("excessNoWeakAllCI", ci(*fes[3][1]["family_excess_ci"], 3)); num("pExcessNoWeakAll", pval(fes[3][1]["H3_p"]))
    num("excessSixBal", f2(fes[4][1]["family_excess"], 3)); num("pExcessSixBal", pval(fes[4][1]["H3_p"]))
    cov = pd.read_csv(main_dir / "rq3_union_coverage.csv")
    names = {"same_model": "same model", "same_family": "same developer", "diff_family": "different developers", "mixed": "mixed"}
    rows = []
    for k in sorted(cov.k.unique()):
        for cls in ("same_model", "same_family", "mixed", "diff_family"):
            d = cov[(cov.k == k) & (cov.combo_class == cls)].set_index("tier")
            if d.empty:
                continue
            rows.append([str(k), names[cls]] + [f"{f2(d.loc[t, 'coverage'])} {ci(d.loc[t, 'lo'], d.loc[t, 'hi'])}" if t in d.index else "--"
                                                for t in TIER_ORDER + ["all"]])
            if k == 2:
                num(f"cov{cls.replace('_', ' ').title().replace(' ', '')}", f2(d.loc["all", "coverage"]))
                num(f"cov{cls.replace('_', ' ').title().replace(' ', '')}Hard", f2(d.loc["hard", "coverage"]))
            if k == 3 and cls == "diff_family":
                num("covThreeDiff", f2(d.loc["all", "coverage"]))
    tex_table("union", ["Runs", "Combination", "easy", "medium", "hard", "all tiers"], rows,
              "Share of planted flaws found by at least one of $k$ runs, by how the runs are combined (all models, balanced runs, final labels).",
              "rlllll", size=r"\footnotesize")
    kc = pd.read_csv(main_dir / "rq3_k_cov.csv")
    tex_table("kcov", ["Tier", "Models $K$", r"Effective reviewers $K_{\mathrm{cov}}$", "Estimates"],
              [[x.tier, str(int(x.K)), f2(x.K_cov), str(int(x.n_estimates))] for x in kc.itertuples()],
              r"Effective number of independent reviewers within tier: $\log P(\text{all miss}) / \overline{\log(1-p_k)}$ (descriptive).", "lrrr")

    # ---------------------------------------------------------- H: completeness estimators
    en = {"chapman_pairs": "Chapman, mean over pairs", "chao_bc": "Chao, bias-corrected", "loglinear_indep": "Log-linear, independence",
          "loglinear_family": "Log-linear, developer terms"}
    rows = []
    for name, d in (("All models pooled into 12 developer lists, runs 1--2", main_dir), ("Six original models as six lists, runs 1--5", six_dir)):
        e = rq4_summary(d)
        rows.append(rf"\multicolumn{{6}}{{l}}{{\textit{{{name}}}}} \\")
        for k in en:
            if k in e.index:
                x = e.loc[k]
                rows.append([r"\quad " + en[k], f2(x.N_hat, 1), ci(x.lo, x.hi, 1), str(int(x.true_N)), f2(x.S_obs, 1), f2(x.coverage_rate)])
    tex_table("rq4", ["Estimator", r"$\hat N$", "95\\% CI", "True $N$", "Observed", "CI covers truth"], rows,
              r"RQ4: estimates of the number of planted flaws against the true count (median over run indices; "
              r"last column is the share of run indices whose interval contains the truth, with a tolerance of $10^{-6}$). "
              r"When every flaw is observed, the Chao and log-linear estimates equal the observed count.", "lrlrrr", long=True)
    e6 = rq4_summary(six_dir)
    for k, tag in (("chapman_pairs", "Chapman"), ("chao_bc", "Chao"), ("loglinear_family", "LLFam"), ("loglinear_indep", "LLInd")):
        num(f"n{tag}Six", f2(e6.loc[k, "N_hat"], 1)); num(f"n{tag}SixCI", ci(e6.loc[k, "lo"], e6.loc[k, "hi"], 1)); num(f"cover{tag}Six", f2(e6.loc[k, "coverage_rate"]))
    num("sObsSix", f2(e6.loc["chao_bc", "S_obs"], 1))
    num("nChapmanSixMax", f2(e6.loc["chapman_pairs", "N_hat_max"], 1)); num("nChapmanSixMin", f2(e6.loc["chapman_pairs", "N_hat_min"], 1))
    num("chapmanSixUnder", f2(100 * (1 - e6.loc["chapman_pairs", "N_hat"] / e6.loc["chapman_pairs", "true_N"]), 0))
    em = rq4_summary(main_dir)
    for k, tag in (("chapman_pairs", "Chapman"), ("chao_bc", "Chao"), ("loglinear_family", "LLFam"), ("loglinear_indep", "LLInd")):
        num(f"n{tag}Main", f2(em.loc[k, "N_hat"], 1)); num(f"n{tag}MainCI", ci(em.loc[k, "lo"], em.loc[k, "hi"], 1)); num(f"cover{tag}Main", f2(em.loc[k, "coverage_rate"]))
    num("sObsMain", f2(em.loc["chao_bc", "S_obs"], 1)); num("trueNMain", int(em.loc["chao_bc", "true_N"]))
    nf = pd.read_csv(main_dir / "never_found.csv")
    num("nNeverFound", len(nf))
    num("geThreeSix", f2(r6["baselines"]["found_by_ge3_models_share"]))
    sim = R / "simulation_study" / "table.csv"
    if sim.exists():
        s = pd.read_csv(sim)
        rows = [[str(int(x["items"])), f2(x.sd_family, 1), en.get(x.estimator, esc(x.estimator)), f2(x.rel_bias, 3), f2(x.coverage), f2(x.rel_half_width, 3)]
                for _, x in s.iterrows()]
        tex_table("sim", ["Items", "Developer sd", "Estimator", "Relative bias", "95\\% coverage", "Half-width / $N$"], rows,
                  "Simulation study of the completeness estimators: six lists from three developers, detection probability 0.5, "
                  "against the number of items and the strength of developer-shared dependence (logit scale).", "rrlrrr", long=True, size=r"\footnotesize")
        sim_figure(s, en, FIG / "fig_sim_study.png")
        s60 = s[s["items"] == 60].set_index(["estimator", "sd_family"])
        def rng(est, col, scale=100, nd=0):
            v = s60.loc[est, col] * scale
            lo, hi = sorted((abs(v.min()), abs(v.max())))
            return f2(lo, nd) if f2(lo, nd) == f2(hi, nd) else f"{f2(lo, nd)} to {f2(hi, nd)}"
        num("simChapBias", rng("chapman_pairs", "rel_bias")); num("simIndBias", rng("loglinear_indep", "rel_bias"))
        num("simChaoBias", rng("chao_bc", "rel_bias")); num("simFamBias", rng("loglinear_family", "rel_bias"))
        num("simFamCover", rng("loglinear_family", "coverage", 1, 2)); num("simChaoCover", rng("chao_bc", "coverage", 1, 2))
        num("simIndCover", rng("loglinear_indep", "coverage", 1, 2)); num("simFamHalf", rng("loglinear_family", "rel_half_width"))
        num("simReps", 100)
    pw = R / "power_h3.csv"
    if pw.exists():
        p = pd.read_csv(pw)
        tex_table("power", ["Developer sd (logit)", "Mean excess", "Rejection at 0.05", "Rejection at 0.0167"],
                  [[f2(x[0], 1), f2(x[2], 3), f2(x[3], 3), f2(x[4], 3)] for x in p.to_numpy()],
                  "Simulated power of the same-developer test for the six-model design (6 models, 4 variants, 5 runs, 30 controls; 200 replications).", "rrrr")
        mid = p[p.sd_family == 1.0].iloc[0]
        num("powerSixMid", f2(mid["reject_0.05"])); num("powerSixMidExcess", f2(mid["mean_excess"]))

    # ---------------------------------------------------------- I: group comparisons
    def grp(file, key, order=None, namer=esc):
        d = pd.read_csv(main_dir / file)
        if order:
            d = d.set_index(key).reindex([o for o in order if o in set(d[key])]).reset_index()
        return [[namer(getattr(x, key)), f2(x.H), f2(x.F), f2(x.delta), ci(x.delta_lo, x.delta_hi), f2(x.d_prime), f2(x.c), str(int(x.n_removed))] for x in d.itertuples()]
    hdr = ["Group", "H", "F", r"$\Delta$", "95\\% CI", r"$d'$", "$c$", "n per state"]
    rows = ([r"\multicolumn{8}{l}{\textit{Price tier}} \\"] + grp("cmp_by_price_tier.csv", "price_tier", ["small", "large", "flagship"], lambda s: r"\quad " + esc(s))
            + [r"\multicolumn{8}{l}{\textit{Weights}} \\"] + grp("cmp_by_weights.csv", "weights", ["closed", "open"], lambda s: r"\quad " + esc(s))
            + [r"\multicolumn{8}{l}{\textit{Developer}} \\"] + grp("cmp_by_developer.csv", "family", list(DEV), lambda s: r"\quad " + esc(DEV[s])))
    tex_table("groups", hdr, rows, "Detection by price tier, weight availability and developer (balanced runs, final labels).", "lrrrlrrr", long=True)
    rows = []
    for file, key, order in (("cmp_by_price_tier_x_tier.csv", "price_tier", ["small", "large", "flagship"]), ("cmp_by_weights_x_tier.csv", "weights", ["closed", "open"])):
        d = pd.read_csv(main_dir / file).set_index([key, "tier"])
        for g in order:
            rows.append([esc(g)] + [f2(d.loc[(g, t), c]) for t in TIER_ORDER for c in ("H", "F", "delta")])
        rows.append(r"\midrule")
    tex_table("groups_tier", ["Group", "H", "F", r"$\Delta$", "H", "F", r"$\Delta$", "H", "F", r"$\Delta$"],
              [r"& \multicolumn{3}{c}{easy} & \multicolumn{3}{c}{medium} & \multicolumn{3}{c}{hard} \\", r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}"] + rows[:-1],
              "Detection by flaw tier within price tier and weight availability (balanced runs, final labels).", "lrrrrrrrrr")
    pt = pd.read_csv(main_dir / "cmp_by_price_tier.csv").set_index("price_tier")
    wt = pd.read_csv(main_dir / "cmp_by_weights.csv").set_index("weights")
    ptt = pd.read_csv(main_dir / "cmp_by_price_tier_x_tier.csv").set_index(["price_tier", "tier"])
    for g in ("small", "large", "flagship"):
        num(f"dp{g.capitalize()}", f2(pt.loc[g, "d_prime"])); num(f"delta{g.capitalize()}", f2(pt.loc[g, "delta"]))
        num(f"deltaHard{g.capitalize()}", f2(ptt.loc[(g, "hard"), "delta"])); num(f"deltaEasy{g.capitalize()}", f2(ptt.loc[(g, "easy"), "delta"]))
    for g in ("closed", "open"):
        num(f"dp{g.capitalize()}", f2(wt.loc[g, "d_prime"])); num(f"delta{g.capitalize()}", f2(wt.loc[g, "delta"]))
        num(f"n{g.capitalize()}Models", int((bm.weights == g).sum()))
    for x, y, tag in (("threats_per_run", "H", "VolH"), ("threats_per_run", "F", "VolF"), ("threats_per_run", "d_prime", "VolD")):
        r_, p_ = spearmanr(bm[x], bm[y])
        num(f"rho{tag}", f2(r_)); num(f"p{tag}", pval(p_))
    op = bm.dropna(subset=["active_params_B"])
    r_, p_ = spearmanr(op.active_params_B, op.d_prime)
    num("rhoActive", f2(r_)); num("pActive", pval(p_)); num("nActive", len(op))
    r_, p_ = spearmanr(op.total_params_B, op.d_prime)
    num("rhoTotal", f2(r_)); num("pTotal", pval(p_))
    rows = [[short(m), f2(x.total_params_B, 0), f2(x.active_params_B, 1), f2(x.H), f2(x.F), f2(x.d_prime)] for m, x in op.sort_values("active_params_B").iterrows()]
    tex_table("params", ["Open-weight model", "Total (B)", "Active (B)", "H", "F", r"$d'$"], rows,
              rf"Open-weight models with published sizes, ordered by active parameters. Spearman correlation of active parameters with $d'$: "
              rf"{NUM['rhoActive']} ($p$ = {NUM['pActive']}, $n$ = {len(op)}).", "lrrrrr")

    # ---------------------------------------------------------- J: matching and labels
    ms = matching_stats()
    g = ms.groupby("model").agg(threats=("agree", "size"), agree=("agree", "mean"))
    g["disagree"] = (g.threats * (1 - g.agree)).round().astype(int)
    rows = [[short(m), str(int(g.loc[m, "threats"])), f2(g.loc[m, "agree"]), str(int(g.loc[m, "disagree"]))] for m in models]
    rows += [r"\midrule", ["All models", str(int(g.threats.sum())), f2(ms.agree.mean()), str(int(g.disagree.sum()))]]
    tex_table("matching", ["Model", "Threats matched", "Matchers agree", "Disagreements"], rows,
              "Agreement of the two blind matchers on the full label set of each threat, per observer model (all runs, both prompts).", "lrrr", long=True, size=r"\footnotesize")
    num("matcherAgree", f2(100 * ms.agree.mean(), 1))
    norm = lambda s: "none" if str(s).strip().lower() in ("", "none") else ";".join(sorted(x.strip().upper() for x in str(s).split(";") if x.strip()))  # noqa: E731
    c = Counter()
    for r in q:
        a_, b_, h = norm(r["option_1"]), norm(r["option_2"]), norm(r["hand_label"])
        kind = "one" if "none" in (a_, b_) else "two"
        c[kind, "n"] += 1
        c[kind, "none" if h == "none" else ("matcher" if h in (a_, b_) else "other")] += 1
    def lab_rows(kind, names):
        n = c[kind, "n"]
        return [[r"\quad " + t, str(c[kind, k]), f2(c[kind, k] / n if n else float("nan"))] for k, t in names]
    rows = ([[r"\textit{One matcher named a control, the other none}", str(c["one", "n"]), ""]]
            + lab_rows("one", (("matcher", "final label = the control(s) the one matcher named"), ("none", "final label = none"),
                               ("other", "final label = a different set of controls")))
            + [[r"\textit{Both matchers named controls, but different sets}", str(c["two", "n"]), ""]]
            + lab_rows("two", (("matcher", "final label = one of the two sets"), ("none", "final label = none"),
                               ("other", "final label = a different set of controls")))
            + [r"\midrule", ["All disagreement items", str(len(q)), ""]])
    tex_table("labels", ["Disagreement items", "Items", "Share"], rows,
              "How the final labels of the disagreement items relate to the two matchers' labels.", "lrr")
    num("labOneNone", f2(100 * c["one", "none"] / max(c["one", "n"], 1), 0))
    num("labOneControl", f2(100 * c["one", "matcher"] / max(c["one", "n"], 1), 0))
    num("nLabOne", c["one", "n"])
    # per control: how often each label source names it among the disagreement items
    ctl, moves = Counter(), Counter()
    for r in q:
        h = norm(r["hand_label"])
        mm = re.match(r"changed from (.+?) to (.+?):", str(r.get("note", "")))
        old = norm(mm.group(1)) if mm else h
        o1, o2 = set(norm(r["option_1"]).split(";")) - {"none"}, set(norm(r["option_2"]).split(";")) - {"none"}
        for src, ids in (("either", o1 | o2), ("both", o1 & o2), ("author", set(old.split(";")) - {"none"}), ("final", set(h.split(";")) - {"none"})):
            for cid in ids:
                ctl[cid, src] += 1
            ctl["none", src] += not ids
        if old != h:
            moves["to none" if h == "none" else ("from none" if old == "none" else "other")] += 1
    ids = [x["id"] for x in sorted(controls, key=lambda x: x["id"])]
    rows = [[cid, str(ctl[cid, "either"]), str(ctl[cid, "author"]), str(ctl[cid, "final"])] for cid in ids]
    rows += [r"\midrule", ["All control labels"] + [str(sum(ctl[cid, k] for cid in ids)) for k in ("either", "author", "final")],
             ["Items labelled none"] + [str(ctl["none", k]) for k in ("either", "author", "final")]]
    tex_table("labelchanges", ["Control", "Either matcher", "Author, before review", "Final (reviewed)"], rows,
              rf"Labels of the {len(q):,} disagreement items by source: how many items each source assigns to each control. "
              r"An item can carry several controls.".replace(",", "{,}", 1), "lrrr", long=True, size=r"\footnotesize")
    num("nToNone", moves["to none"]); num("nFromNone", moves["from none"]); num("nOtherChange", moves["other"])
    num("nNoneAuthor", ctl["none", "author"]); num("nNoneFinal", ctl["none", "final"])
    num("shareNoneAuthor", f2(100 * ctl["none", "author"] / len(q), 0)); num("shareNoneFinal", f2(100 * ctl["none", "final"] / len(q), 0))
    num("nCtlEither", sum(ctl[cid, "either"] for cid in ids)); num("nCtlAuthor", sum(ctl[cid, "author"] for cid in ids))
    num("nCtlFinal", sum(ctl[cid, "final"] for cid in ids))
    num("zeroFinalControls", ", ".join(cid for cid in ids if ctl[cid, "final"] == 0 and ctl[cid, "either"] >= 10) or "none")
    s = score_sample(SPEC, "sample_audit")
    if "error" not in s:
        for k, v in s.items():
            if isinstance(v, (int, float)):
                num("audit" + k.title().replace("_", ""), f2(v, 3) if isinstance(v, float) else v)
        # breakdown by stratum, for the reviewed audit labels and for the author's labels before the review
        akey = {r["item_id"]: r for r in read_csv_dicts(AUD / "sample_audit_key.csv")}
        ac, pairs = Counter(), {"reviewed": [], "author": []}
        for r in read_csv_dicts(AUD / "sample_audit.csv"):
            k = akey[r["item_id"]]
            m_, h = norm(k["matcher_label"]), norm(r["hand_label"])
            mm = re.match(r"changed from (.+?) to (.+?):", str(r.get("note", "")))
            for who, lab in (("reviewed", h), ("author", norm(mm.group(1)) if mm else h)):
                kind = ("same" if lab == m_ else "none" if lab == "none" else "control" if m_ == "none"
                        else "partly" if set(lab.split(";")) & set(m_.split(";")) else "other")
                ac[k["stratum"], who, kind] += 1
                ac[k["stratum"], who, "n"] += 1
                if k["stratum"] != "disagreement":
                    pairs[who].append((m_ != "none", lab != "none"))
            ac[k["stratum"], "size"] = int(k["stratum_size"])
        names = {"positive": "Both matchers gave the same control label", "negative": "Both matchers gave none",
                 "disagreement": "Matchers disagreed (compared with the final label)"}
        rows = []
        for who, title in (("reviewed", "Reviewed audit labels (used in this report)"), ("author", "Author's audit labels before the review")):
            rows.append(rf"\multicolumn{{6}}{{l}}{{\textit{{{title}}}}} \\")
            for st in ("positive", "negative", "disagreement"):
                n_ = ac[st, who, "n"]
                rows.append([r"\quad " + names[st], f"{ac[st, 'size']:,}".replace(",", "{,}"), str(n_), str(ac[st, who, "same"]),
                             str(ac[st, who, "partly"] + ac[st, who, "other"] + ac[st, who, "control"]), str(ac[st, who, "none"]) if st != "negative" else "--"])
        from blindspots.audit import cohen_kappa
        kap = {who: cohen_kappa([x for x, _ in v], [y for _, y in v]) for who, v in pairs.items()}
        tex_table("audit", ["Stratum", "Threats in stratum", "Sampled", "Same label", "Other control(s)", "None"], rows,
                  r"Audit of 90 matching decisions, 30 per stratum. The audit label is compared with the matchers' label. "
                  r"``Other control(s)'' includes labels that share some but not all controls with the matchers' label. "
                  rf"Cohen's $\kappa$ for any control against none on the 60 items where the matchers agreed: {f2(kap['reviewed'])} "
                  rf"(reviewed labels), {f2(kap['author'])} (author's labels).", "lrrrrr", size=r"\footnotesize")
        num("auditPosSame", ac["positive", "reviewed", "same"]); num("auditPosNone", ac["positive", "reviewed", "none"])
        num("auditPosPartly", ac["positive", "reviewed", "partly"] + ac["positive", "reviewed", "other"])
        num("auditNegControl", ac["negative", "reviewed", "control"]); num("auditNegSame", ac["negative", "reviewed", "same"])
        num("auditPosNoneAuthor", ac["positive", "author", "none"]); num("auditNegControlAuthor", ac["negative", "author", "control"])
        num("auditPosSameAuthor", ac["positive", "author", "same"])
        num("auditKappaConsensus", f2(kap["reviewed"])); num("auditKappaConsensusAuthor", f2(kap["author"]))
        num("nPosStratum", ac["positive", "size"]); num("nNegStratum", ac["negative", "size"])
        num("auditChanged", sum(1 for r in read_csv_dicts(AUD / "sample_audit.csv") if str(r.get("note", "")).startswith("changed")))

    # ---------------------------------------------------------- K: pilots
    rows = []
    for name, label in (("pass1", "Pass 1: first full text"), ("pass2", "Pass 2: after text revision 1"),
                        ("pass2_rules", "Pass 2 outputs, re-matched after the match-rule edits"),
                        ("pass3", "Pass 3: frozen text and rules (confirmation)")):
        f = R / "pilot" / name / "by_tier.csv"
        if f.exists():
            d = pd.read_csv(f).set_index("tier")
            rows.append([label] + [f2(d.loc[t, c]) for t in TIER_ORDER for c in ("removed", "intact")])
    tex_table("pilot", ["Pilot pass", "H", "F", "H", "F", "H", "F"],
              [r"& \multicolumn{2}{c}{easy} & \multicolumn{2}{c}{medium} & \multicolumn{2}{c}{hard} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}"] + rows,
              "Pilot passes used to calibrate difficulty (six models, variants X1 and Y1, two runs each; either-matcher labels). "
              "Pilot runs are not part of the analysed data.", "lrrrrrr")

    # ---------------------------------------------------------- figures
    bmr = bm.reset_index()
    scatter_report(bmr, "F", "H", "F: share of intact controls reported as weak", "H: share of removed controls reported", FIG / "fig_main_h_vs_f.png")
    scatter_report(bmr, "threats_per_run", "d_prime", "threats listed per run", "d\u2032 (discrimination)", FIG / "fig_main_volume.png")
    scatter_report(bmr.dropna(subset=["active_params_B"]), "active_params_B", "d_prime", "active parameters (billions, log scale)",
                   "d\u2032 (discrimination)", FIG / "fig_main_params.png", logx=True)
    tier_price_figure(pd.read_csv(main_dir / "cmp_by_price_tier_x_tier.csv"), FIG / "fig_main_tier_price.png")
    estimator_figure(pd.read_csv(six_dir / "rq4_summary.csv"), en, FIG / "fig_main_estimators_six.png")
    estimator_figure(pd.read_csv(main_dir / "rq4_summary.csv"), en, FIG / "fig_main_estimators_all.png")
    noise_figure([("Six original models, five runs per variant", pd.read_csv(six_dir / "rq2_noise_budget.csv")),
                  (f"All {cap.model.nunique()} models, two runs per variant", pd.read_csv(main_dir / "rq2_noise_budget.csv"))], FIG / "fig_main_noise.png")
    coverage_figure([(f"All {cap.model.nunique()} models, two runs per variant", pd.read_csv(main_dir / "rq3_union_coverage.csv")),
                     ("Six original models, five runs per variant", pd.read_csv(six_dir / "rq3_union_coverage.csv"))], FIG / "fig_main_coverage.png")
    for src, dst in ((main_dir / "fig1_H_vs_F.png", "fig_h_vs_f.png"), (main_dir / "fig2_noise.png", "fig_noise_all.png"),
                     (main_dir / "fig3_dependence.png", "fig_dependence_all.png"), (main_dir / "fig4_estimators.png", "fig_estimators_all.png"),
                     (main_dir / "fig5_volume_dprime.png", "fig_volume.png"), (main_dir / "fig6_params_dprime.png", "fig_params.png"),
                     (main_dir / "fig7_tier_by_price_tier.png", "fig_tier_price.png"), (six_dir / "fig1_sdt.png", "fig_six_sdt.png"),
                     (six_dir / "fig2_noise.png", "fig_noise_six.png"), (six_dir / "fig3_dependence.png", "fig_dependence_six.png"),
                     (six_dir / "fig4_estimators.png", "fig_estimators_six.png")):
        if src.exists():
            shutil.copy2(src, FIG / dst)

    # ---------------------------------------------------------- numbers
    (GEN / "numbers.json").write_text(json.dumps(NUM, indent=1, default=str), encoding="utf-8")
    L = ["% generated by scripts/build_report_assets.py; do not edit"]
    for k, v in list(NUM.items()):
        assert k.isalpha(), k
        if isinstance(v, (int, np.integer)) and not isinstance(v, bool) and v >= 1000:
            v = f"{int(v):,}".replace(",", "{,}")
        L.append(rf"\newcommand{{\v{k}}}{{{v}}}")
        if isinstance(v, str) and (k.startswith("p") or k.startswith("holm")) and (v == "$<$0.001" or (v[:2] == "0." and len(v) == 5) or v == "1.000"):
            L.append(rf"\newcommand{{\v{k}Rel}}{{{'$<$ 0.001' if v.startswith('$') else '= ' + v}}}")
    (GEN / "numbers.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(NUM)} numbers, {len(list(GEN.glob('tab_*.tex')))} tables, {len(list(FIG.glob('*.png')))} figures -> {REP}")


if __name__ == "__main__":
    main()
