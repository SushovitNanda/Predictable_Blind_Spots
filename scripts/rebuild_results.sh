#!/usr/bin/env bash
# Rebuild every result and figure from the stored runs and labels. No API calls; about 15 minutes.
# Run from the repository root:   bash scripts/rebuild_results.sh
# Set PY to your Python if it is not ../.venv/Scripts/python.exe (Windows venv one level up).
set -euo pipefail
PY=${PY:-../.venv/Scripts/python.exe}
export PYTHONIOENCODING=utf-8 MPLCONFIGDIR=${MPLCONFIGDIR:-.mplconfig}

echo "== 1. capture tables (20 models) under the matcher-only rules and the final labels"
for policy in error intersection union; do
  $PY scripts/build_all_models.py capture --policy $policy
done

echo "== 2. 20-model analyses: runs 1-2 (balanced design) and runs 1-5 (all runs)"
$PY scripts/analyze_all_models.py --policy error --max-run 2
$PY scripts/analyze_all_models.py --policy error --max-run 5

echo "== 3. six original models, five runs per variant"
$PY scripts/build_capture.py --spec sl5_facility --policy error
$PY scripts/analyze.py --spec sl5_facility

echo "== 4. matcher audit: error rates and kappa"
$PY scripts/audit.py score --spec sl5_facility --name sample_audit

echo "== 5. summary tables and figures -> results/report_assets/"
$PY scripts/build_report_assets.py

echo "== 6. forecast, held-out, prospective (re-scored, no API calls) and family/size analyses"
$PY scripts/blindspot_forecast.py
$PY scripts/forecast_holdout.py
$PY scripts/run_prospective.py evaluate
$PY scripts/forecast_sensitivity.py
$PY scripts/family_size_analysis.py

echo "done"
