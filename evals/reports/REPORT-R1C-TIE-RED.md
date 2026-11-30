# REPORT-R1C-TIE-RED (lane qf-p4-r1c-tie) — RED

## Result
- changed: new `swap-rerun/r1/test_r1c_tie.py` holds 11 test ids, run against a stub `r1c_tie.py`.
- verified: all 11 failed on their own assertion; the five other suites exit 0 and are unchanged.
- blocker: none.
- next: GREEN (`r1c_tie.py`), then steps 0-6, with no stop for review (owner pattern 2026-11-26).

## RED section
- Commands, verbatim output, and each failing id with its own failure reason: `PROOF-R1C-TIE-RED.md`.
- `r1/test_r1c_tie.py`: `11 failed in 0.11s`, EXIT 1. Each test was written alone, run alone, and failed on its assertion.
- Other suites, EXIT 0 each: test_rerank_r1 21, test_open_unseen 9, test_voyage_v1 24, e2e 2, fast 26 passed.
- Test sha256 `a253e158f9dcbe624b8eed9669516f7efc52ad5050c0da62664f37b45177248a`; RED stub `aa230d1f272db0847c85c31515275d25fa8addef81d68a2c9b49b4773e5c7223`.
- One fix during RED: test 3 first hit a `RecursionError` in the stub's gate; the stub was fixed, and test 3 then failed on its assertion.

## Test Rigor Check
Hand pieces carry real repo, file and lines, so the real `collapse_top` runs inside the real `top5_check`. Rows come from `rerank_row`, so `scores` follow `fused`.

| # | break it catches | expected literal | why a fake cannot pass |
|---|---|---|---|
| 1 | c1-m skipped; V.repeat_pass pass; wrong depth or drift | top5_check `api-noise dev 1 questions` (`P/B gap 0.3001`); wrapper `same-hits`, 0.003, `("D-1", 7, P/Q 0.0001)`, 3 lines | top5_check must stop the same data first; depth 7 holds only for the correct walk. |
| 2 | c1-m on c1 passes; result differs from top5_check | 4 keys equal top5_check; `exact-order`/0, `same-set`/0.002/1 swap; no cascade; rule in file | N1's near tie would be listed and N2's 0.2 dropped-piece swap blocked. |
| 3 | 3-verdict gate; rule unchecked; skipped files copied; not restored | `replay heldout - no readable ...` for r1c and r1b copy; `read-once r1c: ... does not say rule: c1-m LANE-R1C-TIE.md` | Opens on the real merge_aware_repeat file and refuses V.repeat_pass's file. |
| 10 | scores indexed by ranked position | near: 1 cascade; far: `P/Q gap 0.2`, `G/Q gap 0.15` stop | By position the near gaps read 0.05 and the far 0.002/0.001: both flip. |
| 4 | `<=`; drift parsed from the message | `D-1 c1-m P/Q gap 0.00195408 drift 0.00195408` | gap == drift in binary; the printed drift is above the true one. |
| 5 | depth 50, 5, one too deep, run 1 only | below `[(7, [P/Q])]`; above `D/X2 0.2; X1/X2 0.18` | X1/X2 at 7, 8, or across run 2's deeper d = 8 (run 1 alone: 6). |
| 6 | c2 skipped for cascades | `D-1 hit5 D/E gap 0.05 drift 0.003`; hit5 True→False | c1-m holds here; only c2 stops it. |
| 11 | catch-all `except Blocked` | `api-noise dev D-1: fused and scores are not aligned lists`, spy `[]` | The spy records any c1-m or recompute call. |
| 7 | real change passed; drift over raw `ranked` | `P/Q 0.2; X1/Q 0.19; X1/G 0.24` | Dropped X1 moves 0.25: a raw drift hides all gaps. |
| 8 | r1b paid, r1a touched, changed copy judged | 7 × `BLOCKED r1c_tie.py pays for r1c only`; `BLOCKED r1b copy differs from 20261126-200756-p4-r1`; 0 sends | The send double records; trees compare sizes and mtime_ns. |
| 9 | old, misnamed or used folder; write first | 4 × `BLOCKED r1c_tie.py needs its own new folder`; control `(0, [])` | A refuse-all guard fails the LANE_LOG control. |

## Mutation table (hand-predicted here; each is run on GREEN and recorded in `REPORT-R1C-TIE.md`)
| mutation | test that fails | observed |
|---|---|---|
| c1-m skipped (V1 rule only) | 1, 5, 10 | GREEN report |
| c1-m on every question (hides real swaps) | 2 | GREEN report |
| `<=` instead of `<` | 4 | GREEN report |
| walk depth ignored (full 50) | 5 | GREEN report |
| walk depth too short (5) | 5 | GREEN report |
| walk depth 1-based (one too deep) | 5 | GREEN report |
| drift over raw `ranked` | 7 | GREEN report |
| c2 skipped for cascades | 6 | GREEN report |
| scores by ranked position | 10, 1 | GREEN report |
| pass path via V.repeat_pass | 1, 2, 3 | GREEN report |
| catch-all Blocked | 11 | GREEN report |
| d from run 1 only | 5 | GREEN report |
| drift parsed from message | 4 | GREEN report |
| r1b paid step allowed | 8 | GREEN report |
| r1b copy mismatch allowed | 8 | GREEN report |
| old folder allowed | 9 | GREEN report |

## Group counts
- Middle 3 (1, 2, 3): the cascade the rule exists for, and the paths it must not change.
- Edges 4 (10, 4, 5, 6): the score lookup, the strict gap, the walk depth, the hit5 guard.
- Bad 4 (11, 7, 8, 9): broken data, real noise, wrong arm or paid r1b, wrong folder.

## Additions
- FALLBACK:APPROACH step 6's copy runs as a wrapper-only step `copy-r1b --run R`, because the brief names no copy mechanism.

RED READY
REPORT COMPLETE
