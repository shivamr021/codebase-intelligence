# REPORT T03-NONE: red tests for "a removal may settle on category none"

## 1. Result

- Changed: one new file, `swap-rerun/fixplan/test_removal_none.py` (73 lines), holding checks 1-5.
- Verified: the file exits 1 with `2 failed, 3 passed`; checks 1-2 fail on `ties=1`.
- Verified: every break proof went red as planned, and `questions.py` sha256 equals its start value.
- Blocker: none; `test_integration.py` has 1 failure that was already there before this lane started.

## 2. Tests

Command for the whole file (exit code 1):
`cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_removal_none.py`
Result: `2 failed, 3 passed in 0.86s`, 0 collection errors.

Each check below was also run alone with the same command, adding `::<name>` to the path.

| # | name (file:line) | group | new/existing | exit alone | exact failure line today |
|---|---|---|---|---|---|
| 1 | `test_removal_none_blind_read_settles` (test_removal_none.py:32) | middle | new | 1 | `AssertionError: DRY-RUN OK n=13 unread=0 ties=1` |
| 2 | `test_removal_none_owner_record_settles` (test_removal_none.py:39) | middle | new | 1 | `AssertionError: DRY-RUN OK n=13 unread=0 ties=1` |
| 3 | `test_removal_one_read_stays_tie` (test_removal_none.py:54) | bad | existing | 0 | passes (`1 passed`) |
| 4 | `test_repoint_none_read_stays_tie` (test_removal_none.py:61) | bad | existing | 0 | passes (`1 passed`) |
| 5 | `test_removal_none_read_other_answers_stays_tie` (test_removal_none.py:69) | edge | existing | 0 | passes (`1 passed`) |

Node ids have the form `personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_removal_none.py::<name>`.

## 3. Test Rigor Check

| # | break it catches | expected literal | why a fake or shallow implementation cannot pass |
|---|---|---|---|
| 1 | A removal still settles only on "several" (`questions.py:32`, `:163`), so a removal whose first and second reads both say "none" (with all answers False) stays a tie. | rc 0, `DRY-RUN OK`, `\bties=0\b` | Today's strict code gives `ties=1`, so the test only goes green once "none" can settle a removal. |
| 2 | The owner branch (`questions.py:164-166`) still requires "several". The second read says "one" with different answers, so only the owner record can settle the question. | rc 0, `DRY-RUN OK`, `\bties=0\b` | A fix that only changes the blind path still gives `ties=1`, because the r2 read cannot agree. |
| 3 | `agrees()` stops checking the category, so a removal's "one" read settles it. | `DRY-RUN OK`, `\bties=1\b` | An always-True `agrees()` gives `ties=0` and goes red (see the `fake-always-true` row). |
| 4 | The fix loosens every verdict instead of REMOVE-VAGUE only, so a re-point's "none" read settles R4-tsx-14. | `DRY-RUN OK`, `\bties=1\b` | A blanket "any kind accepts none" gives `ties=0` and goes red at test_removal_none.py:66. |
| 5 | A "none" read skips the answer match (`same`, `questions.py:162-163`). | `DRY-RUN OK`, `\bties=1\b` | It goes red only when the category is loosened and `same` is also dropped, which isolates the answer-match guard. |

Every count is matched with a word boundary. All five tests run the real CLI by subprocess on the `World` temp folder, with no mocks. The owner record uses only the keys `RECORD_KEYS` allows, in the file `R4-python-01.owner.json`, and it was accepted (the output says `DRY-RUN OK`, not `REFUSED`).

Break-the-code proofs: each one is a temporary edit to `questions.py`, followed by a run, then a byte-for-byte restore. Every row has `restored=yes` (sha256 `98f7ad57e0a378e556378e1f19b4cac1663f1d2fd9f4bd4ac8243f6b5f2ffbf7`). Script: `/tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab-p4-chunking/fba220c3-b9d0-4a15-8480-cebb519cd57d/scratchpad/mutate.sh`.

