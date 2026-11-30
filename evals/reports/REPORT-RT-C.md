# REPORT qf-p4-rt-c: red tests for `collapse_top` (P4), rows 29-36

STATUS: DONE (red tests only; 0 product code; no commit)

Header:
- Files changed: 3. These are `test_collapse.py`, this report, and `PROOF-RT-C.md`, which the hook required.
- Tests run: 22 cases in 8 tests; 22 failed, 0 passed, 0 errors.
- Findings: 0 blocker, 0 high, 1 open question (blocking: no), 0 BRIEF-WRONG.

## 1. Result

- Changed: new `swap-rerun/fixplan/test_collapse.py`, 160 lines, with 8 tests for rows 29-36 at lines 51-157.
- Verified: the P1 run exited 1 with `22 failed in 0.07s` and 0 collection errors.
- Blocker: none; all 16 scratch mutants are caught (`PROOF-RT-C.md` section C).
- Next: the owner reviews the red tests at CK-RED, then a fix lane writes `collapse.py`.

Declared:
- `FALLBACK:APPROACH hypothesis→literal table` because `.venv-app` raised `ModuleNotFoundError: No module named 'hypothesis'`. Each row instead has 2-4 literal cases.
- `FALLBACK:TOOL codebase-memory→Read/rg` (pre-declared) for `swap-rerun/` and `replay-scratch/`. I found `shared/retrieval.py` with `search_code` and `get_code_snippet` first.
- `FALLBACK:APPROACH one report→REPORT + PROOF-RT-C.md` because `lane_report_cap_guard` caps this report at 8000 bytes and names a side PROOF file as the fix.
- The excerpt sha256 checks all match `excerpts/INDEX.md`, so no `FALLBACK:SOURCE` was needed.

Oracle check:
- QAD19 (`adr-mirrors/codebase-intelligence.md:40`) says collapse is two-way overlap, which "also drops a whole-class piece ranked under its own method".
- PF:46 (A4) says to walk the top 50, drop overlaps of a higher kept piece in the same repo and file, and keep 5.
- The rows do not conflict with these; see Q1 for one wording note.

## 2. Tests

The full table is in `PROOF-RT-C.md` section A: row, node id, line, group, cases, failure line, and the named-reason assertion.

| row | test | line | group | new |
|---|---|---|---|---|
| 29 | `test_collapse_one_class_keeps_only_first_ranked` | 51 | middle | new |
| 30 | `test_collapse_sibling_methods_both_stay` | 66 | middle | new |
| 31 | `test_collapse_same_lines_in_different_files_both_stay` | 78 | middle | new |
| 32 | `test_collapse_one_line_overlap_counts` | 93 | edge | new |
| 33 | `test_collapse_same_path_in_two_repos_stays_twice` | 106 | edge | new |
| 34 | `test_collapse_fewer_than_5_survivors_gives_shorter_list` | 123 | edge | new |
| 35 | `test_collapse_gold_under_kept_overlapping_miss_is_a_miss` | 139 | bad | new |
| 36 | `test_collapse_missing_read_end_line_raises` | 157 | bad | new |

Failure on the real path, every case: `E       Failed: NEW module absent: /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/collapse.py`. Exit code: 1.

Each test also fails on its own assertion for its named reason. Against a scratch no-collapse stub, row 29 fails with `assert ['area', 'whole', 'other'] == ['area', 'other']`, and row 36 fails with `Failed: DID NOT RAISE any of (KeyError, ValueError)`.

Order (R4): rows 29→36. Each test was run alone before the next was written. Run alone, each failed only its own 3, 3, 2, 4, 2, 3, 2 and 3 cases.

Traps:
- Row 33 fails on a copy of `r2collapse.py:9`.
- Row 29 fails on a copy of `r2collapse.py:8`, in the case where the method is ranked above its whole-class.

## 3. Test Rigor Check

