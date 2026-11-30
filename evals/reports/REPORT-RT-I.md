# REPORT RT-I: red tests for P3, the whole-line index and gate (seam S-IDX)

Files changed: 1 test file, this report and its proof file `PROOF-RT-I.md`. Tests run: 12 red cases (6 tests); `coverage_test.py` 15 passed. Findings: 0 blocker, 0 regression, 2 notes (section 3).

## 1. Result

- Changed: `swap-rerun/fixplan/test_index.py` (200 lines) holds red tests for rows 22-26 and 57; no product code.
- Verified: the test file exits 1 with `12 failed`, and `coverage_test.py` exits 0 with `15 passed`.
- Blocker: none; every row fails now because `index.py` is not built yet.
- Next: the owner reviews these red tests at CK-RED, then a fix lane builds `swap-rerun/fixplan/index.py`.

## 2. Tests

Command: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_index.py` → exit 1, `12 failed in 0.15s`, 0 collection errors.

| row | test (`test_index.py`) | group | tag | cases | failure line now |
|---|---|---|---|---|---|
| 22 | `test_lines_export_class_and_indented_def_starts_are_whole_lines` :97 | middle | new | export-class, export-default-class, indented-def | `S-IDX not built: .../fixplan/index.py has no build_row_n` |
| 23 | `test_lines_decorator_start_is_a_whole_line` :128 | edge | new | function-under-if, function-under-except, class-under-if | same |
| 24 | `test_lines_form_feed_stays_inside_a_line_and_lone_cr_ends_one` :142 | edge | existing (read rule) | 1 | same |
| 25 | `test_lines_unit_over_512_tokens_is_windowed_and_every_line_is_read` :157 | edge | new | 260-262, 380-382 | same |
| 26 | `test_gate_flags_app_mid_line_text_as_line_mismatch_with_free_line_pieces_off` :170 | bad | new | 1 | `... has no gate_n` |
| 57 | `test_lines_row_n_keeps_head_method_whole_class_pieces` :194 | middle | existing, declared guard | python-class, ts-export-class | `... has no build_row_n` |

Every test uses seam S-IDX. A stand-in for today's code shows rows 22-25 failing for their named reasons (`PROOF-RT-I.md` section A).

Order written, each run alone and seen red first: 22 → 23 → 24 → 25 → 26 → 57. A later size trim, with no assertion change, took the file from 221 to 200 lines; the re-run still showed `12 failed`.

Existing break proofs:
- existing: `\x0c` and lone `\r` stay. I broke `coverage.py:42` to `fh.read().splitlines()`, and the pinned `coverage_test.py` test went red (exit 1). I restored it at once, and its sha256 matches the value before (`PROOF-RT-I.md` section C).
- existing: row-h piece structure (row 57) is a declared guard until `index.py` exists. FALLBACK:APPROACH in-place break of coverage.py:271→in-memory patched copy (`MUT=no-part3`) because a test already red on a missing module cannot show the break. Both cases went red.

## 3. Test Rigor Check

The full table (break, literal, why a fake fails) is in `PROOF-RT-I.md` section B.
- Note 1: row 26 is `new` because `gate_n` is missing, but `coverage.gate` (`coverage.py:316`) already has its logic.
- Note 2: row 57 is green on today's row h by design, because it is a guard.

Mutation table. Stand-in `index.py` variants were run against a copy of `test_index.py`:

| MUT | wrong change | result | went red |
|---|---|---|---|
| fixed | plausible fix: whole-line texts, no header | exit 0, `12 passed` | none (the tests can go green) |
| unfixed | row h as today | exit 1, `9 failed, 3 passed` | 22 ×3, 23 ×3, 24, 25 ×2 |
| empty | `build_row_n` returns `[]` | exit 1, `11 failed, 1 passed` | all but 26 (no `build_row_n` call) |
| clean-gate | `gate_n` returns a constant clean report | exit 1, `1 failed` | 26 |
| span-is-held | a spanned line counts as held | exit 1, `1 failed` | 26 |
| splitlines | lines from `read().splitlines()` | exit 1, `1 failed` | 24 |
| keep-cr | read with `newline=""` | exit 1, `1 failed` | 24 |
| keep-header | header kept on window 2+ | exit 1, `2 failed` | 25 ×2 |
| no-part3 | `coverage.py:271` dropped | exit 1, `2 failed` | 57 ×2 |
| ts-no-whole-class | whole-class dropped for `.ts` | exit 1, `1 failed` | 57 ts-export-class |

0 mutations were left uncaught.

## 4. Group counts

| group | brief count and reason | this lane |
|---|---|---|
| middle | 2, the two causes of the sweeps | row 22 covers both; row 57 is a separate owner row (PF:338) |
| edge | 3, shapes the coverage lane found risky | rows 23, 24, 25 |
| bad | 3, a gate that passes while wrong | row 26; rows 27 and 28 were cut to RT-X by the owner |

## 5. Scratch proofs, durations, proposals, open questions

- Row 25 cause: row h gives `gap18` 8 (260 lines) and 14 (380 lines). `shared/retrieval.py:428-429` adds the name header after `shared/retrieval.py:426` has sized the window to 512 tokens.
- Durations: the slowest call is `0.02s`; the file takes 0.15s red and 1.30s on the fixed stand-in; no test sleeps.
- FALLBACK:APPROACH hypothesis→literal table because `.venv-app` has `No module named 'hypothesis'`.
- FALLBACK:TOOL codebase-memory→Read/rg for `swap-rerun/` and `shared/` (pre-declared in the brief).
- FALLBACK:SOURCE report-only→report + `PROOF-RT-I.md` because `lane_report_cap_guard` caps this report at 8000 bytes.
- PATTERN-REF deviation: the fixture returns a `_Missing` stand-in while `index.py` is absent (as `test_library.py:20-35` does), so tests fail rather than error.
- Q1: does `gate_n` return `coverage.gate`'s keys (`lost_lines`, `gap18`)? Default: yes. blocking: no.
- Q2: are row N pieces dicts like row h chunks (`file`, `name`, `kind`, `start_line`, `end_line`, `text`)? Default: yes. blocking: no.
- Proposals for the owner: none.

Predicates at return time:
- P1: the command above → exit 1, `12 failed in 0.15s`. Holds.
- P2: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/coverage/coverage_test.py` → exit 0, `15 passed in 0.41s`. Holds.
- P3: this lane changed only `swap-rerun/fixplan/test_index.py` (`wc -l` 200) plus this report and its proof file. `coverage.py` (`0690d64d…e119`) and `coverage_test.py` (`a920fe37…88bb`) have the same sha256 as at the start. Holds.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` returned `[]` (exit 0), so there are 0 review comments.

NEXT: the owner reviews these red tests at CK-RED, then the brief's reviewer answers MATCH or GAP.
REPORT COMPLETE
