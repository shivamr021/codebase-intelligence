# REPORT qf-p4-lab2-gte-f2: gte reranker on the F2 three-list pool (2026-11-21)

Paths: `P4` = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`; lane folder `P4/gte-f2/`; run folder `P4/shared/data/runs/20261121-104650-p4-lab2-gte-f2/` (call it `RUN`). Every number below comes from `RUN/run-{1,2}/gte-F2.json` or a file named beside it. A claim with no proof is labelled `UNPROVEN`.

## 0. Experiment proposal (tier 0 probe; owner's go 2026-11-21 "Yes, add lane (Recommended)" counts as approval)
- Question: do the F2 pool (bge + BM25 + code-embedding list, RRF K=60, 50) and the gte reranker add up? Alone each scored dev 101 vs 99 for `6d`, with different fixes.
- Hypothesis (pre-registered, falsifiable): `gte-F2` dev strict span-hit@5 is above both 101 values and passes the keep rule vs `6d` (>=6 fixes, 0 losses, >=3 languages, both runs). The null is "fix sets do not add up".
- Arm: `gte-F2` = F2 pools, `Alibaba-NLP/gte-reranker-modernbert-base` rev `f7481e6055501a30fb19d090657df9ec1f79ab2c`, fp32 torch CPU, max length 8192, raw logit, batch 4, 8 threads (settings identical to the `gte-6d` cache header so its lines are reused), top-5 cut. Only the reranker differs from arm `F2` (stimulus_diff exit 0: `logs/stimulus_diff.out`).
- Measure: dev 120 strict span-hit@5 (primary, keep rule vs `6d`), with-alternates, held-out 40, GitHub 40 (read only after the dev verdict is written), unit-hit@5, near@10, recall@50, per-language hit@5. Side rows with no verdict: vs `F2`, vs `gte-6d` (flip tables, fix-set overlap), G-B.
- Runs: 2. Run 2 re-scores a seeded sample (500 pairs, seed 20261121) with `run=2` settings plus re-ranks all 200 queries; max abs diff must be <= 1e-4.
- Gates before any measured run: Gate 1 (jina on F2 pools == saved F2 ranks) and Gate 2 (gte cache on 6-base pools == saved `gte-6d` ranks): `gte-f2/logs/gates.out`.
- Not tuned: nothing is tuned; no hyper-parameter was changed after seeing any result.

### Dev verdict (written 2026-11-21 BEFORE held-out and GitHub were read; source `gte-f2/logs/tables-dev.md`, run JSONs `.../20261121-104650-p4-lab2-gte-f2/run-{1,2}/gte-F2.json`)
- Hypothesis half 1 (dev above both 101s): SUPPORTED. `gte-F2` dev strict@5 = 104 in run 1 and run 2 (6d 99, F2 101, gte-6d 101).
- Hypothesis half 2 (keep rule vs `6d`): REJECTED. Both runs: 8 fixes in 3 languages, but 3 losses (`R4-typescript-12`, `R5-python-08`, `R5-typescript-04`). The bar needs 0 losses. Verdict: **keep 6d**.
- Run 2 match: max abs diff 2.5e-06 over 500 re-scored pairs (limit 1e-4). `network_calls` 0 in both runs.

## 1. Result
- Changed: new lane `P4/gte-f2/` (619 non-test lines); arm `gte-F2` = F2 pools plus gte reranker.
- Verified: dev 104, held-out 29, GitHub 29 in 2 matching runs; `network_calls` 0; both Gates pass; tests exit 0.
- Blocker: verdict keep 6d; 8 fixes in 3 languages but 3 losses, bar is 0 (section 4).
- Next: see the `NEXT:` line at the end; no more `gte-F2` runs needed.

Final non-test line count of `P4/gte-f2/`: **619** lines (`cachelib.py` 41, `rankcore.py` 37, `lab.py` 190, `tables.py` 77, `speed.py` 74, `timed.py` 68, `mutate.py` 62, `run_heavy.sh` 22, `drill.sh` 37, `logs/run-speed.sh` 11), counted with `wc -l`. Over the 500-line soft cap (owner accepted overruns, 2026-11-21). What was left when the count passed 500: the speed row, the drill and this report; all three are done, nothing is left out. Core product logic is 268 lines (`cachelib.py`, `rankcore.py`, `lab.py`); the rest is runners, timing and the mutation harness. Tests: 182 lines (`test_gtef2.py`).

## 2. Setup
- Arm change vs `F2`: only the reranker. `stimulus_diff.py` over 9 channels (3 query sets, pools, reranker inputs, scorer, resort, cut, reranker): 8 identical, `reranker` differs as declared, exit 0 (`RUN/stimulus_diff.out`, manifest `RUN/stimulus-manifest.json`).
- Reranker: `Alibaba-NLP/gte-reranker-modernbert-base`, revision `f7481e6055501a30fb19d090657df9ec1f79ab2c`, `model.safetensors` sha256 `13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31` (checked by `score.py:load_scorer` before every scoring run). Card quotes: `license: apache-2.0` (`rerankers/cards/Alibaba-NLP--gte-reranker-modernbert-base.md:2`); score formula `scores = model(**inputs, return_dict=True).logits.view(-1, ).float()` (same file:69), i.e. the raw logit; model input limit `Max Input Length: 8192 tokens` (same file:28). No prefix or instruction. We keep the round-1 `max_length` 8192 (the card example uses 512).
- Settings (identical to the `gte-6d` cache header, so its lines are reused): batch 4, threads 8, fp32, CPU, max_length 8192, torch `2.9.1+cpu`, transformers `4.57.6`, tokenizers `0.22.2` (`rerankers/.venv`, used as is, nothing installed). Evaluation code ran in `P4/.venv-app` as in round 1 (it holds `fastembed`, which `shared/retrieval.py` needs; `rerankers/.venv` does not).
- Hashes (`RUN/hashes.txt`): `shared/rerank.py` `68a650e7...9185920`; `shared/retrieval.py` `f5d09745...dcd4795`; `queries-r5.json` `c7f29ed7...0eb5`; `queries-r6-heldout.json` `7a5aee2b...b5eb`; `queries-r7-github.json` `b8523729...95e4` (equals the pinned value); chunk files `f8868e26...1f44`, `0085661b...8008`; round-1 gte cache `189a297b...c04e`; my cache `gte-f2/data/scores-gte-6d-f2-4d192fe85064.jsonl` `b9465750...67e3a`; run-2 cache `f4757ced...4721`.
- Reuse split (`lab.py prep`, `gte-f2/logs/` plus run output): F2 run 1 and run 2 pools are identical for all 200 questions (checked in the probe: 200/200 equal), so one pair set covers both runs: 9915 distinct (question, text) pairs; 7688 reused from the round-1 gte cache (settings matched exactly); 2227 scored now (new cache `scores-gte-6d-f2-4d192fe85064.jsonl`, same settings fingerprint `4d192fe8506413e7...`). No chunk id lacked a text (0 of 14385 ids missing for the pools).
- Scoring run 1: 2227 pairs, 330.55 s, peak RSS 1274 MB, `NETWORK calls=0`, exit 0 (`gte-f2/logs/score1.log`, `.exit` 0; facts file `scores-gte-6d-f2-...facts-1795258037.json`). Pinned to CPUs `8-15,24-31`, `MemoryMax=8G`, `MemorySwapMax=0`, no timing taken from it.
- Run 2: seeded sample 500 pairs (seed 20261121, taken over all 9915 pairs, so it mixes reused and new pairs) re-scored under `run=2` settings (fingerprint `f53e838f63a8`): 500 pairs, 80.43 s, peak RSS 1226 MB, 0 network calls, max abs diff to run 1 = **2.5034e-06** (limit 1e-4), match. Run 2 then re-ranked all 200 queries with those scores laid over run 1.
- Run safety: (1) settings in every result: run JSON `settings` plus cache headers. (2) restart-safe writes: run JSON via `arms.save` (`os.link`, write-once), score cache one fsynced line per append, the lane reader never rewrites a cache it reads (test b2). (3) alive proof: `.pid`, `PROGRESS` lines and `.exit` from `score.py` + `run_heavy.sh`. (4) Space-sized trial: not run as specified, `FALLBACK:TRIAL 1%-sample-plus-64-longest at 16G/2 threads -> the 100-pair length-band speed sample at 2 threads plus the real full runs under an 8G cap because the heavy code is round-1 `score.py` unchanged and the full run is only 2227 pairs (peak 1274 MB, far under 16 GB)`. (5) Power-cut drill: done on 60 pairs: uninterrupted run A vs run B killed with `kill -9` after `PROGRESS done=12 total=60`, then resumed (`12 cached, 48 to score`): same 60 keys, max abs diff 0.0, no torn line used. `DRILL PASS` (`RUN/drill.out`, `gte-f2/drill.sh`).
- Memory: peak RSS 1226-1274 MB per scoring process, 1137-1150 MB in the speed steps. Fits 16 GB, not near it.
- Lock and CPU rules: timed steps ran inside `flock .lab-timing.lock`, pinned with `systemd-run --user --scope -p AllowedCPUs=... -p MemoryMax=8G -p MemorySwapMax=0`. Busy percent of CPUs `0-7,16-23` at start was 2.6-9.5% (all under the 10% limit); the scope's own `cpu.pressure some avg10` at the end was 0.0 for all 7 steps; lock waits 0.0-6.96 min (not counted against time). `lscpu -e=CPU,CORE,CACHE` was only read for its first rows (L3 id column `0`); the proof of the two halves is `/sys/devices/system/cpu/cpu0/cache/index3/size` = 98304K and `cpu8/...` = 32768K, matching the brief.

## 3. Gate result
`gte-f2/logs/gates.out` (also `RUN/gates.out`), command `P4/.venv-app/bin/python -B gte-f2/lab.py gates`, exit 0, last line `GATES PASS`:
- Gate 1 (jina scores from the two files with settings fingerprint `70ee21e7ff95`, my rerank code, F2 pools): run 1 200/200 and run 2 200/200 questions have the saved F2 order (all 50 ids in order, dev + held-out + GitHub). No pair was missing from both files.
- Gate 2 (gte round-1 cache on the 6-base pools, my rerank code): run 1 200/200 and run 2 200/200 equal to the saved `gte-6d` ranks (run 2 with the saved run-2 overlay cache).
- Note: gate 1 run 2 uses run-1 jina scores without the 500-pair override; the saved F2 run-2 re-score had max abs diff 0.0 (`F2.json` run 2 `rescore`), so the order is the same.

## 4. Arms: `gte-F2`
Source of every table: `RUN/tables-all.md` (command `P4/.venv-app/bin/python -B gte-f2/tables.py RUN all`, exit 0). Run 1 and run 2 give identical numbers and identical per-question hits for all four arms.

| arm / part | dev strict | dev with-alt | held-out strict | GitHub strict | dev unit@5 | dev near@10 | dev recall@50 | held-out / GitHub with-alt |
|---|---|---|---|---|---|---|---|---|
| **gte-F2** run 1 | **104** | **106** | **29** | **29** | 106 | 107 | 113 | 29 / 29 |
| **gte-F2** run 2 | **104** | **106** | **29** | **29** | 106 | 107 | 113 | 29 / 29 |
| 6d (baseline) | 99 | 103 | 23 | 28 | 104 | 101 | 109 | 23 / 28 |
| F2 | 101 | 103 | 23 | 27 | 106 | 103 | 113 | 23 / 27 |
| gte-6d | 101 | 104 | 28 | 28 | 105 | 104 | 109 | 28 / 28 |

Held-out unit@5 / near@10 / recall@50: gte-F2 31 / 32 / 33; 6d 23 / 25 / 32; F2 23 / 25 / 33; gte-6d 29 / 31 / 32. GitHub unit@5 / near@10 / recall@50: gte-F2 24 / 31 / 34; 6d 22 / 30 / 32; F2 21 / 29 / 34; gte-6d 24 / 30 / 32.

Per-language strict hit@5, run 1 (javascript / python / tsx / typescript):
- dev (30 each): gte-F2 26 / 29 / 26 / 23; 6d 26 / 27 / 22 / 24; F2 26 / 28 / 24 / 23; gte-6d 26 / 28 / 24 / 23.
- held-out (10 each): gte-F2 7 / 10 / 7 / 5; 6d 7 / 9 / 3 / 4.
- GitHub (10 each): gte-F2 8 / 10 / 5 / 6; 6d 8 / 10 / 4 / 6.

2-run match: ranks and hits identical in both runs; score diff 2.5034e-06 over 500 pairs (limit 1e-4); `network_calls` 0 and 0.

Keep rule, primary verdict `gte-F2` vs `6d` (dev, strict span-hit@5; `rerankers/keeprule.py` through `gte-f2/rankcore.py:verdict`, cross-checked equal to `pool-recall/pool.py` `keep_rule`): **keep 6d**.
- Run 1 and run 2 each: 8 fixes (`R4-python-14`, `R4-python-15`, `R4-typescript-10`, `R4-tsx-07`, `R4-tsx-09`, `R5-python-02`, `R5-tsx-03`, `R5-tsx-09`) in 3 languages (python, typescript, tsx); 3 losses (`R4-typescript-12`, `R5-python-08`, `R5-typescript-04`). Fails only the 0-loss bar.

### Flip tables (per question; every question where any arm differs from `6d`)
**dev**: questions where any arm differs from 6d (hit = strict span-hit@5; run 2 identical to run 1 for all four arms: True)

| question | lang | 6d | F2 | gte-6d | gte-F2 | gte-F2 vs 6d |
|---|---|---|---|---|---|---|
| R4-python-14 | python | miss | miss | miss | hit | fix |
| R4-python-15 | python | miss | miss | hit | hit | fix |
| R4-typescript-10 | typescript | miss | miss | hit | hit | fix |
| R4-typescript-12 | typescript | hit | hit | miss | miss | LOSS |
| R4-tsx-07 | tsx | miss | miss | hit | hit | fix |
| R4-tsx-09 | tsx | miss | miss | hit | hit | fix |
| R5-python-02 | python | miss | hit | hit | hit | fix |
| R5-python-08 | python | hit | hit | miss | miss | LOSS |
| R5-typescript-04 | typescript | hit | miss | miss | miss | LOSS |
| R5-tsx-03 | tsx | miss | hit | miss | hit | fix |
| R5-tsx-09 | tsx | miss | hit | miss | hit | fix |

**heldout**: questions where any arm differs from 6d (hit = strict span-hit@5; run 2 identical to run 1 for all four arms: True)

| question | lang | 6d | F2 | gte-6d | gte-F2 | gte-F2 vs 6d |
|---|---|---|---|---|---|---|
| R6-python-02 | python | miss | miss | hit | hit | fix |
| R6-javascript-01 | javascript | hit | miss | hit | hit | same |
| R6-typescript-01 | typescript | hit | hit | miss | miss | LOSS |
| R6-typescript-03 | typescript | miss | miss | hit | hit | fix |
| R6-typescript-05 | typescript | miss | miss | hit | miss | same |
| R6-typescript-06 | typescript | miss | miss | hit | hit | fix |
| R6-tsx-01 | tsx | miss | miss | miss | hit | fix |
| R6-tsx-03 | tsx | miss | hit | miss | hit | fix |
| R6-tsx-04 | tsx | miss | miss | hit | miss | same |
| R6-tsx-08 | tsx | miss | miss | hit | hit | fix |
| R6-tsx-10 | tsx | miss | miss | miss | hit | fix |

**github**: questions where any arm differs from 6d (hit = strict span-hit@5; run 2 identical to run 1 for all four arms: True)

| question | lang | 6d | F2 | gte-6d | gte-F2 | gte-F2 vs 6d |
|---|---|---|---|---|---|---|
| R7-javascript-01 | javascript | hit | hit | miss | miss | LOSS |
| R7-javascript-03 | javascript | miss | miss | hit | hit | fix |
| R7-typescript-09 | typescript | hit | miss | hit | hit | same |
| R7-tsx-01 | tsx | miss | miss | miss | hit | fix |

Side rows, no verdict (counts from `RUN/tables-all.md`):
- `gte-F2` vs `F2`: dev 5 fixes (`R4-python-14`, `R4-python-15`, `R4-tsx-07`, `R4-tsx-09`, `R4-typescript-10`), 2 losses (`R4-typescript-12`, `R5-python-08`); held-out 7 fixes, 1 loss; GitHub 3 fixes, 1 loss.
- `gte-F2` vs `gte-6d`: dev 3 fixes (`R4-python-14`, `R5-tsx-03`, `R5-tsx-09`), 0 losses; held-out 3 fixes (`R6-tsx-01`, `R6-tsx-03`, `R6-tsx-10`), 2 losses (`R6-tsx-04`, `R6-typescript-05`); GitHub 1 fix (`R7-tsx-01`), 0 losses.
- G-B (`P4/rerankers/gb.py`): SKIPPED. `gb.py` replays the saved 6-base, 6d and 6r2 runs of the replay code (`replay-scratch/lib.py:40`, `run("6d")`, `run("6-base")`, `run("6r2")`); it has no input for the F2 pool, so a `gte-F2` G-B row would need an edit to read-only replay code.

### 4b Fix-set overlap (dev; fixes vs 6d; same in run 1 and run 2)
| source of the fix | count | questions |
|---|---|---|
| F2 only (pool helps, gte alone does not) | 2 | `R5-tsx-03`, `R5-tsx-09` |
| gte only (reranker helps, F2 alone does not) | 4 | `R4-python-15`, `R4-tsx-07`, `R4-tsx-09`, `R4-typescript-10` |
| both alone (counted once) | 1 | `R5-python-02` |
| both needed (neither alone fixes it) | 1 | `R4-python-14` |
| combined `gte-F2` | 8 | the 2 + 4 + 1 + 1 above |
| fixed by F2 or gte alone, lost by combining | 0 | - |

Answer to the lane question ("do they add up?"): partly, yes on fixes. 7 of the 8 combined fixes are the union of the two alone sets (3 from F2 + 5 from gte, 1 shared = 7), plus 1 new fix that needs both; nothing either one fixed is lost. On losses no: the 3 dev losses vs `6d` are exactly the `gte-6d` losses (`gte-F2` vs `gte-6d` has 0 losses), so the F2 pool does not remove them.

**Keep-rule result:** keep 6d (both runs).
**Tried and learned:** pool recall (F2) and reranker quality (gte) are complementary: dev 104 vs 101 each alone, and `gte-F2` is the best arm measured so far on all three query sets (dev 104, held-out 29, GitHub 29). The block is not the pool but gte's three dev losses; the 0-loss rule treats them as disqualifying however many fixes come with them.
**Memory:** peak RSS 1274 MB (run 1 scoring), 1226 MB (run 2 sample); fits 16 GB.

**Speed** (seconds per query = 50 pairs; sample = 10 seeded questions, 10 length bands of input tokens x 10 pairs = 100 pairs, 32..819 tokens, grouped by question, batch 4; `RUN/speed.jsonl`; all timings `void_load` false). `lab ISA` label: these are fp32 torch runs on a Zen 5 CPU with `avx512_bf16/vnni`; the torch fp32 path does not use bf16, and one extra timing with `ONEDNN_MAX_CPU_ISA=AVX2` is given as a plain-CPU stand-in.
| layout | timing 1 | timing 2 | ratio | flag |
|---|---|---|---|---|
| 8 threads, CPUs 0-7 | 9.57 s | 6.86 s | 1.39 | `NOISY` (over 1.15) |
| 2 threads, one core two hyper-threads (CPUs 0,16) | 21.95 s | 24.26 s | 1.11 | ok |
| 2 threads, two cores (CPUs 0,1) | 24.04 s | 23.79 s | 1.01 | ok |
| 2 threads, CPUs 0,1, `ONEDNN_MAX_CPU_ISA=AVX2` (one timing) | 22.64 s | - | - | stand-in |
- At 2 threads gte costs about 22-24 s per query, over the 3 s limit: **too slow for Space**. At 8 threads about 7-10 s per query (noisy).
- Projected vs actual: 8-thread mean 0.1644 s/pair x 2227 pairs = 366.1 s (6.1 min) vs actual 330.55 s (5.5 min): error +10.8%. For the 500-pair run-2 sample: projected 82.2 s vs actual 80.43 s: +2.2%. (The sample's longest input is 819 tokens, so the projection for inputs near the 8192 cut is `UNPROVEN`.)

## 5. Summary table
| arm | dev | with-alt | held-out | GitHub | unit@5 (dev) | recall@50 (dev) | peak RSS | s/query at 2 threads | verdict |
|---|---|---|---|---|---|---|---|---|---|
| gte-F2 | 104 | 106 | 29 | 29 | 106 | 113 | 1274 MB | 22-24 (too slow for Space) | keep 6d (3 losses) |
| 6d (reference) | 99 | 103 | 23 | 28 | 104 | 109 | - | not timed here | baseline |
| F2 (reference, other lane) | 101 | 103 | 23 | 27 | 106 | 113 | 2493 MB (`F2.json`) | not timed here | keep 6d |
| gte-6d (reference, round 1) | 101 | 104 | 28 | 28 | 105 | 109 | 1605 MB | 51.3 (round-1 projection x1.2) | keep 6d |

## 6. Tests
Command: `cd P4 && PYTHONDONTWRITEBYTECODE=1 rerankers/.venv/bin/python -m pytest -q -p no:cacheprovider gte-f2` -> `16 passed in 0.01s`, **exit 0** (`RUN/tests-final.out`). Real models are never loaded; every expectation is a hand-worked literal.

**Group counts** (counted from `gte-f2/test_gtef2.py`): middle 5 (one per new path: cache reuse m1, pair plan m2, merged-score rerank m3, keep verdict m4, overlap table m5); edges 3 named by the brief (e1, e2, e3) plus 4 keep-rule bar cases required by the common file (parametrized `test_e_keep_rule_bar_edges_all_keep_6d`: 5 fixes, 6 fixes in 2 languages, 9 fixes 1 loss, run 1 pass run 2 fail); bad 3 named by the brief (b1, b2, b3) plus 1 added (b4, a missing score must raise). Every test is new (new folder).

**Test Rigor Check** (first red = the line that failed before the code existed or, where marked, the mutation that turned it red):
| test (node id suffix) | group | break it catches | first red line |
|---|---|---|---|
| `test_m1_reuse_reads_scores_keyed_by_question_and_text_hash` | middle, new | reuse keyed by chunk id or hash alone hands a score to the wrong question | `ModuleNotFoundError: No module named 'cachelib'` |
| `test_b1_cache_with_other_settings_is_never_reused` | bad, new | scores from other batch/threads/max_length leak into this arm | `Failed: DID NOT RAISE SettingsMismatch` |
| `test_b2_torn_last_line_is_skipped_not_parsed` | bad, new | half-written last line parsed, or a read-only cache rewritten | `json.decoder.JSONDecodeError: Expecting ',' delimiter: line 1 column 42 (char 41)` |
| `test_m2_plan_splits_pairs_into_reused_and_to_score` | middle, new | cached pair re-scored, or uncached pair dropped | `ImportError: cannot import name 'plan_pairs' from 'cachelib'` |
| `test_e1_pair_in_both_pools_is_scored_once` | edge, new | run 1 + run 2 pools, or two ids with one text, double-score a pair | `AssertionError: assert [('Q1', 'c2')... ('Q1', 'c4')] == [('Q1', 'c2'), ('Q1', 'c1')]` |
| `test_e2_pair_only_in_f2_is_scored_even_when_another_question_cached_the_same_text` | edge, new | reuse by text hash alone gives Q2's score to Q1's F2-only pair | green on its first run; red under the mutant "reuses by text hash alone": `AssertionError: assert {} == {('Q1', '78c1...c7c063'): 1.0}` |
| `test_m3_merged_scores_resort_the_pool_best_first_ties_keep_pool_order` | middle, new | wrong sort direction, tie reshuffled (also by id) | `ModuleNotFoundError: No module named 'rankcore'` |
| `test_b4_pair_with_no_score_raises_instead_of_ranking_silently` | bad (added), new | missing score defaults to 0 and is ranked on made-up evidence | `Failed: DID NOT RAISE KeyError` |
| `test_b3_query_with_no_gold_in_top5_is_a_miss_not_a_hit` | bad, new | a scorer that marks every query a hit; cut at 6; last hit instead of first | `ImportError: cannot import name 'hits_at_5' from 'rankcore'` (shown by removing the two functions after the first run; test and code were run together once, see below) |
| `test_m4_six_fixes_in_three_languages_and_no_loss_in_both_runs_is_kept` | middle, new | arm never kept, arm/base swapped, only run 1 judged | green on first run; red under mutants "verdict swaps arm and base" (see table) |
| `test_e_keep_rule_bar_edges_all_keep_6d[5 fixes]`, `[6 fixes in 2 languages]`, `[9 fixes 1 loss]`, `[run 1 pass, run 2 fail]` | edge, new (common file) | a rule that keeps below the owner bar | green on first run; `[run 1 pass, run 2 fail]` red under mutant "verdict judges run 1 only" |
| `test_m5_overlap_splits_fixes_into_pool_reranker_and_needs_both` | middle, new | a fix credited to the wrong source | `ImportError: cannot import name 'overlap' from 'rankcore'` |
| `test_e3_question_fixed_by_both_f2_and_gte_counts_once` | edge, new | a question both sources fix is listed twice | `AssertionError: assert ['A', 'B'] == ['A']` |

Order deviations (honest): the tests m1, b1, b2, m2, e1, m3, b4, m5, e3 were each seen red alone before their code. For b3 (hit ranks), m4, the four keep-rule bar cases and e2 I ran test and code in the same step, or the test passed on its first run, so their red proof comes from removing the code (b3) or from the mutation table below. An earlier draft of e2 (an assertion on a fixture constant) was replaced because it could not fail; two tests (m3 tie order, b3 first-hit) were strengthened after the first mutation run found surviving mutants.

**Mutation table** (`gte-f2/mutate.py`, command `P4/rerankers/.venv/bin/python -B gte-f2/mutate.py <scratch>`, exit 0 = no mutant survived; `RUN/mutate.out`; control run with no mutation passes):
| mutation | file | test that fails |
|---|---|---|
| CONTROL (no mutation): suite passes | - | - |
| read_scores ignores settings | cachelib.py | test_b1_cache_with_other_settings_is_never_reused |
| read_scores parses the torn last line | cachelib.py | test_b2_torn_last_line_is_skipped_not_parsed |
| read_scores rewrites the cache it reads | cachelib.py | test_b2_torn_last_line_is_skipped_not_parsed |
| plan_pairs reuses by text hash alone | cachelib.py | test_m2_plan_splits_pairs_into_reused_and_to_score |
| plan_pairs scores a pair once per pool set | cachelib.py | test_e1_pair_in_both_pools_is_scored_once |
| plan_pairs reuses nothing | cachelib.py | test_m2_plan_splits_pairs_into_reused_and_to_score |
| rerank_ids sorts worst first | rankcore.py | test_m3_merged_scores_resort_the_pool_best_first_ties_keep_pool_order |
| rerank_ids breaks ties by id | rankcore.py | test_m3_merged_scores_resort_the_pool_best_first_ties_keep_pool_order |
| rerank_ids defaults a missing score to 0 | rankcore.py | test_b4_pair_with_no_score_raises_instead_of_ranking_silently |
| hits_at_5 marks every query a hit | rankcore.py | test_b3_query_with_no_gold_in_top5_is_a_miss_not_a_hit |
| hits_at_5 cut at 6 | rankcore.py | test_b3_query_with_no_gold_in_top5_is_a_miss_not_a_hit |
| first_hit_ranks reports the last hit | rankcore.py | test_b3_query_with_no_gold_in_top5_is_a_miss_not_a_hit |
| verdict judges run 1 only | rankcore.py | test_e_keep_rule_bar_edges_all_keep_6d[run |
| verdict swaps arm and base | rankcore.py | test_m4_six_fixes_in_three_languages_and_no_loss_in_both_runs_is_kept |
| overlap lists a both-fixed question under F2 only | rankcore.py | test_e3_question_fixed_by_both_f2_and_gte_counts_once |
| overlap forgets the F2 fixes in needs_both | rankcore.py | test_m5_overlap_splits_fixes_into_pool_reranker_and_needs_both |
| overlap drops fixes lost by combining | rankcore.py | test_e3_question_fixed_by_both_f2_and_gte_counts_once |

## 7. Gap to 114
- Best arm so far on dev: `gte-F2` 104/120, gap 10 (target 114; never tuned to hit it). With-alternates 106.
- Problems from `reports/ADHD-p4-rank-bias.md` section 4 touched by the 8 combined fixes: P1 pool reach (`R4-python-14` needs pool + reranker; `R5-tsx-03` and `R5-tsx-09` come from the pool), P2 sibling crowding (`R4-tsx-07`), P3 more shared words (`R4-tsx-09`), P4 head-window words (`R4-typescript-10`), P6 answer key (`R5-python-02`), P7 name over body (`R4-python-15`). Problem ids are taken from the table rows in that report (`ADHD-p4-rank-bias.md:131-137`).
- The 16 dev misses left (`RUN/tables-all.md` hits; checked per question): P5 locale lookalikes `R4-typescript-18`, `R5-typescript-01`, `R5-typescript-07`, `R5-typescript-10`; P1 not reached or not lifted `R4-javascript-03`, `R4-javascript-16`, `R4-typescript-09`, `R5-tsx-01`; P2/P4/P6 leftovers `R4-tsx-04`, `R5-javascript-08`, `R4-tsx-10`, `R4-tsx-14`; P3 `R5-javascript-04`; and the 3 gte losses `R4-typescript-12`, `R5-python-08`, `R5-typescript-04`. Which of P8/P9 apply to the losses is `UNPROVEN` (no score gaps were pulled in this lane).

NEXT: Orchestrator records "keep 6d" for `gte-F2` and opens one decision on whether the three gte losses (`R4-typescript-12`, `R5-python-08`, `R5-typescript-04`) can be examined in the pair scores, before any further combination run.
REPORT COMPLETE
