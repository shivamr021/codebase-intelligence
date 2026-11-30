"""Secondary G-B rows, no verdict (P4/.venv-app): rerankers/gb.py's steps (read only there) with the Qwen
caches swapped in, except that missing pairs go to qwen-r2/data/need-gb.jsonl (gb.py would write into
rerankers/data, which this lane must not touch). Exit 3 = pairs to score first.
  gb2.py <cache.jsonl>[,<cache2.jsonl>]"""
import hashlib
import json
import os
import sys

REPLAY = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPLAY)
import groups as G  # noqa: E402
import ideas as I  # noqa: E402
from ideas import QIDS  # noqa: E402
from lib import PARTS, PART, QBY, metrics, run  # noqa: E402

sys.path.insert(0, HERE)
from r2lib import Cache  # noqa: E402

E = I.env()
s = {}
for p in sys.argv[1].split(","):
    with open(p) as fh:
        s.update(Cache(p, json.loads(fh.readline())["settings"]).by_hash)
E.cache.s = s
res = {}
for name, fn in G.group_rows("G-B"):
    rk = {p: {} for p in PARTS}
    for q in QIDS:
        rk[PART[q]][q] = fn(q)
    res[name] = rk
if E.n_need():
    out = os.path.join(HERE, "data", "need-gb.jsonl")
    with open(out, "w") as fh:
        for q, ts in E.need.items():
            for t in ts:
                h = hashlib.sha256(t.encode()).hexdigest()
                fh.write(json.dumps({"q": q, "id": "h:" + h, "h": h, "query": QBY[q]["question"], "text": t}) + "\n")
    print(f"need {E.n_need()} pairs over {len(E.need)} questions -> {out}")
    sys.exit(3)
d6 = run("6d")
base = metrics({p: d6[p]["ranked"] for p in PARTS})
print("| row | dev strict@5 | held-out strict@5 | dev fixes vs 6d | dev losses vs 6d |\n|---|---|---|---|---|")
for name, rk in res.items():
    m = metrics(rk)
    fx = sorted(q for q, h in m["dev"]["hits"].items() if h and not base["dev"]["hits"][q])
    ls = sorted(q for q, h in m["dev"]["hits"].items() if base["dev"]["hits"][q] and not h)
    print(f"| qwen {name} | {m['dev']['span']}/120 | {m['heldout']['span']}/40 | {len(fx)} {', '.join(fx) or '-'} | "
          f"{len(ls)} {', '.join(ls) or '-'} |")
