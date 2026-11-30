#!/usr/bin/env bash
# Heavy step of lane qf-p4-lab-swap: wait for MemAvailable >= LANE CAP 16G + 4G (every 60 s, up to
# 30 min, else BLOCKED memory), then run the command under a 16G cap with no swap. Mode `cap`: 8
# threads; `space`: the HF Space shape (AllowedCPUs=0,1, 2 threads). Writes <log> (WAITING-MEM lines,
# then the command's output) and <log>.exit (shell trap; temp file + sync + rename).
# Usage: run_heavy.sh <log> <cap|space> <unit-name> <command...>
set -u
log=$1; mode=$2; unit=$3; shift 3
th=8; cpus=(); [ -n "${CPUS:-}" ] && cpus=(-p "AllowedCPUs=$CPUS")  # optional pin for cap mode
if [ "$mode" = space ]; then th=2; cpus=(-p AllowedCPUs=0,1); elif [ "$mode" != cap ]; then echo "mode $mode" >&2; exit 2; fi
export OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 R7_LOG=$log TOKENIZERS_PARALLELISM=false
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
for i in $(seq 0 30); do
  avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  [ "$avail" -ge $((20 * 1024 * 1024)) ] && break
  echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
  if [ "$i" -eq 30 ]; then echo "BLOCKED memory" >> "$log"; exit 98; fi
  sleep 60
done
echo "MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
start=$(date +%s)
systemd-run --user --scope --quiet --unit="$unit-$start" -p MemoryMax=16G -p MemorySwapMax=0 "${cpus[@]}" "$@" >> "$log" 2>&1
rc=$?
echo "wall $(( $(date +%s) - start )) s" >> "$log"
exit $rc
