KEEP RULE gte-F2 vs 6d (dev, both runs): **keep 6d**; cross-check with pool-recall/pool.py keep_rule: same
- run 1: fixes 8 (R4-python-14 (python), R4-python-15 (python), R4-typescript-10 (typescript), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R5-python-02 (python), R5-tsx-03 (tsx), R5-tsx-09 (tsx)); losses 3 (R4-typescript-12 (typescript), R5-python-08 (python), R5-typescript-04 (typescript)); languages 3
- run 2: fixes 8 (R4-python-14 (python), R4-python-15 (python), R4-typescript-10 (typescript), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R5-python-02 (python), R5-tsx-03 (tsx), R5-tsx-09 (tsx)); losses 3 (R4-typescript-12 (typescript), R5-python-08 (python), R5-typescript-04 (typescript)); languages 3

### dev (120) strict span-hit@5, with-alternates, near@10, unit-hit@5, recall@50
| arm | run | strict@5 | with-alt | near@10 | unit@5 | recall@50 |
|---|---|---|---|---|---|---|
| 6d | 1 | 99 | 103 | 101 | 104 | 109 |
| 6d | 2 | 99 | 103 | 101 | 104 | 109 |
| F2 | 1 | 101 | 103 | 103 | 106 | 113 |
| F2 | 2 | 101 | 103 | 103 | 106 | 113 |
| gte-6d | 1 | 101 | 104 | 104 | 105 | 109 |
| gte-6d | 2 | 101 | 104 | 104 | 105 | 109 |
| gte-F2 | 1 | 104 | 106 | 107 | 106 | 113 |
| gte-F2 | 2 | 104 | 106 | 107 | 106 | 113 |

