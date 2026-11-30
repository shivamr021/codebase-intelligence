# P4 round 7 replay: every round-7 idea tested cheaply on saved results

Status: done 2026-11-21 00:50. Section 3 was written before any idea ran and is unchanged (sha256 of the section-3 block before and after: `bb6f14a3250440a85b40fdbfc622e47dd389e62d1514199db9acf706e6ae3bf3`). Everything else was added after the runs. No app code, query file or run folder was changed. The GitHub question set was never opened.

## 1. Summary

- No single idea and no group passes the keep rule (6+ fixes, 0 losses, 3+ languages) on dev strict span-hit@5.
- Best single idea: I8 function-vote bonus (β = 0.1), dev 103/120 (+5, −1), held-out 25/40.
- Best total: group G-C, dev 104/120 (+6, −1, only 2 languages), held-out 25/40. It leans on the zod language-name table.
- Closest to passing: G-B (6r2 + containment collapse), dev 103/120 (+4, 0 losses, 3 languages), held-out 26/40. It is 2 fixes short.
- The 114 target is far away: the best measured result is 104, 10 questions short.

## 2. Baseline check

All commands ran from `reports/replay-scratch/` with `P4/.venv-app/bin/python -I`.

| command | result | exit |
|---|---|---|
| `fp.py step0-r4` | `fingerprints: 9/9 match [step0-r4]`. The same 9/9 check ran before every later pass: 30 checks in `fp.out`, all 9/9, 0 `BRIEF-WRONG`. | 0 |
| `step0.py` (re-run 2026-11-20 22:20, `step0-r4.out`) | Dev query file = `queries-r5.json` (its sha256 equals `queries_sha256`). 6d: dev 99/120, held-out 23/40, with alternates 103. Unit@5 104/23, near@10 101/25. `span_ranks` vs `first_hit_rank(k=10, span_hit)`: 0 mismatches of 160. 6r2 102/24; 6r2 + containment collapse 103/25. BM25 top 50 holds the answer 99/28; fused 50 ∪ BM25 top 50 holds it 111/32. Run-2 order equals run-1 for 6d, 6r2 and 6-base (0 of 160 differ for each). `alternates.json` equals `ALT`. Ends `ALL OK []`. | 0 |
| `check_6r2.py` | The app's 6r2 rule, rebuilt from cached scores, equals the saved 6r2 top-10 order for 160/160 questions. | 0 |

## 3. Pre-registered variants and grids (written 2026-11-20, before any idea ran)

Shared rules, fixed now:
- "6d order" = the 6-base 50 sorted by reranker score, best first, stable over the 6-base run-1 order (`rerank.py:15`).
- "Unit" = `retrieval.unit_key`. "Top N functions" = the first N distinct units in the order named.
- Every re-sort is stable: equal keys keep the order they came in.
- "z" = a reranker score min-max scaled to 0..1 within one question's pool. "sigmoid" = 1/(1+e^-score).
- New slices get the `file :: name` header when they start after the unit's first line (as `retrieval.py:428`), hold at most 510 content tokens (pinned tokenizer, so `read_end_line` from `retrieval.read_end_line` equals `end_line`), and keep their own lines in the scored entry.
- "Question words" = `bm25.code_tokens(question)` minus the stop list in `attack-search-scratch/walk.py:26-29`.
- "I17 pool" = 6-base fused 50, then the rebuilt BM25 top 50 entries not already in it, in BM25 order; re-sorted by score.
- Picks: best dev strict span-hit@5; ties go to the earlier-listed variant. Held-out is reported for that pick only.
- Base for fixes/losses: 6d, except the BM25 ideas marked "base I17" (I14, I15, I16, I18, I20, I21, I23, I27, and I19 best case).

