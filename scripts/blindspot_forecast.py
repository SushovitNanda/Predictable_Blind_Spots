"""Exploratory, post hoc (not in the written plan): are the blind spots of LLM threat models forecastable,
and what can a defender do about it?

  python scripts/blindspot_forecast.py            # all four label rules -> results/all_models/forecast/

Uses runs 1-2 of the single prompt (balanced set, 20 models). No API calls.

F1  Forecast. For a target model, score each control by the miss rate of *other developers'* models on it
    (removed state only). AUC of that score for the target's own misses, against (a) the tier alone and
    (b) pairs within the same tier only. Variants: proxy = open-weight models only, target = closed-weight
    models only (developer-disjoint here); proxy on the original wording, target on the paraphrase.
F2  Attacker's choice. Rank controls by the open-weight models' miss rate. Detection by a defender ensemble of
    closed-weight models on the attacker's top-k controls against all controls and against a tier-matched draw.
F3  Defender's counter: paraphrase diversity. For one model, union of two runs on the same wording against
    one run on each wording (H and F of the union).
F4  Wording sensitivity per control: H on the original against the paraphrase, across models.

Bootstrap: resample controls (the 30 items), B = 2000.
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import _common  # noqa: F401
from _common import ROOT
from blindspots import RUNS_DIR

SPEC = "sl5_facility"
ALL = RUNS_DIR / "all_models"
CAP = ALL / SPEC
OUT = ROOT / "results" / "all_models" / "forecast"
META = ROOT / "results" / "all_models" / "error" / "cmp_by_model.csv"
FIGDIR = ROOT / "results" / "report_assets" / "figures"
TIERS = {"easy": 0, "medium": 1, "hard": 2}
B = 2000
RNG = np.random.default_rng(20261205)


# ------------------------------------------------------------------ data
def author_capture() -> pd.DataFrame:
    """Capture under the author's own labels (before the AI review), rebuilt from the notes in the label sheet."""
    from blindspots.capture import build_capture
    src = ROOT / "audit" / SPEC
    q = pd.read_csv(src / "disagreements_to_label.csv", dtype=str).fillna("")
    changed = q.note.str.startswith("changed from ")
    q.loc[changed, "hand_label"] = q.loc[changed, "note"].str.slice(len("changed from ")).str.split(" to ").str[0]
    with tempfile.TemporaryDirectory(dir=ROOT / "results") as tmp:
        d = Path(tmp) / SPEC
        d.mkdir()
        q.to_csv(d / "disagreements_to_label.csv", index=False)
        shutil.copy(src / "disagreements_key.csv", d / "disagreements_key.csv")
        cap, _ = build_capture(SPEC, "error", ALL, audit_dir=Path(tmp))
    return cap


def load(rule: str) -> pd.DataFrame:
    cap = author_capture() if rule == "author" else pd.read_csv(CAP / f"capture_{rule}.csv")
    cap = cap[(cap.prompt == "single") & (cap.run <= 2)].copy()
    meta = pd.read_csv(META).set_index("model")
    cap["weights"] = cap.model.map(meta.weights)
    cap["price_tier"] = cap.model.map(meta.price_tier)
    cap["tier_i"] = cap.tier.map(TIERS)
    return cap


# ------------------------------------------------------------------ F1 forecast
def counts(rem: pd.DataFrame, models, controls) -> tuple[np.ndarray, np.ndarray]:
    """Per control: misses and detections of the given models (removed rows)."""
    g = rem[rem.model.isin(models)].groupby("control").detected.agg(["sum", "count"]).reindex(controls).fillna(0)
    det = g["sum"].to_numpy(float)
    return g["count"].to_numpy(float) - det, det


def auc_matrix(score: np.ndarray, same_tier: np.ndarray | None) -> np.ndarray:
    """K[i, j] = credit when control i holds a miss and control j a detection."""
    K = (score[:, None] > score[None, :]).astype(float) + 0.5 * (score[:, None] == score[None, :])
    if same_tier is not None:
        K = K * same_tier
    return K


def weighted_auc(K, miss, det, w, pair_mask=None):
    mw, dw = miss * w, det * w
    P = np.outer(mw, dw)
    if pair_mask is not None:
        P = P * pair_mask
    tot = P.sum()
    return np.nan if tot == 0 else (K * P).sum() / tot


