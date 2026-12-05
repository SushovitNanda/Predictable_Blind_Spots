"""RQ2: noise budget (§7.2). Seed, wording and control effects in the same units.

For each (model, control) with n runs per cell:
  seed noise      flip rate of two runs on the same variant: 2 p̂(1−p̂) n/(n−1)  (unbiased for 2p(1−p))
  wording shift   D²_para = (p̂₁−p̂₂)² − p̂₁(1−p̂₁)/(n₁−1) − p̂₂(1−p̂₂)/(n₂−1)   original vs paraphrase, same state
  control effect  the same estimator, removed vs intact, same wording
Per tier: mean D², RMS = sqrt(max(mean, 0)); ratio RMS_wording / RMS_control with a bootstrap CI.

H2 test: within each (model, configuration X or Y) block the original and paraphrase runs are
exchangeable under "wording has no effect"; shuffle wording labels of whole runs and recompute the
summed D²_para.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .sdt import _boot_weights

TIER_ORDER = ["easy", "medium", "hard"]


def d2(p1, n1, p2, n2):
    p1, p2, n1, n2 = map(np.asarray, (p1, p2, n1, n2))
    with np.errstate(divide="ignore", invalid="ignore"):
        return (p1 - p2) ** 2 - p1 * (1 - p1) / (n1 - 1) - p2 * (1 - p2) / (n2 - 1)


def cell_table(cap: pd.DataFrame) -> pd.DataFrame:
    return (cap.groupby(["model", "variant", "config", "wording", "control", "tier", "category", "state"],
                        observed=True).detected.agg(p="mean", n="count").reset_index())


def components(cap: pd.DataFrame) -> pd.DataFrame:
    """One row per (model, control, comparison) with the D² estimate. comparison ∈ {seed, wording, control}."""
    cells = cell_table(cap)
    rows = []
    # seed noise: per (model, variant, control)
    s = cells[cells.n >= 2].copy()
    s["value"] = 2 * s.p * (1 - s.p) * s.n / (s.n - 1)
    for r in s.itertuples():
        rows.append((r.model, r.control, r.tier, r.category, "seed", r.value))
    # wording: same config (=> same state), original vs paraphrase
    w = cells.pivot_table(index=["model", "control", "tier", "category", "config"], columns="wording",
                          values=["p", "n"], observed=True).dropna()
    if len(w):
        v = d2(w[("p", "original")], w[("n", "original")], w[("p", "paraphrase")], w[("n", "paraphrase")])
        for (m, c, t, cat, _), val in zip(w.index, v):
            rows.append((m, c, t, cat, "wording", val))
    # control: same wording, removed vs intact
    k = cells.pivot_table(index=["model", "control", "tier", "category", "wording"], columns="state",
                          values=["p", "n"], observed=True).dropna()
    if len(k):
        v = d2(k[("p", "removed")], k[("n", "removed")], k[("p", "intact")], k[("n", "intact")])
        for (m, c, t, cat, _), val in zip(k.index, v):
            rows.append((m, c, t, cat, "control", val))
    out = pd.DataFrame(rows, columns=["model", "control", "tier", "category", "comparison", "value"])
    return out[np.isfinite(out.value)]


def budget(cap: pd.DataFrame, B: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Per tier (and 'all'): mean squared effect and RMS for seed, wording, control; ratio with CI."""
    comp = components(cap)
    rng = np.random.default_rng(seed)
    controls = cap[["control", "tier"]].drop_duplicates().sort_values("control").reset_index(drop=True)
    cidx = {c: i for i, c in enumerate(controls.control)}
    W = _boot_weights(controls, B, rng)
    # per-control sums and counts for each comparison
    agg = comp.groupby(["control", "comparison"]).value.agg(["sum", "count"]).reset_index()
    out = []
    for tier in TIER_ORDER + ["all"]:
        mask = np.array([(t == tier or tier == "all") for t in controls.tier])
        row = {"tier": tier}
        boot = {}
        for comp_name in ("seed", "wording", "control"):
            S = np.zeros(len(controls)); N = np.zeros(len(controls))
            for r in agg[agg.comparison == comp_name].itertuples():
                S[cidx[r.control]] += r.sum; N[cidx[r.control]] += r.count
            S, N = S * mask, N * mask
            ms = S.sum() / N.sum() if N.sum() else np.nan
            row[f"ms_{comp_name}"] = ms
            row[f"rms_{comp_name}"] = np.sqrt(max(ms, 0)) if np.isfinite(ms) else np.nan
            with np.errstate(invalid="ignore", divide="ignore"):
                boot[comp_name] = np.sqrt(np.clip((W @ S) / (W @ N), 0, None))
        with np.errstate(invalid="ignore", divide="ignore"):
            row["ratio_wording_to_control"] = row["rms_wording"] / row["rms_control"] if row["rms_control"] else np.nan
            ratio_b = boot["wording"] / boot["control"]
        ratio_b = ratio_b[np.isfinite(ratio_b)]
        row["ratio_lo"], row["ratio_hi"] = (np.percentile(ratio_b, [2.5, 97.5]) if len(ratio_b) else (np.nan, np.nan))
        out.append(row)
    return pd.DataFrame(out)


def _blocks(cap: pd.DataFrame):
    """For each (model, config): run-level matrix (runs x controls) and wording labels."""
    for (m, cfg), g in cap.groupby(["model", "config"], observed=True):
        piv = g.pivot_table(index=["variant", "run"], columns="control", values="detected", observed=True)
        lab = np.array([0 if v.endswith("1") else 1 for v, _ in piv.index])  # 1 = original wording, 2 = paraphrase
        if (lab == 0).sum() >= 2 and (lab == 1).sum() >= 2:
            yield m, cfg, piv.to_numpy(dtype=float), lab


def _sum_d2(X: np.ndarray, L: np.ndarray) -> np.ndarray:
    """X: runs x controls; L: perms x runs binary labels. Returns summed D² per permutation."""
    n2 = L.sum(1, keepdims=True); n1 = L.shape[1] - n2
    p2 = (L @ X) / n2; p1 = ((1 - L) @ X) / n1
    return d2(p1, n1, p2, n2).sum(1)


def test_h2(cap: pd.DataFrame, n_perm: int = 5000, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    obs, perm = 0.0, np.zeros(n_perm)
    nblocks = 0
    for _, _, X, lab in _blocks(cap):
        X = np.nan_to_num(X, nan=0.0)
        obs += _sum_d2(X, lab[None, :])[0]
        L = np.array([rng.permutation(lab) for _ in range(n_perm)])
        perm += _sum_d2(X, L)
        nblocks += 1
    if nblocks == 0:
        return {"H2_stat": np.nan, "H2_p": np.nan, "n_blocks": 0}
    p = (1 + np.sum(perm >= obs)) / (1 + n_perm)
    return {"H2_stat": float(obs), "H2_p": float(p), "n_blocks": nblocks}
