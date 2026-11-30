# REPORT qf-p4-lab-swap: a code-aware reranker in place of jina v2 on the saved 6-base pools

STATUS: DONE (gte-6d measured, keep 6d; qwen-6d BLOCKED time qwen-6d 227)

Brief: `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/qf-p4-lab-swap.md`. Lab only; the app was not touched. Lane folder: `P4/rerankers/`.

## 0. Experiment proposal (pre-registered 2026-11-21, before any measured run) and the dev verdict

### Proposal

- Tier: 0 (probe), as every round-6 and round-7 step. A keep is a measurement, not a ship decision.
- Question (owner, 2026-11-21): does a code-aware reranker beat jina v2 on the same pools?
- H1: swapping the reranker lifts dev strict span-hit@5 of `6d` (99/120). H0: fewer than 6 fixes, any loss, or fixes in fewer than 3 languages, in either run ("keep 6d").
- The one change per arm: the reranker. Same 6-base top-50 pools, same input text per (question, chunk) as `6d`, same questions, same scorer, same top-5 cut.
- Pools: dev + held-out from `shared/data/runs/20261119-181439-p4-r6-base/run-<n>/6-base.json`. The GitHub 40 pools come from `20261120-152608-p4-r7-bge-gate/run-<n>/6-base.json`, because the r6-base run holds no GitHub questions. That run's 160 dev + held-out pools equal r6-base's in both runs (160/160, all 50; `rerankers/logs/gate.out`).
- FALLBACK:SOURCE r6-base GitHub pools→bge-gate 6-base GitHub pools because r6-base has no GitHub set; same stack, 160/160 equal.
- Arms:
  - `gte-6d`: `Alibaba-NLP/gte-reranker-modernbert-base`, revision f7481e6055501a30fb19d090657df9ec1f79ab2c, `model.safetensors` sha256 13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31. Score = raw logit, as the card's transformers example (`cards/Alibaba-NLP--gte-reranker-modernbert-base.md:68-69`).
  - `qwen-6d`: `Qwen/Qwen3-Reranker-0.6B`, revision e61197ed45024b0ed8a2d74b80b4d909f1255473, `model.safetensors` sha256 27cd75a405b9c1b46b59abfd88aaa209e6fed2a1972cde9b70e7659537c5e65b. Score = P(yes) over [no, yes] at the last position, with the card's prefix, suffix and template (`cards/Qwen--Qwen3-Reranker-0.6B.md:110-149`).
  - Qwen instruction, fixed: `Given a question about a codebase, retrieve the code that answers it`. No instruction search.
- Runtime: neither model is in fastembed 0.9.1's reranker list, so both run in `transformers` 4.57.6, torch 2.9.1+cpu, fp32, in `P4/rerankers/.venv` (uv).
- FALLBACK:RUNTIME sentence-transformers CrossEncoder (gte)→transformers AutoModelForSequenceClassification because the card defines the raw-logit score on that path, and sentence-transformers 5.7 adds its own activation; both arms now share one runtime.
- Input length: each model's own max length, 8192 tokens. Counted over all 10,000 pairs (`rerankers/logs/lengths.out`): gte inputs over 1024 / 2048 / 8192 tokens = 4 / 1 / 0; Qwen (prompt included) = 1 / 1 / 0. So no input is cut.
- Batch 4 for both arms, pairs of one question in pool order. Threads 8 for full runs, 2 for the Space trial. ONNX memory pool: not applicable (torch).
- Runs: 2. Run 1 scores all 10,000 pairs (200 questions x 50). Run 2 re-scores a seeded sample of 500 pairs (seed 20261121) and re-sorts all 200 questions with those scores laid over run 1. The runs match only if max abs diff ≤ 1e-4. Offline: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and a socket guard counts `network_calls`.
- Keep rule, fixed now (`rerankers/keeprule.py`): vs `6d` on dev strict span-hit@5, in both runs, at least 6 fixes, 0 losses, fixes in at least 3 languages. Otherwise "keep 6d".
- Held-out 40 and GitHub 40 are scored beside every dev number and never decide or tune anything. The dev verdict is written below before they are read.
- Secondary rows (no verdict): G-B re-sort (6r2 + containment collapse) with the new scores, only if the replay code imports read only with the score cache swapped.
- Time rule: an arm whose projected lab time pushes the lane past 3 hours is `BLOCKED time <arm> <minutes>`, a row with no verdict.
- Experiment folders: `shared/data/runs/20261121-082311-p4-lab-gte-6d`, `shared/data/runs/20261121-082311-p4-lab-qwen-6d` (from `new_run_dir.py`). `stimulus_diff.py --manifest` exit 0: only `reranker` differs across `6d`, `gte-6d`, `qwen-6d` (`.../stimulus_diff.out`).
- Approval: the owner's go on the brief counts as approval (brief `:83`).

