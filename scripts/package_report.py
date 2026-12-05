"""Copy the report sources and the compiled PDF into "Manual Tasks/Task4_Report" (outside the repository).

  bash scripts/compile_report.sh && python scripts/package_report.py

Task4_Report/latex/ gets main.tex, references.bib and figures/ (the same three things as report/; upload them to
Overleaf as they are). Task4_Report/report.pdf is the compiled PDF. The instructions file there is written by
hand and is not touched.
"""
import shutil

import _common  # noqa: F401
from _common import ROOT

REP = ROOT / "report"
OUT = ROOT.parent / "Manual Tasks" / "Task4_Report"


def main():
    tex = OUT / "latex"
    if tex.exists():
        shutil.rmtree(tex)
    shutil.copytree(REP, tex)
    shutil.copy2(ROOT / "build" / "report" / "main.pdf", OUT / "report.pdf")
    n = sum(1 for p in tex.rglob("*") if p.is_file())
    print(f"{n} files in {tex}, and report.pdf -> {OUT}")


if __name__ == "__main__":
    main()
