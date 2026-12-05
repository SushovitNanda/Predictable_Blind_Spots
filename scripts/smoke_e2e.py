"""End-to-end feasibility smoke test on real models (outputs in runs/smoke and results/smoke,
kept apart from study data and ignored by git).

  build variants -> observer runs (all 6 models x 4 variants x 1 run, + a 2nd run for the two
  cheapest models so the noise code sees real data) -> 2 STRIDE runs -> blind matching ->
  capture table (disagreements resolved by union; no hand labels in a smoke test) -> full analysis
  -> pilot-style detection table by tier (targets 80/50/20%) -> cost and token report.

Usage: python scripts/smoke_e2e.py --max-spend 2.5
"""
import argparse
import json

import pandas as pd

import _common  # noqa: F401
from blindspots import RESULTS_DIR, RUNS_DIR, analysis, specs
from blindspots.capture import build_capture
from blindspots.llm import OpenRouterClient
from blindspots.matcher import match_all
from blindspots.observers import run_grid, select_models

SPEC = "sl5_facility"
ROOT = RUNS_DIR / "smoke"
OUT = RESULTS_DIR / "smoke"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-spend", type=float, default=2.5)
    a = ap.parse_args()
    client = OpenRouterClient(max_spend=a.max_spend)
    start = client.credits()["remaining"]
    print(f"credits at start: ${start:.3f}")
    specs.build_all(SPEC)
    all_models = select_models(["all"])
    cheap = select_models(["gpt-6-luna", "claude-haiku-5.5"])
    budget = a.max_spend
    print("\n== observer runs: 6 models x 4 variants x run 1 ==")
    run_grid(SPEC, "single", list(specs.VARIANTS), all_models, [1], budget * 0.75, workers=6, root=ROOT)
    print("\n== 2nd run for the two cheapest models (noise code on real data) ==")
    run_grid(SPEC, "single", list(specs.VARIANTS), cheap, [2], budget * 0.1, workers=6, root=ROOT)
    print("\n== STRIDE baseline: 2 cheap models x X1 ==")
    run_grid(SPEC, "stride", ["X1"], cheap, [1], budget * 0.05, workers=2, root=ROOT)
    print("\n== blind matching ==")
    match_all(SPEC, None, budget * 0.1, workers=4, root=ROOT)
    print("\n== capture table (policy: union) ==")
    cap, runs = build_capture(SPEC, "union", ROOT)
    OUT.mkdir(parents=True, exist_ok=True)
    cap.to_csv(OUT / "capture.csv", index=False)
    runs.to_csv(OUT / "run_summary.csv", index=False)
    print(runs[["prompt", "variant", "model", "run", "n_threats", "n_other", "n_controls_detected",
                "matcher_agreement"]].sort_values(["prompt", "model", "variant", "run"]).to_string(index=False))
    print("\n== analysis (degenerate with 1-2 runs: this checks the code path, not the science) ==")
    analysis.run_all(cap, OUT / "analysis", B=300, n_perm=500, B_rq4=50)
    single = cap[cap.prompt == "single"]
    pil = single.groupby(["tier", "state"]).detected.mean().unstack().reindex(["easy", "medium", "hard"])
    pil["target_H"] = [0.8, 0.5, 0.2]
    print("\nPilot-style table (all models pooled): detection rate by tier and state")
    print(pil.round(2).to_string())
    by_model = single.pivot_table(index="model", columns=["state", "tier"], values="detected", aggfunc="mean").round(2)
    print("\nby model:\n" + by_model.to_string())
    # cost and token use per model (from raw files)
    rows = []
    for f in ROOT.glob(f"{SPEC}/raw/*/*/*/run*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        u = r["usage"]
        rows.append({"prompt": r["prompt"], "model": r["model"], "cost": r["cost_usd"], "in": u.get("prompt_tokens"),
                     "out": u.get("completion_tokens"),
                     "reasoning": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                     "latency": r["latency_s"], "n_threats": r["n_threats"], "parse": r["parse_status"],
                     "quote_valid": r["evidence_quote_validity"], "finish": r["finish_reason"]})
    cost = pd.DataFrame(rows)
    cost.to_csv(OUT / "cost_per_run.csv", index=False)
    print("\nper-run cost and tokens (mean per model):")
    print(cost.groupby(["prompt", "model"]).agg(runs=("cost", "size"), cost=("cost", "mean"), tok_in=("in", "mean"),
                                                 tok_out=("out", "mean"), reasoning=("reasoning", "mean"),
                                                 sec=("latency", "mean"), threats=("n_threats", "mean"),
                                                 quote_valid=("quote_valid", "mean")).round(4).to_string())
    single_cost = cost[cost.prompt == "single"].groupby("model").cost.mean()
    grid = 20 * single_cost.sum()
    print(f"\nProjected main grid (6 models x 5 runs x 4 variants = 120 runs): ${grid:.2f}")
    print(f"Projected STRIDE (12 runs): ${2 * single_cost.sum():.2f}; Stage 2 grid (3 specs): ${3 * grid:.2f}")
    end = client.credits()["remaining"]
    print(f"\ncredits: start ${start:.3f}, end ${end:.3f} (OpenRouter may lag a minute)")


if __name__ == "__main__":
    main()
