"""Round 7: embed the passages and the 200 questions with one code model (code-models/.venv).

passage: every distinct chunk text of r4-chunks-line-windows+name.json as the live run_r6 resolves
it; query: the 120 dev, 40 held-out and 40 GitHub questions. Token-budget batches, longest first
(embed.token_batches). Facts (length spread, cut counts, seconds, peak RSS, network calls) go to
<out>/facts.json. Exit 3: a text is over 2048 tokens and the first batch peaked above 10 GB.
"""
import json
import os
import random
import resource
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "shared"))
sys.path.insert(0, SHARED)
import retrieval as R  # noqa: E402  stdlib-only at import

from embed import BUDGET, _sha256, embed_texts, snapshot_dir  # noqa: E402
from models import MODELS  # noqa: E402
from store import VectorStore  # noqa: E402
from wrapper_r7 import cut_counts  # noqa: E402

QUERY_FILES = ("queries-r5.json", "queries-r6-heldout.json", "queries-r7-github.json")
RSS_CAP_MB = 10 * 1024


def texts_for(role):
    if role == "passage":
        baseline = R.load_json(os.path.join(R.DATA, "r4-chunks-baseline.json"))
        doc = R.load_json(os.path.join(R.DATA, "r4-chunks-line-windows+name.json"))
        return list(dict.fromkeys(c["text"] for c in R.resolve_texts(doc, baseline)))
    return [x["question"] for f in QUERY_FILES for x in R.load_json(os.path.join(SHARED, f))["queries"]]


def spread(lengths):
    s = sorted(lengths)
    return {"count": len(s), "min": s[0], "median": statistics.median(s), "p95": s[int(0.95 * (len(s) - 1))],
            "max": s[-1], **{f"over_{k}": v for k, v in cut_counts(s).items()}}


def peak_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="jinaai/jina-embeddings-v2-base-code", choices=["jinaai/jina-embeddings-v2-base-code"])
    ap.add_argument("--role", required=True, choices=("query", "passage"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=int)
    ap.add_argument("--seed", type=int, default=20261120)
    ap.add_argument("--budget", type=int, default=BUDGET)
    ap.add_argument("--limit", type=int, help="token cap; default the model's own")
    ap.add_argument("--first", type=int, help="timing: only the first N texts in the real (longest-first) order")
    args = ap.parse_args(argv)
    R.no_network()
    t0 = time.time()
    cfg = dict(MODELS[args.model])
    if args.limit:
        cfg["limit"] = args.limit
    texts = texts_for(args.role)
    if args.sample:
        texts = random.Random(args.seed).sample(texts, args.sample)
    from embed import FastembedEncoder
    enc = FastembedEncoder(args.model, snapshot_dir(args.model, cfg["revision"]), cfg["limit"])  # the cap reaches the tokenizer
    load_seconds = round(time.time() - t0, 1)
    lengths = [enc.count(cfg[f"{args.role}_prefix"] + t) for t in dict.fromkeys(texts)]
    if args.first:  # the real order: longest first, ties in input order
        order = sorted(range(len(lengths)), key=lambda i: -lengths[i])[:args.first]
        texts = [list(dict.fromkeys(texts))[i] for i in sorted(order)]
    first = {}

    def after(done):
        if not first:
            first.update(texts=done, peak_rss_mb=peak_mb(), seconds=round(time.time() - t1, 1))
            if max(lengths) > 2048 and first["peak_rss_mb"] > RSS_CAP_MB and cfg["limit"] > 2048:
                print(json.dumps({"cap2048_needed": first}))
                raise SystemExit(3)
    t1 = time.time()
    store = VectorStore(args.out)
    facts = embed_texts(args.model, args.role, texts, store, loader=lambda m, r: enc, cfg=cfg, budget=args.budget,
                        after_batch=after)
    embed_seconds = round(time.time() - t1, 1)
    path = snapshot_dir(args.model, cfg["revision"])
    facts.update(model=args.model, revision=cfg["revision"], role=args.role, prefix=cfg[f"{args.role}_prefix"],
                 pooling=cfg["pooling"], limit=cfg["limit"], budget=args.budget, sample=args.sample,
                 seed=args.seed if args.sample else None, first_n=args.first, lengths=spread(facts.pop("lengths")),
                 all_lengths=spread(lengths), first_batch=first, threads=int(os.environ.get("EMBED_THREADS", "8")),
                 omp_num_threads=os.environ.get("OMP_NUM_THREADS"), hf_hub_offline=os.environ.get("HF_HUB_OFFLINE"),
                 transformers_offline=os.environ.get("TRANSFORMERS_OFFLINE"), network_calls=len(R.NETWORK_CALLS),
                 peak_rss_mb=peak_mb(), load_seconds=load_seconds, embed_seconds=embed_seconds,
                 wall_seconds=round(time.time() - t0, 1), stored=len(store),
                 onnx_sha256=_sha256(os.path.join(path, "onnx", "model.onnx")))
    if R.NETWORK_CALLS:
        raise SystemExit(f"network calls while embedding: {R.NETWORK_CALLS}")
    out = os.path.join(args.out, "facts.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; write-once")
    with open(out, "w") as fh:
        json.dump(facts, fh, indent=1)
    print(json.dumps({k: facts[k] for k in ("role", "unique", "embedded", "cut", "embed_seconds", "peak_rss_mb", "network_calls")}))


if __name__ == "__main__":
    main()
