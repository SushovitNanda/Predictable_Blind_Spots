"""RQ3: shared blind spots (§7.3).

Items are planted flaws (controls in the removed state of a variant). For two runs a, b on the same
variant, φ_ab is the correlation of their detection indicators over the planted flaws. Pairs are
classed as same model (different run), same family (different model), or different family; each
class's φ pools covariances over pairs, variants and (for the tier-adjusted version) tiers:

    φ_class = Σ cov_ab / sqrt(Σ var_a · Σ var_b)

Tier-adjusted φ centres each run's indicators within tier, removing between-tier difficulty.
Headline: family excess = φ(same family) − φ(different family), cluster bootstrap over controls.
"""
from __future__ import annotations

import itertools
import warnings

import numpy as np
import pandas as pd

from .sdt import _boot_weights

TIER_ORDER = ["easy", "medium", "hard"]
PAIR_CLASSES = ["same_model", "same_family", "diff_family"]


class PlantedData:
    """Arrays for single-prompt runs on planted flaws."""

    def __init__(self, cap: pd.DataFrame):
        cap = cap[cap.prompt == "single"] if "prompt" in cap else cap
        self.controls = cap[["control", "tier", "half"]].drop_duplicates().sort_values("control").reset_index(drop=True)
        self.cidx = {c: i for i, c in enumerate(self.controls.control)}
        runs = cap[["model", "family", "run"]].drop_duplicates().sort_values(["family", "model", "run"]).reset_index(drop=True)
        self.runs = runs
        self.ridx = {(r.model, r.run): i for i, r in enumerate(runs.itertuples())}
        self.variants = sorted(cap.variant.unique())
        nR, nC = len(runs), len(self.controls)
        self.X = {}       # variant -> runs x controls (NaN where run missing)
        self.planted = {}  # variant -> bool mask over controls
        for v in self.variants:
            g = cap[cap.variant == v]
            M = np.full((nR, nC), np.nan)
            for r in g.itertuples():
                M[self.ridx[(r.model, r.run)], self.cidx[r.control]] = r.detected
            self.X[v] = M
            pl = g[g.state == "removed"].control.unique()
            self.planted[v] = np.isin(self.controls.control, pl)
        self.tier = self.controls.tier.to_numpy()
        # pair-class masks over runs
        m, f = runs.model.to_numpy(), runs.family.to_numpy()
        same_m = m[:, None] == m[None, :]
        same_f = f[:, None] == f[None, :]
        off = ~np.eye(nR, dtype=bool)
        self.masks = {"same_model": same_m & off, "same_family": same_f & ~same_m, "diff_family": ~same_f}


