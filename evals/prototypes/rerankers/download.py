"""Setup only (network on): pin both rerankers, save their cards, log revision + weight sha256.
Run: .venv/bin/python download.py  -> logs/download.json, cards/<org>--<name>.md"""
import hashlib
import json
import os
import shutil

from huggingface_hub import HfApi, snapshot_download

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "models")
IDS = ("Alibaba-NLP/gte-reranker-modernbert-base", "Qwen/Qwen3-Reranker-0.6B")
SKIP = ["onnx/*", "*.onnx", "*.onnx_data", "openvino/*", "*.bin", "*.h5", "*.msgpack", "*.ot"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


out = {}
for mid in IDS:
    rev = HfApi().model_info(mid).sha
    path = snapshot_download(mid, revision=rev, cache_dir=MODELS, ignore_patterns=SKIP)
    weights = sorted(f for f in os.listdir(path) if f.endswith(".safetensors"))
    out[mid] = {"revision": rev, "path": path, "weights": {f: sha256(os.path.join(path, f)) for f in weights}}
    shutil.copyfile(os.path.join(path, "README.md"), os.path.join(HERE, "cards", mid.replace("/", "--") + ".md"))
    print(mid, rev, out[mid]["weights"], flush=True)
tmp = os.path.join(HERE, "logs", ".download.json.tmp")
with open(tmp, "w") as fh:
    json.dump(out, fh, indent=1)
    fh.flush()
    os.fsync(fh.fileno())
os.replace(tmp, os.path.join(HERE, "logs", "download.json"))
