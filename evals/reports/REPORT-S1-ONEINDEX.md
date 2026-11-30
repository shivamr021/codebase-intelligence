# REPORT S1-ONEINDEX: index.py owns the units-n file (QAD20)

Header:
- Files changed: 2 (`index.py`, `test_freeze_r9.py`), plus 5 generated files in `index-n/`.
- Tests run: 4 files, 51 tests; 29 passed, and 22 failed as expected on `--units-dir`.
- Findings: 0 blocker, 0 regression, 2 non-blocking open questions.
- No commit. This report replaces a 61-byte `STATUS: IN PROGRESS` placeholder.
- Full proof: `PROOF-S1-ONEINDEX.md` beside this file.

## 1. Result
- Changed: `index.py:72-155` adds `units_n`, `stamp`, `write_units`, `load_units_n`, and the CLI `main`.
- Changed: `test_freeze_r9.py:98` now compares the KEEP record minus `T.FIVE`, per the owner's 2026-11-24 ruling.
- Verified: `test_units_n.py` 2 passed, `test_index.py` 12 passed, `coverage_test.py` 15 passed, all exit 0.
- Next: S2 wires `questions.py --units-dir` to `index.load_units_n`; no blocker.

## 2. Deliverables and PATTERN-REF
- D2 `units_n`, `index.py:72-77`, keeps the old `index.py:70-71` patch block unchanged. `build_row_n` calls it at `index.py:80-84`.
- D2 `stamp`, `index.py:92-99`, hashes the 5 deps through the loaded modules' `__file__`, so it covers what index.py really imports.
- D2 `write_units`, `index.py:102-120`, opens files write-once at `index.py:117`. It follows `questions.py:228-231` (`"x"`, `indent=1`, trailing newline) and the pre-check in `questions.py:237-239`.
- D2 `load_units_n`, `index.py:123-141`, words its refusals after `DESIGN-ONEINDEX.md:72`.
- D2 CLI, `index.py:144-155` and `:178-179`, follows `verdict.py:1-15`: docstring extended (`index.py:5-7`), `sys.dont_write_bytecode` and the `SHARED` import kept.
- D1, `test_freeze_r9.py:98`, follows `test_questions.py:144-145`; `:99` is kept.

Deviations, each with its reason:
- `write_units` runs every pass and stamp before writing anything, so one failing checkout leaves no partial folder.
- `write_units` refuses two roots that share a basename, because the second `"x"` open would fail midway.
- `load_units_n` raises `ValueError` rather than exiting, because S2's `derive()` needs a library call.
- D1 stays one line of 138 characters, so `:99` keeps its number; the file already has a 160-character line.
- FALLBACK:TOOL codebase-memory→Read/rg because `swap-rerun/` is not indexed (pre-declared in the brief).
- D3 was regenerated once. Moving `__main__` below `gate_n` changed `index_sha256`, and `load_units_n` then refused the first files. I deleted those 5 files, which this lane had made, and the hashes come from the rerun.

## 3. Tests (detail: PROOF P-1)
- D1 `test_freeze_r9.py::test_questions_flask_testing_py_stays_keep[None|record1]`, edge, existing: exit 1, red until S2, on `unrecognized arguments: --units-dir`.
- D2 check 1 `test_units_n.py::test_units_n_is_the_unit_pass_that_build_row_n_finalizes`, middle, existing (S0): now passes, exit 0.
- D2 check 2 `test_units_n.py::test_write_units_stamps_one_file_per_repo_and_never_overwrites`, middle, existing (S0): now passes, exit 0.

## 4. Test Rigor Check (mutation tables: PROOF P-2)
- D1 break: a KEEP that rewrites, adds, drops or re-orders any byte outside the five unit fields.
- D1 expected literal: the pinned old record `T.BY_ID["R5-python-03"]` minus `T.FIVE`, compared as `json.dumps` strings.
- Why a fake cannot pass: an added `rivals: []` or a key re-order gives two distinct strings, so the set has 2 entries.
- D1 mutations: rewrite, add, re-order and drop each went red, and a change to only the unit fields stayed green.
- D2 mutations: `test_units_n.py` caught 5 of 7 mutations of `index.py`.
- D2 gap: the P4 demo, not a committed test, caught the other 2 `load_units_n` mutations (open question 1).

## 5. Group counts (brief reasons `LANE-S1-ONEINDEX.md:23-26`)
- Middle 0: S0 already wrote the middle checks, so this lane writes no new test.
- Edge 1 (D1, existing): a kept question re-derives its five unit fields, so only the other bytes stay fixed.
- Bad 0: the stale-source bad cases are S0 checks 4, 6 and 7, already approved.

## 6. Units-n files (hashes and HEADs: PROOF P-3)
```
3d710be64d088f65f25886988ae76eb8ad1e20d96a579ae4bf26e791d387f5f1  units-n-chartjs.json     2145 units
47d967921bbe0be48c946fc0bb935cbaf3390b8f5f149de8b470f49a696a23e7  units-n-excalidraw.json  8874 units
6b21dedb7ee6eec04a9d962b911109af01a7f2df5412394e275648082747acd7  units-n-flask.json        579 units
730bbc76f961979e88f42a6f73fe4647ea2792ce993eee74812d20207c609bbf  units-n-requests.json     400 units
37ac169177f82068e17b2a10feaa44ea441627e3532f882f50a7a3aef5378240  units-n-zod.json         6170 units
```
- Excalidraw 8874, requests 400 and zod 6170 match the design's independent counts (`DESIGN-ONEINDEX.md:52-55`).
- The second `--write-units` run exits 1, and `cmp` shows all 5 hashes unchanged.
- P4: `load_units_n` refuses each stale field, a missing file and a non-JSON file, in temp dirs only (PROOF P-4).

## 7. Verification at return time (PROOF P-5)
- V1 `test_units_n.py`: exit 0, `2 passed`.
- V2 `test_index.py`: exit 0, `12 passed`.
- V3 `coverage_test.py`: exit 0, `15 passed`.
- V4 `test_freeze_r9.py`: exit 1, `22 failed`, before and after D1; all 22 fail on `--units-dir`.
- V5: 5 files, second run exit 1, hashes unchanged. V6 `wc -l`: `index.py` 179 (was 93, about 90 product lines), `test_freeze_r9.py` 172.

Predicates:
- P1-P5 hold; the evidence is above and in PROOF.
- P6 holds: of `fixplan/*.py`, only the two owned files changed sha256.
- Every other `fixplan` file predates this lane's start (01:11).

Side effects:
- A probe run with `python -I` rewrote `__pycache__/index.cpython-311.pyc`, as in S0.
- I removed the `test_units_n` pyc that the same probe created.

Also noted:
- No ledger row was added, because the ledger is not in FILES OWNED.
- Review mailbox: `tuicr review list` printed `[]`, exit 0, so there are 0 review comments.

## 8. Open questions
1. No committed test guards `load_units_n` until S2 wires it. S0 check 4 then covers 3 of its 4 stamp fields, all except `units_sha256`. Default: accept that coverage and add no test here. blocking: no.
2. `load_units_n` returns only the `units` list, so S2 hashes the units-n file itself for the manifest. Default: keep this interface. blocking: no.

0 judgment cases need the later model pass.

NEXT: run S2 so `questions.py` reads units-n through `--units-dir` via `index.load_units_n`.
REPORT COMPLETE
