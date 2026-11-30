#!/usr/bin/env bash
# All embeds of one model: run 1 (every passage, then the 160 questions), run 2 (seeded 500-passage
# sample + the 160 questions), then the run-2 vs run-1 compare. Usage: run_model.sh <model-id> <key>
set -u
cd "$(dirname "$0")"
model=$1 key=$2
V=../shared/data/code-models/$key L=logs/embed/$key
mkdir -p "$L"
./run_embed.sh "$model" passage "$V/passage" "$L/passage-run1" || true
[ "$(cat "$L/passage-run1.exit")" = 0 ] || exit 1
./run_embed.sh "$model" query "$V/query" "$L/query-run1"
./run_embed.sh "$model" passage "$V/passage-run2" "$L/passage-run2" --sample 500 --seed 20261119
./run_embed.sh "$model" query "$V/query-run2" "$L/query-run2"
for role in passage query; do
  .venv/bin/python embed.py --compare "$V/$role" "$V/$role-run2" > "$V/$role-run2/compare.json"
done
echo done > "$L/all.exit"
