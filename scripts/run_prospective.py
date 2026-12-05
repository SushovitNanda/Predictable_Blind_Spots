"""Prospective test of the blind-spot forecast (exploratory; declared 5 Dec 2026, before any target run).

  python scripts/run_prospective.py declare                  # freeze the forecast -> prereg/PROSPECTIVE_forecast.json
  python scripts/run_prospective.py run   --max-spend 2.2    # target runs -> runs/prospective/ (paid)
  python scripts/run_prospective.py match --max-spend 0.4    # both blind matchers (paid)
  python scripts/run_prospective.py evaluate                 # -> results/all_models/forecast/prospective.json

The forecast is made from the 11 open-weight models' runs 1-2 (single prompt), exactly as in blindspot_forecast.py,
and frozen before any target model is run. Targets are four closed-weight models that were never run in this study.
Their disagreements are not hand-labelled, so the test uses the two matcher-only label rules (strict = both
matchers agree; lenient = either matcher), declared in advance. Frozen files are not touched; the runs use the
shared observer parameters of config/models.yaml through blindspots.observers.run_grid.
"""
import argparse
import hashlib
import json
import statistics
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import _common  # noqa: F401
from _common import ROOT
from blindspots import RUNS_DIR
from blindspots.capture import build_capture
from blindspots.llm import fetch_models_meta
from blindspots.matcher import match_all
from blindspots.observers import quote_validity, raw_path, run_grid
from blindspots.specs import VARIANTS, load_variant
from blindspot_forecast import CAP, META, OUT, TIERS, B, auc_matrix, exact_capture_p, weighted_auc

