"""locale-tie driver. Usage (always `P4/.venv-app/bin/python -I -B lt_run.py <cmd> ...`):
  gate                 6d re-sort of saved pools from cached scores == saved 6d top 10 (160/160), + pool rebuild check
  plan <label>         write need-<label>.jsonl: (qid, text) pairs the arms need that no cache holds
  score <need> <cache> heavy: score the pairs with the 6d reranker (run under systemd-run, MemoryMax, no swap)
"""
import functools
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_world as W  # noqa: E402
import lt_core as C  # noqa: E402
from lt_cache import ScoreStore, sha  # noqa: E402
from lt_world import R  # noqa: E402

LANE = W.LANE
CAP_GB = 8                      # LANE CAP
FP_SETTINGS = None


def settings(threads=8, batch=4, pool="off"):
    import importlib.metadata as md
    folder, rev, onnx_sha = R.RERANK_MODELS["6d"]
    return {"model_onnx_sha256": onnx_sha, "model": folder, "revision": rev, "batch": batch, "mem_pool": pool,
            "threads": threads, "fastembed": md.version("fastembed"), "onnxruntime": md.version("onnxruntime"),
            "max_length": 1024}


def fingerprint(st):
    import hashlib
    return hashlib.sha256(json.dumps(st, sort_keys=True).encode()).hexdigest()


def new_cache_path(st):
    return os.path.join(LANE, f"scores-lt-{fingerprint(st)[:12]}.jsonl")


def store(st=None, old=W.OLD_CACHE):
    st = st or settings()
    return ScoreStore(old, new_cache_path(st), fingerprint(st), st)


def pool_entries(w, qid, kind, lg, sb):
    ids = w.pool(qid, kind, lg)
    return [w.entry(i, {e["id"]: e for e in sb[qid]}) for i in ids]


def base_order(w, qid, st_, lg, sb):
    """6d order of the 6-base pool: [(entry, score)] best first."""
    es = pool_entries(w, qid, "std", lg, sb)
    sc = [st_.get(qid, w.text(e["id"])) for e in es]
    ids, scs = C.resort([e["id"] for e in es], sc)
    by = {e["id"]: e for e in es}
    return [by[i] for i in ids], scs


def cmd_gate():
    w = W.World()
    lg, sb, s6 = W.legs(1), W.saved_base(1), W.saved_6d(1)
    st_ = store()
    out = {"torn_old": st_.torn}
    bad_pool = [q for q in w.Q if w.pool(q, "std", lg) != [e["id"] for e in sb[q]]]
    out["pool_rebuild_mismatch"] = len(bad_pool)
    bad = {}
    hits = {p: 0 for p in W.PARTS}
    for p in ("dev", "heldout"):
        bad[p] = []
        for q in w.S[p]:
            order, _ = base_order(w, q["id"], st_, lg, sb)
            if [e["id"] for e in order[:10]] != [e["id"] for e in s6[q["id"]][:10]]:
                bad[p].append(q["id"])
            hits[p] += C.strict_hits([q], {q["id"]: order})[q["id"]]
    out["resort_vs_saved_6d_mismatch"] = {p: len(v) for p, v in bad.items()}
    out["resorted_matches"] = 160 - sum(len(v) for v in bad.values())
    out["strict_hit5"] = {p: hits[p] for p in ("dev", "heldout")}
    print(json.dumps(out))
    ok = not bad_pool and out["resorted_matches"] == 160 and hits["dev"] == 99 and hits["heldout"] == 23
    print("GATE", "PASS" if ok else "BRIEF-WRONG")
    return 0 if ok else 1


def cmd_plan(label, kinds):
    w = W.World()
    lg, sb = W.legs(1), W.saved_base(1)
    st_ = store()
    n, seen = 0, set()
    path = os.path.join(LANE, f"need-{label}.jsonl")
    with open(path, "w") as fh:
        for qid, q in w.Q.items():
            for kind in kinds:
                for cid in w.pool(qid, kind, lg):
                    t = w.text(cid)
                    if (qid, sha(t)) in seen or st_.has(qid, t):
                        continue
                    seen.add((qid, sha(t)))
                    fh.write(json.dumps({"q": qid, "question": q["question"], "text": t}) + "\n")
                    n += 1
        fh.flush()
        os.fsync(fh.fileno())
    print(f"plan {label}: {n} pairs missing for kinds {kinds} -> {path}")
    return 0


# ---------------------------------------------------------------- heavy scorer (Run safety 1-3, Memory)
def avail_mb():
    return int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) // 1024


def mem_gate(log):
    need = (CAP_GB + 4) * 1024
    for i in range(31):
        mb = avail_mb()
        if mb >= need:
            return True
        print(f"WAITING-MEM avail_mb={mb} ts={int(time.time())}", file=log, flush=True)
        if i < 30:
            time.sleep(60)
    return False