### Dev verdict

Written 2026-11-21 at 14:40, from `summarize.py --dev-only` alone (`rerankers/logs/summary-dev.md`); held-out and GitHub numbers were not opened yet.

- `gte-6d`: **keep 6d**. The keep rule fails in both runs.
  - Dev strict span-hit@5 is 101/120 against 99/120 for `6d`, the same in both runs.
  - 5 fixes in 3 languages: `R4-python-15`, `R5-python-02`, `R4-typescript-10`, `R4-tsx-07`, `R4-tsx-09`.
  - 3 losses: `R4-typescript-12`, `R5-typescript-04`, `R5-python-08`.
  - The bar is 6 fixes, 0 losses, 3 languages; gte misses on fixes (5) and on losses (3).
- `qwen-6d`: **BLOCKED time qwen-6d 227**, a row with no verdict. Its run 1 alone projects to 213 min at 8 threads (section 2).
- This is a no-keep measurement, not a ship decision.

## 1. Result

- Changed: new lane `P4/rerankers/` scores 10,000 pairs with gte and compares to `6d` (`rerankers/summarize.py:1`).
- Verified: gte dev 101/120, held-out 28/40, GitHub 28/40, 2 runs match, 0 network calls (section 4).
- Blocker: gte fails the keep rule (5 fixes, 3 losses); Qwen is `BLOCKED time qwen-6d 227` (section 2).
- Next: re-run Qwen alone with a 4-hour budget, or as ONNX int8, before judging it.

## 2. Setup

