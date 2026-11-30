#!/bin/bash
# usage: run_heavy.sh <log> <threads> <need> <cache> [taskset cpus]   (Run safety 3: .pid by python, .exit by this trap)
LOG=$1; THREADS=$2; NEED=$3; CACHE=$4; CPUS=$5
trap 'echo $? > "$LOG.exit"' EXIT
rm -f "$LOG.exit"
PRE=""
[ -n "$CPUS" ] && PRE="taskset -c $CPUS"
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 LT_LOG="$LOG" LT_THREADS="$THREADS" PYTHONDONTWRITEBYTECODE=1 \
  systemd-run --user --scope -p MemoryMax=${CAP:-8G} -p MemorySwapMax=0 --setenv=LT_LOG="$LOG" --setenv=LT_THREADS="$THREADS" \
  $PRE /home/anshu0312/personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -I -B \
  /home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie/lt_run.py score "$NEED" "$CACHE" > "$LOG" 2>&1
