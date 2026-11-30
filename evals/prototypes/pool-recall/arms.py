"""P1 pool lab arms (.venv-app): gate, step-0 recall table, vector legs from stores, F1 grid, reranks.
Saved data read only; every run file is write-once (wrapper_r7.write_safe, os.link)."""
import argparse
import json
import os
import random
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "code-models")]
import pool  # noqa: E402
import shards  # noqa: E402
from wrapper_r7 import GITHUB, GITHUB_SHA256, check_github, lane_start, progress, side_scores, write_safe  # noqa: E402

R = pool.R
RUNS = os.path.join(R.DATA, "runs")
GATE_RUN = os.path.join(RUNS, "20261120-152608-p4-r7-bge-gate", "run-{n}")  # legs.json, 6-base.json, 6d.json (GitHub)
D6_RUN = os.path.join(RUNS, "20261120-103916-p4-r6-6d-3", "run-{n}", "6d.json")
BASE_RUN = os.path.join(RUNS, "20261119-181439-p4-r6-base", "run-{n}", "6-base.json")
REPLAY = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch"
OLD_CACHE = os.path.join(REPLAY, "scores-70ee21e7ff95.jsonl")
CACHE = os.environ.get("POOL_CACHE", os.path.join(HERE, "cache", "scores-70ee21e7ff95.jsonl"))  # trials: their own file
P1 = ["R4-python-14", "R4-javascript-03", "R4-javascript-16", "R4-typescript-09", "R5-tsx-01", "R5-tsx-03", "R5-tsx-09"]
CELLS = [(k, d, p) for k in (60, 20) for d in (50, 100) for p in (False, True)]
SEED, RESCORE = 20261121, 500
PARTS = ("dev", "heldout", "github")


def rr_settings():
    """The replay cache's header settings (replay-scratch/cache.py:32-39): the 6d reranker as scored."""
    import importlib.metadata as md
    folder, rev, onnx_sha = R.RERANK_MODELS["6d"]
    return {"model_onnx_sha256": onnx_sha, "model": folder, "revision": rev, "batch": 4, "mem_pool": "off",
            "threads": int(os.environ.get("RR_THREADS", "8")), "fastembed": md.version("fastembed"),
            "onnxruntime": md.version("onnxruntime"), "max_length": 1024}


def query_sets():
    check_github(R, GITHUB, GITHUB_SHA256)
    return {"dev": R.load_json(R.R5_QUERIES)["queries"], "heldout": R.load_json(R.R6_HELDOUT)["queries"],
            "github": R.load_json(GITHUB)["queries"]}


class Corpus:
    """Chunks as run_r6 indexes them: one fixed-ID index per repo, read_end_line from bge's 512 view."""

    def __init__(self):
        baseline = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
        doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
        offsets, self.index, self.by_id, memo = R.pinned_offsets(), {}, {}, {}
        for repo in sorted({c["repo"] for c in doc["chunks"]}):
            rows = []
            for c in (c for c in R.resolve_texts(doc, baseline) if c["repo"] == repo):
                key = (c["file"], c["name"], c["text"])
                if key not in memo:
                    memo[key] = (R.read_end_line(c, offsets) - c["start_line"], len(offsets(c["text"])))
                rows.append(dict(c, read_end_line=c["start_line"] + memo[key][0], tokens=memo[key][1]))
            self.index[repo] = R.fixed_index("hybrid", repo, rows, None).chunks
            self.by_id.update({c["id"]: c for c in self.index[repo]})
        self.mats = {}

    def entry(self, i):
        return R.compact(self.by_id[i], self.by_id[i]["tokens"])

    def vector_leg(self, key, repo, passage_vec, qvec, depth=200):
        """Top `depth` ids of one repo by cosine, ties in index order (RepoIndex.search)."""
        import numpy as np
        if (key, repo) not in self.mats:
            m = np.array(passage_vec([c["text"] for c in self.index[repo]]), dtype=np.float64)
            self.mats[(key, repo)] = m / np.linalg.norm(m, axis=1, keepdims=True)
        q = np.asarray(qvec, dtype=np.float64)
        order = np.argsort(-(self.mats[(key, repo)] @ (q / np.linalg.norm(q))), kind="stable")[:depth]
        return [self.index[repo][i]["id"] for i in order]


def store_vecs(out, rev, role, prefix):
    return lambda texts: shards.read_all(out, rev, role, prefix, texts)