| file (imported read only, or read) | sha256 |
|---|---|
| `shared/retrieval.py` | f5d09745d27163f630bc59549c013295cc6b6574a55ea15a80e7e69bcfdd4795 |
| `shared/rerank.py` | 68a650e79e13de72c727020c2d38e5b7a3914be1d6759798c5f07696a9185920 |
| `shared/bm25.py` (G-B secondary, via the replay's `lib.py`) | c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7827 |
| `shared/queries-r5.json` | c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5 |
| `shared/queries-r6-heldout.json` | 7a5aee2ba2132b673017fa9c3c593950878224b58cb30c5d354718800962b5eb |
| `shared/queries-r7-github.json` | b85237298afcc0f82c23081699ea86240a63b03df7ac5b742d33321291d095e4 |
| `shared/data/r4-chunks-line-windows+name.json` | f8868e262dbb769c481c6bb611255b7b0977973d5b8fa663a6d13b210d201f44 |
| `shared/data/r4-chunks-baseline.json` | 0085661be2fc12b6900af82e857e0218ab179336b1b4c2f29908e22a0bfe8008 |
| `replay-scratch/scores-70ee21e7ff95.jsonl` (Gate) | dcc89e6e70abb4b9a48b643f700ad58d028cdd65b18f9195fdce89bb05ee17b5 |

The retrieval.py, rerank.py and bm25.py hashes equal the model-1 lane's gate table (`P4-r7-model1.md:47-49`), so the shared code is unchanged since 2026-11-20.

- Models (downloaded in setup only, `rerankers/download.py`, pins in `rerankers/logs/download.json`); each scorer checks the weight sha256 before it loads:
  - `Alibaba-NLP/gte-reranker-modernbert-base` revision f7481e6055501a30fb19d090657df9ec1f79ab2c, `model.safetensors` 13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31.
  - `Qwen/Qwen3-Reranker-0.6B` revision e61197ed45024b0ed8a2d74b80b4d909f1255473, `model.safetensors` 27cd75a405b9c1b46b59abfd88aaa209e6fed2a1972cde9b70e7659537c5e65b.
- Card quotes, gte (`rerankers/cards/Alibaba-NLP--gte-reranker-modernbert-base.md`):
  - `:2` "license: apache-2.0".
  - `:28` "Max Input Length: 8192 tokens".
  - `:68-69` "inputs = tokenizer(pairs, padding=True, truncation=True, return_tensors='pt', max_length=512)" and "scores = model(**inputs, return_dict=True).logits.view(-1, ).float()". The score is that raw logit. The card's example caps at 512; this lane uses the card's stated max of 8192, as the brief asks.
  - No query prefix or instruction is named, so none is used.
- Card quotes, Qwen3 (`rerankers/cards/Qwen--Qwen3-Reranker-0.6B.md`):
  - `:2` "license: apache-2.0".
  - `:113` `"<Instruct>: {instruction}\n<Query>: {query}\n<Document>: {doc}"`.
  - `:146-147` the prefix `<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be \"yes\" or \"no\".<|im_end|>\n<|im_start|>user\n` and the suffix `<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n`.
  - `:130-135` the score: "batch_scores = model(**inputs).logits[:, -1, :]", then `log_softmax` over `[false_vector, true_vector]` and ".exp()" of the yes column.
  - `:118-119` "truncation='longest_first'", "max_length=max_length - len(prefix_tokens) - len(suffix_tokens)"; `:138` "padding_side='left'"; `:144` "max_length = 8192".
  - Instruction used: `Given a question about a codebase, retrieve the code that answers it` (brief, fixed).
- Versions: lane `.venv` has torch 2.9.1+cpu, transformers 4.57.6, tokenizers 0.22.2, numpy 2.4.6, pytest 9.2.0. `.venv-app` has fastembed 0.9.1, onnxruntime 1.32.0, pytest 9.2.0.
- Threads: `torch.set_num_threads(8)` and `OMP_NUM_THREADS=8` for full runs, pinned to CPUs 2-9 (`run_heavy.sh`), 2 threads on CPUs 0,1 for the Space shape. Every heavy process ran under `systemd-run --user --scope -p MemoryMax=16G -p MemorySwapMax=0` after a `MemAvailable` ≥ 20 GB check.

### Run safety

- Trial samples (`rerankers/trial_sample.py`, seed 20261121): 100 pairs stratified by each model's own token length (10 deciles x 10), plus always the 64 longest. That is 164 pairs per arm; the 64 longest start at 640 tokens (gte) and 608 (Qwen). Trial folders `shared/data/runs/20261121-134921-p4-lab-trial-{space,lab,drill}` are never scored.
- Projection rule (`trial_report.py`): seconds per trial token x all 10,000 pairs' tokens x 1.2 ("by tokens"). The plain per-pair mean x 10,000 x 1.2 ("by pairs") over-weights long inputs, because the sample holds the 64 longest, so it is an upper bound.

| measurement | shape | pairs | seconds | s / pair | peak RSS | projection, 10,000 pairs x1.2 | s / question (50 pairs) |
|---|---|---|---|---|---|---|---|
| gte trial | Space: 2 threads, CPUs 0,1, 16G, no swap | 164 | 140.3 | 0.856 | 1315 MB | 7,013 s by tokens (10,267 by pairs) | 35.1 projected |
| gte trial | lab: 8 threads, CPUs 2-9 | 164 | 55.7 | 0.340 | 1328 MB | 2,785 s = 46 min by tokens (4,077 by pairs) | 13.9 projected |
| gte, one median question (`R6-javascript-07`, 17,836 tokens) | Space | 50 | 56.8 | 1.14 | 1081 MB | - | **56.8 measured** |
| Qwen trial | lab: 8 threads, CPUs 2-9 | 106 of 164 (stopped) | 146 | 1.38 | not printed (stopped) | **12,769 s = 213 min by tokens** | 63.8 projected |
| Qwen, one median question | Space | 50 | 286.2 | 5.72 | 4893 MB | - | **286.2 measured** |

- The Qwen lab trial was stopped by the lane at 106 of 164 pairs, with exit 143, because its projection was already decisive. Its run 1 alone projects to 213 min at 8 threads, so run 1 plus run 2 is about 227 min, against a 3-hour lane. Hence `BLOCKED time qwen-6d 227`, a row with no verdict (section 4).
- The one-question Space timings ran while the other P4 lanes held the load average near 40 on 32 CPUs, so they read high. Even the lowest gte figure (13.9 s projected at 8 threads) is far over the 3 s Space bar.
- Threads 2 vs 8, the same 164 gte trial pairs: max abs diff 2.98e-06, the same keys (`logs/threads-2v8-gte.out`).
- Power-cut drill (`drill.sh`, `drill_check.py`), gte at 8 threads:
  - `kill -9` after `PROGRESS done=2 total=164` gave exit 137, with 3 lines on disk. Half a JSON line was then appended to the cache, and the log files were renamed `.crash`.
  - On resume, the loader printed `cache: skipped torn last line 4` and `2 cached, 162 to score of 164`. The resume exited 0.
  - The resumed cache equals the uninterrupted lab trial: 164 vs 164 keys, max abs diff 0.0, **PASS** (exit 0).
- Proof of life: every scorer writes `<log>.pid` (pid + field 22), `PROGRESS phase=load`, then a `PROGRESS done=` line per question plus a 30 s heartbeat, `TIME` lines, `PEAK rss_mb=`, `NETWORK calls=`, and `<log>.exit` through the `run_heavy.sh` trap.
  - `code-models/lane_probe.py <log> --window 60` said `STALLED pid 1434068 done 200->200` once on gte run 1. One question (50 pairs) took more than 60 s under the shared load, and `done` moves once per question.
  - With `--window 150` it said `RUNNING pid 1434068 done 200->400` (`rerankers/logs/probe.out`). Finer progress lines (one per batch) are a fix for later; DEFER:P4-SWAP-01.

## 3. Gate

Command: `cd P4/rerankers && ../.venv-app/bin/python -B build_pairs.py` → exit 0, `GATE PASS` (`rerankers/logs/gate.out`).

- The replay's jina cache `scores-70ee21e7ff95.jsonl` was re-sorted through this lane's code path (`evallane.resort` → `shared/rerank.py` `rerank_saved`). It gives the saved `6d` order (all 50 per question) for 160/160 questions against both `6d-3/run-1` and `run-2`. Both give dev 99/120 and held-out 23/40.
- Every one of the 8,000 dev + held-out (question, chunk) inputs this lane sends is in that cache by sha256 of its text (0 missing). So the input text per pair equals the text `6d` was scored on.
- Pools: the bge-gate 6-base pools equal r6-base on all 160 dev + held-out questions, in both runs (160/160, all 50). Run-1 pools equal run-2 pools for all 200 questions (0 differ).
- `pairs.jsonl` holds 10,000 pairs (200 questions x 50).
- G-B secondary check: `gb.py jina x --jina` re-ran the replay's G-B rows on its own cache and reproduced `P4-r7-replay.md:10` (6r2 102/120 and 24/40; +I1 103/120 and 26/40, 4 fixes, 0 losses; `rerankers/logs/gb-jina-check.out`).

## 4. Arms

Folders: G = `shared/data/runs/20261121-082311-p4-lab-gte-6d`, Q = `shared/data/runs/20261121-082311-p4-lab-qwen-6d`. Run JSONs: `G/run-1/gte-6d.json`, `G/run-2/gte-6d.json` (written once by `os.link`). Tables come from `../.venv-app/bin/python -B summarize.py G` → exit 0 (`rerankers/logs/summary-full.md`).

### gte-6d

Commands (each exit 0, from `P4/rerankers`):
- Run 1: `CPUS=2-9 ./run_heavy.sh G/logs/score-run1.log cap swap-gte-run1 .venv/bin/python -B score.py score --arm gte-6d --cache-dir G --threads 8 --batch 4` → `DONE scored=10000 s=2524.4`, `PEAK rss_mb=1605`, `NETWORK calls=0`.
- Run 2: the same with `--select data/select-run2.jsonl --run 2 --label run2` → `DONE scored=500 s=82.26`, `PEAK rss_mb=1158`, `NETWORK calls=0`.
- `evaluate.py --arm gte-6d --n 1|2 ...` wrote both run JSONs, each with `network_calls 0`.

| set | gte strict@5 | 6d strict@5 | with-alternates | unit-hit@5 | near@10 | span recall@50 | per language hit@5 (py/js/ts/tsx) |
|---|---|---|---|---|---|---|---|
| dev (runs 1 and 2 equal) | **101/120** | 99/120 | 104 (6d 103) | 105 (6d 104) | 104 (6d 101) | 109 | 28/26/23/24 |
| held-out (equal) | **28/40** | 23/40 | 28 | 29 (6d 23) | 31 (6d 25) | 32 | 10/7/6/5 |
| GitHub (equal) | **28/40** | 28/40 | 28 | 24 | 30 | 32 | 10/8/6/4 |

- 6d's unit-hit@5 and near@10 come from `P4-r7-replay.md:20`. Recall@50 is the pool's, the same for every arm by design.
- 2-run match: 500 pairs re-scored over 183 questions (seed 20261121, `data/select-run2.jsonl`), max abs diff 2.24e-06 ≤ 1e-4, **match**. The run-1 and run-2 orders are equal for all 200 questions (all 50).
- Keep rule (both runs the same): 5 fixes in 3 languages, 3 losses → **keep 6d**.

Flip table vs `6d` (runs 1 and 2 equal):

| set | fixed (6d miss → gte hit) | regressed (6d hit → gte miss) |
|---|---|---|
| dev | 5: R4-python-15, R4-tsx-07, R4-tsx-09, R4-typescript-10, R5-python-02 | 3: R4-typescript-12, R5-python-08, R5-typescript-04 |
| held-out | 6: R6-python-02, R6-tsx-04, R6-tsx-08, R6-typescript-03, R6-typescript-05, R6-typescript-06 | 1: R6-typescript-01 |
| GitHub | 1: R7-javascript-03 | 1: R7-javascript-01 |

P3 and P7 ids (`ADHD-p4-rank-bias.md:133,137`; strict span rank in the top 10, 6d → gte, run 1; "none" means not in the top 10):

| id | problem | 6d | gte |
|---|---|---|---|
| R4-tsx-09 (dev) | P3 | 6 | **1** |
| R5-javascript-04 (dev) | P3 | none | 7 |
| R6-python-02 (held-out) | P3 | none | **1** |
| R6-tsx-02 (held-out) | P3 | none | none |
| R6-typescript-03 (held-out) | P3, P7 | none | **1** |
| R4-python-15 (dev) | P7 | 7 | **2** |
| R5-typescript-07 (dev) | P7 | none | none |
| R6-javascript-06 (held-out) | P7 | 7 | 6 |

- Memory: peak RSS 1605 MB (run 1), 1158 MB (run 2), 1233 MB (G-B scoring), 1315 MB (Space trial). All fit 16 GB with a wide margin.
- Seconds per question (50 pairs):
  - 2 threads: 56.8 s measured (one median question, Space shape), so **too slow for Space**.
  - 8 threads: 12.6 s mean in run 1 (2524.4 s / 200), while other lanes held the load average near 20-40.
- Tried and learned: gte reads code better on new questions (held-out +5) but reshuffles near ties both ways, so dev gains are offset by 3 losses.
  - Two of those losses, R5-typescript-04 and R6-typescript-01, were fragile `6d` hits among locale lookalikes (`ADHD-p4-rank-bias.md:119,123`).

Secondary G-B rows (no verdict; run-1 scores; `gb.py gte-6d <run-1 cache>,<gb cache>` → exit 0, `rerankers/logs/gb-gte.out`). The 1,879 extra sibling and slice pairs were scored into `G/scores-gte-6d-gb-4d192fe85064.jsonl` (`PEAK rss_mb=1233`, `NETWORK calls=0`):

| row (cumulative, as in `P4-r7-replay.md:10`) | dev strict@5 | held-out | dev fixes vs 6d | dev losses vs 6d |
|---|---|---|---|---|
| gte 6r2 | 105/120 | 29/40 | 9 | 3 (R4-typescript-12, R5-python-08, R5-typescript-04) |
| + I9 T=3 | 105/120 | 29/40 | 9 | 3 |
| + I12 h=0 | 103/120 | 30/40 | 8 | 4 (+R4-python-12) |
| + I1 containment collapse (G-B) | 103/120 | 30/40 | 8 | 4 |
| jina G-B, for reference | 103/120 | 26/40 | 4 | 0 |

- With gte, sibling expansion (6r2) adds 4 pool fixes (R4-python-14, R5-tsx-03, R5-tsx-09, R5-typescript-10), but the 3 gte losses stay.
- The slice and collapse steps cost 2 dev points with gte, unlike with jina.

### qwen-6d

**BLOCKED time qwen-6d 227**: a row with no verdict and no measured runs.

- Why: the 8-thread lab trial ran 1.38 s per pair (106 of 164 pairs, then the lane stopped it). That projects run 1 to 12,769 s = 213 min at a 20% margin, plus about 14 min for run 2. The total is over the 3-hour lane budget on its own, before gte.
- Memory: peak RSS 4893 MB on one median question at 2 threads. It fits 16 GB.
- Seconds per question at 2 threads: 286.2 s measured, so **too slow for Space**. At 8 threads: 63.8 s projected from the trial (it holds the 64 longest inputs, so it reads high).
- `Q/` holds only `manifest.json` and `stimulus_diff.out`; no score file exists.
- Tried and learned: a 0.6B decoder reranker in fp32 on CPU costs about 4-5x gte per pair. On a 2-vCPU Space it needs about 5 minutes per question, so its quality question only matters with a faster runtime.

## 5. Summary

| arm | dev strict@5 | with-alternates | held-out | GitHub | unit-hit@5 | recall@50 | peak RSS | s / question, 2 threads | verdict |
|---|---|---|---|---|---|---|---|---|---|
| `6d` (jina v2, baseline) | 99/120 | 103 | 23/40 | 28/40 | 104 | 109 | - | - | baseline |
| `gte-6d` | 101/120 | 104 | 28/40 | 28/40 | 105 | 109 | 1605 MB | 56.8 (too slow for Space) | **keep 6d** (5 fixes, 3 losses) |
| `qwen-6d` | - | - | - | - | - | - | 4893 MB | 286.2 (too slow for Space) | **BLOCKED time qwen-6d 227** (no verdict) |
| gte G-B (secondary) | 103/120 | - | 30/40 | - | - | - | 1233 MB | - | no verdict |

## 6. Tests

Commands (both exit 0):
- `cd P4/rerankers && PYTHONDONTWRITEBYTECODE=1 ../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_lane.py` → `11 passed`, exit 0 (`logs/tests-lane.out`).
- `cd P4/rerankers && PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider test_scoring.py` → `3 passed`, exit 0 (`logs/tests-scoring.out`).

No test loads a real model or tokenizer. Every case is tagged `# new`. The red lines are in `rerankers/logs/tdd.log`.

### Test Rigor Check

| test | group | node id | the break it catches | first red line |
|---|---|---|---|---|
| torn last line skipped | bad | `test_lane.py::TestScoreCache::test_bad_torn_last_line_is_skipped_not_parsed_and_the_next_append_stays_whole` | a torn last line is parsed or kept, or the next append glues onto it | `test_lane.py:23: ModuleNotFoundError` (scorecache missing) |
| other settings never reused | bad | `test_lane.py::TestScoreCache::test_bad_a_cache_written_under_other_settings_is_never_reused` | a cache from other settings is read as this arm's | green on its first run (the check came with test 1's code, a TDD slip); break proof with the check off: `Failed: DID NOT RAISE SettingsMismatch` |
| resume scores only missing pairs | middle | `test_lane.py::TestScoreCache::test_a_resume_scores_only_the_pairs_the_cache_lacks_in_pair_order` | a resume re-scores cached pairs or drops new ones | `ImportError: cannot import name 'todo'` |
| 6 fixes, 3 languages, 0 losses keeps | middle | `test_lane.py::TestKeepRule::test_six_fixes_in_three_languages_and_no_loss_in_both_runs_keeps_the_arm` | a passing arm is not kept, or fixes are counted wrong | `ModuleNotFoundError: No module named 'keeprule'` |
| 6 fixes in 2 languages | edge | `test_lane.py::TestKeepRule::test_edge_six_fixes_in_only_two_languages_keeps_6d` | the language bar is missing | `AssertionError: assert 'keep gte-6d' == 'keep 6d'` |
| 9 fixes, 1 loss | edge | `test_lane.py::TestKeepRule::test_edge_nine_fixes_with_one_loss_keeps_6d` | the loss bar is missing | `AssertionError: assert 'keep gte-6d' == 'keep 6d'` |
| run 1 passes, run 2 fails | edge | `test_lane.py::TestKeepRule::test_edge_run_one_passes_and_run_two_fails_keeps_6d` | only one run decides | `AssertionError: assert 'keep qwen-6d' == 'keep 6d'` |
| 5 fixes | edge | `test_lane.py::TestKeepRule::test_edge_five_fixes_in_three_languages_keeps_6d` | the fixes bar is 5, not 6 | green on its first run (the bar came with the middle test); break proof with `KEEP_FIXES = 5`: `AssertionError: assert 'keep gte-6d' == 'keep 6d'` |
| re-sort best first, stable ties | middle | `test_lane.py::TestResort::test_pool_is_resorted_best_score_first_and_ties_keep_the_pool_order` | the order is reversed, or ties do not keep the pool order | `ModuleNotFoundError: No module named 'evallane'` |
| every-query-a-hit turns red | bad | `test_lane.py::TestResort::test_bad_a_hit_count_that_marks_every_query_a_hit_turns_red` | a hit count that marks a rank-6 answer, or every question, a hit | `ImportError: cannot import name 'hits5'` |
| run-2 match at 1e-4 | middle | `test_lane.py::TestTwoRuns::test_run_two_matches_only_when_every_rescored_pair_is_within_1e_4` | a looser tolerance, or the smallest diff used instead of the largest | `ImportError: cannot import name 'runs_match'` |
| Qwen yes probability | middle | `test_scoring.py::TestQwen::test_score_is_the_yes_probability_over_yes_and_no_at_the_last_position` | yes and no swapped, or the wrong position read | `ModuleNotFoundError: No module named 'scoring'` |
| Qwen card prompt | middle | `test_scoring.py::TestQwen::test_prompt_follows_the_card_template_with_the_fixed_code_instruction` | the template or the instruction drifts from the card and the brief | `ImportError: cannot import name 'QWEN_INSTRUCTION'` |
| gte raw logits | middle | `test_scoring.py::TestGte::test_scores_are_the_raw_logits_in_input_order_from_query_first_pairs_in_batches` | a reversed pair, a 512 cap, a sigmoid, or the wrong batch split | `ImportError: cannot import name 'GteScorer'` |

