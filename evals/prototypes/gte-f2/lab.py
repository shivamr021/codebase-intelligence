"""gte-F2 lab driver (P4/.venv-app; shared/, pool-recall/, rerankers/ imported read only).
  lab.py gates          Gate 1 (jina on F2 pools == saved F2 ranks) and Gate 2 (gte cache on 6-base == saved gte-6d ranks)
  lab.py prep           data/need-pairs.jsonl (pairs no cache holds), data/all-pairs.jsonl, data/select-run2.jsonl
  lab.py eval --n 1|2 --run-dir D [--mine CACHE] [--run2 CACHE] [--facts F,F]
Pure logic lives in cachelib.py and rankcore.py (unit tested)."""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(P4, "pool-recall"), os.path.join(P4, "code-models"), os.path.join(P4, "rerankers")]
import arms  # noqa: E402
import pool  # noqa: E402
from cachelib import SettingsMismatch, plan_pairs, read_scores  # noqa: E402
from keeprule import runs_match  # noqa: E402
from rankcore import rerank_ids  # noqa: E402

R = arms.R
RUNS = os.path.join(R.DATA, "runs")
F2_DIR = os.path.join(RUNS, "20261121-135640-p4-lab-F2", "run-{n}", "F2.json")
GTE_DIR = os.path.join(RUNS, "20261121-082311-p4-lab-gte-6d")
GTE_CACHE = os.path.join(GTE_DIR, "scores-gte-6d-4d192fe85064.jsonl")
GTE_CACHE_RUN2 = os.path.join(GTE_DIR, "scores-gte-6d-run2-f53e838f63a8.jsonl")
GTE_RUN = os.path.join(GTE_DIR, "run-{n}", "gte-6d.json")
GATE6D = os.path.join(RUNS, "20261121-140240-p4-lab-gate", "run-{n}", "gate.json")
JINA_FILES = (os.path.join(arms.REPLAY, "scores-70ee21e7ff95.jsonl"), os.path.join(P4, "pool-recall", "cache", "scores-70ee21e7ff95.jsonl"))
POOLS6 = os.path.join(P4, "rerankers", "data", "pools.json")
DATA = os.path.join(HERE, "data")
PARTS = arms.PARTS
SEED, SAMPLE = 20261121, 500


def brief_wrong(where, observed):
    raise SystemExit(f"BRIEF-WRONG {where} observed={observed}")


def texts_by_id():
    """chunk id -> the exact reranker input text 6d and gte-6d send (rerankers/build_pairs.py:58)."""
    baseline = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
    doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
    return {R.fixed_chunk_id(c["repo"], c): c["text"] for c in R.resolve_texts(doc, baseline)}


def header_settings(path):
    with open(path) as fh:
        row = json.loads(fh.readline())
    return row.get("settings", row.get("header"))


def gte_scores(extra=(), run2=None):
    """gte-6d scores {(q, text hash): s}: round-1 cache, `extra` caches (same settings), then the run-2 file
    (settings + run=2) laid over them."""
    st = header_settings(GTE_CACHE)
    out = read_scores(GTE_CACHE, st)
    for path in extra:
        out.update(read_scores(path, st))
    if run2:
        out.update(read_scores(run2, dict(st, run=2)))
    return out, st


def jina_scores(settings):
    out = {}
    for path in JINA_FILES:
        out.update(pool.read_cache(path, settings)[0])
    return out


def rank_all(queries, pools, texts, scores):
    """{qid: ids re-sorted}; a pair with no score raises KeyError (BRIEF-WRONG at the caller)."""
    return {x["id"]: rerank_ids(x["id"], pools[x["id"]], texts, scores) for x in queries}


def saved_ids(run, parts=PARTS):
    return {q: [e["id"] for e in lst] for p in parts for q, lst in run[p]["ranked"].items()}


def compare(name, got, saved):
    same = sum(got[q] == saved[q] for q in saved)
    print(f"{name}: re-sorted == saved (all 50 ids in order): {same}/{len(saved)}")
    return same == len(saved)