| id | tier | variants (grid; max 4 values per parameter, max 8 per idea) |
|---|---|---|
| I1 | A | 1: walk 6d order, drop a window whose lines (start..read_end) sit inside an earlier kept window of the same file (`r2collapse.py:65`). |
| I2 | A | 1: drop a window overlapping an earlier kept window of the same file (`r2collapse.py:66`). |
| I3 | A | hard: top 5 takes at most one window per unit, skipped windows follow in 6d order. soft k in {1, 2, 4}: every 2nd+ window of a unit gets key position+k+0.5. 4 variants. |
| I4 | A | key = position + λ × (earlier windows of the same file), λ in {1, 2, 4, 8}. 4 variants. |
| I5 | A then B | Units ordered by a vote; list = best window (6d order) of each unit in vote order, then the rest in 6d order. Votes: A-sum Σ 1/(60+6d rank); A-sum-size A-sum / sqrt(unit's windows in the index); A-count windows in the 50 (ties by best 6d rank); A-first best 6-base rank (ties by best 6d rank); B-sum Σ sigmoid(score); B-sum-size B-sum / sqrt(unit's windows in the index). 6 variants. |
| I6 | A | key = w × 6d rank + (1-w) × 6-base rank, w in {0.9, 0.8, 0.7, 0.5}, ties by 6d rank. 4 variants. |
| I7 | B | key = z + α × (1 - (6-base rank - 1)/49), α in {0.1, 0.2, 0.4, 0.8}. 4 variants. |
| I8 | B | bonus: z + β × min(1, (unit's windows in the 50 - 1)/3), β in {0.05, 0.1, 0.2}. gated: apply the bonus with β = 0.1 only when score(rank 1) - score(rank 6) is below the τ quantile of that gap over all 160 questions (label-free), τ in {0.25, 0.5, 0.75}; else 6d order. 6 variants. |
| I9 | B | add every other window of the top T functions of the 6d order, T in {1, 3, 5}; merge by score as `rerank.py:26-45` (old candidates first on ties). 3 variants. Check (not a variant): T = 10 must rebuild the saved 6r2 order. |
| I10 | B | top 5 functions; every other window of the function already in the 50 is rescored with input = first C lines of the function's best window + "\n" + its own input; C in {3, 10}. The entry keeps its own id and lines. 2 variants. |
| I11 | B | rerank input only. V1 split: every identifier `code_tokens` splits into 2+ parts is replaced by its parts joined by spaces (case kept). V2 comments first: lines starting (after spaces) with `#`, `//`, `/*`, `*`, `"""`, `'''` move to the top in order, header line stays first. V3 = V1 + V2. 3 variants, run in that order. |
| I12 | B | gate first, smoothing h = 2: on the 13 A+B misses, build the centred slice in the answer's unit; gate passes if 6+ slices span-hit the answer. Slice: line score = distinct question words in the line, summed over ±h lines; peak = first maximum; grow from the peak, line above first then below, while ≤ 510 tokens. Then for the top 10 functions of the 6d order with 2+ windows, add the slice (skip if it equals a saved window), merge by score. h in {0, 2, 5}. 3 variants. |
| I13 | C | top 10 functions with 2+ windows. V1 block edge: greedy ≤ 510-token packing that cuts at the last blank line or base-indent line past the slice midpoint, else at the limit. V2 half overlap: one slice starting at the middle line of each saved window except the last, ≤ 510 tokens. V3 best run: line value = question words in the line - 0.5, best-sum run of lines (Kadane), trimmed from the end to ≤ 510 tokens. Slices join the pool, merge by score. 3 variants, label best case. |
| I13b | C | every window in the 50 that starts after its unit's first line gets the unit's first source line after its header in the rerank input. 1 variant, best case. |
| I14 | B | BM25 question tokens minus the stop list; pool = fused 50 ∪ this BM25 top 50. Print BM25 top-50 answer counts. 1 variant, base I17. |
| I15 | B | BM25 tokens (docs and question): every token replaced by `walk.py` `stem()`, and a word with one inner part inside `_`/`$` (e.g. `__exit__`) also adds that part. 1 variant, base I17. |
| I16 | B | BM25 doc tokens += `code_tokens(file path)` for every piece whose text lacks the name header. 1 variant, base I17. |
| I17 | B | I17 pool re-sorted by cached score. 1 variant. |
| I18 | B | cap c windows per file over the I17 pool (fused first, then BM25 extras), refill from rebuilt BM25 ranks 51-100 under the same cap up to the I17 pool size; c in {2, 3, 5}. 3 variants, base I17, label `measured with score cache, BM25 refill only`. |
| I19 | C first | best case: the answer windows of R4-typescript-18, R5-typescript-01, R5-typescript-07 get "Khmer", "Esperanto", "Gujarati" as an extra BM25 token and as a first line of the rerank input; pool = fused 50 ∪ that BM25 top 50. Detector (Unicode script names of letters in string literals → BM25 tokens and a rerank first line) is built only if 2+ of the 3 flip. |
| I20 | B | only if WordNet is installed offline. |
| I21 | B | extra BM25 doc tokens for every window of a named unit (name not `anonymous`, 4+ characters). V1 callers: names of other named units in the repo whose text holds the name as a whole identifier, up to 20. V2 tests: names of units in test files (`walk.py` `is_test`) whose text holds the name, plus the first string literal of each `it(`/`test(`/`describe(` call in them, up to 20. V3 = V1 + V2. 3 variants, base I17. |
| I22 | B | questions holding `,`, `;` or ` and ` are split there; parts with 2+ question words kept; questions with 2+ parts score each part against the 50. key = z(full) + γ × min over parts of z(part), γ in {0.25, 0.5, 1.0}. 3 variants. |
| I23 | C | each question word with document frequency 0 in the repo's BM25 index is replaced by the repo token at Levenshtein distance ≤ 2 with the highest document frequency (ties alphabetical); reranker sees the original question; pool = fused 50 ∪ that BM25 top 50. 1 variant, base I17, best case. |
| I24 | C | only if a local question writer exists; never a hosted model. |
| I25 | none | not tested: step 5 lane owns it. |
| I26 | B | top 3 functions of the 6d order; slices of 30 lines every 15 lines, trimmed to ≤ 510 tokens; over 20 slices in a unit keeps the 20 with most question words (ties earlier); merge by score. 1 variant. |
| I27 | B | BM25 doc tag tokens: px em rem mm cm pt vh vw dpi → `length size unit`; ms sec seconds fps duration timeout → `time`; deg rad radians degrees → `angle`; kb mb gb bytes → `bytes size`; test file → `test`; `.tsx` → `component react`; `.py` → `python`. 1 variant, base I17. |
| I28 | none | not tested: needs the embedder. |

Groups (each after its members alone; picks by dev only):
- G-A: rows +best(I7, I8) → +best(I3, I4, I5) → +best(I1, I2), in pipeline order (score re-sort, rank re-sort, overlap removal).
- G-B: rows 6r2 (T = 10 siblings) → +I9 best T (a subset of 6r2's top 10, expected no change) → +I12 best h (slices added to the 6r2 pool) → +I1.
- G-C: on the I17 pool, rows +I14 → +I15 → +I16 → +I19 (if built, else skipped) → +I20 (if tested) → +I21 best → +language-name table (ISO 639 names of the 62 zod locale file codes as BM25 tokens and a rerank first line `<Name> locale`). Compared with I17 alone.
- G-S6: rows I17 → +I18 best c → +I14.
- G-ALL: the best member alone of each of G-A, G-B, G-C, G-S6, stacked in pipeline order (pool → rerank input → re-sort → overlap removal), each member once.

## 4. Score cache proof

- **Base pass** (before the power cut, batch 64): 7945 pairs in 1615 s. Re-sorting the cached scores gives the saved 6d order for 160/160 questions. The smallest score gap between ranks 5 and 6 over the 160 is 0.00190854.
- **Two matching runs:** 20 fixed questions (every 8th of the 160), 994 pairs, max |run1 − run2| = 0. PASS at 1e-4 (208 s).
- **Settings in the cache key (Run safety 1):** the new cache is `scores-70ee21e7ff95.jsonl`. Its settings are batch 4, ONNX memory pool off, 8 threads, fastembed 0.9.1, onnxruntime 1.32.0, max length 1024, and model onnx sha256 `0ef3f7978f7b…6012`. The settings header is its first line. The old `scores.jsonl` was never rewritten; its settings (batch 64, pool on, 8 threads) are in `scores.jsonl.settings.json`.
- **Batch-4 reuse decision:** 200 seeded cached base pairs (seed 20261120, 116 questions) were rescored at batch 4 with the pool off. Max abs diff was 0 and there were 0 top-10 order flips. **So the old cache counts for batch 4.** Its other 8009 lines were copied, labelled `reused:`, into the batch-4 file (`reuse-70ee21e7ff95.json`).
- **Restart-safe loader (Run safety 2):** `cache.py` `load_lines` drops only a torn last line and truncates it away. A bad middle line stops with `BRIEF-WRONG cache torn at line <n>`. Appends are write + flush + `os.fsync`. `seconds.json` is written to a temp file, fsynced, then swapped in with `os.replace`.
- **Proof of life (Run safety 3):** every scoring process writes `<log>.pid` (`<pid> <starttime>`, field 22). It logs a `PROGRESS done=<n> total=<m> ts=<unix>` line on every question and at least every 30 s, `PROGRESS phase=load` while loading, and `WAITING-MEM avail_mb=` while waiting for memory. It writes `<log>.exit` through a shell `trap` (`run_idea.sh`, `drive_base.sh`, `trial.sh`). Logs are in `replay-scratch/logs/`. The model-1 lane's `code-models/lane_probe.py` does not exist on this machine (`fd -H lane_probe.py /home/anshu0312` found nothing). So the line format follows the brief text exactly, but no probe was run against it.
- **Space-sized trial (Run safety 4):** 2 threads on CPUs 0,1, 16G cap, no swap. It scored 701 pairs: a hash-seeded 1% sample (638) of the 57,328 pairs still to score, plus the 64 longest inputs (732-824 tokens). Time: 193.5 s, which is 0.276 s per pair. Peak RSS 2.68 GB (fits 16 GB). The 64 longest took 22.9 s at 2 threads and 11.3 s at 8 threads, with peaks of 2.57 GB and 2.47 GB.
- **Threads 2 vs 8 on the 64 longest:** max abs diff 0, 0 rank changes, 0 of 25 questions changed order.
- **Projections** (20% margin, against the 8,912 s of budget then left):
  - Space (2 threads): 57,328 × 0.276 s × 1.2 = 18,986 s (5.27 h). Over by 10,074 s.
  - Lab (8 threads): 57,328 × 0.137 s × 1.2 = 9,405 s (2.61 h). Over by 493 s with the margin. The real 8-thread rate was about 0.14 s per pair, and every idea and group fit.
- **Power-cut drill (Run safety 5):**
  - The drill scorer was killed with `kill -9` after `PROGRESS done=9 total=701` (exit 137, 10 lines on disk). Half a JSON line was appended to a copy. On resume, the loader said `cache: dropped torn last line 11`.
  - The final drilled cache has the same 701 keys as the uninterrupted trial, with max score diff 0: **PASS**.
  - A copy with a bad middle line stopped with `BRIEF-WRONG cache torn at line 6` (exit 1): **PASS**.
- FALLBACK:TOOL `AllowedCPUs=0,1` → `taskset -c 0,1` inside the same scope, because the user systemd manager has no cpuset controller (`user@1000.service/cgroup.subtree_control` = `cpu memory pids`). `AllowedCPUs` was accepted but ignored. `MemoryMax=16G` and `MemorySwapMax=0` were confirmed in the scope's cgroup files (17179869184 and 0).
- **Sharing the machine:**
  - The drill ran on CPUs 2,3 while the timed trial ran on CPUs 0,1.
  - The model-1 lane (`wrapper_r7.py rerank --arm bge`) reranked on this machine during the whole resume (load average 14-16 on 32 CPUs), so the rates may be slower than on an idle machine.
- **Budget:** 9,216 s of the 10,800 s used (8-thread passes only; per-label seconds below). Trial seconds are kept apart in `seconds-trial*.json`. No idea was cut for budget or memory.
- **Peak RSS per scoring process** (all under the 16G cap, so all fit 16 GB):
  - Batch 4, 8 threads: 1.91-2.62 GB across the 21 idea and group scorers (G-A and G-B needed no new pairs) (`peaks.out`). The reuse check peaked at 2.23 GB.
  - Batch 64, before the power cut: up to 5.5 GB on I9 (`score_need.err`).
- **Network:** `network_calls` was 0 in every scoring log and in the reuse check. `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` were set for every scoring process.
- **Ideas with no new pairs:** I1-I4 and I6 (tier A) and I5, I7, I8 (scores already cached) ran before the power cut.

**Reranker seconds per label** (`seconds.json`; 8-thread budget)

| label | pairs | seconds |
|---|---|---|
| base | 7945 | 1615 |
| run2 | 994 | 208 |
| I9 | 2152 | 329 |
| reuse-check | 200 | 17 |
| I17 | 2677 | 376 |
| I12 | 1136 | 164 |
| I10 | 1646 | 311 |
| I11 | 18947 | 2713 |
| I13 | 7842 | 1063 |
| I19 | 12 | 2 |
| I21 | 1261 | 115 |
| I22 | 9142 | 911 |
| I27 | 84 | 6 |
| I23 | 268 | 25 |
| I16 | 253 | 17 |
| I15 | 861 | 88 |
| I18 | 2691 | 284 |
| I13b | 2713 | 317 |
| I26 | 2926 | 198 |
| I14 | 2261 | 160 |
| I19d | 136 | 14 |
| G-C | 2246 | 161 |
| G-S6 | 1423 | 109 |
| G-ALL | 130 | 13 |
| total | 69946 | 9216 |

Wall seconds per idea (plan + score + eval, resume run): I9 304, I17 406, I12 249, I10 334, I11 2744, I13 1310, I19 32, I21 162, I22 932, I27 30, I23 50, I16 42, I15 114, I18 321, I13b 338, I26 225, I14 184, I19d 36, G-A 10, G-B 24, G-C 219, G-S6 140, G-ALL 38

## 5. Idea results table

How to read it:
- Base is 6d unless the row says `base I17`; those rows also show their change against 6d.
- "added reranker calls / question" counts pairs outside 6d's own 50 per question. For input-rewrite ideas (I11, I13b, I19), the runtime count stays at 50 because only the text changes.
- Keep-rule flags and picks use dev only.
- Reachable-only scores equal the all-question scores because no question is unreachable (section 10).

| idea variant | dev span@5 | dev +alt | held-out span@5 | unit@5 dev/ho | near@10 dev/ho | dev fixed (by language) | dev lost (by language) | held-out +fix/-loss | keep rule (dev) | sign p | reachable-only dev, ho | tier, label | added reranker calls / question | base | pick |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6d 6d saved | 99 | 103 | 23 | 104/23 | 101/25 | +0 - | -0 - | +0/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 99/120 , 23/40 | A, exact | 0.0 | base 6d | **pick**
| I1 contain | 100 | 103 | 24 | 105/24 | 102/28 | +1 py:R5-python-02 | -0 - | +1/-0 | FAIL: 1 fixes <6, 1 languages <3 | 1 | 100/120 , 24/40 | A, exact | 0.0 | base 6d | **pick**
| I2 overlap | 99 | 102 | 26 | 91/18 | 102/29 | +2 py:R4-python-15,R5-python-02 | -2 py:R4-python-10; ty:R4-typescript-06 | +3/-0 | FAIL: 2 fixes <6, 2 losses, 1 languages <3 | 1 | 99/120 , 26/40 | A, exact | 0.0 | base 6d | **pick**
| I3 hard | 87 | 91 | 23 | 105/26 | 93/27 | +1 ts:R4-tsx-09 | -13 py:R4-python-01,R4-python-04,R4-python-10,R4-python-12,R4-python-16,R5-python-01,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R5-javascript-06,R5-javascript-07; ts:R4-tsx-06,R4-tsx-15 | +0/-0 | FAIL: 1 fixes <6, 13 losses, 1 languages <3 | 0.001831 | 87/120 , 23/40 | A, exact | 0.0 | base 6d |
| I3 soft k=1 | 100 | 104 | 23 | 105/24 | 102/26 | +1 ts:R4-tsx-09 | -0 - | +0/-0 | FAIL: 1 fixes <6, 1 languages <3 | 1 | 100/120 , 23/40 | A, exact | 0.0 | base 6d | **pick**
| I3 soft k=2 | 98 | 102 | 23 | 105/25 | 101/26 | +1 ts:R4-tsx-09 | -2 py:R4-python-10; ja:R4-javascript-17 | +0/-0 | FAIL: 1 fixes <6, 2 losses, 1 languages <3 | 1 | 98/120 , 23/40 | A, exact | 0.0 | base 6d |
| I3 soft k=4 | 90 | 94 | 23 | 105/26 | 94/27 | +1 ts:R4-tsx-09 | -10 py:R4-python-01,R4-python-10,R4-python-12,R4-python-16,R5-python-01; ja:R4-javascript-02,R4-javascript-17,R5-javascript-06; ts:R4-tsx-06,R4-tsx-15 | +0/-0 | FAIL: 1 fixes <6, 10 losses, 1 languages <3 | 0.01172 | 90/120 , 23/40 | A, exact | 0.0 | base 6d |
| I4 lambda=1 | 98 | 102 | 23 | 102/22 | 101/26 | +0 - | -1 py:R4-python-10 | +0/-0 | FAIL: 0 fixes <6, 1 losses, 0 languages <3 | 1 | 98/120 , 23/40 | A, exact | 0.0 | base 6d | **pick**
| I4 lambda=2 | 98 | 102 | 23 | 102/20 | 101/26 | +0 - | -1 py:R4-python-10 | +0/-0 | FAIL: 0 fixes <6, 1 losses, 0 languages <3 | 1 | 98/120 , 23/40 | A, exact | 0.0 | base 6d |
| I4 lambda=4 | 96 | 100 | 23 | 99/19 | 99/26 | +0 - | -3 py:R4-python-10; ts:R4-tsx-06,R4-tsx-17 | +0/-0 | FAIL: 0 fixes <6, 3 losses, 0 languages <3 | 0.25 | 96/120 , 23/40 | A, exact | 0.0 | base 6d |
| I4 lambda=8 | 91 | 95 | 23 | 96/19 | 96/26 | +0 - | -8 py:R4-python-01,R4-python-04,R4-python-10; ja:R4-javascript-17; ts:R4-tsx-06,R4-tsx-15,R4-tsx-17,R4-tsx-19 | +1/-1 | FAIL: 0 fixes <6, 8 losses, 0 languages <3 | 0.007812 | 91/120 , 23/40 | A, exact | 0.0 | base 6d |
| I5 A-sum | 78 | 78 | 20 | 99/25 | 85/23 | +2 py:R4-python-15,R5-python-02 | -23 py:R4-python-01,R4-python-04,R4-python-07,R4-python-10,R4-python-12,R4-python-16,R5-python-01,R5-python-07,R5-python-08,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R5-javascript-06,R5-javascript-07,R5-javascript-10; ty:R4-typescript-07,R4-typescript-11,R4-typescript-15,R5-typescript-04,R5-typescript-08,R5-typescript-09; ts:R4-tsx-06,R4-tsx-15 | +1/-4 | FAIL: 2 fixes <6, 23 losses, 1 languages <3 | 1.943e-05 | 78/120 , 20/40 | A+B, exact (A-*), measured with score cache (B-*) | 0.0 | base 6d |
| I5 A-sum-size | 75 | 76 | 20 | 87/24 | 82/23 | +2 py:R4-python-15,R5-python-02 | -26 py:R4-python-01,R4-python-04,R4-python-10,R4-python-12,R4-python-13,R4-python-16,R5-python-01,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R4-javascript-20,R5-javascript-06,R5-javascript-07,R5-javascript-10; ty:R4-typescript-02,R4-typescript-03,R4-typescript-08,R4-typescript-12,R4-typescript-15,R5-typescript-04,R5-typescript-06,R5-typescript-09; ts:R4-tsx-03,R4-tsx-06,R4-tsx-15,R5-tsx-08 | +1/-4 | FAIL: 2 fixes <6, 26 losses, 1 languages <3 | 3.032e-06 | 75/120 , 20/40 | A+B, exact (A-*), measured with score cache (B-*) | 0.0 | base 6d |
| I5 A-count | 78 | 78 | 20 | 99/26 | 85/23 | +2 py:R4-python-15,R5-python-02 | -23 py:R4-python-01,R4-python-04,R4-python-07,R4-python-10,R4-python-12,R4-python-16,R5-python-01,R5-python-07,R5-python-08,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R5-javascript-06,R5-javascript-07,R5-javascript-10; ty:R4-typescript-07,R4-typescript-11,R4-typescript-15,R5-typescript-04,R5-typescript-08,R5-typescript-09; ts:R4-tsx-06,R4-tsx-15 | +1/-4 | FAIL: 2 fixes <6, 23 losses, 1 languages <3 | 1.943e-05 | 78/120 , 20/40 | A+B, exact (A-*), measured with score cache (B-*) | 0.0 | base 6d |
| I5 A-first | 84 | 86 | 21 | 96/24 | 91/24 | +1 py:R4-python-15 | -16 py:R4-python-01,R4-python-04,R4-python-10,R4-python-12,R4-python-16,R5-python-01,R5-python-04,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R5-javascript-06,R5-javascript-07; ty:R4-typescript-06,R5-typescript-08; ts:R4-tsx-06,R4-tsx-15 | +1/-3 | FAIL: 1 fixes <6, 16 losses, 1 languages <3 | 0.0002747 | 84/120 , 21/40 | A+B, exact (A-*), measured with score cache (B-*) | 0.0 | base 6d |
| I5 B-sum | 85 | 86 | 22 | 104/26 | 91/26 | +2 py:R4-python-15,R5-python-02 | -16 py:R4-python-01,R4-python-04,R4-python-07,R4-python-10,R4-python-12,R4-python-16,R5-python-01,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R5-javascript-06,R5-javascript-07; ty:R5-typescript-08,R5-typescript-09; ts:R4-tsx-06,R4-tsx-15 | +1/-2 | FAIL: 2 fixes <6, 16 losses, 1 languages <3 | 0.001312 | 85/120 , 22/40 | A+B, exact (A-*), measured with score cache (B-*) | 0.0 | base 6d | **pick**
| I5 B-sum-size | 77 | 79 | 23 | 94/27 | 83/27 | +0 - | -22 py:R4-python-01,R4-python-04,R4-python-10,R4-python-12,R4-python-16,R5-python-01,R5-python-09; ja:R4-javascript-02,R4-javascript-17,R4-javascript-20,R5-javascript-06,R5-javascript-07,R5-javascript-10; ty:R4-typescript-02,R4-typescript-03,R4-typescript-12,R4-typescript-15,R5-typescript-04,R5-typescript-06,R5-typescript-09; ts:R4-tsx-06,R4-tsx-15 | +1/-1 | FAIL: 0 fixes <6, 22 losses, 0 languages <3 | 4.768e-07 | 77/120 , 23/40 | A+B, exact (A-*), measured with score cache (B-*) | 0.0 | base 6d |
| I6 w=0.9 | 101 | 104 | 24 | 105/26 | 103/27 | +2 py:R5-python-02; ja:R5-javascript-08 | -0 - | +1/-0 | FAIL: 2 fixes <6, 2 languages <3 | 0.5 | 101/120 , 24/40 | A, exact | 0.0 | base 6d | **pick**
| I6 w=0.8 | 98 | 101 | 24 | 105/25 | 100/27 | +1 ja:R5-javascript-08 | -2 py:R4-python-12; ja:R5-javascript-06 | +1/-0 | FAIL: 1 fixes <6, 2 losses, 1 languages <3 | 1 | 98/120 , 24/40 | A, exact | 0.0 | base 6d |
| I6 w=0.7 | 97 | 99 | 25 | 104/27 | 100/29 | +2 py:R5-python-02; ja:R5-javascript-08 | -4 py:R4-python-12; ja:R5-javascript-06; ty:R4-typescript-06,R5-typescript-05 | +2/-0 | FAIL: 2 fixes <6, 4 losses, 2 languages <3 | 0.6875 | 97/120 , 25/40 | A, exact | 0.0 | base 6d |
| I6 w=0.5 | 96 | 98 | 25 | 101/27 | 100/28 | +3 py:R4-python-15,R5-python-02; ja:R5-javascript-08 | -6 py:R4-python-12,R5-python-04; ja:R5-javascript-06; ty:R4-typescript-06,R5-typescript-05; ts:R4-tsx-15 | +3/-1 | FAIL: 3 fixes <6, 6 losses, 2 languages <3 | 0.5078 | 96/120 , 25/40 | A, exact | 0.0 | base 6d |
| I7 alpha=0.1 | 99 | 103 | 24 | 105/24 | 101/27 | +0 - | -0 - | +1/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 99/120 , 24/40 | B, measured with score cache | 0.0 | base 6d | **pick**
| I7 alpha=0.2 | 97 | 100 | 25 | 102/25 | 99/28 | +1 ja:R5-javascript-08 | -3 ja:R5-javascript-06; ty:R4-typescript-06,R5-typescript-05 | +2/-0 | FAIL: 1 fixes <6, 3 losses, 1 languages <3 | 0.625 | 97/120 , 25/40 | B, measured with score cache | 0.0 | base 6d |
| I7 alpha=0.4 | 97 | 99 | 24 | 102/24 | 99/27 | +2 py:R5-python-02; ja:R5-javascript-08 | -4 py:R4-python-12; ja:R5-javascript-06; ty:R4-typescript-06,R5-typescript-05 | +2/-1 | FAIL: 2 fixes <6, 4 losses, 2 languages <3 | 0.6875 | 97/120 , 24/40 | B, measured with score cache | 0.0 | base 6d |
| I7 alpha=0.8 | 98 | 100 | 25 | 103/26 | 100/28 | +3 py:R4-python-15,R5-python-02; ja:R5-javascript-08 | -4 py:R4-python-12; ja:R5-javascript-06; ty:R4-typescript-06,R5-typescript-05 | +3/-1 | FAIL: 3 fixes <6, 4 losses, 2 languages <3 | 1 | 98/120 , 25/40 | B, measured with score cache | 0.0 | base 6d |
| I8 bonus beta=0.05 | 100 | 103 | 24 | 105/23 | 102/27 | +2 py:R5-python-02; ja:R5-javascript-08 | -1 ty:R4-typescript-06 | +1/-0 | FAIL: 2 fixes <6, 1 losses, 2 languages <3 | 1 | 100/120 , 24/40 | B, measured with score cache | 0.0 | base 6d |
| I8 bonus beta=0.1 | 103 | 105 | 25 | 104/22 | 104/29 | +5 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ty:R4-typescript-10; ts:R4-tsx-04 | -1 ty:R5-typescript-05 | +2/-0 | FAIL: 5 fixes <6, 1 losses | 0.2188 | 103/120 , 25/40 | B, measured with score cache | 0.0 | base 6d | **pick**
| I8 bonus beta=0.2 | 103 | 105 | 26 | 100/21 | 104/29 | +6 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ty:R4-typescript-10; ts:R4-tsx-04,R4-tsx-07 | -2 ty:R4-typescript-06,R5-typescript-05 | +3/-0 | FAIL: 2 losses | 0.2891 | 103/120 , 26/40 | B, measured with score cache | 0.0 | base 6d |
| I8 gated tau=0.25 | 100 | 103 | 25 | 104/23 | 102/28 | +2 py:R5-python-02; ja:R5-javascript-08 | -1 ty:R5-typescript-05 | +2/-0 | FAIL: 2 fixes <6, 1 losses, 2 languages <3 | 1 | 100/120 , 25/40 | B, measured with score cache | 0.0 | base 6d |
| I8 gated tau=0.5 | 101 | 104 | 25 | 104/23 | 103/29 | +3 py:R5-python-02; ja:R5-javascript-08; ty:R4-typescript-10 | -1 ty:R5-typescript-05 | +2/-0 | FAIL: 3 fixes <6, 1 losses | 0.625 | 101/120 , 25/40 | B, measured with score cache | 0.0 | base 6d |
| I8 gated tau=0.75 | 103 | 105 | 25 | 104/22 | 104/29 | +5 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ty:R4-typescript-10; ts:R4-tsx-04 | -1 ty:R5-typescript-05 | +2/-0 | FAIL: 5 fixes <6, 1 losses | 0.2188 | 103/120 , 25/40 | B, measured with score cache | 0.0 | base 6d |
| I9 T=1 | 100 | 103 | 23 | 104/23 | 102/25 | +1 ts:R5-tsx-09 | -0 - | +0/-0 | FAIL: 1 fixes <6, 1 languages <3 | 1 | 100/120 , 23/40 | B, measured with score cache | 1.1 | base 6d |
| I9 T=3 | 101 | 104 | 24 | 104/23 | 103/25 | +2 ty:R5-typescript-10; ts:R5-tsx-09 | -0 - | +1/-0 | FAIL: 2 fixes <6, 2 languages <3 | 0.5 | 101/120 , 24/40 | B, measured with score cache | 3.9 | base 6d | **pick**
| I9 T=5 | 101 | 104 | 24 | 104/23 | 103/25 | +2 ty:R5-typescript-10; ts:R5-tsx-09 | -0 - | +1/-0 | FAIL: 2 fixes <6, 2 languages <3 | 0.5 | 101/120 , 24/40 | B, measured with score cache | 6.8 | base 6d |
| I9 T=10 units | 102 | 105 | 24 | 105/23 | 104/25 | +3 ty:R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 | -0 - | +1/-0 | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 102/120 , 24/40 | B, measured with score cache | 13.4 | base 6d |
| I9 6r2 rule (units of top 10 windows) | 102 | 105 | 24 | 105/23 | 104/25 | +3 ty:R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 | -0 - | +1/-0 | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 102/120 , 24/40 | B, measured with score cache | 10.6 | base 6d |
| I10 C=3 | 98 | 102 | 24 | 103/22 | 100/26 | +2 ty:R4-typescript-10; ts:R4-tsx-04 | -3 py:R4-python-10; ja:R4-javascript-17; ty:R5-typescript-05 | +1/-0 | FAIL: 2 fixes <6, 3 losses, 2 languages <3 | 1 | 98/120 , 24/40 | B, measured with score cache | 5.1 | base 6d |
| I10 C=10 | 101 | 104 | 24 | 100/19 | 103/26 | +6 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ty:R4-typescript-10; ts:R4-tsx-04,R4-tsx-07 | -4 py:R4-python-06,R4-python-12; ja:R4-javascript-10; ty:R5-typescript-05 | +1/-0 | FAIL: 4 losses | 0.7539 | 101/120 , 24/40 | B, measured with score cache | 5.1 | base 6d | **pick**
| I11 V1 split | 102 | 104 | 24 | 105/25 | 104/28 | +3 py:R5-python-02; ts:R4-tsx-07,R4-tsx-09 | -0 - | +2/-1 | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 102/120 , 24/40 | B, measured with score cache | 48.5 | base 6d | **pick**
| I11 V2 comments first | 94 | 98 | 26 | 103/26 | 98/28 | +0 - | -5 py:R4-python-10; ja:R4-javascript-17,R5-javascript-07; ty:R4-typescript-06,R4-typescript-17 | +3/-0 | FAIL: 0 fixes <6, 5 losses, 0 languages <3 | 0.0625 | 94/120 , 26/40 | B, measured with score cache | 35.1 | base 6d |
| I11 V3 both | 99 | 101 | 26 | 104/27 | 102/29 | +3 py:R4-python-15,R5-python-02; ts:R4-tsx-07 | -3 ja:R5-javascript-06,R5-javascript-07; ty:R4-typescript-17 | +3/-0 | FAIL: 3 fixes <6, 3 losses, 2 languages <3 | 1 | 99/120 , 26/40 | B, measured with score cache | 48.9 | base 6d |
| I12 h=0 | 100 | 103 | 25 | 104/23 | 103/26 | +1 ts:R4-tsx-09 | -0 - | +2/-0 | FAIL: 1 fixes <6, 1 languages <3 | 1 | 100/120 , 25/40 | B, measured with score cache | 2.2 | base 6d | **pick**
| I12 h=2 | 100 | 104 | 25 | 104/24 | 103/26 | +2 ty:R5-typescript-10; ts:R4-tsx-09 | -1 ty:R4-typescript-06 | +2/-0 | FAIL: 2 fixes <6, 1 losses, 2 languages <3 | 1 | 100/120 , 25/40 | B, measured with score cache | 2.9 | base 6d |
| I12 h=5 | 98 | 102 | 25 | 104/22 | 101/26 | +1 ts:R4-tsx-09 | -2 py:R4-python-10; ty:R4-typescript-06 | +2/-0 | FAIL: 1 fixes <6, 2 losses, 1 languages <3 | 1 | 98/120 , 25/40 | B, measured with score cache | 3.0 | base 6d |
| I13 V1 block edge | 100 | 102 | 26 | 102/21 | 103/26 | +4 py:R4-python-15; ty:R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 | -3 py:R4-python-10; ty:R4-typescript-06,R5-typescript-05 | +3/-0 | FAIL: 4 fixes <6, 3 losses | 1 | 100/120 , 26/40 | C, best case | 25.0 | base 6d | **pick**
| I13 V2 half overlap | 98 | 100 | 26 | 104/19 | 101/26 | +3 ts:R4-tsx-04,R5-tsx-03,R5-tsx-09 | -4 py:R4-python-10,R4-python-11; ty:R4-typescript-06,R5-typescript-05 | +3/-0 | FAIL: 3 fixes <6, 4 losses, 1 languages <3 | 1 | 98/120 , 26/40 | C, best case | 20.2 | base 6d |
| I13 V3 best run | 98 | 101 | 23 | 104/22 | 101/25 | +1 py:R4-python-15 | -2 py:R4-python-10; ty:R4-typescript-06 | +0/-0 | FAIL: 1 fixes <6, 2 losses, 1 languages <3 | 1 | 98/120 , 23/40 | C, best case | 4.2 | base 6d |
| I13b first line | 99 | 103 | 24 | 104/25 | 101/27 | +1 ty:R4-typescript-10 | -1 ja:R4-javascript-17 | +1/-0 | FAIL: 1 fixes <6, 1 losses, 1 languages <3 | 1 | 99/120 , 24/40 | C, best case | 17.0 | base 6d | **pick**
| I14 nostop | 100 | 103 | 23 | 104/23 | 102/25 | +2 ts:R5-tsx-03,R5-tsx-09 | -0 - | +1/-1 | FAIL: 2 fixes <6, 1 languages <3 | 0.5 | 100/120 , 23/40 | B, measured with score cache, BM25 side only | 25.5 | base I17; vs 6d +2/-1 | **pick**
| I15 stem | 99 | 102 | 22 | 104/22 | 101/24 | +1 ts:R5-tsx-09 | -0 - | +0/-1 | FAIL: 1 fixes <6, 1 languages <3 | 1 | 99/120 , 22/40 | B, measured with score cache, BM25 side only | 18.1 | base I17; vs 6d +1/-1 | **pick**
| I16 path | 98 | 102 | 23 | 104/23 | 100/25 | +0 - | -0 - | +0/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 98/120 , 23/40 | B, measured with score cache, BM25 side only | 18.0 | base I17; vs 6d +0/-1 | **pick**
| I17 fused50+BM25top50 | 98 | 102 | 23 | 104/23 | 100/25 | +0 - | -1 ty:R5-typescript-08 | +0/-0 | FAIL: 0 fixes <6, 1 losses, 0 languages <3 | 1 | 98/120 , 23/40 | B, measured with score cache, BM25 side only | 17.7 | base 6d | **pick**
| I18 cap=2 | 81 | 85 | 19 | 90/17 | 87/21 | +2 ja:R5-javascript-08; ty:R5-typescript-08 | -19 py:R4-python-01,R4-python-04,R4-python-10,R4-python-12,R4-python-18,R5-python-01,R5-python-04; ja:R4-javascript-17,R5-javascript-06; ty:R4-typescript-07,R4-typescript-14,R4-typescript-20,R5-typescript-02,R5-typescript-05; ts:R4-tsx-01,R4-tsx-13,R4-tsx-15,R4-tsx-17,R5-tsx-05 | +2/-6 | FAIL: 2 fixes <6, 19 losses, 2 languages <3 | 0.0002213 | 81/120 , 19/40 | B, measured with score cache, BM25 refill only | 24.1 | base I17; vs 6d +1/-19 |
| I18 cap=3 | 89 | 93 | 22 | 97/23 | 94/25 | +1 ja:R5-javascript-08 | -10 py:R4-python-12,R5-python-01,R5-python-04; ja:R4-javascript-17,R5-javascript-06; ty:R4-typescript-07,R4-typescript-14,R4-typescript-20,R5-typescript-02; ts:R4-tsx-13 | +2/-3 | FAIL: 1 fixes <6, 10 losses, 1 languages <3 | 0.01172 | 89/120 , 22/40 | B, measured with score cache, BM25 refill only | 25.9 | base I17; vs 6d +1/-11 |
| I18 cap=5 | 92 | 96 | 23 | 100/23 | 97/26 | +1 ja:R5-javascript-08 | -7 py:R4-python-12,R5-python-04; ja:R5-javascript-06; ty:R4-typescript-14,R4-typescript-20,R5-typescript-02; ts:R4-tsx-13 | +2/-2 | FAIL: 1 fixes <6, 7 losses, 1 languages <3 | 0.07031 | 92/120 , 23/40 | B, measured with score cache, BM25 refill only | 25.6 | base I17; vs 6d +1/-8 | **pick**
| I19 hand-added names | 100 | 104 | 23 | 106/23 | 102/25 | +2 ty:R5-typescript-01,R5-typescript-07 | -0 - | +0/-0 | FAIL: 2 fixes <6, 1 languages <3 | 0.5 | 100/120 , 23/40 | C, best case | 17.8 | base I17; vs 6d +2/-1 | **pick**
| I19d script detector | 100 | 104 | 25 | 105/25 | 102/27 | +2 ty:R5-typescript-01,R5-typescript-07 | -0 - | +2/-0 | FAIL: 2 fixes <6, 1 languages <3 | 0.5 | 100/120 , 25/40 | B, measured with score cache, BM25 side only | 18.5 | base I17; vs 6d +2/-1 | **pick**
| I21 V1 callers | 98 | 102 | 23 | 104/23 | 100/25 | +0 - | -0 - | +0/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 98/120 , 23/40 | B, measured with score cache, BM25 side only | 19.0 | base I17; vs 6d +0/-1 |
| I21 V2 tests | 98 | 102 | 23 | 104/23 | 100/25 | +0 - | -0 - | +0/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 98/120 , 23/40 | B, measured with score cache, BM25 side only | 18.1 | base I17; vs 6d +0/-1 |
| I21 V3 both | 99 | 103 | 23 | 105/23 | 101/25 | +1 ty:R5-typescript-08 | -0 - | +0/-0 | FAIL: 1 fixes <6, 1 languages <3 | 1 | 99/120 , 23/40 | B, measured with score cache, BM25 side only | 19.2 | base I17; vs 6d +0/-0 | **pick**
| I22 gamma=0.25 | 98 | 102 | 23 | 101/25 | 100/26 | +1 ts:R4-tsx-09 | -2 ty:R4-typescript-06,R5-typescript-04 | +0/-0 | FAIL: 1 fixes <6, 2 losses, 1 languages <3 | 1 | 98/120 , 23/40 | B, measured with score cache | 57.1 | base 6d | **pick**
| I22 gamma=0.5 | 97 | 100 | 23 | 101/25 | 99/26 | +1 ts:R4-tsx-09 | -3 ty:R4-typescript-06,R5-typescript-04; ts:R4-tsx-15 | +0/-0 | FAIL: 1 fixes <6, 3 losses, 1 languages <3 | 0.625 | 97/120 , 23/40 | B, measured with score cache | 57.1 | base 6d |
| I22 gamma=1.0 | 96 | 99 | 23 | 99/27 | 99/26 | +2 py:R4-python-15; ts:R4-tsx-09 | -5 py:R4-python-10; ja:R5-javascript-06; ty:R4-typescript-06,R5-typescript-04; ts:R4-tsx-15 | +0/-0 | FAIL: 2 fixes <6, 5 losses, 2 languages <3 | 0.4531 | 96/120 , 23/40 | B, measured with score cache | 57.1 | base 6d |
| I23 lev<=2 | 98 | 102 | 23 | 104/23 | 100/25 | +0 - | -0 - | +0/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 98/120 , 23/40 | C, best case | 18.0 | base I17; vs 6d +0/-1 | **pick**
| I26 30/15 slices top 3 | 93 | 95 | 20 | 96/16 | 95/21 | +2 ja:R5-javascript-08; ty:R5-typescript-10 | -8 py:R4-python-01,R4-python-10,R4-python-12; ty:R4-typescript-06,R5-typescript-04,R5-typescript-05,R5-typescript-08; ts:R4-tsx-06 | +2/-5 | FAIL: 2 fixes <6, 8 losses, 2 languages <3 | 0.1094 | 93/120 , 20/40 | B, measured with score cache | 18.4 | base 6d | **pick**
| I27 tags | 98 | 102 | 23 | 104/23 | 100/25 | +0 - | -0 - | +0/-0 | FAIL: 0 fixes <6, 0 languages <3 | 1 | 98/120 , 23/40 | B, measured with score cache, BM25 side only | 17.8 | base I17; vs 6d +0/-1 | **pick**

**IDEAS 4.1 at-risk list** (hits whose hitting window shares its function with an earlier top-5 window)

- 6d: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2 ['R6-javascript-02', 'R6-javascript-10']
- I1 contain: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 3
- I2 overlap: dev 12 ['R4-python-04', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 4
- I3 soft k=1: dev 13 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I4 lambda=1: dev 13 ['R4-python-01', 'R4-python-04', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I5 B-sum: dev 0 []; held-out 0
- I6 w=0.9: dev 15 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07', 'R5-javascript-08']; held-out 2
- I7 alpha=0.1: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I8 bonus beta=0.1: dev 20 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-15', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-typescript-10', 'R4-tsx-04', 'R4-tsx-06', 'R4-tsx-15', 'R4-tsx-17', 'R5-python-01', 'R5-python-02', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07', 'R5-javascript-08']; held-out 3
- I9 T=3: dev 15 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07', 'R5-tsx-09']; held-out 2
- I10 C=10: dev 24 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-17', 'R4-javascript-02', 'R4-javascript-06', 'R4-javascript-13', 'R4-javascript-14', 'R4-javascript-17', 'R4-typescript-04', 'R4-typescript-10', 'R4-typescript-17', 'R4-tsx-05', 'R4-tsx-06', 'R4-tsx-07', 'R4-tsx-11', 'R4-tsx-13', 'R4-tsx-16', 'R4-tsx-19', 'R5-python-09', 'R5-javascript-05', 'R5-javascript-06', 'R5-javascript-09', 'R5-typescript-03']; held-out 5
- I11 V1 split: dev 15 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-07', 'R4-tsx-17', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 3
- I12 h=0: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 3
- I13 V1 block edge: dev 15 ['R4-python-01', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-08', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R4-tsx-17', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07', 'R5-tsx-03', 'R5-tsx-09']; held-out 3
- I13b first line: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-typescript-04', 'R4-typescript-10', 'R4-tsx-06', 'R4-tsx-17', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 3
- I14 nostop: dev 15 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07', 'R5-tsx-09']; held-out 2
- I15 stem: dev 15 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07', 'R5-tsx-09']; held-out 2
- I16 path: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I17 fused50+BM25top50: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I18 cap=5: dev 13 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-07', 'R5-javascript-08']; held-out 2
- I19 hand-added names: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I19d script detector: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I21 V3 both: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I22 gamma=0.25: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-02', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-javascript-06', 'R5-javascript-07']; held-out 3
- I23 lev<=2: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2
- I26 30/15 slices top 3: dev 7 ['R4-python-04', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-15', 'R5-javascript-06', 'R5-javascript-08']; held-out 2
- I27 tags: dev 14 ['R4-python-01', 'R4-python-04', 'R4-python-10', 'R4-python-12', 'R4-python-16', 'R4-javascript-02', 'R4-javascript-17', 'R4-typescript-04', 'R4-tsx-06', 'R4-tsx-15', 'R5-python-01', 'R5-python-09', 'R5-javascript-06', 'R5-javascript-07']; held-out 2

Notes on single ideas:
- I9: the "T=10 units" and "6r2 rule" rows are checks, not variants, and are never picked. The 6r2-rule check rebuilt the saved 6r2 top 10 for 160/160 (`check_6r2.out`).
- I12 gate: 6 of the 13 A+B misses got a centred slice that span-hits the answer, so the gate passed (needs 6; `gate12.out`).
- I19 hand-added best case flipped 2 of 3 (R5-typescript-01, R5-typescript-07; `i19_flip.out`), so the detector was built as `I19d`, tier B, measured. How the detector works: script name = first word of the Unicode name of each non-ASCII letter inside a string literal, with Latin left out. Those names become BM25 tokens and a first line of the rerank input.
- I17 and I14-I16, I18, I19d, I21, I23, I27 are `BM25 side only`: the vector leg past the fused 50 was never saved (`retrieval.py:974-975`).
- I18 is also `measured with score cache, BM25 refill only`.
- No row gains or loses because of a reranker input cut: there are 0 cut inputs (section 10).

## 6. Group results table

Each row adds one member, in pipeline order. "vs previous row" and "vs 6d" list the dev fixes and losses. The keep rule is checked against 6d. These are groups: the owner has not ruled whether a group counts as one step.

| group | row | dev span@5 | dev +alt | held-out span@5 | unit@5 dev/ho | near@10 dev/ho | vs previous row | vs 6d | keep rule (dev, vs 6d) | sign p | reachable-only dev, ho |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G-A | +I8 bonus beta=0.1 | 103 | 105 | 25 | 104/22 | 104/29 | - | +5 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ty:R4-typescript-10; ts:R4-tsx-04 / -1 ty:R5-typescript-05 (ho +2/-0) | FAIL: 5 fixes <6, 1 losses | 0.2188 | 103/120 , 25/40 |
| G-A | +I3 soft k=1 | 101 | 104 | 24 | 105/25 | 103/28 | +1 ts:R4-tsx-09 / -3 py:R4-python-15; ty:R4-typescript-10; ts:R4-tsx-04 (ho +0/-1) | +3 py:R5-python-02; ja:R5-javascript-08; ts:R4-tsx-09 / -1 ty:R5-typescript-05 (ho +1/-0) | FAIL: 3 fixes <6, 1 losses | 0.625 | 101/120 , 24/40 |
| G-A | +I1 | 102 | 105 | 26 | 104/25 | 104/30 | +1 ts:R4-tsx-07 / -0 - (ho +2/-0) | +4 py:R5-python-02; ja:R5-javascript-08; ts:R4-tsx-07,R4-tsx-09 / -1 ty:R5-typescript-05 (ho +3/-0) | FAIL: 4 fixes <6, 1 losses | 0.375 | 102/120 , 26/40 |
| G-B | 6r2 (siblings of the top 10 windows) | 102 | 105 | 24 | 105/23 | 104/25 | - | +3 ty:R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 / -0 - (ho +1/-0) | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 102/120 , 24/40 |
| G-B | +I9 T=3 | 102 | 105 | 24 | 105/23 | 104/25 | +0 - / -0 - (ho +0/-0) | +3 ty:R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 / -0 - (ho +1/-0) | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 102/120 , 24/40 |
| G-B | +I12 h=0 | 102 | 105 | 25 | 105/23 | 105/26 | +1 ts:R4-tsx-09 / -1 ts:R5-tsx-09 (ho +1/-0) | +3 ty:R5-typescript-10; ts:R4-tsx-09,R5-tsx-03 / -0 - (ho +2/-0) | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 102/120 , 25/40 |
| G-B | +I1 | 103 | 106 | 26 | 105/24 | 106/28 | +1 py:R5-python-02 / -0 - (ho +1/-0) | +4 py:R5-python-02; ty:R5-typescript-10; ts:R4-tsx-09,R5-tsx-03 / -0 - (ho +3/-0) | FAIL: 4 fixes <6 | 0.125 | 103/120 , 26/40 |
| G-C | I17 alone | 98 | 102 | 23 | 104/23 | 100/25 | - | +0 - / -1 ty:R5-typescript-08 (ho +0/-0) | FAIL: 0 fixes <6, 1 losses, 0 languages <3 | 1 | 98/120 , 23/40 |
| G-C | +I14 | 100 | 103 | 23 | 104/23 | 102/25 | +2 ts:R5-tsx-03,R5-tsx-09 / -0 - (ho +1/-1) | +2 ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +1/-1) | FAIL: 2 fixes <6, 1 losses, 1 languages <3 | 1 | 100/120 , 23/40 |
| G-C | +I15 | 99 | 102 | 23 | 103/23 | 101/24 | +0 - / -1 ty:R5-typescript-04 (ho +1/-1) | +2 ts:R5-tsx-03,R5-tsx-09 / -2 ty:R5-typescript-04,R5-typescript-08 (ho +1/-1) | FAIL: 2 fixes <6, 2 losses, 1 languages <3 | 1 | 99/120 , 23/40 |
| G-C | +I16 | 99 | 102 | 23 | 103/23 | 101/24 | +0 - / -0 - (ho +0/-0) | +2 ts:R5-tsx-03,R5-tsx-09 / -2 ty:R5-typescript-04,R5-typescript-08 (ho +1/-1) | FAIL: 2 fixes <6, 2 losses, 1 languages <3 | 1 | 99/120 , 23/40 |
| G-C | +I19 detector | 102 | 105 | 25 | 106/25 | 104/26 | +3 ty:R4-typescript-18,R5-typescript-04,R5-typescript-07 / -0 - (ho +2/-0) | +4 ty:R4-typescript-18,R5-typescript-07; ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +3/-1) | FAIL: 4 fixes <6, 1 losses, 2 languages <3 | 0.375 | 102/120 , 25/40 |
| G-C | +I21 V3 both | 102 | 105 | 25 | 106/25 | 104/26 | +0 - / -0 - (ho +0/-0) | +4 ty:R4-typescript-18,R5-typescript-07; ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +3/-1) | FAIL: 4 fixes <6, 1 losses, 2 languages <3 | 0.375 | 102/120 , 25/40 |
| G-C | +language-name table | 104 | 107 | 25 | 107/25 | 106/26 | +2 ty:R5-typescript-01,R5-typescript-10 / -0 - (ho +0/-0) | +6 ty:R4-typescript-18,R5-typescript-01,R5-typescript-07,R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +3/-1) | FAIL: 1 losses, 2 languages <3 | 0.125 | 104/120 , 25/40 |
| G-S6 | I17 alone | 98 | 102 | 23 | 104/23 | 100/25 | - | +0 - / -1 ty:R5-typescript-08 (ho +0/-0) | FAIL: 0 fixes <6, 1 losses, 0 languages <3 | 1 | 98/120 , 23/40 |
| G-S6 | +I18 cap=5 | 92 | 96 | 23 | 100/23 | 97/26 | +1 ja:R5-javascript-08 / -7 py:R4-python-12,R5-python-04; ja:R5-javascript-06; ty:R4-typescript-14,R4-typescript-20,R5-typescript-02; ts:R4-tsx-13 (ho +2/-2) | +1 ja:R5-javascript-08 / -8 py:R4-python-12,R5-python-04; ja:R5-javascript-06; ty:R4-typescript-14,R4-typescript-20,R5-typescript-02,R5-typescript-08; ts:R4-tsx-13 (ho +2/-2) | FAIL: 1 fixes <6, 8 losses, 1 languages <3 | 0.03906 | 92/120 , 23/40 |
| G-S6 | +I14 | 92 | 96 | 23 | 100/23 | 97/25 | +0 - / -0 - (ho +1/-1) | +1 ja:R5-javascript-08 / -8 py:R4-python-12,R5-python-04; ja:R5-javascript-06; ty:R4-typescript-14,R4-typescript-20,R5-typescript-02,R5-typescript-08; ts:R4-tsx-13 (ho +3/-3) | FAIL: 1 fixes <6, 8 losses, 1 languages <3 | 0.03906 | 92/120 , 23/40 |
| G-ALL | +I14 | 100 | 103 | 23 | 104/23 | 102/25 | - | +2 ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +1/-1) | FAIL: 2 fixes <6, 1 losses, 1 languages <3 | 1 | 100/120 , 23/40 |
| G-ALL | +I14+I17 | 100 | 103 | 23 | 104/23 | 102/25 | +0 - / -0 - (ho +0/-0) | +2 ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +1/-1) | FAIL: 2 fixes <6, 1 losses, 1 languages <3 | 1 | 100/120 , 23/40 |
| G-ALL | +I14+I17+6r2 | 101 | 104 | 24 | 104/23 | 103/25 | +1 ty:R5-typescript-10 / -0 - (ho +1/-0) | +3 ty:R5-typescript-10; ts:R5-tsx-03,R5-tsx-09 / -1 ty:R5-typescript-08 (ho +2/-1) | FAIL: 3 fixes <6, 1 losses, 2 languages <3 | 0.625 | 101/120 , 24/40 |
| G-ALL | +I14+I17+6r2+I8 | 102 | 103 | 27 | 103/23 | 103/29 | +4 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ts:R4-tsx-04 / -3 ty:R4-typescript-06,R5-typescript-05; ts:R4-tsx-15 (ho +3/-0) | +7 py:R4-python-15,R5-python-02; ja:R5-javascript-08; ty:R5-typescript-10; ts:R4-tsx-04,R5-tsx-03,R5-tsx-09 / -4 ty:R4-typescript-06,R5-typescript-05,R5-typescript-08; ts:R4-tsx-15 (ho +4/-0) | FAIL: 4 losses | 0.5488 | 102/120 , 27/40 |

