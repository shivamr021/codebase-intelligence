#!/usr/bin/env bash
# Power-cut drill (trial only, never scored): start the gte trial scorer, kill -9 it after its first
# PROGRESS done>0 line, append half a JSON line to its cache (a torn write), then resume with the same
# command. Pass check: drill_check.py compares the resumed cache with the uninterrupted lab trial.
# Usage: drill.sh <trial-drill-dir>
set -u
D=$1; mkdir -p "$D/logs"; log=$D/logs/gte.log
cmd=(.venv/bin/python -B score.py score --arm gte-6d --cache-dir "$D" --threads 8 --batch 4 --select data/trial/select-gte-6d.jsonl --label trial)
CPUS=2-9 ./run_heavy.sh "$log" cap swap-drill-gte "${cmd[@]}" &
for i in $(seq 1 600); do
  rg -q "PROGRESS done=[1-9]" "$log" 2>/dev/null && break
  sleep 0.5
done
read -r pid _ < "$log.pid"
kill -9 "$pid"; wait
echo "killed pid $pid after: $(rg -o 'PROGRESS done=[0-9]+ total=[0-9]+' "$log" | tail -1); exit $(cat "$log.exit")" | tee "$D/logs/drill.out"
cache=$(ls "$D"/scores-gte-6d-trial-*.jsonl)
echo "lines on disk before torn append: $(wc -l < "$cache")" | tee -a "$D/logs/drill.out"
printf '{"q": "TORN", "id": "x", "h"' >> "$cache"
for f in "$log" "$log.exit" "$log.pid"; do mv "$f" "$f.crash"; done
CPUS=2-9 ./run_heavy.sh "$log" cap swap-drill-gte-resume "${cmd[@]}" 2> "$D/logs/resume.err"
echo "resume exit $(cat "$log.exit")" | tee -a "$D/logs/drill.out"
rg "cache:|cache " "$log" "$D/logs/resume.err" | tee -a "$D/logs/drill.out"
