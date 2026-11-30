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

### 4b fix-set overlap (dev; fixes vs 6d, run 1 / run 2)
- run 1: F2 only 2 [R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; gte only 4 [R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript)]; both alone 1 [R5-python-02 (python)]; combination only (neither alone) 1 [R4-python-14 (python)]; combined 8; lost by combining 0 [-]
- run 2: F2 only 2 [R5-tsx-03 (tsx), R5-tsx-09 (tsx)]; gte only 4 [R4-python-15 (python), R4-tsx-07 (tsx), R4-tsx-09 (tsx), R4-typescript-10 (typescript)]; both alone 1 [R5-python-02 (python)]; combination only (neither alone) 1 [R4-python-14 (python)]; combined 8; lost by combining 0 [-]

network_calls: run 1 0, run 2 0; run-2 match: {'max_abs_diff': 2.5033950805664062e-06, 'match': True, 'pairs': 500, 'tol': 0.0001, 'file': '/home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/data/scores-gte-6d-run2-f53e838f63a8.jsonl'}
