"""Task A11: freeze specifications and rules, and write the pre-registration record.

Checks that controls are balanced and verified, rebuilds and diff-checks the variants, records the
SHA-256 of every frozen file and of the analysis code in prereg/FROZEN.json, and appends the match
rules to prereg/PREREGISTRATION.md. Then commit with:
    git add specs prereg src config && git commit -m "Pre-registration: H1-H4, metrics, tests, match rules"
The commit hash is the timestamp (§5). Do not edit specs/ or match rules after this commit.

Usage: python scripts/freeze_prereg.py --spec sl5_facility [--allow-unverified]
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone

import _common  # noqa: F401
from _common import ROOT
from blindspots import specs


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="sl5_facility")
    ap.add_argument("--allow-unverified", action="store_true")
    a = ap.parse_args()
    problems = specs.validate_controls(a.spec)
    doc = specs.load_controls(a.spec)
    unverified = [c["id"] for c in doc["controls"] if not c.get("verified")]
    todo_tags = [c["id"] for c in doc["controls"] if "TODO" in str(c.get("sl5_control", "")) + str(c.get("rand", ""))]
    if problems:
        raise SystemExit("controls problems: " + "; ".join(problems))
    if (unverified or todo_tags) and not a.allow_unverified:
        raise SystemExit(f"Not frozen: unverified controls {unverified}; TODO tags in {todo_tags}. "
                         "Verify against SL5/NIST/RAND sources, set verified: true, or pass --allow-unverified.")
    hashes = specs.build_all(a.spec)
    sd = specs.spec_dir(a.spec)
    files = [sd / "controls.yaml", sd / "base_spec.md", sd / "base_spec_paraphrase.md", sd / "variants" / "truth.csv",
             ROOT / "config" / "models.yaml"] + sorted((ROOT / "src" / "blindspots").glob("*.py"))
    frozen = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "spec": a.spec,
              "variants_sha256": hashes, "files_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): sha(p) for p in files},
              "unverified_controls": unverified}
    (ROOT / "prereg").mkdir(exist_ok=True)
    (ROOT / "prereg" / f"FROZEN_{a.spec}.json").write_text(json.dumps(frozen, indent=1))
    rules = "\n".join(f"| {c['id']} | {c['half']} | {c['category']} | {c['tier']} | {c['match_rule']} |" for c in doc["controls"])
    block = (f"\n\n## Appendix: frozen match rules for `{a.spec}` ({frozen['utc']})\n\n"
             "| id | half | category | tier | match rule |\n|---|---|---|---|---|\n" + rules + "\n")
    pr = ROOT / "prereg" / "PREREGISTRATION.md"
    text = pr.read_text(encoding="utf-8")
    marker = f"## Appendix: frozen match rules for `{a.spec}`"
    if marker in text:
        text = text[: text.index(marker)].rstrip()
    pr.write_text(text + block, encoding="utf-8")
    print(f"frozen: prereg/FROZEN_{a.spec}.json; match rules appended to prereg/PREREGISTRATION.md")
    print('next: git add specs prereg src config && git commit -m "Pre-registration (H1-H4, metrics, tests, match rules)"')


if __name__ == "__main__":
    main()
