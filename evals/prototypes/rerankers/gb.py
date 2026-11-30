"""Secondary rows, no verdict (P4/.venv-app, replay code imported read only): the replay's G-B group
(6r2 siblings -> +I9 -> +I12 slices -> +I1 containment collapse, groups.py:66-73, picks.json) with the
replay Env's score cache swapped for one arm's scores (keyed (qid, sha256(input)), as lib.py:53-65).
  gb.py <arm> <cache.jsonl>[,<cache2.jsonl>] [--jina]   (--jina: the replay's own cache, a check)
Pairs the arm has no score for go to data/need-gb-<arm>.jsonl (exit 3); score them, then re-run."""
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
from scorecache import ScoreCache  # noqa: E402

arm, paths = sys.argv[1], sys.argv[2].split(",")
E = I.env()
if "--jina" not in sys.argv:
    s = {}
    for p in paths:
        with open(p) as fh:
            st = json.loads(fh.readline())["settings"]
        s.update(ScoreCache(p, st).by_hash)
    E.cache.s = s
rows = G.group_rows("G-B")
res = {}
for name, fn in rows:
    rk = {p: {} for p in PARTS}
    for q in QIDS:
        rk[PART[q]][q] = fn(q)
    res[name] = rk
if E.n_need():
    out = os.path.join(HERE, "data", f"need-gb-{arm}.jsonl")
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
    print(f"| {arm} {name} | {m['dev']['span']}/120 | {m['heldout']['span']}/40 | {len(fx)} {', '.join(fx) or '-'} | {len(ls)} {', '.join(ls) or '-'} |")
