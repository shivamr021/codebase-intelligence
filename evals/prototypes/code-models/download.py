"""Setup only (network allowed): pin each model's current revision, download its files into
shared/data/code-models/models, save its card to cards/, and print sha256 of every file."""
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "shared", "data", "code-models", "models")
REPOS = {
    "jinaai/jina-embeddings-v2-base-code": ["onnx/model.onnx", "*.json", "*.txt", "README.md"],
    "nomic-ai/CodeRankEmbed": None,
    "jinaai/jina-code-embeddings-0.5b": None,
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(names):
    from huggingface_hub import HfApi, snapshot_download
    api, out = HfApi(), {}
    for repo in names:
        rev = api.model_info(repo).sha
        path = snapshot_download(repo, revision=rev, cache_dir=CACHE, allow_patterns=REPOS.get(repo),
                                 ignore_patterns=["*.bin", "*.pt", "*.h5", "*.msgpack", "*.ot"] if REPOS.get(repo) is None else None)
        files = {}
        for root, _, fs in os.walk(path):
            for f in fs:
                p = os.path.join(root, f)
                files[os.path.relpath(p, path)] = sha256(p)
        shutil.copyfile(os.path.join(path, "README.md"), os.path.join(HERE, "cards", repo.replace("/", "--") + ".md"))
        out[repo] = {"revision": rev, "path": path, "files": files}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:] or list(REPOS))
