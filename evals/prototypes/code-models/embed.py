"""Embed texts with one code model and write the vectors to the store (code-models/.venv).

CLI: embed.py --model <id> --role query|passage --out <dir>. The loader is injectable so tests pass
a fake; real models load only from the pinned local snapshot, offline."""
import hashlib
import json
import os
import sys

import numpy as np

from models import MODELS
from store import VectorStore, store_key


def pool(hidden, mask, mode):
    """Hidden states B x T x D and attention mask B x T -> B x D, L2-normalized. mean: over real
    tokens; cls: the first token; last: the last real token (right or left padding)."""
    h = np.asarray(hidden, dtype=np.float64)
    mask = np.asarray(mask)
    if mode == "mean":
        m = mask.astype(np.float64)[:, :, None]
        v = (h * m).sum(1) / np.clip(m.sum(1), 1e-9, None)
    elif mode == "cls":
        v = h[:, 0]
    elif mode == "last":
        last = mask.shape[1] - 1 - np.argmax(mask[:, ::-1], axis=1)  # index of the last 1 in each row
        v = h[np.arange(h.shape[0]), last]
    else:
        raise ValueError(f"unknown pooling {mode!r}")
    return v / np.linalg.norm(v, axis=1, keepdims=True)


BUDGET = 16384  # padded tokens per batch (round 7): memory grows with the longest text x batch size


def token_batches(lengths, budget=BUDGET):
    """Index lists, longest first (ties keep input order); a batch's padded size, its count times
    its longest length, stays within budget. A text longer than the budget gets a batch alone."""
    out = []
    for i in sorted(range(len(lengths)), key=lambda i: -lengths[i]):  # sorted is stable
        if out and (len(out[-1]) + 1) * lengths[out[-1][0]] <= budget:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def embed_texts(model_id, role, texts, store, loader=None, cfg=None, budget=BUDGET, after_batch=None):
    """Every text not yet stored, in token-budget batches; after_batch(n_done) runs after each."""
    cfg = cfg or MODELS[model_id]
    prefix = cfg[f"{role}_prefix"]
    enc = (loader or load)(model_id, cfg["revision"])
    unique = list(dict.fromkeys(texts))
    counts = {t: enc.count(prefix + t) for t in unique}  # specials included, never cut
    cut = sum(n > cfg["limit"] for n in counts.values())  # the encoder cuts these at the limit
    todo = [t for t in unique if store_key(cfg["revision"], role, prefix, t) not in store]
    done = 0
    for b in token_batches([min(counts[t], cfg["limit"]) for t in todo], budget):
        batch = [todo[i] for i in b]
        h, m = enc.hidden([prefix + t for t in batch], cfg["limit"])
        for t, v in zip(batch, pool(h, m, cfg["pooling"])):
            store.put(cfg["revision"], role, prefix, t, v)
        done += len(batch)
        if after_batch:
            after_batch(done)
    store.flush()
    return {"texts": len(texts), "unique": len(unique), "embedded": len(todo), "cut": cut,
            "lengths": sorted(counts.values())}


HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "shared"))
OUT_ROOT = os.path.join(SHARED, "data", "code-models")
CACHE = os.path.join(OUT_ROOT, "models")
THREADS = int(os.environ.get("EMBED_THREADS", "8"))


def snapshot_dir(model_id, revision):
    return os.path.join(CACHE, "models--" + model_id.replace("/", "--"), "snapshots", revision)


class FastembedEncoder:
    """fastembed's ONNX session and tokenizer; pooling is ours (the card's), not fastembed's."""

    def __init__(self, model_id, path, limit):
        from fastembed import TextEmbedding
        from tokenizers import Tokenizer
        te = TextEmbedding(model_id, cache_dir=CACHE, threads=THREADS, specific_model_path=path, local_files_only=True)
        self.model = te.model
        self.model.tokenizer.enable_truncation(max_length=limit)
        self.counter = Tokenizer.from_file(os.path.join(path, "tokenizer.json"))
        self.counter.no_truncation()
        self.counter.no_padding()

    def count(self, text):
        return len(self.counter.encode(text).ids)

    def hidden(self, texts, limit):
        ctx = self.model.onnx_embed(texts)
        return ctx.model_output, ctx.attention_mask


class TransformersEncoder:
    def __init__(self, path, trust_remote_code):
        import torch
        from transformers import AutoModel, AutoTokenizer
        torch.set_num_threads(THREADS)
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path, trust_remote_code=trust_remote_code, dtype=torch.float32).eval()

    def count(self, text):
        return len(self.tok(text)["input_ids"])

    def hidden(self, texts, limit):
        batch = self.tok(texts, padding=True, truncation=True, max_length=limit, return_tensors="pt")
        with self.torch.inference_mode():
            out = self.model(**batch)
        return out.last_hidden_state.float().numpy(), batch["attention_mask"].numpy()


