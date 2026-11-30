# REPORT RT-Q-S2b: red tests for question repair (P1), slice 2, seam S-Q

Files changed: 1 test file (`swap-rerun/fixplan/test_freeze_r9.py`, 172 lines) and this report (it replaced the launcher placeholder). Product code: 0 lines.
Tests run: 10 test functions, 22 cases; 22 failed, 0 passed, 0 errors (pytest exit 1).
Findings by severity: BLOCKER 0; open questions 4 new (0 blocking), Q-E to Q-I kept on their defaults.

## 1. Result

- Changed: `test_freeze_r9.py` adds red tests for rows 3-8, 14, 47, 54 and 59, one function per row.
- Verified: the brief command exits 1 with `22 failed in 0.52s` and 0 collection errors.
- Blocker: none; every case fails because `swap-rerun/fixplan/questions.py` does not exist yet.
- Next: the owner reviews these reds at CK-RED, then F-Q1 builds `questions.py`.

## 2. Tests

Seam: S-Q for every case (CLI run by path through slice 1's `World`, loaded by importlib from `test_questions.py`). All cases are `new` (`questions.py` is absent), so 0 `existing` cases and 0 break-the-code proofs. Rows 4-6 also stay red until F-T builds `fixplan/library.py`.

Command: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_freeze_r9.py` → exit 1, `22 failed in 0.52s`.

| row | test (`test_freeze_r9.py`) | group | cases | first failing line |
|---|---|---|---|---|
| 3 | `test_questions_replace_adds_r9_id_and_lists_old_id_removed` (:41) | middle | 2 | `test_questions.py:131` |
| 4 | `test_questions_r6_tsx_09_drops_only_the_test_alternate` (:65) | edge | 2 | `test_questions.py:131` |
| 5 | `test_questions_r5_python_10_caught_only_by_folder_rule` (:84) | edge | 1 | `:75` |
| 6 | `test_questions_flask_testing_py_stays_keep` (:93) | edge | 2 | `:75` |
| 7 | `test_questions_r7_tsx_04_new_gold_leaves_its_own_rivals` (:106) | edge | 2 | `test_questions.py:131` |
| 8 | `test_questions_widened_repoints_are_flagged` (:125) | edge | 5 | `test_questions.py:131` |
| 54 | `test_questions_repoint_old_gold_joins_rivals_only_if_it_still_answers` (:132) | edge | 2 | `test_questions.py:131` |
| 14 | `test_questions_reader_record_showing_hit_results_fails_blind_check` (:145) | bad | 3 | `:75` |
| 59 | `test_questions_reader_packet_carrying_first_verdict_fails_blind_check` (:156) | bad | 2 | `:75` |
| 47 | `test_questions_freeze_writes_five_files_with_matching_manifest` (:161) | middle | 1 | `:75` |

All 22 failure messages hold `can't open file '…/swap-rerun/fixplan/questions.py': [Errno 2] No such file or directory` (`rg -c` = 22), with `assert (2 == 0)`.

Order written, each run alone with `-k` before the next (rule R4): row 3, 4, 5, 6, 7, 8, 54, 14, 59, 47. After the scratch proof, rows 5, 6, 8, 14 and 59 were hardened and each rerun alone.

## 3. Test Rigor Check

| row | break it catches | expected literal | why a fake cannot pass |
|---|---|---|---|
| 3 | REPLACE edits in place, keeps the old record, or skips the removed list | `R4-tsx-01-r9`: App.tsx 9000-9010, `renderStaticScene` 9000-9100/900, `inside`; `R5-python-10-r9`: models.py 300-310, `whole` 4-1400/99, `past` | real unit lookup, two positions |
| 4 | all or no alternates dropped, or dropped by position | `[[MD,503,504]]`; test alternate first: `[[MD,600,610]]` | order varies |
| 5 | basename-only rule | refusal naming `R5-python-10` in both modes; full draft passes `--dry-run` | paired: accept-all and refuse-all fail |
| 6 | substring `test` flags `src/flask/testing.py` | byte-identical record; `R5-python-10` absent from the same freeze | copy-through fails check 2 |
| 7 | rivals cut by exact match only | `[LAYER]` with rival 64-77, and with interior 66-75 | unequal spans |
| 8 | widened never, always, or for any same-file re-point | span + flag: 77-106 T, 73-78 T, 80-90 F, sticky 406-423 F, v3 1354-1361 F | span check fails copy-through |
| 54 | all, none, or only the first old gold joins rivals | `[V4:327-334]` or `[V4:340-345]` by reads | flipped reads |
| 14 | blind check missing or keyed on one field | refusal for `packet.results`, `packet.measured`, record `hit` | paired clean control |
| 59 | blind check ignores verdict leaks | refusal for `packet.first_verdict`, `packet.proposed` | paired clean control |
| 47 | dry-run writes, file missing, stale manifest, empty reason, old files rewritten | 5 `R9` names; manifest = sha256 of 4 files; removed = {R4-tsx-01, R5-python-10, R4-python-01} | needs real removals |

Every refusal case also checks the sha256 of every temp file after `--dry-run` and after `--freeze` (`test_questions.py:155-161`).

Mutation table (realistic wrong builds of `questions.py`):

| mutation | caught by |
|---|---|
| copy-through (dry-run OK, freeze copies old records) | all 22 (scratch run) |
| refuse every draft | all 22 (scratch run) |
| REPLACE keeps the old id or skips the removed list | rows 3, 47 |
| alternate filter drops all, none, or by position | row 4 |
| basename-only test rule | row 5, row 6 check 2 |
| substring `test` rule | row 6 |
| rival containment by exact match only | row 7 `[66-75]` |
| widened from "same file" or "longer" only | row 8 `80-90`, `73-78` |
| old gold always or never joins rivals | row 54 |
| blind check looks only at `hit` | row 14 `packet-measured`, row 59 |
| manifest hashed before the final write | row 47 |
| writes into `--old-dir` | row 47 last assert |

## 4. Group counts beside this brief's reasons

| group | rows (reason) | cases |
|---|---|---|
| middle | 3, 47 (verdicts write a gold; freeze output) | 3 |
| edge | 4-8, 54 (shapes the audit and review found) | 14 |
| bad | 14, 59 (cheap hits; blind check) | 5 |

Edge is largest because row 8 needs 3 negatives to rule out "always", "same-file" and "longer" flags.

## 5. Scratch proofs, durations, proposals, open questions

- Scratch proof (not committed): fake `questions.py` builds in the scratchpad, copy-through and refuse-all. First run: each passed 6 cases. After hardening, both give `22 failed`, all on assertions of the named values, not crashes.
- Durations: slowest call 0.02s; total 0.52s. Sleeps: 0 (`rg -c sleep` exit 1).
- `FALLBACK:APPROACH hypothesis→literal table because .venv-app has no hypothesis` (`ModuleNotFoundError`).
- `FALLBACK:TOOL codebase-memory→Read/rg` for `swap-rerun/` (pre-declared). `span_hit` (`shared/retrieval.py:891`) and `strict_hit` (`:183`) were read through the graph.
- PATTERN-REF deviation: `questions.py` runs as a subprocess (seam S-Q is a CLI; slice 1's fallback); importlib loads only the fixture. Leak edits are lambdas.
- Excerpt hashes all match `INDEX.md`; ADR line 40 equals its excerpt (`cmp` exit 0).

Open questions (each runs on its default):
- Q-J: what does a passing `--dry-run` print? Default: exit 0 and the word `OK`. blocking: no.
- Q-K: which file holds an `<id>-r9` record? Default: the r9 file of its old id's split. blocking: no.
- Q-L: does a non-widened re-point carry `widened`? Default: absent or `false`. blocking: no.
- Q-M: does a blind-check refusal name the question id? Default: yes. blocking: no.

Predicates at return time:
- P1 holds: the command exits 1 and prints `22 failed in 0.52s`.
- P2 holds: VERIFICATION 1 rerun, exit 1. Item 2 is the order list in section 2; item 3 is the mutation table.
- P3 holds: `find . -newer <lane start> -type f` lists only `./swap-rerun/fixplan/test_freeze_r9.py` (172 lines, exit 0). `test_questions.py` sha256 is still `68f13e6e…`. The `.lane-done-check.<session>` marker is the brief's second action, written before the lane-start mark.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]` (exit 0), so 0 review comments.

NEXT: The owner reviews these 22 reds at CK-RED, then the brief's reviewer compares them with its list.
REPORT COMPLETE
