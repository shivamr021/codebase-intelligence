# REPORT T03-FIX (2026-11-24)

## 1. Result
- Changed: REMOVE-VAGUE now accepts the categories "several" or "none" (`questions.py:32`, `questions.py:163`).
- Verified: `test_removal_none.py` went from exit 1 (2 failed, 3 passed) to exit 0 (5 passed).
- Blocker: none; the five shared-suite files have the same counts and exit codes before and after.
- Next: apply the T03 removal of R4-typescript-14 (`CKQ-RULINGS.md:9`) in a data lane.

## 2. Diff (questions.py, 2 changed lines, 0 net lines, still 317 lines)
- `questions.py:32` before: `EXPECT = {"KEEP": "one", "REPOINT": "one", "NEW": "one", "REPLACE": "none", "REMOVE-VAGUE": "several"}`
- `questions.py:32` after: `EXPECT = {"KEEP": ("one",), "REPOINT": ("one",), "NEW": ("one",), "REPLACE": ("none",), "REMOVE-VAGUE": ("several", "none")}`
- `questions.py:163` before: `return r["category"] == EXPECT[kind] and (gold is None or r["answers"].get(gold) is True) and same`
- `questions.py:163` after: `return r["category"] in EXPECT[kind] and (gold is None or r["answers"].get(gold) is True) and same`
- Why every value became a tuple: with plain strings, `in` would match substrings (`"one" in "none"` is True), which would loosen REPLACE.
- The gold check and `and same` are unchanged. The `settle()` docstring (`questions.py:158-160`) does not name "several", so it was left as is.
- `EXPECT` is used only at `questions.py:32` and `questions.py:163` (searched with `rg -n 'EXPECT' questions.py test_*.py`).

## 3. Test runs (each file run alone)
Command per file: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/<file>`

| file | before | after |
|---|---|---|
| test_removal_none.py | exit=1 `2 failed, 3 passed` | exit=0 `5 passed` |
| test_questions.py | exit=0 `14 passed` | exit=0 `14 passed` |
| test_freeze_r9.py | exit=0 `22 passed` | exit=0 `22 passed` |
| test_integration.py | exit=1 `1 failed, 13 passed` | exit=1 `1 failed, 13 passed` |
| test_unit_source.py | exit=0 `7 passed` | exit=0 `7 passed` |
| test_units_n.py | exit=0 `2 passed` | exit=0 `2 passed` |

The one `test_integration.py` failure is the same test before and after: `test_xbase_write_baselines_scores_collapsed_lists_prints_raw_and_hashes_the_file`. It was already failing before this lane and is out of scope.

## 4. sha256 values
| file | start (TASK 1) | at return |
|---|---|---|
| questions.py | 98f7ad57e0a378e556378e1f19b4cac1663f1d2fd9f4bd4ac8243f6b5f2ffbf7 | a7b22174f87317a60f1a3710616d19f8bb9e53edde0d68f574aa8d7b8d627730 |
| test_removal_none.py | ddfb1a9fadfc5267c7641d8e6368785eb35516662b6cdcb2543b425e500e36a8 | same |
| test_questions.py | f6d2f2726e9a3f7744817244168c33a78c56d515506edde0a8d7108558b12739 | same |
| test_freeze_r9.py | 293bd8b61b0ee36f89dc41942c6ce463766b58071b95b45fae89df2d6f7a317e | same |
| test_integration.py | b99ad4cee3f0185b8a3eccda56ccae6d08a47029f28b45018cfcd954d612dee7 | same |
| test_unit_source.py | 29af1c4595ed1489a881201db736e37917f56d0ded5fd1a2df9713b164a73959 | same |
| test_units_n.py | 8bc84520115d72cc0740e92ea963b678c6679ff69f1c2d612d4afafb6032870d | same |

`diff` of the start and return hash lists shows only `questions.py` changed.

## Predicates
- P1 holds: `test_removal_none.py` exit=0, `5 passed`.
- P2 holds: all five shared-suite files match before and after (table above).
- P3 holds: 2 changed lines, at `questions.py:32` and `questions.py:163`.
- P4 holds: no test file hash changed.
- P5 holds: the after runs and hash checks are a fresh run at return time; exit codes are in the table.

## Review mailbox and tooling
- `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` returned `[]` (exit 0): 0 review comments.
- FALLBACK:TOOL codebase-memory→Read/rg because `swap-rerun/` is not indexed (declared in advance in the brief).

## Open questions
None.

NEXT: apply the T03 removal of R4-typescript-14 in a data lane, then run the dry run for `ties=0`.
REPORT COMPLETE
