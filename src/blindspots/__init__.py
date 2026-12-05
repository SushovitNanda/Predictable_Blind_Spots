"""blindspots: control-ablation audit of LLM threat models (evidence-sensitivity, noise, shared blind spots)."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "config"
SPECS_DIR = REPO_ROOT / "specs"
RUNS_DIR = REPO_ROOT / "runs"
RESULTS_DIR = REPO_ROOT / "results"
AUDIT_DIR = REPO_ROOT / "audit"
