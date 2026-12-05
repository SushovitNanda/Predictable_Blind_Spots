"""Tasks A15–A18 (and A24/A25 in Stage 2): RQ1 → RQ2 → RQ3 → RQ4, figures and summary.

One specification : python scripts/analyze.py --spec sl5_facility
Several (pooled)  : python scripts/analyze.py --spec sl5_facility hospital_ai agentic_saas --per-spec
Simulated data    : python scripts/analyze.py --simulate
"""
import argparse
from pathlib import Path

import pandas as pd

import _common  # noqa: F401
from blindspots import RESULTS_DIR, RUNS_DIR, analysis, simulate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", nargs="+", default=["sl5_facility"])
    ap.add_argument("--root", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--per-spec", action="store_true", help="also analyse each specification separately")
    ap.add_argument("--simulate", action="store_true")
    ap.add_argument("--B", type=int, default=2000)
    ap.add_argument("--n-perm", type=int, default=5000)
    ap.add_argument("--B-rq4", type=int, default=300)
    ap.add_argument("--aic", action="store_true", help="include the (slow, unstable) AIC-selected estimator")
    a = ap.parse_args()
    root = Path(a.root) if a.root else RUNS_DIR
    if a.simulate:
        cap = simulate.simulate_capture(n_runs=5, sd_family=0.8, sd_wording=0.3, seed=1)
        name = "simulated"
    else:
        cap = pd.concat([pd.read_csv(root / s / "capture.csv") for s in a.spec], ignore_index=True)
        name = "+".join(a.spec)
    out = Path(a.out) if a.out else RESULTS_DIR / name
    analysis.run_all(cap, out, a.B, a.n_perm, a.B_rq4, a.aic)
    if a.per_spec and len(a.spec) > 1:
        for s in a.spec:
            analysis.run_all(cap[cap.spec == s], out / f"per_spec_{s}", a.B, a.n_perm, a.B_rq4, a.aic)
    print(f"results in {out}")
    print((out / "summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
