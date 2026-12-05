"""Tasks A14 and A21: matcher audit and inter-annotator agreement.

  python scripts/audit.py sample --spec sl5_facility            # writes audit/<spec>/sample_60.csv (blinded)
  # ... fill the hand_label column (control ids separated by ';' or 'none') ...
  python scripts/audit.py score  --spec sl5_facility            # error rates and Cohen's κ
  # second annotator (A21): copy sample_60.csv to sample_60_annotator2.csv, clear labels, have them label it
  python scripts/audit.py iaa    --spec sl5_facility --a sample_60.csv --b sample_60_annotator2.csv
"""
import argparse
import json

import _common  # noqa: F401
from blindspots import audit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sample", "score", "iaa"])
    ap.add_argument("--spec", default="sl5_facility")
    ap.add_argument("--per-stratum", type=int, default=20)
    ap.add_argument("--name", default="sample_60")
    ap.add_argument("--a", default="sample_60.csv")
    ap.add_argument("--b", default="sample_60_annotator2.csv")
    a = ap.parse_args()
    if a.cmd == "sample":
        print("wrote", audit.make_sample(a.spec, a.per_stratum, name=a.name))
    elif a.cmd == "score":
        r = audit.score_sample(a.spec, a.name)
        print(json.dumps(r, indent=1))
        if r.get("kappa_exact_set") is not None and r.get("kappa_exact_set", 1) < 0.6:
            print("κ < 0.6: tighten the match rules and hand-label disagreements (§13)")
    else:
        print(json.dumps(audit.inter_annotator(a.spec, a.a, a.b), indent=1))


if __name__ == "__main__":
    main()
