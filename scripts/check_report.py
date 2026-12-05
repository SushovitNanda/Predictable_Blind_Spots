"""Checks of the compiled report against the sprint rules.

  bash scripts/compile_report.sh && python scripts/check_report.py

- abstract length (150-250 words)
- page on which the main text ends (limit: 8, references and appendices not counted)
- LaTeX errors, undefined references or citations, overfull boxes (build/report/main.log)
- BibTeX warnings (build/report/main.blg)
- report/ holds only main.tex, references.bib and figures/, and every figure main.tex uses exists
"""
import re

import _common  # noqa: F401
from _common import ROOT

REP = ROOT / "report"
BUILD = ROOT / "build" / "report"


def main():
    tex = (REP / "main.tex").read_text(encoding="utf-8")
    a = tex[tex.index(r"\begin{abstract}") + len(r"\begin{abstract}"):tex.index(r"\end{abstract}")]
    a = re.sub(r"\\[A-Za-z]+|[{}$\\%]", " ", a)
    n = len(a.split())
    print(f"abstract: {n} words ({'ok' if 150 <= n <= 250 else 'OUTSIDE 150-250'})")

    aux = (BUILD / "main.aux").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\\newlabel\{endmain\}\{\{[^}]*\}\{(\d+)\}", aux)
    page = int(m.group(1)) if m else None
    print(f"main text ends on page {page} ({'ok' if page and page <= 8 else 'OVER THE 8-PAGE LIMIT'})")

    log = (BUILD / "main.log").read_text(encoding="utf-8", errors="replace")
    print("LaTeX errors:", len(re.findall(r"^!", log, flags=re.M)))
    print("undefined references:", len(re.findall(r"Reference `[^']+' on page \d+ undefined", log)))
    print("undefined citations:", len(re.findall(r"Citation `[^']+' on page \d+ undefined", log)))
    print("overfull boxes:", len(re.findall(r"Overfull", log)))
    m = re.search(r"Output written on .*?\((\d+) pages", log, flags=re.S)
    print("pages in total:", m.group(1) if m else "?")
    blg = BUILD / "main.blg"
    if blg.exists():
        print("BibTeX warnings:", len(re.findall(r"^Warning--", blg.read_text(errors="replace"), flags=re.M)))

    extra = sorted(p.name for p in REP.iterdir() if p.name not in ("main.tex", "references.bib", "figures"))
    used = set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex))
    missing = sorted(u for u in used if not (REP / "figures" / (u if u.endswith(".png") else u + ".png")).exists())
    print("other files in report/:", extra or "none", "| figures missing:", missing or "none")


if __name__ == "__main__":
    main()
