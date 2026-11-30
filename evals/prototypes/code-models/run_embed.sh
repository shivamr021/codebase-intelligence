#!/usr/bin/env bash
# One embed process: run_embed.sh <model-id> <role> <out-dir> <log-prefix> [extra embed.py args]
# Offline, 8 threads. An OOM kill (exit 137) retries once at half the batch; the exit code goes to <log-prefix>.exit.
set -u
cd "$(dirname "$0")"
model=$1 role=$2 out=$3 log=$4
shift 4
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 EMBED_THREADS=8 PYTHONDONTWRITEBYTECODE=1
export HF_MODULES_CACHE="$PWD/../shared/data/code-models/hf-modules"
batch=16
timeout 10800 .venv/bin/python embed.py --model "$model" --role "$role" --out "$out" --batch $batch "$@" > "$log.out" 2> "$log.err"
code=$?
[ $code -eq 124 ] && echo "BLOCKED time $model 180" >> "$log.blocked"
if [ $code -eq 137 ]; then
  echo "OOM kill at batch $batch; retry at $((batch / 2))" >> "$log.oom"
  batch=$((batch / 2))
  .venv/bin/python embed.py --model "$model" --role "$role" --out "$out" --batch $batch "$@" > "$log.out" 2> "$log.err"
  code=$?
  [ $code -eq 137 ] && echo "BLOCKED memory $model" >> "$log.oom"
fi
echo $code > "$log.exit"
