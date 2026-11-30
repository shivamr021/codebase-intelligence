"""Setup only: code.sha256 in each model run folder and the stimulus manifest in the proposal folder."""
import hashlib
import json
import os
import sys

from models import MODELS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.realpath(os.path.join(HERE, ".."))
RUNS = os.path.join(ROOT, "shared", "data", "runs")
STAMP = "20261119-182448-p4-r6-code"
CODE = ("snapshot-r5/retrieval.py", "snapshot-r5/bm25.py", "wrapper.py", "store.py", "models.py", "embed.py")


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main():
    for m in ("bge", *(c["key"].replace(".", "-") for c in MODELS.values())):
        with open(os.path.join(RUNS, f"{STAMP}-{m}", "code.sha256"), "x") as fh:
            fh.writelines(f"{sha(os.path.join(HERE, p))}  {p}\n" for p in CODE)
    f = lambda p: {"file": os.path.join(ROOT, p)}  # noqa: E731
    common = {
        "queries": f("shared/queries-r5.json"), "heldout": f("shared/queries-r6-heldout.json"),
        "chunks": f("shared/data/r4-chunks-line-windows+name.json"), "baseline_texts": f("shared/data/r4-chunks-baseline.json"),
        "tokenizer_strict": f("shared/data/tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55/tokenizer.json"),
        "retrieval": f("code-models/snapshot-r5/retrieval.py"), "bm25": f("code-models/snapshot-r5/bm25.py"),
        "scorer_wrapper": f("code-models/wrapper.py"),
        "strict_limit": {"text": "512"}, "rrf": {"text": "K=60, 50 per leg"}, "top_k_saved": {"text": "50"},
        "method": {"text": "hybrid"},
    }
    arms = {"bge-small": dict(common, vectors={"text": "Qdrant/bge-small-en-v1.5-onnx-Q aa8f8b060edb00e03bfdd08813a2949946c8ba55 via the app's vectors.py"})}
    for mid, c in MODELS.items():
        arms[c["key"]] = dict(common, vectors={"text": f"{mid} {c['revision']} query_prefix={c['query_prefix']!r} "
                                                       f"passage_prefix={c['passage_prefix']!r} pooling={c['pooling']} limit={c['limit']}"})
    with open(os.path.join(RUNS, f"{STAMP}-proposal", "manifest.json"), "x") as fh:
        json.dump({"arms": arms, "allowed_diff": ["vectors"]}, fh, indent=1)


if __name__ == "__main__":
    sys.exit(main())
