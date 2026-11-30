#!/usr/bin/env bash
# All timed rows, interleaved (pass 1 of every row, then pass 2). One lock hold per row and pass covers its
# layouts in turn (each its own process, scope and CPU set), so the 3 lanes sharing the lock trade it less often.
# Usage: drive_timed2.sh <ts> [rows-file]   rows: "<model> <variant> <python> [AVX2]" per line
set -u
cd "$(dirname "$0")"
ts=$1; rows=${2:-data/rows-timed.txt}
runs=../shared/data/runs
lock=/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lab-timing.lock
for pass in 1 2; do
  while read -r model variant py isa; do
    [ -z "$model" ] && continue
    rd=$runs/$ts-p4-lab2-speed-$model-$variant; mkdir -p "$rd/timing" "$rd/logs"
    if [ "${isa:-}" = AVX2 ]; then lays="0,1:2"; else lays="0-7:8 0,16:2 0,1:2"; fi
    todo=""
    for lt in $lays; do cpus=${lt%%:*}; tag=${cpus//,/_}${isa:+-$isa}; [ -e "$rd/timing/$tag-t$pass.json" ] || todo="$todo $lt"; done
    [ -z "$todo" ] && continue
    export LOCK_ASKED=$(date +%s.%N) MODEL=$model VARIANT=$variant PY=$py ISA=${isa:-} RD=$rd PASS=$pass TODO=$todo
    flock "$lock" bash -c '
      for lt in $TODO; do
        cpus=${lt%%:*}; th=${lt##*:}; tag=${cpus//,/_}${ISA:+-$ISA}
        if [ "$ISA" = AVX2 ]; then export ONEDNN_MAX_CPU_ISA=AVX2; else unset ONEDNN_MAX_CPU_ISA; fi
        ./run_step.sh "$RD/logs/$tag-t$PASS.log" held "$cpus" "$th" "$PY" -B jobs.py score --model "$MODEL" --variant "$VARIANT" \
          --threads "$th" --select "data/sample-timing-$MODEL.json" --out "$RD/timing/$tag-t$PASS.json" --timed --layout "$cpus"
        echo "$(date +%s) pass=$PASS $MODEL $VARIANT $tag exit=$(cat "$RD/logs/$tag-t$PASS.log.exit")" >> logs/drive-timed.progress
        export LOCK_ASKED=$(date +%s.%N)
      done'
  done < "$rows"
done
echo "DRIVE DONE $(date +%s)" >> logs/drive-timed.progress
