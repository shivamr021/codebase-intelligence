#!/usr/bin/env bash
# Power-cut drill (common Run safety 5), untimed, gte V2 (int8 ONNX) on gate50, inside a trial folder (never scored):
# A = uninterrupted; B = kill -9 after the first `PROGRESS done>0`, then resume. Pass: B == A exactly, torn line skipped.
set -u
cd "$(dirname "$0")"
rd=../shared/data/runs/$(date +%Y%m%d-%H%M%S)-p4-lab-trial-lab2-speed-drill; mkdir -p "$rd/logs"; echo "$rd" > logs/rundir-drill.txt
cmd=(.venv/bin/python -B jobs.py score --model gte --variant V2 --threads 8 --select data/sample-gate50.json)
./run_step.sh "$rd/logs/A.log" untimed - 8 "${cmd[@]}" --out "$rd/A.jsonl"
./run_step.sh "$rd/logs/B1.log" untimed - 8 "${cmd[@]}" --out "$rd/B.jsonl" &
for i in $(seq 1 600); do rg -q '^PROGRESS done=[1-9]' "$rd/logs/B1.log" 2>/dev/null && break; sleep 0.5; done
pid=$(cut -d' ' -f1 "$rd/logs/B1.log.pid"); kill -9 "$pid"; echo "killed $pid after: $(rg '^PROGRESS done' "$rd/logs/B1.log" | tail -n 1)" >> "$rd/logs/drill.out"
wait
printf '{"q": "torn' >> "$rd/B.jsonl"   # a half line, as a power cut mid-append leaves it
./run_step.sh "$rd/logs/B2.log" untimed - 8 "${cmd[@]}" --out "$rd/B.jsonl"
.venv/bin/python - "$rd" >> "$rd/logs/drill.out" <<'PY'
import json, sys
rd = sys.argv[1]
def rows(p):
    with open(p) as fh:
        next(fh)
        return {(r["q"], r["id"]): r["s"] for r in map(json.loads, fh)}
a, b = rows(f"{rd}/A.jsonl"), rows(f"{rd}/B.jsonl")
d = max(abs(a[k] - b[k]) for k in a) if a.keys() == b.keys() else None
print(f"A {len(a)} B {len(b)} same keys {a.keys() == b.keys()} max abs diff {d}")
print("DRILL " + ("PASS" if d == 0.0 else "FAIL"))
PY
rg -n 'cache:|cached' "$rd/logs/B2.log" >> "$rd/logs/drill.out"
cat "$rd/logs/drill.out"
