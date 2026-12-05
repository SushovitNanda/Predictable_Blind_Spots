"""Full pre-registered analysis, in order RQ1 → RQ2 → RQ3 → RQ4 (tasks A15–A18), plus baselines.
Works on one specification or on several pooled (Stage 2: specification is the replication unit;
pass a capture table with several `spec` values and use per_spec=True)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import dependence, estimators, noise, plots, sdt


def holm(pvals: dict) -> dict:
    items = sorted(((k, v) for k, v in pvals.items() if v is not None and np.isfinite(v)), key=lambda kv: kv[1])
    m, out, running = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


def capture_matrix(cap: pd.DataFrame, run: int) -> tuple[np.ndarray, pd.DataFrame, list[str], list[str]]:
    """Items = planted flaws (variant x removed control); lists = one run per model at this run index."""
    c = cap[(cap.prompt == "single") & (cap.state == "removed") & (cap.run == run)]
    key = ["spec", "variant", "control", "tier", "category"] if "spec" in c else ["variant", "control", "tier", "category"]
    piv = c.pivot_table(index=key, columns="model", values="detected", observed=True).dropna()
    models = list(piv.columns)
    fam = cap.drop_duplicates("model").set_index("model").loc[models, "family"].tolist()
    return piv.to_numpy(dtype=int), piv.index.to_frame(index=False), models, fam


def rq4(cap: pd.DataFrame, B: int = 300, include_aic: bool = False, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    per_run = []
    ests = dict(estimators.ESTIMATORS)
    if include_aic:
        ests.update(estimators.SLOW_ESTIMATORS)
    for r in sorted(cap[cap.prompt == "single"].run.unique()):
        Y, items, models, fam = capture_matrix(cap, r)
        if len(Y) == 0 or Y.shape[1] < 2:
            continue
        clusters = (items.spec + ":" if "spec" in items else "") + items.control
        strata = (items.spec + ":" if "spec" in items else "") + items.tier
        res = estimators.cluster_bootstrap(Y, clusters.to_numpy(), strata.to_numpy(), fam, ests, B=B, seed=seed + int(r))
        S = int((Y.sum(1) > 0).sum())
        for k, v in res.items():
            per_run.append({"run": r, "estimator": k, "true_N": len(Y), "S_obs": S, **v,
                            "covers_truth": v["lo"] <= len(Y) <= v["hi"]})
    pr = pd.DataFrame(per_run)
    if pr.empty:
        return pr, pr
    summ = pr.groupby("estimator").agg(N_hat=("N_hat", "median"), N_hat_min=("N_hat", "min"), N_hat_max=("N_hat", "max"),
                                       lo=("lo", "median"), hi=("hi", "median"), width=("width", "median"),
                                       true_N=("true_N", "first"), S_obs=("S_obs", "median"),
                                       coverage_rate=("covers_truth", "mean")).reset_index()
    return pr, summ


def never_found(cap: pd.DataFrame) -> pd.DataFrame:
    c = cap[(cap.prompt == "single") & (cap.state == "removed")]
    g = c.groupby(["control", "category", "tier"]).detected.max().reset_index()
    return g[g.detected == 0].drop(columns="detected")


def baselines(cap: pd.DataFrame) -> dict:
    c = cap[(cap.prompt == "single") & (cap.state == "removed")]
    per_run = c.groupby(["model", "variant", "run"]).detected.mean()
    best_model = per_run.groupby("model").mean().idxmax()
    union = c.groupby(["variant", "control"]).detected.max().mean()
    n_models = c.groupby(["variant", "control", "model"]).detected.max().groupby(["variant", "control"]).sum()
    out = {"best_single_model": best_model, "best_single_model_one_run_coverage": float(per_run.groupby("model").mean().max()),
           "mean_single_run_coverage": float(per_run.mean()), "union_all_runs_coverage": float(union),
           "found_by_ge3_models_share": float((n_models >= 3).mean()),
           "n_planted_items": int(len(n_models))}
    if (cap.prompt == "stride").any():
        s = cap[cap.prompt == "stride"]
        sv = s.variant.unique()
        single_same = cap[(cap.prompt == "single") & cap.variant.isin(sv)]
        out["stride_vs_single"] = {
            "stride": sdt.hf_table(s, [], B=200).iloc[0][["H", "F", "delta"]].to_dict(),
            "single_same_variants": sdt.hf_table(single_same, [], B=200).iloc[0][["H", "F", "delta"]].to_dict()}
    return out


def run_all(cap: pd.DataFrame, out_dir: Path, B: int = 2000, n_perm: int = 5000, B_rq4: int = 300,
            include_aic: bool = False, make_figs: bool = True, log=print) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    single = cap[cap.prompt == "single"]
    res: dict = {"n_rows": len(cap), "n_runs_single": int(single.groupby(["model", "variant", "run"]).ngroups),
                 "models": sorted(single.model.unique()), "variants": sorted(single.variant.unique())}
    # ---------------- RQ1
    log("RQ1: H, F, Δ, d′ ...")
    hf_model = sdt.hf_table(single, ["model"], B)
    hf_model_tier = sdt.hf_table(single, ["model", "tier"], B)
    hf_tier = sdt.hf_table(single, ["tier"], B)
    hf_tier = hf_tier.set_index("tier").reindex([t for t in sdt.TIER_ORDER if t in set(hf_tier.tier)]).reset_index()
    hf_cat = sdt.hf_table(single, ["category"], B)
    for name, df in [("rq1_by_model", hf_model), ("rq1_by_model_tier", hf_model_tier),
                     ("rq1_by_tier", hf_tier), ("rq1_by_category", hf_cat)]:
        df.to_csv(out_dir / f"{name}.csv", index=False)
    res["H1"] = sdt.test_h1(single, n_perm=n_perm)
    # ---------------- RQ2
    log("RQ2: noise budget and H2 permutation test ...")
    bud = noise.budget(single, B)
    bud.to_csv(out_dir / "rq2_noise_budget.csv", index=False)
    res["H2"] = noise.test_h2(single, n_perm=n_perm)
    # ---------------- RQ3
    log("RQ3: tier-adjusted φ, family excess, union coverage, K_cov ...")
    fe = dependence.family_excess(single, B=min(B, 1000))
    cov = dependence.union_coverage(single, B=min(B, 1000))
    kc = dependence.k_cov(single)
    cov.to_csv(out_dir / "rq3_union_coverage.csv", index=False)
    kc.to_csv(out_dir / "rq3_k_cov.csv", index=False)
    res["H3"] = {k: (v if not isinstance(v, tuple) else list(v)) for k, v in fe.items() if k != "phi_adjusted_ci"}
    res["H3"]["phi_adjusted_ci"] = {k: list(v) for k, v in fe["phi_adjusted_ci"].items()}
    # ---------------- RQ4
    log("RQ4: completeness estimators with cluster bootstrap ...")
    pr, summ = rq4(single, B=B_rq4, include_aic=include_aic)
    pr.to_csv(out_dir / "rq4_per_run.csv", index=False)
    summ.to_csv(out_dir / "rq4_summary.csv", index=False)
    nf = never_found(single)
    nf.to_csv(out_dir / "never_found.csv", index=False)
    res["never_found_by_category"] = nf.category.value_counts().to_dict()
    # ---------------- baselines and Holm
    res["baselines"] = baselines(cap)
    res["holm"] = holm({"H1b_tier_trend": res["H1"]["H1b_p"], "H2": res["H2"]["H2_p"], "H3": res["H3"]["H3_p"]})
    if make_figs:
        log("figures ...")
        info = single[["model", "family", "size"]].drop_duplicates()
        plots.fig1_sdt(hf_model_tier, info, out_dir / "fig1_sdt.png")
        plots.fig2_noise(bud, out_dir / "fig2_noise.png")
        plots.fig3_dependence(fe, cov, out_dir / "fig3_dependence.png")
        if len(summ):
            plots.fig4_estimators(summ, int(summ.true_N.iloc[0]), out_dir / "fig4_estimators.png")
    (out_dir / "results.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    write_summary(res, hf_tier, bud, cov, summ, out_dir / "summary.md")
    return res


def write_summary(res, hf_tier, bud, cov, summ, path: Path):
    f = lambda x: "nan" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.3f}"
    L = ["# Results summary (auto-generated)", "",
         f"Single-prompt runs: {res['n_runs_single']}; models: {', '.join(res['models'])}", "",
         "## RQ1 — evidence tracking", "", "| tier | H | F | Δ | 95% CI | d′ |", "|---|---|---|---|---|---|"]
    for r in hf_tier.itertuples():
        L.append(f"| {r.tier} | {f(r.H)} | {f(r.F)} | {f(r.delta)} | [{f(r.delta_lo)}, {f(r.delta_hi)}] | {f(r.d_prime)} |")
    h1 = res["H1"]
    L += ["", f"H1a (Δ > 0): mean Δ = {f(h1['H1a_mean_delta'])}, p = {f(h1['H1a_p'])}",
          f"H1b (tier trend): Δ_easy − Δ_hard = {f(h1['H1b_trend_easy_minus_hard'])}, p = {f(h1['H1b_p'])}", "",
          "## RQ2 — noise budget (RMS, probability units)", "",
          "| tier | seed | wording | control | wording/control [95% CI] |", "|---|---|---|---|---|"]
    for r in bud.itertuples():
        L.append(f"| {r.tier} | {f(r.rms_seed)} | {f(r.rms_wording)} | {f(r.rms_control)} | {f(r.ratio_wording_to_control)} [{f(r.ratio_lo)}, {f(r.ratio_hi)}] |")
    L += ["", f"H2 (wording beyond seed noise): stat = {f(res['H2']['H2_stat'])}, p = {f(res['H2']['H2_p'])}", "",
          "## RQ3 — shared blind spots", ""]
    h3 = res["H3"]
    for k in ("same_model", "same_family", "diff_family"):
        L.append(f"- tier-adjusted φ, {k}: {f(h3['phi_adjusted'][k])} (unadjusted {f(h3['phi_unadjusted'][k])})")
    L += [f"- family excess: {f(h3['family_excess'])} [{f(h3['family_excess_ci'][0])}, {f(h3['family_excess_ci'][1])}], H3 p = {f(h3['H3_p'])}",
          "", "Union coverage of planted flaws (all tiers):", "", "| runs | combination | coverage | 95% CI |", "|---|---|---|---|"]
    for r in cov[cov.tier == "all"].sort_values(["k", "coverage"]).itertuples():
        L.append(f"| {r.k} | {r.combo_class} | {f(r.coverage)} | [{f(r.lo)}, {f(r.hi)}] |")
    L += ["", "## RQ4 — completeness estimates (median over run indices)", "",
          "| estimator | N̂ | 95% CI | true N | observed | CI covers truth (share of run indices) |", "|---|---|---|---|---|---|"]
    for r in summ.itertuples() if len(summ) else []:
        L.append(f"| {r.estimator} | {f(r.N_hat)} | [{f(r.lo)}, {f(r.hi)}] | {r.true_N} | {f(r.S_obs)} | {f(r.coverage_rate)} |")
    L += ["", "## Holm-adjusted primary tests", ""] + [f"- {k}: {f(v)}" for k, v in res["holm"].items()]
    L += ["", "## Baselines", ""] + [f"- {k}: {v}" for k, v in res["baselines"].items()]
    L += ["", f"Planted flaws never found, by category: {res['never_found_by_category']}"]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