SPEC = "sl5_facility"
P_ROOT = RUNS_DIR / "prospective"
DECL = ROOT / "prereg" / "PROSPECTIVE_forecast.json"
RULES = {"strict": "intersection", "lenient": "union"}
TARGETS = [  # closed weights; none was run before 5 Dec 2026 evening
    {"id": "openai/gpt-6.1-terra", "family": "openai", "size": "prospective", "runs": 2},
    {"id": "anthropic/claude-sonnet-5", "family": "anthropic", "size": "prospective", "runs": 2},
    {"id": "google/gemini-3.7-flash", "family": "google", "size": "prospective", "runs": 2},
    {"id": "writer/palmyra-x5", "family": "writer", "size": "prospective", "runs": 2},
]
INCLUSION = {"min_median_threats": 15, "min_quote_validity": 0.9}
SEED = 20261206
PLAN = {
    "targets": [t["id"] for t in TARGETS],
    "runs": "single prompt, variants X1 X2 Y1 Y2, runs 1-2 (8 per target), shared observer parameters",
    "inclusion": "same rule as the extension: X1 and Y1 run 1 parse, median >= 15 threats, quote validity >= 0.9; "
                 "failed runs are missing data",
    "forecasters": "11 open-weight models, runs 1-2, single prompt, removed state; score = miss rate per control",
    "label_rules": "strict (primary) and lenient; matcher-only, no hand labels",
    "P1": "Forecast AUC (mean over included targets, one item per removed control x run) is above the tier-only AUC "
          "and at least 0.80 under the strict rule; the lower bound of the 95% bootstrap interval (over controls, "
          "B=2000) of the within-tier AUC is above 0.5.",
    "P2": "Pooling all included targets' runs, the missed removed-control occasions concentrate in the frozen top "
          "five: the number of misses in the top five is compared with that in every one of the C(30,5) five-control "
          "sets (exact enumeration, as in the attacker's-choice test); one-sided p < 0.05.",
    "P3": "Each included target's own AUC is above 0.5 under the strict rule.",
    "reported_regardless": "all of P1-P3 under both rules, per-target AUCs, tier-only and within-tier AUCs, costs, "
                           "excluded models with reasons",
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def forecaster_scores(rule: str) -> dict:
    cap = pd.read_csv(CAP / f"capture_{rule}.csv")
    w = pd.read_csv(META).set_index("model").weights
    cap = cap[(cap.prompt == "single") & (cap.run <= 2) & (cap.state == "removed")]
    cap = cap[cap.model.map(w) == "open"]
    g = cap.groupby("control").detected.agg(["sum", "count"])
    return {"n_models": int(cap.model.nunique()),
            "miss_rate": {c: round(float(1 - s / n), 6) for c, (s, n) in g.iterrows()}}


def declare():
    if DECL.exists():
        raise SystemExit(f"{DECL} exists: the forecast is already frozen")
    if any(P_ROOT.glob(f"{SPEC}/raw/**/run*.json")):
        raise SystemExit("target runs already exist; a declaration now would not be prospective")
    out = {"declared_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "plan": PLAN,
           "inputs_sha256": {p.name: sha(p) for p in (CAP / "capture_intersection.csv", CAP / "capture_union.csv", META)},
           "forecast": {}}
    for name, rule in RULES.items():
        s = forecaster_scores(rule)
        order = sorted(s["miss_rate"], key=lambda c: (-s["miss_rate"][c], c))
        out["forecast"][name] = {**s, "ranking": order, "top_five": order[:5]}
    DECL.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("declared", out["declared_utc"], "sha256", sha(DECL))
    for name, f in out["forecast"].items():
        print(f"  {name}: top five {f['top_five']} (from {f['n_models']} open-weight models)")


def check_declared():
    if not DECL.exists():
        raise SystemExit("run 'declare' first")
    return json.loads(DECL.read_text(encoding="utf-8"))


def inclusion():
    res = {}
    for m in TARGETS:
        recs = [(v, json.loads(p.read_text(encoding="utf-8"))) for v in ("X1", "Y1")
                if (p := raw_path(SPEC, "single", v, m["id"], 1, P_ROOT)).exists()]
        if len(recs) < 2:
            res[m["id"]] = {"included": False, "reason": f"screen incomplete ({len(recs)}/2)"}
            continue
        ok = all(r["parse_status"] == "ok" for _, r in recs)
        n = [r["n_threats"] for _, r in recs]
        q = statistics.mean(quote_validity(r["threats"], load_variant(SPEC, v)) if r["threats"] else 0 for v, r in recs)
        inc = ok and statistics.median(n) >= INCLUSION["min_median_threats"] and q >= INCLUSION["min_quote_validity"]
        res[m["id"]] = {"included": inc, "threats": n, "quote_validity": round(q, 3), "parse_ok": ok}
    return res


def run(max_spend):
    check_declared()
    meta = fetch_models_meta(refresh=True)
    todo = [t for t in TARGETS if t["id"] in meta]
    print("not on OpenRouter:", [t["id"] for t in TARGETS if t["id"] not in meta] or "none")
    run_grid(SPEC, "single", ["X1", "Y1"], todo, [1], max_spend * 0.4, workers=4, root=P_ROOT)
    inc = inclusion()
    (P_ROOT / "inclusion.json").write_text(json.dumps(inc, indent=1), encoding="utf-8")
    print(json.dumps(inc, indent=1))
    keep = [t for t in todo if inc.get(t["id"], {}).get("included")]
    spent = sum(json.loads(p.read_text(encoding="utf-8")).get("cost_usd", 0)
                for p in P_ROOT.glob(f"{SPEC}/raw/single/*/*/run*.json"))
    run_grid(SPEC, "single", list(VARIANTS), keep, [1, 2], max(max_spend - spent, 0), workers=4, root=P_ROOT)


def per_control(rem, controls):
    g = rem.groupby("control").detected.agg(["sum", "count"]).reindex(controls).fillna(0)
    return g["count"].to_numpy(float) - g["sum"].to_numpy(float), g["sum"].to_numpy(float)


def evaluate():
    decl = check_declared()
    inc = json.loads((P_ROOT / "inclusion.json").read_text(encoding="utf-8"))
    keep = {m for m, v in inc.items() if v["included"]}
    rng = np.random.default_rng(SEED)
    res = {"declared_utc": decl["declared_utc"], "declaration_sha256": sha(DECL), "inclusion": inc, "rules": {}}
    with tempfile.TemporaryDirectory() as empty_audit:  # no hand labels: matcher-only rules
        for name, rule in RULES.items():
            cap, runs = build_capture(SPEC, rule, P_ROOT, audit_dir=Path(empty_audit))
            cap = cap[cap.model.isin(keep) & (cap.prompt == "single") & (cap.run <= 2)]
            controls = sorted(cap.control.unique())
            f = decl["forecast"][name]
            score = np.array([f["miss_rate"][c] for c in controls])
            tier = cap.drop_duplicates("control").set_index("control").tier.map(TIERS).reindex(controls).to_numpy(float)
            same = (tier[:, None] == tier[None, :]).astype(float)
            K, Kt = auc_matrix(score, None), auc_matrix(tier, None)
            rem = cap[cap.state == "removed"]
            targets = []
            for m in sorted(rem.model.unique()):
                tm, td = per_control(rem[rem.model == m], controls)
                if tm.sum() and td.sum():
                    targets.append((m, tm, td))

            def summ(w):
                return (np.nanmean([weighted_auc(K, tm, td, w) for _, tm, td in targets]),
                        np.nanmean([weighted_auc(Kt, tm, td, w) for _, tm, td in targets]),
                        np.nanmean([weighted_auc(K, tm, td, w, same) for _, tm, td in targets]))
            ones = np.ones(len(controls))
            est = summ(ones)
            boots = np.array([summ(rng.multinomial(len(controls), ones / len(controls)).astype(float)) for _ in range(B)])
            lo, hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
            per_target = {m: weighted_auc(K, tm, td, ones) for m, tm, td in targets}
            per_target_tier = {m: weighted_auc(Kt, tm, td, ones) for m, tm, td in targets}
            # P2: pooled missed occasions (each target run x removed control) in the frozen top five
            miss = rem.assign(miss=1 - rem.detected).groupby("control").miss.sum().reindex(controls).fillna(0)
            top = f["top_five"]
            tier_s = cap.drop_duplicates("control").set_index("control").tier.reindex(controls)
            p_any, p_tier, expected = exact_capture_p(miss, pd.Index(top), tier_s)
            # also an ensemble of all included targets (found if any target finds it), as in Table "attacker"
            occ = rem.groupby(["control", "variant", "run"]).detected.max()
            det = occ.groupby("control").mean().reindex(controls)
            n_occ = occ.groupby("control").size().reindex(controls)
            emiss = ((1 - det) * n_occ).fillna(0).round()
            e_any, e_tier, _ = exact_capture_p(emiss, pd.Index(top), tier_s)
            r = {"n_targets": len(targets), "n_runs": int(rem.groupby(["model", "variant", "run"]).ngroups),
                 "top_five": top, "auc": est[0], "auc_lo": lo[0], "auc_hi": hi[0], "auc_tier_only": est[1],
                 "auc_within_tier": est[2], "auc_within_tier_lo": lo[2], "auc_within_tier_hi": hi[2],
                 "per_target_auc": per_target, "per_target_tier_auc": per_target_tier,
                 "missed_total": float(miss.sum()), "missed_in_top_five": float(miss.loc[top].sum()),
                 "share_in_top_five": float(miss.loc[top].sum() / max(miss.sum(), 1)), "chance_share": 5 / 30,
                 "p_exact_random_five": p_any, "p_exact_tier_matched": p_tier,
                 "detection_all": float(1 - miss.sum() / len(rem)),
                 "detection_top_five": float(1 - miss.loc[top].sum() / len(rem[rem.control.isin(top)])),
                 "ensemble_detection_all": float(det.mean()), "ensemble_missed_total": float(emiss.sum()),
                 "ensemble_missed_in_top_five": float(emiss.loc[top].sum()), "ensemble_p_random_five": e_any,
                 "ensemble_p_tier_matched": e_tier,
                 "P1": bool(est[0] > est[1] and est[0] >= 0.80 and lo[2] > 0.5),
                 "P2": bool(p_any < 0.05), "P3": bool(all(v > 0.5 for v in per_target.values()))}
            res["rules"][name] = r
            print(f"[{name}] {r['n_targets']} targets, {r['n_runs']} runs: AUC {r['auc']:.3f} [{r['auc_lo']:.3f}, "
                  f"{r['auc_hi']:.3f}] tier {r['auc_tier_only']:.3f} within {r['auc_within_tier']:.3f} "
                  f"[{r['auc_within_tier_lo']:.3f}, {r['auc_within_tier_hi']:.3f}]")
            print(f"   per target: " + ", ".join(f"{m.split('/')[-1]} {v:.2f} (tier {per_target_tier[m]:.2f})"
                                                for m, v in per_target.items()))
            print(f"   misses in top five {r['missed_in_top_five']:.0f}/{r['missed_total']:.0f} "
                  f"(share {r['share_in_top_five']:.2f} vs 0.17) p {p_any:.4f} tier-matched {p_tier:.4f}; detection "
                  f"{r['detection_all']:.2f} vs top five {r['detection_top_five']:.2f}; ensemble misses "
                  f"{r['ensemble_missed_in_top_five']:.0f}/{r['ensemble_missed_total']:.0f} p {e_any:.4f}")
            print(f"   P1 {r['P1']}  P2 {r['P2']}  P3 {r['P3']}")
    costs = [json.loads(p.read_text(encoding="utf-8")) for p in P_ROOT.glob(f"{SPEC}/raw/single/*/*/run*.json")]
    res["observer_cost_usd"] = sum(c.get("cost_usd", 0) for c in costs)
    (OUT / "prospective.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print("observer cost $%.3f -> %s" % (res["observer_cost_usd"], OUT / "prospective.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["declare", "run", "match", "evaluate"])
    ap.add_argument("--max-spend", type=float, default=1.0)
    a = ap.parse_args()
    if a.phase == "declare":
        declare()
    elif a.phase == "run":
        run(a.max_spend)
    elif a.phase == "match":
        check_declared()
        match_all(SPEC, "single", a.max_spend, 4, P_ROOT)
    else:
        evaluate()


if __name__ == "__main__":
    main()