- existing: a "one" read cannot settle a removal — break questions.py:163 to `return True and …` (ignore the category); test_removal_one_read_stays_tie must go red. It went red: exit 1, `ties=0`.
- existing: a "none" read cannot settle a re-point — break questions.py:32 to `"REPOINT": "none"`; test_repoint_none_read_stays_tie must go red. It went red: exit 1, `ties=6`. A sharper break, making REPOINT accept "one" or "none", also went red: exit 1, `ties=0`.
- existing: a "none" read must still match the first read's answers — break questions.py:32 to `"REMOVE-VAGUE": "none"` and also drop `and same` at questions.py:163; test_removal_none_read_other_answers_stays_tie must go red. It went red: exit 1, `ties=0`. With only the `EXPECT` change it stayed green (exit 0), as the brief requires.

Mutation table (whole file unless a single node is named):

| mutation | target | exit | result |
|---|---|---|---|
| c3: `agrees()` ignores the category | check 3 | 1 | `1 failed` (ties=0) |
| c4: `EXPECT["REPOINT"]="none"` | check 4 | 1 | `1 failed` (ties=6) |
| c4b: REPOINT accepts "one" or "none" | check 4 | 1 | `1 failed` (ties=0) |
| c4c: every kind accepts "none" | all | 1 | `1 failed, 4 passed`; check 4 is red at :66 |
| c5a: `EXPECT["REMOVE-VAGUE"]="none"` only | check 5 | 0 | `1 passed` (should stay green) |
| c5b: c5a plus `and same` dropped | check 5 | 1 | `1 failed` (ties=0) |
| fake: `agrees()` always returns True | all | 1 | `3 failed, 2 passed` (checks 3-5 red) |
| fix preview: REMOVE-VAGUE accepts "several" or "none" | all | 0 | `5 passed` |

The fix preview shows that a one-line rule fix, which matches the ruling, turns all five green. It was undone, and no product code was left in place.

## 4. Group counts

- Middle: 2 (checks 1 and 2), matching the brief's reason: the ruling's own case, settled once by a blind read and once by an owner record.
- Edge: 1 (check 5), matching the brief's reason: the boundary is a "none" read whose answers differ from the first read.
- Bad: 2 (checks 3 and 4), matching the brief's reason: a "one" read must not settle a removal, and a "none" read must not settle a re-point.
- Guarded elsewhere: a removal on "several" still settles; `test_questions.py::test_questions_keep_copies_record_byte_for_byte` covers this, and it passes.

## 5. Shared suite and open questions

| file | before | after |
|---|---|---|
| test_questions.py | exit 0, `14 passed` | exit 0, `14 passed` |
| test_freeze_r9.py | exit 0, `22 passed` | exit 0, `22 passed` |
| test_integration.py | exit 1, `1 failed, 13 passed` | exit 1, `1 failed, 13 passed` |

The `test_integration.py` failure is `test_xbase_write_baselines_scores_collapsed_lists_prints_raw_and_hashes_the_file`. It fails the same way before and after, it is outside this lane's scope, and this lane did not cause it.

Open question: who owns that `test_integration.py` failure? Default: leave it for its own lane. `blocking: no`.

DONE-CHECK (all re-run at return time):
- P1: holds. `test_removal_none.py` exits 1 with `2 failed, 3 passed` and 0 collection errors.
- P2: holds. Every VERIFICATION command was re-run in the final pass; the exit codes are listed above.
- P3: holds. The files changed are `test_removal_none.py` (73 lines, from `wc -l`) and this report. No other file under p4-chunking is newer than the mutation script (checked with `find -newer`).
- P4: holds. The `questions.py` sha256 is `98f7ad57e0a378e556378e1f19b4cac1663f1d2fd9f4bd4ac8243f6b5f2ffbf7`, the same at the start and at return.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` returned `[]` with exit 0, so there are 0 review comments.
Tooling: `FALLBACK:TOOL codebase-memory→Read/rg` because `swap-rerun/` is not indexed (this fallback was declared in the brief).

NEXT: Owner reviews these red tests, then a later lane applies the one-line REMOVE-VAGUE rule fix in `questions.py`.
REPORT COMPLETE
