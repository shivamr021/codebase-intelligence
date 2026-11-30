# REPORT RT-Q: red tests for question repair (P1), seam S-Q

Files changed: 1 test file (`swap-rerun/fixplan/test_questions.py`, 194 lines), this report, and its side file `PROOF-RT-Q.md` (moved there by the report-cap hook). Product code: 0 lines.
Tests run: 6 test functions, 14 cases; 14 failed, 0 passed, 0 errors (pytest exit 1).
Findings by severity: BLOCKER 1 (the 200-line test cap stopped the lane with 10 of 18 rows unwritten); open questions 4 (1 blocking).

## 1. Result

- BLOCKER: 8 of 18 rows have red tests; rows 3-8, 14, 47, 54 and 59 are unwritten.
- Why: the brief's "Test diff over 200 lines: stop" cap hit at 194 lines (`LANE-RT-Q.md:129`).
- Verified: the brief command exits 1 with "14 failed", every failure is a missing `questions.py`.
- Next: owner picks slice 2 (second test file or higher cap); sketches in `PROOF-RT-Q.md` (`DEFER:rt-q-slice2`).

## 2. Tests

Seam for every case: S-Q (the `questions.py` CLI run by path). Every case is `new`: `swap-rerun/fixplan/questions.py` does not exist, so 0 `existing` cases and 0 break-the-code proofs are needed.

Command (all rows; each test also ran alone via `-k`): `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_questions.py` → exit 1, `14 failed in 0.34s`.

| row | test (`test_questions.py`) | group | new | node id suffix | failure line |
|---|---|---|---|---|---|
| 1 | `test_questions_keep_copies_record_byte_for_byte` (:135) | middle | new | none | `:131` `AssertionError: …python: can't open file '…/swap-rerun/fixplan/questions.py': [Errno 2] No such file or directory` / `assert (2 == 0)` |
| 2 | `test_questions_repoint_rederives_unit_position_rivals` (:149) | middle | new | `[R5-tsx-07-want0]`, `[R6-tsx-03-want1]` | `:131`, same as row 1 |
| 9 | `test_questions_old_file_off_its_pin_stops_build` (:165) | bad | new | `[queries-r5.json-file]`, `[queries-r7-github.json-pin]` | `:161` `assert (False)`: no refusal names the off-pin file |
| 10 | `test_questions_removal_with_one_read_or_unsettled_tie_refused` (:184) | bad | new | `[None-unread=1]`, `[second1-ties=1]` | `:161` `assert (None)`: no `unread=1` / `ties=1` |
| 11 | `test_questions_blank_past_end_or_over_30_line_span_refused` (:175) | bad | new | `[401-403]`, `[1395-1405]`, `[400-430]` | `:161` `assert (False)`: no refusal names `R5-tsx-07` |
| 13 | `test_questions_question_needing_second_read_without_one_refused` (:192) | bad | new | `[row13-repoint]`, `[row13-new]` | `:161` `assert (None)`: no `unread=1` |
| 45 | same function (:192) | bad | new | `[row45-vague-keep]` | `:161` `assert (None)` |
| 46 | same function (:192) | bad | new | `[row46-rival-keep]` | `:161` `assert (None)` |
| 3-8, 14, 47, 54, 59 | not written (line cap) | — | — | — | — |

Each `:161` failure prints `('--dry-run', "…can't open file '…/questions.py'…")`.

Order written and run alone (rule R4):
1. Row 1.
2. Row 2.
3. The refusal helper and row 9.
4. Row 11. Its past-end case was narrowed from `430-1405` to `1395-1405`, so it is no longer also over 30 lines, then rerun.
5. Row 10. Its tie read was made realistic, then rerun.
6. Rows 13, 45 and 46.

The fixture was compacted once after row 1 (192 → 145 lines), and row 1 was rerun.

## 3. Test Rigor Check

