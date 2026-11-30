#!/usr/bin/env bash
# Heavy step of lane qf-p4-lab2-speed. MemAvailable >= LANE CAP 12G + 4G (else WAITING-MEM every 60 s, up to
# 30 min, then BLOCKED memory); then the command in its own scope: MemoryMax=12G, no swap, pinned CPUs.
#   timed:   inside `flock P4/.lab-timing.lock`, CPUs as given (0-7 | 0,16 | 0,1)
#   held:    as timed, inside a lock the caller holds (one hold = the 3 layouts of one row)
#   untimed: CPUs 8-15,24-31, no lock
# FALLBACK:TOOL AllowedCPUs -> taskset -c (same set, inside the scope): the user manager has no cpuset
# controller, so AllowedCPUs alone is ignored (logs/cpuset-evidence.txt). AllowedCPUs is kept for the record.
# Writes <log> and <log>.exit (trap; temp + sync + rename). Usage: run_step.sh <log> <timed|untimed> <cpus> <threads> <cmd...>
set -u
log=$1; mode=$2; cpus=$3; th=$4; shift 4
lock=/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lab-timing.lock
export OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 \
  R7_LOG=$log TOKENIZERS_PARALLELISM=false
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
for i in $(seq 0 30); do
  avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  [ "$avail" -ge $((16 * 1024 * 1024)) ] && break
  echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
  if [ "$i" -eq 30 ]; then echo "BLOCKED memory" >> "$log"; exit 98; fi
  sleep 60
done
echo "MEM avail_mb=$((avail / 1024)) ts=$(date +%s) mode=$mode cpus=$cpus threads=$th" >> "$log"
unit="p4-lab2-speed-$(date +%s%N)"
scope=(systemd-run --user --scope --quiet --unit="$unit" -p MemoryMax=12G -p MemorySwapMax=0)
if [ "$mode" = timed ]; then
  export LOCK_ASKED=$(date +%s.%N)
  flock "$lock" "${scope[@]}" -p AllowedCPUs="$cpus" taskset -c "$cpus" "$@" >> "$log" 2>&1
elif [ "$mode" = held ]; then  # timed, the caller already holds the lock (jobs.py refuses otherwise)
  "${scope[@]}" -p AllowedCPUs="$cpus" taskset -c "$cpus" "$@" >> "$log" 2>&1
elif [ "$mode" = untimed ]; then
  "${scope[@]}" -p AllowedCPUs=8-15,24-31 taskset -c 8-15,24-31 "$@" >> "$log" 2>&1
else
  echo "mode $mode" >&2; exit 2
fi
