# P4 memory audit (2026-11-20)

Scope: P4 lab code read by hand, plus small memory tests. Each test ran alone, capped at 4 GB with no swap.
Nothing was changed in the P4 code. No lane or prototype run was started.
Test scripts and raw results: `/tmp/claude-1000/-home-anshu0312-worktrees/b8e740b1-ec28-4c95-8360-45809a0777af/scratchpad/probes/` (`results.jsonl`, `results2.jsonl`).

## What the logs show

- The kernel killed 5 processes for memory before the restart (`journalctl -b -1 -k`):
  - 19:41:45 and 20:53:23: the replay lane hit its 8 GB lane cap (8.2 GB and 8.0 GB used).
  - 20:52:58, 20:53:33 and 20:54:37: embed runs hit their 12 GB cap (12.5 GB each). DEVIATIONS.md says these were the 8192-token timing runs.
- At 21:30:21 the whole user app area ran out of memory (user journal). No kernel kill record survived the power cut.
- Likely cause at 21:30, not proven: two reranker runs at batch 64 at the same time (model1 bge-6d run 1 from 21:14, and replay I9), with swap allowed.

## Measured memory (64 longest real inputs, reranker input limit 1024 tokens)

| What ran | Peak memory |
|---|---|
| Loading the chunk data only | 60 MB |
| Reranker model load only | 1.93 GB (1.77 GB kept) |
| Reranker scoring, batch 1 | 2.19 GB, 8.6 s |
| Reranker scoring, batch 4 | 2.77 GB, 7.7 s |
| Reranker scoring, batch 8 | 3.71 GB, 8.4 s |
| Reranker scoring, batch 16 | killed above 4 GB |
| Reranker scoring, batch 64 (today's setting) | killed above 4 GB |
| Embedder model load only | 0.93 GB |
| Embedder, one text of 512 / 1024 / 2048 / 3072 tokens | 0.99 / 1.14 / 1.73 / 2.78 GB |
| Embedder, one text of 4096 / 8192 tokens | killed above 4 GB |
| Saved real passage run (cap 2048, budget 8192) | 3.78 GB |

Batch size barely changes speed (7.7 to 8.6 s), but memory grows fast with it.
Memory grows with the square of text length, so long texts are the real danger.

Turning off ONNX's memory pool (`enable_cpu_mem_arena=False`) does not lower the peak.
It does give memory back afterwards: at batch 8, 3.99 GB peak but only 2.61 GB kept, against 3.71 GB kept with the pool on.

## Every cause found

1. **Reranker batch of 64.** `shared/rerank.py:84` defaults to `batch_size=64`. Callers pass only threads: `shared/retrieval.py:1372` and `reports/replay-scratch/cache.py:71`. Batch 16 already breaks 4 GB.
2. **Reranker input limit is 1024 tokens, not 512.** The probe read `limit: 1024` from the model's tokenizer. Longer inputs cost much more memory.
3. **Unsafe embedder defaults.** `code-models/models.py:80` sets limit 8192 and `code-models/embed.py:34` sets a budget of 16384. The budget counts tokens in a straight line, but memory grows with the square of length. DEVIATIONS.md ties the three 12.5 GB kills to the 8192 limit: two runs used it on purpose, and one used it because of a bug. Runs only stay safe when the caller passes `--limit 2048 --budget 8192`.
4. **Two heavy runs at once.** Both lanes ran a model at the same time. The memory checks (`code-models/run_r7.sh:128-134`, `replay-scratch/cache.py:107-117`) check free memory once at the start, so both pass together.
5. **Weak or missing caps.** `code-models/chain_6d_r7.sh:112` runs the reranker with a 24 GB cap and swap allowed. `run_r7.sh:139` runs `nocap` commands with no cap at all.
6. **Memory is never given back.** ONNX's memory pool keeps the biggest peak for as long as the process lives.
7. **Whole files in memory (small today).** `replay-scratch/score_need.py:17` reads the whole need file (up to 27 MB). `code-models/store.py:37` loads every vector, and `store.py:68` copies them all again to save. `retrieval.py:470-472` and `:94-95` load whole JSON files. All this costs about 60 MB today, so it did not cause the crash. It still breaks the stream-in-chunks rule for the free server.

## Server fit (1 GB and 2 GB free server)

- The 6d reranker (jina-reranker-v2-base-multilingual) does not fit at all: loading it alone takes 1.93 GB.
- The embedder fits 2 GB only with inputs capped near 1024 tokens; 1 GB does not fit.
- Only 68 of 13,936 passages are over 512 tokens and 3 are over 2048 (run-1 facts.json).

## Fix plan (lab code only, never the app code)

| # | Fix | Where | Proof |
|---|---|---|---|
| F1 | Reranker batch 64 becomes 1: same speed, lowest memory (2.19 GB). | wrapper_r7.py patches the scorer's batch; cache.py passes `batch_size=1` | Rescore 20 saved pairs; they must match within 1e-4 and saved 6d ranks must not change |
| F2 | Safe embedder defaults: limit 2048 and budget 8192 become the defaults, not just flags. | models.py:80, embed.py:34 (lab files) | Existing embed tests pass; facts show the same settings |
| F3 | Only one heavy model process on the machine at a time. | `flock .../reports/heavy-model.lock` around every embed or rerank | Two runs started together run one after the other |
| F4 | Every heavy process gets a hard 6 GB cap with no swap. | chain_6d_r7.sh:112, run_r7.sh:139, replay drivers | Cap shows in the systemd scope; a kill stops cleanly with `BLOCKED memory` |
| F5 | Turn off the ONNX memory pool so memory comes back after each batch. | same patch as F1 | Kept memory after scoring drops (2.61 GB, down from 3.71 GB, at batch 8) |
| F6 | Stream need files and score files line by line; never hold all rows. | score_need.py:17, cache.py:53-55 | Peak memory is the same whether a need file is 3 MB or 27 MB |

Not in this plan: picking a smaller reranker for the free server. That changes results, so it needs its own decision.
