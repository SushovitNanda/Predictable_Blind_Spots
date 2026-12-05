"""Task A32 (Stage 3): adaptive choice of which model to query next, evaluated offline on existing
runs (needs many runs per model; §9 asks for 10+).

Policies, each spending a budget of T runs on one variant:
  same_model   re-run the single best model
  round_robin  cycle through families, alternating models within a family
  good_ucb     Good–Turing estimate of each model's chance of a new discovery
               (items found exactly once among that model's own runs / its runs) + UCB bonus
               (Bubeck, Ernst & Garivier 2013)
Reports mean union coverage of planted flaws against T, averaged over variants and random run orders.

Usage: python scripts/adaptive.py --capture runs/sl5_facility/capture.csv --budget 12 --reps 200
"""
import argparse

import numpy as np
import pandas as pd

import _common  # noqa: F401
from blindspots import RESULTS_DIR


def simulate_policy(policy, pools, fam, best, T, rng, c=0.5):
    """pools: {model: array runs x items}. Draw runs without replacement in random order per model."""
    order = {m: list(rng.permutation(len(P))) for m, P in pools.items()}
    seen = {m: [] for m in pools}
    found = np.zeros(next(iter(pools.values())).shape[1], dtype=bool)
    curve = []
    models = sorted(pools, key=lambda m: (fam[m], m))
    fam_cycle = sorted(set(fam.values()))
    for t in range(T):
        avail = [m for m in models if order[m]]
        if not avail:
            break
        if policy == "same_model":
            m = best if order[best] else avail[0]
        elif policy == "round_robin":
            f = fam_cycle[t % len(fam_cycle)]
            cands = [m for m in avail if fam[m] == f] or avail
            m = cands[(t // len(fam_cycle)) % len(cands)]
        else:
            untried = [m for m in avail if not seen[m]]
            if untried:
                m = untried[0]
            else:
                def score(m):
                    S = np.array(seen[m])
                    singles = ((S.sum(0) == 1) & ~found).sum() / len(S)  # crude Good–Turing missing mass
                    return singles + c * np.sqrt(np.log(t + 1) / len(S))
                m = max(avail, key=score)
        r = order[m].pop()
        row = pools[m][r]
        seen[m].append(row)
        found |= row.astype(bool)
        curve.append(found.mean())
    return curve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", required=True)
    ap.add_argument("--budget", type=int, default=12)
    ap.add_argument("--reps", type=int, default=200)
    a = ap.parse_args()
    cap = pd.read_csv(a.capture)
    cap = cap[(cap.prompt == "single") & (cap.state == "removed")]
    fam = cap.drop_duplicates("model").set_index("model").family.to_dict()
    best = cap.groupby("model").detected.mean().idxmax()
    rng = np.random.default_rng(0)
    res = []
    for v, g in cap.groupby("variant"):
        piv = g.pivot_table(index=["model", "run"], columns="control", values="detected")
        pools = {m: piv.loc[m].to_numpy() for m in piv.index.get_level_values(0).unique()}
        for pol in ("same_model", "round_robin", "good_ucb"):
            for rep in range(a.reps):
                for t, cov in enumerate(simulate_policy(pol, pools, fam, best, a.budget, rng), start=1):
                    res.append({"variant": v, "policy": pol, "T": t, "coverage": cov})
    df = pd.DataFrame(res).groupby(["policy", "T"]).coverage.mean().unstack(0).round(3)
    out = RESULTS_DIR / "adaptive"
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "coverage_by_budget.csv")
    print(df.to_string())


if __name__ == "__main__":
    main()
