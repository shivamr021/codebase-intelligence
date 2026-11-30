# REPORT qf-p4-rs-base

## 1. Result
- Changed: `rescore.py:23` now accepts only bge-gate run 1, and `baselines-r9.json` was rebuilt from that file.
- Verified: `test_rescore.py` passes 12 of 12 with exit 0, and the shared suite is fully green at return time.
- Blocker: none; one mutation (the step check dropped) still survives, logged as Q1, DEFER:RSB-1.
- Next: the orchestrator audits P1-P6 using `PROOF-RS-BASE-GREEN.md` in this folder.

Proof side files (same folder): `PROOF-RS-BASE-RED.md` holds the lane-start table, the RED failing ids and the full mutation table. `PROOF-RS-BASE-GREEN.md` holds the diff, the before/after tables and the verbatim output. FALLBACK:APPROACH one report→report plus proof side files because `lane_report_cap_guard` caps the report at 8000 bytes.

## 2. RED
Test changes (only `test_rescore.py`):
- `:1-11` docstring: the source is the bge-gate run-1 file (ADR QAD21), never the jina-code M1 file.
- `:25-28` `M1` is replaced by `BGE = "20261120-152608-p4-r7-bge-gate"` and `JINA = "20261120-152608-p4-r7-m1-6d"`, plus `RUNS`; `REAL` points at BGE.
- `:61` `saved()` now defaults `where` to `f"{BGE}/run-1/6d.json"`. The scoring tests and the baselines tests move their fixture only, and their checks are unchanged.
- `:122-136` `..._other_than_bge_run_1` uses these params: another dated bge-gate, `BGE/run-2`, `BGE/run-1` saying run 2, and `JINA/run-1`. A control was added: the same lists under `BGE/run-1` must reproduce `dev=1 heldout=1 github=2`.
- `:139-146` `test_rescore_refuses_the_real_bge_run_2_file`, with a control: real BGE run 1 must reproduce.
- `:149-153` NEW `test_rescore_refuses_the_real_jina_code_m1_file`; `:156-160` `test_rescore_bge_reproduces_99_23_28`.

FALLBACK:APPROACH plain refusal checks→refusal plus accepted-file control because, without it, BGE-named refusal tests pass before the fix, and the brief says those must fail.

R4 order: each test was run alone after it was written, and each failed for the right reason. One exception: the `M1` constant is read at module load, so the `saved()` default and the refusal params changed in one edit.

Red run (brief Limits command): **`test_rescore.py` exit 1, `12 failed`**. All 12 ids are listed in `PROOF-RS-BASE-RED.md`. The real jina test failed on `REPRODUCED dev=98 heldout=23 github=28`, which is the bug. No test passed before the fix.

Shared suite after RED: all exit 0 except `test_integration.py`, which was exit 1 with `1 failed, 13 passed`. The failing test is `test_xbase_write_baselines_scores_collapsed_lists_prints_raw_and_hashes_the_file`. It imports `saved()` from `test_rescore.py` (`test_integration.py:175`), so it went green again at GREEN. Count change against the brief: at lane start `test_integration.py` was exit 0 with `14 passed`, not the expected `1 failed, 13 passed`.

RED end sha256 `test_rescore.py` = `0c9f201895be6547197a8c52d9e9499c719142fbaf40b5dcd78b54bd1b3765e3`.

## 3. Test Rigor Check
| test | mutation it catches |
|---|---|
| counts_ranked (fixture moved) | SOURCE_TAIL left at m1-6d |
| refuses [other dated bge-gate] | tail check dropped or folder part of the tail ignored |
| refuses [BGE/run-2 run 2] | every source refused (the control fails) |
| refuses [BGE/run-1 says run 2] | run check dropped |
| refuses [JINA/run-1 run 1] | tail check dropped or SOURCE_TAIL left at m1-6d |
| real_bge_run_2 | every source refused (the control fails) |
| real_jina_code_m1 | SOURCE_TAIL left at m1-6d |
| bge_reproduces_99_23_28 | SOURCE_TAIL left at m1-6d, or a wrong metric or set |
| two baselines tests (fixture moved) | SOURCE_TAIL left at m1-6d |

