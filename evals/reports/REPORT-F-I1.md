# REPORT F-I1: row N, first half (S-IDX `build_row_n`)

Files changed: 1 (new: `swap-rerun/fixplan/index.py`, 79 lines). Tests run: 13 selected rows plus the 15-test coverage regression suite, all green. Findings by severity: 0 blocker, 0 major, 0 minor. Review comments: 0.

## Result
- `build_row_n(root)` is built and turns all 13 `test_lines_` and `test_xlist_` rows green.
- The coverage regression suite (`coverage_test.py`, 15 tests) stays green.
- No existing lab file changed; `coverage.py` and every test file are untouched.
- `gate_n` is a thin wrap of `coverage.gate`, because 4 `test_lines_` rows call it; F-I2 replaces it with the `library_files` gate.
- As expected, `test_xgate_` (F-I2's row 28) is still red: 2 failed, which is outside this lane.

## Per-file evidence
`/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py`
- `index.py:36-40` `library_infos`: the skip-lists-off walk plus the re-add come from `coverage.walk_all` (`coverage.py:142-155`, which uses `mirror.patched` at `coverage.py:147`). Then `is_library_file` runs on the final walked plus added list.
- `index.py:43-63` `finalize_n`: units at or under 512 tokens keep the whole-line `text`. That text goes to `resolve_texts` (`shared/retrieval.py:490`) in place of `chunk_text` (`index.py:63`).
- `index.py:57-61`: units over 512 tokens are cut by line-windows' `make_splitter` (`line-windows/main.py:27-43`). Its token count includes the name header that windows 2 and later carry (`index.py:59`).
- `index.py:66-72` `build_row_n`: wraps `coverage.h_units` with `coverage.finalize` swapped to `finalize_n` through `mirror.patched`. That way the class-head, between and sweep passes inside `h_units` (`coverage.py:272-279`) see whole lines too.
- `index.py:75-79` `gate_n`: wraps `coverage.gate` (`coverage.py:316`), counting any file that has a piece as chunked.
- No `splitlines()` anywhere: lines come from `coverage.read_lines` (read, then `split("\n")`).

PATTERN-REF lines followed (`swap-rerun/index/verdict.py:1-15`):
- `verdict.py:1-3` gives the module docstring that names the seam and its contract, followed at `index.py:1-4`.
- `verdict.py:8` sets `sys.dont_write_bytecode = True`, followed at `index.py:9`.
- `verdict.py:9-12` uses the `SHARED` realpath, the `sys.path.append` guard and the `import retrieval`, followed at `index.py:11-14`. The relative depth matches (`fixplan/` and `index/` are siblings).

Deviations, with reasons:
- `verdict.py:12` imports a name (`from retrieval import sign_test`). `index.py:14` imports the module as `R` instead, because it needs 4 names and this keeps the `R.` prefix that coverage.py uses.
- `coverage.py` and `library.py` are loaded by file path (`index.py:17-26`), as `library.py:59-63` does, because neither one is on `sys.path` as a package.
- `R.build_arm` is not used for windowing. Its splitter is cached per language and sized without the name header (`retrieval.py:424-429`), and that is the exact break that row 25 tests. So `index.py:47-61` follows `build_arm`'s chunk shape (`retrieval.py:415-430`) with a splitter that counts the header for each unit.

## Commands and exit codes (re-run at return time)
```
cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_index.py personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_integration.py -k 'test_lines_ or test_xlist_'
13 passed, 13 deselected in 0.88s
exit 0

cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider personal/ai-feature-lab/p4-chunking/swap-rerun/coverage/coverage_test.py
15 passed in 0.39s
exit 0

wc -l personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py
79 personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py

find personal/ai-feature-lab/p4-chunking -newer <lane .lane-done-check file> -type f -not -path '*/.venv*'
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py
(no __pycache__ created)

tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking
[]
exit 0
```
Informational, not an acceptance check: `-k 'test_gate_ or test_xgate_'` gives `2 failed, 1 passed` (both `test_xgate_` cases fail and row 26 passes). Row 28 belongs to F-I2.

## Predicates
- P1 holds: exit 0, and the output contains `13 passed`.
- P2 holds: exit 0, and the output contains `15 passed`.
- P3 holds: both commands were re-run clean at return time, with exit codes 0 and 0 as listed above.
- P4 holds: only `index.py` (79 lines) is newer than the lane start; no existing lab file changed.
- P-extra holds: the PATTERN-REF lines and the deviations are cited above.

## Review comments
0 review comments (`tuicr review list` returned `[]`, so there were 0 sessions).

## Open questions
1. `gate_n` counts every tracked code file, because it wraps `coverage.gate` as this brief says. The `library_files` gate plus `test_signal` belongs to F-I2 (`LANE-F-I2.md:26`).
   - default: F-I2 rewrites `gate_n` inside `index.py`, and `build_row_n` stays as it is.
   - blocking: no
2. Free-line pieces (`between`, `sweep`) already come from `h_units`, computed on whole-line text, so they cover only lines that no other piece holds. F-I2's "free-line pieces only for lines in no piece" may already hold.
   - default: F-I2 checks this against its rows before adding any new code.
   - blocking: no
3. `build_row_n` takes the repo name as an optional `repo` argument and defaults to the basename of the checkout. The seam table names only `root`.
   - default: keep the default; F-RUN passes the corpus repo name.
   - blocking: no

NEXT: Launch F-I2 to replace `gate_n` with the `library_files` and `test_signal` gate and turn `test_xgate_` green.
REPORT COMPLETE
