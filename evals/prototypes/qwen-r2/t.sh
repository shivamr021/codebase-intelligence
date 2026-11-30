#!/usr/bin/env bash
# Run one test (or the suite) in the lane venv; append the first error line to logs/tdd.log.
cd "$(dirname "$0")"
out=$(PYTHONDONTWRITEBYTECODE=1 ../rerankers/.venv/bin/python -m pytest -q -p no:cacheprovider "test_r2.py${1:+::$1}" 2>&1); rc=$?
echo "$out" | tail -n 25
first=$(echo "$out" | rg -m1 '^E |^test_r2.py:[0-9]+: |Error' || true)
echo "$(date +%T) rc=$rc ${1:-suite} :: $first" >> logs/tdd.log
exit $rc
