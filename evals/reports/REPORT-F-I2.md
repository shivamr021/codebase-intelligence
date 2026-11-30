# REPORT qf-p4-f-i2 — `gate_n` over `library_files` with `test_signal`

STATUS: DONE

Header: files-changed 1 (`swap-rerun/fixplan/index.py`) / tests-run 31 (16 selected fixplan + 15 coverage regression), 0 failures / findings-by-severity: 0 blocker, 0 major, 1 minor (open question 1, non-blocking).

## Result
- `gate_n` now counts lines only over `library_files(root)`, read by `coverage.read_lines`, as QAD19 requires.
- The gate fails (`passed: false`) on any lost line, `gap18` > 0, indexed test file, or `test_signal` hit outside the allow-list.
- Free-line pieces (`between`, `sweep`) already came from row h's own pass at `coverage.py:277` and `coverage.py:292`; no change was needed there.
- Before the fix, 2 of 16 selected tests failed (`test_xgate_` both cases, observed `(6, 14, ...)` against wanted `(3, 8, ...)`); after it, 16 of 16 pass.
- Number of record (PF:259): the gate counts 1,015 library files and 224,614 non-blank library lines over the 5 R4 repos, with 0 `test_signal` failures.

## Per-file changes and PATTERN-REF
`/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py` (existing file; 79 → 92 lines):
- `index.py:4` module docstring now names the gate's list and its cross-check.
- `index.py:75-92` `gate_n(root, pieces)`:
  - `index.py:82` takes the file list from `L.library_files(root)` once.
  - `index.py:84` keeps only pieces of library files, because `coverage.held_lines` reads lines only for the gate's own list and would otherwise fail on a test-file piece.
  - `index.py:86` swaps `coverage.code_files` for that list inside `C.gate` only, through `mirror.patched`, the same seam `build_row_n` already uses (`index.py:70`); `coverage.py` is not edited.
  - `index.py:88` adds `test_files_indexed`, `index.py:89` adds `test_signal_failures`, `index.py:90` adds `passed`.
- PATTERN-REF followed: `swap-rerun/index/verdict.py:1-3` (module docstring stating the seam), `verdict.py:8` (`sys.dont_write_bytecode = True`, kept at `index.py:9`), `verdict.py:9-12` (`SHARED` path import of `retrieval`, kept at `index.py:11-14`).
- Deviations from PATTERN-REF: 0. The file already followed it; the edit adds no imports.
- Design note (not a deviation): the three added report keys follow PF:355's gate list ("0 test files indexed, 0 `test_signal` failures"), which the run lane's `GATE_OK` (`test_run.py:25`) also reads.

## Commands with exit codes
FALLBACK:TOOL codebase-memory→Read/rg because `swap-rerun/` is not indexed (pre-declared in the brief).

1. Red baseline before the edit (same command as VERIFICATION 1): pytest printed `2 failed, 14 passed, 10 deselected in 1.03s`.
2. VERIFICATION 1, fresh at return time:
   `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_index.py personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_integration.py -k 'test_lines_ or test_gate_ or test_xlist_ or test_xgate_'`
   → exit 0, `16 passed, 10 deselected in 1.00s`.
3. VERIFICATION 2, fresh at return time:
   `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider personal/ai-feature-lab/p4-chunking/swap-rerun/coverage/coverage_test.py`
   → exit 0, `15 passed in 0.38s`.
4. VERIFICATION 3: `wc -l personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py` → `92` (exit 0).
5. Number of record: a scratchpad script (`count_record.py`, outside the lab) runs `gate_n(root, [])` per R4 repo under `R.DATA` → exit 0. Per repo (library files / non-blank lines): requests 22 / 5,557; flask 35 / 8,051; chartjs 106 / 22,116; zod 286 / 46,624; excalidraw 566 / 142,266; total 1,015 / 224,614; `test_signal_failures` empty for every repo.
6. P4 check: `find . -path ./.venv-app -prune -o -type f -newer .lane-done-check.1b3915f0-7109-4acb-9f25-3da9c84751a4 -print` in the lab → exit 0. It listed only `./swap-rerun/fixplan/index.py` and `./.lane-done-check.b1bfde3e-…`, which is another lane's session marker, not written by this lane.
7. Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0. 0 sessions, 0 review comments.

## Predicates
- P1: holds (command 2, exit 0, `passed`).
- P2: holds (command 3, exit 0, `passed`).
- P3: holds (commands 2-4 re-run at return time, all exit 0).
- P4: holds. Only `swap-rerun/fixplan/index.py` (92 lines) changed, per command 6; no test file and no other lab file was edited.
- P-extra: holds (PATTERN-REF section above; 0 deviations).

## Open questions
1. The gate's library-line count is 224,614, one more than PF:259's 224,613 (same 1,015 files).
   - default: 224,614 stands, because PF:259 makes the gate's recount the number of record. PF already shows a similar one-line drift against `P4-coverage.md:43` (396,744 vs 396,745); the cause of this one is not traced.
   - blocking: no
2. Should `gate_n` raise, rather than return `passed: false`, on a `test_signal` hit?
   - default: it returns the report with `passed: false` and the failing files listed, so the run guard (`test_run.py:25`, five counts) can refuse it and name the cause.
   - blocking: no

NEXT: Owner or CK lane confirms 224,614 as the library-line number of record (open question 1), then the run lane consumes `gate_n`'s report.
REPORT COMPLETE
