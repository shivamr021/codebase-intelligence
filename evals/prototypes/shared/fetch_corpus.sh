#!/usr/bin/env bash
# Fetch the pinned corpus repos and the pinned model tokenizer into shared/data/.
# Pins: PROOF-blueprint-v2.md:18-19 (requests 3c7baaa05ab4, flask 49943b5a9441).
# Round 3 adds 3 repos, pinned 2026-11-19 (git ls-remote HEAD that day):
#   Chart.js (JavaScript), zod (TypeScript), excalidraw (TSX).
# Tokenizer: the one fastembed 0.9.1 loads for BAAI/bge-small-en-v1.5, which is the
# Hugging Face repo Qdrant/bge-small-en-v1.5-onnx-Q (fastembed/text/onnx_embedding.py:77),
# pinned to a commit. The 3 small config files are fetched so fastembed's own
# load_tokenizer (preprocessor_utils.py:74) can read the folder.
# The round-2 file data/tokenizer.json (BAAI repo, unpinned main) is kept for the round-2 tests.
set -euo pipefail
DATA="$(cd "$(dirname "$0")" && pwd)/data"
mkdir -p "$DATA"

clone() {  # name url commit
  if [ ! -d "$DATA/$1/.git" ]; then git clone --quiet --filter=blob:none --no-checkout "$2" "$DATA/$1"; fi
  git -C "$DATA/$1" checkout --quiet "$3"
  echo "$1 at $(git -C "$DATA/$1" rev-parse --short=12 HEAD)"
}
clone requests https://github.com/psf/requests.git 3c7baaa05ab4
clone flask https://github.com/pallets/flask.git 49943b5a9441
clone chartjs https://github.com/chartjs/Chart.js.git 56682e54a082bc7a83d4e3c04f779ef0e0021a4f
clone zod https://github.com/colinhacks/zod.git e32e08836e451e26f53f5ff6efe4fb92b07a47ad
clone excalidraw https://github.com/excalidraw/excalidraw.git 894589f39979ef567c46962f32f4cf6ab8b1f926

TOK_REPO=Qdrant/bge-small-en-v1.5-onnx-Q
TOK_REV=aa8f8b060edb00e03bfdd08813a2949946c8ba55
TOK_SHA256=d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66
TOK_DIR="$DATA/tokenizer-$TOK_REV"
mkdir -p "$TOK_DIR"
for f in tokenizer.json tokenizer_config.json special_tokens_map.json config.json; do
  if [ ! -s "$TOK_DIR/$f" ]; then
    curl -fsSL -o "$TOK_DIR/$f" "https://huggingface.co/$TOK_REPO/resolve/$TOK_REV/$f"
  fi
done
echo "$TOK_SHA256  $TOK_DIR/tokenizer.json" | sha256sum --check --quiet
echo "tokenizer.json $TOK_REPO@$TOK_REV sha256 $TOK_SHA256"
