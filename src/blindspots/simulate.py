"""Simulated capture data with known answers (tasks A9, A27).

Detection of control c by model m in run r on variant v:
  removed state: logit p = a_m + b_tier + u_c + f_{fam(m),c} + e_{m,c} + w_{m,c,wording}
  intact state:  logit q = g_m + s_c            (false alarms, "phantom gaps")
  detected ~ Bernoulli(p), independently across runs given p.
u_c: item difficulty within tier (shared by all models)  -> sd_item
f:   family-shared item effect                           -> sd_family
e:   model-specific item effect (shared across its runs) -> sd_model
w:   wording effect                                       -> sd_wording
The output has the same columns as runs/<spec>/capture.csv, so the whole analysis can be run on it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .specs import CATEGORIES, HALVES, TIERS, VARIANTS

DEFAULT_MODELS = [
    ("sim/openai-small", "openai", "small"), ("sim/openai-large", "openai", "large"),
    ("sim/anthropic-small", "anthropic", "small"), ("sim/anthropic-large", "anthropic", "large"),
    ("sim/google-small", "google", "small"), ("sim/google-large", "google", "large"),
]
TIER_LOGIT = {"easy": 1.4, "medium": 0.0, "hard": -1.4}  # ≈ 80% / 50% / 20%


def synthetic_controls(n_per_cell: int = 1) -> pd.DataFrame:
    rows, i = [], 1
    for cat in CATEGORIES:
        for tier in TIERS:
            for half in HALVES:
                for _ in range(n_per_cell):
                    rows.append({"control": f"C{i:02d}", "category": cat, "tier": tier, "half": half})
                    i += 1
    return pd.DataFrame(rows)


def simulate_capture(n_runs: int = 5, models=DEFAULT_MODELS, controls: pd.DataFrame | None = None,
                     sd_item: float = 0.8, sd_family: float = 0.0, sd_model: float = 0.5,
                     sd_wording: float = 0.0, fa_logit: float = -2.5, sd_fa: float = 0.5,
                     model_skill_sd: float = 0.3, seed: int = 0, spec: str = "sim") -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ctrls = synthetic_controls() if controls is None else controls.copy()
    nC = len(ctrls)
    fams = sorted({f for _, f, _ in models})
    u = rng.normal(0, sd_item, nC)
    f_eff = {f: rng.normal(0, sd_family, nC) for f in fams}
    s_fa = rng.normal(0, sd_fa, nC)
    base = np.array([TIER_LOGIT[t] for t in ctrls.tier])
    rows = []
    for mid, fam, size in models:
        a_m = rng.normal(0, model_skill_sd)
        g_m = fa_logit + rng.normal(0, 0.3)
        e = rng.normal(0, sd_model, nC)
        w = {"original": rng.normal(0, sd_wording, nC), "paraphrase": rng.normal(0, sd_wording, nC)}
        for v, vinfo in VARIANTS.items():
            removed = (ctrls.half == vinfo["removed_half"]).to_numpy()
            logit_p = a_m + base + u + f_eff[fam] + e + w[vinfo["wording"]]
            logit_q = g_m + s_fa
            p = 1 / (1 + np.exp(-np.where(removed, logit_p, logit_q)))
            for r in range(1, n_runs + 1):
                det = rng.random(nC) < p
                for j, c in enumerate(ctrls.itertuples()):
                    rows.append({"spec": spec, "variant": v, "wording": vinfo["wording"], "config": v[0],
                                 "control": c.control, "half": c.half, "category": c.category, "tier": c.tier,
                                 "state": "removed" if removed[j] else "intact", "prompt": "single",
                                 "model": mid, "family": fam, "size": size, "run": r, "detected": int(det[j])})
    return pd.DataFrame(rows)


def correlated_lists(N: int, K: int, families: list, p: float | np.ndarray = 0.5,
                     sd_item: float = 0.0, sd_family: float = 0.0, sd_list: float = 0.0,
                     tiers: np.ndarray | None = None, seed: int = 0) -> np.ndarray:
    """Item x list detection matrix with a shared item effect (difficulty), a family-shared effect,
    and independent noise. Used to check estimator bias and coverage against known N."""
    rng = np.random.default_rng(seed)
    base = np.log(p / (1 - p)) if np.isscalar(p) else np.log(np.asarray(p) / (1 - np.asarray(p)))
    tier_eff = np.zeros(N) if tiers is None else np.array([TIER_LOGIT[t] for t in tiers])
    u = rng.normal(0, sd_item, N) + tier_eff
    fams = sorted(set(families))
    fe = {f: rng.normal(0, sd_family, N) for f in fams}
    Y = np.zeros((N, K), dtype=int)
    for k in range(K):
        logit = base + u + fe[families[k]] + rng.normal(0, sd_list, N)
        Y[:, k] = rng.random(N) < 1 / (1 + np.exp(-logit))
    return Y


def bivariate_bernoulli(N: int, p: float, rho: float, seed: int = 0) -> np.ndarray:
    """Two lists with equal detection p and exact correlation rho."""
    rng = np.random.default_rng(seed)
    p11 = p * p + rho * p * (1 - p)
    p10 = p - p11
    p00 = 1 - p11 - 2 * p10
    cats = rng.choice(4, size=N, p=[p00, p10, p10, p11])
    return np.column_stack([(cats == 1) | (cats == 3), (cats == 2) | (cats == 3)]).astype(int)
