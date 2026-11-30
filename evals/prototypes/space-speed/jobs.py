"""Lane qf-p4-lab2-speed heavy steps. Model imports are lazy, so one file serves three venvs:
jina (fastembed path) in P4/.venv-app, gte torch in P4/rerankers/.venv (round-1 path, used as is), gte ONNX in .venv.
  jobs.py lengths-jina                      -> data/lengths-jina.json (pair tokens before the 1024 cut)
  jobs.py samples                           -> data/sample-{timing-jina,timing-gte,dev500,gate50}.json
  jobs.py score --model M --variant V --threads N --select S --out O [--timed --layout L]
Variant = '+'-joined parts: V0 | V1 (sorted batches) | V2 (ONNX int8) | V3 (bf16) | V4-<cap>; also X-fp32onnx
(gte export check). Untimed -> score cache O (JSONL, settings header, resumable). Timed -> manifest O (write once)
after the lock check, the busy check and one warm-up pair; seconds cover only the sample's scoring."""
import argparse
import functools
import json
import os
import resource
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import marks  # noqa: E402
import variants  # noqa: E402

PAIRS = os.path.join(P4, "rerankers", "data", "pairs.jsonl")
LOCK = os.path.join(P4, ".lab-timing.lock")
GTE_PIN = json.load(open(os.path.join(P4, "rerankers", "logs", "download.json")))["Alibaba-NLP/gte-reranker-modernbert-base"]
PINS = os.path.join(HERE, "data", "pins.json")
SEED = 20261121


def read_pairs(keys=None):
    with open(PAIRS) as fh:  # streamed
        for line in fh:
            p = json.loads(line)
            if keys is None or (p["q"], p["id"]) in keys:
                yield p


def versions(*names):
    from importlib.metadata import version
    return {k: version(k) for k in names}


