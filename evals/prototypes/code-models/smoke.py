"""Setup check, not a measured run: each loader + card pooling + card prefixes against the card's own
example scores (jina models) or sentence-transformers' encode (CodeRankEmbed). Offline."""
import json
import sys

import numpy as np

import embed
from models import MODELS


def vecs(model_id, role, texts):
    cfg = MODELS[model_id]
    enc = embed.load(model_id, cfg["revision"])
    h, m = enc.hidden([cfg[f"{role}_prefix"] + t for t in texts], cfg["limit"])
    return embed.pool(h, m, cfg["pooling"])


def main(which):
    out = {}
    if which == "jina-v2":
        q = vecs("jinaai/jina-embeddings-v2-base-code", "query",
                 ["How do I access the index while iterating over a sequence with a for loop?"])
        p = vecs("jinaai/jina-embeddings-v2-base-code", "passage",
                 ["# Use the built-in enumerator\nfor idx, x in enumerate(xs):\n    print(idx, x)"])
        out = {"cos": float(q[0] @ p[0]), "card": 0.7282}
    elif which == "jina-code":
        q = vecs("jinaai/jina-code-embeddings-0.5b", "query", ["print hello world in python", "initialize array of 5 zeros in c++"])
        p = vecs("jinaai/jina-code-embeddings-0.5b", "passage", ["print('Hello World!')", "int arr[5] = {0, 0, 0, 0, 0};"])
        out = {"scores": np.round(q @ p.T, 4).tolist(), "card": [[0.8168, 0.1236], [0.1204, 0.5525]]}
    elif which == "coderank":
        from sentence_transformers import SentenceTransformer
        mid = "nomic-ai/CodeRankEmbed"
        qs = ["Calculate the n-th factorial"]
        cs = ["def fact(n):\n if n < 0:\n  raise ValueError\n return 1 if n == 0 else n * fact(n - 1)"]
        q, p = vecs(mid, "query", qs), vecs(mid, "passage", cs)
        st = SentenceTransformer(embed.snapshot_dir(mid, MODELS[mid]["revision"]), trust_remote_code=True, device="cpu")
        sq = st.encode([MODELS[mid]["query_prefix"] + qs[0]], normalize_embeddings=True)
        sp = st.encode(cs, normalize_embeddings=True)
        out = {"cos_query_vs_st": float(q[0] @ sq[0]), "cos_code_vs_st": float(p[0] @ sp[0]), "cos": float(q[0] @ p[0]),
               "st_cos": float(sq[0] @ sp[0])}
    print(json.dumps({which: out}))


if __name__ == "__main__":
    main(sys.argv[1])
