"""Embed passages or the 200 questions into a sharded store (pool-recall/shards.py).

--model bge: the app's own embedder (core.embeddings.vectors, batch 1 as app_embedder), run in .venv-app.
--model cre: nomic-ai/CodeRankEmbed via code-models/embed.py (torch, trust_remote_code), run in
code-models/.venv; cap 2048 tokens, budget 8192 padded tokens (qf-p4-r7-model1.md:65).
--trial: the stratified 1% by length plus the 64 longest (pool.trial_sample); --sample N: seeded sample.
Writes <out>/facts.json (replace, atomic). Liveness: <log>.pid and PROGRESS lines (wrapper_r7.lane_start)."""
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
from wrapper_r7 import lane_start, progress, write_safe  # noqa: E402

R = pool.R
BGE_PREFIX = "Represent this sentence for searching relevant passages: "  # bge-small-en-v1.5 README.md:2680
CRE = "nomic-ai/CodeRankEmbed"
CRE_CAP, CRE_BUDGET = 2048, 8192
QUERY_FILES = ("queries-r5.json", "queries-r6-heldout.json", "queries-r7-github.json")


def texts_for(role):
    if role == "passage":
        baseline = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
        doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
        return list(dict.fromkeys(c["text"] for c in R.resolve_texts(doc, baseline)))
    return [x["question"] for f in QUERY_FILES for x in R.load_json(os.path.join(R.HERE, f))["queries"]]


def bge(role, prefix):
    R._app_path()
    from core.embeddings import vectors
    vectors.require_model_cache()
    one = (lambda t: vectors.passage_vectors([t])[0]) if role == "passage" else (lambda t: vectors.query_vector(prefix + t))
    offsets = R.pinned_offsets()
    info = {"model": "Qdrant/bge-small-en-v1.5-onnx-Q", "revision": R.MODEL_REV, "weights_sha256": R.sha256_file(R.MODEL_FILE),
            "batch": 1, "limit": R.LIMIT}

    def embed(part, store, tick):
        for n, t in enumerate(part, start=1):
            store.put(R.MODEL_REV, role, prefix, t, one(t))
            if n % 32 == 0:
                tick(n)
    return R.MODEL_REV, (lambda t: len(offsets(prefix + t))), embed, info


def cre(role):
    from embed import TransformersEncoder, embed_texts, snapshot_dir, _sha256
    from models import MODELS
    cfg = dict(MODELS[CRE], limit=CRE_CAP)
    path = snapshot_dir(CRE, cfg["revision"])
    enc = TransformersEncoder(path, cfg["trust_remote_code"])
    prefix = cfg[f"{role}_prefix"]
    remote = sorted(m.__file__ for m in list(sys.modules.values())
                    if "transformers_modules" in (getattr(m, "__name__", "") or "") and getattr(m, "__file__", None))
    info = {"model": CRE, "revision": cfg["revision"], "weights_sha256": _sha256(os.path.join(path, "model.safetensors")),
            "trust_remote_code": True, "remote_code_sha256": {os.path.basename(f): _sha256(f) for f in remote},
            "pooling": cfg["pooling"], "limit": CRE_CAP, "budget": CRE_BUDGET, "prefix": prefix}

    def embed(part, store, tick):
        embed_texts(CRE, role, part, store, loader=lambda m, r: enc, cfg=cfg, budget=CRE_BUDGET, after_batch=tick)
    return cfg["revision"], (lambda t: enc.count(prefix + t)), embed, info


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=("bge", "cre"))
    ap.add_argument("--role", required=True, choices=("passage", "query"))
    ap.add_argument("--prefix", choices=("on", "off"), default="off", help="bge questions only")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=int)
    ap.add_argument("--trial", action="store_true")
    ap.add_argument("--seed", type=int, default=20261121)
    ap.add_argument("--log")
    a = ap.parse_args(argv)
    R.no_network()
    lane_start(a.log)
    t0 = time.time()
    prefix = BGE_PREFIX if (a.model == "bge" and a.prefix == "on") else ""
    rev, count, embed, info = bge(a.role, prefix) if a.model == "bge" else cre(a.role)
    load_s = round(time.time() - t0, 1)
    texts = texts_for(a.role)
    lengths = [count(t) for t in texts]
    if a.trial:
        texts = [texts[i] for i in pool.trial_sample(lengths, a.seed)]
    elif a.sample:
        texts = random.Random(a.seed).sample(texts, a.sample)
    state = {"done": 0}

    def tick(n_in_shard):
        progress(done=state["done"] + n_in_shard, total=len(texts))

    def one_shard(part, store):
        embed(part, store, tick)
        state["done"] += len(part)
    t1 = time.time()
    facts = shards.embed_shards(texts, a.out, one_shard, after=lambda n: progress(done=state["done"], total=len(texts)))
    s = sorted(lengths)
    facts.update(info, role=a.role, prefix=prefix if a.model == "bge" else info["prefix"], texts=len(texts),
                 sample=a.sample, trial=a.trial, seed=a.seed if (a.sample or a.trial) else None,
                 lengths={"count": len(s), "min": s[0], "median": s[len(s) // 2], "p95": s[int(0.95 * (len(s) - 1))],
                          "max": s[-1], "over_512": sum(n > 512 for n in s), "over_2048": sum(n > 2048 for n in s)},
                 threads=os.environ.get("EMBED_THREADS"), omp=os.environ.get("OMP_NUM_THREADS"),
                 hf_hub_offline=os.environ.get("HF_HUB_OFFLINE"), transformers_offline=os.environ.get("TRANSFORMERS_OFFLINE"),
                 network_calls=len(R.NETWORK_CALLS), load_seconds=load_s, embed_seconds=round(time.time() - t1, 1),
                 seconds_per_text=round((time.time() - t1) / max(1, state["done"]), 4),
                 peak_rss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), store_rev=rev)
    if R.NETWORK_CALLS:
        raise SystemExit(f"network calls while embedding: {R.NETWORK_CALLS}")
    write_safe(os.path.join(a.out, "facts.json"), json.dumps(facts, indent=1), replace=True)
    print(json.dumps({k: facts[k] for k in ("role", "texts", "embedded", "skipped", "embed_seconds", "peak_rss_mb", "network_calls")}),
          flush=True)


if __name__ == "__main__":
    main()