Per-test break, literal and anti-fake reason, plus the mutation table: `PROOF-RT-Q.md` sections 3 and "Mutation table". Summary: every case uses real files in temp git repos and hand-worked literals. Every refusal checks both modes and the sha256 of every temp file. A hardcoded, always-empty or refuse-everything build fails at least one case. Behaviors not yet protected are the ones in the 10 unwritten rows.

## 4. Group counts beside the brief's reasons

| group | brief rows (reason) | written | differs because |
|---|---|---|---|
| middle | 1, 2, 3, 47 (three verdicts write a gold; freeze output) | 1, 2 (3 cases) | 200-line cap |
| edge | 4-8, 54 (shapes the audit and review found) | 0 | 200-line cap |
| bad | 9, 10, 11, 13, 14, 45, 46, 59 (silent edits, unproven removals, cheap hits) | 9, 10, 11, 13, 45, 46 (11 cases) | 200-line cap; 14 and 59 unwritten |

Slice order reason: the refusal rows carry the "checks before writes" guard (`LANE-RT-Q.md:121`), the highest-risk silent-edit path, so they went first.

## 5. Scratch proofs, durations, proposals, open questions

- Scratch proofs, owner proposals (the CLI flags, repairs, reads and output shapes these tests fix) and slice 2 sketches are in `PROOF-RT-Q.md`.
- Durations (`--durations=10`): each case 0.02s call; total 0.34s. Sleeps: 0 (`rg sleep` exit 1).
- `FALLBACK:APPROACH hypothesis→literal table because .venv-app has no hypothesis (ModuleNotFoundError)`.
- `FALLBACK:APPROACH importlib-load→subprocess-by-path because seam S-Q is the CLI`. Loading a missing module in a fixture turns every red into an error.
- `FALLBACK:TOOL codebase-memory→Read/rg` for `swap-rerun/` and the split docs (pre-declared). `span_hit` and its helpers were read through the graph.
- PATTERN-REF deviations: one combined import line and lambdas for `rp`, `new` and `sha`, to fit the line cap.
- `DEFER:rt-q-slice2`: no beads row, because `bd info` says "no beads database found" and `bd init` would write into the lab.

Open questions:
- Q-A: real alternates live in `replay-scratch/alternates.json` (`PF-A-build.L1-131.md:13`), not in the old records. Default: Q2 copies them into the records (`REVIEW-RT-Q-r2.md:113`). blocking: no.
- Q-B: are the extra test-path flags (`--old-dir`, `--pins`, `--data`, `--labels`) part of seam S-Q? Default: yes, with real-path defaults. blocking: no.
- Q-C: how should rows 3-8, 14, 47, 54 and 59 fit under the 200-line cap? Default: a second owned file `test_questions_freeze.py` that loads this fixture by path. blocking: yes.
- Q-D: on a read gap, `--dry-run` may exit 0 with `unread=1` (`LANE-F-Q1.md:29`); the tests assert only the count there. blocking: no.

Predicates at return time:
- P1 holds: the brief command exits 1, with output `14 failed in 0.34s` and 0 collection errors.
- P2 holds: the VERIFICATION 1 command was rerun and exits 1. Items 2 and 3 are covered by section 2's order and the proof file's mutation table.
- P3 holds for this lane. `find -newer` on this lane's marker lists only `swap-rerun/fixplan/test_questions.py` (194 lines) from this lane. The rest are siblings' `test_rescore.py`, `test_collapse.py`, `test_index.py`, `test_library.py`, `test_run.py` and two `.lane-done-check.*`. The lane's own `.lane-done-check.2f5e7e96-…` marker comes from the brief's second action.
- STOP WHEN is not met: 10 rows have no red test.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]` (exit 0), so there are 0 sessions and 0 review comments.

NEXT: Owner answers Q-C, so slice 2 can write rows 3-8, 14, 47, 54 and 59 from the `PROOF-RT-Q.md` sketches.
REPORT COMPLETE
