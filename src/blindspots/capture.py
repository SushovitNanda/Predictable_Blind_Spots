"""Capture data (task A13): one row per (spec, prompt, variant, model, run, control) with the true
state and whether the run reported a threat matching that control.

Resolution of matcher disagreements (per threat):
  agree            -> the agreed set
  hand label       -> the hand label (required for the pre-registered analysis)
  otherwise policy -> 'union' | 'intersection' | 'a' | 'b' | 'error' (default: error)
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import RUNS_DIR
from .matcher import load_hand_labels
from .specs import truth_table


def resolve(item: dict, key: str, hand: dict, policy: str) -> tuple[list[str], str]:
    if item["agree"]:
        return item["matcher_a"], "agree"
    if key in hand:
        return hand[key], "hand"
    a, b = set(item["matcher_a"]), set(item["matcher_b"])
    if policy == "union":
        return sorted(a | b), "policy_union"
    if policy == "intersection":
        return sorted(a & b), "policy_intersection"
    if policy in ("a", "b"):
        return sorted(a if policy == "a" else b), f"policy_{policy}"
    raise ValueError(f"unlabelled disagreement {key}; label it in audit/ or pass a policy")


def build_capture(spec: str, policy: str = "error", root: Path | None = None,
                  audit_dir: Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (capture, run_summary)."""
    root = root or RUNS_DIR
    truth = truth_table(spec)
    hand = load_hand_labels(spec, audit_dir)
    rows, runs = [], []
    for mf in sorted(root.glob(f"{spec}/matched/*/*/*/run*.json")):
        m = json.loads(mf.read_text(encoding="utf-8"))
        detected: set[str] = set()
        n_other, how_counts = 0, {}
        for it in m["items"]:
            key = f"{m['prompt']}|{m['variant']}|{m['model']}|{m['run']}|{it['idx']}"
            ids, how = resolve(it, key, hand, policy)
            how_counts[how] = how_counts.get(how, 0) + 1
            detected |= set(ids)
            n_other += not ids
        runs.append({"spec": spec, "prompt": m["prompt"], "variant": m["variant"], "model": m["model"],
                     "family": m["family"], "size": m["size"], "run": m["run"], "n_threats": m["n_threats"],
                     "n_other": n_other, "n_controls_detected": len(detected),
                     "matcher_agreement": m["agreement_rate"], **{f"n_{k}": v for k, v in how_counts.items()}})
        tv = truth[truth.variant == m["variant"]]
        for _, t in tv.iterrows():
            rows.append({**t.to_dict(), "prompt": m["prompt"], "model": m["model"], "family": m["family"],
                         "size": m["size"], "run": m["run"], "detected": int(t["control"] in detected)})
    cap = pd.DataFrame(rows)
    return cap, pd.DataFrame(runs)


def save_capture(spec: str, policy: str = "error", root: Path | None = None) -> Path:
    cap, runs = build_capture(spec, policy, root)
    out = (root or RUNS_DIR) / spec
    cap.to_csv(out / "capture.csv", index=False)
    runs.to_csv(out / "run_summary.csv", index=False)
    return out / "capture.csv"
