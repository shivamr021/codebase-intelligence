"""Setup + Gate (P4/.venv-app, shared/ read only). Writes data/pools.json (the saved 6-base top 50 of
all 200 questions, run 1 and run 2) and data/pairs.jsonl (one line per (query, chunk): the exact
text 6d sends, retrieval.py:1364-1366), then the Gate: the replay's jina 6d score cache re-sorted
through evallane.resort must give the saved 6d order for 160/160 questions in both runs.
Run: ../.venv-app/bin/python -B build_pairs.py  (exit 0 = gate pass; BRIEF-WRONG lines otherwise)"""
import hashlib
import json
import os
import sys

from evallane import HERE, R, hits5, resort
from scorecache import ScoreCache

RUNS = os.path.join(R.DATA, "runs")
BASE = os.path.join(RUNS, "20261119-181439-p4-r6-base")  # dev + held-out pools (brief)
GH_BASE = os.path.join(RUNS, "20261120-152608-p4-r7-bge-gate")  # GitHub 40 pools: same stack, gated below
D6 = os.path.join(RUNS, "20261120-103916-p4-r6-6d-3")
GITHUB = os.path.join(R.HERE, "queries-r7-github.json")
GITHUB_SHA256 = "b85237298afcc0f82c23081699ea86240a63b03df7ac5b742d33321291d095e4"
JINA = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch/scores-70ee21e7ff95.jsonl"
DATA_DIR = os.path.join(HERE, "data")


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def query_sets():
    if R.sha256_file(GITHUB) != GITHUB_SHA256:
        raise SystemExit(f"BRIEF-WRONG {GITHUB}:1 observed=sha256 {R.sha256_file(GITHUB)}")
    return {"dev": R.load_json(R.R5_QUERIES)["queries"], "heldout": R.load_json(R.R6_HELDOUT)["queries"],
            "github": R.load_json(GITHUB)["queries"]}


def ids(es):
    return [e["id"] for e in es]


def main():
    bad = []
    sets = query_sets()
    pools = {}
    for n in (1, 2):
        base = R.load_json(os.path.join(BASE, f"run-{n}", "6-base.json"))
        gh = R.load_json(os.path.join(GH_BASE, f"run-{n}", "6-base.json"))
        same = sum(ids(gh[p]["ranked"][x["id"]]) == ids(base[p]["ranked"][x["id"]]) for p in ("dev", "heldout") for x in sets[p])
        print(f"run {n}: bge-gate 6-base == r6-base on dev+held-out, all 50: {same}/160")
        if same != 160:
            bad.append(f"BRIEF-WRONG {GH_BASE}/run-{n}/6-base.json observed={160 - same} pools differ from r6-base")
        pools[n] = {**{x["id"]: base[p]["ranked"][x["id"]] for p in ("dev", "heldout") for x in sets[p]},
                    **{x["id"]: gh["github"]["ranked"][x["id"]] for x in sets["github"]}}
    differ = sum(ids(pools[1][q]) != ids(pools[2][q]) for q in pools[1])
    print(f"pools run 1 vs run 2, all 200: {differ} differ")
    if differ:
        bad.append(f"BRIEF-WRONG {BASE} observed=run-2 pools differ for {differ} questions")
    baseline = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
    doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
    texts = {R.fixed_chunk_id(c["repo"], c): c["text"] for c in R.resolve_texts(doc, baseline)}  # 6d as_input
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = os.path.join(DATA_DIR, ".pairs.jsonl.tmp")
    n_pairs = 0
    with open(tmp, "w") as fh:
        for part, qs in sets.items():
            for x in qs:
                for rank, e in enumerate(pools[1][x["id"]], start=1):
                    t = texts[e["id"]]
                    fh.write(json.dumps({"q": x["id"], "part": part, "rank": rank, "id": e["id"], "h": sha(t),
                                         "query": x["question"], "text": t}) + "\n")
                    n_pairs += 1
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, os.path.join(DATA_DIR, "pairs.jsonl"))
    tmp = os.path.join(DATA_DIR, ".pools.json.tmp")
    with open(tmp, "w") as fh:
        json.dump({"pools": pools[1], "sources": {"dev+heldout": BASE, "github": GH_BASE}}, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, os.path.join(DATA_DIR, "pools.json"))
    print(f"pairs.jsonl: {n_pairs} pairs over {sum(map(len, sets.values()))} questions")
    # Gate: jina cache keyed (qid, sha256(text)); every 160-question pair must be in it
    with open(JINA) as fh:
        st = json.loads(fh.readline())["header"]
    jina = {}
    with open(JINA) as fh:
        next(fh)
        for line in fh:
            r = json.loads(line)
            jina[(r["q"], r["h"])] = r["s"]
    qs160 = sets["dev"] + sets["heldout"]
    scores, miss = {}, 0
    for x in qs160:
        for e in pools[1][x["id"]]:
            k = (x["id"], sha(texts[e["id"]]))
            miss += k not in jina
            scores[(x["id"], e["id"])] = jina.get(k, float("-inf"))
    print(f"gate: jina cache {os.path.basename(JINA)} settings {st}; 160-question pairs not in it: {miss}")
    ranked = resort(qs160, pools[1], texts, scores)
    for n in (1, 2):
        d6 = R.load_json(os.path.join(D6, f"run-{n}", "6d.json"))
        saved = {**d6["dev"]["ranked"], **d6["heldout"]["ranked"]}
        same = sum(ids(ranked[x["id"]]) == ids(saved[x["id"]]) for x in qs160)
        h = hits5(qs160, ranked)
        dev, ho = sum(h[x["id"]] for x in sets["dev"]), sum(h[x["id"]] for x in sets["heldout"])
        print(f"gate run {n}: re-sorted == saved 6d (all 50): {same}/160; dev {dev}/120, held-out {ho}/40")
        if same != 160 or (dev, ho) != (99, 23) or miss:
            bad.append(f"BRIEF-WRONG {D6}/run-{n}/6d.json observed={same}/160 same, dev {dev}, held-out {ho}, missing {miss}")
    shared = sorted(m.__file__ for m in list(sys.modules.values())
                    if getattr(m, "__file__", None) and os.path.dirname(os.path.realpath(m.__file__)) == os.path.realpath(R.HERE))
    for f in shared:
        print(f"shared sha256 {R.sha256_file(f)} {os.path.relpath(f, os.path.dirname(R.HERE))}")
    for f in (R.R5_QUERIES, R.R6_HELDOUT, GITHUB, os.path.join(R.DATA, "r4-chunks-line-windows+name.json"),
              os.path.join(R.DATA, "r4-chunks-baseline.json"), JINA):
        print(f"input sha256 {R.sha256_file(f)} {f}")
    print("GATE " + ("FAIL " + "; ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
