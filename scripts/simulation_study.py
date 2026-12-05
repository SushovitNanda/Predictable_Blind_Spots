"""Task A27 (Stage 2 appendix): bias, 95% interval coverage and interval width of the completeness
estimators against the number of items and the strength of family dependence.

Usage: python scripts/simulation_study.py [--reps 200 --B 200] [--quick]
Outputs results/simulation_study/{table.csv, fig_sim_study.png}
"""
import argparse
import itertools
import time

import numpy as np
import pandas as pd

import _common  # noqa: F401
from blindspots import RESULTS_DIR, estimators, simulate
from blindspots.plots import INK, SLOTS, plt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--B", type=int, default=200)
    ap.add_argument("--items", type=int, nargs="+", default=[60, 180, 320])
    ap.add_argument("--sd-family", type=float, nargs="+", default=[0.0, 0.5, 1.0, 1.5])
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    if a.quick:
        a.reps, a.B = 10, 40
    fams = ["a", "a", "b", "b", "c", "c"]
    rows = []
    out = RESULTS_DIR / "simulation_study"
    out.mkdir(parents=True, exist_ok=True)
    for N, sdf in itertools.product(a.items, a.sd_family):
        t0 = time.time()
        tiers = np.array(["easy", "medium", "hard"] * (N // 3) + ["medium"] * (N % 3))
        acc = {k: [] for k in estimators.ESTIMATORS}
        for r in range(a.reps):
            Y = simulate.correlated_lists(N, 6, fams, p=0.5, sd_item=0.6, sd_family=sdf, tiers=tiers, seed=r)
            clusters = np.arange(N) // 2
            res = estimators.cluster_bootstrap(Y, clusters, tiers, fams, B=a.B, seed=r)
            for k, v in res.items():
                acc[k].append((v["N_hat"], v["lo"] <= N <= v["hi"], v["width"]))
        for k, v in acc.items():
            v = np.array(v, dtype=float)
            rows.append({"items": N, "sd_family": sdf, "estimator": k, "bias": v[:, 0].mean() - N,
                         "rel_bias": (v[:, 0].mean() - N) / N, "coverage": v[:, 1].mean(),
                         "median_width": np.median(v[:, 2]), "rel_half_width": np.median(v[:, 2]) / 2 / N})
        print(f"N={N} sd_family={sdf}: {time.time() - t0:.0f}s")
    df = pd.DataFrame(rows)
    df.to_csv(out / "table.csv", index=False)
    print(df.round(3).to_string(index=False))
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
    for i, est in enumerate(estimators.ESTIMATORS):
        d = df[(df["items"] == max(a.items)) & (df.estimator == est)]
        axes[0].plot(d.sd_family, d.rel_bias, marker="o", color=SLOTS[i], label=est)
        axes[1].plot(d.sd_family, d.coverage, marker="o", color=SLOTS[i])
    for i, N in enumerate(a.items):
        d = df[(df.estimator == "loglinear_family") & (df["items"] == N)]
        axes[2].plot(d.sd_family, d.rel_half_width, marker="o", color=SLOTS[i], label=f"{N} items")
    axes[0].set_title(f"(a) relative bias, {max(a.items)} items", loc="left", color=INK)
    axes[1].set_title("(b) 95% interval coverage", loc="left", color=INK)
    axes[1].axhline(0.95, color=INK, lw=0.8, ls=":")
    axes[2].set_title("(c) family-aware: ± half-width / N", loc="left", color=INK)
    for ax in axes:
        ax.set_xlabel("family dependence (sd, logit)")
    axes[0].legend(fontsize=7)
    axes[2].legend(fontsize=7)
    fig.savefig(out / "fig_sim_study.png")
    print(f"saved {out}")


if __name__ == "__main__":
    main()
