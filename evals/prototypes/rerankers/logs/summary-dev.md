
### gte-6d

Verdict: **keep 6d** (`/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/20261121-082311-p4-lab-gte-6d`)

| run | dev strict@5 | 6d | fixes | losses | fix languages | rule ok | network_calls | run-2 match |
|---|---|---|---|---|---|---|---|---|
| 1 | 101/120 | 99/120 | 5: python: R4-python-15, R5-python-02; typescript: R4-typescript-10; tsx: R4-tsx-07, R4-tsx-09 | 3: typescript: R4-typescript-12, R5-typescript-04; python: R5-python-08 | 3 | False | 0 | - |
| 2 | 101/120 | 99/120 | 5: python: R4-python-15, R5-python-02; typescript: R4-typescript-10; tsx: R4-tsx-07, R4-tsx-09 | 3: typescript: R4-typescript-12, R5-typescript-04; python: R5-python-08 | 3 | False | 0 | max abs diff 2.24e-06 over 500 pairs: True |

Run 1 order == run 2 order for all 200 questions (all 50): True

### qwen-6d: no 2 runs; no verdict
