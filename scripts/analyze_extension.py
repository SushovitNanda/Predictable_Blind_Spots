"""Exploratory extension analyses E1-E4 (prereg/EXTENSION.md). Descriptive only; not part of H1-H4.

Combines the frozen 6-observer grid (runs/) with the included extension models (runs/extension/).
Disagreements between the two matchers are resolved by --policy (default intersection = both agree;
union as the sensitivity bound). Hand labels for the main grid are used where they exist.

Usage: python scripts/analyze_extension.py [--policy intersection|union] [--B 1000]
Output: results/extension/<policy>/
"""
import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

import _common  # noqa: F401,E402
from blindspots import RESULTS_DIR, RUNS_DIR  # noqa: E402
from blindspots.capture import build_capture  # noqa: E402
from blindspots.dependence import family_excess, union_coverage  # noqa: E402
from blindspots.observers import raw_path  # noqa: E402
from blindspots.sdt import TIER_ORDER, hf_table  # noqa: E402

SPEC = "sl5_facility"
EXT = RUNS_DIR / "extension"
PRIMARY = {"openai": "#257de0", "anthropic": "#f47230", "google": "#00b894"}
OTHER = "#8a8f98"
MARKER = {"small": "o", "large": "s", "flagship": "D", "small-open": "^", "tiny": "v"}


