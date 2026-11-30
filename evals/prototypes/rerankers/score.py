"""Heavy step (lane .venv, offline): score (query, chunk) pairs into the arm's JSONL cache.
  score.py score   --arm gte-6d|qwen-6d --cache-dir DIR --threads N --batch B [--select FILE] [--run 2] [--label L]
  score.py lengths --arm ...                -> data/lengths-<arm>.json (token counts, cuts at 1024/2048/8192)
Writes <log>.pid at start (R7_LOG), PROGRESS lines (each question + a 30 s heartbeat), TIME lines per
question, `PEAK rss_mb=` and `NETWORK calls=` at the end; <cache>.facts.json beside the cache."""
import argparse
import hashlib
import json
import os
import resource
import socket
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scorecache import ScoreCache, fingerprint, todo  # noqa: E402

PINS = json.load(open(os.path.join(HERE, "logs", "download.json")))
MODEL = {"gte-6d": "Alibaba-NLP/gte-reranker-modernbert-base", "qwen-6d": "Qwen/Qwen3-Reranker-0.6B"}
CALLS = []


def no_network():
    real = socket.socket.connect

    def guard(self, addr):
        if self.family in (socket.AF_INET, socket.AF_INET6):
            CALLS.append(str(addr))
            raise OSError(f"network call blocked: {addr}")
        return real(self, addr)
    socket.socket.connect = guard


def settings(arm, threads, batch, run=1):
    from importlib.metadata import version
    import scoring
    pin = PINS[MODEL[arm]]
    st = {"arm": arm, "model": MODEL[arm], "revision": pin["revision"], "weight_sha256": pin["weights"]["model.safetensors"],
          "batch": batch, "threads": threads, "dtype": "float32", "device": "cpu", "max_length": scoring.MAX_LENGTH,
          "runtime": {k: version(k) for k in ("torch", "transformers", "tokenizers")},
          "instruction": scoring.QWEN_INSTRUCTION if arm == "qwen-6d" else None,
          "score": "P(yes) over [no, yes] at the last position" if arm == "qwen-6d" else "raw logit",
          "onnx_mem_pool": "n/a (torch, not ONNX)"}
    return dict(st, run=run) if run != 1 else st


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


PAIRS = os.path.join(HERE, "data", "pairs.jsonl")


def read_pairs(select=None):
    keep = None
    if select:
        with open(select) as fh:
            keep = {tuple(json.loads(line)) for line in fh}
    with open(PAIRS) as fh:  # streamed, line by line
        for line in fh:
            p = json.loads(line)
            if keep is None or (p["q"], p["id"]) in keep:
                yield p


LAST = {"phase": "load"}


def progress(**kw):
    LAST.clear()
    LAST.update(kw)
    print("PROGRESS " + " ".join(f"{k}={v}" for k, v in kw.items()) + f" ts={int(time.time())}", flush=True)


def lane_start():
    log = os.environ.get("R7_LOG")
    if log:
        with open(f"/proc/{os.getpid()}/stat") as fh:
            start = fh.read().rsplit(")", 1)[1].split()[19]
        tmp = f"{log}.pid.tmp"
        with open(tmp, "w") as fh:
            fh.write(f"{os.getpid()} {start}\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, log + ".pid")

    def beat():
        while True:
            time.sleep(30)
            progress(**dict(LAST))
    progress(phase="load")
    threading.Thread(target=beat, daemon=True).start()


def load_scorer(arm, threads, batch):
    import scoring
    pin = PINS[MODEL[arm]]
    got = sha_file(os.path.join(pin["path"], "model.safetensors"))
    if got != pin["weights"]["model.safetensors"]:
        raise SystemExit(f"weight sha256 {got} != pinned {pin['weights']['model.safetensors']}")
    return scoring.load(arm, pin["path"], threads, batch)


def cmd_score(a):
    st = settings(a.arm, a.threads, a.batch, a.run)
    os.makedirs(a.cache_dir, exist_ok=True)
    name = f"scores-{a.arm}{'-' + a.label if a.label else ''}-{fingerprint(st)[:12]}.jsonl"
    cache = ScoreCache(os.path.join(a.cache_dir, name), st)
    pairs = list(read_pairs(a.select))
    left = todo(pairs, cache)
    print(f"cache {cache.path}: {len(cache.scores)} cached, {len(left)} to score of {len(pairs)}", flush=True)
    t0 = time.time()
    scorer = load_scorer(a.arm, a.threads, a.batch)
    load_s = time.time() - t0
    by_q = {}
    for p in left:
        by_q.setdefault(p["q"], []).append(p)
    done, t1 = 0, time.time()
    for q, ps in by_q.items():
        t = time.time()
        scores = scorer(ps[0]["query"], [p["text"] for p in ps])
        for p, s in zip(ps, scores):
            cache.add(p["q"], p["id"], p["h"], s)
        done += len(ps)
        print(f"TIME q={q} pairs={len(ps)} s={time.time() - t:.3f}", flush=True)
        progress(done=done, total=len(left))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    facts = {"settings": st, "pairs": len(pairs), "scored_now": len(left), "load_s": round(load_s, 2),
             "score_s": round(time.time() - t1, 2), "peak_rss_mb": peak, "network_calls": len(CALLS),
             "network": CALLS, "select": a.select}
    tmp = cache.path + ".facts.json.tmp"
    with open(tmp, "w") as fh:
        json.dump(facts, fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, cache.path + f".facts-{int(t1)}.json")
    print(f"PEAK rss_mb={peak}\nNETWORK calls={len(CALLS)}\nDONE scored={len(left)} s={facts['score_s']}", flush=True)


def cmd_lengths(a):
    from transformers import AutoTokenizer
    import scoring
    pin = PINS[MODEL[a.arm]]
    tok = AutoTokenizer.from_pretrained(pin["path"], local_files_only=True)
    s = (scoring.GteScorer(tok, None, 1) if a.arm == "gte-6d" else scoring.QwenScorer(tok, None, 1))
    lens = {f"{p['q']} {p['id']}": s.length(p["query"], p["text"]) for p in read_pairs()}
    v = sorted(lens.values())
    out = {"arm": a.arm, "n": len(v), "max": v[-1], "median": v[len(v) // 2],
           "over": {c: sum(n > c for n in v) for c in (1024, 2048, 8192)}, "lengths": lens}
    with open(os.path.join(HERE, "data", f"lengths-{a.arm}.json"), "w") as fh:
        json.dump(out, fh)
    print(json.dumps({k: out[k] for k in ("arm", "n", "max", "median", "over")}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("score", "lengths"))
    ap.add_argument("--arm", required=True, choices=tuple(MODEL))
    ap.add_argument("--cache-dir", default=os.path.join(HERE, "data"))
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--select")
    ap.add_argument("--run", type=int, default=1)
    ap.add_argument("--label", default="")
    ap.add_argument("--pairs", help="another pairs file (G-B secondary needs)")
    a = ap.parse_args()
    if a.pairs:
        PAIRS = a.pairs
    no_network()
    if a.what == "lengths":
        cmd_lengths(a)
    else:
        lane_start()
        cmd_score(a)
