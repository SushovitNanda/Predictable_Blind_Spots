"""Summarise runs/cost_log.csv (every paid call) and show remaining OpenRouter credit.

Usage: python scripts/cost_report.py
"""
import pandas as pd

import _common  # noqa: F401
from blindspots.llm import COST_LOG, OpenRouterClient


def main():
    if COST_LOG.exists():
        df = pd.read_csv(COST_LOG)
        df["kind"] = df.tag.astype(str).str.split("|").str[0].where(df.tag.astype(str).str.startswith("match"), "observer")
        print(df.groupby(["model"]).agg(calls=("cost_usd", "size"), cost=("cost_usd", "sum"),
                                        tok_in=("prompt_tokens", "mean"), tok_out=("completion_tokens", "mean"),
                                        reasoning=("reasoning_tokens", "mean")).round(4).to_string())
        print(f"\ntotal logged spend: ${df.cost_usd.sum():.4f}")
    c = OpenRouterClient().credits()
    print(f"credits remaining: ${c['remaining']:.3f} of ${c['total_credits']:.2f}")


if __name__ == "__main__":
    main()
