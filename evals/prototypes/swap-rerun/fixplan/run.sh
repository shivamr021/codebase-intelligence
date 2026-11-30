#!/usr/bin/env bash
# The P5 run (lane F-RUN2). Pattern: swap-rerun/coverage/run.sh (read only), with this folder's path.
# Usage: run.sh <log> <script.py> <args...>, e.g. run.sh <log> run.py --manifest P ... --out D.
# Writes <log>, <log>.pid (by Python) and <log>.exit.
set -u
log=$1; script=$2; shift 2
P4=$(cd "$(dirname "$0")/../.." && pwd); here=$P4/swap-rerun/fixplan
if [ -e "$log" ]; then
  [ "$(cat "$log.exit" 2>/dev/null)" = 0 ] && { echo "$log already finished with exit 0"; exit 0; }
  stamp=$(date +%Y%m%d%H%M%S)
  for f in "$log" "$log.exit" "$log.pid"; do [ -e "$f" ] && mv "$f" "$f.$stamp.crash"; done
fi
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
for i in $(seq 0 30); do
  avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  [ "$avail" -ge $((20 * 1024 * 1024)) ] && break
  echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
  [ "$i" -eq 30 ] && { echo "BLOCKED memory" >> "$log"; exit 98; }
  sleep 60
done
echo "MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"
start=$(date +%s)
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 \
  env OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 EMBED_THREADS=8 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  TOKENIZERS_PARALLELISM=false LANE_LOG="$log" \
  taskset -c "${CPUS:-0-7}" "$P4/.venv-app/bin/python" -I -B -X pycache_prefix="$here/.no-bytecode" \
  "$here/$script" "$@" >> "$log" 2>&1
rc=$?
echo "wall $(( $(date +%s) - start )) s" >> "$log"
exit $rc
