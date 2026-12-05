#!/bin/bash
# usage: watch_log.sh <logfile> <every_n>
L="$1"; EVERY="${2:-12}"; last=0; seen_bad=0
while true; do
  n=$(grep -c ": ok," "$L" 2>/dev/null); n=${n:-0}
  b=$(grep -cE "FAIL|STOP|Traceback|Error|parse_error" "$L" 2>/dev/null); b=${b:-0}
  if [ "$b" -gt "$seen_bad" ]; then grep -E "FAIL|STOP|Traceback|Error|parse_error" "$L" | tail -n $((b-seen_bad)) | cut -c1-300; seen_bad=$b; fi
  if [ $((n/EVERY)) -gt $((last/EVERY)) ]; then echo "progress: $n ok | $(grep ': ok,' "$L" | tail -1 | grep -o 'spent \$[0-9.]*')"; last=$n; fi
  if grep -q "^exit=" "$L" 2>/dev/null; then grep "^exit=\|grid done" "$L"; break; fi
  sleep 20
done
