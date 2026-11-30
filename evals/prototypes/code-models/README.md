# code-models: a code embedding model under the kept 6d stack (P4 rounds 6-7)

## What it shows

It shows whether a code embedding model, used in place of bge-small as the first-stage vector model, lifts the kept stack `6d` (bge-small vectors + BM25, RRF K=60, 50 per leg, re-sorted by `jinaai/jina-reranker-v2-base-multilingual`).
Round 7 tests model 1, `jinaai/jina-embeddings-v2-base-code`. Only one thing changes: the model that makes the first-stage vectors.

## Candidates

| folder / arm | candidate | status |
|---|---|---|
| `bge-base`, `bge-6d` | bge-small (the app's embedder), the baseline | kept |
| `m1-base`, `m1-6d` | `jinaai/jina-embeddings-v2-base-code` | measured round 7: keep bge-small |
| later lanes | `nomic-ai/CodeRankEmbed`, `jinaai/jina-code-embeddings-0.5b` | not run |

## Setup

- `code-models/.venv` (uv) holds the embedding models and the tests that need no app modules. `.venv-app` holds the live `shared/retrieval.py` stack.
- Model files are pinned in `logs/download.json`. Runs are offline (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`).
- Every heavy process runs through `run_r7.sh`: it waits for 16 GB free, runs under `MemoryMax=16G` with no swap, writes `<log>.pid`, `PROGRESS` lines and `<log>.exit`.

## Run

```
cd p4-chunking
bash code-models/chain_6d_r7.sh                     # four 6d runs, resume-safe
code-models/.venv/bin/python code-models/lane_probe.py <log> --window 60
cd code-models && ../.venv-app/bin/python report_r7.py --out output-r7-model1.md
```

## What to look for

| case | what it tests |
|---|---|
| gate table | the wrapper changes nothing: bge 6-base and 6d reproduce the saved round-6 ranks |
| dev / held-out / GitHub tables | strict span-hit@5, with alternates, unit-hit@5, near@10, recall@10/20/50 per arm and run |
| per-question flip table | FIXED / REGRESSED / same, m1-6d against bge-6d |
| leg table | gold inside a leg's own top 200 but outside the fused 50 |
| verdict panel | the owner keep rule, on dev only |

## Expected output

`output-r7-model1.md`: on dev, `m1-6d` scores 98/120 and `bge-6d` scores 99/120 in both runs. There is 1 fix and there are 2 losses, so the verdict is "keep bge-small". Run 1 equals run 2 for every arm (seconds excluded).

## Key takeaway

Model 1 raises recall@50 on dev from 109 to 111, but the reranker turns that into 1 hit fewer, not more. bge-small stays.
