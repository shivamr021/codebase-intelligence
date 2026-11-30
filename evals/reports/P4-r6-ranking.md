# REPORT qf-proto-p4-r6

STATUS: DONE. Final stack `6-base` + `6d`. Decision: propose (section 10).

## 0. Experiment proposal

- `RDB/PROPOSAL.md`, tier 0 (probe), written before the first measured run of round 6. The owner's go of 2026-11-19 counts as approval.
- It restates the QAD19 keep rule and decision rule word for word, with the 0.0167 bar for `6b`-`6d`.
- Gates per step: `new_run_dir.py` exit 0, `stimulus_diff.py` exit 0, both query files' sha256 checked inside every run, and `code.sha256` written before the runs.

## 1. Result

- The kept stack, `6-base` plus the jina v2 reranker (`6d`), finds 99 of 120 answers, up from 88.
- On the 40 unseen held-out questions it finds 23, up from 19, so the gain is not overfitting.
- Both miss fixes helped, `6r2` most (102, no losses), but neither cleared the keep rule.
- Still 15 short of the 114 target: 18 search faults, 2 vague questions and 1 wrong answer span remain.

Root: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/`. Run folders under `shared/data/runs/`:
- RD0 = `20261119-172223-p4-r6-heldout` (step 6-0: held-out set, model downloads).
- RDB = `20261119-181439-p4-r6-base` (step 6-base).
- RD6 = `20261119-161930-p4-r5-arms` (round 5's saved runs).
- RDA `20261119-183218-p4-r6-6a`, RDBb `20261119-185340-p4-r6-6b`, RDC `20261119-190131-p4-r6-6c`, RDAA `20261120-102335-p4-r6-6a-all`, RDC2 `20261120-103016-p4-r6-6c-2k`, RDD `20261120-103916-p4-r6-6d-3`, RDR1 `20261120-111844-p4-r6-6r1`, RDR2 `20261120-115839-p4-r6-6r2`.

## 2. Re-check of the orchestrator's round 5 miss counts

My recount (scratch script `recheck_r5.py`) ran on `RD6/run-1/hybrid.json` and on `RD6/run-2/hybrid.json`, exit 0 both times. Both runs printed the same numbers, and all of them match the brief:

| Count | Brief | Recount |
|---|---|---|
| strict span-hit@5 misses | 32 | 32 |
| TypeScript + TSX misses | 22 | 22 |
| misses whose unit name is `anonymous` | 16 | 16 |
| misses with the gold file in the top 5 | 19 | 19 |
| misses with the gold unit in the top 5 | 9 | 9 |
| answer rank 1 / 2-5 / 6-10 / not in top 10 | 51 / 37 / 9 / 23 | 51 / 37 / 9 / 23 |

- Every query saved exactly 10 pieces, so ranks 11-50 were unknown, as the brief says.
- Before the freeze I read only these counts, not the individual misses.

## 3. Queries, models, packages, app HEAD

- `shared/queries-r5.json`: unchanged, sha256 `c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5`.
- `shared/queries-r6-heldout.json`: 40 queries, 10 per language, 5 inside and 5 past 512.
  - sha256 `7a5aee2ba2132b673017fa9c3c593950878224b58cb30c5d354718800962b5eb` (`RD0/queries-r6-heldout.sha256`). Frozen 2026-11-19 22:54:49 and made read-only. Every measured run checks it (`run_r6` calls `check_queries`).
  - Units come from the round 4 seeded draw (`retrieval.pick_units`, seed 20261119). Every unit already in `queries-r5.json` is skipped, and the next 10 per language are taken in draw order.
  - Positions are shuffled with `random.Random('20261119:r6:<language>')`. A past slot needs 3 or more code lines past the limit (`RD0/pick_r6.py`).
  - I wrote the questions from each unit's code only (`RD0/spans.json`). `RD0/build_heldout.py` checked every span and exited 0:
    - Each span is inside its unit.
    - Each inside span fits in 512 tokens and ends by the app chunk's read end. Each past span starts after both.
  - Questions copying more than one answer identifier: 0. Questions sharing any identifier: 0 (`bm25.shared_identifiers`).
  - 15 of the 40 units are named `anonymous` by the app.
- Models, downloaded before any measured run (`RD0/models.txt`; `RD0/download.log`, exit 0):

| Model | Revision | `onnx/model.onnx` sha256 | Bytes |
|---|---|---|---|
| `Xenova/ms-marco-MiniLM-L-6-v2` | `a09144355adeed5f58c8ed011d209bf8ee5a1fec` | `c623d0bcb99f4622beb413eaef00cfbe5db20df9f1dd982da4b4f26022881870` | 90992115 |
| `jinaai/jina-reranker-v1-turbo-en` | `b8c14f4e723d9e0aab4732a7b7b93741eeeb77c2` | `c1296c66c119de645fa9cdee536d8637740efe85224cfa270281e50f213aa565` | 151296975 |
| `jinaai/jina-reranker-v2-base-multilingual` | `9cfeff2df7d40d1b78e75e5e9cebec92a99813c9` | `0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012` | 1114040223 |
| `jinaai/jina-embeddings-v2-base-code` | `516f4baf13dec4ddddda8631e019b5737c8bc250` | `63363fc178428b74620c6f3780cbc7191883fa5c7f84c0945c45eb5c4256733b` | 641517466 |

- The code model is downloaded but not run by this lane (step `6e` was dropped on 2026-11-19; the code-model lane runs it).
- The fastembed 0.9.1 list gives `jinaai/jina-reranker-v2-base-multilingual` the license `cc-by-nc-4.0` (non-commercial). That matters only if `6d` is kept and proposed for the app.
- Embedding model (unchanged from round 5): `Qdrant/bge-small-en-v1.5-onnx-Q` revision `aa8f8b060edb`, sha256 `51f1bd0a…`.
- Packages (`.venv-app`): fastembed 0.9.1, onnxruntime 1.32.0, tokenizers 0.23.3, numpy 2.4.6, rank-bm25 0.2.2, tree-sitter 0.21.3 (javascript 0.21.3, typescript 0.21.2, python 0.21.0), rich 15.0.0, pytest 9.2.0.
- App HEAD: `85d985a596b2` (`fix(embeddings): QAD17 chunk ID key and React test-file suffixes`). I only read it. `_app_chunk_id` still reads `8626c8b64d69`.
- How the app names units (graph lookup, then read): `core/ingestion/chunker.py:165-189` `_extract_name` takes the first direct child of type `identifier`, `property_identifier` or `type_identifier`, else `"anonymous"`. The unit node types are at `core/ingestion/chunker.py:98-117`.
- Threads: `EMBED_THREADS=8` and `OMP_NUM_THREADS=8` in every run, recorded in each run JSON (`threads`). Runs ran one after another. Every seconds number is "under contention": the code-model lane ran at the same time.

## 4. Steps

### 4.1 Step 6-base: hybrid reproduced, one change: depth

- Base: round 5's `hybrid` (`RD6/run-<n>/hybrid.json`, top 10 saved).
- The one change: the top 50 is saved (`arm_rankings(..., k=R6_DEPTH)` in `run_r6`, `shared/retrieval.py:1230`), recall@10/20/50 is scored (`recall_at`, `shared/retrieval.py:1182`), and the 40 held-out queries are scored in the same run.
- Ranking code untouched: legs, RRF K=60 and 50 per leg are as in round 5 (`shared/retrieval.py:940-943`). Chunks are round 5's `shared/data/r4-chunks-line-windows+name.json`.
- Gates: `new_run_dir.py` exit 0; `stimulus_diff.py` exit 0, `GATE PASS`, only `heldout`, `retrieval` and `top_k` differ, all declared (`RDB/stimulus_diff.out`).
- Commands, from `p4-chunking/`, with `EMBED_THREADS=8 OMP_NUM_THREADS=8 HF_HUB_OFFLINE=1`:
  - `.venv-app/bin/python shared/retrieval.py --run-r6 6-base --run-dir RDB --n 1`, then `--n 2`: exit 0 and 0 (`RDB/logs/6-base-*.exit`).
  - `.venv-app/bin/python shared/retrieval.py --print-r6 6-base RDB`: exit 0, printed into `line-windows/output-r6.md:5-204`.

Brief checks:
- The top 10 equals round 5's saved top 10 for all 120 queries in both runs. `top10_diff_vs_r5` is `[]` in run 1 and run 2 (`line-windows/output-r6.md:199`).
- 88/120 in both runs (`line-windows/output-r6.md:196`). Not BRIEF-WRONG.
- Run 1 = run 2 in every field except `run` and `seconds` (`line-windows/output-r6.md:200`, "stable"). `network_calls` is 0 in both runs.
- Every query saved 50 pieces (min 50, max 50).

Per language, run 1. Format: hit@1 / hit@5 / MRR@10. Recall is @10 / @20 / @50 over all queries of that language. The dev set is the 120 frozen queries.

| Set | Language | span inside | span past | span all | span recall | unit inside | unit past | unit all | unit recall | line |
|---|---|---|---|---|---|---|---|---|---|---|
| dev | python | 8/13/0.665 | 3/12/0.437 | 11/25/0.551 | 27/28/29 | 8/13/0.676 | 9/12/0.697 | 17/25/0.686 | 28/30/30 | `output-r6.md:18` |
| dev | javascript | 9/12/0.700 | 9/13/0.744 | 18/25/0.722 | 26/28/28 | 7/11/0.590 | 3/12/0.495 | 10/23/0.542 | 27/28/29 | `:37` |
| dev | typescript | 5/10/0.515 | 4/8/0.391 | 9/18/0.453 | 22/24/25 | 6/9/0.528 | 4/8/0.401 | 10/17/0.464 | 22/25/25 | `:56` |
| dev | tsx | 8/11/0.622 | 5/9/0.431 | 13/20/0.527 | 22/22/27 | 8/13/0.680 | 6/13/0.551 | 14/26/0.616 | 27/28/29 | `:89` |
| held-out | python | 2/4/0.535 | 1/4/0.500 | 3/8/0.518 | 9/10/10 | 2/3/0.529 | 2/4/0.533 | 4/7/0.531 | 9/10/10 | `:118` |
| held-out | javascript | 1/2/0.325 | 3/3/0.629 | 4/5/0.477 | 8/9/9 | 0/2/0.160 | 2/4/0.600 | 2/6/0.380 | 8/9/9 | `:131` |
| held-out | typescript | 2/2/0.400 | 0/1/0.095 | 2/3/0.248 | 4/6/7 | 2/3/0.467 | 0/2/0.195 | 2/5/0.331 | 6/7/8 | `:150` |
| held-out | tsx | 0/1/0.100 | 1/2/0.300 | 1/3/0.200 | 3/4/6 | 0/0/0.033 | 0/3/0.207 | 0/3/0.120 | 4/4/6 | `:173` |

- Every dev cell equals round 5's hybrid row (`reports/P4-r5-strategy.md:129,135,141,147`).
- Totals (`line-windows/output-r6.md:196`): dev span-hit@5 88/120, unit-hit@5 91/120, span recall@10/20/50 = 97/102/109. Held-out span-hit@5 19/40, unit-hit@5 21/40, span recall@10/20/50 = 24/29/32.
- Median top-5 tokens (dev): 2024, as in round 5.
- What the depth shows: a perfect re-sort of the top 50 could reach at most 109/120 dev queries. That is under the owner's 114.
- The held-out set is harder: 19/40 (48%) against 88/120 (73%) on the dev set. TypeScript and TSX get 3/10 each.
- Seconds (under contention, not compared): rank 135.9 s and 145.1 s, so 0.849 and 0.907 s per query, embedding included.
- Flip table, sign test, languages won, held-out hits: none. `6-base` starts the stack and is compared with nothing.
- Verdict: kept (it starts the stack, by the brief).

### 4.2 Step 6a: names, on 6-base

Run folder RDA = `shared/data/runs/20261119-183218-p4-r6-6a`. Base: `6-base` (`RDB/run-<n>/6-base.json`), bar p < 0.05.

- The one change: each unit the app calls `anonymous` takes its binding's name, put on the units list before chunking.
- Files changed:
  - New `shared/names.py`: `binding_name` :84 (the rules), `name_units` :117, `name_counts` :145, `write_names` :156.
  - `shared/retrieval.py`: `apply_names` :102. These key on `app_name`: `units_fingerprint` :374, `build_arm` :404, `resolve_texts` :482, `unit_key` :856, `compact` :988. Step entry :1240.
  - `line-windows/main.py`: `r6_chunks` :189, flag `--r6-chunks` :210.
  - `unit_end` (`retrieval.py:1266`) is still built from the app's unit list, so it keys on the app's name.
- Data, each written once:
  - `.venv-app/bin/python shared/names.py`, exit 0 → `shared/data/r6-names.json`, sha256 `230fbe31…`.
  - `.venv/bin/python line-windows/main.py --r6-chunks`, exit 0 → `shared/data/r6-chunks-6a.json`, sha256 `9d5fcb5d…`.
- Chunk check (scratch script, against `r4-chunks-line-windows+name.json`):
  - Same 14396 chunks, same units sha256, 0 other differences.
  - Only the header line changed, on 1690 chunks of 737 renamed units: from `file :: anonymous` to `file :: <name>`.
  - The other 6050 renamed units carry no header, because they fit one window or are ≤512 tokens. Their name reaches no BM25 text and no vector.
- Gates: `new_run_dir.py` exit 0. `stimulus_diff.py` exit 0, `GATE PASS`. Only `chunks`, `names` and `retrieval` differ, all declared (`RDA/stimulus_diff.out`).
- Before the runs, both suites passed:
  - `.venv-app` suite: 63 passed, exit 0.
  - `.venv` suite: 35 passed, exit 0.
- Runs, with `EMBED_THREADS=8 OMP_NUM_THREADS=8 HF_HUB_OFFLINE=1`:
  - `--run-r6 6a --run-dir RDA --n 1`, then `--n 2`: exit 0 and 0 (`RDA/logs/6a-*.exit`).
  - Both query sha256 values and `code.sha256` were checked before the runs (all 7 files OK).
  - `network_calls` was 0 in both runs.
- Print: `--print-r6 6a RDA 6-base RDB 0.05`, exit 0 → `line-windows/output-r6.md:211-636`.

Per language, run 1. Format: hit@1 / hit@5 / MRR@10; recall is @10 / @20 / @50. The base row is `6-base` (section 4.1).

| Set | Language | span all 6-base | span all 6a | span inside 6a | span past 6a | span recall 6a | unit all 6a | unit recall 6a | line |
|---|---|---|---|---|---|---|---|---|---|
| dev | python | 11/25/0.551 | 11/25/0.551 | 8/13/0.665 | 3/12/0.437 | 27/28/29 | 17/25/0.686 | 28/30/30 | `output-r6.md:261` |
| dev | javascript | 18/25/0.722 | 16/25/0.683 | 8/12/0.667 | 8/13/0.700 | 26/28/28 | 11/23/0.559 | 27/28/29 | `:319` |
| dev | typescript | 9/18/0.453 | 8/21/0.463 | 5/10/0.528 | 3/11/0.399 | 24/25/28 | 10/19/0.487 | 23/26/26 | `:377` |
| dev | tsx | 13/20/0.527 | 14/22/0.567 | 8/11/0.622 | 6/11/0.511 | 22/22/28 | 15/24/0.643 | 26/28/29 | `:443` |
| held-out | python | 3/8/0.518 | 3/8/0.518 | 2/4/0.535 | 1/4/0.500 | 9/10/10 | 4/7/0.531 | 9/10/10 | `:487` |
| held-out | javascript | 4/5/0.477 | 4/5/0.477 | 1/2/0.325 | 3/3/0.629 | 8/9/9 | 2/6/0.380 | 8/9/9 | `:519` |
| held-out | typescript | 2/3/0.248 | 1/4/0.203 | 1/2/0.300 | 0/2/0.107 | 4/6/6 | 2/5/0.328 | 6/7/7 | `:557` |
| held-out | tsx | 1/3/0.200 | 1/3/0.200 | 0/1/0.100 | 1/2/0.300 | 3/4/7 | 0/3/0.109 | 4/4/7 | `:597` |

- Totals (`output-r6.md:621-623`):
  - Dev span-hit@5: 93/120 in both runs (6-base: 88). Dev unit-hit@5: 91 (6-base: 91).
  - Dev span recall@10/20/50: 99/103/113 (6-base: 97/102/109).
  - Held-out span-hit@5: 20/40 in both runs (6-base: 19). Held-out unit-hit@5: 21. Held-out recall: 24/29/32 (6-base: the same).
  - Median top-5 tokens: 2029.5 (6-base: 2024).
- 2-run match: run 1 equals run 2, seconds aside (`output-r6.md:626`, "stable").
- Flips: 5 / 0 in run 1 and in run 2 (step hit with base miss / the reverse; `output-r6.md:631`).
  - Fixed: `R4-typescript-14`, `R4-tsx-13`, `R4-tsx-15`, `R5-typescript-01`, `R5-typescript-05`. None regressed.
- Sign test: two-sided p = 0.0625, which is not < 0.05.
- Languages won: 2 of 4 (typescript 18→21, tsx 20→22). Python and JavaScript are tied, and the rule needs 3.
- Held-out: 20 vs 19 hits (flips 1 / 0, `R6-typescript-02`).
- Verdict: dropped (`output-r6.md:634`). It fails the sign test and the 3-language bar. The held-out bar alone would pass.
  - I did not tune it: 5 clean wins and 0 losses are reported as measured. With 5 flips the smallest possible two-sided p is 0.0625, so no 5-flip result could pass.
- The stack stays `6-base`. Steps `6b`-`6d` re-sort `6-base`'s saved top 50.
- Seconds per query (under contention, not compared): 2.198 and 2.543, embedding included. 6-base took 0.849, and the code-model lane load differed between the two.

### 4.3 Step 6b: rerank-minilm, on 6-base

Run folder RDBb = `shared/data/runs/20261119-185340-p4-r6-6b`. Base: `6-base`, because `6a` was dropped. Bar: p < 0.0167.

- The one change: `6-base`'s saved top 50 of run n is re-sorted by `Xenova/ms-marco-MiniLM-L-6-v2`. Each input is the query against the exact BM25 text, cut at the model's limit. Nothing is re-embedded.
- Files:
  - New `shared/rerank.py`: `rerank`, `rerank_saved`, `MODELS`, and `CrossEncoderScorer` (cuts the input and counts the cuts).
  - `shared/retrieval.py`: `run_r6_rerank`, the `6b`-`6d` step entries, and the pinned reranker shas (`RERANK_MODELS`).
  - The adapter and `MODELS` cover `6c` and `6d` too, because the brief's adapter test pins all three names. `6c` and `6d` add no code.
- Gates:
  - `new_run_dir.py` exit 0.
  - `stimulus_diff.py` exit 0, `GATE PASS`. Only `rerank`, `rerank_code` and `retrieval` differ, all declared.
  - Inside each run, the onnx sha256 is checked against `RD0/models.txt`, and the base run's chunks sha256 against the chunk file.
- Before the runs, both suites passed:
  - `.venv-app` suite: 70 passed, exit 0.
  - `.venv` suite: 35 passed, exit 0.
- Runs: `--run-r6 6b --run-dir RDBb --n 1`, then `--n 2`, exit 0 and 0. `network_calls` was 0 in both. Print: `--print-r6 6b RDBb 6-base RDB 0.0167`, exit 0 → `line-windows/output-r6.md:643-1084`.
- Reranker input facts, the same in both runs (`output-r6.md:1072`):
  - 8000 inputs (160 queries × 50), limit 512 tokens. 3472 inputs were cut (43%).
  - 2 inputs were still over the limit after the cut: re-tokenizing the cut prefix gave more tokens. fastembed's own truncation cut those 2.
  - 0 inputs hold the `... [truncated]` marker. 5287 carry no name header (window 1, or units of 512 tokens or fewer).

Per language, run 1, strict span-hit hit@1 / hit@5 / MRR@10, then span recall@10/20/50 (`6-base` beside it):

| Set | Language | span all 6-base | span all 6b | span inside 6b | span past 6b | span recall 6b | unit all 6b | unit recall 6b | line |
|---|---|---|---|---|---|---|---|---|---|
| dev | python | 11/25/0.551 | 14/27/0.646 | 8/13/0.656 | 6/14/0.636 | 29/29/29 | 15/26/0.639 | 28/29/30 | `output-r6.md:693` |
| dev | javascript | 18/25/0.722 | 16/22/0.630 | 6/9/0.507 | 10/13/0.754 | 25/27/28 | 12/23/0.544 | 25/27/29 | `:747` |
| dev | typescript | 9/18/0.453 | 7/16/0.379 | 4/10/0.463 | 3/6/0.296 | 21/24/25 | 6/18/0.363 | 20/24/25 | `:811` |
| dev | tsx | 13/20/0.527 | 10/19/0.448 | 8/9/0.565 | 2/10/0.330 | 20/22/27 | 16/24/0.647 | 27/28/29 | `:887` |
| held-out | python | 3/8/0.518 | 8/10/0.870 | 4/5/0.900 | 4/5/0.840 | 10/10/10 | 6/9/0.699 | 10/10/10 | `:937` |
| held-out | javascript | 4/5/0.477 | 4/6/0.510 | 1/3/0.362 | 3/3/0.658 | 9/9/9 | 5/7/0.577 | 9/9/9 | `:964` |
| held-out | typescript | 2/3/0.248 | 1/3/0.181 | 1/2/0.240 | 0/1/0.122 | 4/6/7 | 0/4/0.143 | 6/6/8 | `:1000` |
| held-out | tsx | 1/3/0.200 | 1/2/0.146 | 0/0/0.000 | 1/2/0.292 | 3/6/6 | 1/3/0.183 | 3/6/6 | `:1042` |

- Totals (`output-r6.md:1070`):
  - Dev span-hit@5: 84/120 in both runs (6-base: 88). Dev unit-hit@5: 91.
  - Dev span recall@10/20/50: 95/102/109. Recall@50 equals 6-base by construction: the same 50 pieces, re-sorted.
  - Held-out span-hit@5: 21/40 in both runs (6-base: 19). Held-out unit-hit@5: 23. Held-out recall: 26/31/32.
  - Median top-5 tokens: 2096.5.
- 2-run match: stable (`output-r6.md:1074`). Run 1 and run 2 differ only in `seconds` and in `base_run`, which names the base run's folder, run-1 or run-2.
  - The first print said "outputs differ" because of that path. I changed the printer to leave `base_run` out (print code only, after the runs), then printed again.
- Flips: 6 / 10 in run 1 and in run 2 (step hit with base miss / the reverse). Net −4 (`output-r6.md:1079`).
  - Fixed: `R4-typescript-20`, `R4-tsx-13`, `R5-python-01`, `R5-python-02`, `R5-python-04`, `R5-typescript-02`.
  - Regressed: `R4-python-03`, `R4-javascript-08`, `R4-typescript-02`, `R4-typescript-03`, `R4-typescript-19`, `R5-javascript-05`, `R5-javascript-07`, `R5-typescript-09`, `R5-tsx-06`, `R5-tsx-08`.
- Sign test: p = 0.454498. Languages won: 1 (python, 25→27). JavaScript 25→22, TypeScript 18→16, TSX 20→19.
- Held-out: 21 vs 19 hits, flips 6 / 4. Python gained 2 and JavaScript 1; TSX lost 1.
- Verdict: dropped (`output-r6.md:1082`). It loses on the dev set, and the held-out gain does not count without a dev win.
- Seconds per query, rerank only (under contention, not compared): 1.286 and 1.126. Model load: 0.5 s and 0.3 s.

### 4.4 Step 6c: rerank-jina-turbo, on 6-base

Run folder RDC = `shared/data/runs/20261119-190131-p4-r6-6c`. Base: `6-base`, the same base as `6b`. Bar: p < 0.0167.

- The one change: `6-base`'s saved top 50 is re-sorted by `jinaai/jina-reranker-v1-turbo-en`. The code is the same as `6b`; only the model differs.
- Gates:
  - `new_run_dir.py` exit 0.
  - `stimulus_diff.py` exit 0, `GATE PASS`. Only `rerank`, `rerank_code` and `retrieval` differ, all declared.
  - The onnx sha256 and the base chunks sha256 are checked inside each run.
- Runs: exit 0 and 0 (`RDC/logs/6c-*.exit`). `network_calls` was 0 in both. Print: `--print-r6 6c RDC 6-base RDB 0.0167`, exit 0 → `line-windows/output-r6.md:1091-1517`.
- Input facts (`output-r6.md:1505`):
  - 8000 inputs, limit 512. 79 were cut, and 0 were still over the limit after the cut. 0 hold the marker, and 5287 carry no header.
  - fastembed's tokenizer config caps this model at 512 tokens (`model_max_length` 512), though its ALiBi positions reach 8192. I used the 512 that fastembed runs and did not raise it.

| Set | Language | span all 6-base | span all 6c | span inside 6c | span past 6c | span recall 6c | unit all 6c | unit recall 6c | line |
|---|---|---|---|---|---|---|---|---|---|
| dev | python | 11/25/0.551 | 15/27/0.667 | 8/13/0.683 | 7/14/0.650 | 28/29/29 | 17/25/0.697 | 26/30/30 | `output-r6.md:1141` |
| dev | javascript | 18/25/0.722 | 14/24/0.600 | 7/11/0.580 | 7/13/0.620 | 26/28/28 | 8/25/0.507 | 26/27/29 | `:1195` |
| dev | typescript | 9/18/0.453 | 10/21/0.508 | 4/11/0.476 | 6/10/0.540 | 24/25/25 | 7/20/0.432 | 23/25/25 | `:1254` |
| dev | tsx | 13/20/0.527 | 10/19/0.465 | 7/10/0.548 | 3/9/0.382 | 23/24/27 | 12/25/0.570 | 26/29/29 | `:1320` |
| held-out | python | 3/8/0.518 | 6/10/0.758 | 3/5/0.767 | 3/5/0.750 | 10/10/10 | 4/9/0.593 | 10/10/10 | `:1370` |
| held-out | javascript | 4/5/0.477 | 1/5/0.265 | 0/2/0.133 | 1/3/0.397 | 8/9/9 | 3/5/0.410 | 8/8/9 | `:1397` |
| held-out | typescript | 2/3/0.248 | 1/3/0.185 | 1/2/0.300 | 0/1/0.070 | 4/7/7 | 2/3/0.264 | 4/8/8 | `:1435` |
| held-out | tsx | 1/3/0.200 | 2/3/0.260 | 0/0/0.020 | 2/3/0.500 | 4/5/6 | 3/4/0.333 | 4/5/6 | `:1477` |

- Totals (`output-r6.md:1503`):
  - Dev span-hit@5: 91/120 in both runs (6-base: 88). Dev unit-hit@5: 95 (6-base: 91).
  - Dev span recall@10/20/50: 101/106/109.
  - Held-out span-hit@5: 21/40 in both runs (6-base: 19). Held-out unit-hit@5: 21. Held-out recall: 26/31/32.
  - Median top-5 tokens: 1717.5 (6-base: 2024).
- 2-run match: stable (`output-r6.md:1507`).
- Flips: 9 / 6 in run 1 and in run 2. Net +3 (`output-r6.md:1512`).
  - Fixed: `R4-python-12`, `R4-javascript-17`, `R4-typescript-14`, `R4-typescript-20`, `R4-tsx-13`, `R5-python-01`, `R5-python-04`, `R5-typescript-02`, `R5-typescript-05`.
  - Regressed: `R4-python-08`, `R4-javascript-02`, `R4-typescript-03`, `R4-tsx-11`, `R5-javascript-02`, `R5-tsx-02`.
- Sign test: p = 0.607239. Languages won: 2 (python 25→27, typescript 18→21). JavaScript 25→24 and TSX 20→19.
- Held-out: 21 vs 19, flips 5 / 3.
- Verdict: dropped (`output-r6.md:1515`). It fails the sign test and the 3-language bar.
- Seconds per query, rerank only (under contention, not compared): 1.473 and 1.48. Load: 0.3 s.

### 4.5 Step 6a-all: names everywhere, on 6-base (the keep rule) and beside 6a (the one change)

Run folder RDAA = `shared/data/runs/20261120-102335-p4-r6-6a-all`. Added by the owner on 2026-11-20. It runs before `6c-2k` and `6d`.

- The one change, on `6a`: every chunk of a renamed unit carries the name header, including window 1 and units of 512 tokens or fewer. Units the app names keep the round 5 rule.
- Files:
  - `shared/retrieval.py`: `renamed`, the `header_all` option of `build_arm`, the header prefix in `resolve_texts` for flagged small units, and the step entry.
  - `line-windows/main.py`: `r6_chunks(step=...)` and `--r6-chunks 6a-all`.
- Data: `.venv/bin/python line-windows/main.py --r6-chunks 6a-all`, exit 0 → `shared/data/r6-chunks-6a-all.json`.
- Chunk check against `r6-chunks-6a.json` (scratch script):
  - Same 14396 chunks, same units sha256, 0 other differences.
  - 737 window-1 chunks and 6050 small units gained the header.
  - Renamed units now carrying a header on every chunk: 6787 of 6787. In `6a` it was 737, and only on windows 2+.
  - Chunks with a header: 9338 (`6a`: 2551; `output-r6.md:1936`).
- Tests: T29 and T30 (section 7). Mutants A1-A5 were all killed.
- Before the runs, both suites passed:
  - `.venv-app` suite: 72 passed, exit 0.
  - `.venv` suite: 35 passed, exit 0.
- Gates: `new_run_dir.py` exit 0. `stimulus_diff.py` exit 0, `GATE PASS`. Only `chunks`, `names` and `retrieval` differ from `6-base`.
- Runs: exit 0 and 0. `network_calls` was 0 in both. All 9 files in `code.sha256` were still OK after the runs. Peak memory: 649240 kB and 648096 kB (`RDAA/logs/*.maxrss_kb`).
- Prints, both exit 0:
  - Against `6-base`: `output-r6.md:1524-1946`.
  - Against `6a`: `output-r6.md:1954-2376`.

| Set | Language | span all 6-base | span all 6a | span all 6a-all | span inside 6a-all | span past 6a-all | span recall 6a-all | unit all 6a-all | unit recall 6a-all | line |
|---|---|---|---|---|---|---|---|---|---|---|
| dev | python | 11/25/0.551 | 11/25/0.551 | 11/25/0.551 | 8/13/0.665 | 3/12/0.437 | 27/28/29 | 17/25/0.686 | 28/30/30 | `output-r6.md:1574` |
| dev | javascript | 18/25/0.722 | 16/25/0.683 | 17/25/0.694 | 9/12/0.689 | 8/13/0.700 | 26/28/28 | 11/23/0.555 | 27/28/29 | `:1632` |
| dev | typescript | 9/18/0.453 | 8/21/0.463 | 8/21/0.464 | 4/11/0.489 | 4/10/0.440 | 24/25/28 | 10/19/0.482 | 23/25/27 | `:1690` |
| dev | tsx | 13/20/0.527 | 14/22/0.567 | 13/22/0.557 | 7/11/0.589 | 6/11/0.524 | 22/24/29 | 11/24/0.555 | 27/28/29 | `:1756` |
| held-out | python | 3/8/0.518 | 3/8/0.518 | 3/8/0.518 | 2/4/0.535 | 1/4/0.500 | 9/10/10 | 4/7/0.531 | 9/10/10 | `:1800` |
| held-out | javascript | 4/5/0.477 | 4/5/0.477 | 4/5/0.464 | 1/2/0.300 | 3/3/0.629 | 7/9/9 | 2/6/0.375 | 7/9/9 | `:1832` |
| held-out | typescript | 2/3/0.248 | 1/4/0.203 | 1/4/0.250 | 1/2/0.300 | 0/2/0.200 | 4/6/6 | 2/5/0.350 | 6/7/7 | `:1870` |
| held-out | tsx | 1/3/0.200 | 1/3/0.200 | 2/4/0.250 | 1/1/0.200 | 1/3/0.300 | 4/5/7 | 0/3/0.108 | 3/4/6 | `:1910` |

- Totals (`output-r6.md:1934`):
  - Dev span-hit@5: 93/120 in both runs (6-base: 88; 6a: 93). Dev unit-hit@5: 91.
  - Dev span recall@10/20/50: 99/105/114 (6a: 99/103/113; 6-base: 97/102/109).
  - Held-out span-hit@5: 21/40 in both runs (6a: 20). Held-out recall: 24/30/32.
  - Median top-5 tokens: 2012.5.
- 2-run match: stable (`output-r6.md:1937`).
- Against `6-base` (the keep rule, `output-r6.md:1942`):
  - Flips 5 / 0 in both runs. Fixed: `R4-typescript-14`, `R4-typescript-20`, `R4-tsx-13`, `R4-tsx-15`, `R5-typescript-01`. None regressed.
  - Sign test p = 0.0625. Languages won: 2 (typescript 18→21, tsx 20→22).
  - Held-out: 21 vs 19, flips 2 / 0 (`R6-typescript-02`, `R6-tsx-06`).
  - Verdict: dropped (`output-r6.md:1945`). As with `6a`, five flips cannot reach p < 0.05, and only 2 languages were won.
- Against `6a` (the one change, `output-r6.md:2372`):
  - Flips 1 / 1: `R4-typescript-20` fixed, `R5-typescript-05` regressed. p = 1.0.
  - Held-out: 21 vs 20 (`R6-tsx-06` fixed).
  - So the header on window 1 and on small units moved one dev query each way. Recall@50 rose from 113 to 114.
- Seconds per query, embedding included (under contention, not compared): 0.853 and 0.864.

### 4.6 Step 6c-2k: jina-turbo at 2048 tokens, on 6-base (the keep rule) and beside 6c (the one change)

Run folder RDC2 = `shared/data/runs/20261120-103016-p4-r6-6c-2k`. Added by the owner on 2026-11-20. Bar: p < 0.0167, since it joins the `6b`-`6d` group.

- The one change, on `6c`: the reranker input limit is 2048 tokens instead of 512. The model's own tokenizer is set to 2048 too, or fastembed would still cut at 512.
- Same model, revision, onnx sha256 and inputs as `6c`.
- Files:
  - `shared/rerank.py`: the `6c-2k` entry in `MODELS`, `LIMITS`, and the truncation reset in `CrossEncoderScorer`.
  - `shared/retrieval.py`: the step entry, and `RERANK_MODELS["6c-2k"]`, which reuses `6c`'s model entry.
- Test T31; mutants C1-C4 were all killed. Before the runs both suites passed: 73 passed (exit 0) and 35 passed (exit 0).
- Smoke check on one real long input (`R4-python-01`): `6c` cut it and scored -1.4831; `6c-2k` sent it whole and scored -1.4756.
- Gates: `stimulus_diff.py` exit 0, `GATE PASS`. Only `rerank`, `rerank_code`, `retrieval` and `rerank_limit` differ from `6-base`.
- Runs: exit 0 and 0. `network_calls` was 0. All 9 files in `code.sha256` were OK after the runs.
- Prints, exit 0: against `6-base` at `output-r6.md:2384-2810`; against `6c` at `:2818-3244`.
- Input facts (`output-r6.md:2799`): 8000 inputs, limit 2048. Cuts: 0 (`6c` at 512: 79). Over after cut: 0. Marker: 0. No header: 5287.
- Peak memory: 8264912 kB and 8265220 kB, about 7.9 GiB per run (`RDC2/logs/*.maxrss_kb`). That is close to the lane's old 8 GB cap; `6c` was not measured.
- Every per-language cell, on dev and held-out, span and unit, equals `6c`'s row in section 4.4 (`output-r6.md:2434-2771` against `:1141-1477`).

Cells are hit@1 / hit@5 / MRR@10, and recall@10 / 20 / 50.

| Set | Language | span all 6-base | span all 6c-2k | span inside 6c-2k | span past 6c-2k | span recall 6c-2k | unit all 6-base | unit all 6c-2k | unit recall 6c-2k | line |
|---|---|---|---|---|---|---|---|---|---|---|
| dev | python | 11/25/0.551 | 15/27/0.667 | 8/13/0.683 | 7/14/0.650 | 28/29/29 | 17/25/0.686 | 17/25/0.697 | 26/30/30 | `output-r6.md:2434` |
| dev | javascript | 18/25/0.722 | 14/24/0.600 | 7/11/0.580 | 7/13/0.620 | 26/28/28 | 10/23/0.542 | 8/25/0.507 | 26/27/29 | `:2488` |
| dev | typescript | 9/18/0.453 | 10/21/0.508 | 4/11/0.476 | 6/10/0.540 | 24/25/25 | 10/17/0.464 | 7/20/0.432 | 23/25/25 | `:2548` |
| dev | tsx | 13/20/0.527 | 10/19/0.465 | 7/10/0.548 | 3/9/0.382 | 23/24/27 | 14/26/0.616 | 12/25/0.570 | 26/29/29 | `:2614` |
| held-out | python | 3/8/0.518 | 6/10/0.758 | 3/5/0.767 | 3/5/0.750 | 10/10/10 | 4/7/0.531 | 4/9/0.593 | 10/10/10 | `:2664` |
| held-out | javascript | 4/5/0.477 | 1/5/0.265 | 0/2/0.133 | 1/3/0.397 | 8/9/9 | 2/6/0.380 | 3/5/0.410 | 8/8/9 | `:2691` |
| held-out | typescript | 2/3/0.248 | 1/3/0.185 | 1/2/0.300 | 0/1/0.070 | 4/7/7 | 2/5/0.331 | 2/3/0.264 | 4/8/8 | `:2729` |
| held-out | tsx | 1/3/0.200 | 2/3/0.260 | 0/0/0.020 | 2/3/0.500 | 4/5/6 | 0/3/0.120 | 3/4/0.333 | 4/5/6 | `:2771` |
- How much moved: the top-50 order differs from `6c` on 6 dev and 6 held-out queries. The top 10 differs on 3 dev and 2 held-out. No strict hit@5 changed.
- Totals (`output-r6.md:2797`): dev 91/120 in both runs, unit-hit@5 95, recall 101/106/109. Held-out 21/40 in both runs, recall 26/31/32. Median top-5 tokens: 1717.5.
- 2-run match: stable (`output-r6.md:2801`).
- Against `6-base` (`output-r6.md:2806`):
  - Flips 9 / 6 in both runs, the same queries as `6c`. p = 0.607239. Languages won: 2 (python, typescript).
  - Held-out: 21 vs 19, flips 5 / 3.
  - Verdict: dropped (`output-r6.md:2809`).
- Against `6c` (`output-r6.md:3240`): flips 0 / 0, p = 1.0, held-out 21 vs 21. The 2048 limit changed no hit.
- Seconds per query, rerank only (under contention, not compared): 1.495 and 1.502.

### 4.7 Step 6d: jina-reranker-v2-base-multilingual, on 6-base

Run folder RDD = `shared/data/runs/20261120-103916-p4-r6-6d-3`. This is the third attempt; the first two were lost (Deviations). Bar: p < 0.0167.

- The one change, on `6-base`: the saved top 50 is re-sorted by `jinaai/jina-reranker-v2-base-multilingual` (revision `9cfeff2d…`, section 3). The input limit is the model's 1024 tokens. Code: the `6d` entry in `MODELS` (`shared/rerank.py`), and the step entry in `shared/retrieval.py`.
- Tests: the rerank tests T22-T28 cover it (fake scorer); mutants K1-K12 were all killed.
- Gates: `stimulus_diff.py` exit 0, `GATE PASS`; only `rerank`, `rerank_code`, `retrieval` and `rerank_model` differ from `6-base`.
- Runs: exit 0 and 0 (`RDD/logs/6d-*.exit`). `network_calls` was 0. All 9 files in `code.sha256` were OK after the runs.
- Peak memory: 12273800 kB and 12274124 kB, about 11.7 GiB per run. That is why the 8 GB cap killed attempt 1.
- Print: `--print-r6 6d RDD 6-base RDB 0.0167`, exit 0, at `output-r6.md:3252-3659`.
- Input facts (`output-r6.md:3648`): 8000 inputs, limit 1024, cuts 0, no header 5287.

Cells are hit@1 / hit@5 / MRR@10, and recall@10 / 20 / 50.

| Set | Language | span all 6-base | span all 6d | span inside 6d | span past 6d | span recall 6d | unit all 6-base | unit all 6d | unit recall 6d | line |
|---|---|---|---|---|---|---|---|---|---|---|
| dev | python | 11/25/0.551 | 17/27/0.714 | 9/14/0.739 | 8/13/0.690 | 29/29/29 | 17/25/0.686 | 15/27/0.676 | 28/30/30 | `output-r6.md:3302` |
| dev | javascript | 18/25/0.722 | 20/26/0.764 | 8/12/0.667 | 12/14/0.861 | 27/27/28 | 10/23/0.542 | 17/25/0.695 | 27/28/29 | `:3356` |
| dev | typescript | 9/18/0.453 | 16/24/0.624 | 7/14/0.632 | 9/10/0.617 | 24/25/25 | 10/17/0.464 | 15/25/0.611 | 25/25/25 | `:3412` |
| dev | tsx | 13/20/0.527 | 18/22/0.662 | 10/11/0.711 | 8/11/0.613 | 25/25/27 | 14/26/0.616 | 20/27/0.771 | 29/29/29 | `:3472` |
| held-out | python | 3/8/0.518 | 7/9/0.783 | 4/5/0.867 | 3/4/0.700 | 9/10/10 | 4/7/0.531 | 4/9/0.573 | 9/10/10 | `:3516` |
| held-out | javascript | 4/5/0.477 | 3/7/0.479 | 1/3/0.395 | 2/4/0.562 | 9/9/9 | 2/6/0.380 | 2/7/0.390 | 9/9/9 | `:3546` |
| held-out | typescript | 2/3/0.248 | 3/4/0.342 | 2/2/0.400 | 1/2/0.283 | 5/7/7 | 2/5/0.331 | 2/4/0.292 | 5/8/8 | `:3580` |
| held-out | tsx | 1/3/0.200 | 2/3/0.248 | 0/1/0.067 | 2/2/0.429 | 4/4/6 | 0/3/0.120 | 2/3/0.263 | 5/5/6 | `:3620` |

- Totals (`output-r6.md:3646`):
  - Dev span-hit@5: 99/120 in both runs. Unit-hit@5: 104. Recall: 105/106/109.
  - Held-out: 23/40 in both runs. Held-out recall: 27/30/32.
  - 2-run match: stable (`:3650`).
- Keep rule (`output-r6.md:3655`):
  - Flips 13 / 2 in both runs. p = 0.007385, under 0.0167. Languages won: 4 of 4.
  - Held-out: 23 vs 19, flips 7 / 3.
  - Fixed: `R4-python-12`, `R4-javascript-17`, `R4-typescript-06`, `R4-typescript-14`, `R4-typescript-20`, `R4-tsx-13`, `R4-tsx-15`, `R5-python-01`, `R5-python-04`, `R5-javascript-06`, `R5-typescript-02`, `R5-typescript-05` and `R5-typescript-08`. Lost: `R4-python-15` and `R5-javascript-08`.
  - Verdict: kept (`:3658`).
- Seconds per query, rerank only (under contention, not compared): 6.698 and 6.768. That is about 4.5 times `6c`.
- Licence: `cc-by-nc-4.0` (section 3). That matters for the app proposal (section 10).

### 4.8 Reranker keep decision

| Step | Dev span-hit@5 | Flips | p | Languages won | Held-out | Verdict |
|---|---|---|---|---|---|---|
| `6b` MiniLM | 84 | see 4.3 | 0.454498 | 1 | 21 | dropped |
| `6c` jina turbo | 91 | 9 / 6 | 0.607239 | 2 | 21 | dropped |
| `6c-2k` jina turbo at 2048 | 91 | 9 / 6 | 0.607239 | 2 | 21 | dropped |
| `6d` jina v2 multilingual | 99 | 13 / 2 | 0.007385 | 4 | 23 | kept |

- Only `6d` passes, so the stack becomes `6-base` + `6d`. All miss repair steps then ran on it.
- `6a` and `6a-all` (names) were dropped before this, so no names step is in the stack.

## 5. Stack ladder

| Rung | Base | Dev span-hit@5 (frozen / repaired) | Held-out | p vs base | Languages won | Verdict |
|---|---|---|---|---|---|---|
| `6-base` | round 5 `hybrid` | 88 / 89 | 19 | - | - | starts the stack |
| `6a` names | `6-base` | 93 | 20 | 0.0625 | 2 | dropped |
| `6b` MiniLM | `6-base` | 84 | 21 | 0.454498 | 1 | dropped |
| `6c` jina turbo | `6-base` | 91 | 21 | 0.607239 | 2 | dropped |
| `6a-all` names everywhere | `6-base` | 93 | 21 | 0.0625 | 2 | dropped |
| `6c-2k` turbo at 2048 | `6-base` | 91 | 21 | 0.607239 | 2 | dropped |
| `6d` jina v2 | `6-base` | 99 / 100 | 23 | 0.007385 | 4 | **kept** |
| `6r1` header on every input | `6d` | 100 / 101 | 24 | 1.0 | 1 | dropped |
| `6r2` sibling windows | `6d` | 102 / 103 | 24 | 0.25 | 2 | dropped |

- Final stack: `6-base` + `6d`, 99/120 frozen, 100/120 repaired, 23/40 held-out.
- Every rung ran twice, and both runs matched.

## 6. Names rule (step 6a, used again by 6a-all)

- Code: `shared/names.py`. The rules are in `binding_name` :84, applied by `name_units` :117 and counted by `name_counts` :145.
- Order of forms, the first that fits wins:
  - `export default` anonymous gives the file stem (`ThemeToggle.tsx` → `ThemeToggle`).
  - `const x = () =>` gives `x`. An object property `x: () =>` gives `x`, quotes stripped.
  - A class field `x = () =>` gives `x`, `#private` included (`FIELDS` :57).
  - A `memo`, `forwardRef` or `useCallback` wrapper, nested or with `React.`, gives the name it is bound to, or the file stem under `export default` (`WRAPPERS` :60).
  - A `describe`, `it` or `test` callback gives its first string argument (`TEST_CALLS` :63).
  - Any other callback passed to a call gives `<enclosing unit name, else file stem>.<callee> callback`.
  - A curried inner arrow stays `anonymous`, counted as `curried`. Anything else stays `anonymous`, counted as `other:<parent node>`.
- Counts, from `.venv-app/bin/python shared/names.py`, exit 0, read back from `shared/data/r6-names.json`:

| Repo | Units | App `anonymous` | Renamed | Still `anonymous` |
|---|---|---|---|---|
| requests | 334 | 0 | 0 | 0 |
| flask | 459 | 0 | 0 | 0 |
| chartjs | 1430 | 230 | 210 | 20 |
| zod | 1994 | 893 | 569 | 324 |
| excalidraw | 7628 | 6397 | 6008 | 389 |
| all | 11845 | 7520 | 6787 | 733 |

- Renamed by rule: const 2394, callback 2171, test 1508, property 395, class field 237, wrapper 79, export default 3.
- Still anonymous by reason: other:jsx_expression 227, other:object 158, other:return_statement 123, other:assignment_expression 67, other:array 59, other:arguments 44, other:parenthesized_expression 25, curried 18, other:ternary_expression 11, other:augmented_assignment_expression 1.
- Header reach: in `6a` 737 renamed units carry a header, on windows 2+ only. In `6a-all` all 6787 do (section 4.5).

## 7. Tests

Command for each row, run alone from `p4-chunking/`: `PYTHONDONTWRITEBYTECODE=1 .venv-app/bin/python -m pytest -q -p no:cacheprovider <node id>`. The exit column is that first run's exit code.

| # | Test | Group | Step | Node id | First red line (run alone) | Exit |
|---|---|---|---|---|---|---|
| T1 | recall ranks 3/15/20/30/51 | middle | 6-base | `shared/test_retrieval.py::TestRecallDepth::test_gold_at_ranks_3_15_20_30_51_gives_hit5_1_recall_1_3_4_and_mrr_0_06667` | E       ImportError: cannot import name 'recall_at' from 'retrieval' | 1 |
| T2 | recall rank 50 / 51 | edge | 6-base | `shared/test_retrieval.py::TestRecallDepth::test_gold_at_rank_50_counts_for_recall_at_50_and_rank_51_does_not` | green on first run (T1's code); mutant proves it | 0 (green first; mutant proof) |
| T3 | depth: top 10 = round 5 top 10 | middle | 6-base | `shared/test_retrieval.py::TestRecallDepth::test_the_top_50_starts_with_round_5s_saved_top_10_and_a_changed_top_10_is_flagged` | E       ImportError: cannot import name 'top10_diff' from 'retrieval' | 1 |
| T4 | 6-0 over exactly 2 languages not kept | bad [existing] | keep | `shared/test_retrieval.py::TestDecision::test_six_clean_flips_over_exactly_two_languages_are_no_win_in_both_runs` | passes on qad18; `won >= 2` mutant: E       AssertionError: Tuples differ: (True, (6, 0), 0.03125, 2) != (False, (6, 0), 0.03125, 2) | 0 (green first; mutant proof) |
| T5 | keep: 6-0 dev, held-out 9 vs 10 dropped | middle | keep | `shared/test_retrieval.py::TestKeepRule::test_a_step_winning_six_to_zero_over_3_languages_but_9_vs_10_held_out_hits_is_dropped` | E       ImportError: cannot import name 'qad19' from 'retrieval' | 1 |
| T6 | keep check ignoring held-out fails | bad | keep | `shared/test_retrieval.py::TestKeepRule::test_a_keep_check_that_ignores_the_held_out_set_or_its_second_run_fails` | green on first run (T5's code); mutant proves it | 0 (green first; mutant proof) |
| T7 | 6b-6d bar: 0.03125 dropped, 0.015625 kept | edge | keep | `shared/test_retrieval.py::TestKeepRule::test_the_bar_for_three_rerankers_on_one_base_drops_p_0_03_and_keeps_p_0_016` | green on first run (alpha came with T5's code); mutant proves it | 0 (green first; mutant proof) |
| T8 | const x = () => | edge | 6a | `shared/test_names.py::TestNameForms::test_an_arrow_bound_by_const_takes_the_variable_name_and_a_named_unit_keeps_its_name` | E       ModuleNotFoundError: No module named 'names' | 1 |
| T9 | object property arrow | edge | 6a | `shared/test_names.py::TestNameForms::test_an_arrow_as_an_object_property_takes_the_key_and_a_quoted_key_loses_its_quotes` | first names.UnitsDiffer (fixture bodies under 50 characters; fixture fixed), then E       AssertionError: Lists differ: [('anonymous', 'anonymous'), ('anonymous', 'anonymous')] != [('onClick', 'anonymous'), ('on-save', 'anonymous')] | 1 |
| T10 | class field arrow, #private | edge | 6a | `shared/test_names.py::TestNameForms::test_an_arrow_as_a_class_field_takes_the_field_name_private_hash_included_in_ts_and_js` | E       AssertionError: Lists differ: [('Store', 'Store'), ('anonymous', 'anonymous'), ('anonymous', 'anonymous')] != [...] | 1 |
| T11 | memo / forwardRef / useCallback | edge | 6a | `shared/test_names.py::TestNameForms::test_an_arrow_wrapped_by_memo_forward_ref_or_use_callback_takes_the_name_the_wrapper_is_bound_to` | E       AssertionError: Lists differ: ['anonymous', 'anonymous', 'Form', 'anonymous', 'anonymous'] != ['Button', 'Input', 'Form', 'onSubmit', 'Field'] (Routed case added after mutant N12 survived) | 1 |
| T12 | it('does x', () => | edge | 6a | `shared/test_names.py::TestNameForms::test_a_describe_it_or_test_callback_takes_its_first_string_argument` | E       AssertionError: Lists differ: ['anonymous', 'anonymous', 'anonymous'] != ['Store', 'resets the value to empty', 'keeps the value'] | 1 |
| T13 | export default → file stem | edge | 6a | `shared/test_names.py::TestNameForms::test_an_anonymous_default_export_takes_the_file_stem_bare_or_inside_a_wrapper` | E       AssertionError: Lists differ: ['anonymous', 'anonymous'] != ['ThemeToggle', 'Card'] | 1 |
| T14 | arr.map callback → parent.callee | edge | 6a | `shared/test_names.py::TestNameForms::test_another_callback_takes_its_enclosing_units_name_and_the_callee_or_the_file_stem_at_top_level` | E       AssertionError: Lists differ: ['renderRows', 'anonymous', 'anonymous', 'load', 'anonymous'] != [...] | 1 |
| T15 | curried inner arrow stays anonymous, counted | edge | 6a | `shared/test_names.py::TestNameForms::test_a_curried_inner_arrow_stays_anonymous_and_is_counted_as_curried` | E       ImportError: cannot import name 'name_counts' from 'names' | 1 |
| T16 | renamed chunk unit-hits its anonymous query | edge | 6a | `shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_window_still_unit_hits_its_frozen_anonymous_query_after_it_is_saved` | E       AssertionError: Lists differ: [False, False, False] != [True, True, False] | 1 |
| T17 | renamed arm passes the units gate | edge | 6a | `shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_arm_passes_the_units_gate_and_its_headers_carry_the_new_name` | E               retrieval.GateFail: arm hybrid+names saw other units: sha256 f68de988… != 23364073… | 1 |
| T18 | resolve_texts / small-to-big unit_end | edge | 6a | `shared/test_retrieval.py::TestRenamedUnits::test_resolve_texts_and_small_to_big_find_a_renamed_unit_by_its_app_name` | E               KeyError: ('r1', 'src/a.py', 'inc', 3, 3) | 1 |
| T19 | names: window 2 first | middle | 6a | `shared/test_retrieval.py::TestNamesMiddle::test_a_query_naming_the_arrows_variable_returns_window_2_first_and_the_app_name_does_not` | green on first run (T17's code); mutant R8m kills it | 0 (green first; mutant proof) |
| T20 | names file row check (extra) | edge | 6a | `shared/test_retrieval.py::TestApplyNames::test_saved_names_go_on_in_list_order_and_a_names_file_for_other_units_is_refused` | E       ImportError: cannot import name 'apply_names' from 'retrieval' | 1 |
| T21 | stale unit list refused (extra) | edge | 6a | `shared/test_names.py::TestNameForms::test_a_stored_unit_list_the_apps_parse_no_longer_gives_is_refused` | green on first run (check existed since T8); mutant N10 kills it | 0 (green first; mutant proof) |
| T22 | rerank depth: rank 30 → 1 | middle | 6b | `shared/test_rerank.py::TestRerankMiddle::test_the_answer_at_rank_30_scored_highest_moves_to_rank_1` | E       ModuleNotFoundError: No module named 'rerank' | 1 |
| T23 | tie keeps stack order | edge | 6b | `shared/test_rerank.py::TestRerankEdges::test_equal_scores_keep_the_stacks_order` | green on first run (T22's stable sort); mutant K3 | 0 (green first; mutant proof) |
| T24 | list under 50 re-sorted whole | edge | 6b | `shared/test_rerank.py::TestRerankEdges::test_a_list_shorter_than_50_is_re_sorted_whole_and_none_is_lost` | green on first run; mutant K1 | 0 (green first; mutant proof) |
| T25 | candidate 51 never enters | edge | 6b | `shared/test_rerank.py::TestRerankEdges::test_candidate_51_never_enters_even_with_the_best_score` | green on first run; mutant K4 | 0 (green first; mutant proof) |
| T26 | adapter pinned model names | middle | 6b | `shared/test_rerank.py::TestRerankMiddle::test_each_step_builds_its_pinned_model_from_local_files_and_returns_its_scores` | E       ImportError: cannot import name 'CrossEncoderScorer' from 'rerank' | 1 |
| T27 | input over limit cut and counted | edge | 6b | `shared/test_rerank.py::TestRerankEdges::test_an_input_over_the_models_limit_is_cut_at_the_limit_query_whole_and_counted` | E       AttributeError: 'CrossEncoderScorer' object has no attribute 'limit' | 1 |
| T28 | constant-score fake, 10 queries | bad | 6b | `shared/test_rerank.py::TestRerankBad::test_a_constant_score_reranker_over_10_queries_gives_the_stacks_exact_order_and_hits` | E       ImportError: cannot import name 'rerank_saved' from 'rerank' | 1 |
| T29 | names everywhere: headers per chunk | edge | 6a-all | `shared/test_retrieval.py::TestNamesEverywhere::test_a_renamed_unit_heads_every_window_and_its_small_twin_heads_the_app_text_others_keep_round_5` | E       TypeError: build_arm() got an unexpected keyword argument 'header_all' | 1 |
| T30 | names everywhere: small unit found | middle | 6a-all | `shared/test_retrieval.py::TestNamesEverywhere::test_a_query_naming_a_small_renamed_arrow_finds_it_first_only_when_its_text_carries_the_header` | green on first run (T29's code); mutants A1m, A2 kill it | 0 (green first; mutant proof) |
| T31 | 6c-2k: 2048 limit, same model | edge | 6c-2k | `shared/test_rerank.py::TestRerank2k::test_6c_2k_runs_the_6c_model_at_2048_tokens_so_a_text_6c_cuts_goes_in_whole` | E       KeyError: '6c-2k' | 1 |
| T32 | header on a headerless reranker input | edge | 6r1 | `shared/test_retrieval.py::TestRerankHeader::test_a_window_without_a_header_gets_file_and_name_and_a_headed_one_is_left_alone` | E       ImportError: cannot import name 'rerank_text' from 'retrieval' | 1 |
| T33 | file-only question lifts the window | middle | 6r1 | `shared/test_retrieval.py::TestRerankHeader::test_a_question_naming_only_the_file_lifts_the_headerless_window_to_rank_1` | green on first run (run after T32's code, my slip); mutant H1 kills it | 0 (green first; mutant proof) |
| T34 | sibling gold window lands first | middle | 6r2 | `shared/test_rerank.py::TestSiblingWindows::test_a_gold_window_outside_the_50_but_in_the_top_units_unit_lands_first` | E       ImportError: cannot import name 'rerank_expand' from 'rerank' | 1 |
| T35 | top-10 wall, no piece twice | edge | 6r2 | `shared/test_rerank.py::TestSiblingWindows::test_only_units_in_the_reranked_top_10_bring_siblings_and_none_comes_twice` | green on first run (T34's code); mutants S1, S2 kill it | 0 (green first; mutant proof) |
| T36 | tie keeps candidate before sibling | edge | 6r2 | `shared/test_rerank.py::TestSiblingWindows::test_a_sibling_tied_with_a_candidate_comes_after_it` | green on first run (T34's code); mutant S4b kills it | 0 (green first; mutant proof) |

Bad-group tests that already existed, each proven by breaking the code for a moment (mutation table below):
- `strict_hit` → `return True`: `shared/test_retrieval.py::TestStrictScores::test_strict_scorer_that_marks_every_query_a_hit_fails_and_truncation_misses_are_counted` (:395) goes red (P1b). The whole file run also stops red at `TestStrictHit::test_a_name_header_line_is_not_a_file_line` (P1).
- `check_queries` without the sha compare: `shared/test_retrieval.py::TestGates::test_a_changed_queries_file_fails_the_gate_and_the_frozen_one_passes` (:152) goes red (P2). The held-out file goes through the same `check_queries` (`shared/retrieval.py:348`).
- `won >= 3` → `won >= 2`: T4 goes red (W2).

### Test Rigor Check

- Every test names its Break in a comment before its body. Every expected value is a hand literal worked from its fixture, never computed by the code under test.
- Each new test was run alone by node id and went red for the reason in the table before its code, except the rows marked "green first".
- Each green-first test is proven instead by a mutant that turns it red.
- No test loads a real model. Rerankers come in through `FakeCrossEncoder` (`shared/test_rerank.py:43`), the only seam at the outside boundary.
- One mutant survived once: N12 (`names.py`, a wrapper nested inside another call). T11 then gained the `withRouter(memo(...))` case, and N12 was killed on the rerun.
- A first P1b run hit exit 4 (wrong class name in the node id, no test ran). I dropped that row and reran it on the right node.

### Mutation table

Mutants were run by `shared/data/runs/r6-notes/mutate.py` (one change applied, its target run, the file restored and its sha256 checked). From 6c-2k on they ran on a copy of the code (`MUT_ROOT`), so the live `6d` runs never imported a mutant.
`line-windows/main.py` has no unit test for `r6_chunks`. Its mutants (L0-L3, `mutate_main.py`) are judged by rebuilding `r6-chunks-6a-all.json` and comparing it with the saved file, seconds left out. The L0 control rebuild matched.

| Mutant | File | Result | First test that went red |
|---|---|---|---|
| W2 (`won >= 3` → `won >= 2`, qad18) | `shared/retrieval.py` | killed | shared/test_retrieval.py::TestDecision::test_six_clean_flips_over_exactly_two_languages_are_no_win_in_both_runs |
| N1 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_a_curried_inner_arrow_stays_anonymous_and_is_counted_as_curried |
| N2 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_an_arrow_as_an_object_property_takes_the_key_and_a_quoted_key_loses_its_quotes |
| N3 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_an_arrow_as_a_class_field_takes_the_field_name_private_hash_included_in_ts_and_js |
| N4 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_an_arrow_wrapped_by_memo_forward_ref_or_use_callback_takes_the_name_the_wrapper_is_bound_to |
| N5 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_an_arrow_wrapped_by_memo_forward_ref_or_use_callback_takes_the_name_the_wrapper_is_bound_to |
| N6 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_a_describe_it_or_test_callback_takes_its_first_string_argument |
| N7 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_an_anonymous_default_export_takes_the_file_stem_bare_or_inside_a_wrapper |
| N8 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_another_callback_takes_its_enclosing_units_name_and_the_callee_or_the_file_stem_at_top_level |
| N9 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_a_curried_inner_arrow_stays_anonymous_and_is_counted_as_curried |
| N10 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_a_stored_unit_list_the_apps_parse_no_longer_gives_is_refused |
| N11 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_a_curried_inner_arrow_stays_anonymous_and_is_counted_as_curried |
| N12 (first) | `shared/names.py` | SURVIVED (exit 0) | - (T11 then gained the Routed case) |
| N12 (again) | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_an_arrow_wrapped_by_memo_forward_ref_or_use_callback_takes_the_name_the_wrapper_is_bound_to |
| N13 | `shared/names.py` | killed (exit 1) | shared/test_names.py::TestNameForms::test_another_callback_takes_its_enclosing_units_name_and_the_callee_or_the_file_stem_at_top_level |
| R1 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_window_still_unit_hits_its_frozen_anonymous_query_after_it_is_saved |
| R2 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_window_still_unit_hits_its_frozen_anonymous_query_after_it_is_saved |
| R3 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_arm_passes_the_units_gate_and_its_headers_carry_the_new_name |
| R4 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_arm_passes_the_units_gate_and_its_headers_carry_the_new_name |
| R5 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRenamedUnits::test_resolve_texts_and_small_to_big_find_a_renamed_unit_by_its_app_name |
| R6 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestApplyNames::test_saved_names_go_on_in_list_order_and_a_names_file_for_other_units_is_refused |
| R7 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestApplyNames::test_saved_names_go_on_in_list_order_and_a_names_file_for_other_units_is_refused |
| R8 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRenamedUnits::test_a_renamed_arm_passes_the_units_gate_and_its_headers_carry_the_new_name |
| R8m | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesMiddle::test_a_query_naming_the_arrows_variable_returns_window_2_first_and_the_app_name_does_not |
| K1 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankMiddle::test_the_answer_at_rank_30_scored_highest_moves_to_rank_1 |
| K2 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankMiddle::test_the_answer_at_rank_30_scored_highest_moves_to_rank_1 |
| K3 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankMiddle::test_the_answer_at_rank_30_scored_highest_moves_to_rank_1 |
| K4 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankEdges::test_candidate_51_never_enters_even_with_the_best_score |
| K5 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankMiddle::test_each_step_builds_its_pinned_model_from_local_files_and_returns_its_scores |
| K6 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankMiddle::test_each_step_builds_its_pinned_model_from_local_files_and_returns_its_scores |
| K7 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankEdges::test_an_input_over_the_models_limit_is_cut_at_the_limit_query_whole_and_counted |
| K8 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankEdges::test_an_input_over_the_models_limit_is_cut_at_the_limit_query_whole_and_counted |
| K9 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankEdges::test_an_input_over_the_models_limit_is_cut_at_the_limit_query_whole_and_counted |
| K10 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankBad::test_a_constant_score_reranker_over_10_queries_gives_the_stacks_exact_order_and_hits |
| K11 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankEdges::test_an_input_over_the_models_limit_is_cut_at_the_limit_query_whole_and_counted |
| K12 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerankMiddle::test_each_step_builds_its_pinned_model_from_local_files_and_returns_its_scores |
| A1 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_query_naming_a_small_renamed_arrow_finds_it_first_only_when_its_text_carries_the_header |
| A1m | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_query_naming_a_small_renamed_arrow_finds_it_first_only_when_its_text_carries_the_header |
| A2 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_query_naming_a_small_renamed_arrow_finds_it_first_only_when_its_text_carries_the_header |
| A3 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_renamed_unit_heads_every_window_and_its_small_twin_heads_the_app_text_others_keep_round_5 |
| A4 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_renamed_unit_heads_every_window_and_its_small_twin_heads_the_app_text_others_keep_round_5 |
| A5 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_renamed_unit_heads_every_window_and_its_small_twin_heads_the_app_text_others_keep_round_5 |
| C1 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerank2k::test_6c_2k_runs_the_6c_model_at_2048_tokens_so_a_text_6c_cuts_goes_in_whole |
| C2 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerank2k::test_6c_2k_runs_the_6c_model_at_2048_tokens_so_a_text_6c_cuts_goes_in_whole |
| C3 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerank2k::test_6c_2k_runs_the_6c_model_at_2048_tokens_so_a_text_6c_cuts_goes_in_whole |
| C4 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestRerank2k::test_6c_2k_runs_the_6c_model_at_2048_tokens_so_a_text_6c_cuts_goes_in_whole |
| P1 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestStrictHit::test_a_name_header_line_is_not_a_file_line |
| P2 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestGates::test_a_changed_queries_file_fails_the_gate_and_the_frozen_one_passes |
| P3 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRecallDepth::test_gold_at_rank_50_counts_for_recall_at_50_and_rank_51_does_not |
| P4 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestKeepRule::test_a_keep_check_that_ignores_the_held_out_set_or_its_second_run_fails |
| P5 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestKeepRule::test_the_bar_for_three_rerankers_on_one_base_drops_p_0_03_and_keeps_p_0_016 |
| B1 | `shared/bm25.py` | killed (exit 1) | shared/test_bm25.py::TestCodeTokens::test_a_camel_case_identifier_is_found_from_its_split_parts |
| B2 | `shared/bm25.py` | killed (exit 1) | shared/test_retrieval.py::TestNamesEverywhere::test_a_query_naming_a_small_renamed_arrow_finds_it_first_only_when_its_text_carries_the_header |
| B3 | `shared/bm25.py` | killed (exit 1) | shared/test_bm25.py::TestSharedIdentifiers::test_only_code_shaped_tokens_and_the_unit_name_copied_whole_count_as_shared |
| B4 | `shared/bm25.py` | killed (exit 1) | shared/test_bm25.py::TestCodeTokens::test_a_camel_case_identifier_is_found_from_its_split_parts |
| B5 | `shared/bm25.py` | killed (exit 1) | shared/test_retrieval.py::TestArmsMiddle::test_bm25_returns_the_window_that_shares_the_most_rare_words_without_any_vector |
| L0 | `line-windows/main.py` | control: same as saved (exit 0) | rebuild of r6-chunks-6a-all.json vs saved, seconds left out |
| L1 | `line-windows/main.py` | killed (file differs) (exit 0) | rebuild of r6-chunks-6a-all.json vs saved, seconds left out |
| L2 | `line-windows/main.py` | killed (file differs) (exit 0) | rebuild of r6-chunks-6a-all.json vs saved, seconds left out |
| L3 | `line-windows/main.py` | killed (file differs) (exit 0) | rebuild of r6-chunks-6a-all.json vs saved, seconds left out |
| P1b | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestStrictScores::test_strict_scorer_that_marks_every_query_a_hit_fails_and_truncation_misses_are_counted |
| H1 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRerankHeader::test_a_question_naming_only_the_file_lifts_the_headerless_window_to_rank_1 |
| H2 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRerankHeader::test_a_window_without_a_header_gets_file_and_name_and_a_headed_one_is_left_alone |
| H3 | `shared/retrieval.py` | killed (exit 1) | shared/test_retrieval.py::TestRerankHeader::test_a_window_without_a_header_gets_file_and_name_and_a_headed_one_is_left_alone |
| S1 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestSiblingWindows::test_only_units_in_the_reranked_top_10_bring_siblings_and_none_comes_twice |
| S2 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestSiblingWindows::test_only_units_in_the_reranked_top_10_bring_siblings_and_none_comes_twice |
| S3 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestSiblingWindows::test_a_gold_window_outside_the_50_but_in_the_top_units_unit_lands_first |
| S4 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestSiblingWindows::test_a_gold_window_outside_the_50_but_in_the_top_units_unit_lands_first |
| S4b (S4, T36 alone) | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestSiblingWindows::test_a_sibling_tied_with_a_candidate_comes_after_it |
| S5 | `shared/rerank.py` | killed (exit 1) | shared/test_rerank.py::TestSiblingWindows::test_a_gold_window_outside_the_50_but_in_the_top_units_unit_lands_first |

Totals: 68 killed rows; the one SURVIVED row is N12's first run, killed again after the test fix.

## 8. Group counts

| Group | Brief's need and reason | Tests here | Difference |
|---|---|---|---|
| middle | 6: one normal check per new path (names, depth, rerank, keep) | 9: T1, T3, T5, T19, T22, T26, T30, T33, T34 | +3: T30 (`6a-all`), T33 (`6r1`), T34 (`6r2`), one per owner-added path |
| edge | ≥17: naming breaks at its forms and at every place keyed on a name; re-sorting breaks at the cut lines | 24: T2, T7, T8, T9, T10, T11, T12, T13, T14, T15, T16, T17, T18, T20, T21, T23, T24, T25, T27, T29, T31, T32, T35, T36 | +7 beyond the brief's 17: T20, T21, T29, T31, T32 (`6r1` header), T35 and T36 (`6r2` wall and ties) |
| bad | ≥5: a lying scorer, a fake reranker or a loose keep rule makes every number worthless | 3 new or listed (T4, T6, T28) + 2 existing (strict_hit test, queries gate test) = 5 | none |

## 9. Template checklist (items 1-5, `_template/PROTOTYPE-TEMPLATE.md:36-40`)

| # | Piece | Yes/no | Where |
|---|---|---|---|
| 1 | Before/after table with FIXED / REGRESSED / same and totals | yes | `shared/retrieval.py:1426`; for example `line-windows/output-r6.md:1665` |
| 2 | Score bars | yes | `shared/retrieval.py:578`, `:1447`; for example `output-r6.md:20` |
| 3 | Repeat runs, seconds left out, said so | yes | `shared/retrieval.py:1477`; for example `output-r6.md:1937` |
| 4 | README sections in order | yes | `README.md` sections "Round 6" and "Questions bound to fail", inside the existing order (What it shows, Candidates, Setup, Run, ..., What to look for, Expected output, Key takeaway) |
| 5 | Failure details: expected, got, why | yes | `shared/retrieval.py:1450-1457`; for example `output-r6.md:1578` |

## 10. Decision

- Final stack `6-base` + `6d` against `6-base`, by QAD19 (`output-r6.md:3655`): flips 13 / 2 in both runs, p = 0.007385 < 0.0167, 4 of 4 languages won, held-out 23 ≥ 19.
- Decision rule: the final stack beats `6-base`, so: **propose** `6d` (the jina v2 reranker over the hybrid top 50) for the app.
- Two things go with the proposal:
  - Licence: `cc-by-nc-4.0`, non-commercial. The owner must clear that before any paid use.
  - Cost: 6.7 s per query under contention on CPU, and about 11.7 GiB of peak memory per run.
- `6r2` is a clean next candidate: 3 / 0 dev and 1 / 0 held-out flips on top of `6d`. It is too small for the rule alone.

## 11. Gap to 114

- Final stack: 99/120 frozen, 100/120 repaired. The target is 114, so 15 short on the frozen set. I did not tune to it.
- Recall@50 is 109 (`output-r6.md:3646`). So even a perfect re-sort of the 50 stops at 109; 11 questions never reach the reranker.
- What the 21 misses are (section 12.2):
  - 18 search faults: 8 ranked low (group A), 5 unit found but window missing (group B), 5 vocabulary gaps (group C).
  - 2 vague questions, which no search can get right on purpose.
  - 1 wrong gold span, fixed in the repaired set.
- What could close it: `6r2` (+3 on its own), a code-aware first stage for group C (`DEFER:P4-r7-vocab-gap`), and a reranker that reads paths without losing other hits (`DEFER:P4-r7-header-rerank`).

## 12. Miss repair

### 12.1 Start point and method

- Stack audited: `6-base` + `6d` (section 4.8), 99/120 on the dev set, so 21 misses (`shared/data/runs/20261120-103916-p4-r6-6d-3/run-1/6d.json`; run 2 has the same ranks).
- Start file: `shared/data/runs/r6-notes/miss-audit-6base.md`, a helper's labels for the 32 `6-base` misses. 19 of the 21 `6d` misses are in it. I re-read the code for every one and did not copy any label.
- Evidence came from `shared/data/runs/r6-notes/miss_evidence.py`, exit 0 → `miss-evidence-6d.json`. For each miss it gives the top 5, the gold's rank in the saved top 50 (span, unit and file), and every chunk that overlaps the gold with the words it shares with the question.
- Decision tests, as the brief sets them:
  - Vague question: two or more code spans answer it equally well, both cited.
  - Gold span wrong: another span is the true answer and the gold is not, both cited.
  - Search fault: the gold is the single true answer, ranked below 5.

### 12.2 Labels and repaired gold

| Label | Count | Misses |
|---|---|---|
| search fault | 18 | groups A, B and C below |
| vague question | 2 | `R4-typescript-09`, `R5-python-02` |
| gold span wrong | 1 | `R4-tsx-14` |

- Vague questions are listed with their cited spans in `shared/query-labels-r6.json`, and in the README section "Questions bound to fail".
- The wrong gold is fixed in `shared/queries-r6-repaired.json`: a copy of the 120 with only `R4-tsx-14` changed, from 76-78 to 73-78, with its code proof in the file.
  - Frozen with sha256 `a841d14d0a6a586e10ba57a0340a28b11fc8f7b7e2f913eca46b2b9633270357` (`shared/data/runs/r6-notes/queries-r6-repaired.sha256`).
  - `shared/queries-r5.json` is unchanged (sha256 `c7f29ed7…`, `sha256sum` checked).
- Both scores, from `r6-notes/repaired_score.py`, exit 0:
  - `6-base`: frozen 88/120, repaired 89/120 (both runs).
  - `6d`: frozen 99/120, repaired 100/120 (both runs).
  - The keep rule keeps using the frozen 120.

### 12.3 Search-fault groups (written before any fix)

Each miss sits in one group. The groups follow from the gold's place in the evidence, checked in this order: is the gold window among the 50 the reranker sees? If not, is its unit? If not, is any of its words in the code?

| Group | Misses | Shared fact | Fix idea | Step |
|---|---|---|---|---|
| A: in the 50, ranked 6-32 by the reranker | 8: `R4-python-15`, `R4-typescript-10`, `R4-tsx-04`, `R4-tsx-07`, `R4-tsx-09`, `R4-tsx-10`, `R5-javascript-04`, `R5-javascript-08` | The gold window is a reranker input but scores below 5 others. 5287 of 8000 inputs carry no file path or unit name (`output-r6.md:3648`). 4 of these 8 gold windows have no header at all (`R4-tsx-04`, `R4-tsx-09`, `R4-tsx-10`, `R5-javascript-04`). | Give every reranker input its `file :: name` header | `6r1` |
| B: unit reached, gold window not in the 50 | 5: `R4-python-14`, `R4-javascript-03`, `R5-typescript-10`, `R5-tsx-03`, `R5-tsx-09` | A window of the gold unit is in the 50 (unit rank 1-46), but the window that holds the gold lines is not, so no re-sort can reach it. | Add the other windows of the units in the reranked top 10 as extra reranker inputs | `6r2` |
| C: question words not in the code | 5: `R4-typescript-18`, `R5-typescript-01`, `R5-typescript-07`, `R4-javascript-16`, `R5-tsx-01` | Neither the gold file nor its unit is in the 50 (except `R4-javascript-16`, whose file is at 20). The word that picks the answer out ("Khmer", "Esperanto", "Gujarati", "dimensions … measured", "undo … right away … later") is in no code line or path of the gold. | None inside this lane's limits (no LLM, no word lists tied to one naming habit). A code-aware embedding model is the route. | not fixed, `DEFER:P4-r7-vocab-gap` |

- Group C has 5 misses, and the brief says to fix every group of 2 or more. I found no general mechanism that could reach them.
  - A language-name table would only memorise the locale files.
  - Stemming does not turn "Khmer" into "km".
  - So I left it unfixed and say so here, rather than ship a fix keyed on files.

### 12.4 Deduction records (the 21 misses of `6d`)

#### R4-python-14 (python, past)

- Question: Can a response be used in a with block, and what happens when the block exits?
- Evidence: top 5 were src/requests/adapters.py:239-267; src/requests/adapters.py:226-237; src/requests/api.py:44-71; src/requests/adapters.py:262-313; src/requests/adapters.py:211-259. Gold: requests src/requests/models.py:812-816, unit `Response`. Gold rank in the saved top 50: not in top 50 (its unit: 13, its file: 8).
- What the code shows: models.py:812-816 defines `__enter__` (returns self) and `__exit__` (calls `self.close()`): exactly the with-block answer. No returned piece covers `__enter__`/`__exit__`; the top 5 are adapters.py and api.py.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group B.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-python-15 (python, past)

- Question: How are registered error handlers organized by blueprint scope, status code and exception class?
- Evidence: top 5 were src/flask/sansio/app.py:869-892; src/flask/sansio/scaffold.py:606-647; src/flask/sansio/scaffold.py:650-662; src/flask/sansio/app.py:844-898; src/flask/sansio/scaffold.py:602-660. Gold: flask src/flask/sansio/scaffold.py:110-126, unit `Scaffold`. Gold rank in the saved top 50: 7 (its unit: 5, its file: 2).
- What the code shows: scaffold.py:110-126 documents `error_handler_spec` as `{scope: {code: {class: handler}}}`: scope, status code and class, the three the question names. Top 1 app.py:869-892 `_find_error_handler` shows the lookup order, not how the handlers are stored.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Not a 6-base miss (6d lost it), so no helper label.

#### R4-javascript-03 (javascript, inside)

- Question: Where does an axis take its id and type from when it is created?
- Evidence: top 5 were src/core/core.config.js:93-104; src/core/core.config.js:71-99; src/core/core.config.js:40-53; src/core/core.config.js:78-90; src/core/core.controller.js:342-368. Gold: chartjs src/core/core.scale.js:174-177, unit `Scale`. Gold rank in the saved top 50: not in top 50 (its unit: 46, its file: 6).
- What the code shows: core.scale.js:174-177 sets `this.id = cfg.id` and `this.type = cfg.type` in the Scale constructor. The core.config.js pieces in the top 5 work out an axis's direction and default id for the config, not where a created axis takes its id and type.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, likely. It would flip on core.config.js:78-90 `id` being read as the answer to "where does it take its id from". Group B.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-javascript-16 (javascript, inside)

- Question: Which layout box dimensions does an axis start with before it is measured?
- Evidence: top 5 were src/core/core.layouts.js:345-378; src/core/core.layouts.js:179-207; src/core/core.layouts.js:218-259; src/core/core.layouts.js:449-453; src/core/core.layouts.js:85-103. Gold: chartjs src/core/core.scale.js:185-197, unit `constructor`. Gold rank in the saved top 50: not in top 50 (its unit: not in top 50, its file: 20).
- What the code shows: core.scale.js:185-197 sets top, bottom, left, right, width and height to `undefined` under `// implements box`. The top 5 are layout update and fit code that measure boxes later, not their starting values.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group C.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-typescript-09 (typescript, past)

- Question: What nested object is part of the benchmark's sample input data?
- Evidence: top 5 were packages/bench/compile-output.ts:182-190; packages/bench/compile-wrapper-cost.ts:128-132; packages/bench/compile-output.ts:192-196; packages/bench/compile-output.ts:177-180; packages/bench/compile-vs-arktype.ts:376-394. Gold: zod packages/bench/init.ts:15-19, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: not in top 50, its file: not in top 50).
- What the code shows: init.ts:15-19 is `deeplyNested` in `DATA`. object-moltar-jitless.ts:65-69 holds the same `deeplyNested` object, and compile-output.ts:165-169 builds `DATA_NESTED`; the question names neither file nor benchmark.
- Labels weighed: search fault, out: another span answers it as well. Vague question, in: object-moltar-jitless.ts:65-69 holds the same `deeplyNested` object, and compile-output.ts:165-169 builds `DATA_NESTED`; the question names neither file nor benchmark.. Gold span wrong, out: the gold lines hold the answer.
- Label: vague question, sure.
- Helper's 6-base label: "vague question" (same; re-checked from the code above, not copied).

#### R4-typescript-10 (typescript, past)

- Question: How is a square point style drawn when the point is not rotated?
- Evidence: top 5 were src/helpers/helpers.canvas.ts:167-217; src/helpers/helpers.canvas.ts:149-154; src/plugins/plugin.legend.js:324-375; src/plugins/plugin.tooltip.js:789-823; src/plugins/plugin.legend.js:298-336. Gold: chartjs src/helpers/helpers.canvas.ts:237-243, unit `drawPointLegend`. Gold rank in the saved top 50: 13 (its unit: 1, its file: 1).
- What the code shows: helpers.canvas.ts:237-243 is `case 'rect': if (!rotation) { ... ctx.rect(...) }`. No other span draws an unrotated square point; top 1 helpers.canvas.ts:167-217 is the same function's start, without the rect case.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-typescript-18 (typescript, inside)

- Question: What size units does the Khmer locale use for strings, files and arrays in its error messages?
- Evidence: top 5 were packages/zod/src/v4/locales/he.ts:5-29; packages/zod/src/v4/locales/ckb.ts:5-51; packages/zod/src/v4/locales/yo.ts:5-51; packages/zod/src/v4/locales/ko.ts:5-45; packages/zod/src/v4/locales/is.ts:5-48. Gold: zod packages/zod/src/v4/locales/km.ts:6-12, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: not in top 50, its file: not in top 50).
- What the code shows: km.ts:6-12 is the Khmer `Sizable` table for string, file and array. Every locale file has its own `Sizable` table, but only km.ts is Khmer; the word "Khmer" appears nowhere in the code or path.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group C.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-tsx-04 (tsx, inside)

- Question: Which component draws the GitHub logo icon used in the docs star pill?
- Evidence: top 5 were packages/docs/components/github-star-pill.tsx:8-10; packages/docs/components/github-star-pill.tsx:28-50; packages/docs/components/silver.tsx:48-83; packages/docs/app/og.png/route.tsx:59-106; packages/docs/app/blog/layout.tsx:15-35. Gold: zod packages/docs/components/github-star-pill.tsx:4-6, unit `GitHubMark`. Gold rank in the saved top 50: 6 (its unit: 1, its file: 1).
- What the code shows: github-star-pill.tsx:4-6 starts `function GitHubMark` and its `<svg>`. Top 1 github-star-pill.tsx:8-10 is the end of the same unit (`</svg>`), which does not show the name or the drawing.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, likely. It would flip on counting a unit-level answer (the window 8-10 carries the name header) as equally good. Group A.
- Override: the helper's 6-base audit first said "gold span wrong" ("gold lines 4-6 are too narrow to overlap"). I say "search fault". Reason: lines 4-6 hold the `GitHubMark` name and the start of its `<svg>`, which is what the question asks for; the search returned a later window of the same unit. Both labels are kept here and in `miss-audit-6base.md`.

#### R4-tsx-07 (tsx, past)

- Question: What happens when inserting a chat message whose diagram content is empty?
- Evidence: top 5 were packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-206; packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163; packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35; packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:23-33; packages/excalidraw/components/TTDDialog/Chat/ChatMessage.tsx:132-186. Gold: excalidraw packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109, unit `anonymous`. Gold rank in the saved top 50: 9 (its unit: 1, its file: 1).
- What the code shows: TextToDiagram.tsx:105-109: `handleInsertMessage` returns early when `mermaidContent.trim()` is empty. Top 1 TextToDiagram.tsx:153-206 handles other chat events, not the empty insert.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-tsx-09 (tsx, inside)

- Question: In the flip tests for several elements, how is the labeled arrow created before flipping?
- Evidence: top 5 were packages/excalidraw/actions/actionFlip.test.tsx:83-128; packages/excalidraw/tests/flip.test.tsx:461-505; packages/excalidraw/tests/flip.test.tsx:506-546; packages/excalidraw/actions/actionFlip.test.tsx:179-211; packages/excalidraw/actions/actionFlip.test.tsx:129-177. Gold: excalidraw packages/excalidraw/tests/flip.test.tsx:860-872, unit `anonymous`. Gold rank in the saved top 50: 6 (its unit: 6, its file: 2).
- What the code shows: flip.test.tsx:860-872 creates the labeled arrow inside `describe("mutliple elements")`. The returned flip tests build single elements; only this describe covers several.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-tsx-10 (tsx, inside)

- Question: Which headings appear in a blog post's table of contents, and whose subheadings are left out?
- Evidence: top 5 were packages/docs/app/blog/[slug]/page.tsx:65-100; packages/docs/components/blog-toc.tsx:25-57; packages/docs/components/blog-toc.tsx:41-62; packages/docs/components/blog-toc.tsx:35-74; packages/docs/app/blog/page.tsx:7-36. Gold: zod packages/docs/app/blog/[slug]/page.tsx:45-50, unit `Page`. Gold rank in the saved top 50: 30 (its unit: 1, its file: 1).
- What the code shows: page.tsx:45-50 filters the toc to h2s and their h3s, except under `#bug-fixes`. blog-toc.tsx (top 2-4) only renders the sections it is given.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R4-tsx-14 (tsx, past)

- Question: What does the table-of-contents scroll effect clean up when it unmounts, and when does it re-run?
- Evidence: top 5 were packages/docs/components/scroller.tsx:7-31; packages/zod/src/v4/core/memoizer.ts:295-329; packages/zod/src/v4/core/json-schema-generator.ts:112-130; packages/docs/components/blog-toc.tsx:35-74; packages/docs/components/blog-toc.tsx:25-57. Gold: zod packages/docs/components/blog-toc.tsx:76-78, unit `anonymous`. Gold rank in the saved top 50: 32 (its unit: 4, its file: 4).
- What the code shows: The cleanup is blog-toc.tsx:73-77 (`return () => {`, two `disconnect()` calls, `end.remove()`), and 78 `}, [idKey]);` says when it re-runs. The gold 76-78 starts after the two disconnect calls, so it holds only part of the cleanup.
- Labels weighed: search fault, out: the gold does not hold the whole answer. Vague question, out: no second span answers it as well. Gold span wrong, in: The gold 76-78 starts after the two disconnect calls, so it holds only part of the cleanup..
- Label: gold span wrong, likely. It would flip on reading the question as asking only about the end marker (the query's `why` says "Cleanup removes the end marker").
- Helper's 6-base label: "gold span wrong" (same; re-checked from the code above, not copied).

#### R5-python-02 (python, inside)

- Question: What error is raised when someone tries to stream a response body a second time after it was already read?
- Evidence: top 5 were src/requests/exceptions.py:138-139; src/requests/models.py:1082-1127; src/requests/utils.py:1139-1155; src/requests/adapters.py:656-715; src/requests/models.py:1091-1124. Gold: requests src/requests/models.py:958-959, unit `iter_content`. Gold rank in the saved top 50: 6 (its unit: 6, its file: 2).
- What the code shows: models.py:958-959 raises `StreamConsumedError()`. exceptions.py:138-139 defines `StreamConsumedError` ("content ... already consumed"); the question asks which error, and both name it.
- Labels weighed: search fault, out: another span answers it as well. Vague question, in: exceptions.py:138-139 defines `StreamConsumedError` ("content ... already consumed"); the question asks which error, and both name it.. Gold span wrong, out: the gold lines hold the answer.
- Label: vague question, likely. It would flip on the question asking where the error is raised.
- Helper's 6-base label: "vague question" (same; re-checked from the code above, not copied).

#### R5-javascript-04 (javascript, inside)

- Question: When an animation is stopped early, how does it keep the animated property from jumping?
- Evidence: top 5 were src/core/core.animations.js:73-132; src/core/core.animations.js:13-37; src/core/core.controller.js:1032-1042; src/core/core.animations.js:68-109; src/core/core.animations.js:21-36. Gold: chartjs src/core/core.animation.js:67-72, unit `Animation`. Gold rank in the saved top 50: 25 (its unit: 14, its file: 14).
- What the code shows: core.animation.js:67-72: `cancel()` calls `this.tick(Date.now())` "for smoother animations" before stopping. Top 1 core.animations.js:73-132 calls `cancel()` but does not show how the jump is avoided.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R5-javascript-08 (javascript, past)

- Question: How does the tooltip assemble the lines shown in its heading?
- Evidence: top 5 were src/plugins/plugin.tooltip.js:576-623; src/plugins/plugin.tooltip.js:911-962; src/plugins/plugin.tooltip.js:863-908; src/plugins/plugin.tooltip.js:964-1006; src/plugins/plugin.tooltip.js:188-221. Gold: chartjs src/plugins/plugin.tooltip.js:536-543, unit `Tooltip`. Gold rank in the saved top 50: 6 (its unit: 1, its file: 1).
- What the code shows: plugin.tooltip.js:536-543: `getTitle` joins beforeTitle, title and afterTitle into `lines`. The top 5 are the body and footer builders and drawing code; the heading is the title.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group A.
- Not a 6-base miss (6d lost it), so no helper label.

#### R5-typescript-01 (typescript, past)

- Question: In the Esperanto error messages, how is an expected type that is a class name reported differently?
- Evidence: top 5 were packages/zod/src/v4/locales/sl.ts:50-85; packages/zod/src/v4/locales/sl.ts:63-90; packages/zod/src/v4/locales/ca.ts:50-83; packages/zod/src/v4/locales/kn.ts:57-92; packages/zod/src/v4/locales/ca.ts:61-88. Gold: zod packages/zod/src/v4/locales/eo.ts:70-72, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: not in top 50, its file: not in top 50).
- What the code shows: eo.ts:70-72 reports a capitalized expected type as `instanceof`. Other locales have the same rule, but only eo.ts is Esperanto; "Esperanto" is in no code or path.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group C.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R5-typescript-07 (typescript, past)

- Question: In the Gujarati error map, how is a union failure with known discriminator options reported?
- Evidence: top 5 were packages/zod/src/v4/core/errors.ts:98-106; packages/zod/src/v4/core/errors.ts:89-96; packages/zod/src/v4/locales/pt-BR.ts:143-155; packages/zod/src/v4/locales/pt.ts:141-153; packages/zod/src/v4/locales/en.ts:104-129. Gold: zod packages/zod/src/v4/locales/gu.ts:105-109, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: not in top 50, its file: not in top 50).
- What the code shows: gu.ts:105-109 lists the discriminator options for `invalid_union`. Same rule in other locales; only gu.ts is Gujarati, and "Gujarati" is in no code or path.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group C.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R5-typescript-10 (typescript, past)

- Question: In the French error map, what word names the array type in messages?
- Evidence: top 5 were packages/zod/src/v4/locales/fr-CA.ts:5-50; packages/zod/src/v4/locales/he.ts:5-29; packages/zod/src/v4/locales/fr.ts:5-48; packages/zod/src/v4/core/util.ts:1085-1098; packages/zod/src/v4/locales/lt.ts:22-93. Gold: zod packages/zod/src/v4/locales/fr.ts:69-69, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: 3, its file: 3).
- What the code shows: fr.ts:69 maps `array: "tableau"`. fr-CA.ts has its own table, but the question says French, and fr.ts is the French locale; fr.ts reached rank 3 as a unit.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, likely. It would flip on fr-CA.ts using the same word (that would make it vague). Group B.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R5-tsx-01 (tsx, past)

- Question: After deleting the selection, when is the change recorded for undo right away and when later?
- Evidence: top 5 were packages/excalidraw/components/App.selection.ts:498-504; packages/excalidraw/components/App.selection.ts:609-663; packages/excalidraw/tests/toolDrag.test.tsx:90-106; packages/excalidraw/tests/toolDrag.test.tsx:84-122; packages/excalidraw/history.ts:97-158. Gold: excalidraw packages/excalidraw/actions/actionDeleteSelected.tsx:311-316, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: not in top 50, its file: not in top 50).
- What the code shows: actionDeleteSelected.tsx:311-316 picks `IMMEDIATELY` when something stays selected, else `EVENTUALLY`. No returned piece is from the delete action; the question says "right away" and "later" where the code says IMMEDIATELY and EVENTUALLY.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group C.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R5-tsx-03 (tsx, inside)

- Question: When is an analytics event sent for creating a link on an element?
- Evidence: top 5 were packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362; excalidraw-app/App.tsx:1035-1044; examples/with-script-in-browser/components/ExampleApp.tsx:365-383; packages/excalidraw/components/App.flowchart.ts:108-170; examples/with-script-in-browser/components/ExampleApp.tsx:361-412. Gold: excalidraw packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: 8, its file: 1).
- What the code shows: Hyperlink.tsx:157-159: `trackEvent("hyperlink", "create")` when an element without a link gets one. Top 1 Hyperlink.tsx:345-362 is another part of the same unit (opening a link), not creating one.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group B.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).

#### R5-tsx-09 (tsx, past)

- Question: When an arrow bound at both ends is flipped horizontally, what happens to its start and end heads?
- Evidence: top 5 were packages/excalidraw/actions/actionFlip.test.tsx:83-128; packages/excalidraw/actions/actionFlip.ts:114-167; packages/element/src/transform.ts:1085-1147; packages/element/src/transform.ts:1024-1079; packages/element/src/arrowEndpointText.ts:133-184. Gold: excalidraw packages/excalidraw/actions/actionFlip.test.tsx:156-158, unit `anonymous`. Gold rank in the saved top 50: not in top 50 (its unit: 1, its file: 1).
- What the code shows: actionFlip.test.tsx:156-158 flips the doubly bound arrow and expects the heads swapped. Top 1 is the same test file's earlier window; the swap is only in this window.
- Labels weighed: search fault, in: the gold is the one true answer and ranked below 5. Vague question, out: no second span answers it as well. Gold span wrong, out: the gold lines hold the answer.
- Label: search fault, sure. Group B.
- Helper's 6-base label: "search fault" (same; re-checked from the code above, not copied).


### 12.5 Step 6r1: header on every reranker input, on 6d (group A)

Run folder RDR1 = `shared/data/runs/20261120-111844-p4-r6-6r1`.

- The one change, on `6d`: each reranker input starts with `file :: name` when it does not already (`rerank_text`, `shared/retrieval.py:396-401`). The run switches it on with `rerank_header` in the step entry.
- Same model, revision, first-stage top 50 and depth.
- Tests T32 and T33; mutants H1-H3 were all killed. Suite before the runs: 75 passed, exit 0.
- Gates: `stimulus_diff.py` exit 0, `GATE PASS`, and only `rerank_input` differs from `6d`.
  - The first try declared `rerank_code` and `retrieval` too, and failed (exit 1): both arms point at the same live code files, so the gate saw them as identical.
  - That first output is kept as `RDR1/stimulus_diff.first-try.out`.
- Runs: exit 0 and 0. `network_calls` was 0. All 9 files in `code.sha256` were OK after the runs. Peak memory: 12538680 kB and 12538696 kB.
- Print: `--print-r6 6r1 RDR1 6d RDD 0.05`, exit 0, at `output-r6.md:3667-4070`.
- Input facts (`output-r6.md:4059`): 8000 inputs, no header 0 (`6d`: 5287), cuts 0.

| Set | Language | span all 6d | span all 6r1 | span inside / past 6r1 | span recall 6r1 | unit all 6d | unit all 6r1 | line |
|---|---|---|---|---|---|---|---|---|
| dev | python | 17/27/0.714 | 17/27/0.704 | 9/15/0.736 ; 8/12/0.673 | 29/29/29 | 15/27/0.676 | 14/28/0.667 | `output-r6.md:3717` |
| dev | javascript | 20/26/0.764 | 18/26/0.705 | 6/12/0.561 ; 12/14/0.848 | 27/28/28 | 17/25/0.695 | 15/26/0.657 | `:3771` |
| dev | typescript | 16/24/0.624 | 14/23/0.594 | 7/14/0.663 ; 7/9/0.525 | 24/25/25 | 15/25/0.611 | 13/24/0.573 | `:3827` |
| dev | tsx | 18/22/0.662 | 17/24/0.648 | 10/13/0.728 ; 7/11/0.569 | 25/25/27 | 20/27/0.771 | 17/28/0.705 | `:3889` |
| held-out | python | 7/9/0.783 | 6/9/0.733 | 4/5/0.867 ; 2/4/0.600 | 9/10/10 | 4/9/0.573 | 4/9/0.573 | `:3929` |
| held-out | javascript | 3/7/0.479 | 3/7/0.493 | 1/3/0.395 ; 2/4/0.592 | 9/9/9 | 2/7/0.390 | 2/7/0.401 | `:3959` |
| held-out | typescript | 3/4/0.342 | 3/4/0.374 | 2/2/0.449 ; 1/2/0.300 | 7/7/7 | 2/4/0.292 | 2/4/0.324 | `:3993` |
| held-out | tsx | 2/3/0.248 | 2/4/0.253 | 0/1/0.067 ; 2/3/0.440 | 4/4/6 | 2/3/0.263 | 2/2/0.243 | `:4033` |

- Totals (`output-r6.md:4057`):
  - Dev span-hit@5: 100/120 in both runs (6d: 99). Unit-hit@5: 106. Recall: 105/107/109.
  - Held-out: 24/40 in both runs (6d: 23). Held-out recall: 29/30/32.
  - 2-run match: stable (`:4061`).
- Keep rule (`output-r6.md:4066`):
  - Flips 3 / 2 in both runs. p = 1.0. Languages won: 1.
  - Fixed: `R4-tsx-04` and `R4-tsx-09` (both group A), and `R5-python-02` (vague). Lost: `R4-python-10`, `R4-typescript-01`.
  - Held-out flips 1 / 0 (`R6-tsx-08`).
  - Verdict: dropped (`:4069`). The stack stays `6d`.
- What it says about group A: the header fixed 2 of the 4 group-A misses whose gold window had no header. Paths lifted some wrong windows too, and that cost 2 hits elsewhere.
- Seconds per query (under contention): 6.861 and 7.174.

### 12.6 Step 6r2: sibling windows join the re-sort, on 6d (group B)

Run folder RDR2 = `shared/data/runs/20261120-115839-p4-r6-6r2`. `6r1` was dropped, so the base is still `6d`.

- The one change, on `6d`: after the re-sort, the other windows of the units in the new top 10 are scored by the same reranker and merged by score.
  - Code: `rerank_expand` and `rerank_saved(..., units=)` in `shared/rerank.py`, plus the `siblings` branch of `run_r6_rerank` in `shared/retrieval.py`.
  - Ties keep the old 50 first, and no piece comes twice.
- Tests T34-T36; mutants S1-S5 were all killed. Suite before the runs: 78 passed, exit 0.
- A smoke check on `R5-tsx-09` with a fake scorer: the sibling window 129-177 entered and hit at rank 1.
- Gates: `stimulus_diff.py` exit 0, `GATE PASS`; only `rerank_pool` differs from `6d`.
- Runs: exit 0 and 0. `network_calls` was 0. All 9 files in `code.sha256` were OK after the runs. Peak memory: 12354264 kB and 12355612 kB.
- Print: `--print-r6 6r2 RDR2 6d RDD 0.05`, exit 0, at `output-r6.md:4078-4477`.
- Input facts (`output-r6.md:4466`): 9693 inputs, 1693 more than `6d`'s 8000. Cuts 0.

| Set | Language | span all 6d | span all 6r2 | span inside / past 6r2 | span recall 6d | span recall 6r2 | unit all 6r2 | line |
|---|---|---|---|---|---|---|---|---|
| dev | python | 17/27/0.714 | 17/27/0.714 | 9/14/0.739 ; 8/13/0.690 | 29/29/29 | 29/29/29 | 15/27/0.676 | `output-r6.md:4128` |
| dev | javascript | 20/26/0.764 | 20/26/0.764 | 8/12/0.667 ; 12/14/0.861 | 27/27/28 | 27/27/28 | 17/25/0.695 | `:4182` |
| dev | typescript | 16/24/0.624 | 17/25/0.658 | 7/14/0.632 ; 10/11/0.683 | 24/25/25 | 25/26/26 | 16/25/0.631 | `:4238` |
| dev | tsx | 18/22/0.662 | 18/24/0.677 | 10/12/0.728 ; 8/12/0.626 | 25/25/27 | 27/28/29 | 20/28/0.775 | `:4296` |
| held-out | python | 7/9/0.783 | 7/9/0.783 | 4/5/0.867 ; 3/4/0.700 | 9/10/10 | 9/10/10 | 4/9/0.573 | `:4336` |
| held-out | javascript | 3/7/0.479 | 3/7/0.479 | 1/3/0.395 ; 2/4/0.562 | 9/9/9 | 9/9/9 | 2/7/0.390 | `:4366` |
| held-out | typescript | 3/4/0.342 | 4/5/0.442 | 3/3/0.600 ; 1/2/0.283 | 5/7/7 | 6/8/8 | 2/4/0.292 | `:4400` |
| held-out | tsx | 2/3/0.248 | 2/3/0.248 | 0/1/0.067 ; 2/2/0.429 | 4/4/6 | 4/4/6 | 2/3/0.253 | `:4438` |

- Totals (`output-r6.md:4464`):
  - Dev span-hit@5: 102/120 in both runs (6d: 99). Unit-hit@5: 105. Recall: 108/110/112 (6d: 105/106/109).
  - Held-out: 24/40 in both runs (6d: 23). Held-out recall: 28/31/33.
  - 2-run match: stable (`:4468`).
- Keep rule (`output-r6.md:4473`):
  - Flips 3 / 0 in both runs: `R5-typescript-10`, `R5-tsx-03` and `R5-tsx-09` fixed, all group B, and nothing lost. p = 0.25. Languages won: 2 (typescript, tsx).
  - Held-out: 24 vs 23, flips 1 / 0 (`R6-typescript-07`).
  - Verdict: dropped (`:4476`). With 0 losses, the sign test needs at least 6 clean flips for p < 0.05, and the rule needs 3 languages.
  - The fix is clean (no loss on either set), but it is too small for the rule. I did not loosen the rule.
- Seconds per query (under contention): 8.533 and 8.342, about 25% more than `6d`.

### 12.7 Before and after, per label

| Stack | Dev span-hit@5 (frozen) | Repaired 120 | search fault | vague question | gold span wrong | Misses |
|---|---|---|---|---|---|---|
| `6-base` (helper audit, R4-tsx-04 overridden) | 88 | 89 | 27 | 3 | 2 | 32 |
| `6d` (kept; section 12.4) | 99 | 100 | 18 | 2 | 1 | 21 |
| `6r1` (dropped) | 100 | 101 | 16 of group A+B+C, not re-audited | | | 20 |
| `6r2` (dropped) | 102 | 103 | 15: group B lost 3 | 2 | 1 | 18 |

- Repaired scores come from `r6-notes/repaired_score.py`, exit 0, on both runs of each step. Runs 1 and 2 match.
- The `6r` rows count the flips against `6d` (`output-r6.md:4066`, `:4473`); I did not re-audit them, because neither was kept.

### 12.8 How we decided (one miss of each label, step by step)

The method is the same for every miss: look at what came back, find where the right answer is, then ask the three label questions in turn.

**A search fault: `R5-tsx-09`.** "When an arrow bound at both ends is flipped horizontally, what happens to its start and end heads?"
1. What came back: rank 1 was `actionFlip.test.tsx:83-128`, the right file and the right test, but its first window. The gold lines are 156-158 in the same test.
2. Where the gold is: not in the saved top 50 at all, though its unit is at rank 1 (`miss-evidence-6d.json`).
3. Is it vague? Is there a second place that shows this swap? No. Only lines 156-158 flip this doubly bound arrow and check both heads.
4. Is the gold wrong? Line 156 flips, and 157-158 expect `startArrowhead` "circle" and `endArrowhead` "arrow". That is the answer.
5. So: search fault, sure. The cause is the unit being found while the window holding the gold is not. That put it in group B.
6. The fix followed from the cause: let the reranker see the unit's other windows (`6r2`). It reached rank ≤5 in both runs, but the step as a whole was too small to keep.

**A vague question: `R4-typescript-09`.** "What nested object is part of the benchmark's sample input data?"
1. What came back: nested data from `compile-output.ts` and `compile-wrapper-cost.ts`. No `init.ts` file reached the top 50.
2. Is there a second answer? Yes. `object-moltar-jitless.ts:65-69` has the very same `deeplyNested` object as the gold `init.ts:15-19`, and `compile-output.ts:165-169` builds `DATA_NESTED`.
3. Does the question pick one? No: it names no file and no benchmark. Two spans answer it equally well, so no search can be right on purpose. Vague, sure.
4. What we did: listed it in `shared/query-labels-r6.json` and in the README's "Questions bound to fail". The frozen query stays.

**A wrong gold span: `R4-tsx-14`.** "What does the table-of-contents scroll effect clean up when it unmounts, and when does it re-run?"
1. What came back: rank 4 was `blog-toc.tsx:35-74`, the same effect, read up to line 74.
2. Where the gold is: lines 76-78 (`end.remove()`, `};`, `}, [idKey]);`).
3. Read the code: the cleanup function starts at line 73 (`return () => {`), and lines 74 and 75 disconnect both observers. The question asks what the cleanup does, so the answer is 73-78. The gold starts 3 lines late and leaves out two of the three cleanup steps.
4. So: gold span wrong, likely. It would flip back if the question meant only the end marker, which is what the query's own `why` says.
5. What we did: wrote 73-78, with the code proof, into `shared/queries-r6-repaired.json`. With it, rank 4 counts and `6d` scores 100 on the repaired set.

## Deviations

- The first launch of the `6-base` runs exited 127 before Python started, because `/usr/bin/time` is not installed. Nothing was written. I deleted its 2 log files and relaunched without the wrapper.
- During run 1 of `6-base` I ran the `won >= 2` mutant on `shared/retrieval.py` for under one second, then restored it. The running process had already loaded the module.
  - After the restore the file's sha256 is `da183f06…`, the frozen value. `sha256sum --check RDB/code.sha256` gives `OK` for `shared/retrieval.py`, `shared/bm25.py` and `line-windows/main.py`.
- `shared/test_retrieval.py` shows `FAILED` in that check, because I added tests T4 and T5 while the runs went. A run does not load tests.
- From here on: no mutants and no edits while a measured run is going.
- `6a`: the background command exited 1 after both runs had exited 0. The cause was my `tail -2` over two files at the end of that command, not a run.
- `6d`, attempt 1 (`shared/data/runs/20261119-191017-p4-r6-6d`): the lane's 8 GB memory cap killed run 1 at 00:41:05 (owner note: "Killed process 3006764 python, anon-rss 8 GB"). It wrote no run JSON and no exit file; the folder holds only gate files and an empty log.
- `6d`, attempt 2 (`shared/data/runs/20261119-191927-p4-r6-6d-rerun`, cap now 24 GB): the machine went down at 01:04 during run 1. It wrote no run JSON and no exit file.
- The reboot also wiped my `/tmp` scratch folder: the gate helper, the mutation runner, the test log and the mutation table were lost.
  - `FALLBACK:LOCATION /tmp scratch→shared/data/runs/r6-notes/ because /tmp does not survive a reboot.` That folder is generated data under `shared/data/`, which the brief allows.
  - I rebuilt the 4 files there from this session's printed output: `prep_step.py`, `mutate.py`, `testlog.md`, `mutations.md`. No result came from the lost copies alone.
- `6a-all`: my first append to `line-windows/output-r6.md` broke and wrote two headers with empty blocks (a zsh word-split slip).
  - I cut the file back to its 1517 lines from before the append, then appended both prints again. The lines before 1518 did not change.
- New non-test code is now about 626 lines, over the brief's "about 600" limit. The two owner-added steps, `6a-all` and `6c-2k`, pushed it over.
  - Count method: 341 lines added to `shared/retrieval.py` and 23 to `line-windows/main.py`, both against `code-models/snapshot-r5/`, plus new `shared/names.py` (184) and `shared/rerank.py` (78). `bm25.py`, `units.py` and `scorer.py` are unchanged (`cmp` exit 0).
  - What is left adds no non-test code: the `6d` runs (code done since attempt 1), the reranker keep decision, the miss audit, and the report and docs. So I listed it here and went on, rather than stopping with only runs left.
- Order change (owner, 2026-11-20): `6a-all`, then `6c-2k`, then `6d` last, then the reranker keep decision. Each new step gets a fresh run folder.
- `6b`: after both runs I changed `print_r6`'s stability check to leave out `base_run` (`shared/retrieval.py`, print code only). So `RDBb/code.sha256` no longer matches `shared/retrieval.py`. The run code is unchanged.
- New non-test code is now 694 lines: 365 added to `shared/retrieval.py` and 23 to `line-windows/main.py` against `code-models/snapshot-r5/`, plus `shared/names.py` (184) and `shared/rerank.py` (122). The owner lifted the 600-line cap for Miss repair on 2026-11-20.
- `6r1` gate, first try: I declared `rerank_code` and `retrieval` as changed channels, but both arms point at the same live files, so the gate exited 1. I kept that output (`RDR1/stimulus_diff.first-try.out`) and re-ran declaring only `rerank_input`; exit 0.
- Single-miss groups: none. Every search-fault miss is in group A, B or C, so no round 7 single-miss list is needed.
- Group C (5 misses) was not fixed, though the brief says to fix every group of 2 or more (section 12.3, `DEFER:P4-r7-vocab-gap`).
- No fresh verifier lane ran on this diff. This lane cannot launch one (`@nohandoff`); `DEFER:P4-r6-verifier` for the orchestrator.

NEXT: owner decides on proposing `6d` (licence and cost first); round 7 tries `6r2` and a code-aware first stage for group C.

REPORT COMPLETE
