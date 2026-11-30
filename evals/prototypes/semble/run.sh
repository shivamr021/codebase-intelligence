#!/usr/bin/env bash
# Run one Semble index+search process under the 16 GB cap, offline.
#   run.sh <log> <threads> [space] -- <run.py args>
#   `space` adds AllowedCPUs=0,1 (the HF Space cpu-basic shape).
# Writes <log>.exit with the exit code (trap), run.py writes <log>.pid and PROGRESS lines.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
LOG="$1"; THREADS="$2"; shift 2
CPUS=()
if [ "${1:-}" = "space" ]; then CPUS=(-p AllowedCPUs=0,1); shift; fi
[ "${1:-}" = "--" ] && shift
rm -f "$LOG.exit"
trap 'rc=$?; echo "$rc" > "$LOG.exit"' EXIT
export HF_HOME="$HERE/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
export SEMBLE_CACHE_LOCATION="$HERE/out/semble-cache" SEMBLE_INDEX_WORKERS=0
export OMP_NUM_THREADS="$THREADS" OPENBLAS_NUM_THREADS="$THREADS" MKL_NUM_THREADS="$THREADS" RAYON_NUM_THREADS="$THREADS"
export TOKENIZERS_PARALLELISM=false PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 "${CPUS[@]}" \
  "$HERE/.venv/bin/python" -s -P "$HERE/run.py" "$@" --threads "$THREADS" --log "$LOG" >> "$LOG" 2>&1
