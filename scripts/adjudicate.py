"""Third blind matcher for the threats on which the two matchers disagree.

The third model gets exactly the same instruction, rules and threat text as the two matchers
(blindspots.matcher.match_threats), in the shuffled queue order, with no model, variant or option shown.
Final label per threat = per-control majority of the three matchers (a control counts when at least two
of the three name it). The third matcher's own label is kept for a sensitivity analysis.

  python scripts/adjudicate.py label  --max-spend 4.2 [--limit 20]   # label the disagreement queue
  python scripts/adjudicate.py apply  [--rule majority|third]        # write final labels into the queue
  python scripts/adjudicate.py check  --max-spend 0.5                # agreement check on the audit sample

Outputs: audit/sl5_facility/third_matcher_labels.csv, audit/sl5_facility/third_matcher_check.{csv,json}
"""
import argparse
import csv
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import _common  # noqa: F401
from blindspots import AUDIT_DIR, RUNS_DIR
from blindspots.audit import cohen_kappa
from blindspots.llm import OpenRouterClient
from blindspots.matcher import BATCH, match_threats, threat_text
from blindspots.observers import raw_path

SPEC = "sl5_facility"
THIRD = "anthropic/claude-fable-5.2"
ALL = RUNS_DIR / "all_models"
AUD = AUDIT_DIR / SPEC
OUT = AUD / "third_matcher_labels.csv"


def read(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(rows, p):
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def norm(label):
    label = (label or "").strip()
    if not label or label.lower() == "none":
        return "none"
    return ";".join(sorted(x.strip().upper() for x in label.split(";") if x.strip()))


def as_set(label):
    return set() if norm(label) == "none" else set(norm(label).split(";"))


def threat_for(key):
    """The original threat record (the same fields the two matchers were shown)."""
    prompt, variant, model, run, idx = key.split("|")
    rec = json.loads(raw_path(SPEC, prompt, variant, model, int(run), ALL).read_text(encoding="utf-8"))
    return rec["threats"][int(idx)]


def adapt_params(client, effort, limit=2000):
    """Two run-time changes for the third matcher only; everything else is the shared matcher configuration.
    1. Its endpoint refuses reasoning: {enabled: false} (HTTP 400 "Reasoning is mandatory"), so the lowest
       reasoning effort is requested instead.
    2. A lower completion ceiling keeps the spending guard's worst-case estimate small (answers are short)."""
    orig = client.build_params

    def build_params(model, *a, **kw):
        p = orig(model, *a, **kw)
        p["reasoning"] = {"effort": effort}
        p["max_tokens"] = min(p.get("max_tokens", limit), limit)
        return p
    client.build_params = build_params


def label_items(items, tag, max_spend, workers, effort="minimal", model=THIRD):
    """items: [(item_id, threat_dict)] -> {item_id: label}. Batches of BATCH, same prompt as the matchers."""
    client = OpenRouterClient(max_spend=max_spend)
    adapt_params(client, effort)
    chunks = [items[i:i + BATCH] for i in range(0, len(items), BATCH)]
    out = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(match_threats, client, model, SPEC, [t for _, t in ch], f"{tag}|c{j}"): (j, ch)
                for j, ch in enumerate(chunks)}
        for fu in as_completed(futs):
            j, ch = futs[fu]
            try:
                labs = fu.result()
            except Exception as e:  # noqa: BLE001
                print(f"  FAIL chunk {j}: {str(e)[:200]}", flush=True)
                continue
            for (iid, _), lab in zip(ch, labs):
                out[iid] = ";".join(lab) or "none"
            print(f"  chunk {j + 1}/{len(chunks)} ok (spent ${client.spent:.3f})", flush=True)
    return out


