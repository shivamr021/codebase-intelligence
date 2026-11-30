#!/usr/bin/env bash
# Power-cut drill (qf-p4-lab-common.md Run safety 5) for the picked variant in the Space shape: start the trial
# score, kill -9 the scorer after its first `PROGRESS done>0`, append half a JSON line to the cache, rename the
# logs .crash, resume, then compare the cache with the uninterrupted trial cache (must be equal exactly).
# Usage: drill.sh <drill dir> <uninterrupted trial cache> <variant>
set -u
cd "$(dirname "$0")"
dir=$1; ref=$2; v=$3
mkdir -p "$dir/logs"
run() { ./timed.sh "$dir/logs/drill.log" 0,1 2 native ../rerankers/.venv/bin/python -B run2.py score --variant "$v" \
          --order data/order.json --select ../rerankers/data/trial/select-qwen-6d.jsonl --cache-dir "$dir" --threads 2 --label trial; }
run & bg=$!
until rg -q 'PROGRESS done=[1-9]' "$dir/logs/drill.log" 2>/dev/null; do sleep 2; done
read -r pid _ < "$dir/logs/drill.log.pid"
kill -9 "$pid"; wait "$bg"; echo "killed pid $pid, exit $(cat "$dir/logs/drill.log.exit")"
cache=$(fd -t f -e jsonl . "$dir" | head -1)
echo "lines on disk after kill: $(wc -l < "$cache")"
printf '{"fp": "torn", "q": "R4-python-01", "id": "x", "h": "y", "s": 0.' >> "$cache"
for f in "$dir"/logs/drill.log*; do mv "$f" "$f.crash"; done
run; echo "resume exit $(cat "$dir/logs/drill.log.exit")"
rg 'cache:|cached' "$dir/logs/drill.log"
../rerankers/.venv/bin/python -B - "$cache" "$ref" <<'EOF'
import json, sys
def load(p):
    with open(p) as fh:
        next(fh)
        return {(r["q"], r["id"]): r["s"] for r in map(json.loads, fh)}
a, b = load(sys.argv[1]), load(sys.argv[2])
diff = max(abs(a[k] - b[k]) for k in b) if set(a) == set(b) else None
print(f"drill {len(a)} vs trial {len(b)} keys, same keys {set(a) == set(b)}, max abs diff {diff}")
print("DRILL " + ("PASS" if diff == 0.0 else "FAIL"))
sys.exit(0 if diff == 0.0 else 1)
EOF
