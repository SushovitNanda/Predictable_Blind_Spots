#!/bin/bash
# Retry the free gemma screen every 40 min (max 8 tries); run its full grid once included. Free model: $0.
cd "$(dirname "$0")/../.."
PY=../.venv/Scripts/python.exe
LOG=results/logs/ext_gemma_retry.log
ID="google/gemma-4-31b-it:free"
state() { $PY -c "import json;d=json.load(open('runs/extension/inclusion.json')).get('$ID',{});print('in' if d.get('included') else ('wait' if 'incomplete' in d.get('reason','incomplete') else 'out'))"; }
for i in 1 2 3 4 5 6 7 8; do
  sleep 2400
  echo "== try $i $(date -u +%FT%TZ)" >> $LOG
  PYTHONIOENCODING=utf-8 $PY -u scripts/run_extension.py screen --models gemma-4-31b-it:free --max-spend 0.02 --workers 1 >> $LOG 2>&1
  s=$(state)
  if [ "$s" = "in" ]; then
    echo "== included; full grid" >> $LOG
    PYTHONIOENCODING=utf-8 $PY -u scripts/run_extension.py full --models gemma-4-31b-it:free --max-spend 0.02 --workers 2 >> $LOG 2>&1
    echo "exit=done" >> $LOG; exit 0
  elif [ "$s" = "out" ]; then
    echo "exit=excluded" >> $LOG; exit 0
  fi
done
echo "exit=gave_up" >> $LOG
