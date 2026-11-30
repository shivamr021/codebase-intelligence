
### gte-6d

Verdict: **keep 6d** (`/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/20261121-082311-p4-lab-gte-6d`)

| run | dev strict@5 | 6d | fixes | losses | fix languages | rule ok | network_calls | run-2 match |
|---|---|---|---|---|---|---|---|---|
| 1 | 101/120 | 99/120 | 5: python: R4-python-15, R5-python-02; typescript: R4-typescript-10; tsx: R4-tsx-07, R4-tsx-09 | 3: typescript: R4-typescript-12, R5-typescript-04; python: R5-python-08 | 3 | False | 0 | - |
| 2 | 101/120 | 99/120 | 5: python: R4-python-15, R5-python-02; typescript: R4-typescript-10; tsx: R4-tsx-07, R4-tsx-09 | 3: typescript: R4-typescript-12, R5-typescript-04; python: R5-python-08 | 3 | False | 0 | max abs diff 2.24e-06 over 500 pairs: True |

Run 1 order == run 2 order for all 200 questions (all 50): True

| set | arm strict@5 | 6d strict@5 | with-alternates | unit-hit@5 | near@10 | span recall@50 | per language hit@5 (py/js/ts/tsx) |
|---|---|---|---|---|---|---|---|
| dev run 1 | 101/120 | 99/120 | 104 | 105 | 104 | 109 | 28/26/23/24 |
| dev run 2 | 101/120 | 99/120 | 104 | 105 | 104 | 109 | 28/26/23/24 |
| heldout run 1 | 28/40 | 23/40 | 28 | 29 | 31 | 32 | 10/7/6/5 |
| heldout run 2 | 28/40 | 23/40 | 28 | 29 | 31 | 32 | 10/7/6/5 |
| github run 1 | 28/40 | 28/40 | 28 | 24 | 30 | 32 | 10/8/6/4 |
| github run 2 | 28/40 | 28/40 | 28 | 24 | 30 | 32 | 10/8/6/4 |

Flip table (run 1; run 2 equal unless noted):

- dev run 1: FIXED 5 R4-python-15, R4-tsx-07, R4-tsx-09, R4-typescript-10, R5-python-02; REGRESSED 3 R4-typescript-12, R5-python-08, R5-typescript-04
- dev run 2: FIXED 5 R4-python-15, R4-tsx-07, R4-tsx-09, R4-typescript-10, R5-python-02; REGRESSED 3 R4-typescript-12, R5-python-08, R5-typescript-04
- heldout run 1: FIXED 6 R6-python-02, R6-tsx-04, R6-tsx-08, R6-typescript-03, R6-typescript-05, R6-typescript-06; REGRESSED 1 R6-typescript-01
- heldout run 2: FIXED 6 R6-python-02, R6-tsx-04, R6-tsx-08, R6-typescript-03, R6-typescript-05, R6-typescript-06; REGRESSED 1 R6-typescript-01
- github run 1: FIXED 1 R7-javascript-03; REGRESSED 1 R7-javascript-01
- github run 2: FIXED 1 R7-javascript-03; REGRESSED 1 R7-javascript-01

P3 / P7 ids (strict span rank in the top 10, 6d -> arm, run 1):

- P3 R4-tsx-09 (dev): rank 6 -> 1
- P3 R5-javascript-04 (dev): rank None -> 7
- P3 R6-python-02 (heldout): rank None -> 1
- P3 R6-tsx-02 (heldout): rank None -> None
- P3 R6-typescript-03 (heldout): rank None -> 1
- P7 R4-python-15 (dev): rank 7 -> 2
- P7 R5-typescript-07 (dev): rank None -> None
- P7 R6-javascript-06 (heldout): rank 7 -> 6
- P7 R6-typescript-03 (heldout): rank None -> 1

### qwen-6d: no 2 runs; no verdict
