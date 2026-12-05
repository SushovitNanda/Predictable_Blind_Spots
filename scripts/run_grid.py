"""Task A12: run the threat-modeller grid. Checkpointed: finished runs are skipped, failures are
retried on the next invocation. Every call goes through the disk cache and the spending guard.

Main grid  : python scripts/run_grid.py --prompt single --variants X1 X2 Y1 Y2 --runs 1-5 --max-spend 12
STRIDE     : python scripts/run_grid.py --prompt stride --variants X1 Y1 --runs 1 --max-spend 2
Fallback   : --runs 1-3  (72 runs, §13)
Cost first : add --dry-run
"""
import argparse

import _common  # noqa: F401
from _common import parse_runs
from blindspots import RUNS_DIR
from blindspots.llm import OpenRouterClient
from blindspots.observers import estimate_grid_cost, raw_path, run_grid, select_models
from blindspots.specs import VARIANTS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="sl5_facility")
    ap.add_argument("--prompt", choices=["single", "stride"], default="single")
    ap.add_argument("--variants", nargs="+", default=list(VARIANTS))
    ap.add_argument("--models", nargs="+", default=["all"], help="model ids or short names, or 'all'")
    ap.add_argument("--runs", default="1-5")
    ap.add_argument("--max-spend", type=float, default=5.0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--root", default=None, help="output root (default runs/)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    from pathlib import Path
    root = Path(a.root) if a.root else RUNS_DIR
    models = select_models(a.models)
    runs = parse_runs(a.runs)
    todo = sum(not raw_path(a.spec, a.prompt, v, m["id"], r, root).exists() for v in a.variants for m in models for r in runs)
    client = OpenRouterClient(max_spend=a.max_spend)
    est = estimate_grid_cost(client, models, todo // max(len(models), 1))
    print(f"{todo} runs to do; rough cost estimate ${est:.2f} (3.5k in / 8k out tokens per run); guard ${a.max_spend:.2f}")
    print(f"credits remaining: ${client.credits()['remaining']:.2f}")
    if a.dry_run:
        return
    run_grid(a.spec, a.prompt, a.variants, models, runs, a.max_spend, a.workers, root)


if __name__ == "__main__":
    main()
