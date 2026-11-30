#!/usr/bin/env bash
# All timed rows, interleaved: pass 1 of every row, then pass 2; per row the 3 layouts in turn.
# Usage: drive_timed.sh <ts> [rows-file]   rows: "<model> <variant> <python> [AVX2]" per line
set -u
cd "$(dirname "$0")"
ts=$1; rows=${2:-data/rows-timed.txt}
runs=../shared/data/runs
for pass in 1 2; do
  while read -r model variant py isa; do
    [ -z "$model" ] && continue
    rd=$runs/$ts-p4-lab2-speed-$model-$variant; mkdir -p "$rd/timing" "$rd/logs"
    if [ "${isa:-}" = AVX2 ]; then lays="0,1:2"; else lays="0-7:8 0,16:2 0,1:2"; fi
    for lt in $lays; do
      cpus=${lt%%:*}; th=${lt##*:}; tag=${cpus//,/_}${isa:+-$isa}
      out=$rd/timing/$tag-t$pass.json
      [ -e "$out" ] && continue  # write once; a rerun resumes
      if [ "${isa:-}" = AVX2 ]; then export ONEDNN_MAX_CPU_ISA=AVX2; else unset ONEDNN_MAX_CPU_ISA; fi
      ./run_step.sh "$rd/logs/$tag-t$pass.log" timed "$cpus" "$th" "$py" -B jobs.py score --model "$model" \
        --variant "$variant" --threads "$th" --select "data/sample-timing-$model.json" --out "$out" --timed --layout "$cpus"
      echo "$(date +%s) pass=$pass $model $variant $tag exit=$(cat "$rd/logs/$tag-t$pass.log.exit")" >> logs/drive-timed.progress
    done
  done < "$rows"
done
echo "DRIVE DONE $(date +%s)" >> logs/drive-timed.progress
