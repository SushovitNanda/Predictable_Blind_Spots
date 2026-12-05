"""Task A9: check the analysis code against known answers before any real run (§18).

  1. Proposition: Chapman with two correlated lists matches p/(p + ρ(1−p)).
  2. Estimators: bias and 95% interval coverage against known N under family dependence.
  3. Wording test: with no wording effect, the run-level permutation test rejects ≈5% of the time.
  4. Tier-adjusted φ: independent reviewers with tiered difficulty give φ ≈ 0 (unadjusted φ > 0).
  5. H1 tier-trend test: with no tier effect, rejects ≈5% of the time.

Usage: python scripts/simulation_checks.py [--quick]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from blindspots import RESULTS_DIR, dependence, estimators, noise, sdt, simulate  # noqa: E402


def check_proposition(reps=200):
    p, rho, N = 0.5, 0.4, 1000
    ratios = [estimators.chapman_pairs(np.vstack([simulate.bivariate_bernoulli(N, p, rho, seed=s)]))["N_hat"] / N
              for s in range(reps)]
    expected = estimators.proposition_ratio(p, p, rho)
    got = float(np.mean(ratios))
    return {"expected": expected, "simulated_mean": got, "pass": abs(got - expected) < 0.01}


def check_estimators(reps=100, B=100, N=60):
    fams = ["a", "a", "b", "b", "c", "c"]
    tiers = np.array((["easy"] * (N // 3)) + (["medium"] * (N // 3)) + (["hard"] * (N - 2 * (N // 3))))
    out = {}
    for label, sd_family in (("independent_items_heterogeneous", 0.0), ("family_dependence", 1.0)):
        rows = {k: [] for k in estimators.ESTIMATORS}
        for s in range(reps):
            Y = simulate.correlated_lists(N, 6, fams, p=0.5, sd_item=0.6, sd_family=sd_family, tiers=tiers, seed=s)
            # 2 items per control, like Stage 1 (control x wording)
            clusters = np.repeat(np.arange(N // 2), 2)
            strata = tiers
            res = estimators.cluster_bootstrap(Y, clusters, strata, fams, B=B, seed=s)
            for k, v in res.items():
                rows[k].append((v["N_hat"], v["lo"] <= N <= v["hi"], v["width"]))
        out[label] = {k: {"bias": float(np.mean([r[0] for r in v]) - N), "coverage": float(np.mean([r[1] for r in v])),
                          "median_width": float(np.median([r[2] for r in v]))} for k, v in rows.items()}
    fam = out["family_dependence"]
    out["pass"] = bool(fam["loglinear_family"]["coverage"] >= 0.80
                       and fam["chapman_pairs"]["bias"] < fam["loglinear_family"]["bias"])
    return out


def check_h2_type1(reps=200, n_perm=500):
    rej = 0
    for s in range(reps):
        cap = simulate.simulate_capture(n_runs=5, sd_wording=0.0, sd_family=0.5, seed=1000 + s)
        rej += noise.test_h2(cap, n_perm=n_perm, seed=s)["H2_p"] < 0.05
    rate = rej / reps
    return {"rejection_rate": rate, "reps": reps, "pass": 0.01 <= rate <= 0.09}


def check_h2_power(reps=50, n_perm=500, sd_wording=0.6):
    rej = sum(noise.test_h2(simulate.simulate_capture(n_runs=5, sd_wording=sd_wording, seed=2000 + s),
                            n_perm=n_perm, seed=s)["H2_p"] < 0.05 for s in range(reps))
    return {"sd_wording_logit": sd_wording, "power": rej / reps}


def check_phi(reps=30):
    adj, unadj = [], []
    for s in range(reps):
        cap = simulate.simulate_capture(n_runs=5, sd_item=0.0, sd_family=0.0, sd_model=0.0, model_skill_sd=0.0, seed=3000 + s)
        pdd = dependence.PlantedData(cap)
        a = dependence.phi_by_class(pdd, adjusted=True)
        u = dependence.phi_by_class(pdd, adjusted=False)
        adj.append(a["diff_family"]); unadj.append(u["diff_family"])
    return {"phi_adjusted_mean": float(np.mean(adj)), "phi_unadjusted_mean": float(np.mean(unadj)),
            "pass": abs(np.mean(adj)) < 0.03 and np.mean(unadj) > 0.1}


def check_h1_type1(reps=100):
    rej = 0
    for s in range(reps):
        cap = simulate.simulate_capture(n_runs=5, seed=4000 + s)
        # remove tier effect: relabel tiers at random within category
        rng = np.random.default_rng(s)
        ctrl = cap[["control", "category"]].drop_duplicates()
        newt = {}
        for cat, g in ctrl.groupby("category"):
            labs = rng.permutation(["easy", "easy", "medium", "medium", "hard", "hard"][:len(g)])
            newt.update(dict(zip(g.control, labs)))
        cap = cap.assign(tier=cap.control.map(newt))
        # data generated with tier effects tied to the *original* tiers, so the relabelled tiers carry none
        rej += sdt.test_h1(cap, n_perm=1000, seed=s)["H1b_p"] < 0.05
    rate = rej / reps
    return {"rejection_rate": rate, "pass": rate <= 0.09}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="fewer repetitions (smoke test)")
    a = ap.parse_args()
    q = a.quick
    out_dir = RESULTS_DIR / "simulation_checks"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, fn, kw in [
        ("1_proposition", check_proposition, {"reps": 50 if q else 200}),
        ("2_estimators", check_estimators, {"reps": 20 if q else 100, "B": 60 if q else 150}),
        ("3_h2_type1", check_h2_type1, {"reps": 40 if q else 200, "n_perm": 300 if q else 500}),
        ("3b_h2_power", check_h2_power, {"reps": 20 if q else 50, "n_perm": 300 if q else 500}),
        ("4_phi_tier_adjusted", check_phi, {"reps": 10 if q else 30}),
        ("5_h1_type1", check_h1_type1, {"reps": 30 if q else 100}),
    ]:
        t0 = time.time()
        results[name] = fn(**kw)
        status = results[name].get("pass")
        print(f"{name}: {'PASS' if status else ('FAIL' if status is False else 'info')} ({time.time() - t0:.0f}s)")
        print("   ", json.dumps(results[name], default=float)[:600])
    (out_dir / ("checks_quick.json" if q else "checks.json")).write_text(json.dumps(results, indent=1, default=float))
    print(f"saved to {out_dir}")


if __name__ == "__main__":
    main()
