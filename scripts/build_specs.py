"""Task A4: validate controls.yaml, build X1/X2/Y1/Y2 and diff-check every control's state.

Usage: python scripts/build_specs.py --spec sl5_facility
"""
import argparse

import _common  # noqa: F401
from blindspots import specs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="sl5_facility")
    a = ap.parse_args()
    problems = specs.validate_controls(a.spec)
    if problems:
        print("controls.yaml problems:")
        for p in problems:
            print("  -", p)
        raise SystemExit(1)
    hashes = specs.build_all(a.spec)
    doc = specs.load_controls(a.spec)
    unverified = [c["id"] for c in doc["controls"] if not c.get("verified")]
    for v, h in hashes.items():
        n = specs.word_count(specs.load_variant(a.spec, v))
        print(f"{v}: {n} words, sha256 {h[:16]}…")
    print(f"diff-check passed for all 4 variants; truth table at specs/{a.spec}/variants/truth.csv")
    if unverified:
        print(f"WARNING: {len(unverified)} controls not yet verified against SL5/NIST/RAND sources: {', '.join(unverified)}")


if __name__ == "__main__":
    main()
