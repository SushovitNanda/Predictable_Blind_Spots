"""Power of the H3 family-excess test for the sprint design (6 models x 4 variants x 5 runs, 30 controls),
simulated with detection rates like those in pilot pass 3 (both matchers agree):
easy ~0.97, medium ~0.71, hard ~0.69 when removed; false alarms ~0.05-0.2.
Family effect = sd_family of a family-shared item effect on the logit scale (0 = no H3 effect).

Usage: python scripts/power_h3.py --reps 100 --B 300
Output: results/power_h3.csv
"""
import argparse
import time

import numpy as np
import pandas as pd

import _common  # noqa: F401
from blindspots import RESULTS_DIR, simulate
from blindspots.dependence import family_excess


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--B", type=int, default=300)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--sd-family", nargs="+", type=float, default=[0.0, 0.5, 1.0, 1.5])
    a = ap.parse_args()
    # pilot-like difficulty (logit of H by tier) instead of the 80/50/20 design targets
    simulate.TIER_LOGIT.update({"easy": 3.4, "medium": 0.9, "hard": 0.8})
    rows = []
    t0 = time.time()
    for sdf in a.sd_family:
        ps, exc = [], []
        for r in range(a.reps):
            cap = simulate.simulate_capture(n_runs=a.runs, sd_item=1.2, sd_family=sdf, sd_model=0.5,
                                            fa_logit=-2.5, seed=1000 * r + int(sdf * 10))
            fe = family_excess(cap, B=a.B, seed=r)
            ps.append(fe["H3_p"])
            exc.append(fe["family_excess"])
        ps = np.array(ps)
        rows.append({"sd_family": sdf, "reps": a.reps, "mean_excess": float(np.nanmean(exc)),
                     "reject_0.05": float(np.mean(ps <= 0.05)), "reject_0.0167_holm_worst": float(np.mean(ps <= 0.05 / 3))})
        print(rows[-1], f"{time.time() - t0:.0f}s", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS_DIR / "power_h3.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