def forecast(cap: pd.DataFrame, proxy_filter=None, target_filter=None, proxy_wording=None, target_wording=None):
    rem = cap[cap.state == "removed"]
    controls = sorted(cap.control.unique())
    tier = cap.drop_duplicates("control").set_index("control").tier_i.reindex(controls).to_numpy()
    same = (tier[:, None] == tier[None, :]).astype(float)
    models = cap.drop_duplicates("model").set_index("model")
    targets = [m for m in models.index if target_filter is None or target_filter(models.loc[m])]
    Kt = auc_matrix(tier.astype(float), None)
    rows, per_target = [], []
    for t in targets:
        fam = models.loc[t, "family"]
        prox = [m for m in models.index if models.loc[m, "family"] != fam
                and (proxy_filter is None or proxy_filter(models.loc[m]))]
        pr = rem if proxy_wording is None else rem[rem.wording == proxy_wording]
        tr = rem if target_wording is None else rem[rem.wording == target_wording]
        pm, pd_ = counts(pr, prox, controls)
        score = pm / np.maximum(pm + pd_, 1)
        tm, td = counts(tr, [t], controls)
        if tm.sum() == 0 or td.sum() == 0:
            continue
        per_target.append((t, score, tm, td))
    def summarise(w):
        a, at, aw = [], [], []
        for t, score, tm, td in per_target:
            K = auc_matrix(score, None)
            a.append(weighted_auc(K, tm, td, w))
            at.append(weighted_auc(Kt, tm, td, w))
            aw.append(weighted_auc(K, tm, td, w, pair_mask=same))
        return np.nanmean(a), np.nanmean(at), np.nanmean(aw)
    est = summarise(np.ones(len(controls)))
    boots = np.array([summarise(RNG.multinomial(len(controls), np.ones(len(controls)) / len(controls)).astype(float))
                      for _ in range(B)])
    lo, hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
    for t, score, tm, td in per_target:
        rows.append({"target": t, "auc": weighted_auc(auc_matrix(score, None), tm, td, np.ones(len(controls))),
                     "auc_within_tier": weighted_auc(auc_matrix(score, None), tm, td, np.ones(len(controls)), same),
                     "auc_tier_only": weighted_auc(Kt, tm, td, np.ones(len(controls))),
                     "target_misses": tm.sum()})
    return {"n_targets": len(per_target),
            "auc": est[0], "auc_lo": lo[0], "auc_hi": hi[0],
            "auc_tier_only": est[1], "auc_tier_only_lo": lo[1], "auc_tier_only_hi": hi[1],
            "auc_within_tier": est[2], "auc_within_tier_lo": lo[2], "auc_within_tier_hi": hi[2],
            "share_within_tier_above_half": float(np.mean(boots[:, 2] > 0.5))}, pd.DataFrame(rows)


# ------------------------------------------------------------------ F2 attacker's choice
def ensemble_detection(cap: pd.DataFrame, defenders, wording=None) -> tuple[pd.Series, pd.Series]:
    """Per control: share of (wording, run) occasions in which at least one defender model reports it,
    and the number of occasions."""
    rem = cap[(cap.state == "removed") & cap.model.isin(defenders)]
    if wording is not None:
        rem = rem[rem.wording == wording]
    occ = rem.groupby(["control", "wording", "run"]).detected.max()
    return occ.groupby("control").mean(), occ.groupby("control").size()


def exact_capture_p(missed: pd.Series, top, tier: pd.Series) -> tuple[float, float, float]:
    """Share of all k-subsets of controls (and of tier-matched k-subsets) that hold at least as many of the
    ensemble's missed occasions as the attacker's top-k. Exact enumeration."""
    from itertools import combinations
    ctl = list(missed.index)
    m = missed.to_numpy()
    k, got = len(top), missed.loc[list(top)].sum()
    mix = sorted(tier.loc[list(top)].tolist())
    n_all = n_ge = n_mix = n_mix_ge = 0
    exp = 0.0
    for S in combinations(range(len(ctl)), k):
        s = m[list(S)].sum()
        n_all += 1
        n_ge += s >= got - 1e-9
        exp += s
        if sorted(tier.iloc[list(S)].tolist()) == mix:
            n_mix += 1
            n_mix_ge += s >= got - 1e-9
    return n_ge / n_all, n_mix_ge / n_mix, exp / n_all


