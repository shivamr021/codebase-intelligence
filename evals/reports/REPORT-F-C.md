# REPORT F-C: collapse_top

Header: files-changed 1 | tests-run 22 (test_collapse.py) | findings-by-severity: 0 critical, 0 high, 0 medium, 0 low

## Result
- Created `swap-rerun/fixplan/collapse.py` (29 lines) with `collapse_top(ranked, k=5)`.
- Walks `ranked[:50]`; drops any piece sharing a line with a higher kept piece in the same repo and file (`collapse.py:17-19`).
- Stops keeping at `k`; returns fewer when fewer survive, never pads (`collapse.py:28`).
- Missing `read_end_line` raises `ValueError` naming `read_end_line`, checked on every walked piece (`collapse.py:13-14`, `collapse.py:27`).
- 22 passed, 0 failures. No test file edited.

## Per-file
- `collapse.py:1-4` docstring and `collapse.py:6` `sys.dont_write_bytecode = True` follow PATTERN-REF `swap-rerun/index/verdict.py:1-8`.
- Deviation: no `SHARED` import of `retrieval`; the module is pure data and uses nothing from it.
- Overlap rule is L7 `overlap` (`r2collapse.py:9`) plus the repo key. The tests fully fix the behavior, so I did not consult `OWNERSHIP-MAP.md` or the PF excerpts.

## Commands
- P1/P2: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_collapse.py` → exit 0, `22 passed in 0.02s` (run twice, the second at return time).
- `wc -l` of the owned file: `29 swap-rerun/fixplan/collapse.py`.
- P3: I created only `collapse.py` plus this report. Other recently modified lab files (`test_index.py`, `test_library.py`, `test_run.py`, `test_questions.py`, `test_freeze_r9.py`, `test_integration.py`, a coverage `.pyc`) belong to parallel lanes; I did not touch them.
- Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0. 0 review comments.

## Open questions
- 0 open questions.

FALLBACK:TOOL codebase-memory→Read/rg because `swap-rerun/` is not indexed.

NEXT: run the next piece that imports `collapse_top` (the re-scorer) against this module.
REPORT COMPLETE
