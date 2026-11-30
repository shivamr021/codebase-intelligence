# REPORT RT-R: red tests for the P5 re-scorer, guard, bar and run 2

Header: files changed 2 test files (plus the brief-mandated `.lane-done-check.<session>` marker) / tests run 33 node ids in 15 functions, 33 failed, 0 errors / findings: 0 high, 1 medium, 1 low, 2 notes.

FALLBACK:APPROACH one report→report plus proof side file because `lane_report_cap_guard` caps this report at 8000 bytes. Full tables: `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/PROOF-RT-R.md` (A tests, B rigor check, C mutation table, D scratch proofs, E open questions).

## 1. Result

- Changed: `swap-rerun/fixplan/test_rescore.py` (182 lines) and `swap-rerun/fixplan/test_run.py` (176 lines), with zero product code.
- Verified: the brief's P1 command exits 1 with `33 failed in 0.11s` and 0 collection errors.
- Blocker: none, but the test diff is 358 lines, over the brief's 200-line limit (finding F1).
- Next: the owner reviews these red tests at CK-RED and rules on F1 and the seven open questions.

## 2. Tests

All 11 rows are covered, every case is `new`, and each test was run alone before the next was written (order: PROOF A).
- S-RES (`test_rescore.py`): rows 37 (`:100` fixture, `:138` live), 38 (`:169`), 39 (`:176`), 40 (`:124`, `:131`), 41 (`:111`).
- S-RUN (`test_run.py`): rows 42 (`:120`), 43 (`:85`), 44 (`:165`, `:174`), 52 (`:95`), 53 (`:102`), 60 (`:131`), guard pass control (`:56`).
- The failure line today is `E   FileNotFoundError: [Errno 2] No such file or directory: '.../swap-rerun/fixplan/rescore.py'` for 10 nodes, and the same for `run.py` for 23 nodes.
- The contract each test pins is in the module docstrings (`test_rescore.py:1-14`, `test_run.py:1-15`).

## 3. Test Rigor Check

- Every expectation is a hand-worked literal. For example, the stale-ranks fixture gives `REPRODUCED dev=1 heldout=1 github=2` (`test_rescore.py:75-97`), while stale `span_ranks` would give 3/2/3.
- A scratch reference build passes all 33 tests (`33 passed in 0.19s`, exit 0), so every test can go green.
- 29 scratch mutants, 0 survived. They include constants, counting `span_ranks`, lenient `end_line`, alternates, echoing the saved numbers, scoring `-r9` on the old id's list, an always-stop guard, `Vectors`-seeded stores and an always-KEEP bar (PROOF C).
- `fresh_store` built on `Vectors` fails row 60 with `assert (19953, 0, 19953) == (0, 0, 0)`.

## 4. Group counts

- Middle: 1 row (37), as the brief's reason states. A live test plus a stale-ranks fixture are needed, because the live run cannot catch a constants build.
- Middle control: the guard pass control. The brief's trap (line 113) asks for it, though its counts leave it out.
- Edge: 2 rows (38, 39), matching the brief.
- Bad: 8 rows (40-44, 52, 53, 60), matching the brief's total of 8.

## 5. Scratch proofs, durations, proposals, open questions

- Scratch reference on the real file: `REPRODUCED dev=98 heldout=23 github=28`, exit 0. The lenient mutant gives the same, so only the fixture test catches it.
- Durations: with `--durations=10`, all 10 were under 0.005s. No test sleeps.
- FALLBACK:APPROACH hypothesis→literal table because `.venv-app` has no `hypothesis` (`ModuleNotFoundError`). The bar's ranges use a boundary table (`test_run.py:152-175`).
- PATTERN-REF deviations: the module loads inside the test through a fixture-returned loader, because a failure in fixture setup counts as `error`, not `failed`. There are no temp git repos, because neither seam reads git.
- Open questions 1-7 are contract shapes no brief fixed: saved-number source, source identity, CLI flags, widened field, baselines JSON shape, guard inputs and tokens, `fresh_store` and `bar` shapes. Each has a default and is `blocking: no` (PROOF E).

Findings:
- F1, medium (process): the test diff is 358 lines, over the 200-line limit. I crossed it at the first write of `test_run.py` and did not stop. Each file is under 200 lines. Proposal: review the two files as two slices, or name cuts.
- F2, low (process): rows 40 and 44 each got two functions written and run together in one step.
- N1, note: `Vectors` seeds 19953 vectors (unique texts), not 20401 (chunks). `test_run.py:132` cites 19953.
- N2, note: no verification-ledger row was written, because the ledger is outside FILES OWNED. The orchestrator writes it.

Limits:
- Only my two files were run. The full `fixplan/` suite was not, because sibling lanes RT-T, RT-Q, RT-I, RT-C and RT-X own its other files.
- BRIEF-WRONG: none. `coverage.py:385-412` behaves as the brief states.
- Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]`, exit 0, so there are 0 review comments.

## Verification

- P1: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_rescore.py personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_run.py` → `33 failed in 0.11s`, exit 1.
- P2: the same command was re-run at return time, after the last test edit: `33 failed in 0.11s`, exit 1, with 33 `FileNotFoundError` lines and 0 `ERROR` lines.
- P3: `find . -newer LANE-RT-R.md -type f` in the lab shows mine as `test_rescore.py` (182, `wc -l`), `test_run.py` (176) and `.lane-done-check.b8d43475-24c9-420c-a1c5-c52454ca505d`. The other new files belong to sibling lanes. No existing lab file changed.

NEXT: The owner reviews these 33 red tests at CK-RED and rules on F1 and open questions 1-7.
REPORT COMPLETE
