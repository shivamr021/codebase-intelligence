"""Reranker trial (.venv-app): the 6d scorer on pool.trial_sample of the F2 run-1 pairs (1% by input length
+ the 64 longest), no cache. Timing only; never scored. Usage: rr_trial.py <F2-dir> <out.json> [--log L]"""
import json
import os
import resource
import sys
import time

import arms
from wrapper_r7 import lane_start, progress, write_safe

R, pool = arms.R, arms.pool


def main(f2, out, log=None):
    R.no_network()
    lane_start(log)
    S, corpus = arms.query_sets(), arms.Corpus()
    qby = {q["id"]: q for p in arms.PARTS for q in S[p]}
    pools = R.load_json(os.path.join(f2, "run-1", "F2.json"))["pools"]
    pairs = sorted((qid, i) for qid, ids in pools.items() for i in ids)
    s, t0 = arms.scorer(), time.time()
    lengths = [len(corpus.by_id[i]["text"]) + len(qby[q]["question"]) for q, i in pairs]
    pick = [pairs[k] for k in pool.trial_sample(lengths, arms.SEED)]
    t1 = time.time()
    for n, (q, i) in enumerate(pick, start=1):
        s(qby[q]["question"], [corpus.by_id[i]["text"]])
        if n % 20 == 0:
            progress(done=n, total=len(pick))
    took = time.time() - t1
    res = {"pairs_total": len(pairs), "trial_pairs": len(pick), "seconds": round(took, 1), "load_seconds": round(t1 - t0, 1),
           "seconds_per_pair": round(took / len(pick), 4), "threads": os.environ.get("RR_THREADS"),
           "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), "network_calls": len(R.NETWORK_CALLS)}
    write_safe(out, json.dumps(res, indent=1))
    print(json.dumps(res), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else None)