Group notes:
- G-A members: best of I7/I8 = I8 β 0.1, best of I3/I4/I5 = I3 soft k=1, best of I1/I2 = I1. Picks came from dev scores alone (`picks.json`).
- G-C runs on the I17 pool. The language-name table appears only here, as the brief allows.
- G-ALL members (best member alone, dev, tier C excluded, each used once): G-A → I8, G-B → 6r2, G-C → I14 (ties I19d at 100, and I14 is listed earlier), G-S6 → I17.
- One script fix during G-ALL: 6r2's added sibling windows have no first-stage rank, so the score re-sort helper crashed (`KeyError: '_r0'`). It now gives them a rank past the pool. Only I5 A-first, I6 and I7 read that rank, and none of them is stacked after an expansion here. So no saved result changed.

## 7. Not tested

- I20 WordNet synonyms: `not tested: no offline WordNet`. `nltk` is not installed in `.venv-app` or system Python, and no WordNet data folder was found (`fd -t d -i wordnet`).
- I24 offline question writer: `not tested: no local question writer`. No ollama, llama.cpp, gguf or doc2query model was found, and no hosted model was called.
- I25 code-aware embedder or reranker: `not tested: step 5 lane owns it`.
- I28 multilingual first stage: `not tested: needs the embedder`.
- I17 vector side and I16 embedded side: `not tested: needs the model-1 lane's legs.json` (the vector leg past 50 was never saved).
- The 5 traps in IDEAS section 3 were skipped by rule: return the whole function, strip comments, many question versions, language-name table alone (used only inside G-C), and add search words from the first results.

