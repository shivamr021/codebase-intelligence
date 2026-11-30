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