def attacker(cap: pd.DataFrame, k: int = 5):
    rem = cap[cap.state == "removed"]
    controls = sorted(cap.control.unique())
    tier = cap.drop_duplicates("control").set_index("control").tier.reindex(controls)
    open_m = sorted(cap[cap.weights == "open"].model.unique())
    closed = cap[cap.weights == "closed"]
    proxy_miss = 1 - rem[rem.model.isin(open_m)].groupby("control").detected.mean().reindex(controls)
    # defenders: the strongest closed model of each closed-weight developer, and all closed models
    meta = pd.read_csv(META)
    best = meta[meta.weights == "closed"].sort_values("d_prime", ascending=False).drop_duplicates("family")
    out = {}
    proxy_miss_orig = 1 - rem[rem.model.isin(open_m) & (rem.wording == "original")].groupby(
        "control").detected.mean().reindex(controls)
    for name, defenders, wording, pm in (
            ("best closed model per developer", list(best.model), None, proxy_miss),
            ("three strongest closed models", list(meta[meta.weights == "closed"].nlargest(3, "d_prime").model),
             None, proxy_miss),
            ("all closed models", sorted(closed.model.unique()), None, proxy_miss),
            ("best closed model per developer; attacker on original, defender on paraphrase", list(best.model),
             "paraphrase", proxy_miss_orig)):
        det, n_occ = ensemble_detection(cap, defenders, wording)
        det, n_occ = det.reindex(controls), n_occ.reindex(controls)
        top = pm.sort_values(ascending=False, kind="mergesort").index[:k]
        missed = ((1 - det) * n_occ).round()
        p_any, p_tier, expected = exact_capture_p(missed, top, tier)
        # tier-matched comparison: same tier mix as the attacker's top-k, averaged over all such draws
        mix = tier.loc[top].value_counts()
        matched = sum(det[tier == t].mean() * n for t, n in mix.items()) / k
        def boot_gap():
            g = []
            for _ in range(B):
                idx = RNG.choice(controls, size=len(controls), replace=True)
                pm, dd = proxy_miss.loc[idx].to_numpy(), det.loc[idx].to_numpy()
                order = np.argsort(-pm, kind="mergesort")[:k]
                g.append(dd.mean() - dd[order].mean())
            return np.percentile(g, [2.5, 97.5])
        lo, hi = boot_gap()
        out[name] = {"defenders": defenders, "k": k, "attacker_top_k": list(top),
                     "attacker_top_k_tiers": list(tier.loc[top]),
                     "detection_all": det.mean(), "detection_top_k": det.loc[top].mean(),
                     "detection_tier_matched": matched, "gap_all_minus_top": det.mean() - det.loc[top].mean(),
                     "gap_lo": lo, "gap_hi": hi,
                     "ensemble_missed_occasions_total": float(missed.sum()),
                     "ensemble_missed_occasions_in_top_k": float(missed.loc[top].sum()),
                     "ensemble_missed_controls": list(missed[missed > 0].index),
                     "expected_in_random_k": expected, "p_exact_random_k": p_any, "p_exact_tier_matched_k": p_tier}
    return out, proxy_miss


# ------------------------------------------------------------------ F3 paraphrase diversity
def paraphrase_diversity(cap: pd.DataFrame):
    """Union of two runs of one model: same wording (orig r1+r2, para r1+r2) vs one run of each wording."""
    res = {}
    for state in ("removed", "intact"):
        d = cap[cap.state == state].pivot_table(index=["model", "control"], columns=["wording", "run"],
                                                 values="detected", aggfunc="max")
        o1, o2 = ("original", 1), ("original", 2)
        p1, p2 = ("paraphrase", 1), ("paraphrase", 2)
        same = pd.concat([d[[o1, o2]].max(axis=1), d[[p1, p2]].max(axis=1)], axis=1)
        cross = pd.concat([d[[o1, p1]].max(axis=1), d[[o2, p2]].max(axis=1),
                           d[[o1, p2]].max(axis=1), d[[o2, p1]].max(axis=1)], axis=1)
        single = d[[o1, o2, p1, p2]]
        per_c = pd.DataFrame({"same": same.mean(axis=1), "cross": cross.mean(axis=1),
                              "single": single.mean(axis=1)}).dropna().groupby("control").mean()
        est = per_c.mean()
        ctl = per_c.index.to_numpy()
        diffs = [per_c.loc[RNG.choice(ctl, len(ctl))].pipe(lambda x: (x.cross - x.same).mean()) for _ in range(B)]
        res[state] = {"single": est.single, "same_wording_union": est.same, "cross_wording_union": est.cross,
                      "gain_same": est.same - est.single, "gain_cross": est.cross - est.single,
                      "diff": est.cross - est.same, "diff_lo": np.percentile(diffs, 2.5),
                      "diff_hi": np.percentile(diffs, 97.5)}
    return res


