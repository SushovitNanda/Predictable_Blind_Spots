"""Sensitivity of the blind-spot forecast to the four flat controls (exploratory; added 6 Dec 2026).

  python scripts/forecast_sensitivity.py     # -> results/all_models/forecast/sensitivity_without_flat.json

Four controls have a margin (H - F) below 0.10 under every label rule: C04, C11, C15 and C17. Reports about them
hardly depend on whether the control is in place, and three of them (C04, C15, C17) are in the open-weight models'
top five. One could argue that the forecast mainly predicts misses on items whose removed wording never gives the
weakness away. This script drops the four controls and recomputes, on the remaining 26:
  1. the retrospective forecast (open-weight proxy -> closed-weight targets, runs 1-2), all four label rules;
  2. the attacker's-choice test (top five of the remaining controls, exact enumeration over C(26,5));
  3. the held-out check (runs 3-5 and the STRIDE prompt of the six original models), all four label rules;
  4. the prospective test, using the frozen ranking of prereg/PROSPECTIVE_forecast.json restricted to the 26
     controls (its top five becomes the first five of the frozen ranking that remain), strict and lenient rules.
No API calls. The frozen declaration is only read.
"""
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import _common  # noqa: F401
from blindspot_forecast import OUT, TIERS, B, attacker, auc_matrix, exact_capture_p, forecast, load, weighted_auc
from forecast_holdout import SIX, holdout, load_all
from run_prospective import DECL, P_ROOT, RULES, SEED, SPEC, per_control
from blindspots.capture import build_capture

FLAT = ["C04", "C11", "C15", "C17"]
OPEN_CLOSED = dict(proxy_filter=lambda m: m.weights == "open", target_filter=lambda m: m.weights == "closed")


def retrospective(rule):
    cap = load(rule)
    out = {}
    for label, c in (("all 30 controls", cap), ("without C04 C11 C15 C17", cap[~cap.control.isin(FLAT)])):
        s, per = forecast(c, **OPEN_CLOSED)
        att, _ = attacker(c)
        a = att["best closed model per developer"]
        out[label] = {**s, "per_target_auc_min": float(per.auc.min()), "per_target_auc_max": float(per.auc.max()),
                      "attacker_top_k": a["attacker_top_k"],
                      "ensemble_missed_in_top_k": a["ensemble_missed_occasions_in_top_k"],
                      "ensemble_missed_total": a["ensemble_missed_occasions_total"],
                      "p_exact_random_k": a["p_exact_random_k"], "p_exact_tier_matched_k": a["p_exact_tier_matched_k"]}
    return out


def held_out(rule):
    cap = load_all(rule)
    cap = cap[~cap.control.isin(FLAT)]
    return {name: holdout(cap, rows) for name, rows in (
        ("runs 3-5, single prompt", cap[(cap.prompt == "single") & (cap.run >= 3) & cap.model.isin(SIX)]),
        ("STRIDE prompt", cap[(cap.prompt == "stride") & cap.model.isin(SIX)]))}


