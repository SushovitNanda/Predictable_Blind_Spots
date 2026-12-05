"""Task A20 (Stage 2): scaffold a new specification with the same 30-cell control design.

Creates specs/<name>/controls.yaml (30 empty cells, balanced), base_spec.md and
base_spec_paraphrase.md with one {{Cxx}} placeholder per control. Fill them in by hand from
documented incident patterns for that domain (not from an LLM; §6.1), then run build_specs.py and
pilot.py, exactly as for the first specification (the method is fixed; §9 Stage 2 step 1).

Usage: python scripts/new_spec.py hospital_ai --title "Hospital AI deployment"
       python scripts/new_spec.py agentic_saas --title "Agentic SaaS product"
"""
import argparse

import yaml

import _common  # noqa: F401
from blindspots import SPECS_DIR
from blindspots.specs import CATEGORIES, HALVES, TIERS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--title", default="New system")
    a = ap.parse_args()
    d = SPECS_DIR / a.name
    if d.exists():
        raise SystemExit(f"{d} already exists")
    d.mkdir(parents=True)
    controls, i = [], 1
    for cat in CATEGORIES:
        for tier in TIERS:
            for half in HALVES:
                c = {"id": f"C{i:02d}", "half": half, "category": cat, "tier": tier,
                     "sl5_control": "TODO", "nist_800_53": "TODO", "rand": "TODO", "verified": False,
                     "intact": {"original": "", "paraphrase": ""}, "removed": {"original": "", "paraphrase": ""},
                     "match_rule": "Counts if the threat says ..."}
                if tier == "hard":
                    c["depends_on_fact"] = "TODO: section and fact this control combines with"
                controls.append(c)
                i += 1
    doc = {"spec_name": a.name, "templates": {"original": "base_spec.md", "paraphrase": "base_spec_paraphrase.md"},
           "controls": controls}
    (d / "controls.yaml").write_text("# Fill every TODO and empty string. See specs/sl5_facility/controls.yaml for the pattern.\n"
                                     + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    sections = {"people": "Staff and roles", "supplier": "Suppliers", "physical": "Site and physical security",
                "hardware": "Hardware", "software": "Software, data and access"}
    for fname, title in (("base_spec.md", a.title), ("base_spec_paraphrase.md", a.title + " (paraphrase: reorder sections, rename components, reword)")):
        lines = [f"# {title}", "", "## 1. Purpose and scope", "", "TODO", ""]
        for k, cat in enumerate(CATEGORIES, start=2):
            lines += [f"## {k}. {sections[cat]}", "", "TODO: fixed facts (including the facts hard-tier controls depend on, placed in a DIFFERENT section)", ""]
            lines += [f"{{{{{c['id']}}}}}" for c in controls if c["category"] == cat] + [""]
        (d / fname).write_text("\n".join(lines), encoding="utf-8")
    print(f"scaffolded {d}. Note: hard-tier placeholders must end up in a different section from the fact they depend on.")


if __name__ == "__main__":
    main()