## 8. Recommended round-7 order (only measured or exact gains)

All costs are runtime costs. Reranker rates: 0.14 s per pair at 8 threads in the lab, 0.276 s per pair at 2 threads on the Space.

1. **G-B: 6r2 + containment collapse (I1).** Dev 103 (+4, 0 losses, 3 languages), held-out 26.
   - Cost: 10.6 extra reranker pairs per question (about 1.5 s lab, 2.9 s Space). The collapse is free.
   - It is the nearest to passing: 2 fixes short.
2. **I11 V1: split identifiers in the reranker input.** Dev 102 (+3, 0 losses), held-out 24. Cost: 0 extra pairs, text rewrite only.
3. **I6 w = 0.9: rank blend with the first-stage order.** Dev 101 (+2, 0 losses), held-out 24. Exact, cost 0.
4. **I8 β = 0.1: function-vote bonus.** Dev 103 (+5, −1: R5-typescript-05), held-out 25. Cost 0, because it reuses the 50 scores. It carries one loss, so it cannot pass alone.
5. **G-C's I19 detector + language-name table.** Dev +6 −1, typescript and tsx only, held-out 25.
   - Cost: I19d alone adds 18.5 pairs per question (the BM25 extras in the I17 pool).
   - The table only works for zod locale files.

Untested proposal (needs pre-registration and a go): stack 6r2 + I11 V1 + I6 w=0.9 + I1. Alone, their dev fixes cover 6 questions in 4 languages with 0 losses: R5-python-02, R5-javascript-08, R5-typescript-10, R4-tsx-07, R4-tsx-09, R5-tsx-03. That reaches the keep bar only if the members do not get in each other's way, and this replay did not measure it.

