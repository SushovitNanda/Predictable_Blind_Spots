"""Pre-declared exploratory model extension (prereg/EXTENSION.md, config/models_extension.yaml).

  python scripts/run_extension.py screen --max-spend 1.5   # X1 & Y1 run 1 for every model, then the inclusion check
  python scripts/run_extension.py full   --max-spend 4     # remaining runs for the included models
  options: --models <ids or short names>, --skip-flagship, --only-free, --workers N

Outputs go to runs/extension/ (own cache namespace). The frozen files are not touched.
"""
import argparse
import json
import statistics

import yaml

import _common  # noqa: F401
from _common import ROOT
from blindspots import RUNS_DIR
from blindspots.llm import OpenRouterClient, fetch_models_meta
from blindspots.observers import raw_path, quote_validity, run_grid
from blindspots.specs import VARIANTS, load_variant

SPEC = "sl5_facility"
EXT_ROOT = RUNS_DIR / "extension"
INCL_FILE = EXT_ROOT / "inclusion.json"


def load_ext():
    with open(ROOT / "config" / "models_extension.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def apply_overrides():
    """Model-specific reasoning settings (prereg/EXTENSION_DEVIATIONS.md). Wraps build_params at runtime so
    the frozen src/ stays byte-identical; models without an override get exactly the shared parameters."""
    p = ROOT / "config" / "models_extension_overrides.yaml"
    if not p.exists():
        return
    ov = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("overrides") or {}
    if not ov:
        return
    orig = OpenRouterClient.build_params

    def build_params(self, model, *args, **kw):
        if model in ov and "reasoning" in ov[model]:
            kw.pop("reasoning_max_tokens", None)
            kw["reasoning"] = ov[model]["reasoning"]
        return orig(self, model, *args, **kw)

    OpenRouterClient.build_params = build_params
    print("parameter overrides:", ov)


def pick(models, a):
    out = models
    if a.models:
        out = [m for m in out if m["id"] in a.models or m["id"].split("/")[-1] in a.models]
    if a.skip_flagship:
        out = [m for m in out if m["size"] != "flagship"]
    if a.only_free:
        out = [m for m in out if m["id"].endswith(":free")]
    if a.only_paid:
        out = [m for m in out if not m["id"].endswith(":free")]
    return out


def inclusion(models, rule):
    res = {}
    for m in models:
        recs = []
        for v in ("X1", "Y1"):
            p = raw_path(SPEC, "single", v, m["id"], 1, EXT_ROOT)
            if p.exists():
                recs.append((v, json.loads(p.read_text(encoding="utf-8"))))
        if len(recs) < 2:
            res[m["id"]] = {"included": False, "reason": f"screen incomplete ({len(recs)}/2 runs)"}
            continue
        ok = all(r["parse_status"] == "ok" for _, r in recs)
        n = [r["n_threats"] for _, r in recs]
        q = [quote_validity(r["threats"], load_variant(SPEC, v)) for v, r in recs]
        med, qv = statistics.median(n), statistics.mean(q)
        inc = ok and med >= rule["min_median_threats"] and qv >= rule["min_quote_validity"]
        reason = [] if inc else [s for s, bad in (("parse failure", not ok),
                                                   (f"median threats {med} < {rule['min_median_threats']}", med < rule["min_median_threats"]),
                                                   (f"quote validity {qv:.2f} < {rule['min_quote_validity']}", qv < rule["min_quote_validity"])) if bad]
        res[m["id"]] = {"included": inc, "threats": n, "quote_validity": round(qv, 3), "reason": "; ".join(reason)}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["screen", "full", "status"])
    ap.add_argument("--models", nargs="+")
    ap.add_argument("--skip-flagship", action="store_true")
    ap.add_argument("--only-free", action="store_true")
    ap.add_argument("--only-paid", action="store_true")
    ap.add_argument("--max-spend", type=float, default=1.0)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    apply_overrides()
    cfg = load_ext()
    meta = fetch_models_meta(refresh=True)
    models = pick(cfg["observers"], a)
    missing = [m["id"] for m in models if m["id"] not in meta]
    if missing:
        print("NOT on OpenRouter now (skipped):", missing)
        models = [m for m in models if m["id"] not in missing]
    EXT_ROOT.mkdir(parents=True, exist_ok=True)

    if a.phase == "screen":
        run_grid(SPEC, "single", ["X1", "Y1"], models, [1], a.max_spend, workers=a.workers, root=EXT_ROOT)
    if a.phase in ("screen", "status"):
        prev = json.loads(INCL_FILE.read_text()) if INCL_FILE.exists() else {}
        prev.update(inclusion(models, cfg["inclusion"]))
        INCL_FILE.write_text(json.dumps(prev, indent=1))
        for k, v in prev.items():
            print(f"  {'INCLUDED' if v['included'] else 'excluded':9} {k:45} {v.get('threats', '')} "
                  f"quotes={v.get('quote_validity', '')} {v.get('reason', '')}")
    if a.phase == "full":
        incl = json.loads(INCL_FILE.read_text())
        todo = [m for m in models if incl.get(m["id"], {}).get("included")]
        print("full runs for:", [m["id"] for m in todo])
        by_runs = {}
        for m in todo:
            by_runs.setdefault(m["runs"], []).append(m)
        for r, ms in sorted(by_runs.items()):  # the cap is split so the total never exceeds --max-spend
            run_grid(SPEC, "single", list(VARIANTS), ms, list(range(1, r + 1)), a.max_spend / len(by_runs),
                     workers=a.workers, root=EXT_ROOT)


if __name__ == "__main__":
    main()