# ------------------------------------------------------------------ F4 wording sensitivity per control
def wording_by_control(cap: pd.DataFrame) -> pd.DataFrame:
    rem = cap[cap.state == "removed"]
    m = rem.pivot_table(index=["control", "model"], columns="wording", values="detected", aggfunc="mean")
    m["diff"] = m["paraphrase"] - m["original"]
    g = m.groupby("control").agg(H_original=("original", "mean"), H_paraphrase=("paraphrase", "mean"),
                                 n_down=("diff", lambda x: int((x < 0).sum())),
                                 n_up=("diff", lambda x: int((x > 0).sum())))
    from scipy.stats import binomtest
    g["sign_p"] = [binomtest(int(r.n_down), int(r.n_down + r.n_up)).pvalue if r.n_down + r.n_up else 1.0
                   for r in g.itertuples()]
    g["shift"] = g.H_paraphrase - g.H_original
    tier = cap.drop_duplicates("control").set_index("control")[["tier", "category"]]
    return g.join(tier).sort_values("shift")


# ------------------------------------------------------------------ figure
def forecast_figure(cap: pd.DataFrame, per_target: pd.DataFrame, path: Path):
    """(a) Per control: miss rate of the open-weight models against the closed-weight models (removed state).
    (b) Per closed-weight target: forecast AUC from the open-weight models against the tier-only baseline."""
    from scipy.stats import spearmanr
    from blindspots.plots import INK, INK2, SLOTS, plt
    rem = cap[cap.state == "removed"]
    g = rem.groupby(["control", "weights"]).detected.mean().unstack()
    miss = (1 - g).join(cap.drop_duplicates("control").set_index("control").tier)
    rho = spearmanr(miss.open, miss.closed).statistic
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1.0, 1.15]})
    fig.set_layout_engine(None)
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.16, top=0.9, wspace=0.62)
    ax = axes[0]
    for i, tier in enumerate(TIERS):
        d = miss[miss.tier == tier]
        ax.scatter(d.open, d.closed, color=SLOTS[i], s=34, edgecolor="white", linewidth=1, zorder=3, label=tier)
    top = miss.open.sort_values(ascending=False, kind="mergesort").index[:5]
    for c in top:
        off = (-6, -9) if miss.loc[c, "open"] > 0.95 else (-4, 4)
        ax.annotate(c, (miss.loc[c, "open"], miss.loc[c, "closed"]), fontsize=7, color=INK2,
                    xytext=off, textcoords="offset points", ha="right")
    lim = max(miss.open.max(), miss.closed.max()) * 1.08
    ax.plot([0, lim], [0, lim], color=INK2, lw=0.7, ls=":", zorder=1)
    ax.set_xlim(-0.02, lim)
    ax.set_ylim(-0.02, lim)
    ax.set_xlabel("miss rate, 11 open-weight models")
    ax.set_ylabel("miss rate, 9 closed-weight models")
    ax.set_title(f"(a) per control (Spearman rho = {rho:.2f})", loc="left", fontsize=9, color=INK)
    ax.legend(fontsize=7, title="tier", title_fontsize=7, loc="upper left")
    ax = axes[1]
    d = per_target.copy()
    d["name"] = d.target.str.split("/").str[1]
    d = d.sort_values("auc")
    y = np.arange(len(d))
    ax.hlines(y, d.auc_tier_only, d.auc, color="#d0d3d8", lw=2, zorder=1)
    ax.scatter(d.auc_tier_only, y, facecolor="white", edgecolor=INK2, s=30, zorder=2, label="tier only")
    ax.scatter(d.auc, y, color=SLOTS[0], s=34, zorder=3, label="open-weight forecast")
    ax.axvline(0.5, color=INK2, lw=0.7, ls=":")
    ax.set_yticks(y, d.name, fontsize=7)
    ax.set_xlim(0.45, 1.0)
    ax.set_xlabel("AUC for the target's own misses")
    ax.set_title("(b) per closed-weight target", loc="left", fontsize=9, color=INK)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=2, frameon=False)
    ax.grid(axis="y", visible=False)
    fig.savefig(path)
    plt.close(fig)
    return rho

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", nargs="+", default=["error", "author", "intersection", "union"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    FIGDIR.mkdir(parents=True, exist_ok=True)
    allres = {}
    for rule in a.rules:
        cap = load(rule)
        H = cap[cap.state == "removed"].detected.mean()
        F = cap[cap.state == "intact"].detected.mean()
        print(f"[{rule}] rows {len(cap)}, H {H:.3f}, F {F:.3f}")
        r = {"H": H, "F": F}
        variants = {
            "any other developer": {},
            "open-weight proxy, closed-weight targets": dict(proxy_filter=lambda m: m.weights == "open",
                                                             target_filter=lambda m: m.weights == "closed"),
            "small open-weight proxy, closed-weight targets": dict(
                proxy_filter=lambda m: (m.weights == "open") & (m.price_tier == "small"),
                target_filter=lambda m: m.weights == "closed"),
            "open-weight proxy on original, closed targets on paraphrase": dict(
                proxy_filter=lambda m: m.weights == "open", target_filter=lambda m: m.weights == "closed",
                proxy_wording="original", target_wording="paraphrase"),
        }
        r["forecast"] = {}
        for name, kw in variants.items():
            s, per = forecast(cap, **kw)
            r["forecast"][name] = s
            print(f"  F1 {name}: AUC {s['auc']:.3f} [{s['auc_lo']:.3f},{s['auc_hi']:.3f}]  tier-only "
                  f"{s['auc_tier_only']:.3f}  within-tier {s['auc_within_tier']:.3f} "
                  f"[{s['auc_within_tier_lo']:.3f},{s['auc_within_tier_hi']:.3f}]  n={s['n_targets']}")
            if rule == "error":
                per.to_csv(OUT / f"forecast_per_target_{name.replace(' ', '_').replace(',', '')}.csv", index=False)
                if name == "open-weight proxy, closed-weight targets":
                    r["rho_open_closed"] = forecast_figure(cap, per, FIGDIR / "fig_forecast.png")
                    r["per_target_auc_min"], r["per_target_auc_max"] = per.auc.min(), per.auc.max()
        att, proxy_miss = attacker(cap)
        r["attacker"] = att
        for name, s in att.items():
            print(f"  F2 {name}: all {s['detection_all']:.3f}, top5 {s['detection_top_k']:.3f}, tier-matched "
                  f"{s['detection_tier_matched']:.3f}, gap [{s['gap_lo']:.3f},{s['gap_hi']:.3f}] top={s['attacker_top_k']} "
                  f"missed in top5 {s['ensemble_missed_occasions_in_top_k']:.0f}/{s['ensemble_missed_occasions_total']:.0f} "
                  f"in {s['ensemble_missed_controls']} expected {s['expected_in_random_k']:.2f} "
                  f"p_random {s['p_exact_random_k']:.4f} p_tier {s['p_exact_tier_matched_k']:.4f}")
        r["paraphrase"] = paraphrase_diversity(cap)
        for st, s in r["paraphrase"].items():
            print(f"  F3 {st}: single {s['single']:.3f} same {s['same_wording_union']:.3f} cross "
                  f"{s['cross_wording_union']:.3f} diff {s['diff']:.3f} [{s['diff_lo']:.3f},{s['diff_hi']:.3f}]")
        w = wording_by_control(cap)
        r["wording_top"] = w.head(5).reset_index().to_dict(orient="records")
        if rule == "error":
            w.to_csv(OUT / "wording_by_control.csv")
            proxy_miss.rename("open_weight_miss_rate").to_csv(OUT / "open_weight_miss_rate.csv")
            print(w.head(6).round(3).to_string())
        allres[rule] = r
    (OUT / "forecast.json").write_text(json.dumps(allres, indent=1, default=float), encoding="utf-8")
    print("->", OUT)


if __name__ == "__main__":
    main()