def gates():
    S = arms.query_sets()
    qs = [x for p in PARTS for x in S[p]]
    texts = texts_by_id()
    bad = []
    for n in (1, 2):  # Gate 1: jina on F2 pools
        f2 = R.load_json(F2_DIR.format(n=n))
        jina = jina_scores(f2["settings"])
        try:
            got = rank_all(qs, f2["pools"], texts, jina)
        except KeyError as e:
            brief_wrong(f"{JINA_FILES}", f"pair in neither jina file: {e}")
        if not compare(f"gate 1 run {n} (jina, F2 pools)", got, saved_ids(f2["scores"])):
            bad.append(f"gate 1 run {n}")
    pools6 = {q: [e["id"] for e in es] for q, es in R.load_json(POOLS6)["pools"].items()}
    for n in (1, 2):  # Gate 2: gte cache on 6-base pools
        scores, st = gte_scores(run2=GTE_CACHE_RUN2 if n == 2 else None)
        got = rank_all(qs, pools6, texts, scores)
        if not compare(f"gate 2 run {n} (gte, 6-base pools)", got, saved_ids(R.load_json(GTE_RUN.format(n=n)))):
            bad.append(f"gate 2 run {n}")
    print("GATES " + ("FAIL " + "; ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


def write_lines(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def prep():
    S = arms.query_sets()
    qs = [x for p in PARTS for x in S[p]]
    texts = texts_by_id()
    pool_sets = [R.load_json(F2_DIR.format(n=n))["pools"] for n in (1, 2)]
    for ps in pool_sets:
        miss = [i for ids in ps.values() for i in ids if i not in texts]
        if miss:
            brief_wrong(F2_DIR, f"{len(miss)} chunk ids with no text, first {miss[0]}")
    cache, _ = gte_scores()
    reused, need = plan_pairs(pool_sets, qs, texts, cache)
    _, every = plan_pairs(pool_sets, qs, texts, {})
    pick = sorted(random.Random(SEED).sample(sorted((p["q"], p["id"]) for p in every), SAMPLE))
    write_lines(os.path.join(DATA, "need-pairs.jsonl"), need)
    write_lines(os.path.join(DATA, "all-pairs.jsonl"), every)
    write_lines(os.path.join(DATA, "select-run2.jsonl"), [list(k) for k in pick])
    print(f"pairs over F2 run 1+2 pools: {len(every)}; reused from gte cache: {len(reused)}; to score: {len(need)}; run-2 sample {len(pick)} (seed {SEED})")


def alternates():
    return {k: [tuple(x) for x in v] for k, v in R.load_json(os.path.join(arms.REPLAY, "alternates.json"))["alternates"].items()}


def evaluate(n, run_dir, mine, run2, facts):
    R.no_network()
    S = arms.query_sets()
    qs = [x for p in PARTS for x in S[p]]
    texts = texts_by_id()
    f2 = R.load_json(F2_DIR.format(n=n))
    scores, st = gte_scores([mine])
    match = None
    if n == 2:
        again = read_scores(run2, dict(st, run=2))
        if any(k not in scores for k in again):
            brief_wrong(run2, "a run-2 pair is not in run 1")
        diff, ok, count = runs_match({k: scores[k] for k in again}, again)
        match = {"max_abs_diff": diff, "match": ok, "pairs": count, "tol": 1e-4, "file": run2}
        scores.update(again)
    try:
        ids = rank_all(qs, f2["pools"], texts, scores)
    except KeyError as e:
        brief_wrong(mine, f"F2 pair with no gte score: {e}")
    entry = {e["id"]: e for p in PARTS for lst in f2["scores"][p]["ranked"].values() for e in lst}
    ranked = {q: [entry[i] for i in v] for q, v in ids.items()}
    scored = arms.scored(S, ranked, alternates())
    fx = [json.load(open(f)) for f in facts]
    out = {"arm": "gte-F2", "run": n, "settings": st, "caches": {p: R.sha256_file(p) for p in (GTE_CACHE, mine) + ((run2,) if run2 else ())},
           "run2_match": match, "pairs_scored_now": sum(f["scored_now"] for f in fx), "facts": fx,
           "network_calls": sum(f["network_calls"] for f in fx) + len(R.NETWORK_CALLS), "pools": f2["pools"], "scores": scored}
    arms.save(os.path.join(run_dir, f"run-{n}", "gte-F2.json"), out)
    print(json.dumps({"run": n, "network_calls": out["network_calls"], "run2_match": match,
                      "dev": (scored["dev"]["strict5"], scored["dev"]["alt5"], scored["dev"]["near10"], scored["dev"]["unit5"])}))  # held-out and GitHub stay unread until the dev verdict is written


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("gates", "prep", "eval"))
    ap.add_argument("--n", type=int, choices=(1, 2))
    ap.add_argument("--run-dir")
    ap.add_argument("--mine")
    ap.add_argument("--run2")
    ap.add_argument("--facts", default="")
    a = ap.parse_args()
    if a.what == "gates":
        sys.exit(gates())
    elif a.what == "prep":
        prep()
    else:
        evaluate(a.n, a.run_dir, a.mine, a.run2, [f for f in a.facts.split(",") if f])
