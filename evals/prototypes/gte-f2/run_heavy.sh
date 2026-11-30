#!/usr/bin/env bash
# Heavy step of lane qf-p4-lab2-gte-f2 (LANE CAP 8G): wait for MemAvailable >= 12G (60 s polls, 30 min, else
# BLOCKED memory), then run under MemoryMax=8G, no swap, pinned to CPUS (default: the small-cache half).
# Writes <log> and <log>.exit (shell trap). Usage: run_heavy.sh <log> <unit-name> <threads> <command...>
set -u
log=$1; unit=$2; th=$3; shift 3
export OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 R7_LOG=$log TOKENIZERS_PARALLELISM=false
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
for i in $(seq 0 30); do
  avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  [ "$avail" -ge $((12 * 1024 * 1024)) ] && break
  echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
  if [ "$i" -eq 30 ]; then echo "BLOCKED memory" >> "$log"; exit 98; fi
  sleep 60
done
echo "MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
start=$(date +%s)
systemd-run --user --scope --quiet --unit="$unit-$start" -p MemoryMax=8G -p MemorySwapMax=0 -p "AllowedCPUs=${CPUS:-8-15,24-31}" "$@" >> "$log" 2>&1
rc=$?
echo "wall $(( $(date +%s) - start )) s" >> "$log"
exit $rc