## 4. Mutation table (scratchpad copies only; full table in `PROOF-RS-BASE-RED.md`)
| mutation | tests that fail | observed |
|---|---|---|
| SOURCE_TAIL left at m1-6d | all 12 | exit 1, 12 failed |
| tail check dropped | refuses[other dated], refuses[JINA], real_jina | exit 1, 3 failed |
| run check dropped | refuses[BGE/run-1 says run 2] | exit 1, 1 failed |
| step check dropped | **none (survives)** | exit 0, 12 passed |

Q1 (blocking: no): should a `BGE/run-1` fixture with a `step` other than `6d` be added? The brief lists no such case. Default: no. DEFER:RSB-1.

## 5. Group counts
| group | before | after |
|---|---|---|
| source refusal | 4 | 6 |
| reproduce | 4 | 4 |
| baselines | 2 | 2 |

## 6. GREEN
D2: `diff` against the lane-start copy of `rescore.py` prints only `1c1`, `23c23` and `48c48`. `:23` is now `SOURCE_TAIL = ("20261120-152608-p4-r7-bge-gate", "run-1", "6d.json")`, and the `:1` and `:48` docstrings now say bge-gate run 1. The full before/after text is in the GREEN proof file.

| file | lane start | after RED | after GREEN and at return |
|---|---|---|---|
| test_rescore.py | exit 0, 10 passed | exit 1, 12 failed | exit 0, 12 passed |
| test_integration.py | exit 0, 14 passed | exit 1, 1 failed, 13 passed | exit 0, 14 passed |
| other 5 shared files | exit 0 (14/22/7/2/23 passed) | same | same |

VERIFICATION 3 at return: `REPRODUCED dev=99 heldout=23 github=28`, exit=0.
VERIFICATION 4 at return (m1-6d run-1 file): `BLOCKED source`, exit=1.

D3: `baselines-r9.json` was renamed to `baselines-r9.m1-jinacode.json` and kept, with sha256 `731b4a46af975e3383aff96ffc921519c28a2ae1e1d924515573a8adfa5904e4`. `--write-baselines --source <bge-gate run-1 6d.json>` exited 0 and printed:
```
BASELINE dev=80 heldout=22 github=23 (collapse_top on)
RAW dev=81 heldout=21 github=24
REMOVALS dev missed=4/20 set missed=21/120
REMOVALS heldout missed=7/8 set missed=17/40
REMOVALS github missed=3/7 set missed=12/40
sha256 2b5d6746edd6360471b1704fd3e84b0269e422bfbcf2c7146c80736e36838d29 /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/baselines-r9.json
```
The BASELINE line matches the expected `dev=80 heldout=22 github=23`.

sha256 at return:
- `test_rescore.py` `0c9f201895be6547197a8c52d9e9499c719142fbaf40b5dcd78b54bd1b3765e3`, equal to the RED end value (P2).
- `rescore.py` `bcc7ae19a907d177c2c034aa64adb28762d69ab66b154443944b2cebed4b9a6d`.
- `baselines-r9.json` `2b5d6746edd6360471b1704fd3e84b0269e422bfbcf2c7146c80736e36838d29`.

DONE-CHECK:
- P1: met; RED exit 1 with the ids listed, before any `rescore.py` edit.
- P2: met; GREEN exit 0 with 12 passed, and the sha256 is equal to the RED end value.
- P3: met; the diff is `1c1`, `23c23`, `48c48`.
- P4: met; VERIFICATION 3 and 4 hold.
- P5: met; D3 is done and the old file is kept.
- P6: met; every command was re-run at return with the exits listed above.

Review mailbox: `tuicr review list` printed `[]`, rc=0, so there are 0 review comments. Nothing was committed, and `run.py` was never touched.

NEXT: the orchestrator audits P1-P6 and runs the fresh verifier lane on the diff.
REPORT COMPLETE
