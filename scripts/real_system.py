"""Task A26 (Stage 2): real-system check on one public system with an expert threat list you did
not write.

Set up specs/<name>/ with:
  system.md          public description of the system (public data only)
  controls.yaml      expert threats as "controls": {spec_name, real_system: true, controls: [{id, match_rule, source}]}
                     (ids E01, E02, ...; match rules written BEFORE any run)
Then:
  python scripts/real_system.py run     --spec <name> --runs 1-3 --max-spend 3
  python scripts/real_system.py match   --spec <name> --max-spend 1
  python scripts/real_system.py analyse --spec <name>

Reports: recall per model and per run, union recall, recall of the "found by ≥k models" consensus
set, and how well cross-model agreement predicts that a reported threat is on the expert list
(unmatched threats are clustered across models by token overlap).
"""
import argparse
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

import _common  # noqa: F401
from _common import parse_runs
from blindspots import RESULTS_DIR, RUNS_DIR, SPECS_DIR
from blindspots.matcher import match_all
from blindspots.observers import run_grid, select_models

VARIANT = "R"  # the single, unmodified real-system text


def prepare(spec: str):
    d = SPECS_DIR / spec
    (d / "variants").mkdir(exist_ok=True)
    shutil.copyfile(d / "system.md", d / "variants" / f"{VARIANT}.md")


def tokens(s: str) -> set:
    stop = {"the", "a", "an", "of", "to", "and", "or", "in", "on", "for", "via", "by", "with", "from", "is", "be", "could", "can"}
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in stop and len(w) > 2}


def analyse(spec: str, thresh: float = 0.35):
    items = []
    for mf in sorted((RUNS_DIR / spec / "matched").glob("*/*/*/run*.json")):
        m = json.loads(mf.read_text(encoding="utf-8"))
        for it in m["items"]:
            lab = sorted(set(it["matcher_a"]) & set(it["matcher_b"])) if not it["agree"] else it["matcher_a"]
            items.append({"model": m["model"], "family": m["family"], "run": m["run"], "text": it["text"], "expert": lab})
    df = pd.DataFrame(items)
    expert_ids = [c["id"] for c in __import__("yaml").safe_load(open(SPECS_DIR / spec / "controls.yaml", encoding="utf-8"))["controls"]]
    found = df.explode("expert").dropna(subset=["expert"])
    rec_run = found.groupby(["model", "run"]).expert.nunique() / len(expert_ids)
    res = {"n_expert_threats": len(expert_ids), "recall_per_model": rec_run.groupby("model").mean().round(3).to_dict(),
           "union_recall": found.expert.nunique() / len(expert_ids)}
    n_models = found.groupby("expert").model.nunique().reindex(expert_ids, fill_value=0)
    res["consensus_recall"] = {f">={k}_models": float((n_models >= k).mean()) for k in range(1, df.model.nunique() + 1)}
    # agreement as a predictor of being on the expert list
    df["tok"] = df.text.map(tokens)
    df["agree_models"] = 0
    for i, r in df.iterrows():
        if r.expert:
            others = found[(found.expert.isin(r.expert)) & (found.model != r.model)].model.nunique()
        else:
            sims = df[(df.model != r.model)].tok.map(lambda t: len(t & r.tok) / max(1, len(t | r.tok)))
            others = df.loc[sims[sims >= thresh].index].model.nunique()
        df.at[i, "agree_models"] = others
    df["on_list"] = df.expert.map(bool)
    res["share_on_expert_list_by_agreement"] = df.groupby("agree_models").on_list.agg(["mean", "size"]).round(3).to_dict("index")
    out = RESULTS_DIR / f"real_{spec}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "match", "analyse"])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--runs", default="1-3")
    ap.add_argument("--models", nargs="+", default=["all"])
    ap.add_argument("--max-spend", type=float, default=3.0)
    a = ap.parse_args()
    if a.cmd == "run":
        prepare(a.spec)
        run_grid(a.spec, "single", [VARIANT], select_models(a.models), parse_runs(a.runs), a.max_spend)
    elif a.cmd == "match":
        match_all(a.spec, "single", a.max_spend)
    else:
        analyse(a.spec)


if __name__ == "__main__":
    main()
