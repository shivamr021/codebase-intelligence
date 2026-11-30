#!/usr/bin/env bash
# Power-cut drill (common file, Run safety 5) on 60 pairs: A = uninterrupted; B = kill -9 after the first PROGRESS done>0, then resume.
# Pass only if B's final cache holds the same (q, id) -> score map as A (diff 0) and no torn line was used.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); P4=$(dirname "$HERE"); D=$HERE/drill; rm -rf "$D"; mkdir -p "$D/A" "$D/B"
head -60 "$HERE/data/need-pairs.jsonl" | python3 -c "import sys,json
for l in sys.stdin:
    p=json.loads(l); print(json.dumps([p['q'],p['id']]))" > "$D/select.jsonl"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=8 TOKENIZERS_PARALLELISM=false
run() { # dir log
  R7_LOG=$2 systemd-run --user --scope --quiet -p AllowedCPUs=8-15,24-31 -p MemoryMax=8G -p MemorySwapMax=0 \
    "$P4/rerankers/.venv/bin/python" -B "$P4/rerankers/score.py" score --arm gte-6d --cache-dir "$1" --threads 8 --batch 4 \
    --pairs "$HERE/data/need-pairs.jsonl" --select "$D/select.jsonl" --label drill
}
run "$D/A" "$D/A.log" > "$D/A.out" 2>&1
echo "A exit=$?"
run "$D/B" "$D/B.log" > "$D/B1.out" 2>&1 &
for i in $(seq 1 600); do
  if rg -q "PROGRESS done=[1-9]" "$D/B1.out" 2>/dev/null; then break; fi; sleep 0.1
done
pid=$(cut -d' ' -f1 "$D/B.log.pid"); kill -9 "$pid"; wait 2>/dev/null
echo "B killed pid=$pid after: $(rg -o 'PROGRESS done=[0-9]+ total=[0-9]+' "$D/B1.out" | tail -1)"
echo "B cache lines after kill: $(wc -l < "$D"/B/scores-gte-6d-drill-*.jsonl)"
run "$D/B" "$D/B.log" > "$D/B2.out" 2>&1
echo "B resume exit=$?"; rg "cached|skipped" "$D/B2.out"
python3 - "$D" <<'PY'
import glob, json, sys
d = sys.argv[1]
def load(p):
    rows = [json.loads(l) for l in open(glob.glob(p)[0])][1:]
    return {(r["q"], r["id"]): r["s"] for r in rows}, len(rows)
a, na = load(d + "/A/scores-gte-6d-drill-*.jsonl")
b, nb = load(d + "/B/scores-gte-6d-drill-*.jsonl")
diff = max(abs(a[k] - b[k]) for k in a) if set(a) == set(b) else None
print(f"DRILL A pairs {na}, B pairs {nb} (lines, duplicates would show), same keys {set(a) == set(b)}, max abs diff {diff}")
print("DRILL " + ("PASS" if diff is not None and diff <= 1e-4 and na == nb == 60 else "FAIL"))
PY
