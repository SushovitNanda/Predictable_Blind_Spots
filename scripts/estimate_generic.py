"""Task A33 (Stage 3): run the completeness estimators on any reviewer task with known truth
(e.g. code-review findings, label-error detection), as the basis for a separate method paper (§15.4).

Input CSV: one row per true item (include items no reviewer found, so the truth is known), with
columns  item, cluster, stratum, <list_1>, <list_2>, ...  (0/1). Families: --families a a b b c c
(one label per list column, in order).

Usage: python scripts/estimate_generic.py data.csv --families openai openai anthropic anthropic google google --B 500
"""
import argparse
import json

import pandas as pd

import _common  # noqa: F401
from blindspots import estimators


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--families", nargs="+", required=True)
    ap.add_argument("--B", type=int, default=500)
    ap.add_argument("--aic", action="store_true")
    a = ap.parse_args()
    df = pd.read_csv(a.csv)
    lists = [c for c in df.columns if c not in ("item", "cluster", "stratum")]
    if len(lists) != len(a.families):
        raise SystemExit(f"{len(lists)} list columns but {len(a.families)} family labels")
    ests = dict(estimators.ESTIMATORS)
    if a.aic:
        ests.update(estimators.SLOW_ESTIMATORS)
    Y = df[lists].to_numpy(dtype=int)
    res = estimators.cluster_bootstrap(Y, df.get("cluster", df.index).to_numpy(), df.get("stratum", pd.Series(["all"] * len(df))).to_numpy(),
                                       a.families, ests, B=a.B)
    res["_truth"] = {"N": len(df), "S_obs": int((Y.sum(1) > 0).sum())}
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
