"""Task A13: match every raw report with both blind matchers, then write the blinded hand-labelling
queue for disagreements (audit/<spec>/disagreements_to_label.csv). Fill the hand_label column with
control ids separated by ';' or 'none', then run build_capture.py.

Usage: python scripts/match_reports.py --spec sl5_facility [--prompt single] --max-spend 2
"""
import argparse
from pathlib import Path

import _common  # noqa: F401
from blindspots import RUNS_DIR
from blindspots.matcher import match_all, write_disagreement_queue


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="sl5_facility")
    ap.add_argument("--prompt", default=None, choices=[None, "single", "stride"])
    ap.add_argument("--max-spend", type=float, default=2.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--root", default=None)
    a = ap.parse_args()
    root = Path(a.root) if a.root else RUNS_DIR
    match_all(a.spec, a.prompt, a.max_spend, a.workers, root)
    if root == RUNS_DIR:
        q = write_disagreement_queue(a.spec, root)
        print(f"hand-labelling queue: {q}")


if __name__ == "__main__":
    main()
