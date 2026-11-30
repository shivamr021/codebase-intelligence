#!/usr/bin/env bash
# Untimed answer scoring (CPUs 8-15,24-31, 8 threads, no lock), one job per line:
#   "<model> <variant> <python> <select-name> <out-name>"  -> <run folder>/<out-name>.jsonl (resumable cache)
set -u
cd "$(dirname "$0")"
ts=$1; jobs=$2
runs=../shared/data/runs
while read -r model variant py sel name; do
  [ -z "$model" ] && continue
  rd=$runs/$ts-p4-lab2-speed-$model-$variant; mkdir -p "$rd/logs"
  log=$rd/logs/$name.log
  [ -e "$log.exit" ] && [ "$(cat "$log.exit")" = 0 ] && continue
  ./run_step.sh "$log" untimed - 8 "$py" -B jobs.py score --model "$model" --variant "$variant" --threads 8 \
    --select "data/sample-$sel.json" --out "$rd/$name.jsonl"
  echo "$(date +%s) $model $variant $name exit=$(cat "$log.exit")" >> logs/drive-untimed.progress
done < "$jobs"
echo "DRIVE DONE $(date +%s) $jobs" >> logs/drive-untimed.progress
