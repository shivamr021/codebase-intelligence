#!/usr/bin/env bash
# One heavy step of the pool lane: wait for MemAvailable >= LANE CAP 16 GB + 4 GB (every 60 s, up to
# 30 min, WAITING-MEM lines), then run the command under a 16G cap with no swap. Mode `lab`: 8 threads;
# `space`: the HF Space shape (AllowedCPUs=0,1, 2 threads). Writes <log> (output), <log>.mem and
# <log>.exit (trap: temp file + sync + rename). The python side writes <log>.pid and PROGRESS lines.
# Usage: run_heavy.sh <log> <lab|space> <unit-name> <command...>
set -u
log=$1; mode=$2; unit=$3; shift 3
th=8; cpus=()
if [ "$mode" = space ]; then th=2; cpus=(-p AllowedCPUs=0,1); elif [ "$mode" != lab ]; then echo "mode $mode" >&2; exit 2; fi
export EMBED_THREADS=$th OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th RR_THREADS=$th HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
export HF_MODULES_CACHE=/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/code-models/hf-modules
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
for i in $(seq 0 30); do
  avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  echo "$(date +%T) MemAvailable_kb=$avail" >> "$log.mem"
  [ "$avail" -ge $((20 * 1024 * 1024)) ] && break
  echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
  if [ "$i" -eq 30 ]; then echo "BLOCKED memory" >> "$log.mem"; exit 98; fi
  sleep 60
done
start=$(date +%s)
systemd-run --user --scope --quiet --unit="$unit-$start" -p MemoryMax=16G -p MemorySwapMax=0 "${cpus[@]}" "$@" >> "$log" 2>&1
rc=$?
echo "wall $(( $(date +%s) - start )) s" >> "$log"
exit $rc
