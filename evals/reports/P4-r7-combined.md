# P4 round 7 combined stack: 6r2 + I11 V1 + I6 w=0.9 + I1, run on saved results

Status: done 2026-11-23 13:40. Section 2 was written after Step 0 passed and before any stack score existed. It is unchanged: the sha256 of the section-2 block, from its heading to its last line, was `9441b8c26ce027b4023fb2c22db6e65cedd2d26279303c640a06d05ce612d6d4` when it was written. No app code, query file, run folder or `replay-scratch/` file was changed. The GitHub question file was never opened.

## 1. Summary

- **Keep rule: `FAIL: 3 fixes <6`** in both runs. The final stack scores dev 102/120 (+3, 0 losses), held-out 25/40.
- **The fixes do not add up.** I6 w=0.9 undoes the 6r2 fixes: sibling windows get 6-base rank 51, which pushes them out of the top 5.
- **Fixes that survived:** R5-python-02 (I1 / I11), R5-javascript-08 (I6), R4-tsx-07 (I11). **Fixes that were lost:** R5-typescript-10, R5-tsx-03, R5-tsx-09 (6r2), and R4-tsx-09 (I11 alone).
- **Best row on the way:** 6r2 + I11 V1 reached dev 104 (+5, 0 losses, 3 languages) and held-out 25. It is 1 fix short of the bar and was not pre-registered as the final, so it is a lead, not a result.
- **Next step:** if the owner wants it, pre-register "6r2 + I11 V1 (+ I1)" as a new variant, or an I6 that does not punish siblings, and run it with a fresh go.

## 2. Pre-registered variant (written before any stack score; never changed after)

One variant, no grid, no tuning. Pipeline order follows the replay brief line 133.

1. **Pool: 6r2.** Start from 6d's order: the 6-base 50 sorted by the cached plain-text reranker score, stable over the 6-base run-1 order (`rerank.py:15`). Take the units of the top 10 windows of that order. Add every other window of those units in the app's order (`retrieval.py:1376-1381`), as `check_6r2.py` and `ideas.py` `x_siblings(10, "6r2")` do. The pool is the 6-base 50 followed by those siblings. The sibling set is chosen from the plain-text 6d order, so it is the same set as the saved 6r2 run.
2. **Reranker input: I11 V1.** For every window in that pool, the input text is the 6d input (plain `c["text"]`, `retrieval.py:1364-1366`) with each identifier that `code_tokens` splits into 2 or more parts replaced by its parts joined by spaces, case kept (`ideas.py` `split_idents`). Scores come from the pinned 6d reranker. The pool is then sorted by that V1 score, best first, stable over the pool order (6-base order first, siblings after, so old windows win ties as in `rerank.py:26-45`).
3. **Re-sort: I6 w=0.9.** Key = 0.9 × V1 rerank rank + 0.1 × 6-base rank, smallest first; ties go to the better V1 rerank rank. A sibling window that is not in the 6-base 50 gets 6-base rank 51.
4. **Overlap removal last: I1.** Walk the order and drop any window whose lines (start_line..read_end_line) sit inside an earlier kept window of the same repo and file (`r2collapse.py:65`, `lib.py` `contained`).

Rows, each one adds the next step: 6d (saved order) → +6r2 (plain text) → +I11 V1 → +I6 w=0.9 → +I1 (final).

Checks fixed now:
- The +6r2 row must rebuild the saved 6r2 top 10 for 160/160 questions.
- Keep rule, on dev strict span-hit@5, final row vs 6d, in both runs: 6 or more fixes, 0 losses, fixes in 3 or more languages → `PASS`; else `FAIL: <which part>`. Also printed: `retrieval.sign_test` p and the IDEAS 4.1 at-risk count.
- Two-run check (a): the 20 questions at evenly spaced positions `round(i × n / 20)`, i = 0..19, in the 160-question order, among the n questions that have new pairs; all their new pairs are scored a second time into a separate file; max abs diff must be ≤ 1e-4.
- Two-run check (b): the whole stack is computed twice from the cache, in two separate processes; every row's top 10 must be equal for all 160 questions.