def make_legs(corpus, qs, stores, saved):
    """{qid: {"vector", "bm25", ["cre"]}}: BM25 from the saved legs; vector legs from the given stores."""
    out = {}
    for q in qs:
        legs = {"bm25": [i for i, _ in saved[q["id"]]["bm25"]]}
        for name, (key, pv, qv) in stores.items():
            legs[name] = corpus.vector_leg(key, q["repo"], pv, qv([q["question"]])[0])
        out[q["id"]] = legs
    return out


def saved_legs(n):
    return R.load_json(os.path.join(GATE_RUN.format(n=n), "legs.json"))


def scorer():
    import functools
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    from rerank import CrossEncoderScorer
    folder, rev, sha = R.RERANK_MODELS["6d"]
    if R.sha256_file(os.path.join(R.MODEL_DIR, folder, "snapshots", rev, "onnx", "model.onnx")) != sha:
        raise R.GateFail("reranker model file of 6d is not the pinned one")
    s = CrossEncoderScorer("6d", R.MODEL_DIR, int(os.environ.get("RR_THREADS", "8")), batch_size=4,
                           encoder_cls=functools.partial(TextCrossEncoder, enable_cpu_mem_arena=False))
    if s.limit != 1024:
        raise R.GateFail(f"reranker input limit {s.limit} != 1024")
    return s


class Lazy:
    """The reranker loads only when a pair is missing from every cache."""

    def __init__(self):
        self.s, self.pairs = None, 0

    def __call__(self, question, texts):
        self.s = self.s or scorer()
        self.pairs += len(texts)
        return self.s(question, texts)


def rerank_all(qs, pools, corpus, cache, label, override=None, lazy=None):
    lazy, out, texts = lazy or Lazy(), {}, {i: c["text"] for i, c in corpus.by_id.items()}
    for n, q in enumerate(qs, start=1):
        out[q["id"]] = pool.rerank_pool(q, [corpus.entry(i) for i in pools[q["id"]]], texts, cache, lazy, label, override)
        progress(done=n, total=len(qs))
    return out, lazy.pairs


