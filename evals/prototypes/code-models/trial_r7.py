"""Round 7 run-safety checks for the 6d reranker (.venv-app; never scored, never a measured run).

Inputs are the 6d rerank pairs exactly as run_r6_rerank builds them (retrieval.py:1364-1367) from the
bge-gate base run 1 (200 questions x 50 pieces), the text BM25 reads, cut by the scorer to 1024.
Stages (each writes one write-once JSON under --out):
  batch    20 saved pairs (2 seeded questions x their first 10 pieces) at batch 4 / pool off vs the old
           batch 64 / pool on; pass when max abs diff <= 1e-4.
  threads  the 64 longest inputs at 2 and at 8 threads: max abs diff and order changes.
  sample   a seeded 1% of the pairs plus the 64 longest, at $EMBED_THREADS; seconds per stage,
           peak RSS, the full-run projection (+20%); PROGRESS lines per question for the drill.
"""
import json
import os
import random
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wrapper_r7 as W  # noqa: E402

SEED, LONGEST, SHARE = 20261120, 64, 0.01
BASE = os.path.join(W.SHARED, "data", "runs", "20261120-152608-p4-r7-bge-gate", "run-1", "6-base.json")


def peak_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def pairs(R):
    """[(question id, question, chunk id, text)] in the base run's order: 200 x 50."""
    baseline = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
    doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
    texts = {R.fixed_chunk_id(c["repo"], c): c["text"] for c in R.resolve_texts(doc, baseline)}
    base = R.load_json(BASE)
    qs = {x["id"]: x["question"] for f in (R.R5_QUERIES, R.R6_HELDOUT, W.GITHUB) for x in R.load_json(f)["queries"]}
    stack = {**base["dev"]["ranked"], **base["heldout"]["ranked"], **base["github"]["ranked"]}
    return [(q, qs[q], e["id"], texts[e["id"]]) for q, es in stack.items() for e in es]


def scorer(R, threads, old=False):
    import rerank
    cls = rerank.CrossEncoderScorer if old else W.scorer_cls(rerank.CrossEncoderScorer)
    return cls("6d", R.MODEL_DIR, threads)


def score(sc, chosen, report=False):
    """{(qid, chunk id): score}, one scorer call per question in first-seen order."""
    by_q = {}
    for p in chosen:
        by_q.setdefault((p[0], p[1]), []).append(p)
    out = {}
    for n, ((qid, question), ps) in enumerate(by_q.items(), 1):
        for p, s in zip(ps, sc(question, [p[3] for p in ps])):
            out[(qid, p[2])] = float(s)
        if report:
            W.progress(done=n, total=len(by_q))
    return out


def order(scores):
    """{qid: chunk ids best first} (ties keep input order, as rerank.py does)."""
    by_q = {}
    for (q, c), s in scores.items():
        by_q.setdefault(q, []).append((c, s))
    return {q: [c for c, _ in sorted(v, key=lambda t: -t[1])] for q, v in by_q.items()}


def longest(R, ps, sc):
    lengths = [len(sc.counter.encode(p[1], p[3]).ids) for p in ps]
    idx = sorted(range(len(ps)), key=lambda i: -lengths[i])[:LONGEST]
    return [ps[i] for i in sorted(idx)], [lengths[i] for i in idx]


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("batch", "threads", "sample"))
    ap.add_argument("--out", required=True, help="trial folder <ts>-p4-r7-trial-*")
    a = ap.parse_args(argv)
    R = W.load_retrieval()
    R.no_network()
    W.lane_start(os.environ.get("R7_LOG"))
    t0 = time.time()
    ps = pairs(R)
    th = W.threads()
    res = {"stage": a.stage, "seed": SEED, "pairs_total": len(ps), "settings": W.rerank_settings(R), "base": BASE}
    if a.stage == "batch":
        rng = random.Random(SEED)
        qids = rng.sample(sorted({p[0] for p in ps}), 2)
        chosen = [p for q in qids for p in [x for x in ps if x[0] == q][:10]]
        new = score(scorer(R, th), chosen)
        old = score(scorer(R, th, old=True), chosen)
        diff = max(abs(new[k] - old[k]) for k in new)
        res.update(questions=qids, n=len(chosen), max_abs_diff=diff, passed=diff <= 1e-4,
                   order_same=order(new) == order(old), batch_new=W.RERANK_BATCH, batch_old=64)
    elif a.stage == "threads":
        sc2 = scorer(R, 2)
        chosen, lengths = longest(R, ps, sc2)
        two = score(sc2, chosen)
        del sc2
        eight = score(scorer(R, 8), chosen)
        diff = max(abs(two[k] - eight[k]) for k in two)
        o2, o8 = order(two), order(eight)
        glob = lambda s: sorted(s, key=lambda k: -s[k])  # noqa: E731
        res.update(n=len(chosen), token_lengths={"min": min(lengths), "max": max(lengths)}, max_abs_diff=diff,
                   within_1e4=diff <= 1e-4, questions_order_changed=sum(o2[q] != o8[q] for q in o2),
                   global_order_same=glob(two) == glob(eight))
    else:
        t1 = time.time()
        sc = scorer(R, th)
        load_s = round(time.time() - t1, 1)
        rng = random.Random(SEED)
        sample = rng.sample(ps, round(SHARE * len(ps)))
        t1 = time.time()
        long_ps, lengths = longest(R, ps, sc)
        count_s = round(time.time() - t1, 1)
        rest = [p for p in long_ps if p not in sample]
        t1 = time.time()
        s1 = score(sc, sample, report=True)
        sample_s = round(time.time() - t1, 3)
        peak_sample = peak_mb()
        t1 = time.time()
        s2 = score(sc, rest)
        long_s = round(time.time() - t1, 3)
        scores = {**s1, **s2}
        per_pair = sample_s / len(sample)
        full_run_min = round(1.2 * (load_s + per_pair * len(ps)) / 60, 1)
        res.update(threads=th, n_sample=len(sample), n_longest_extra=len(rest),
                   longest_tokens={"min": min(lengths), "max": max(lengths)},
                   seconds={"data": round(t1 - t0, 1), "load": load_s, "count_longest": count_s,
                            "sample": sample_s, "longest": long_s, "per_pair_sample": round(per_pair, 4),
                            "per_pair_longest": round(long_s / max(len(rest), 1), 4)},
                   peak_rss_mb={"after_sample": peak_sample, "after_longest": peak_mb()},
                   projection_minutes={"per_6d_run": full_run_min, "four_6d_runs": round(4 * full_run_min, 1),
                                       "margin": 0.2, "pairs_per_run": len(ps)},
                   ranks=order(scores), scores={f"{q}|{c}": s for (q, c), s in scores.items()})
    res.update(network_calls=len(R.NETWORK_CALLS), wall_seconds=round(time.time() - t0, 1), peak_rss_mb_total=peak_mb())
    os.makedirs(os.path.join(a.out, "run-1"), exist_ok=True)
    W.write_safe(os.path.join(a.out, "run-1", f"{a.stage}.json"), json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k not in ("ranks", "scores", "settings")}))


if __name__ == "__main__":
    main()