def load(policy):
    main, main_runs = build_capture(SPEC, policy, RUNS_DIR)
    ext, ext_runs = build_capture(SPEC, policy, EXT)
    incl = json.loads((EXT / "inclusion.json").read_text()) if (EXT / "inclusion.json").exists() else {}
    keep = [m for m, v in incl.items() if v.get("included")]
    if len(ext):
        ext, ext_runs = ext[ext.model.isin(keep)], ext_runs[ext_runs.model.isin(keep)]
        # a run whose output never parsed (after the retry) is missing data, not "detected nothing"
        def parsed(r):
            p = raw_path(SPEC, r.prompt, r.variant, r.model, int(r.run), EXT)
            return json.loads(p.read_text(encoding="utf-8")).get("parse_status") == "ok"
        ok = {(r.prompt, r.variant, r.model, r.run) for r in ext_runs.itertuples() if parsed(r)}
        failed = [k for k in zip(ext_runs.prompt, ext_runs.variant, ext_runs.model, ext_runs.run) if k not in ok]
        if failed:
            print("dropped failed runs (missing data):", failed)
        ext = ext[[k in ok for k in zip(ext.prompt, ext.variant, ext.model, ext.run)]]
        ext_runs = ext_runs[[k in ok for k in zip(ext_runs.prompt, ext_runs.variant, ext_runs.model, ext_runs.run)]]
    main, main_runs = main[main.prompt == "single"], main_runs[main_runs.prompt == "single"]
    main["set"], ext["set"] = "frozen", "extension"
    main_runs["set"], ext_runs["set"] = "frozen", "extension"
    return pd.concat([main, ext], ignore_index=True), pd.concat([main_runs, ext_runs], ignore_index=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", default="intersection", choices=["intersection", "union"])
    ap.add_argument("--B", type=int, default=1000)
    a = ap.parse_args()
    out = RESULTS_DIR / "extension" / a.policy
    out.mkdir(parents=True, exist_ok=True)
    cap, runs = load(a.policy)
    print(f"{cap.model.nunique()} models ({cap[cap.set == 'extension'].model.nunique()} extension), "
          f"{cap.family.nunique()} developers, {len(runs)} runs")

    # E1: H, F, delta, d', c per model (overall and by tier)
    e1 = hf_table(cap, ["set", "family", "size", "model"], B=a.B)
    e1t = hf_table(cap, ["set", "family", "size", "model", "tier"], B=a.B)
    e1.to_csv(out / "E1_model.csv", index=False)
    e1t.to_csv(out / "E1_model_tier.csv", index=False)
    by_size = hf_table(cap, ["size", "tier"], B=a.B)
    by_size.to_csv(out / "E1_size_tier.csv", index=False)

    # E2: dependence over all included models vs the frozen six
    fe_all = family_excess(cap, B=a.B)
    fe_frozen = family_excess(cap[cap.set == "frozen"], B=a.B)
    e2 = {name: {"phi_adjusted": fe["phi_adjusted"], "family_excess": fe["family_excess"],
                 "family_excess_ci": fe["family_excess_ci"], "phi_adjusted_ci": fe["phi_adjusted_ci"]}
          for name, fe in (("all_models", fe_all), ("frozen_six", fe_frozen))}
    (out / "E2_dependence.json").write_text(json.dumps(e2, indent=1, default=float))

    # E3: output volume vs H and F
    vol = runs.groupby("model").n_threats.mean().rename("threats_per_run")
    e3 = e1.set_index("model").join(vol)
    rH, pH = spearmanr(e3.threats_per_run, e3.H)
    rF, pF = spearmanr(e3.threats_per_run, e3.F)
    e3.reset_index().to_csv(out / "E3_volume.csv", index=False)

    # E4: union coverage for 2-run budgets by combination class
    e4 = union_coverage(cap, budgets=(2,), B=min(a.B, 500))
    e4.to_csv(out / "E4_union_coverage.csv", index=False)

    # figure: H vs F per model (size = marker; primary developers coloured, others grey + labelled)
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    pts = e3.reset_index()
    for _, r in pts.iterrows():
        ax.scatter(r.F, r.H, marker=MARKER.get(r["size"], "o"), color=PRIMARY.get(r.family, OTHER), s=40,
                   edgecolor="white", linewidth=1, zorder=3)
    # label placement: first candidate position whose box overlaps no earlier label
    fig.canvas.draw()
    rend, boxes = fig.canvas.get_renderer(), []
    for _, r in pts.sort_values("H", ascending=False).iterrows():
        for dx, dy, ha, va in ((4, 2, "left", "bottom"), (4, -2, "left", "top"),
                               (-4, 2, "right", "bottom"), (-4, -2, "right", "top")):
            t = ax.annotate(r.model.split("/")[-1].replace(":free", "*"), (r.F, r.H), fontsize=6, color="#3c4043",
                            xytext=(dx, dy), textcoords="offset points", ha=ha, va=va)
            bb = t.get_window_extent(rend).expanded(1.02, 1.1)
            if not any(bb.overlaps(b) for b in boxes):
                boxes.append(bb)
                break
            t.remove()
        else:
            ax.annotate(r.model.split("/")[-1].replace(":free", "*"), (r.F, r.H), fontsize=6, color="#3c4043",
                        xytext=(4, 2), textcoords="offset points")
    ax.set_xlabel("F: false alarms on intact controls")
    ax.set_ylabel("H: detection of removed controls")
    ax.grid(alpha=0.25, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    h = [plt.Line2D([], [], color=v, marker="o", ls="", label=k) for k, v in PRIMARY.items()]
    h += [plt.Line2D([], [], color=OTHER, marker="o", ls="", label="other developers")]
    h += [plt.Line2D([], [], color="#3c4043", marker=m, ls="", mfc="none", label=s) for s, m in MARKER.items()]
    ax.legend(handles=h, fontsize=7, loc="lower right", ncol=2)
    ax.set_title(f"All observers, matcher policy: {a.policy} (* = free tier)", fontsize=9, loc="left")
    fig.tight_layout()
    fig.savefig(out / "fig_E1_H_vs_F.png", dpi=200)

    L = [f"# Exploratory extension (policy: {a.policy})", "",
         f"{cap.model.nunique()} models, {cap.family.nunique()} developers, {len(runs)} runs.", "",
         "## E1 per model (pooled over tiers)", "",
         e1[["set", "family", "size", "model", "H", "F", "delta", "delta_lo", "delta_hi", "d_prime", "c"]]
         .sort_values(["set", "family", "size"]).round(3).to_markdown(index=False), "",
         "## E1 by size tier", "", by_size.round(3).to_markdown(index=False), "",
         "## E2 dependence (tier-adjusted phi)", "",
         *[f"- {k}: same model {v['phi_adjusted']['same_model']:.3f}, same developer {v['phi_adjusted']['same_family']:.3f}, "
           f"different developer {v['phi_adjusted']['diff_family']:.3f}; family excess {v['family_excess']:.3f} "
           f"[{v['family_excess_ci'][0]:.3f}, {v['family_excess_ci'][1]:.3f}]" for k, v in e2.items()], "",
         "## E3 output volume", "",
         f"Spearman(threats per run, H) = {rH:.2f} (p {pH:.3f}); Spearman(threats per run, F) = {rF:.2f} (p {pF:.3f})", "",
         "## E4 union coverage, 2 runs", "", e4.round(3).to_markdown(index=False)]
    (out / "summary.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:12]))
    print(f"written to {out}")


if __name__ == "__main__":
    main()