## 9. Open doubts

- **Overfitting:** each grid pick used dev only, from up to 8 variants on 120 questions. Held-out has only 40 questions, so ±2 there is within noise.
  - I8 β = 0.1 and β = 0.2 tie at 103 on dev; the earlier-listed one was taken.
  - I10 C=10 got 6 fixes but 4 losses.
- **Mixed cache:** 8009 cached scores came from batch 64 with the pool on; the rest came from batch 4 with the pool off. The 200-pair sample showed 0 difference, but that is a sample, not every pair.
- **BM25 side only:** pool ideas (I14-I18, I19d, I21, I23, I27) are BM25-only. A real second-leg change also moves vector ranks, which this replay could not see.
- **Best case is not a gain:** I13, I13b, I19 (hand-added) and I23 are best case only.
- **I19d rules fixed at build time:** the detector details (Latin left out, any letter inside a string literal counts) were fixed when it was built, after the hand-added best case flipped 2 of 3. Section 3 named the detector but not those details.
- **More hits ride on second windows:** I8 raises the IDEAS 4.1 at-risk count from 14 to 20 on dev. Its hits rely more on a function's second window, which is the risk IDEAS 4.1 names.
- **Machine sharing:** the model-1 lane shared the machine, so the measured rates may be slow. Scores do not depend on the rate: 2 vs 8 threads gave diff 0, and two runs gave diff 0.

