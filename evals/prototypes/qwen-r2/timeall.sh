#!/usr/bin/env bash
# All timed steps for the given variants, layout by layout (all 8-thread rows first): 8 threads x2, 2 threads on 0,16 x2, 2 threads on 0,1 x2,
# AVX2 stand-in at 8 threads x1. Existing results are kept (never re-timed). Usage: timeall.sh <dir> <band|-> V...
set -u
cd "$(dirname "$0")"
dir=$1; band=$2; shift 2
Q=R4-javascript-09,R5-tsx-01
extra=(); [ "$band" != - ] && extra=(--band "$band")
for spec in "t8 0-7 8 native 1" "t8 0-7 8 native 2" "avx2 0-7 8 avx2 1" "t2ht 0,16 2 native 1" \
            "t2ht 0,16 2 native 2" "t2c 0,1 2 native 1" "t2c 0,1 2 native 2"; do
  for v in "$@"; do
    read -r lay cpus th isa n <<< "$spec"
    f=$dir/$v-$lay-$n
    [ -f "$f.json" ] && continue
    ./timed.sh "$f.log" "$cpus" "$th" "$isa" ../rerankers/.venv/bin/python -B run2.py bench --variant "$v" \
      --questions "$Q" --threads "$th" --out "$f.json" "${extra[@]}"
    echo "$v $lay $n exit $? $(rg -o 's_per_query=[0-9.]+ pressure=[0-9.]+' "$f.log")"
  done
done
