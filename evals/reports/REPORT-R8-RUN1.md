# REPORT qf-p4-r8-run1 (Stack D′)

STATUS: GREEN done. Verbatim lines: `reports/PROOF-R8-RUN1-RED.md` and `reports/PROOF-R8-RUN1-GREEN.md`.

## 1. Result
- Changed: `swap-rerun/r8/stack_d.py` now runs Stack D′, and run folder `20261124-232156-p4-r8-run1-stackd` holds both runs.
- Verified: 16 tests pass, all port checks hold 175/175, and run 2 gives 0 flips.
- Blocker: none; dev is 83/100 (4 fixes, 1 loss, p=0.375), which misses the 6b bar.
- Next: the owner reads the dev, held-out and GitHub lines in section 6 and rules on Stack D′.

## 2. RED section
Command: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/r8 personal/ai-feature-lab/p4-chunking/swap-rerun/r8/test_stack_d.py`
- First round: `exit=1`, `8 failed`, test sha `b400ded9…`. This is superseded.
- This round: `exit=1`, `16 failed in 0.10s`, 16 `AssertionError` lines, and 0 lines with ImportError, NameError, AttributeError, TypeError, KeyError, ValueError, IndexError or `DID NOT RAISE`.
- Failing ids are all 16 tests: `test_stack_d.py:24,40,48,60,68,81,100,124,135,168,181,190,208,219,229,248`.

Order (R4): I ran each new or changed case alone against the stub and saw it fail on its own assertion before moving on.

sha256 at RED end. GREEN must keep the test value.
- `test_stack_d.py` `0de302a09b6e28f047459dce87978084690b071d6e48ff8105c6b0687f497ad8`
- `stack_d.py` (stub) `482c65ce59c204e377b85ae1187acf07e63aeb6a1d7e7ea1dc52b939cd6c8f28`

Shared suite at lane start, each file run alone: `test_run.py` 23 passed, `test_collapse.py` 22 passed, and `test_integration.py` 14 passed, all with exit 0. The `test_integration.py` count changed from the expected `1 failed, 13 passed`. No test fails, so there is no failing id, and I changed no other file.

Review mailbox: `tuicr review list --repo …/p4-chunking` printed `[]` (exit 0), so there are 0 review comments.

## 3. Test Rigor Check (the one mutation each test catches)
| test (line) | mutation it catches |
|---|---|
| 1 prefix `:24` | The prefix is missing, or it is also put on pieces. |
| 2 sibling order `:40` | Siblings follow unit-rank order (the round 7 order). |
| 3 split `:48` | Case is dropped, camelCase is not split, or the question is split. |
| 4 no double add `:60` | The pool-membership check is gone. |
| 5 11th unit `:68` | The seed comes from the top 11, or from the fused order (F2). |
| 6 tie `:81` | The tie-break is `(-score, -index)`. |
| 7 refuse `:100` | `abspath` is used instead of `realpath`. |
| 8 re-score `:124` | Collapse is off, or `-r9` questions are counted. |
| f4 fixture `:135` | The answer is hardcoded to 80/20/23. |
| f1 64-item tie `:168` | Default `np.argsort(-scores)` is used. |
| f3 repo `:181` | The unit key leaves out the repo. |
| f5 unknown text `:190` | An unsaved piece text is embedded through `query_fn`. |
| f6 pieces not units `:208` | The seed takes the first 10 distinct units. |
| f7 no cap `:219` | The pool is cut back to 50. |
| f8 early refusal `:229` | `fastembed` is imported before the source check, or there is no freeze check. |
| f9 wiring `:248` | The pipeline drops the prefix, seeds from the fused order, or reranks plain text. |

## 4. Mutation table
FALLBACK:APPROACH mutate `r8/stack_d.py` → mutate a scratch reference copy of the tested functions because `r8/stack_d.py` stays a stub until GREEN (P1).

| mutation | test that fails | observed |
|---|---|---|
| prefix also put on pieces | 1 | rc=1, 1 failed (KeyError) |
| siblings seeded from top 11 | 5, f6, f9 | rc=1, 3 failed |
| sibling added twice | 2, 4, 5, f3, f6, f7, f9 | rc=1, 7 failed |
| split drops case | 3, f9 | rc=1, 2 failed |
| unstable sort | 6, f1, f9 | rc=1, 3 failed |

All 27 mutants failed at least one test. The full rows are in the PROOF file.

## 5. Group counts
- Middle: 3 (tests 1-3), plus 1 extra (f9).
- Edges: 3 (tests 4-6), plus 4 extra (f1, f3, f6, f7).
- Bad: 2 (tests 7-8), plus 3 extra (f4, f5, f8).

## RED fix round
- Result:
  - Changed: 8 new or changed tests close review B1-B3 and M1-M4 and orchestrator gaps F6-F7.
  - Verified: the RED run gives exit 1, 16 failed, all `AssertionError`, and 27/27 mutants caught.
  - Blocker: none.
  - Next: the owner reviews the red tests, then a `GREEN` prompt starts.

- The fix-to-test table for F1-F9 is in `PROOF-R8-RUN1-RED.md`. Every F-mutant passed the first-round tests (rc=0), so each gap was real.

Owner rulings, 2026-11-24:
- Q1: siblings stay in global index order.
- Q4: the piece list is rebuilt from the `units-n` files and checked against `freeze/texts.json`.
- BRIEF-CORRECTED :28 per owner 2026-11-24: the saved `jina-cache.jsonl` keys whole lists, not pairs (`engine.py:196-203`). It stays read-only, and per-pair scores are rebuilt from the saved list keys.
- FALLBACK:APPROACH CLI +--run1 because run 2 needs a fresh cache and flip count.

## 6. GREEN
Run folder: `shared/data/runs/20261124-232156-p4-r8-run1-stackd/` (run 2 in `run-2/`). All 4 `run.sh` runs exited 0.

Port checks (each run, re-run at return time): fused 175/175, ranked 175/175, query cos 1.0 ×3, re-score 80/20/23. Planned new pairs (run 1): dev 423 plain plus 9434 pool; held-out and GitHub 287 plus 7614.

Rows (questions shared with the baselines; only `+split` is the result):
| set | saved | +prefix | +siblings | +split | fixed-index | baselines-r9 |
|---|---|---|---|---|---|---|
| dev /100 | 80 | 79 | 79 | **83** | 80 | 80 |
| held-out /32 | 20 | 20 | 21 | **22** | 20 | 22 |
| GitHub /33 | 23 | 23 | 23 | **23** | 23 | 23 |

- Dev (written before held-out ran): 4 fixes `R4-javascript-17 R4-tsx-07 R4-typescript-06 R5-tsx-07`, 1 loss `R5-typescript-08`, p=0.375, fixes in javascript 1, tsx 2, typescript 1.
- Held-out: 2 fixes `R6-typescript-06 R6-typescript-07`, 0 losses, p=0.5, typescript 2.
- GitHub: 1 fix `R7-javascript-03`, 1 loss `R7-tsx-06`, p=1, javascript 1.
- Flips, run 2 vs run 1: 0 dev and 0 held-out or GitHub, max score diff 0.
- Verdict per fullscan 6b proposal, not yet owner-approved: keep the fixed-index run. Dev p=0.375 misses the bar of 8 fixes for 1 loss, and the 1 loss rules out "promising".

Expectation: the brief expected at most 3 dev fixes, and Stack D′ got 4, one more than expected, but its 1 loss leaves a net gain of 3.

VERIFICATION at return time (verbatim in the GREEN PROOF file): V1 `exit=0` `16 passed`; V2 23, 22 and 14 passed, each `exit=0`; V3 `VERIFICATION 3 OK` `exit=0`; V4 4 files `sha-ok=True` `exit=0`; mailbox `[]` `exit=0`, 0 review comments.
The `test_integration.py` count is still 14 passed, not the brief's `1 failed, 13 passed`.
FALLBACK:APPROACH re-run of V3 and V4 by scratch checkers because `run.sh` runs only `fixplan/` scripts and a full re-run takes about 70 minutes (details in the GREEN PROOF file).
sha256: `test_stack_d.py` `0de302a09b6e28f047459dce87978084690b071d6e48ff8105c6b0687f497ad8` (unchanged), `stack_d.py` `d1bfc4c726d8c8592d3f3e0fa826f976e2a5f663bb1bfca0088213e0dc28ef3b`.

NEXT: Owner rules on Stack D′ from the section 6 numbers.
REPORT COMPLETE
