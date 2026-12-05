"""Task A10: pilot on X1 with one cheap model, 2 runs. Target detection ≈ 80% easy, 50% medium,
20% hard (§9 step 5). Adjust flaw subtlety at most twice; each pass gets its own --tag so that
pilot outputs never mix with each other or with the main grid.

Usage: python scripts/pilot.py --model gpt-6-luna --tag pass1 --max-spend 0.5
       python scripts/pilot.py --model all --variant X1 Y1 --runs 2 --tag pass1 --max-spend 2
(X1 and Y1 together show every control in both states.)
"""
import argparse

import _common  # noqa: F401
from blindspots import RESULTS_DIR, RUNS_DIR, specs
from blindspots.capture import build_capture
from blindspots.matcher import match_all
from blindspots.observers import run_grid, select_models

TARGET = {"easy": 0.8, "medium": 0.5, "hard": 0.2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="sl5_facility")
    ap.add_argument("--model", nargs="+", default=["gpt-6-luna"], help="model ids/short names, or all")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--first-run", type=int, default=101,
                    help="pilot run numbers (and seeds) start here, away from the main grid's 1-10")
    ap.add_argument("--variant", nargs="+", default=["X1"])
    ap.add_argument("--tag", default="pass1")
    ap.add_argument("--max-spend", type=float, default=0.5)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    root = RUNS_DIR / "pilot" / a.tag
    specs.build_all(a.spec)
    models = select_models(a.model)
    run_grid(a.spec, "single", a.variant, models, list(range(a.first_run, a.first_run + a.runs)), a.max_spend * 0.8, workers=a.workers, root=root)
    match_all(a.spec, "single", a.max_spend * 0.2, root=root)
    cap, _ = build_capture(a.spec, "union", root)
    t = cap.groupby(["tier", "state"]).detected.mean().unstack().reindex(list(TARGET))
    t["target_H"] = list(TARGET.values())
    t["gap"] = t["removed"] - t["target_H"]
    print("H = detection on removed controls, F = false alarm on intact controls (pooled over models)\n"
          + t.round(2).to_string())
    by_model = cap.groupby(["model", "tier", "state"]).detected.mean().unstack(["tier", "state"])
    print("\nby model:\n" + by_model.round(2).to_string())
    per_ctrl = (cap.groupby(["control", "tier", "category", "state"]).detected.mean()
                .unstack("state").rename(columns={"removed": "H", "intact": "F"}).reset_index())
    per_ctrl.columns.name = None
    print("\nper control:\n" + per_ctrl.sort_values(["tier", "control"]).round(2).to_string(index=False))
    out = RESULTS_DIR / "pilot" / a.tag
    out.mkdir(parents=True, exist_ok=True)
    per_ctrl.to_csv(out / "per_control.csv", index=False)
    by_model.to_csv(out / "by_model.csv")
    t.to_csv(out / "by_tier.csv")
    print("\nRule: if a tier is far from target, make its flaws subtler (too easy) or plainer (too hard), "
          "rebuild, and run the next --tag. At most two passes; then freeze.")


if __name__ == "__main__":
    main()
