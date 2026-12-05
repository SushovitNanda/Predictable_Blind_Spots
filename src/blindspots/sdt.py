"""RQ1: does the threat model track the control state? (§7.1)

H = share of removed controls whose threat is reported; F = share of intact controls reported anyway.
  Δ  = H − F                      primary; cluster-bootstrap interval over controls (stratified by tier)
  d′ = Φ⁻¹(H) − Φ⁻¹(F)           secondary; pooled over runs only, never per run
  c  = −½[Φ⁻¹(H) + Φ⁻¹(F)]
Rates for d′ and c use the correction (count + 0.5)/(n + 1).

H1 tests (pre-registered):
  H1a  Δ > 0           sign-flip permutation over controls of d_c = p_removed,c − p_intact,c
  H1b  tier trend      T = Δ_easy − Δ_hard, permuting tier labels among controls within category
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm

TIER_ORDER = ["easy", "medium", "hard"]


def _counts(cap: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Per (group, control): hits/n in the removed state and false alarms/n in the intact state."""
    keys = group_cols + [c for c in ("control", "tier", "category") if c not in group_cols] + ["state"]
    g = cap.groupby(keys, observed=True).detected.agg(["sum", "count"])
    g = g.unstack("state", fill_value=0)
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    for c in ("sum_removed", "count_removed", "sum_intact", "count_intact"):
        if c not in g:
            g[c] = 0
    return g.reset_index()


def _rates(hits, n_rem, fas, n_int) -> dict:
    H = hits / n_rem if n_rem else np.nan
    F = fas / n_int if n_int else np.nan
    Hc, Fc = (hits + 0.5) / (n_rem + 1), (fas + 0.5) / (n_int + 1)
    zH, zF = norm.ppf(Hc), norm.ppf(Fc)
    return {"H": H, "F": F, "delta": H - F, "d_prime": zH - zF, "c": -0.5 * (zH + zF),
            "n_removed": n_rem, "n_intact": n_int}


def _boot_weights(controls: pd.DataFrame, B: int, rng, strata: str = "tier") -> np.ndarray:
    """Multiplicity weights (B x n_controls) for a cluster bootstrap stratified by `strata`."""
    W = np.zeros((B, len(controls)))
    for _, idx in controls.groupby(strata).indices.items():
        draws = rng.integers(0, len(idx), size=(B, len(idx)))
        for j in range(len(idx)):
            np.add.at(W, (np.arange(B), idx[draws[:, j]]), 1)
    return W


def hf_table(cap: pd.DataFrame, group_cols: list[str], B: int = 2000, seed: int = 0) -> pd.DataFrame:
    """H, F, Δ (with 95% bootstrap CI over controls), d′ and c for each group."""
    rng = np.random.default_rng(seed)
    cnt = _counts(cap, group_cols)
    controls = cap[["control", "tier"]].drop_duplicates().sort_values("control").reset_index(drop=True)
    W = _boot_weights(controls, B, rng)
    cidx = {c: i for i, c in enumerate(controls.control)}
    out = []
    for key, g in cnt.groupby(group_cols, observed=True) if group_cols else [((), cnt)]:
        r = _rates(g.sum_removed.sum(), g.count_removed.sum(), g.sum_intact.sum(), g.count_intact.sum())
        v = np.zeros((4, len(controls)))
        for _, row in g.iterrows():
            i = cidx[row.control]
            v[:, i] += [row.sum_removed, row.count_removed, row.sum_intact, row.count_intact]
        s = W @ v.T  # B x 4
        with np.errstate(invalid="ignore", divide="ignore"):
            d = s[:, 0] / s[:, 1] - s[:, 2] / s[:, 3]
        r["delta_lo"], r["delta_hi"] = np.nanpercentile(d, [2.5, 97.5])
        key = key if isinstance(key, tuple) else (key,)
        out.append({**dict(zip(group_cols, key)), **r})
    return pd.DataFrame(out)


def control_differences(cap: pd.DataFrame) -> pd.DataFrame:
    """Per control, pooled over models and runs: p_removed − p_intact."""
    cnt = _counts(cap, [])
    cnt["p_removed"] = cnt.sum_removed / cnt.count_removed
    cnt["p_intact"] = cnt.sum_intact / cnt.count_intact
    cnt["d"] = cnt.p_removed - cnt.p_intact
    return cnt


def test_h1(cap: pd.DataFrame, n_perm: int = 10000, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    cd = control_differences(cap).dropna(subset=["d"]).reset_index(drop=True)
    d = cd.d.to_numpy()
    # H1a: sign flip
    obs = d.mean()
    flips = rng.choice([-1, 1], size=(n_perm, len(d)))
    p_a = (1 + np.sum((flips * d).mean(1) >= obs)) / (1 + n_perm)
    # H1b: tier trend, tier labels permuted within category
    tiers = cd.tier.to_numpy()

    def trend(t):
        return d[t == "easy"].mean() - d[t == "hard"].mean()
    obs_t = trend(tiers)
    perm_t = np.empty(n_perm)
    cats = cd.category.to_numpy()
    groups = [np.where(cats == c)[0] for c in np.unique(cats)]
    for b in range(n_perm):
        t = tiers.copy()
        for gi in groups:
            t[gi] = rng.permutation(t[gi])
        perm_t[b] = trend(t)
    p_b = (1 + np.sum(perm_t >= obs_t)) / (1 + n_perm)
    by_tier = {t: float(d[tiers == t].mean()) for t in TIER_ORDER if (tiers == t).any()}
    return {"H1a_mean_delta": float(obs), "H1a_p": float(p_a),
            "H1b_trend_easy_minus_hard": float(obs_t), "H1b_p": float(p_b), "delta_by_tier": by_tier}