def _gram(X: np.ndarray, cols: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Weighted centred cross-product over selected columns. Returns (G, valid_row_mask)."""
    Xs = X[:, cols]
    ws = w[cols]
    valid = ~np.isnan(Xs).any(1)
    Xs = np.nan_to_num(Xs)
    if ws.sum() == 0:
        return np.zeros((X.shape[0], X.shape[0])), valid
    mean = (Xs * ws).sum(1, keepdims=True) / ws.sum()
    Xc = (Xs - mean) * np.sqrt(ws)
    G = Xc @ Xc.T
    G[~valid, :] = 0
    G[:, ~valid] = 0
    return G, valid


def phi_by_class(pd_: PlantedData, w: np.ndarray | None = None, adjusted: bool = True) -> dict:
    nR = len(pd_.runs)
    w = np.ones(len(pd_.controls)) if w is None else w
    num = {k: 0.0 for k in PAIR_CLASSES}
    va = {k: 0.0 for k in PAIR_CLASSES}
    vb = {k: 0.0 for k in PAIR_CLASSES}
    for v in pd_.variants:
        groups = [pd_.planted[v] & (pd_.tier == t) for t in TIER_ORDER] if adjusted else [pd_.planted[v]]
        for cols in groups:
            if cols.sum() < 2:
                continue
            G, valid = _gram(pd_.X[v], cols, w)
            pair_valid = valid[:, None] & valid[None, :]
            d = np.diag(G)
            for k, M in pd_.masks.items():
                MM = np.triu(M & pair_valid, 1)
                num[k] += G[MM].sum()
                ia, ib = np.nonzero(MM)
                va[k] += d[ia].sum()
                vb[k] += d[ib].sum()
    return {k: (num[k] / np.sqrt(va[k] * vb[k]) if va[k] > 0 and vb[k] > 0 else np.nan) for k in PAIR_CLASSES}


def family_excess(cap: pd.DataFrame, B: int = 2000, seed: int = 0) -> dict:
    """Tier-adjusted and unadjusted φ per pair class, family excess with bootstrap CI and one-sided p (H3)."""
    pdd = PlantedData(cap)
    rng = np.random.default_rng(seed)
    strata = pdd.controls.tier + "_" + pdd.controls.half
    ctrl = pdd.controls.assign(stratum=strata)
    W = _boot_weights(ctrl, B, rng, strata="stratum")
    res = {"phi_adjusted": phi_by_class(pdd, adjusted=True), "phi_unadjusted": phi_by_class(pdd, adjusted=False)}
    a = res["phi_adjusted"]
    res["family_excess"] = a["same_family"] - a["diff_family"]
    boots = np.array([[phi_by_class(pdd, W[b], True)[k] for k in PAIR_CLASSES] for b in range(B)])
    exc = boots[:, 1] - boots[:, 2]
    exc = exc[np.isfinite(exc)]
    res["family_excess_ci"] = tuple(np.percentile(exc, [2.5, 97.5])) if len(exc) else (np.nan, np.nan)
    res["H3_p"] = float((1 + np.sum(exc <= 0)) / (1 + len(exc))) if len(exc) else np.nan
    res["phi_adjusted_ci"] = {k: tuple(np.nanpercentile(boots[:, i], [2.5, 97.5])) for i, k in enumerate(PAIR_CLASSES)}
    return res


def _combo_class(models, fams) -> str:
    if len(set(models)) == 1:
        return "same_model"
    if len(set(fams)) == 1:
        return "same_family"
    if len(set(fams)) == len(fams):
        return "diff_family"
    return "mixed"


def union_coverage(cap: pd.DataFrame, budgets=(2, 3), B: int = 1000, seed: int = 0) -> pd.DataFrame:
    """Share of planted flaws found by at least one of k runs, averaged over all k-run combinations
    of each class (same model re-run / one family / different families / mixed), by tier."""
    pdd = PlantedData(cap)
    rows = []
    # item-level coverage per (class, k): average over combos; then aggregate by tier with bootstrap
    item_cov = {}  # (k, cls) -> array over (variant, control) of mean coverage
    for k in budgets:
        acc = {}
        for v in pdd.variants:
            X = pdd.X[v]
            valid_runs = np.where(~np.isnan(X).all(1))[0]
            for combo in itertools.combinations(valid_runs, k):
                cls = _combo_class(pdd.runs.model.to_numpy()[list(combo)], pdd.runs.family.to_numpy()[list(combo)])
                cov = np.nanmax(X[list(combo)], axis=0)
                s, n = acc.get((v, cls), (0, 0))
                acc[(v, cls)] = (s + cov, n + 1)
        for (v, cls), (s, n) in acc.items():
            arr = item_cov.setdefault((k, cls), np.full((len(pdd.variants), len(pdd.controls)), np.nan))
            arr[pdd.variants.index(v)] = np.where(pdd.planted[v], s / n, np.nan)
    rng = np.random.default_rng(seed)
    ctrl = pdd.controls.assign(stratum=pdd.controls.tier + "_" + pdd.controls.half)
    W = _boot_weights(ctrl, B, rng, strata="stratum")
    for (k, cls), arr in item_cov.items():
        for tier in TIER_ORDER + ["all"]:
            tmask = (pdd.tier == tier) if tier != "all" else np.ones(len(pdd.controls), bool)
            with np.errstate(all="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                per_ctrl = np.nanmean(np.where(tmask[None, :], arr, np.nan), axis=0)  # mean over variants
            ok = np.isfinite(per_ctrl)
            if not ok.any():
                continue
            est = per_ctrl[ok].mean()
            bw = W[:, ok]
            boot = (bw @ per_ctrl[ok]) / bw.sum(1)
            rows.append({"k": k, "combo_class": cls, "tier": tier, "coverage": est,
                         "lo": np.nanpercentile(boot, 2.5), "hi": np.nanpercentile(boot, 97.5)})
    return pd.DataFrame(rows)


def k_cov(cap: pd.DataFrame) -> pd.DataFrame:
    """Effective number of reviewers within tier (descriptive): log P(all K miss) / mean_k log(1 − p_k),
    with lists = one run per model at the same run index; averaged over run indices and variants."""
    pdd = PlantedData(cap)
    out = []
    runs = pdd.runs
    for tier in TIER_ORDER:
        vals = []
        for v in pdd.variants:
            cols = pdd.planted[v] & (pdd.tier == tier)
            n = cols.sum()
            if n == 0:
                continue
            for r in sorted(runs.run.unique()):
                rows = np.where(runs.run.to_numpy() == r)[0]
                X = pdd.X[v][np.ix_(rows, cols)]
                if np.isnan(X).any():
                    continue
                pk = (X.sum(1) + 0.5) / (n + 1)
                allmiss = ((X.sum(0) == 0).sum() + 0.5) / (n + 1)
                vals.append(np.log(allmiss) / np.mean(np.log(1 - pk)))
        out.append({"tier": tier, "K": int(runs.model.nunique()), "K_cov": float(np.mean(vals)) if vals else np.nan,
                    "n_estimates": len(vals)})
    return pd.DataFrame(out)