def scored(S, ranked, alts):
    out = {}
    for p, qs in S.items():
        part = {q["id"]: ranked[q["id"]] for q in qs}
        sc = R.r6_scores(qs, part)
        side = side_scores(qs, part, alts)
        out[p] = {"span_ranks": sc["span_ranks"], "unit_ranks": sc["unit_ranks"], "span": sc["span"],
                  "recall": sc["recall"], "strict5": side["strict5"], "alt5": side["alt5"], "near10": side["near10"],
                  "unit5": sum(R.in_top5(r) for r in sc["unit_ranks"].values()), "ranked": part}
    return out


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_safe(path, json.dumps(obj, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("gate", "legs", "rerank"))
    ap.add_argument("--n", type=int, choices=(1, 2), required=True)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--arm", choices=("6d", "F1", "F2"))
    ap.add_argument("--cell", help="F1: K,depth,prefix(0|1)")
    ap.add_argument("--legs-dir", help="rerank: the folder whose run-<n>/legs.json the arm fuses")
    ap.add_argument("--stores", default="", help="legs: name=dir:rev:role:prefix-file,... (query store dirs)")
    ap.add_argument("--log")
    a = ap.parse_args(argv)
    R.no_network()
    lane_start(a.log)
    t0, S = time.time(), query_sets()
    qs = [q for p in PARTS for q in S[p]]
    alts = {k: [tuple(x) for x in v] for k, v in R.load_json(os.path.join(REPLAY, "alternates.json"))["alternates"].items()}
    corpus = Corpus()
    res = {"what": a.what, "run": a.n, "settings": rr_settings()}
    if a.what == "gate":  # 6d order from the old cache; K=60, 50/leg replay of the saved legs; GitHub 6d re-sorted
        base, d6, gate6, gate6d = (R.load_json(BASE_RUN.format(n=a.n)), R.load_json(D6_RUN.format(n=a.n)),
                                   R.load_json(os.path.join(GATE_RUN.format(n=a.n), "6-base.json")),
                                   R.load_json(os.path.join(GATE_RUN.format(n=a.n), "6d.json")))
        legs = saved_legs(a.n)
        fused = {q["id"]: pool.fuse([[i for i, _ in legs[q["id"]][k]] for k in ("vector", "bm25")], 60, 50) for q in qs}
        res["legs_replay_equal"] = sum(fused[q["id"]] == [e["id"] for e in gate6[p]["ranked"][q["id"]]]
                                       for p in PARTS for q in S[p])
        cache = pool.ScoreCache(CACHE, rr_settings(), readonly=[OLD_CACHE])
        pools = {q["id"]: [e["id"] for e in (base if p != "github" else gate6)[p]["ranked"][q["id"]]] for p in PARTS for q in S[p]}
        ranked, res["new_pairs"] = rerank_all(qs, pools, corpus, cache, "gate")
        want = {**{q["id"]: d6[p]["ranked"][q["id"]] for p in ("dev", "heldout") for q in S[p]},
                **{q["id"]: gate6d["github"]["ranked"][q["id"]] for q in S["github"]}}
        res["order_equal"] = {p: sum([e["id"] for e in ranked[q["id"]]] == [e["id"] for e in want[q["id"]]] for q in S[p])
                              for p in PARTS}
        res["scores"] = scored(S, ranked, alts)
    elif a.what == "legs":  # vector legs (top 200) from stores; BM25 from the saved legs
        stores = {}
        for spec in a.stores.split(","):
            name, rest = spec.split("=")
            pdir, qdir, rev, prefix = rest.split(":")
            prefix = {"none": "", "bge": "Represent this sentence for searching relevant passages: ",
                      "cre": "Represent this query for searching relevant code: "}[prefix]
            rev = {"bge": R.MODEL_REV, "cre": "3c4b60807d71f79b43f3c4363786d9493691f8b1"}.get(rev, rev)
            stores[name] = (pdir, store_vecs(pdir, rev, "passage", ""), store_vecs(qdir, rev, "query", prefix))
        saved = saved_legs(a.n)
        res["legs"] = make_legs(corpus, qs, stores, saved)
        if "vector" in stores:  # FALLBACK gate: re-embedded no-prefix top 200 == the saved vector leg
            res["vector_equal_saved"] = sum(res["legs"][q["id"]]["vector"] == [i for i, _ in saved[q["id"]]["vector"]] for q in qs)
        res["stores"] = a.stores
    else:  # rerank one arm's fused 50
        legs = R.load_json(os.path.join(a.legs_dir, f"run-{a.n}", "legs.json"))["legs"]
        if a.arm == "F1":
            k, d, p = (int(x) for x in a.cell.split(","))
            vec = "vector_on" if p else "vector"
            pools = {q["id"]: pool.fuse([legs[q["id"]][vec], legs[q["id"]]["bm25"]], k, d) for q in qs}
            res["cell"] = [k, d, bool(p)]
        else:
            pools = {q["id"]: pool.fuse([legs[q["id"]]["vector"], legs[q["id"]]["bm25"], legs[q["id"]]["cre"]], 60, 50)
                     for q in qs}
        cache, override = pool.ScoreCache(CACHE, rr_settings(), readonly=[OLD_CACHE]), None
        if a.n == 2:  # re-score a seeded sample of this arm's pairs afresh; run 2 ranks use those scores
            text = {i: c["text"] for i, c in corpus.by_id.items()}
            pairs = sorted({(q["id"], i) for q in qs for i in pools[q["id"]]})
            pick, fresh, qby = random.Random(SEED).sample(pairs, RESCORE), Lazy(), {q["id"]: q for q in qs}
            rows = {}
            for qid, i in pick:
                rows.setdefault(qid, []).append(text[i])
            override = {}
            for qid, ts in rows.items():
                for t, s in zip(ts, fresh(qby[qid]["question"], ts)):
                    override[(qid, pool.sha(t))] = float(s)
            run1 = {f"{k[0]}:{k[1]}": cache.s[k] for k in override if k in cache.s}
            res["rescore"] = dict(pool.run_match(run1, {f"{k[0]}:{k[1]}": v for k, v in override.items() if k in cache.s}, tol=1e-4),
                                  seed=SEED, sample=RESCORE, not_in_run1=sum(k not in cache.s for k in override))
        ranked, res["new_pairs"] = rerank_all(qs, pools, corpus, cache, a.arm, override)
        res["pools"] = pools
        res["scores"] = scored(S, ranked, alts)
    res.update(network_calls=len(R.NETWORK_CALLS), seconds=round(time.time() - t0, 1),
               peak_rss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
               threads={k: os.environ.get(k) for k in ("EMBED_THREADS", "OMP_NUM_THREADS", "RR_THREADS")})
    if R.NETWORK_CALLS:
        raise R.GateFail(f"network calls in a measured run: {R.NETWORK_CALLS}")
    name = {"gate": "gate", "legs": "legs", "rerank": a.arm}[a.what]
    save(os.path.join(a.run_dir, f"run-{a.n}", f"{name}.json") if a.what != "legs" else os.path.join(a.run_dir, f"run-{a.n}", "legs.json"), res)
    print(json.dumps({k: res.get(k) for k in ("what", "run", "legs_replay_equal", "vector_equal_saved", "order_equal", "new_pairs", "rescore",
                                              "network_calls", "seconds", "peak_rss_mb")}), flush=True)


if __name__ == "__main__":
    main()