Group counts: middle 7 (one per new path: resume, keep rule, re-sort, run-2 match, Qwen score, Qwen prompt, gte score), edge 4, bad 3. These are the brief's lists (`qf-p4-lab-swap.md:76-78`).

### Mutation Check

Command: `cd P4/rerankers && .venv/bin/python -B mutate.py` → exit 0, `survived or skipped: 0` (`logs/mutate.out`). Each mutation is applied in place, the suite runs, and then the file is restored and its sha256 checked.

| mutation | file | caught by |
|---|---|---|
| torn last line made fatal | `scorecache.py` | torn-last-line test |
| torn tail not cut off | `scorecache.py` | torn-last-line test |
| settings check off | `scorecache.py` | other-settings test |
| resume re-scores all | `scorecache.py` | resume test |
| fixes bar 5 | `keeprule.py` | 5-fix edge, run-2-fails edge |
| languages bar 2 | `keeprule.py` | 2-language edge |
| losses ignored | `keeprule.py` | 1-loss edge |
| run 1 only | `keeprule.py` | run-2-fails edge |
| fixes and losses swapped | `keeprule.py` | middle keep test, 2-language, run-2-fails and 5-fix edges |
| match tolerance 1e-3 | `keeprule.py` | run-2 match test |
| match uses the smallest diff | `keeprule.py` | run-2 match test |
| re-sort worst first | `evallane.py` | re-sort test, every-hit test |
| hit cut at 6 (past `in_top5`) | `evallane.py` | every-hit test |
| every question a hit | `evallane.py` | every-hit test |
| yes and no swapped | `scoring.py` | Qwen score test |
| first position read | `scoring.py` | Qwen score test |
| prompt lines joined | `scoring.py` | Qwen prompt test |
| gte cut at 512 | `scoring.py` | gte test |
| gte pair reversed | `scoring.py` | gte test |
| gte sigmoid added | `scoring.py` | gte test |

