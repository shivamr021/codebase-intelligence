
- P3 (near ties): R4-tsx-09 moves 6 → 4 under T1 and S1 (the only P3 id fixed). R6-python-02 improves 13 → 12 (still out of the top 5). R6-tsx-02 and R6-typescript-03 get worse (26 → 29, 17 → 18). R5-javascript-04 stays at 25.
- P5 (locale): L1 brings R5-typescript-01 into the pool at rank 6 and R5-typescript-07 at rank 10, and R6-typescript-09 (held-out) at rank 5, the only hit. R4-typescript-18 and R5-typescript-10 stay OUT (the answer windows of `km.ts` and `fr.ts` rank 121 and 142 in the L1 BM25 leg). R6-typescript-07 stays OUT. L2 moves none of them: the right file is not in the pool, so a boost on the reranker logit has nothing to lift.

### 3.4 Tried and learned, per arm

- L1: the locale name does lift two locale files into the pool, but only to rank 6 and 10. Name-in-BM25 is too weak because generic `checks.ts`-style pieces share the name-free words and outrank the locale file; two of four locale misses never reach the pool at all.
- L2: a logit boost never fires usefully. It acts only on pool members, and the misses are mostly not in the pool (recall@50 109 vs 120). Dev, held-out and GitHub flips are 0 at δ=0.1.
- T1: the shared-word penalty reorders a lot (83 to 118 questions) for no net dev gain. The β that fixes 2 (0.1 to 0.4) loses 2 to 12. Gating cuts the reordering to 22 to 28 questions but fixes only 1. "More shared words wins" is a real tilt on a few questions, but it also carries real signal on others, so removing it costs about as much as it gains.
- S1: a stack of two arms with no gain adds nothing (L1 adds 0 fixes, T1 adds 2 and 2 losses): dev 99, same as `6d`.

### 3.5 Memory and speed per arm

The arms use no new scoring beyond the 1979 base+L1 pairs (peak RSS 2.88 GB at 8 threads) and 84 pairs at 2 threads (2.56 GB). Re-ordering cached scores for all 200 questions and every variant takes seconds on one core with a few hundred MB. See section 1 for s/pair at 2 and 8 threads.

## 4. Secondary row: S1 on top of G-B (no verdict)

Pipeline (the replay's own functions, read only): 6-base pool (L1 pool) → siblings of the top-10 windows (`6r2`) → siblings of the top 3 functions (I9 T=3) → centred slice h=0 (I12) → S1 stage (T1 β=0.1 ungated on the merged pool) → containment collapse. 535 new pairs scored (section 1). G-B alone rebuilds the saved replay G-B for 160/160 questions. Both runs gave the same numbers.

| row | dev strict | dev +alt | held-out | GitHub | dev fix / loss | held-out fix / loss | GitHub fix / loss |
|---|---|---|---|---|---|---|---|
| 6d | 99 | 103 | 23 | 28 | | | |
| G-B (replay reference) | 103 | 106 | 26 | 27 | +4 / −0 | +3 / −0 | +0 / −1 |
| S1+G-B | 104 | 106 | 25 | 26 | +6 / −1 | +3 / −1 | +0 / −2 |

- Against `6d`: S1+G-B is +5 on dev (99 → 104), +2 on held-out (23 → 25), −2 on GitHub (28 → 26).
- Against G-B (103/106, 26, 27): dev +1 strict, 0 with alternates, held-out −1, GitHub −1. Net across the 200 questions: −1. No verdict is given for this row and none is implied. Beside G-B the dev gains are R4-tsx-04 and R5-tsx-09 and the dev loss is R5-typescript-05; held-out loses R6-javascript-10 and GitHub loses R7-typescript-06.
- `S1+G-B` on dev has 6 fixes, 1 loss, in python, tsx and typescript = 3 languages. That meets the keep numbers of "6 fixes, 3 languages" but has a loss, and the keep rule is for the six arms against `6d`, not for this row; shown for reference only.

## 5. Two runs

| check | result |
|---|---|
| run 1 vs run 2 top-10 id lists, all 200 questions, every variant of 6d, L1, L2, T1, S1, S1-gb | 0 questions differ in every arm (`run-match.json`, `compare_runs.py`) |
| every metric field (all three parts) | 0 fields differ in every arm |
| `network_calls` | 0 in run 1 and 0 in run 2 for every arm |
| seeded rescore, 500 pairs, seed 20261121, drawn from all 6-base and L1 pool pairs, scored with no old cache | max abs diff 0.0 against the first run's scores (limit 1e-4); `rescore-diff.json` |
| `.exit` files | every one holds `0` |

Run 2 is a fresh process that rebuilds pools from the run-2 copy of the saved legs. Both runs score from the same cached scores, so the match proves the pool rebuild, ordering and metric code is deterministic; the 500-pair rescore is what proves the cached scores themselves reproduce.

## 6. Keep rule (both runs)

| arm | dev strict | fixes / losses | fix languages | result |
|---|---|---|---|---|
| L1 | 99 | 0 / 0 | none | keep 6d |
| L2 (δ=0.1) | 99 | 0 / 0 | none | keep 6d |
| T1 (β=0.1 ungated) | 99 | 2 / 2 | tsx | keep 6d |
| S1 (L1 + T1 β=0.1) | 99 | 2 / 2 | tsx | keep 6d |

Run 1 and run 2 agree on every row, so the 2-run decision is `keep 6d` for all four arms. No arm reaches the 6-fix bar (best: 2). The secondary row has no verdict.

## 7. Tests, Mutation Check, gap

**Tests.** Skills `tdd` (not `superpowers:test-driven-development`) and `writing-good-tests.md` were read before the first test; tests were written one at a time and run red before the code. Group sizes (hand-counted by name): middle 14, edge 4, bad 5 = 23.
- middle (14): the real arms' behaviour on small hand-made pools (locale names, folder gate, L1 pool through BM25 and RRF, L2 boost, T1 penalty and gate, S1 stack order, re-sort, changed count, flips per language, pick, the cache).
- edge (4): the keep-rule bars (5 fixes, 2 languages, 9 fixes with one loss, run 1 pass and run 2 fail).
- bad (5): a scorer that marks every query a hit, a cache from other settings, a torn middle line, a torn last line, a write-once overwrite.
- Zero-sized group: none.

Test Rigor Check: every expectation is a hand-worked literal (no change detector, no source grep, no mock of an inner part). Some tests were green on arrival (folder gate, most keep-rule bars, the pick test) because the code already did the right thing; for those the Mutation Check is the proof.

Command (from `P4/`): `PYTHONDONTWRITEBYTECODE=1 P4/.venv-app/bin/python -m pytest -q -p no:cacheprovider locale-tie/tests` → `23 passed in 0.15s`, exit 0 (`final-tests.txt`).

**Mutation Check** (`mutate_lt.py` rewrites one line, runs the suite, restores the file; `mutation.json`). The first pass gave 21 killed, 3 survivors and 2 mutants that did not apply (their search text matched 2 or 0 places). Survivors: locale-folder size gate off and torn last line parsed (real test gaps, so I added one test each), and strict hit@5 reading rank 10 (a mutant that changed nothing, so I rewrote it). I corrected the 2 non-applying mutants. Second pass: 26 mutants, 26 KILLED, suite green after the restore, exit 0.

