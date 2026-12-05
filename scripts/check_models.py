"""Re-check model IDs, prices and supported parameters on OpenRouter, and the key's credit.
Run before the pilot and again before the main grid (§6.3: "recheck names and prices before running").

Usage: python scripts/check_models.py [--no-credits]
"""
import argparse

import _common  # noqa: F401
from blindspots.llm import OpenRouterClient, fetch_models_meta, load_config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-credits", action="store_true")
    a = ap.parse_args()
    meta = fetch_models_meta(refresh=True)
    cfg = load_config()
    ok = True
    print(f"{'model':32} {'role':8} {'$/M in':>7} {'$/M out':>8}  temp seed reasoning")
    for role in ("observers", "matchers"):
        for m in cfg[role]:
            info = meta.get(m["id"])
            if not info:
                print(f"{m['id']:32} {role:8} NOT FOUND on OpenRouter")
                ok = False
                continue
            p = info["pricing"]
            sup = set(info.get("supported_parameters", []))
            print(f"{m['id']:32} {role[:-1]:8} {float(p['prompt']) * 1e6:7.2f} {float(p['completion']) * 1e6:8.2f}  "
                  f"{'yes ' if 'temperature' in sup else 'no  '} {'yes ' if 'seed' in sup else 'no  '} "
                  f"{'yes' if 'reasoning' in sup else 'no'}")
    if not a.no_credits:
        c = OpenRouterClient().credits()
        print(f"\ncredits: total ${c['total_credits']:.2f}, used ${c['total_usage']:.2f}, remaining ${c['remaining']:.2f}")
    print("\nall models found" if ok else "\nSOME MODELS MISSING: edit config/models.yaml")


if __name__ == "__main__":
    main()
