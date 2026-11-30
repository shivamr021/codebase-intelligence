"""Restart-safe vector stores: unique texts in fixed shards; each shard is embedded into a temp
folder, flushed and fsynced, then renamed whole (a cut leaves only whole shards). Resume skips done
shards and deletes stale temp folders. Store format and keys: code-models/store.py (import only)."""
import os
import shutil
import sys

CODE_MODELS = os.path.join(os.environ.get("POOL_P4", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                           "code-models")
if CODE_MODELS not in sys.path:
    sys.path.insert(0, CODE_MODELS)
from store import VectorStore  # noqa: E402

SIZE = 512


def _fsync(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def done_shards(out):
    return sorted(n for n in os.listdir(out) if n.startswith("shard-")) if os.path.isdir(out) else []


def embed_shards(texts, out, embed, size=SIZE, after=None):
    """embed(shard_texts, store) fills a fresh store per shard; after(n_done) after each shard."""
    os.makedirs(out, exist_ok=True)
    for n in os.listdir(out):
        if n.startswith(".shard-"):
            shutil.rmtree(os.path.join(out, n))
    unique = list(dict.fromkeys(texts))
    parts = [unique[i:i + size] for i in range(0, len(unique), size)]
    have, done = set(done_shards(out)), 0
    for i, part in enumerate(parts):
        name = f"shard-{i:04d}"
        if name in have:
            continue
        tmp = os.path.join(out, f".{name}.tmp-{os.getpid()}")
        store = VectorStore(tmp)
        embed(part, store)
        store.flush()
        for f in ("vectors.npy", "index.json"):
            _fsync(os.path.join(tmp, f))
        os.rename(tmp, os.path.join(out, name))
        _fsync(out)
        done += 1
        if after:
            after(sum(len(p) for p in parts[:i + 1]))
    return {"unique": len(unique), "shards": len(parts), "skipped": len(have & {f"shard-{i:04d}" for i in range(len(parts))}),
            "embedded": done}


def roots(out):
    return [os.path.join(out, n) for n in done_shards(out)]


def read_all(out, rev, role, prefix, texts):
    """Stored vectors for `texts`, first shard holding each; a text no shard holds raises MissingVector."""
    from store import MissingVector
    stores = [VectorStore(r) for r in roots(out)]

    def one(t):
        for s in stores:
            try:
                return s.get(rev, role, prefix, t)
            except MissingVector:
                continue
        raise MissingVector(f"no {role} vector for a text in {out}")
    return [one(t) for t in texts]
