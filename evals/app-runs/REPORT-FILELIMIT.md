# REPORT filelimit

STATUS: DONE (GO GREEN received 2026-11-30 after the red run below)

## Failing test seen first
D1 written at `tests/test_file_limit.py`; D2 (`config.py`) not touched yet. The `harness.reload` fixture already reloads `config` (`tests/conftest.py:186`), so the test needed no adaptation.

Each case was run alone, then together:
- `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python -m pytest tests/test_file_limit.py -q -p no:cacheprovider -k 600` -> `1 failed, 1 deselected`, exit 1
- `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python -m pytest tests/test_file_limit.py -q -p no:cacheprovider -k 2001` -> `1 failed, 1 deselected`, exit 1
- `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python -m pytest tests/test_file_limit.py -q -p no:cacheprovider` -> `2 failed`, exit 1

Failing assert lines (right reason: the old default of 500 cuts the walk):
- `E       AssertionError: assert 500 == 600`
- `E       AssertionError: assert 500 == 2000`

## Done
- Commit `c0ddafa` on `voyage/viva` ("fix(ingestion): raise default MAX_FILES to 2000"), not pushed:
  - `tests/test_file_limit.py` (D1, new, 13 lines)
  - `config.py` (D2: default `"500"` -> `"2000"` at line 78; comment at lines 73-76 now names 2000 and the reason, largest test repo chartjs has 740 files)

## Verification
- `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python -m pytest tests/test_file_limit.py -q -p no:cacheprovider` after D2 -> `2 passed, 1 warning`, exit 0
- `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python -m pytest -q -p no:cacheprovider` (full suite, background) -> `309 passed, 1 xfailed, 37 warnings`, exit 0
- Same file-limit command re-run after mutants were reverted, just before commit -> `2 passed`, exit 0

## Test Rigor Check
- `test_default_file_limit_is_2000[600-600]`: catches any default below 600, such as the old 500, which cuts excalidraw (561) and chartjs (740).
- `test_default_file_limit_is_2000[2001-2000]`: catches an off-by-one or wrong default; it needs exactly 2000 kept out of 2001.
- Both use the real walker on real files in `tmp_path`; no mocks, literal expectations, no source greps.

| mutant | test that fails |
|---|---|
| default 500 | `[600-600]` and `[2001-2000]` (run: 2 failed, exit 1) |
| default 1999 | `[2001-2000]` (run: 1 failed, 1 passed, exit 1) |

Mutants were applied by editing `config.py:78`, running the file-limit command, then reverting before the commit.

## Group counts
- Middle: 1 (600 files, all kept).
- Edge: 1 (2001 files, 2000 kept).
- Bad: 0, because the walker's cut logic is unchanged and already covered in `tests/test_walker.py`.

## Not done
- Not pushed (the brief says never push).
- `tests/test_walker.py` not touched (sealed).

REPORT COMPLETE