def build(model, variant, threads):
    """(scorer, settings) for one model and variant; settings go into every cache and manifest."""
    parts = set(variant.split("+"))
    cap = next((int(p.split("-")[1]) for p in parts if p.startswith("V4-")), None)
    pins = json.load(open(PINS))
    st = {"lane": "qf-p4-lab2-speed", "model_key": model, "variant": variant, "threads": threads, "batch": 4,
          "sorted_batches": "V1" in parts}
    if model == "jina":
        os.environ["OMP_NUM_THREADS"] = str(threads)
        sys.path.insert(0, os.path.join(P4, "shared"))
        import retrieval as R
        from fastembed.rerank.cross_encoder import TextCrossEncoder
        from rerank import CrossEncoderScorer
        kw = {"enable_cpu_mem_arena": False}
        onnx = pins["jina_fp32_onnx"]
        if "V2" in parts:
            kw["specific_model_path"] = os.path.join(HERE, "models", "jina-int8")
            onnx = pins["jina_int8_onnx"]
            got = variants_sha(os.path.join(kw["specific_model_path"], "onnx", "model.onnx"))
            if got != onnx:
                raise SystemExit(f"jina int8 sha256 {got} != pinned {onnx}")
        sc = CrossEncoderScorer("6d", R.MODEL_DIR, threads, encoder_cls=functools.partial(TextCrossEncoder, **kw), batch_size=4)
        if sc.limit != 1024:
            raise SystemExit(f"jina input limit {sc.limit} != 1024")
        if cap:  # same mechanism as shared/rerank.py LIMITS: the model's tokenizer and the fit both stop at cap
            tok = sc.encoder.model.tokenizer
            old = tok.truncation
            tok.enable_truncation(max_length=cap, strategy=old["strategy"], direction=old["direction"])
            sc.limit = cap
        st.update(model="jinaai/jina-reranker-v2-base-multilingual", revision="9cfeff2df7d40d1b78e75e5e9cebec92a99813c9",
                  onnx_sha256=onnx, mem_pool="off", max_length=sc.limit, dtype="int8 dynamic" if "V2" in parts else "float32",
                  runtime=versions("fastembed", "onnxruntime", "tokenizers"))
        length = lambda q, t: len(sc.counter.encode(q, t).ids)  # noqa: E731
    else:
        from transformers import AutoTokenizer
        path = GTE_PIN["path"]
        st.update(model="Alibaba-NLP/gte-reranker-modernbert-base", revision=GTE_PIN["revision"], max_length=cap or 8192)
        if "V2" in parts or "X-fp32onnx" in parts:
            import onnxruntime as ort
            name = "gte-int8" if "V2" in parts else "gte-onnx-fp32"
            f = os.path.join(HERE, "models", name, "model.onnx")
            want = pins["gte_int8_onnx" if "V2" in parts else "gte_fp32_onnx"]
            if variants_sha(f) != want:
                raise SystemExit(f"{f} sha256 != pinned {want}")
            so = ort.SessionOptions()
            so.intra_op_num_threads, so.inter_op_num_threads, so.enable_cpu_mem_arena = threads, 1, False
            tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
            sc = variants.OnnxPairScorer(ort.InferenceSession(f, so, providers=["CPUExecutionProvider"]), tok, 4, cap or 8192)
            st.update(onnx_sha256=want, mem_pool="off", dtype="int8 dynamic" if "V2" in parts else "float32 (onnx)",
                      runtime=versions("onnxruntime", "transformers", "tokenizers"))
        else:
            import torch
            sys.path.insert(0, variants.RERANKERS)
            import scoring
            if variants_sha(os.path.join(path, "model.safetensors")) != GTE_PIN["weights"]["model.safetensors"]:
                raise SystemExit("gte weight sha256 != pinned")
            base = scoring.load("gte-6d", path, threads, 4)  # round-1 path: fp32, torch threads, local files
            tok = base.tok
            dtype = "bfloat16" if "V3" in parts else "float32"
            sc = base if (dtype == "float32" and not cap) else variants.torch_gte(base.tok, base.model, 4, cap or 8192, dtype)
            st.update(weight_sha256=GTE_PIN["weights"]["model.safetensors"], dtype=dtype, mem_pool="n/a (torch)",
                      runtime=versions("torch", "transformers", "tokenizers"),
                      onednn_max_cpu_isa=os.environ.get("ONEDNN_MAX_CPU_ISA", "default"))
            assert torch.get_num_threads() == threads
        length = lambda q, t: len(tok(q, t)["input_ids"])  # noqa: E731
    return (variants.SortedScorer(sc, length) if "V1" in parts else sc), st


@functools.lru_cache(maxsize=None)
def variants_sha(path):
    sys.path.insert(0, HERE)
    from prepare import sha_file
    return sha_file(path)


def by_question(pairs):
    out = {}
    for p in pairs:
        out.setdefault(p["q"], []).append(p)
    return out


LAST = {"phase": "load"}


def progress(**kw):
    LAST.clear()
    LAST.update(kw)
    print("PROGRESS " + " ".join(f"{k}={v}" for k, v in kw.items()) + f" ts={int(time.time())}", flush=True)


