"""Task A13: build runs/<spec>/capture.csv (one row per run x control) from matched reports.
The pre-registered analysis uses --policy error (every disagreement must be hand-labelled).

Usage: python scripts/build_capture.py --spec sl5_facility [--policy error|union|intersection]
"""
import argparse
from pathlib import Path

import _common  # noqa: F401
from blindspots import RUNS_DIR
from blindspots.capture import build_capture


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="sl5_facility")
    ap.add_argument("--policy", default="error", choices=["error", "union", "intersection", "a", "b"])
    ap.add_argument("--root", default=None)
    a = ap.parse_args()
    root = Path(a.root) if a.root else RUNS_DIR
    cap, runs = build_capture(a.spec, a.policy, root)
    out = root / a.spec
    cap.to_csv(out / "capture.csv", index=False)
    runs.to_csv(out / "run_summary.csv", index=False)
    print(f"{len(runs)} runs, {len(cap)} capture rows -> {out / 'capture.csv'}")
    print(runs.groupby(["prompt", "model"])[["n_threats", "n_other", "n_controls_detected", "matcher_agreement"]].mean().round(2))


if __name__ == "__main__":
    main()
