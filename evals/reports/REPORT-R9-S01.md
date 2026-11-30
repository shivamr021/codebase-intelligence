# REPORT R9-S01 GREEN

## Result
- changed: `swap-rerun/r9/s012.py` (sha256 `c1141de1…dbf8`) and run folder `shared/data/runs/20261126-010311-p4-r9-s012/`.
- verified: `test_s012.py` 4 passed, exit 0; parity 44/44 and 100/100; stage 1 flips 0.
- result: stage 1 gives 0 fixes and 0 losses, so `screen: not-carried`; the decision stays the owner's.
- next: owner reads the screen; group 2 (Voyage) comes next, per DEFER:p4-r9-haiku-after-voyage.

FALLBACK:APPROACH full per-question table and verbatim VERIFICATION in this report → side file `reports/PROOF-R9-S01.md` because `lane_report_cap_guard` caps this report at 8000 bytes. Nothing was dropped.

## Measured numbers (short list = OQ0 (b), 44 questions: 20 misses, 24 near-miss hits)
- Base H run 1: hit5 24/44 (miss 0/20, near 24/24).
- Stage 1, run 1 and run 2: `RESULT stage1-1 hit5 24/44 group {"miss": [0, 20], "near": [24, 24]}` (run 2 prints the same).
- The per-question table (`id | group | base hit5 | base rank | stage hit5 | stage rank | change`) is `PROOF-R9-S01.md` §1: 44 rows, every row `same`, and 0 rank moves among the 24.
- Fixes 0, losses 0, near-miss hits lost 0.
- Flips: `FLIPS stage1 run-1 vs run-2 0 []`.

## Screen (verbatim, `screen-1.log`)
- `SCREEN stage 1: fixes 0 [] losses 0 [] near-miss hits lost 0 [] flips 0`
- `CLAUSE fixes > losses (0 > 0): fails`
- `CLAUSE near-miss hits lost <= 1 (0 of 24): holds`
- `screen: not-carried`
- `decision: owner`
- `EXPECTATION stage 1 changes no short-list hit5 (OQ1 reach 0), so stage 1 is expected not-carried (0 fixes); a label, it changes nothing`

The measured outcome matches the expectation written before the run. A screen only says "carry forward"; only stage 5 can decide on a setup (`RULING-R9-PLAN.md:12`). The decision stays the owner's.

Information only (it decides nothing):
- `STAGE1-INFO short-list questions with an overlap 22 near-tied 11 swapped 5` equals the OQ1 reach counts for short list (b) (`LANE-R9-S01.md:31`).
- The 5 swaps (`R4-python-10`, `R4-python-14`, `R5-javascript-04`, `R5-javascript-06`, `R5-tsx-03`) changed no hit5 and no rank.
- `ALL-DEV stage1 hit5-changes 0 rank-moves 1` (all 100 dev ids).

## Gate lines (verbatim; full set in `PROOF-R9-S01.md` §3)
- `FREEZE questions 44 pool-ids 1666 unique-texts 1664 chars-by-id 1695660 chars-by-text 1695542 pairs 2200`
- `PIECE-IDS repeated 39 span-equal 39 in-pools 2`
- `READ-END equal-to-end 1666/1666`
- `RUN-2 ranked equal 100/100 first_hit_rank equal 100/100`
- `PARITY shortlist 44/44 all-dev 100/100`
- `PARITY rule-off shortlist 44/44 all-dev 100/100`
- `PARITY parity_ok True parity.json sha256 711925b78b78568fe3869f501680c209c3986e1481a727ecfeb58212e9179cc0`
- 5 `PIN … ok` lines (score_r10, collapse, engine, rerank, header_h), plus 5 H files and the gold `ok` against their ORACLE sha256.

## VERIFICATION summary (verbatim proof in `PROOF-R9-S01.md` §2-4)
1. Tests at GREEN start and after the last step, all rc 0: `test_s012.py` `4 passed`; `test_s2_haiku_deferred.py` `6 skipped`; `test_score_r10.py` `13 passed`; `test_header_h.py` `9 passed`; `test_collapse.py` `22 passed`.
2. Sealed `test_s012.py` sha256 `c1045059b3a2804620695684bb73879e699e0aefaa90ff13f6503e41ef1475d5` at start and end. `S012 sha256 c1141de1…dbf8` and the brief pin line are in all 6 step logs.
3. The 7 JSON files were re-hashed at return time and equal their printed sha256 (table in `PROOF-R9-S01.md` §4).
4. Step exits: freeze 0, parity 0, stage1-1 0, stage1-2 0, screen-1 0, report 0.

## Predicates
- P1: held at RED (`REPORT-R9-S01-RED.md`).
- P2: holds; 4 passed, exit 0; sealed sha256 equal at GREEN start and end.
- P3: holds; the FREEZE counts equal the OQ0 (b) literals, and PARITY gives 44/44 and 100/100.
- P4: holds; stage 1 ran twice with 0 flips.
- P5: holds; `rg -ic "claude|jina|voyage|socket|network|scorer|onnx"` over the 6 step logs found no hits; each log shows `CALLS refused 0 []`.
- P6: holds; numbers, clauses, the screen line, the expectation and `decision: owner` are above.
- P7: holds; tests, re-hashes and the log scan were re-run after the last step.

## Notes
- The file in place is byte-equal to the scratchpad draft (re-hashed after the copy). Its docstring line `s012.py:9` still says "DRAFT … sealed" and is out of date. Fixing it changes the sha256 recorded in the run logs, so it waits for a go: DEFER:p4-r9-s012-docstring.
- The seal block is recorded in `REPORT-R9-S01-BLOCKED.md`; the owner thawed the file (`script_seal thaw` rc 0).
- One r9 run folder exists, `20261126-010311-p4-r9-s012`, with brief sha256 `b6ccb4fa…0552`. H, N and r10-base were not written.
- No verifier lane ran, because the brief allows no subagent spawns. The orchestrator owns the fresh review and the ledger row.
- Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]`, exit 0; 0 review comments.

NEXT: owner reads the stage 1 screen (`not-carried`), then dispatches the group 2 (Voyage) brief.
REPORT COMPLETE