## 3. Baseline check

All commands ran from `reports/combined-scratch/` (copies of the replay scripts; the originals were not edited) with `P4/.venv-app/bin/python -I`, under `systemd-run --user --scope -p MemoryMax=16G -p MemorySwapMax=0`.

| command | result | exit |
|---|---|---|
| `fp.py step0-combined` | `fingerprints: 9/9 match [step0-combined]`. The same check ran again before each scoring process (`fp.out`: 4 checks including the failed first driver attempt, all 9/9, 0 `BRIEF-WRONG`). | 0 |
| `step0.py` (`step0.out`) | Dev query file is `queries-r5.json`. 6d: dev 99/120, held-out 23/40, with alternates 103. Unit@5 104/23, near@10 101/25. `span_ranks` mismatches 0 of 160. 6r2 102/24. 6r2 + containment collapse 103/25. BM25 top 50 99/28; fused 50 ∪ BM25 top 50 111/32. Run-2 order equals run-1 for 6d, 6r2 and 6-base. Ends `ALL OK []`. | 0 |
| `combined.py eval A` / `eval B` | The stack's +6r2 row rebuilds the saved 6r2 top 10 for 160/160 questions in both runs. | 0 / 0 |

## 4. Scoring

- **Fingerprint:** `70ee21e7ff95`, the same as the replay cache. The settings are batch 4, ONNX memory pool off, 8 threads, fastembed 0.9.1, onnxruntime 1.32.0, max length 1024, and the pinned 6d model. `combined.py` stops with `BRIEF-WRONG fingerprint` if this differs; it did not.
- **Replay cache:** `replay-scratch/scores-70ee21e7ff95.jsonl` was only read (68,752 pairs, loaded with `fix=False`, so it was never truncated or appended to).
- **New pairs:** the planned count was 1670 pairs over 139 questions, all 6r2 sibling windows under V1 text, as expected. They went to `combined-scratch/scores-70ee21e7ff95.jsonl`, which has the replay's header line. A second plan found 0 pairs missing.
- **Time and memory:** 172.3 s of reranker time for 1670 pairs, inside the 1-hour budget. The run-2 rescore took 31.7 s. Peak RSS was 2.45 GB (main pass) and 2.38 GB (run 2), so both fit 16 GB. `network_calls` was 0 in both scoring logs and both eval runs. `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` were set.
- **Proof of life:** each scoring process wrote `logs/score-<label>.log.pid`, `PROGRESS` lines (146 in the main log) and `.exit` (0 for both). The first driver attempt failed before scoring because `/usr/bin/time` does not exist on this machine (`logs/score-combined.attempt1-notime.log`). It scored nothing, and the retry ran without that wrapper.
- **Two-run check (a):** 20 fixed questions (evenly spaced among the 139 with new pairs), 308 pairs, rescored into `scores-run2-70ee21e7ff95.jsonl`. Max abs diff 0, 0 pairs missing: **PASS** at 1e-4 (`cmp_run2.out`).
- **Two-run check (b):** the whole stack was computed twice in two separate processes (`results/stack-A.json`, `results/stack-B.json`). Top 10 was equal for 800/800 row-question pairs (5 rows × 160), and every row's numbers were identical: **PASS** (`summ.out`).

## 5. Stack rows

Both runs gave exactly the same rows, so one table stands for run A and run B. The fixes (+) and losses (−) shown are on dev strict span-hit@5. The keep rule is checked against 6d.

