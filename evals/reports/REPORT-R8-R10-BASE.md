# REPORT R8-R10-BASE — phase GREEN

## 1. Result
- Changed: `swap-rerun/r8/score_r10.py` now does the real work, and the run folder `20261125-022948-p4-r8-r10-base/` holds parity, run 1 and run 2.
- Verified: 13 tests pass (exit 0) with the test sha unchanged; parity is 175/175 on all four checks (`parity.log:210-214`).
- Blocker: none; this is a baseline, with 0 unscorable records and 0 flips between run 1 and run 2.
- Next: the owner reads the r10 baseline below; later runs compare against `run-1/result.json`.

## 2. GREEN section
Files:
- `score_r10.py` sha256 `930d00ab1b0d31fc21e54b1bb0774374aad43802c07cc1dede228b63d5431ddc`, the same value at parity, run 1, run 2 and return time.
- `test_score_r10.py` sha256 `ab0185b1b279407d197410ac9166b1f5b4f41d4dee658f85374b54759963f3af`, equal to the RED end value.
- As read in each run: r10 file `f7666d5393b97721810d3b44ea831b7e0e382c6dc3d22d5346621c4976fb0b24`; `MANIFEST-r10.json` `c0b2000a14727f07e5c7dde32a2928f37a5729e99645f6a2eb2519f7bb403240`.

Parity (r9, 175 records; 8750 pairs reranked fresh with an empty cache, `reused 0`):
- (a) 175/175 question vectors are within 1e-5 (max diff 0).
- (b) 175/175 fused lists equal the frozen ones.
- (c) 175/175 have scores within 1e-4 and equal ranked ids (max diff 0).
- (d) 175/175 hits are equal; dev is 80/100, held-out 20/32 and GitHub 23/33; `parity_ok: true`.

Runs 1 and 2:
- `PLAN new reranker pairs 2000` was printed in both runs, and jina reported `pairs 2000, reused 0` in both.
- Run 2 had 0 flips, its fused ids matched run 1 for 40/40, and its question vectors differed by 0.
- UNSCORABLE = 0 and test_golds = 0.

Per question (run 1; run 2 is the same):

| id | repo | language | hit5 | first_hit_rank |
|---|---|---|---|---|
| R10-javascript-01 | chartjs | javascript | yes | 1 |
| R10-javascript-02 | chartjs | javascript | yes | 1 |
| R10-javascript-03 | chartjs | javascript | yes | 1 |
| R10-javascript-04 | chartjs | javascript | yes | 1 |
| R10-javascript-05 | chartjs | javascript | no | miss |
| R10-python-01 | flask | python | no | miss |
| R10-python-02 | flask | python | yes | 1 |
| R10-python-03 | flask | python | yes | 2 |
| R10-python-04 | flask | python | yes | 1 |
| R10-python-05 | flask | python | yes | 3 |
| R10-python-06 | flask | python | yes | 1 |
| R10-python-07 | flask | python | no | miss |
| R10-python-08 | flask | python | yes | 3 |
| R10-python-09 | requests | python | no | miss |
| R10-python-10 | requests | python | no | miss |
| R10-python-11 | requests | python | yes | 2 |
| R10-python-12 | requests | python | no | miss |
| R10-python-13 | requests | python | yes | 1 |
| R10-python-14 | requests | python | no | miss |
| R10-python-15 | requests | python | no | miss |
| R10-python-16 | requests | python | no | miss |
| R10-tsx-01 | excalidraw | tsx | no | miss |
| R10-tsx-02 | excalidraw | tsx | yes | 1 |
| R10-tsx-03 | excalidraw | tsx | no | miss |
| R10-tsx-04 | excalidraw | tsx | yes | 1 |
| R10-tsx-05 | zod | tsx | yes | 1 |
| R10-tsx-06 | zod | tsx | no | miss |
| R10-tsx-07 | zod | tsx | no | miss |
| R10-typescript-01 | chartjs | typescript | no | miss |
| R10-typescript-02 | chartjs | typescript | yes | 1 |
| R10-typescript-03 | chartjs | typescript | yes | 2 |
| R10-typescript-04 | excalidraw | typescript | no | miss |
| R10-typescript-05 | excalidraw | typescript | yes | 1 |
| R10-typescript-06 | excalidraw | typescript | yes | 1 |
| R10-typescript-07 | excalidraw | typescript | no | miss |
| R10-typescript-08 | zod | typescript | no | miss |
| R10-typescript-09 | zod | typescript | no | miss |
| R10-typescript-10 | zod | typescript | yes | 1 |
| R10-typescript-11 | zod | typescript | no | miss |
| R10-typescript-12 | zod | typescript | no | miss |

Totals:
- All questions: 20/40.
- By repo: chartjs 6/8, excalidraw 4/8, flask 6/8, requests 2/8, zod 2/8.
- By language: javascript 4/5, python 8/16, tsx 3/7, typescript 5/12.
- Information only: raw hit@5 (collapse off) is 21/40.

Flips: run 2 against run 1 gives 0, and the list is `[]`.

P5: the row N setup hits 20/40 (50%) on the r10 unseen questions, beside r9 held-out 20/32 (62.5%) and GitHub 23/33 (69.7%) on common ids (`REPORT-CK-RUN.md:31-33`). Label: baseline, no verdict; different questions, small sets.

VERIFICATION, re-run at return time (verbatim in `PROOF-R8-R10-BASE-GREEN.md`):
- V1: `test_score_r10.py` gave `13 passed`, exit 0.
- V2: `test_stack_d.py` 16, `test_run.py` 23, `test_collapse.py` 22 and `test_integration.py` 14 passed, each exit 0, the same counts as at lane start.
- V3 and V4: `verify_d3.py` gave `VERIFICATION 3+4 OK`, exit 0; all 31 checks were ok.
- Mailbox: `tuicr review list` printed `[]`, exit 0, so there are 0 review comments.

FALLBACK:APPROACH re-running parity and both runs at return time → a scratchpad checker that re-reads every saved D3 file and re-derives the totals and flips, because a fresh parity run takes 843 s and the brief says flips are never re-run.

Open questions stay at their RED defaults (blocking: no).
Not written: the global verification-ledger row, because that file is outside this brief's FILES OWNED list.

NEXT: The owner reads the r10 baseline, 20/40, and picks the next experiment to compare against it.
REPORT COMPLETE
