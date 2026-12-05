#!/usr/bin/env bash
# Rebuild every result from the label sheets in "Manual Tasks", then compile and check the report.
# Run from blind-spots/:   bash scripts/rebuild_report.sh
# No API calls are made. Takes about 15 minutes.
#
# report/main.tex holds its numbers and tables as plain text (filled in on 5 Dec 2026). This script rewrites
# the analysis outputs, results/report_assets/ and the figures, but NOT the text of main.tex: after a re-run,
# compare results/report_assets/generated/numbers.tex and results/all_models/forecast/ with main.tex by hand.
set -euo pipefail
PY=../.venv/Scripts/python.exe
export PYTHONIOENCODING=utf-8 MPLCONFIGDIR=.mplconfig

echo "== 1. import the disagreement labels (Task 2)"
$PY scripts/import_manual_tasks.py task2

echo "== 2. all-model capture tables and analyses (runs 1-2 = balanced design; runs 1-5 = all runs)"
for policy in error intersection union; do
  $PY scripts/build_all_models.py capture --policy $policy
done
$PY scripts/analyze_all_models.py --policy error --max-run 2
$PY scripts/analyze_all_models.py --policy error --max-run 5

echo "== 3. six original models, five runs per variant"
$PY scripts/build_capture.py --spec sl5_facility --policy error
$PY scripts/analyze.py --spec sl5_facility

echo "== 4. import and score the audit sample (Task 3)"
$PY scripts/import_manual_tasks.py task3

echo "== 5. tables, figures and numbers for the report -> results/report_assets/"
$PY scripts/build_report_assets.py

echo "== 6. forecast analyses (exploratory) -> results/all_models/forecast/"
$PY scripts/blindspot_forecast.py
$PY scripts/forecast_holdout.py
$PY scripts/run_prospective.py evaluate   # no API calls: re-scores the stored prospective runs
$PY scripts/family_size_analysis.py       # developer / size / weights comparisons and fig_families.png
$PY scripts/forecast_appendix_tables.py

echo "== 7. copy the figures main.tex uses into report/figures/"
$PY scripts/sync_report_figures.py

echo "== 8. compile into build/report/ and check the sprint limits"
bash scripts/compile_report.sh
$PY scripts/check_report.py

echo "== 9. copy the sources and the PDF into Manual Tasks/Task4_Report"
$PY scripts/package_report.py
