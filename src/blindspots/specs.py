"""Specification handling (tasks A3, A4): load and validate controls, build the counterbalanced
variants X1, X2, Y1, Y2 (§6.2), and diff-check that every control has the intended state.

Variant  Half A   Half B   Wording
X1       removed  intact   original
X2       removed  intact   paraphrase
Y1       intact   removed  original
Y2       intact   removed  paraphrase
"""
from __future__ import annotations

import hashlib
import itertools
import re
from pathlib import Path

import pandas as pd
import yaml

from . import SPECS_DIR

CATEGORIES = ["people", "supplier", "physical", "hardware", "software"]
TIERS = ["easy", "medium", "hard"]
HALVES = ["A", "B"]
VARIANTS = {
    "X1": {"removed_half": "A", "wording": "original"},
    "X2": {"removed_half": "A", "wording": "paraphrase"},
    "Y1": {"removed_half": "B", "wording": "original"},
    "Y2": {"removed_half": "B", "wording": "paraphrase"},
}
PLACEHOLDER = re.compile(r"\{\{(C\d{2})\}\}")


def spec_dir(spec: str) -> Path:
    return SPECS_DIR / spec


def load_controls(spec: str) -> dict:
    with open(spec_dir(spec) / "controls.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def controls_frame(spec: str) -> pd.DataFrame:
    rows = [{k: c[k] for k in ("id", "half", "category", "tier")} for c in load_controls(spec)["controls"]]
    return pd.DataFrame(rows)


def validate_controls(spec: str, require_balanced: bool = True) -> list[str]:
    """Returns a list of problems (empty = OK)."""
    doc = load_controls(spec)
    ctrls = doc["controls"]
    problems = []
    ids = [c["id"] for c in ctrls]
    if len(set(ids)) != len(ids):
        problems.append("duplicate control ids")
    for c in ctrls:
        for k in ("id", "half", "category", "tier", "intact", "removed", "match_rule"):
            if k not in c:
                problems.append(f"{c.get('id')}: missing {k}")
        for state in ("intact", "removed"):
            for w in ("original", "paraphrase"):
                if not str(c.get(state, {}).get(w, "")).strip():
                    problems.append(f"{c['id']}: empty {state}.{w}")
        if c.get("intact") == c.get("removed"):
            problems.append(f"{c['id']}: intact and removed text identical")
        if c.get("half") not in HALVES or c.get("category") not in CATEGORIES or c.get("tier") not in TIERS:
            problems.append(f"{c['id']}: bad half/category/tier")
        if c.get("tier") == "hard" and not c.get("depends_on_fact"):
            problems.append(f"{c['id']}: hard-tier control without depends_on_fact")
    if require_balanced:
        cells = {(c["category"], c["tier"], c["half"]) for c in ctrls}
        expected = set(itertools.product(CATEGORIES, TIERS, HALVES))
        if cells != expected or len(ctrls) != 30:
            problems.append(f"design not balanced: missing cells {sorted(expected - cells)}")
    # every control appears exactly once in each template
    for w, fname in doc["templates"].items():
        text = (spec_dir(spec) / fname).read_text(encoding="utf-8")
        found = PLACEHOLDER.findall(text)
        for i in ids:
            if found.count(i) != 1:
                problems.append(f"{i}: appears {found.count(i)} times in {fname}")
        extra = set(found) - set(ids)
        if extra:
            problems.append(f"{fname}: unknown placeholders {sorted(extra)}")
    return problems


def state_of(control: dict, variant: str) -> str:
    return "removed" if control["half"] == VARIANTS[variant]["removed_half"] else "intact"


def render(spec: str, variant: str) -> str:
    doc = load_controls(spec)
    wording = VARIANTS[variant]["wording"]
    text = (spec_dir(spec) / doc["templates"][wording]).read_text(encoding="utf-8")
    by_id = {c["id"]: c for c in doc["controls"]}
    out = PLACEHOLDER.sub(lambda m: by_id[m.group(1)][state_of(by_id[m.group(1)], variant)][wording].strip(), text)
    return out


def truth_table(spec: str) -> pd.DataFrame:
    doc = load_controls(spec)
    rows = []
    for v, vinfo in VARIANTS.items():
        for c in doc["controls"]:
            rows.append({"spec": spec, "variant": v, "wording": vinfo["wording"],
                         "config": v[0], "control": c["id"], "half": c["half"],
                         "category": c["category"], "tier": c["tier"], "state": state_of(c, v)})
    return pd.DataFrame(rows)


def check_variant(spec: str, variant: str, text: str) -> list[str]:
    """Diff-check (task A4): the intended sentence for each control is present exactly once, and the
    other state's sentence (in either wording) and the other wording's sentence are absent."""
    doc = load_controls(spec)
    wording = VARIANTS[variant]["wording"]
    other_w = "paraphrase" if wording == "original" else "original"
    problems = []
    if PLACEHOLDER.search(text):
        problems.append(f"{variant}: unreplaced placeholder")
    for c in doc["controls"]:
        st = state_of(c, variant)
        other = "intact" if st == "removed" else "removed"
        want = c[st][wording].strip()
        if text.count(want) != 1:
            problems.append(f"{variant} {c['id']}: expected {st}/{wording} sentence {text.count(want)} times")
        for s, w in ((other, wording), (other, other_w), (st, other_w)):
            bad = c[s][w].strip()
            if bad != want and bad in text:
                problems.append(f"{variant} {c['id']}: found {s}/{w} sentence that should be absent")
    return problems


def sha256_text(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def build_all(spec: str, out_dir: Path | None = None) -> dict:
    """Write variants/X1.md ... Y2.md and variants/truth.csv. Returns {variant: sha256}."""
    problems = validate_controls(spec)
    if problems:
        raise ValueError("controls.yaml problems:\n  " + "\n  ".join(problems))
    out_dir = out_dir or spec_dir(spec) / "variants"
    out_dir.mkdir(parents=True, exist_ok=True)
    hashes, all_problems = {}, []
    for v in VARIANTS:
        text = render(spec, v)
        all_problems += check_variant(spec, v, text)
        (out_dir / f"{v}.md").write_text(text, encoding="utf-8")
        hashes[v] = sha256_text(text)
    if all_problems:
        raise ValueError("variant diff-check failed:\n  " + "\n  ".join(all_problems))
    truth_table(spec).to_csv(out_dir / "truth.csv", index=False)
    return hashes


def load_variant(spec: str, variant: str) -> str:
    p = spec_dir(spec) / "variants" / f"{variant}.md"
    if not p.exists():
        build_all(spec)
    return p.read_text(encoding="utf-8")


def word_count(text: str) -> int:
    return len(re.findall(r"\w+", text))
