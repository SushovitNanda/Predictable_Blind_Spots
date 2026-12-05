"""Smoke test: one tiny call per observer and matcher model, with the same parameter set as the real
runs (reasoning cap, temperature where supported). Checks reachability, JSON output and cost.

Usage: python scripts/smoke_models.py [--max-spend 0.5]
"""
import argparse
import json

import _common  # noqa: F401
from blindspots.llm import OpenRouterClient, load_config
from blindspots.observers import parse_threats

PROMPT = ("You are a security architect. Facility: a server room whose door is propped open during deliveries. "
          "List up to 2 threats. Return JSON only: [{\"title\": ..., \"component\": ..., \"attack_path\": ..., "
          "\"evidence_quote\": ..., \"severity\": ...}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-spend", type=float, default=0.5)
    a = ap.parse_args()
    cfg = load_config()
    client = OpenRouterClient(max_spend=a.max_spend)
    before = client.credits()["remaining"]
    rows = []
    for role, models, pkey in (("observer", cfg["observers"], "observer_params"), ("matcher", cfg["matchers"], "matcher_params")):
        p = cfg[pkey]
        for m in models:
            params = client.build_params(m["id"], temperature=p.get("temperature"), max_tokens=3000, seed=1,
                                         reasoning_max_tokens=1024 if role == "observer" else None,
                                         reasoning=p.get("reasoning") if role == "matcher" else None)
            try:
                r = client.chat(m["id"], [{"role": "user", "content": PROMPT}], params, cache_tag="smoke_models_v1")
                threats, status = parse_threats(r.text)
                det = r.usage.get("completion_tokens_details") or {}
                rows.append((m["id"], role, status, len(threats or []), r.usage.get("prompt_tokens"),
                             r.usage.get("completion_tokens"), det.get("reasoning_tokens"), r.cost, r.latency_s,
                             json.dumps(r.params_sent)))
            except Exception as e:
                rows.append((m["id"], role, f"ERROR {e}"[:120], 0, None, None, None, 0.0, 0.0, json.dumps(params)))
    print(f"{'model':32} {'role':8} {'json':12} {'n':>2} {'in':>5} {'out':>5} {'reas':>5} {'cost$':>8} {'sec':>5}  params")
    for r in rows:
        print(f"{r[0]:32} {r[1]:8} {r[2]:12} {r[3]:>2} {str(r[4]):>5} {str(r[5]):>5} {str(r[6]):>5} {r[7]:8.5f} {r[8]:5.1f}  {r[9]}")
    after = client.credits()["remaining"]
    print(f"\nspent this run (logged): ${client.spent:.4f}; credits remaining ${after:.3f} (was ${before:.3f})")


if __name__ == "__main__":
    main()