def prospective():
    decl = json.loads(DECL.read_text(encoding="utf-8"))
    inc = json.loads((P_ROOT / "inclusion.json").read_text(encoding="utf-8"))
    keep = {m for m, v in inc.items() if v["included"]}
    rng = np.random.default_rng(SEED)
    res = {}
    with tempfile.TemporaryDirectory() as empty_audit:
        for name, rule in RULES.items():
            cap, _ = build_capture(SPEC, rule, P_ROOT, audit_dir=Path(empty_audit))
            cap = cap[cap.model.isin(keep) & (cap.prompt == "single") & (cap.run <= 2) & ~cap.control.isin(FLAT)]
            controls = sorted(cap.control.unique())
            f = decl["forecast"][name]
            score = np.array([f["miss_rate"][c] for c in controls])
            tier = cap.drop_duplicates("control").set_index("control").tier.map(TIERS).reindex(controls).to_numpy(float)
            same = (tier[:, None] == tier[None, :]).astype(float)
            K, Kt = auc_matrix(score, None), auc_matrix(tier, None)
            rem = cap[cap.state == "removed"]
            targets = [(m, *per_control(rem[rem.model == m], controls)) for m in sorted(rem.model.unique())]
            targets = [t for t in targets if t[1].sum() and t[2].sum()]

            def summ(w):
                return (np.nanmean([weighted_auc(K, tm, td, w) for _, tm, td in targets]),
                        np.nanmean([weighted_auc(Kt, tm, td, w) for _, tm, td in targets]),
                        np.nanmean([weighted_auc(K, tm, td, w, same) for _, tm, td in targets]))
            ones = np.ones(len(controls))
            est = summ(ones)
            boots = np.array([summ(rng.multinomial(len(controls), ones / len(controls)).astype(float)) for _ in range(B)])
            lo, hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
            top = [c for c in f["ranking"] if c not in FLAT][:5]
            miss = rem.assign(miss=1 - rem.detected).groupby("control").miss.sum().reindex(controls).fillna(0)
            tier_s = cap.drop_duplicates("control").set_index("control").tier.reindex(controls)
            p_any, p_tier, _ = exact_capture_p(miss, pd.Index(top), tier_s)
            res[name] = {"n_targets": len(targets), "n_controls": len(controls), "top_five": top,
                         "auc": est[0], "auc_lo": lo[0], "auc_hi": hi[0], "auc_tier_only": est[1],
                         "auc_within_tier": est[2], "auc_within_tier_lo": lo[2], "auc_within_tier_hi": hi[2],
                         "per_target_auc": {m: weighted_auc(K, tm, td, ones) for m, tm, td in targets},
                         "missed_total": float(miss.sum()), "missed_in_top_five": float(miss.loc[top].sum()),
                         "share_in_top_five": float(miss.loc[top].sum() / max(miss.sum(), 1)),
                         "chance_share": 5 / len(controls), "p_exact_random_five": p_any,
                         "p_exact_tier_matched": p_tier}
    return res


def main():
    res = {"excluded": FLAT, "retrospective": {}, "held_out": {}}
    for rule in ("error", "author", "intersection", "union"):
        r = res["retrospective"][rule] = retrospective(rule)
        for label, s in r.items():
            print(f"[{rule}] retrospective, {label}: AUC {s['auc']:.3f} [{s['auc_lo']:.3f}, {s['auc_hi']:.3f}] "
                  f"tier {s['auc_tier_only']:.3f} within {s['auc_within_tier']:.3f} [{s['auc_within_tier_lo']:.3f}, "
                  f"{s['auc_within_tier_hi']:.3f}] per-target {s['per_target_auc_min']:.2f}-{s['per_target_auc_max']:.2f}"
                  f" | top5 {s['attacker_top_k']} ensemble misses {s['ensemble_missed_in_top_k']:.0f}/"
                  f"{s['ensemble_missed_total']:.0f} p {s['p_exact_random_k']:.4f} p_tier {s['p_exact_tier_matched_k']:.4f}")
        h = res["held_out"][rule] = held_out(rule)
        for name, s in h.items():
            print(f"[{rule}] held-out {name}: AUC {s['auc']:.3f} [{s['auc_lo']:.3f}, {s['auc_hi']:.3f}] tier "
                  f"{s['auc_tier_only']:.3f} within {s['auc_within_tier']:.3f} | top5 {s['attacker_top_k']} misses "
                  f"{s['ensemble_missed_in_top_k']:.0f}/{s['ensemble_missed_total']:.0f} p {s['p_exact_random_k']:.4f}")
    res["prospective"] = prospective()
    for name, s in res["prospective"].items():
        print(f"[{name}] prospective: AUC {s['auc']:.3f} [{s['auc_lo']:.3f}, {s['auc_hi']:.3f}] tier "
              f"{s['auc_tier_only']:.3f} within {s['auc_within_tier']:.3f} [{s['auc_within_tier_lo']:.3f}, "
              f"{s['auc_within_tier_hi']:.3f}] per-target " + ", ".join(f"{m.split('/')[-1]} {v:.2f}" for m, v in
                                                                        s["per_target_auc"].items()))
        print(f"   top five {s['top_five']}: misses {s['missed_in_top_five']:.0f}/{s['missed_total']:.0f} "
              f"(share {s['share_in_top_five']:.2f} vs {s['chance_share']:.2f}) p {s['p_exact_random_five']:.4f} "
              f"tier-matched {s['p_exact_tier_matched']:.4f}")
    (OUT / "sensitivity_without_flat.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print("->", OUT / "sensitivity_without_flat.json")


if __name__ == "__main__":
    main()