def cmd_label(a):
    q = read(AUD / "disagreements_to_label.csv")
    key = {r["item_id"]: r["key"] for r in read(AUD / "disagreements_key.csv")}
    done = {r["item_id"]: r for r in read(OUT)} if OUT.exists() else {}
    todo = [r for r in q if r["item_id"] not in done][: a.limit]
    items = []
    for r in todo:
        t = threat_for(key[r["item_id"]])
        assert threat_text(t) == r["threat"], f"text mismatch for {r['item_id']}"
        items.append((r["item_id"], t))
    print(f"{len(q)} disagreement items, {len(done)} already labelled, {len(items)} to label with {THIRD}")
    labs = label_items(items, "third", a.max_spend, a.workers, a.effort, a.model)
    for r in q:
        if r["item_id"] in labs:
            done[r["item_id"]] = {"item_id": r["item_id"], "matcher_a": norm(r["option_1"]),
                                  "matcher_b": norm(r["option_2"]), "third": norm(labs[r["item_id"]])}
    rows = []
    for r in q:
        if r["item_id"] not in done:
            continue
        d = done[r["item_id"]]
        votes = Counter(c for s in (d["matcher_a"], d["matcher_b"], d["third"]) for c in as_set(s))
        d["majority"] = ";".join(sorted(c for c, n in votes.items() if n >= 2)) or "none"
        rows.append(d)
    if rows:
        write(rows, OUT)
    print(f"{len(rows)} of {len(q)} items labelled -> {OUT}")


def cmd_apply(a):
    lab = {r["item_id"]: r for r in read(OUT)}
    q = read(AUD / "disagreements_to_label.csv")
    missing = [r["item_id"] for r in q if r["item_id"] not in lab]
    if missing:
        raise SystemExit(f"{len(missing)} items have no third-matcher label yet")
    prev = AUD / "disagreements_to_label.previous_labels.csv"
    if not prev.exists():
        shutil.copy2(AUD / "disagreements_to_label.csv", prev)
    col = "majority" if a.rule == "majority" else "third"
    for r in q:
        r["hand_label"] = lab[r["item_id"]][col]
        r["note"] = (f"majority of three blind matchers (third: {THIRD})" if a.rule == "majority"
                     else f"third blind matcher alone ({THIRD})")
    write(q, AUD / "disagreements_to_label.csv")
    c = Counter()
    for r in lab.values():
        c["third == matcher_a"] += r["third"] == r["matcher_a"]
        c["third == matcher_b"] += r["third"] == r["matcher_b"]
        c["third differs from both"] += r["third"] not in (r["matcher_a"], r["matcher_b"])
        c["final label is none"] += r[col] == "none"
    print(f"applied rule '{a.rule}' to {len(q)} items:", dict(c))


def cmd_check(a):
    """Audit sample, labelled once more by the third matcher in fresh batches.
    positive / negative strata: does the third matcher agree with what both matchers agreed on?
    disagreement stratum: does the third matcher repeat its own earlier label (test-retest)?"""
    key = read(AUD / "sample_audit_key.csv")
    first = {r["item_id"]: r for r in read(OUT)}
    items = [(r["item_id"], threat_for(r["key"])) for r in key]
    labs = label_items(items, "check", a.max_spend, a.workers, a.effort, a.model)
    rows, res = [], {}
    for r in key:
        if r["item_id"] not in labs:
            continue
        ref = first[r["item_id"]]["third"] if r["stratum"] == "disagreement" else norm(r["matcher_label"])
        rows.append({"item_id": r["item_id"], "stratum": r["stratum"], "reference": ref,
                     "third_check": norm(labs[r["item_id"]])})
    write(rows, AUD / "third_matcher_check.csv")
    for s in ("positive", "negative", "disagreement"):
        v = [(x["reference"], x["third_check"]) for x in rows if x["stratum"] == s]
        res[s] = {"n": len(v), "exact_agreement": sum(m == h for m, h in v) / len(v) if v else None}
    both = [(x["reference"], x["third_check"]) for x in rows if x["stratum"] != "disagreement"]
    res["matchers_agree_strata"] = {
        "n": len(both), "reference": "label both matchers agreed on",
        "exact_agreement": sum(m == h for m, h in both) / len(both),
        "kappa_exact_set": cohen_kappa([m for m, _ in both], [h for _, h in both]),
        "kappa_any_vs_none": cohen_kappa([m != "none" for m, _ in both], [h != "none" for _, h in both])}
    res["disagreement"]["reference"] = "the third matcher's own first label (test-retest in new batches)"
    (AUD / "third_matcher_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["label", "apply", "check"])
    ap.add_argument("--max-spend", type=float, default=0.5)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--effort", default="minimal")
    ap.add_argument("--model", default=THIRD, help="endpoint of the third matcher (e.g. its :batch tier)")
    ap.add_argument("--rule", default="majority", choices=["majority", "third"])
    a = ap.parse_args()
    {"label": cmd_label, "apply": cmd_apply, "check": cmd_check}[a.cmd](a)