The per-test break, the literal and the reason a fake cannot pass are in `PROOF-RT-C.md` section B. Summary:
- Every case has at least one piece that must drop, so a no-op, an empty list or padding to 5 fails every test.
- Row 35 scores the collapsed list with the real `R.first_hit_rank(..., hit=R.span_hit)` and expects `None`. The raw list hits at rank 2 or 3.

Mutation table (`PROOF-RT-C.md` section C): 16 mutants, 0 survivors.
- The mutants are: noop, empty, containment, L7 without repo, file-only key, repo-only key, basename key, any-line, strict `<`, touching lines, `end_line`, walk of 10, no cap, padding, keep-wider, and lenient `read_end_line`.
- The scratch reference passes all 22 cases, which shows green is reachable.

## 4. Group counts

| group | brief (reason) | delivered |
|---|---|---|
| middle | 3 (the three real overlap kinds) | 3 tests, 8 cases |
| edge | 3 (boundary rules to pin) | 3 tests, 9 cases |
| bad | 2 (hidden score changes) | 2 tests, 5 cases |

The counts match the brief. Row 32 case 4 pins `read_end_line` over `end_line`, and row 34 case 3 pins the cap: 6 survivors give 5. Both stay inside their rows.

## 5. Scratch proofs, durations, proposals, open questions

Scratch proofs live only in `/tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab-p4-chunking/c7b3683b-ae5f-457d-b189-f857f4f4b2e7/scratchpad/mut/` and are never committed. They are `impl/*.py`, `mkmut.py`, `run.sh` and `matrix.txt`.

Durations: `--durations=10` printed `(10 durations < 0.005s hidden.  Use -vv to show these durations.)`. The full run took 0.07s, with no sleeps.

Deviations from the pattern ref `coverage_test.py:1-20`:
- The new module is loaded inside a fixture, as the brief's Limits section requires.
- When the module is absent, a stand-in calls `pytest.fail`, so the case shows as `failed` rather than a setup `error`, as P1 requires.
- There are no temp git repos, because S-COL takes literal lists.
- `shared/retrieval.py` is loaded by path at module level, as `coverage_test.py:15-19` does.

Proposals: 0.

Open questions:
- Q1. Row 29 says the three pieces "keep only the first-ranked". Under two-way overlap that holds only when the first-ranked piece overlaps both of the others.
  - With method first and head last, the head (1-6) survives, because it shares no line with the method (10-20).
  - Default: the cases use only orderings where both readings agree.
  - blocking: no.

Limits:
- Only my own file was run. The sibling lanes RT-T, RT-Q, RT-I, RT-R and RT-X own the other `fixplan/` reds.
- No old test was changed.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]` and exited 0, so there are 0 review comments.

## Verification (re-run at return time)

1. Command: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_collapse.py --durations=10`
   - Exit 1, `22 failed in 0.07s`, 22 lines of `Failed: NEW module absent`, 0 collection errors.
2. Order of the single-test runs: section 2.
3. Mutation table: `PROOF-RT-C.md` section C.

Predicates:
- P1 holds: exit 1, and the output contains `failed`.
- P2 holds: the commands above were re-run at return time; the exit codes are listed.
- P3 holds for the lab: 0 existing lab files changed.
  - The only new lab files are `test_collapse.py` and the brief-mandated `.lane-done-check.<session>` marker.
  - `fd --changed-within 3h` also lists sibling-lane files: `test_index.py`, `test_library.py`, `test_rescore.py` and `test_run.py`.
  - It also lists two `__pycache__` files from 20:38. None of my runs imported `coverage.py` or `engine.py`, and all set `PYTHONDONTWRITEBYTECODE=1`.
  - `PROOF-RT-C.md` sits outside FILES OWNED because the cap hook required a side file.

Files (`wc -l`):
- `160 /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_collapse.py` (new)
- `REPORT-RT-C.md` (replaced the 5-line `IN PROGRESS` placeholder)
- `PROOF-RT-C.md` (new)

NEXT: Owner reviews the 8 red tests in `swap-rerun/fixplan/test_collapse.py` at CK-RED; then the brief's reviewer answers MATCH or GAP.
REPORT COMPLETE
