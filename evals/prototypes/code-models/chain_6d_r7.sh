#!/usr/bin/env bash
# Round 7: the four 6d reranker runs, one at a time (never beside an embed). Run from p4-chunking/.
# Each arm: gate 1 (live-file sha256), then the resume check (reuse a whole run JSON with .exit 0
# and the arm's settings; rename a torn or other-settings arm .crash and redo it), then the run
# under run_r7.sh (16G cap, no swap, 8 threads).
set -u
G=shared/data/runs/20261120-152608-p4-r7-bge-gate
B=shared/data/runs/20261120-152608-p4-r7-m1-base
D=shared/data/runs/20261120-152608-p4-r7-m1-6d
V=shared/data/code-models/r7-jina-v2
mkdir -p "$D/logs"
export PYTHONDONTWRITEBYTECODE=1
one() {  # arm base out n
  local arm=$1 base=$2 out=$3 n=$4 log="$3/logs/6d-$4"
  sha256sum -c "$V/live-files.sha256" > "$out/logs/gate1-6d-$n.out" 2>&1 || { echo "GATE1 FAIL $arm $n"; exit 9; }
  state=$(.venv-app/bin/python code-models/wrapper_r7.py resume --arm "$arm" --run-dir "$out" --n "$n" --log "$log") || exit 7
  echo "$(date +%T) $arm 6d run $n resume: $state"
  [ "$state" = reuse ] && return 0
  code-models/run_r7.sh "$log" cap "r7-6d-$arm-$n" \
    .venv-app/bin/python code-models/wrapper_r7.py rerank --arm "$arm" --base-dir "$base" --run-dir "$out" --n "$n"
  echo "$(date +%T) $arm 6d run $n exit $(cat "$log.exit")"
  [ "$(cat "$log.exit")" = 0 ] || exit 8
}
one bge "$G" "$G" 1
one bge "$G" "$G" 2
one m1 "$B" "$D" 1
one m1 "$B" "$D" 2
echo "$(date +%T) chain done"
