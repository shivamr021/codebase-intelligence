#!/usr/bin/env bash
# Round 7 heavy step: wait for MemAvailable >= 16 GB (every 60 s, up to 30 min), then run the
# command under a 16G cap with no swap. Mode `cap`: 8 threads; `space`: the HF Space shape
# (2 CPUs, AllowedCPUs=0,1, 2 threads). Never uncapped. Writes <log> (WAITING-MEM lines, then the
# command's output), <log>.mem and <log>.exit (shell trap, temp file + sync + rename).
# Usage: run_r7.sh <log> <cap|space> <unit-name> <command...>
set -u
log=$1; mode=$2; unit=$3; shift 3
th=8; cpus=()
if [ "$mode" = space ]; then th=2; cpus=(-p AllowedCPUs=0,1); elif [ "$mode" != cap ]; then echo "mode $mode" >&2; exit 2; fi
export EMBED_THREADS=$th OMP_NUM_THREADS=$th HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 R7_LOG=$log
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
for i in $(seq 0 30); do
  avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  echo "$(date +%T) MemAvailable_kb=$avail" >> "$log.mem"
  [ "$avail" -ge $((16 * 1024 * 1024)) ] && break
  echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
  if [ "$i" -eq 30 ]; then echo "BLOCKED memory" >> "$log.mem"; exit 98; fi
  sleep 60
done
start=$(date +%s)
systemd-run --user --scope --quiet --unit="$unit-$start" -p MemoryMax=16G -p MemorySwapMax=0 "${cpus[@]}" "$@" >> "$log" 2>&1
rc=$?
echo "wall $(( $(date +%s) - start )) s" >> "$log"
exit $rc