def load(model_id, revision):
    """The pinned local snapshot only (HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1 are set by the CLI)."""
    cfg, path = MODELS[model_id], snapshot_dir(model_id, revision)
    if cfg["backend"] == "fastembed":
        return FastembedEncoder(model_id, path, cfg["limit"])
    return TransformersEncoder(path, cfg["trust_remote_code"])


# ---------------------------------------------------------------------------
# CLI: one process per model and role; facts written beside the vectors.
# ---------------------------------------------------------------------------
def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _snapshot_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("snapshot_retrieval", os.path.join(HERE, "snapshot-r5", "retrieval.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def texts_for(role, snap):
    """passage: every distinct chunk text of line-windows+name as run_r5 resolves it; query: the
    120 frozen questions, then the 40 held-out ones."""
    data = os.path.join(SHARED, "data")
    if role == "passage":
        baseline = snap.load_json(os.path.join(data, "r4-chunks-baseline.json"))
        doc = snap.load_json(os.path.join(data, "r4-chunks-line-windows+name.json"))
        return list(dict.fromkeys(c["text"] for c in snap.resolve_texts(doc, baseline)))
    return [x["question"] for f in ("queries-r5.json", "queries-r6-heldout.json")
            for x in snap.load_json(os.path.join(SHARED, f))["queries"]]


def main(argv=None):
    import argparse
    import random
    import resource
    import time
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=sorted(MODELS))
    ap.add_argument("--role", required=True, choices=("query", "passage"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=int, help="embed only a seeded sample of this many texts")
    ap.add_argument("--seed", type=int, default=20261119)
    ap.add_argument("--budget", type=int, default=BUDGET)
    args = ap.parse_args(argv)
    snap = _snapshot_module()
    snap.no_network()  # the same audit hook as every measured run (retrieval.py:228)
    t0 = time.time()
    texts = texts_for(args.role, snap)
    if args.sample:
        texts = random.Random(args.seed).sample(texts, args.sample)
    cfg = MODELS[args.model]
    store = VectorStore(args.out)
    facts = embed_texts(args.model, args.role, texts, store, cfg=cfg, budget=args.budget)
    path = snapshot_dir(args.model, cfg["revision"])
    remote = sorted(m.__file__ for m in list(sys.modules.values())
                    if "transformers_modules" in (getattr(m, "__name__", "") or "") and getattr(m, "__file__", None))
    facts.update(model=args.model, revision=cfg["revision"], role=args.role, prefix=cfg[f"{args.role}_prefix"],
                 pooling=cfg["pooling"], limit=cfg["limit"], sample=args.sample, seed=args.seed if args.sample else None,
                 budget=args.budget, threads=THREADS, omp_num_threads=os.environ.get("OMP_NUM_THREADS"),
                 hf_hub_offline=os.environ.get("HF_HUB_OFFLINE"), transformers_offline=os.environ.get("TRANSFORMERS_OFFLINE"),
                 network_calls=len(snap.NETWORK_CALLS), peak_rss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
                 wall_seconds=round(time.time() - t0, 1), stored=len(store),
                 weights_sha256={os.path.relpath(os.path.join(r, f), path): _sha256(os.path.join(r, f))
                                 for r, _, fs in os.walk(path) for f in fs},
                 remote_code_sha256={f: _sha256(f) for f in remote})
    if snap.NETWORK_CALLS:
        raise SystemExit(f"network calls while embedding: {snap.NETWORK_CALLS}")
    with open(os.path.join(args.out, "facts.json"), "w") as fh:
        json.dump(facts, fh, indent=1)
    print(json.dumps({k: facts[k] for k in ("model", "role", "unique", "embedded", "cut", "wall_seconds", "peak_rss_mb", "network_calls")}))


def compare(run1, run2):
    """Max abs difference between run 2's re-embedded vectors and the same keys in run 1."""
    a, b = VectorStore(run1), VectorStore(run2)
    worst = 0.0
    for key, entry in b.index.items():
        worst = max(worst, float(np.max(np.abs(b.rows[entry["row"]] - a.rows[a.index[key]["row"]]))))
    return {"compared": len(b), "max_abs_diff": worst, "match": worst <= 1e-5}


if __name__ == "__main__":
    if sys.argv[1:2] == ["--compare"]:
        print(json.dumps(compare(sys.argv[2], sys.argv[3])))
    else:
        main()
