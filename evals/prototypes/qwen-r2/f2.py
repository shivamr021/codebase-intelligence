"""Secondary row, no verdict (P4/.venv-app): Qwen scores on the F2 pool
(shared/data/runs/20261121-135640-p4-lab-F2/run-1/F2.json, read only), best score first, ties keep the pool order.
  f2.py need CACHE[,CACHE2]   -> data/need-f2.jsonl: F2 pairs whose (question, text) no cache holds
  f2.py eval CACHE[,CACHE2]   -> strict span-hit@5 per set, dev fixes and losses vs 6d"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(os.path.dirname(HERE), "rerankers"))
import evaluate as EV  # noqa: E402
from evallane import R  # noqa: E402
from r2lib import Cache, ranked  # noqa: E402

F2 = os.path.join(R.DATA, "runs", "20261121-135640-p4-lab-F2")


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()


def main(mode, paths):
    pools = {n: R.load_json(os.path.join(F2, f"run-{n}", "F2.json"))["pools"] for n in (1, 2)}
    differ = sum(pools[1][q] != pools[2][q] for q in pools[1])
    doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
    base = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
    chunk = {R.fixed_chunk_id(c["repo"], c): c for c in R.resolve_texts(doc, base)}
    by_hash = {}
    for p in paths.split(","):
        with open(p) as fh:
            by_hash.update(Cache(p, json.loads(fh.readline())["settings"]).by_hash)
    sets = EV.query_sets()
    qtext = {x["id"]: x["question"] for qs in sets.values() for x in qs}
    need = [(q, i) for q, ids in pools[1].items() for i in ids if (q, sha(chunk[i]["text"])) not in by_hash]
    print(f"F2 pools: {len(pools[1])} questions, run-1 vs run-2 pools differ for {differ}; pairs not cached: {len(need)}")
    if mode == "need":
        with open(os.path.join(HERE, "data", "need-f2.jsonl"), "w") as fh:
            for q, i in need:
                t = chunk[i]["text"]
                fh.write(json.dumps({"q": q, "id": i, "h": sha(t), "query": qtext[q], "text": t}) + "\n")
        return 0
    if need:
        print("missing scores; run `need` and score them first")
        return 3
    b6 = EV.base_hits(sets, 1)
    for part, qs in sets.items():
        hits = {}
        for x in qs:
            ids = pools[1][x["id"]]
            s = {i: by_hash[(x["id"], sha(chunk[i]["text"]))] for i in ids}
            entries = [{k: v for k, v in chunk[i].items() if k != "text"} for i in ranked(ids, s)]
            hits[x["id"]] = R.in_top5(R.first_hit_rank(x, entries, k=5, hit=R.span_hit))
        fx = sorted(q for q in hits if hits[q] and not b6[part][q])
        ls = sorted(q for q in hits if b6[part][q] and not hits[q])
        print(f"| qwen on F2 pool, {part} | {sum(hits.values())}/{len(qs)} | 6d {sum(b6[part].values())} | "
              f"fixes {len(fx)} {', '.join(fx) or '-'} | losses {len(ls)} {', '.join(ls) or '-'} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