## 10. Limit checks

**Reranker input cut (GAP-125).** The 6d scorer's cap is `rerank.py:95` `self.limit = model.tokenizer.truncation["max_length"]` = 1024, because `rerank.py:77` `LIMITS` has no 6d entry and fastembed sets the cap. Counts below use the scorer's own never-cutting tokenizer (`rerank.py:96-98`), special tokens included (`limits.out`).

| inputs | count | over 1024 | hits lost to the cut |
|---|---|---|---|
| 6d own 50 | 7945 | 0 | 0 |
| I10 C=3 / C=10 | 8768 / 8768 | 0 / 0 | 0 |
| I11 V1 / V2 / V3 | 7945 each | 0 | 0 |
| I12 h=0 / 2 / 5 | 8291 / 8406 / 8432 | 0 | 0 |
| I13 V1 / V2 / V3 | 11944 / 11170 / 8617 | 0 | 0 |
| I13b | 7945 | 0 | 0 |
| I19 hand-added / I19d detector | 10783 / 10782 | 0 | 0 |
| I22 γ 0.25 / 0.5 / 1.0 | 17087 each | 0 | 0 |
| I26 | 10883 | 0 | 0 |

- The longest 6d input is 660 tokens, and the longest window has 538 tokens (`limits_check.out`). The longest new input among the 57,328 extra pairs is 824 tokens (`trial_build.out`).
- So no idea wins or loses because of a cut, and no row is flagged.

**Unreachable answers (GAP-01).** Files over 50,000 bytes are skipped (`codebase-intelligence/core/ingestion/walker.py:207`, inherited through `shared/units.py:33`).
- Every one of the 160 gold files (120 dev, 40 held-out) has at least one chunk in `r4-chunks-line-windows+name.json` (`reach.json`).
- Unreachable ids: none. The largest gold file is 49,646 bytes.
- So "reachable only" equals "all questions" for 6d and every idea and group: 6d is 99/120 and 23/40 both ways. Every row in sections 5 and 6 shows both.
- The keep rule stays on all 120 dev.

**Fingerprints and network:**
- All 9 code fingerprints matched before Step 0 and before every scoring pass: 30 checks, all 9/9, 0 `BRIEF-WRONG` (`fp.out`).
- `network_calls` = 0 for every scoring process.

REPORT COMPLETE
