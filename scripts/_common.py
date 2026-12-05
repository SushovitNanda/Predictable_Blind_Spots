"""Shared helpers for scripts: make src importable even without `pip install -e .`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def parse_runs(s: str) -> list[int]:
    """'1-5' -> [1..5]; '1,3' -> [1, 3]."""
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out