def cmd_score(need_path, cache_path, threads=8, batch=4, limit=None):
    R.no_network()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["OMP_NUM_THREADS"] = str(threads)
    st = settings(threads, batch)
    pid = os.getpid()
    start = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[22 - 3]
    log = sys.stderr
    logpath = os.environ.get("LT_LOG")
    if logpath:
        with open(logpath + ".pid", "w") as fh:
            fh.write(f"{pid} {start}\n")
    print(f"PROGRESS phase=load ts={int(time.time())}", file=log, flush=True)
    if not mem_gate(log):
        print("BLOCKED memory", file=log, flush=True)
        return 3
    store_ = ScoreStore(None if ("trial" in os.path.basename(cache_path) or "rescore" in os.path.basename(cache_path)) else W.OLD_CACHE, cache_path, fingerprint(st), st)
    todo = []
    with open(need_path) as fh:           # streamed
        for line in fh:
            r = json.loads(line)
            todo.append(r)
    byq = {}
    for r in todo:
        if not store_.has(r["q"], r["text"]):
            byq.setdefault(r["q"], {"question": r["question"], "texts": []})["texts"].append(r["text"])
    total = sum(len(v["texts"]) for v in byq.values())
    folder, rev, onnx_sha = R.RERANK_MODELS["6d"]
    if R.sha256_file(os.path.join(R.MODEL_DIR, folder, "snapshots", rev, "onnx", "model.onnx")) != onnx_sha:
        raise R.GateFail("reranker model file of 6d is not the pinned one")
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    from rerank import CrossEncoderScorer
    enc = functools.partial(TextCrossEncoder, enable_cpu_mem_arena=False)
    scorer = CrossEncoderScorer("6d", R.MODEL_DIR, threads, batch_size=batch, encoder_cls=enc)
    if scorer.limit != st["max_length"]:
        raise R.GateFail(f"reranker input limit {scorer.limit} != {st['max_length']}")
    done, t0, last = 0, time.time(), 0
    for qid, v in byq.items():
        out = scorer(v["question"], v["texts"])
        for t, s in zip(v["texts"], out):
            store_.add(qid, t, s, label=os.path.basename(need_path))
        done += len(v["texts"])
        if limit and done >= limit:
            pass
        if time.time() - last >= 20 or done == total:
            print(f"PROGRESS done={done} total={total} ts={int(time.time())}", file=log, flush=True)
            last = time.time()
    secs = time.time() - t0
    print(json.dumps({"pairs": done, "seconds": round(secs, 1), "network_calls": len(R.NETWORK_CALLS),
                      "settings": st, "peak_rss_kb": peak_rss()}), flush=True)
    return 0


def cmd_trial_need(src, dst, seed=20261121):
    """Space-sized trial input: a seeded 1% sample stratified by input length (10 length strata) + the 64 longest."""
    import random
    rows = [json.loads(l) for l in open(src)]
    rows.sort(key=lambda r: (len(r["text"]), r["q"]))
    longest = rows[-64:]
    rest = rows[:-64]
    rng = random.Random(seed)
    pick, n = [], len(rest)
    for d in range(10):
        stratum = rest[d * n // 10:(d + 1) * n // 10]
        pick += rng.sample(stratum, max(1, round(len(stratum) * 0.01 + 0.4)))
    out = pick + longest
    with open(dst, "w") as fh:
        for r in out:
            fh.write(json.dumps(r) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(f"trial need: {len(pick)} sampled (seed {seed}) + {len(longest)} longest = {len(out)} -> {dst}")
    return 0


def cmd_rescore_need(dst, seed=20261121, n=500):
    """Run 2: a seeded sample of 500 (question, pair) from every pair the arms use (6-base and L1 pools, 200 questions)."""
    import random
    w = W.World()
    lg = W.legs(2)
    pairs, seen = [], set()
    for qid, q in w.Q.items():
        for kind in ("std", "l1"):
            for cid in w.pool(qid, kind, lg):
                t = w.text(cid)
                if (qid, sha(t)) not in seen:
                    seen.add((qid, sha(t)))
                    pairs.append({"q": qid, "question": q["question"], "text": t})
    pick = random.Random(seed).sample(pairs, n)
    pick.sort(key=lambda r: (r["q"], sha(r["text"])))
    with open(dst, "w") as fh:
        for r in pick:
            fh.write(json.dumps(r) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(f"rescore need: {n} of {len(pairs)} pairs, seed {seed} -> {dst}")
    return 0


def cmd_rescore_diff(main_path, re_path):
    from lt_cache import read_scores
    st = settings()
    a, _ = read_scores(main_path, fingerprint(st))
    b, _ = read_scores(re_path, fingerprint(st))
    old, _ = read_scores(W.OLD_CACHE, fingerprint(st))
    ref = {**old, **a}
    diffs = [abs(ref[k] - v) for k, v in b.items()]
    out = {"pairs": len(b), "max_abs_diff": max(diffs), "all_present": all(k in ref for k in b), "threshold": 1e-4,
           "match": max(diffs) <= 1e-4}
    print(json.dumps(out))
    return 0 if out["match"] and out["all_present"] else 1


def peak_rss():
    for l in open("/proc/self/status"):
        if l.startswith("VmHWM"):
            return int(l.split()[1])
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "gate":
        sys.exit(cmd_gate())
    if cmd == "plan":
        sys.exit(cmd_plan(sys.argv[2], sys.argv[3].split(",")))
    if cmd == "rescore-need":
        sys.exit(cmd_rescore_need(sys.argv[2]))
    if cmd == "rescore-diff":
        sys.exit(cmd_rescore_diff(sys.argv[2], sys.argv[3]))
    if cmd == "trial-need":
        sys.exit(cmd_trial_need(sys.argv[2], sys.argv[3]))
    if cmd == "score":
        sys.exit(cmd_score(sys.argv[2], sys.argv[3], int(os.environ.get("LT_THREADS", "8")), int(os.environ.get("LT_BATCH", "4"))))
    raise SystemExit(f"unknown command {cmd}")
