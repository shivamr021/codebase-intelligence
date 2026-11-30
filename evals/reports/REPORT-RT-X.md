# REPORT qf-p4-rt-x — red tests for the cross-lane rows 12, 27, 28, 48, 51

Files changed: `swap-rerun/fixplan/test_integration.py` (new, 200 lines), this report, and `PROOF-RT-X.md` (side file, per `lane_report_cap_guard`). Product code: 0 lines.
Tests run: 5 functions, 14 cases; 14 failed, 0 passed, 0 errors, 0 collection errors (exit 1).
Findings: 0 blockers, 0 BRIEF-WRONG, 2 open questions (both `blocking: no`), 3 proposals.

## 1. Result

- Changed: `test_integration.py:77-200` adds 5 red tests, one per map row 12, 27, 28, 48 and 51.
- Verified: the full file run exits 1 with 14 failed, each because its fix module is not built.
- Blocker: none; scratch fakes pass every test and all 19 mutants go red (`PROOF-RT-X.md`).
- Next: the reviewer compares these tests with its list, then the owner rules at CK-RED.

## 2. Tests

Command (VERIFICATION 1, P1), rerun at return time: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_integration.py` → `14 failed in 0.32s`, exit=1. `rg -c error` found 0 matches.

| row | node id (`test_integration.py::`) | seam | group | tag | cases | failure line (`not built: …/swap-rerun/fixplan/<module>`) | exit |
|---|---|---|---|---|---|---|---|
| 27 | `test_xlist_walked_or_re_added_test_files_never_yield_a_piece` `:77` | S-IDX+S-LIB | bad | new | python, typescript | `index.py` | 1 |
| 28 | `test_xgate_counts_library_files_not_every_tracked_file` `:94` | S-IDX+S-LIB | bad | new | all-pieces, no-testing-py | `index.py` | 1 |
| 12 | `test_xq_new_span_in_a_test_file_refused` `:126` | S-Q+S-LIB | bad | new | repoint-R2-folder, repoint-R1-name, repoint-R8-setup-file, replace-R2-folder | `questions.py` | 1 |
| 48 | `test_xq_keep_of_a_test_file_gold_or_alternate_refused` `:152` | S-Q+S-LIB | bad | new | gold-R2-folder, gold-R1-name, gold-R8-setup-file, alternate-R2-folder, alternate-R1-name | `questions.py` | 1 |
| 51 | `test_xbase_write_baselines_scores_collapsed_lists_prints_raw_and_hashes_the_file` `:170` | S-RES+S-COL | middle | new | 1 | `rescore.py` | 1 |

The full failure line is `not built: /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/<module>`, raised by `_load` (`:27-35`) inside the test body. Before that point:
- Row 27 checks its premise first: `coverage.walk_all` re-adds both dot-folder files (`:84-85`).
- Rows 12 and 48 build both temp worlds first.
- Row 51 writes its saved-list fixture first.

Run order (R4: each test was written, then run alone by node id before the next was written): 27 → 28 → 12 → 48 → 51. The run-alone results were `2 failed`, `2 failed`, `4 failed`, `5 failed` and `1 failed`, each with exit=1. After a trim from 223 to 200 lines (no behavior changed), all five were rerun alone at return time with the same results.

No row is `existing`: `fixplan/` holds no `library.py`, `index.py`, `questions.py`, `collapse.py` or `rescore.py` (`ls` at return time), so no break-the-code proof is due.

## 3. Test Rigor Check

The per-test break, literal and anti-fake reason, plus the full mutation table (19 mutants, 0 uncaught), are in `PROOF-RT-X.md`. In short:
- Rows 27 and 28 each pair test files that only the folder rule or R5 catches with a test-like library file and a re-added library file.
- Rows 12 and 48 pair each refused run with a clean twin whose `--freeze` writes the library span (`ARK` `:118`, `LIB_GOLD` `:142`).
- Row 51 flips one question each way under collapse, and separates two-way overlap from one-way containment.

## 4. Group counts

| group | brief count and reason | delivered |
|---|---|---|
| middle | 1: `--write-baselines` is the one case needing two modules | 1 (row 51) |
| edge | 0: no map row gives RT-X an edge; controls ride inside the bad tests | 0 |
| bad | 4: one per place that could skip N1 | 4 (rows 12, 48, 27, 28), with 4, 5, 2 and 2 cases |

## 5. Scratch proofs, durations, proposals, open questions

- Scratch proofs: see `PROOF-RT-X.md` (walk premise, three scratch fakes, mutant runs; nothing committed).
- Slowest call: 0.03s (`--durations=10`); no test sleeps.
- `FALLBACK:APPROACH hypothesis→literal table because .venv-app has no hypothesis` (`ModuleNotFoundError: No module named 'hypothesis'`).
- `FALLBACK:TOOL codebase-memory→Read/rg because swap-rerun/ is not indexed` (pre-declared in the brief).
- Pattern-ref deviation: RT-Q's `World` (`test_questions.py:22-132`) and RT-R's `saved/q/c/ranked` (`test_rescore.py:40-71`) are loaded read only by path, as `test_freeze_r9.py:19-22` does, so the CLI contracts stay shared.
- Paired run (`LANE-RT-X.md:98`): the clean twin puts the test-file record back to its library form. Deleting the record would turn R5-tsx-07 into an implicit KEEP of a test gold, which must also be refused.
- Excerpt hashes match `INDEX.md`, and ADR line 40 equals its excerpt, so no `FALLBACK:SOURCE` was needed.
- Proposal P-1: F-R prints `RAW dev=<n> heldout=<n> github=<n>` and `sha256 <64 hex>` for `baselines-r9.json`.
- Proposal P-2: the orchestrator writes this lane's verification-ledger row, because the brief limits edits to FILES OWNED.
- Proposal P-3: the full `fixplan/` suite run was skipped by brief (`LANE-RT-X.md:105`), because the sibling reds are not RT-X's.
- Q-1: "before any row N score" has no observable at S-RES+S-COL. Default: the order belongs to S-RUN (`run.py`). blocking: no.
- Q-2: the live `M1/run-1/6d.json` check on the r9 gold cannot run before freeze. Default: fixture only, and RT-R row 37 holds the live 98/23/28 check. blocking: no.

Predicates at return time:
- P1: exit 1, and the output contains `14 failed`.
- P2: VERIFICATION 1 exit=1; VERIFICATION 2 is the run order above, each run-alone exit=1; VERIFICATION 3 is the mutation table in `PROOF-RT-X.md`.
- P3: `wc -l` gives `200 test_integration.py`. The other 7 fixplan files have mtimes 20:46-21:28, all before this lane started. 0 existing lab files changed, 0 commits. The side file `PROOF-RT-X.md` was added because the cap guard required it.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]` (exit 0), so there are 0 review comments.

NEXT: Reviewer runs once against REVIEW-RT-X-r2's list and answers MATCH or GAP, then the owner rules at CK-RED.
REPORT COMPLETE
