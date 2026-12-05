"""Matcher audit (task A14) and second-annotator agreement (task A21).

A "decision" is the resolved control set assigned to one reported threat. The audit draws a
stratified sample (positives = agreed non-empty, negatives = agreed empty, disagreements) and writes
a blinded sheet without the matcher's answer; the key with the matcher's answer is kept separately.
Scores: error rate per stratum and weighted by stratum size, and Cohen's κ on the exact label set.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

from . import AUDIT_DIR, RUNS_DIR
from .capture import resolve
from .matcher import load_hand_labels


def _decisions(spec: str, root: Path, policy: str = "union"):
    hand = load_hand_labels(spec)
    for mf in sorted(root.glob(f"{spec}/matched/*/*/*/run*.json")):
        m = json.loads(mf.read_text(encoding="utf-8"))
        for it in m["items"]:
            key = f"{m['prompt']}|{m['variant']}|{m['model']}|{m['run']}|{it['idx']}"
            label, how = resolve(it, key, hand, policy)
            stratum = "disagreement" if not it["agree"] else ("positive" if it["matcher_a"] else "negative")
            yield {"key": key, "text": it["text"], "label": label, "stratum": stratum}


def make_sample(spec: str, n_per_stratum: int = 20, seed: int = 0, root: Path | None = None,
                name: str = "sample_60") -> Path:
    root = root or RUNS_DIR
    rng = np.random.default_rng(seed)
    decs = list(_decisions(spec, root))
    by = {}
    for d in decs:
        by.setdefault(d["stratum"], []).append(d)
    out_dir = AUDIT_DIR / spec
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet, key = out_dir / f"{name}.csv", out_dir / f"{name}_key.csv"
    rows, keys = [], []
    for s, items in by.items():
        take = rng.choice(len(items), size=min(n_per_stratum, len(items)), replace=False)
        for i in take:
            d = items[i]
            iid = hashlib.sha256(d["key"].encode()).hexdigest()[:10]
            rows.append({"item_id": iid, "threat": d["text"], "hand_label": "", "note": ""})
            keys.append({"item_id": iid, "key": d["key"], "stratum": s, "matcher_label": ";".join(d["label"]) or "none",
                         "stratum_size": len(items)})
    rng.shuffle(rows)
    with open(sheet, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "threat", "hand_label", "note"]); w.writeheader(); w.writerows(rows)
    with open(key, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(keys[0].keys()) if keys else ["item_id"]); w.writeheader(); w.writerows(keys)
    return sheet


def _norm(label: str) -> str:
    label = (label or "").strip()
    if not label or label.lower() == "none":
        return "none"
    return ";".join(sorted(x.strip().upper() for x in label.split(";") if x.strip()))


def cohen_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / n ** 2
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def score_sample(spec: str, name: str = "sample_60") -> dict:
    d = AUDIT_DIR / spec
    with open(d / f"{name}_key.csv", encoding="utf-8") as f:
        key = {r["item_id"]: r for r in csv.DictReader(f)}
    with open(d / f"{name}.csv", encoding="utf-8") as f:
        lab = {r["item_id"]: _norm(r["hand_label"]) for r in csv.DictReader(f) if r["hand_label"].strip()}
    if not lab:
        return {"error": "no hand labels filled in yet"}
    out, strata = {}, {}
    for iid, h in lab.items():
        k = key[iid]
        strata.setdefault(k["stratum"], []).append((_norm(k["matcher_label"]), h, int(k["stratum_size"])))
    total_size = sum(v[0][2] for v in strata.values())
    weighted_err = 0.0
    for s, v in strata.items():
        err = np.mean([m != h for m, h, _ in v])
        out[f"error_{s}"] = float(err)
        out[f"n_{s}"] = len(v)
        weighted_err += err * v[0][2] / total_size
    allm = [m for v in strata.values() for m, _, _ in v]
    allh = [h for v in strata.values() for _, h, _ in v]
    out["error_weighted_by_stratum_size"] = float(weighted_err)
    out["kappa_exact_set"] = cohen_kappa(allm, allh)
    out["kappa_any_vs_none"] = cohen_kappa([x != "none" for x in allm], [x != "none" for x in allh])
    out["n_labelled"] = len(lab)
    return out


def inter_annotator(spec: str, file_a: str, file_b: str) -> dict:
    """Two hand-labelled sheets with the same item_ids (A21)."""
    d = AUDIT_DIR / spec

    def read(fn):
        with open(d / fn, encoding="utf-8") as f:
            return {r["item_id"]: _norm(r["hand_label"]) for r in csv.DictReader(f) if r["hand_label"].strip()}
    a, b = read(file_a), read(file_b)
    common = sorted(set(a) & set(b))
    return {"n_common": len(common), "agreement": float(np.mean([a[i] == b[i] for i in common])) if common else None,
            "kappa_exact_set": cohen_kappa([a[i] for i in common], [b[i] for i in common])}