| row | dev span@5 (A / B) | dev +alt | held-out span@5 | unit@5 dev/ho | near@10 dev/ho | vs previous row | vs 6d | keep rule (vs 6d) | sign p | at-risk dev/ho |
|---|---|---|---|---|---|---|---|---|---|---|
| 6d | 99 / 99 | 103 | 23 | 104/23 | 101/25 | - | - | FAIL: 0 fixes <6, 0 languages <3 | 1 | 14/2 |
| +6r2 | 102 / 102 | 105 | 24 | 105/23 | 104/25 | +3 typescript: R5-typescript-10; tsx: R5-tsx-03, R5-tsx-09 / −0 | +3 / −0 (ho +1/−0) | FAIL: 3 fixes <6, 2 languages <3 | 0.25 | 15/2 |
| +I11 V1 | 104 / 104 | 105 | 25 | 104/25 | 106/28 | +2 python: R5-python-02; tsx: R4-tsx-07 / −0 | +5 / −0 (ho +3/−1) | FAIL: 5 fixes <6 | 0.0625 | 17/3 |
| +I6 w=0.9 | 101 / 101 | 104 | 24 | 103/26 | 103/27 | +1 javascript: R5-javascript-08 / −4 javascript: R5-javascript-06; typescript: R5-typescript-10; tsx: R5-tsx-03, R5-tsx-09 | +3 / −1 javascript: R5-javascript-06 (ho +3/−2) | FAIL: 3 fixes <6, 1 losses | 0.625 | 15/3 |
| +I1 (final) | 102 / 102 | 105 | 25 | 102/27 | 104/28 | +1 javascript: R5-javascript-06 / −0 | +3 python: R5-python-02; javascript: R5-javascript-08; tsx: R4-tsx-07 / −0 (ho +3/−1) | **FAIL: 3 fixes <6** | 0.25 | 15/3 |

**Keep-rule flag (final row vs 6d, dev strict span-hit@5): run A `FAIL: 3 fixes <6`; run B `FAIL: 3 fixes <6`.** `retrieval.sign_test` p = 0.25. IDEAS 4.1 at-risk count: dev 15, held-out 3 (6d: 14 and 2).

Why I6 hurt (`combined-scratch/why.out`):
- The three 6r2 fixes are all sibling windows, which carry 6-base rank 51. In the V1 row they sit at ranks 3, 4 and 3. After I6 they fall to ranks 6, 8 and 7, just outside the top 5.
- The 0.1 × 51 = 5.1 penalty is bigger than any normal rank gap at the top, so a sibling at V1 rank 1 still loses to a 6-base window ranked in the low single digits.
- R4-tsx-09, a fix of I11 V1 alone in the replay, sits at rank 6 in the V1 row here. The extra sibling windows push it down one place.

## 6. Side sets

- **Held-out 40** (same saved runs, printed only, never used to decide): 6d 23 → +6r2 24 → +I11 V1 25 → +I6 24 → final 25. The final row fixes R6-typescript-03, R6-typescript-06 and R6-typescript-07 and loses R6-javascript-10 against 6d.
- **GitHub: not scored.** `runs/20261120-152608-p4-r7-bge-gate/run-1/` does hold `6-base.json` and `6d.json` with a `github` part. Only their top-level keys were listed. Scoring would need the gold lines in `queries-r7-github.json`, and the replay Hard rules this brief keeps say never to open that file. It would also need about 2,000 new V1 pairs on a different first stage (bge gate), which this brief did not plan.

## 7. Open doubts

- **One variant, fixed rules:** the "sibling gets rank 51" rule in I6 is the brief's own wording and it is what broke the stack. A fairer blend would leave siblings out of the blend or give them their unit's best 6-base rank. That is a new variant, and it was not run here, because no tuning was allowed after a score was seen.
- **The 104 row is a lead only:** 6r2 + I11 V1 (+5, 0 losses) was an in-between row, not the pre-registered final. Picking it now would be choosing after seeing the scores. It needs its own pre-registration and a fresh go.
- **Key artifact:** the full-scan report counts R5-python-02 as a key artifact (`P4-lab2-fullscan.md:601`). Without it, the honest final is +2.
- **Small sets:** held-out has 40 questions, so ±2 there is noise.
- **Mixed cache origin:** 8,009 of the replay cache scores came from batch 64 with the pool on. The replay showed 0 difference on 200 sampled pairs; that is a sample, not every pair.

REPORT COMPLETE
