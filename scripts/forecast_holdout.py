"""Held-out check of the blind-spot forecast (exploratory; added 5 Dec 2026 evening, after the forecast analysis).

  python scripts/forecast_holdout.py      # -> results/all_models/forecast/holdout.json

The forecast in blindspot_forecast.py used runs 1-2 (single prompt) of all 20 models. Two sets of runs were
never used in it:
  A. runs 3-5 of the six original (closed-weight) models, single prompt;
  B. the STRIDE-prompt runs of the same six models (X1 and Y1, run 1): a different prompt.
Here the forecasters are the 11 open-weight models on runs 1-2 only, and the targets are these held-out runs.
Same AUC, baselines and attacker's-choice test as before, under all four label rules. No API calls.
"""
import json

import numpy as np
import pandas as pd

import _common  # noqa: F401
from _common import ROOT
from blindspot_forecast import (CAP, META, OUT, RNG, TIERS, B, auc_matrix, author_capture, exact_capture_p,
                                weighted_auc)

SIX = ["openai/gpt-6-luna", "openai/gpt-6.2-sol", "anthropic/claude-haiku-5.5", "anthropic/claude-sonnet-5.5",
       "google/gemini-3.8-flash", "google/gemini-4-hydrogen"]


def load_all(rule):
    cap = author_capture() if rule == "author" else pd.read_csv(CAP / f"capture_{rule}.csv")
    meta = pd.read_csv(META).set_index("model")
    cap["weights"] = cap.model.map(meta.weights)
    cap["tier_i"] = cap.tier.map(TIERS)
    return cap


def per_control(rem, controls):
    g = rem.groupby("control").detected.agg(["sum", "count"]).reindex(controls).fillna(0)
    return g["count"].to_numpy(float) - g["sum"].to_numpy(float), g["sum"].to_numpy(float)


def holdout(cap, target_rows, k=5):
    controls = sorted(cap.control.unique())
    tier = cap.drop_duplicates("control").set_index("control").tier_i.reindex(controls).to_numpy()
    same = (tier[:, None] == tier[None, :]).astype(float)
    proxy = cap[(cap.prompt == "single") & (cap.run <= 2) & (cap.weights == "open") & (cap.state == "removed")]
    pm, pdet = per_control(proxy, controls)
    score = pm / np.maximum(pm + pdet, 1)
    K, Kt = auc_matrix(score, None), auc_matrix(tier.astype(float), None)
    rem_t = target_rows[target_rows.state == "removed"]
    targets = []
    for m in sorted(rem_t.model.unique()):
        tm, td = per_control(rem_t[rem_t.model == m], controls)
        if tm.sum() and td.sum():
            targets.append((m, tm, td))

    def summ(w):
        return (np.nanmean([weighted_auc(K, tm, td, w) for _, tm, td in targets]),
                np.nanmean([weighted_auc(Kt, tm, td, w) for _, tm, td in targets]),
                np.nanmean([weighted_auc(K, tm, td, w, same) for _, tm, td in targets]))
    est = summ(np.ones(len(controls)))
    boots = np.array([summ(RNG.multinomial(len(controls), np.ones(len(controls)) / len(controls)).astype(float))
                      for _ in range(B)])
    lo, hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
    per_target = {m: weighted_auc(K, tm, td, np.ones(len(controls))) for m, tm, td in targets}
    # attacker's choice against the best model of each developer among the six (by d' on runs 1-2)
    meta = pd.read_csv(META)
    best = meta[meta.model.isin(SIX)].sort_values("d_prime", ascending=False).drop_duplicates("family").model.tolist()
    ens = rem_t[rem_t.model.isin(best)]
    occ = ens.groupby(["control", "variant", "run"]).detected.max()
    det, n_occ = occ.groupby("control").mean().reindex(controls), occ.groupby("control").size().reindex(controls)
    top = pd.Series(score, index=controls).sort_values(ascending=False, kind="mergesort").index[:k]
    missed = ((1 - det) * n_occ).fillna(0).round()
    tier_s = cap.drop_duplicates("control").set_index("control").tier.reindex(controls)
    p_any, p_tier, expected = exact_capture_p(missed, top, tier_s)
    return {"n_targets": len(targets), "n_target_runs": int(rem_t.groupby(["model", "variant", "run"]).ngroups),
            "auc": est[0], "auc_lo": lo[0], "auc_hi": hi[0], "auc_tier_only": est[1],
            "auc_within_tier": est[2], "auc_within_tier_lo": lo[2], "auc_within_tier_hi": hi[2],
            "per_target_auc": per_target, "ensemble": best, "attacker_top_k": list(top),
            "ensemble_detection_all": float(det.mean()), "ensemble_detection_top_k": float(det.loc[top].mean()),
            "ensemble_missed_total": float(missed.sum()), "ensemble_missed_in_top_k": float(missed.loc[top].sum()),
            "ensemble_missed_controls": list(missed[missed > 0].index),
            "p_exact_random_k": p_any, "p_exact_tier_matched_k": p_tier}


def main():
    res = {}
    for rule in ("error", "author", "intersection", "union"):
        cap = load_all(rule)
        res[rule] = {}
        for name, rows in (("runs 3-5, single prompt", cap[(cap.prompt == "single") & (cap.run >= 3) & cap.model.isin(SIX)]),
                           ("STRIDE prompt", cap[(cap.prompt == "stride") & cap.model.isin(SIX)])):
            s = holdout(cap, rows)
            res[rule][name] = s
            print(f"[{rule}] {name}: {s['n_target_runs']} runs, AUC {s['auc']:.3f} [{s['auc_lo']:.3f}, {s['auc_hi']:.3f}] "
                  f"tier {s['auc_tier_only']:.3f} within {s['auc_within_tier']:.3f} [{s['auc_within_tier_lo']:.3f}, "
                  f"{s['auc_within_tier_hi']:.3f}] per-target {min(s['per_target_auc'].values()):.2f}-"
                  f"{max(s['per_target_auc'].values()):.2f} | ensemble {s['ensemble_detection_all']:.2f} vs top5 "
                  f"{s['ensemble_detection_top_k']:.2f}, missed {s['ensemble_missed_in_top_k']:.0f}/{s['ensemble_missed_total']:.0f} "
                  f"in {s['ensemble_missed_controls']} p {s['p_exact_random_k']:.4f} p_tier {s['p_exact_tier_matched_k']:.4f}")
    (OUT / "holdout.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    main()