per-language hit@5 (run 1): 6d: javascript 26/30, python 27/30, tsx 22/30, typescript 24/30; F2: javascript 26/30, python 28/30, tsx 24/30, typescript 23/30; gte-6d: javascript 26/30, python 28/30, tsx 24/30, typescript 23/30; gte-F2: javascript 26/30, python 29/30, tsx 26/30, typescript 23/30
- flips dev gte-F2 vs 6d, run 1: 8 fixes [R4-python-14 (python), R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript), R5-python-02 (python), R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; 3 losses [R4-typescript-12 (typescript), R5-python-08 (python), R5-typescript-04 (typescript)]
- flips dev gte-F2 vs 6d, run 2: 8 fixes [R4-python-14 (python), R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript), R5-python-02 (python), R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; 3 losses [R4-typescript-12 (typescript), R5-python-08 (python), R5-typescript-04 (typescript)]
- flips dev gte-F2 vs F2, run 1: 5 fixes [R4-python-14 (python), R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript)]; 2 losses [R4-typescript-12 (typescript), R5-python-08 (python)]
- flips dev gte-F2 vs F2, run 2: 5 fixes [R4-python-14 (python), R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript)]; 2 losses [R4-typescript-12 (typescript), R5-python-08 (python)]
- flips dev gte-F2 vs gte-6d, run 1: 3 fixes [R4-python-14 (python), R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; 0 losses [-]
- flips dev gte-F2 vs gte-6d, run 2: 3 fixes [R4-python-14 (python), R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; 0 losses [-]

### heldout (40) strict span-hit@5, with-alternates, near@10, unit-hit@5, recall@50
| arm | run | strict@5 | with-alt | near@10 | unit@5 | recall@50 |
|---|---|---|---|---|---|---|
| 6d | 1 | 23 | 23 | 25 | 23 | 32 |
| 6d | 2 | 23 | 23 | 25 | 23 | 32 |
| F2 | 1 | 23 | 23 | 25 | 23 | 33 |
| F2 | 2 | 23 | 23 | 25 | 23 | 33 |
| gte-6d | 1 | 28 | 28 | 31 | 29 | 32 |
| gte-6d | 2 | 28 | 28 | 31 | 29 | 32 |
| gte-F2 | 1 | 29 | 29 | 32 | 31 | 33 |
| gte-F2 | 2 | 29 | 29 | 32 | 31 | 33 |

per-language hit@5 (run 1): 6d: javascript 7/10, python 9/10, tsx 3/10, typescript 4/10; F2: javascript 6/10, python 9/10, tsx 4/10, typescript 4/10; gte-6d: javascript 7/10, python 10/10, tsx 5/10, typescript 6/10; gte-F2: javascript 7/10, python 10/10, tsx 7/10, typescript 5/10
- flips heldout gte-F2 vs 6d, run 1: 7 fixes [R6-python-02 (python), R6-tsx-01 (tsx), R6-tsx-03 (tsx), R6-tsx-08 (tsx), R6-tsx-10 (tsx), R6-typescript-03 (typescript), R6-typescript-06 (typescript)]; 1 losses [R6-typescript-01 (typescript)]
- flips heldout gte-F2 vs 6d, run 2: 7 fixes [R6-python-02 (python), R6-tsx-01 (tsx), R6-tsx-03 (tsx), R6-tsx-08 (tsx), R6-tsx-10 (tsx), R6-typescript-03 (typescript), R6-typescript-06 (typescript)]; 1 losses [R6-typescript-01 (typescript)]
- flips heldout gte-F2 vs F2, run 1: 7 fixes [R6-javascript-01 (javascript), R6-python-02 (python), R6-tsx-01 (tsx), R6-tsx-08 (tsx), R6-tsx-10 (tsx), R6-typescript-03 (typescript), R6-typescript-06 (typescript)]; 1 losses [R6-typescript-01 (typescript)]
- flips heldout gte-F2 vs F2, run 2: 7 fixes [R6-javascript-01 (javascript), R6-python-02 (python), R6-tsx-01 (tsx), R6-tsx-08 (tsx), R6-tsx-10 (tsx), R6-typescript-03 (typescript), R6-typescript-06 (typescript)]; 1 losses [R6-typescript-01 (typescript)]
- flips heldout gte-F2 vs gte-6d, run 1: 3 fixes [R6-tsx-01 (tsx), R6-tsx-03 (tsx), R6-tsx-10 (tsx)]; 2 losses [R6-tsx-04 (tsx), R6-typescript-05 (typescript)]
- flips heldout gte-F2 vs gte-6d, run 2: 3 fixes [R6-tsx-01 (tsx), R6-tsx-03 (tsx), R6-tsx-10 (tsx)]; 2 losses [R6-tsx-04 (tsx), R6-typescript-05 (typescript)]

### github (40) strict span-hit@5, with-alternates, near@10, unit-hit@5, recall@50
| arm | run | strict@5 | with-alt | near@10 | unit@5 | recall@50 |
|---|---|---|---|---|---|---|
| 6d | 1 | 28 | 28 | 30 | 22 | 32 |
| 6d | 2 | 28 | 28 | 30 | 22 | 32 |
| F2 | 1 | 27 | 27 | 29 | 21 | 34 |
| F2 | 2 | 27 | 27 | 29 | 21 | 34 |
| gte-6d | 1 | 28 | 28 | 30 | 24 | 32 |
| gte-6d | 2 | 28 | 28 | 30 | 24 | 32 |
| gte-F2 | 1 | 29 | 29 | 31 | 24 | 34 |
| gte-F2 | 2 | 29 | 29 | 31 | 24 | 34 |

per-language hit@5 (run 1): 6d: javascript 8/10, python 10/10, tsx 4/10, typescript 6/10; F2: javascript 8/10, python 10/10, tsx 4/10, typescript 5/10; gte-6d: javascript 8/10, python 10/10, tsx 4/10, typescript 6/10; gte-F2: javascript 8/10, python 10/10, tsx 5/10, typescript 6/10
- flips github gte-F2 vs 6d, run 1: 2 fixes [R7-javascript-03 (javascript), R7-tsx-01 (tsx)]; 1 losses [R7-javascript-01 (javascript)]
- flips github gte-F2 vs 6d, run 2: 2 fixes [R7-javascript-03 (javascript), R7-tsx-01 (tsx)]; 1 losses [R7-javascript-01 (javascript)]
- flips github gte-F2 vs F2, run 1: 3 fixes [R7-javascript-03 (javascript), R7-tsx-01 (tsx), R7-typescript-09 (typescript)]; 1 losses [R7-javascript-01 (javascript)]
- flips github gte-F2 vs F2, run 2: 3 fixes [R7-javascript-03 (javascript), R7-tsx-01 (tsx), R7-typescript-09 (typescript)]; 1 losses [R7-javascript-01 (javascript)]
- flips github gte-F2 vs gte-6d, run 1: 1 fixes [R7-tsx-01 (tsx)]; 0 losses [-]
- flips github gte-F2 vs gte-6d, run 2: 1 fixes [R7-tsx-01 (tsx)]; 0 losses [-]

### 4b fix-set overlap (dev; fixes vs 6d, run 1 / run 2)
- run 1: F2 only 2 [R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; gte only 4 [R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript)]; both alone 1 [R5-python-02 (python)]; combination only (neither alone) 1 [R4-python-14 (python)]; combined 8; lost by combining 0 [-]
- run 2: F2 only 2 [R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; gte only 4 [R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript)]; both alone 1 [R5-python-02 (python)]; combination only (neither alone) 1 [R4-python-14 (python)]; combined 8; lost by combining 0 [-]

network_calls: run 1 0, run 2 0; run-2 match: {'max_abs_diff': 2.5033950805664062e-06, 'match': True, 'pairs': 500, 'tol': 0.0001, 'file': '/home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/data/scores-gte-6d-run2-f53e838f63a8.jsonl'}