- One more mutation, `k=10` inside `in_top5`, is equivalent: `in_top5` drops ranks over 5, so behaviour is unchanged. It was replaced by the "hit cut at 6" row.
- Not covered by a unit test: the Qwen scorer's batching and padding (`QwenScorer.__call__`), because a fake tokenizer would only test the mock. The real path ran in the trial.

## 7. Gap to 114

- The best arm by strict dev is `gte-6d` at 101/120, which is 13 short of 114. The best secondary row, gte 6r2, reaches 105/120 but keeps 3 losses; it is 9 short.
- Problems it touched (`ADHD-p4-rank-bias.md:129-139`):
  - P2 crowding: R4-tsx-07; held-out R6-tsx-04, R6-tsx-08.
  - P3 shared words: R4-tsx-09; held-out R6-python-02, R6-typescript-03.
  - P4 R4-typescript-10, P5 held-out R6-typescript-05, P6 R5-python-02, P7 R4-python-15, P8 R6-typescript-06.
- Not touched: P1 (answer outside the pool), which a reranker cannot reach. Only the 6r2 sibling rows reach those questions (R4-python-14, R5-tsx-03, R5-tsx-09).
- New harm: P8 near ties now break against 3 dev hits, and 2 of them are P5 locale lookalikes.
- Reaching 114 needs pool work for P1, plus a reranker that fixes ties without breaking them; the reranker alone moves +2.

NEXT: owner decides whether qwen-6d gets its own 4-hour lane (or an ONNX int8 runtime) before any verdict
REPORT COMPLETE