def alive():
    log = os.environ.get("R7_LOG")
    if log:
        with open(f"/proc/{os.getpid()}/stat") as fh:
            start = fh.read().rsplit(")", 1)[1].split()[19]  # field 22
        with open(log + ".pid.tmp", "w") as fh:
            fh.write(f"{os.getpid()} {start}\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(log + ".pid.tmp", log + ".pid")

    def beat():
        while True:
            time.sleep(30)
            progress(**dict(LAST))
    progress(phase="load")
    threading.Thread(target=beat, daemon=True).start()


def ancestors():
    out, pid = [], os.getpid()
    while pid > 1:
        out.append(pid)
        with open(f"/proc/{pid}/stat") as fh:
            pid = int(fh.read().rsplit(")", 1)[1].split()[1])
    return out


def read(path):
    with open(path) as fh:
        return fh.read()


def busy_gate():
    """Busy percent of CPUs 0-7,16-23 over 5 s; over 10 % -> re-read every 60 s up to 20 min -> VOID-LOAD."""
    waits, t0 = [], time.time()
    while True:
        a = read("/proc/stat")
        time.sleep(5)
        busy = marks.busy_percent(a, read("/proc/stat"))
        waits.append(round(busy, 2))
        if busy <= marks.BUSY_MAX:
            return busy, waits, []
        if time.time() - t0 > 20 * 60:
            return busy, waits, ["VOID-LOAD"]
        print(f"BUSY {busy:.1f}% ts={int(time.time())}", flush=True)
        time.sleep(55)


def scope_pressure():
    cg = read("/proc/self/cgroup").strip().split("::", 1)[1]
    return read(f"/sys/fs/cgroup{cg}/cpu.pressure"), cg


def write_once(path, obj):
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.link(tmp, path)
    finally:
        os.unlink(tmp)


def cmd_score(a):
    keys = {tuple(k) for k in json.load(open(a.select))["pairs"]}
    pairs = list(read_pairs(keys))
    order = {tuple(k): i for i, k in enumerate(json.load(open(a.select))["pairs"])}
    pairs.sort(key=lambda p: order[(p["q"], p["id"])])  # the sample's own order: grouped by question
    alive()
    lock = None
    if a.timed:  # refuse before any work when the shared lock is not ours
        real = os.path.realpath(LOCK)
        dev = marks.mount_dev(read("/proc/self/mountinfo"), real)
        lock = marks.require_lock(read("/proc/locks"), dev, os.stat(real).st_ino, ancestors())
        marks.require_cpus(a.layout, read("/proc/self/status"))
    t0 = time.time()
    scorer, st = build(a.model, a.variant, a.threads)
    load_s = time.time() - t0
    if not a.timed:
        sys.path.insert(0, variants.RERANKERS)
        from scorecache import ScoreCache, todo
        cache = ScoreCache(a.out, st)
        left = todo(pairs, cache)
        print(f"cache {a.out}: {len(cache.scores)} cached, {len(left)} to score of {len(pairs)}", flush=True)
        done = 0
        for q, ps in by_question(left).items():
            for p, s in zip(ps, scorer(ps[0]["query"], [p["text"] for p in ps])):
                cache.add(p["q"], p["id"], p["h"], s)
            done += len(ps)
            progress(done=done, total=len(left))
        print(f"PEAK rss_mb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}\nNETWORK calls={len(CALLS)}\n"
              f"DONE scored={len(left)} load_s={load_s:.1f}", flush=True)
        return
    busy, waits, mk = busy_gate()
    scorer(pairs[0]["query"], [pairs[0]["text"][:200]])  # warm-up, not timed
    t1, done, per_q = time.time(), 0, []
    for q, ps in by_question(pairs).items():
        t = time.time()
        scorer(ps[0]["query"], [p["text"] for p in ps])
        per_q.append([q, len(ps), round(time.time() - t, 4)])
        done += len(ps)
        progress(done=done, total=len(pairs))
    score_s = time.time() - t1
    ptext, cg = scope_pressure()
    avg10, pmk = marks.pressure_marks(ptext)
    m = {"settings": st, "model": a.model, "variant": a.variant, "layout": a.layout, "threads": a.threads,
         "cpus_allowed": read("/proc/self/status").split("Cpus_allowed_list:")[1].split()[0], "scope": cg,
         "pairs": len(pairs), "questions": len(per_q), "per_question": per_q, "score_s": round(score_s, 4),
         "load_s": round(load_s, 2), "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
         "busy_start_pct": round(busy, 2), "busy_reads": waits, "pressure_end_avg10": avg10, "lock_holder_pid": lock,
         "lock_wait_s": round(t0 - float(os.environ.get("LOCK_ASKED", t0)), 1), "marks": sorted(set(mk + pmk)),
         "select": a.select, "ts": int(t1), "network_calls": len(CALLS),
         "env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "ONEDNN_MAX_CPU_ISA", "HF_HUB_OFFLINE")}}
    write_once(a.out, m)
    print(f"TIMED {a.model} {a.variant} {a.layout} pairs={len(pairs)} s={score_s:.2f} marks={m['marks']}", flush=True)


CALLS = []


def no_network():
    import socket
    real = socket.socket.connect

    def guard(self, addr):
        if self.family in (socket.AF_INET, socket.AF_INET6):
            CALLS.append(str(addr))
            raise OSError(f"network call blocked: {addr}")
        return real(self, addr)
    socket.socket.connect = guard


def cmd_lengths_jina(a):
    sys.path.insert(0, os.path.join(P4, "shared"))
    from tokenizers import Tokenizer
    import retrieval as R
    folder, rev, _ = R.RERANK_MODELS["6d"]
    tok = Tokenizer.from_file(os.path.join(R.MODEL_DIR, folder, "snapshots", rev, "tokenizer.json"))
    tok.no_truncation()
    tok.no_padding()
    out = {f"{p['q']} {p['id']}": len(tok.encode(p["query"], p["text"]).ids) for p in read_pairs()}
    with open(os.path.join(HERE, "data", "lengths-jina.json"), "w") as fh:
        json.dump(out, fh)
    v = sorted(out.values())
    print(json.dumps({"n": len(v), "median": v[len(v) // 2], "max": v[-1], "over": {c: sum(n > c for n in v) for c in (512, 1024)}}))


def cmd_samples(a):
    import random
    from sample import band_sample
    allp = [(p["q"], p["id"]) for p in read_pairs()]
    dev = [p for p in read_pairs() if p["part"] == "dev"]
    devk = [(p["q"], p["id"]) for p in dev]
    out = {}
    for model, f in (("jina", os.path.join(HERE, "data", "lengths-jina.json")),
                     ("gte", os.path.join(P4, "rerankers", "data", "lengths-gte-6d.json"))):
        raw = json.load(open(f))
        lens = raw.get("lengths", raw)
        lengths = {tuple(k.split(" ")): min(n, 1024) if model == "jina" else n for k, n in lens.items()}  # what the model reads
        out[f"timing-{model}"] = band_sample(allp, lengths, seed=SEED, per_band=a.per_band)
    rng = random.Random(SEED)
    out["dev500"] = sorted(rng.sample(devk, 500), key=devk.index)
    out["gate50"] = sorted(random.Random(SEED + 1).sample(devk, 50), key=devk.index)
    out["dev"] = devk
    for name, ks in out.items():
        with open(os.path.join(HERE, "data", f"sample-{name}.json"), "w") as fh:
            json.dump({"seed": SEED, "n": len(ks), "questions": len({q for q, _ in ks}), "pairs": ks}, fh)
        print(name, len(ks), "pairs,", len({q for q, _ in ks}), "questions")


def cmd_caps(a):
    """V4: dev pairs whose input is longer than each cap -> data/sample-over<cap>-<model>.json."""
    devk = [(p["q"], p["id"]) for p in read_pairs() if p["part"] == "dev"]
    for model, f, caps in (("jina", os.path.join(HERE, "data", "lengths-jina.json"), (512,)),
                           ("gte", os.path.join(P4, "rerankers", "data", "lengths-gte-6d.json"), (512, 1024))):
        raw = json.load(open(f))
        lengths = {tuple(k.split(" ")): n for k, n in raw.get("lengths", raw).items()}
        for cap in caps:
            ks = variants.cap_rescore_set(devk, lengths, cap)
            with open(os.path.join(HERE, "data", f"sample-over{cap}-{model}.json"), "w") as fh:
                json.dump({"cap": cap, "n": len(ks), "questions": len({q for q, _ in ks}), "pairs": ks}, fh)
            print(model, cap, len(ks), "dev pairs over the cap,", len({q for q, _ in ks}), "questions")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("score", "lengths-jina", "samples", "caps"))
    ap.add_argument("--model", choices=("jina", "gte"))
    ap.add_argument("--variant", default="V0")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--select")
    ap.add_argument("--out")
    ap.add_argument("--timed", action="store_true")
    ap.add_argument("--layout", default="")
    ap.add_argument("--per-band", type=int, default=6)
    a = ap.parse_args()
    no_network()
    {"score": cmd_score, "lengths-jina": cmd_lengths_jina, "samples": cmd_samples, "caps": cmd_caps}[a.what](a)
