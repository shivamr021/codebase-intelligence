# P4 prototype: Semble on our 5 repos and 200 questions

Run 2026-11-23. This is a prototype measurement, kept with the other prototypes. No app code changed, and no setting of Semble or of our stack was tuned on any question.

## 1. Summary

- On the 80 untuned questions, Semble finds the answer lines in its top 5 for 24 of 80, and ours 6d for 51 of 80.
- Ours wins on every set and every language, and Semble wins only 2 questions that ours misses.
- Semble usually finds the right file (54 of 80 untuned), but returns a different piece of it, because it shows one piece per file.
- Semble returns about half as much code (median 93 lines in the top 5, against our 180), and it runs in 8.8 seconds at 336 MB.
- What it means: Semble is not a better searcher for our questions; next, decide whether its one-piece-per-file rule is worth testing on our stack.

## 2. Baseline check

Command, run from `p4-chunking/`:

```
.venv-app/bin/python -I -B semble/score.py baseline
```

Output, verbatim (`semble/out/baseline.txt`):

```
github   6d strict span-hit@5 28/40 (saved 28) OK | 6d shared-line hit@5 28/40 | 6-base shared-line hit@5 24/40
heldout  6d strict span-hit@5 23/40 (saved 23) OK | 6d shared-line hit@5 23/40 | 6-base shared-line hit@5 19/40
dev      6d strict span-hit@5 99/120 (saved 99) OK | 6d shared-line hit@5 99/120 | 6-base shared-line hit@5 88/120
BASELINE OK
exit=0
```

- The strict scores are recomputed with `span_hit` (`shared/retrieval.py:891-893`) from the saved `ranked` lists, not read from `span_ranks`.
- Our shared-line score equals our strict score on every question: 159 of the 1,000 saved 6d top 5 windows are read only in part, but none of those cuts changes a hit.

## 3. Pre-registered rules and tables

Written 2026-11-23, before any Semble search. Nothing below is changed after the run.

### What is searched

- Scope: one Semble index per repo, and each question searches only the index of its own repo. This copies our stack: `shared/retrieval.py:955-968` (`arm_rankings` builds `fixed_index` per repo and searches only `x["repo"] == repo`), and `shared/retrieval.py:543-550` in the round-4 runner.
- Semble indexes each repo folder `shared/data/<repo>` at its pin with `SembleIndex.from_path(path)` and every default: content `code`, its default model `minishlab/potion-code-16M-v2`, its 750-character chunks, its 1,000,000-byte file limit, its `.gitignore` handling, no index workers.
- Each question's full `question` text is the query, with `alpha=None` (Semble picks the weight) and `rerank=None` (Semble's default, on for code).
- Two calls per question: `search(q, top_k=5)` gives the top 5, and `search(q, top_k=10)` gives the top 10. Semble's candidate pool depends on `top_k` (`search.py:96`, `candidate_count = top_k * 5`), so its own top 5 call is the fair top 5. The count of questions where the two top 5 lists differ is reported.

### How a hit is scored

- Shared-line hit@5: `is_hit` from `shared/retrieval.py:136-139`, unchanged. A result is a hit when the repo and the file match the gold answer and its lines `start_line..end_line` share at least one line with the gold `start_line..end_line`. A question counts when any of its top 5 is a hit.
- For Semble, `file` is `chunk.file_path` (relative to the repo folder), and `start_line` and `end_line` are `chunk.start_line` and `chunk.end_line`, 1-based and inclusive (`semble/chunking/chunking.py:38-39`).
- For ours, the same rule runs on the saved top 5 windows of `run-1/6d.json` and `run-1/6-base.json`, lines `start_line..end_line`.
- Ours strict span-hit@5: `span_hit` from `shared/retrieval.py:891-893`, lines `start_line..read_end_line`, as saved.
- Semble strict span-hit: `not applicable`, because it needs our model's read limit. It is shown only if no Semble piece in any top 5 is longer than our read limit, which would then be shown.
- Semble recall@10: the same `is_hit` rule on the top 10 call, any of 10.
- Gold spans: the questions' own `repo`, `file`, `start_line`, `end_line`, the same for both systems.

### Groups

