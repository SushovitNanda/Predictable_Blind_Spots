"""Copy the figures that report/main.tex uses from results/report_assets/figures/ into report/figures/,
and remove figures that main.tex does not use.

  python scripts/sync_report_figures.py
"""
import re
import shutil

import _common  # noqa: F401
from _common import ROOT

SRC = ROOT / "results" / "report_assets" / "figures"
DST = ROOT / "report" / "figures"


def main():
    tex = (ROOT / "report" / "main.tex").read_text(encoding="utf-8")
    used = set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex))
    used = {u if u.endswith(".png") else u + ".png" for u in used}
    DST.mkdir(parents=True, exist_ok=True)
    missing = []
    for name in sorted(used):
        if (SRC / name).exists():
            shutil.copy2(SRC / name, DST / name)
        elif not (DST / name).exists():
            missing.append(name)
    removed = [f.name for f in DST.glob("*.png") if f.name not in used]
    for name in removed:
        (DST / name).unlink()
    print(f"{len(used)} figures in report/figures; removed {len(removed)}; missing {missing or 'none'}")


if __name__ == "__main__":
    main()
