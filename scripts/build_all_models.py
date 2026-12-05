"""Assemble the all-model data set: the six original observers (runs/, single + STRIDE) plus every included
model from runs/extension/. Failed runs (no parse after the retry) are left out as missing data.

  python scripts/build_all_models.py assemble                 # copy matched files into runs/all_models/
  python scripts/build_all_models.py queue                    # hand-label queue for every disagreement -> audit/
  python scripts/build_all_models.py sample --per-stratum 30  # blinded audit sample -> audit/
  python scripts/build_all_models.py capture --policy error   # capture.csv (policy: error|intersection|union)

The hand-label queue and audit sample keep the same item ids as before, so labels carry over.
"""
import argparse
import json
import shutil

import _common  # noqa: F401
from blindspots import RUNS_DIR
from blindspots.audit import make_sample
from blindspots.capture import build_capture
from blindspots.matcher import write_disagreement_queue

SPEC = "sl5_facility"
EXT = RUNS_DIR / "extension"
ALL = RUNS_DIR / "all_models"


def assemble():
    incl = json.loads((EXT / "inclusion.json").read_text())
    keep = {m for m, v in incl.items() if v.get("included")}
    dst_root = ALL / SPEC
    if dst_root.exists():
        shutil.rmtree(dst_root)
    n, dropped = 0, []
    for src_root, models in ((RUNS_DIR, None), (EXT, keep)):
        for mf in sorted((src_root / SPEC / "matched").glob("*/*/*/run*.json")):
            m = json.loads(mf.read_text(encoding="utf-8"))
            if models is not None and m["model"] not in models:
                continue
            raw = src_root / SPEC / "raw" / mf.relative_to(src_root / SPEC / "matched")
            if json.loads(raw.read_text(encoding="utf-8")).get("parse_status") != "ok":
                dropped.append(f"{m['prompt']} {m['variant']} {m['model']} run{m['run']}")
                continue
            for kind, f in (("matched", mf), ("raw", raw)):
                out = dst_root / kind / mf.relative_to(src_root / SPEC / "matched")
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out)
            n += 1
    print(f"assembled {n} runs into {dst_root}")
    print("left out as failed runs:", dropped or "none")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["assemble", "queue", "sample", "capture"])
    ap.add_argument("--per-stratum", type=int, default=30)
    ap.add_argument("--policy", default="error", choices=["error", "intersection", "union"])
    a = ap.parse_args()
    if a.cmd == "assemble":
        assemble()
    elif a.cmd == "queue":
        print("queue:", write_disagreement_queue(SPEC, ALL))
    elif a.cmd == "sample":
        print("sample:", make_sample(SPEC, a.per_stratum, root=ALL, name="sample_audit"))
    else:
        cap, runs = build_capture(SPEC, a.policy, ALL)
        out = ALL / SPEC
        cap.to_csv(out / f"capture_{a.policy}.csv", index=False)
        runs.to_csv(out / f"run_summary_{a.policy}.csv", index=False)
        cap.to_csv(out / "capture.csv", index=False)  # what analyze.py reads
        print(f"capture ({a.policy}): {len(cap)} rows, {runs.shape[0]} runs, {cap.model.nunique()} models -> {out}")


if __name__ == "__main__":
    main()