- "80 untuned" = GitHub 40 + held-out 40, shown first, then GitHub 40 and held-out 40 alone, then dev 120, then all 200.
- Test-file questions: the gold file path matches this rule: a folder named `test`, `tests`, `__tests__` or `testing`, or a file name `test_*`, `*_test.<ext>`, `*.test.*` or `*.spec.*`. It finds 14 dev, 7 held-out and 0 GitHub questions. Semble's own test mark-down rule (`semble/ranking/penalties.py:9-57`, test file names and the folders `tests?`, `__tests__`, `spec`, `testing`) picks the same 21.
- Languages: the question's `language` field: python, javascript, typescript, tsx.

### Tables (layout fixed now)

1. Main table: rows 80 untuned, GitHub 40, held-out 40, dev 120, all 200. Columns: Semble shared-line hit@5, ours 6d shared-line hit@5, ours 6d strict span-hit@5, ours 6-base shared-line hit@5, Semble recall@10.
2. Test-file table: each of the 21 questions with each system's hit@5, then the main table again without them.
3. Per-language table on the 80 untuned: Semble hit@5, ours 6d hit@5, ours 6d strict.
4. Returned code size in the top 5, per question, all 200: median and mean lines and characters. Lines are `end_line - start_line + 1` summed over the top 5. Semble characters are the length of each returned `chunk.content`. Our characters are the pinned file's lines `start_line..end_line` joined by newlines (our saved runs hold no text). Ours is also shown over the lines read (`start_line..read_end_line`).
5. Wins and losses per set: ids Semble finds and 6d misses, and the reverse, by shared-line hit@5, with counts.
6. Unreachable answers: gold files over 50,000 bytes (our app's walker skips them, `codebase-intelligence core/ingestion/walker.py:207`), and whether Semble indexed them; plus gold files Semble did not index.

### Never

- No setting of Semble or of our stack is picked or changed by looking at any question or result.
- Our stack is never rerun; only the saved `run-1/6d.json` and `run-1/6-base.json` are read.

## 4. Setup

- Install, into `p4-chunking/semble/.venv` only: `uv venv --python 3.11`, then `uv pip install "git+https://github.com/MinishLab/semble@a1ba6c18a4b0a58a3d1a15217d64bc92678d1d9d"`, exit 0 (`semble/out/install.log`).
- Installed: semble 0.7.3 from commit `a1ba6c18a4b0a58a3d1a15217d64bc92678d1d9d` (from `direct_url.json`), Python 3.11.17, model2vec 0.10.0, numpy 2.4.6, semble-grammars 0.1.2; all 32 packages pinned in `semble/requirements.txt`.
- Model: `minishlab/potion-code-16M-v2`, revision `e9d2a44ca6a05ac6685f3b23709ea57eb7352d5b`, `model.safetensors` sha256 `75cf7a6c2171b230ad19b1e7d8e0b1aee86da5a02af8e7cacedd9921d227623c` (32,490,072 bytes), in `semble/hf/`.
- Repos: each HEAD equals its pin in `shared/fetch_corpus.sh:20-24`, checked by `git rev-parse HEAD` before indexing; no checkout was done.
- Settings, all Semble defaults: content `code`, 750-character pieces (`chunking/chunking.py:12`), file limit 1,000,000 bytes (`index/files.py:9`), index workers 0, `alpha=None`, `rerank=None` (on for code, `index/index.py:320`), test-path mark-down 0.3 (`ranking/penalties.py:68`), one-piece-per-file decay 0.5 (`ranking/penalties.py:79`).
- Run environment: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `SEMBLE_CACHE_LOCATION=semble/out/semble-cache`, `PYTHONHASHSEED=0`, thread variables set to the thread count.
- Search scope: one index per repo, each question searches only its own repo, as ours does (`shared/retrieval.py:955-968` and `:543-550`). Semble's `SembleIndex.merge` (one joint index) was not used.
- Semble lines: `file` = `chunk.file_path`, `start_line`/`end_line` from `chunking/chunking.py:38-39`, 1-based and inclusive. A spot check of 364 pieces in 3 files found 0 line mismatches against the file text.
- `network_calls`: 0 in every index and search process (trial, drill resume, full run), counted by a socket audit hook.
- Fingerprint of the full run: `df687fc49fa9e4457b3c2f7aa855db14719cffcbb2f35fb26453219f67b71c1e` (results file `semble/out/results-df687fc49fa9.jsonl`, 200 rows plus a header).

## 5. Run safety

| Check | Result |
|---|---|
| Trial shape | `AllowedCPUs=0,1`, 2 threads, MemoryMax 16G, swap 0 |
| Trial repo | chartjs, the largest by tracked files (1,761; Semble indexed 749 code files, 3,578 pieces) |
| Trial questions | 20, a seeded 10% sample (seed 20261123), all searched in chartjs for timing only |
| Trial index time | 1.28 s |
| Trial seconds per question | 0.0020 s (both calls, top 5 and top 10) |
| Trial peak RSS | 166.3 MB |
| Space projection, full run, 2 threads, +20% | (1.28 s × 4,214/1,761 files + 200 × 0.002 s + 0.29 s start) × 1.2 = 4.5 s |
| Lab projection, full run, 8 threads, +20% | 4.5 s (no thread speed-up assumed); far under the 45-minute stop |
| Full run, actual | 8.84 s, exit 0, peak RSS 335.9 MB, 8 threads |

- The projection was too low by about 2 times, because excalidraw has far more code per file (12,864 pieces) than chartjs.
- Full run index times: requests 0.66 s, flask 0.35 s, chartjs 0.75 s, zod 1.60 s, excalidraw 3.74 s. Each index was freed before the next.
- Peak RSS per process: trial 166.3 MB, drill resume 169.3 MB, full run 335.9 MB. All fit 16 GB with a wide margin. No memory kill and no `WAITING-MEM` happened.
- MemAvailable before the full run was 43.8 GB, above the 16 GB bar.

Power-cut drill:

- The drill process ran the trial with a 2-second pause per question (drill only), into `out/drill-killed.jsonl`.
- After its first `PROGRESS done=1` line it was killed with `kill -9`; `drill.log.exit` holds `137`.
- Half a JSON line (`{"id": "R4-pyth`) was appended to a copy, `out/drill-copy.jsonl`, and the run resumed on it with exit 0.
- The loader logged `TORN-LAST-LINE dropped line 3 (15 bytes)` and `RESUME already=1`, and dropped nothing else.
- The final copy has the same 20 question ids and the same top 5 and top 10 lists as the uninterrupted trial file: both checks `True`.
- A copy with a bad middle line (`out/drill-badmiddle.jsonl`) stopped with `BRIEF-WRONG results torn at line 4` and exit 3.
- Result: pass. The loader did not need a fix.

## 6. Tables

All tables are printed by `.venv-app/bin/python -I -B semble/score.py report <results file>`, exit 0, saved in `semble/out/tables.md`.

### Main table

| Set | n | Semble shared-line hit@5 | Ours 6d shared-line hit@5 | Ours 6d strict span-hit@5 | Ours 6-base shared-line hit@5 | Semble recall@10 |
|---|---|---|---|---|---|---|
| 80 untuned (github+heldout) | 80 | 24/80 (30%) | 51/80 (64%) | 51/80 (64%) | 43/80 (54%) | 34/80 (42%) |
| github 40 | 40 | 19/40 (48%) | 28/40 (70%) | 28/40 (70%) | 24/40 (60%) | 26/40 (65%) |
| heldout 40 | 40 | 5/40 (12%) | 23/40 (58%) | 23/40 (58%) | 19/40 (48%) | 8/40 (20%) |
| dev 120 | 120 | 46/120 (38%) | 99/120 (82%) | 99/120 (82%) | 88/120 (73%) | 51/120 (42%) |
| all 200 | 200 | 70/200 (35%) | 150/200 (75%) | 150/200 (75%) | 131/200 (66%) | 85/200 (42%) |

- Semble strict span-hit@5: not applicable. 21 of the 1,000 Semble top 5 pieces are longer than our read limit of 510 content tokens, measured on whole lines with our pinned tokenizer (largest 1,282 tokens, `R4-javascript-04`, `packages/excalidraw/fonts/Excalifont/index.ts:11-120`).
- Even Semble's recall@10 (42% untuned) is below ours at 5 (64%).

### Answers in test files

The rule (`score.py`, `TEST_RE`): a folder `test`, `tests`, `__tests__` or `testing`, or a file `test_*`, `*_test.<ext>`, `*.test.*`, `*.spec.*`. It finds 21 questions: 14 dev, 7 held-out, 0 GitHub. Semble's own test rule picks the same 21.

| id | gold file | Semble hit@5 | Ours 6d hit@5 |
|---|---|---|---|
| R6-tsx-02 | excalidraw/packages/excalidraw/tests/elementLocking.test.tsx | no | no |
| R6-tsx-03 | excalidraw/packages/excalidraw/tests/dragCreate.test.tsx | no | no |
| R6-tsx-04 | excalidraw/packages/element/tests/frame.test.tsx | no | no |
| R6-tsx-05 | excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx | no | yes |
| R6-tsx-06 | excalidraw/packages/excalidraw/actions/actionProperties.test.tsx | no | yes |
| R6-tsx-08 | excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx | no | no |
| R6-tsx-09 | excalidraw/packages/excalidraw/components/Stats/stats.test.tsx | no | no |
| R4-tsx-01 | excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx | no | yes |
| R4-tsx-03 | excalidraw/packages/excalidraw/components/Stats/stats.test.tsx | no | yes |
| R4-tsx-05 | excalidraw/packages/excalidraw/tests/fitToContent.test.tsx | yes | yes |
| R4-tsx-09 | excalidraw/packages/excalidraw/tests/flip.test.tsx | no | no |
| R4-tsx-11 | excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx | no | yes |
| R4-tsx-13 | excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx | no | yes |
| R4-tsx-15 | excalidraw/packages/element/tests/resize.test.tsx | no | yes |
| R4-tsx-17 | excalidraw/packages/excalidraw/tests/search.test.tsx | no | yes |
| R5-python-10 | requests/tests/testserver/server.py | no | yes |
| R5-tsx-04 | excalidraw/packages/excalidraw/tests/excalidraw.test.tsx | no | yes |
| R5-tsx-05 | excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx | no | yes |
| R5-tsx-07 | excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx | no | yes |
| R5-tsx-09 | excalidraw/packages/excalidraw/actions/actionFlip.test.tsx | no | no |
| R5-tsx-10 | excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx | no | yes |

Totals: Semble 1/21, ours 6d 14/21 (ours strict is the same as ours shared-line on all 21).

Main table without the 21 test-file questions:

| Set | n | Semble shared-line hit@5 | Ours 6d shared-line hit@5 | Ours 6d strict span-hit@5 | Ours 6-base shared-line hit@5 | Semble recall@10 |
|---|---|---|---|---|---|---|
| 80 untuned (github+heldout) | 73 | 24/73 (33%) | 49/73 (67%) | 49/73 (67%) | 41/73 (56%) | 34/73 (47%) |
| github 40 | 40 | 19/40 (48%) | 28/40 (70%) | 28/40 (70%) | 24/40 (60%) | 26/40 (65%) |
| heldout 40 | 33 | 5/33 (15%) | 21/33 (64%) | 21/33 (64%) | 17/33 (52%) | 8/33 (24%) |
| dev 120 | 106 | 45/106 (42%) | 87/106 (82%) | 87/106 (82%) | 78/106 (74%) | 50/106 (47%) |
| all 200 | 179 | 69/179 (39%) | 136/179 (76%) | 136/179 (76%) | 119/179 (66%) | 84/179 (47%) |

### Per language, 80 untuned

| Language | n | Semble hit@5 | Ours 6d hit@5 | Ours 6d strict |
|---|---|---|---|---|
| python | 20 | 10/20 (50%) | 19/20 (95%) | 19/20 (95%) |
| javascript | 20 | 8/20 (40%) | 15/20 (75%) | 15/20 (75%) |
| typescript | 20 | 4/20 (20%) | 10/20 (50%) | 10/20 (50%) |
| tsx | 20 | 2/20 (10%) | 7/20 (35%) | 7/20 (35%) |

### Returned code size in the top 5 (per question, all 200)

| System | median lines | mean lines | median characters | mean characters |
|---|---|---|---|---|
| Semble | 93 | 97.1 | 3270 | 3605 |
| Ours 6d (lines start..end) | 180 | 178.2 | 6443 | 6145 |
| Ours 6d (lines read, start..read_end) | 178 | 176.7 | 6430 | 6117 |

## 7. Wins, losses and unreachable answers

By shared-line hit@5, Semble against ours 6d:

- GitHub, Semble finds and 6d misses (1): R7-tsx-09.
- GitHub, 6d finds and Semble misses (10): R7-python-05, R7-python-09, R7-javascript-05, R7-javascript-09, R7-typescript-04, R7-typescript-06, R7-typescript-09, R7-tsx-02, R7-tsx-06, R7-tsx-07.
- Held-out, Semble finds and 6d misses (1): R6-typescript-03.
- Held-out, 6d finds and Semble misses (19): R6-python-01, R6-python-03, R6-python-04, R6-python-05, R6-python-06, R6-python-07, R6-python-08, R6-javascript-01, R6-javascript-02, R6-javascript-03, R6-javascript-08, R6-javascript-10, R6-typescript-01, R6-typescript-02, R6-typescript-04, R6-typescript-10, R6-tsx-05, R6-tsx-06, R6-tsx-07.
- Dev, Semble finds and 6d misses (0): none.
- Dev, 6d finds and Semble misses (53): R4-python-03, R4-python-04, R4-python-07, R4-python-10, R4-python-12, R4-python-16, R4-javascript-02, R4-javascript-08, R4-javascript-13, R4-javascript-14, R4-javascript-17, R4-javascript-18, R4-javascript-19, R4-javascript-20, R4-typescript-01, R4-typescript-02, R4-typescript-05, R4-typescript-06, R4-typescript-07, R4-typescript-12, R4-typescript-14, R4-typescript-19, R4-typescript-20, R4-tsx-01, R4-tsx-03, R4-tsx-06, R4-tsx-08, R4-tsx-11, R4-tsx-13, R4-tsx-15, R4-tsx-17, R4-tsx-18, R5-python-01, R5-python-03, R5-python-04, R5-python-07, R5-python-08, R5-python-10, R5-javascript-02, R5-javascript-03, R5-javascript-06, R5-javascript-07, R5-javascript-09, R5-javascript-10, R5-typescript-02, R5-typescript-03, R5-typescript-04, R5-typescript-06, R5-tsx-02, R5-tsx-04, R5-tsx-05, R5-tsx-07, R5-tsx-10.

Unreachable answers:

- Gold files over 50,000 bytes, which our walker skips (`codebase-intelligence core/ingestion/walker.py:207`): none of the 200, checked by file size on disk.
- Gold files Semble did not index: none of the 200, checked against Semble's indexed file lists (`semble/out/state-df687fc49fa9-procs.json`).

## 8. Open doubts

These are extra checks, not pre-registered; they change no number above.

- One piece per file. Semble usually finds the right file: file hit@5 is 30/40 GitHub, 24/40 held-out and 92/120 dev, near ours (33, 28 and 111). Its file decay (`ranking/penalties.py:76-79`) then shows only one piece per file, so the answer lines are often missing. Semble's own benchmark mostly scores by file (`benchmarks/data.py`, `target_matches_location`), which hides this.
- Top 5 call against top 10 call. For 170 of 200 questions, the `top_k=5` list differs from the first 5 of the `top_k=10` list, because the candidate pool is `top_k * 5`. Using the first 5 of the top 10 instead gives 20, 5 and 39 hits (GitHub, held-out, dev) instead of 19, 5 and 46. The pre-registered top 5 call stays the number.
- Test-file mark-down. Semble scores test paths at 0.3 times (`ranking/penalties.py:68`), and it gets 1 of 21 test-file answers. Without those 21 it still trails ours: 24/73 against 49/73 on the untuned set.
- Piece size. Semble pieces are about 750 characters, so its top 5 carries about half our code. 21 of its pieces would be cut by our model's read limit; Semble itself has no such limit, since its model reads the whole piece.
- Scope and question style. Both systems search one repo at a time. Our questions are long natural-language questions; Semble gives them an even 0.5 semantic and 0.5 keyword weight (`ranking/boosting.py:82`, `resolve_alpha`), and its static model may suit short keyword queries better. This was not tested, by the no-tuning rule.
- The trial searched all 20 sampled questions in the chartjs index, so its seconds per question are a timing guide only, not a score.

REPORT COMPLETE
