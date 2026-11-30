# REPORT R9-S01-TRIM

## Result
- changed: `split-p4/LANE-R9-S01.md` (stages 0-1) and `LANE-R9-S2-HAIKU-DEFERRED.md` written; `test_s012.py` has 4 tests, `test_s2_haiku_deferred.py:122-396` has 6 skipped.
- verified: each kept test fails alone on its own assertion; whole file `4 failed`, exit 1; deferred `6 skipped`, exit 0.
- blocker: none; no BRIEF-WRONG. `test_s012_e2e.py` deleted; `s012.py` is a trimmed stub.
- next: owner reviews the 4 red tests, then a prompt `GREEN` starts `LANE-R9-S01.md`.

## 1. Tests
| test | status | file:line |
|---|---|---|
| near-tie swap (was :88) | kept | test_s012.py:59 |
| screen verdict (was :127) | kept | test_s012.py:98 |
| near-tie bound (was :155) | kept | test_s012.py:126 |
| H-guard (was :370) | trimmed to 5 steps | test_s012.py:194 |
| summary join e2e (was e2e:50) | deferred | test_s2_haiku_deferred.py:396 |
| jina limit (was :213) | deferred | test_s2_haiku_deferred.py:122 |
| summary-cache miss (was :337) | deferred | test_s2_haiku_deferred.py:235 |
| Haiku sandbox (was :460) | deferred | test_s2_haiku_deferred.py:314 |
| no claude in scoring (was :491) | deferred | test_s2_haiku_deferred.py:345 |
| jina-cache refusal (was :518) | deferred | test_s2_haiku_deferred.py:372 |

All 6 deferred test bodies were checked as exact substrings of the originals. The deferred `_key` has defaults `model_id=MODEL, prompt_sha=PROMPT_SHA` so the e2e test's one-argument `_key(t)` runs unedited; it computes the same value.

## 2. Runs (command: Limits command from the brief, via `rt.sh`)
- test_near_tie... alone: `1 failed in 0.02s`, rc 1; `{'tie': [], ...} == {'tie': ['B', ...` (stub returns [])
- test_screen_counts... alone: `1 failed in 0.02s`, rc 1; `{'carry': (None, ...` (stub returns {})
- test_the_near_tie_bound... alone: `1 failed in 0.02s`, rc 1; `([], [], [], []) == (['B'], ['A'], ...`
- test_every_step_refuses... alone: `1 failed in 0.06s`, rc 1; `('freeze', 0, None, ['']) != ('freeze', 2, ...` (stub main returns 0)
- test_s012.py whole: `4 failed in 0.06s`, rc 1
- test_s2_haiku_deferred.py: `6 skipped in 0.01s`, rc 0
- Regression, lane start and end identical: test_score_r10 `13 passed` rc 0; test_header_h `9 passed` rc 0; test_collapse `22 passed` rc 0
- sha256: test_s012.py `c1045059b3a2804620695684bb73879e699e0aefaa90ff13f6503e41ef1475d5`

Reasons match REPORT-R9-S012-RED.md (stub wrong value on each assertion; none at collection).

## 3. Test Rigor Check
Carried from REPORT-R9-S012-RED.md; no kept assertion changed.
- T (:59): shorter piece kept puts A over B in `tie`; a copy of `collapse_top` fails the swap rows.
- V (:98): fix and loss swapped flips the hand-worked `carry` row; counts are literals.
- T bound (:126): swap with 2 overlaps changes `two` from `["A","C"]`; bounds are hand literals 0.125 and 0.1.
- B (:194, trimmed): out-inside check after an open makes a folder under a protected root; the tree check sees it. The trim removed only the `SUMMARIES` setattr, the `claude` tripwire, the summary-cache block and its assert; the `got` assert and the tree/tripwire assert are unchanged (`range(9)` stays).

## 4. Mutation table
Scratchpad copies of the old S012 reference draft (`f2c9a55cb141`, green 4 passed on the kept file, rc 0); harness `scratchpad/mut.py`, each run with the Limits pytest invocation shape (`--rootdir <mutant dir>`).
| mutation | mutant sha256 (12) | rc | kept test that fails |
|---|---|---|---|
| shorter piece kept (`_lines(p) > _lines(q)` → `<`) | 6c498a855a99 | 1 | test_near_tie... and test_the_near_tie_bound... (2 failed, 2 passed) |
| swap with 2 overlapping kept pieces (`len(over) == 1` → `>= 1`) | 1a0817e5fd7e | 1 | test_the_near_tie_bound... (1 failed, 3 passed) |
| fix and loss swapped | c2ed9fc6a4fb | 1 | test_screen_counts... (1 failed, 3 passed) |
| out-inside check after open | e6c3680ce4d5 | 1 | test_every_step_refuses... (1 failed, 3 passed) |
Mutants 2-4 match old table rows #3, #20, #25 (same sha256 prefixes where they exist).

## 5. Group counts
- middle: kept 2, deferred 1
- edges: kept 1, deferred 2
- bad: kept 1, deferred 3

## Notes
- `LANE-R9-S01.md` keeps OQ numbers as in S012 (OQ2-OQ6, OQ8 absent), and keeps the run folder name `-p4-r9-s012` and `RULING-R9-S012.md` unchanged. Edits to kept lines were deletions only, except the brief name in the Brief pin line, the GOAL, What runs, Deliverables, Limits and the report paths, which were rewritten for 2 stages. Please read those.
- Deleted from Judging: the `NEAR-LOST-VS-H` info line (OQ4, a stage 2 carry-on rule) and stage 2 mentions. Deleted from code pins: the jina `tokenizer.json` pin (only stage 2 used it).
- `LANE-R9-S012.md` untouched. No model, claude, jina or Voyage call made. H, N, r10-base not written.
- The draft reference still contains stage 2 code; GREEN will write a new stage 0-1 `s012.py`.

NEXT: owner reads the 4 red tests and the trimmed brief, then sends `GREEN`.
REPORT COMPLETE
