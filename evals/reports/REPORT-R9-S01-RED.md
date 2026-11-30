# REPORT R9-S01 RED (re-run only)

## 1. Result
- changed: only this report and `PLAIN-R9-S01-RED.md`; no test or product file was edited.
- verified: 4 sealed tests each fail alone on their own assertion (`test_s012.py:76,107,146,217`); whole file 4 failed, exit 1.
- blocker: none; sealed sha256 equal at start and end; deferred file 6 skipped, exit 0.
- next: owner reads `PLAIN-R9-S01-RED.md`, then sends `GREEN` to start D2.

## 2. RED section
Sealed file: `swap-rerun/r9/test_s012.py`, sha256 at start `c1045059b3a2804620695684bb73879e699e0aefaa90ff13f6503e41ef1475d5`, at end `c1045059b3a2804620695684bb73879e699e0aefaa90ff13f6503e41ef1475d5` (equal to D1, `LANE-R9-S01.md:131`).
Stub: `swap-rerun/r9/s012.py` sha256 `58b369669ce774915188f9dd28c0ef2de725247d663e0104a33ed7b15b56ae97` (entry points exist, return wrong values, `s012.py:13-26`).

Command (Limits shape, `LANE-R9-S01.md:137`), one node id per run:
`cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/r9 personal/ai-feature-lab/p4-chunking/swap-rerun/r9/test_s012.py::<test_name>`

| test (seam) | file:line | alone: result, exit | fails at | reason (assertion line) |
|---|---|---|---|---|
| `test_near_tie_puts_the_longer_overlapping_piece_in_the_higher_ones_slot_and_rule_off_equals_collapse_top` (T, middle) | `test_s012.py:59` | `1 failed in 0.02s`, exit 1 | `test_s012.py:76` | `assert {'tie': [], '...far': [], ...} == {'tie': ['B',...A', 'C'], ...}` (stub returns `[]`) |
| `test_screen_counts_fixes_and_losses_against_the_base_and_the_near_miss_bar_1` (V, middle) | `test_s012.py:98` | `1 failed in 0.02s`, exit 1 | `test_s012.py:107` | `assert {'carry': (No...e, None, ...)} == {'carry': (['...arried', ...)}` (stub returns `{}`) |
| `test_the_near_tie_bound_is_inclusive_comes_from_all_50_scores_and_never_swaps_two_overlaps_or_after_5_kept` (T, edge) | `test_s012.py:126` | `1 failed in 0.02s`, exit 1 | `test_s012.py:146` | `assert ([], [], [], []) == (['B'], ['A']..., 'F4', 'F5'])` |
| `test_every_step_refuses_a_run_or_cache_inside_h_n_or_the_r10_base_before_any_open` (B, bad) | `test_s012.py:194` | `1 failed in 0.09s`, exit 1 | `test_s012.py:217` | `At index 0 diff: ('freeze', 0, None, ['']) != ('freeze', 2, None, ['BLOCKED', 'out-inside'])` (stub `main` returns 0) |

No `ImportError`, `NameError`, `ModuleNotFoundError` or collection error in any of the 4 logs (`rg -c` count 0 each).

Whole files:
- `test_s012.py`: `4 failed in 0.06s`, exit 1; FAILED ids are the 4 above.
- `test_s2_haiku_deferred.py` (`-rs`): `6 skipped in 0.01s`, exit 0; `SKIPPED [6] ... test_s2_haiku_deferred.py: DEFER:p4-r9-haiku-after-voyage`.

Reused suites at lane start (same command shape, own `--rootdir`):
- `swap-rerun/r8/test_score_r10.py`: `13 passed in 0.43s`, exit 0.
- `swap-rerun/r8/test_header_h.py`: `9 passed in 0.08s`, exit 0.
- `swap-rerun/fixplan/test_collapse.py`: `22 passed in 0.02s`, exit 0.
All three counts equal the Limits values (`LANE-R9-S01.md:138`).

## 3. Test Rigor Check
- T near-tie (`:59`): mutation "shorter piece kept" turns `tie` into `[A, C]`; a plain copy of `collapse_top` fails `tie`, `slot` and `chain`, and a hardcoded list cannot satisfy all 7 hand lists plus the rule-off equality at `:78`.
- V screen (`:98`): mutation "fix and loss swapped" changes the `carry` row's fix and loss lists; `>=` for `>` makes `tie` and `none` carry; the run-2 refusal and the `m4` row catch a build that skips flips or counts every base hit as a near-miss.
- T bound (`:126`): mutation "swap with 2 overlapping kept pieces" turns `two` from `["A","C"]` into a swap; `<` for `<=` breaks `at`; the hand bounds 0.125 and 0.1 come from min −2.0 / −1.5 at fused position 49, so a bound taken from the top 5 fails `bounds` and `from_range`.
- B out-inside (`:194`): mutation "out-inside check after open" creates a file or folder under tmp, which the tree compare at `:218` sees; the tripwires on `engine.start` and `ScoreCache` catch a refusal made only after a model or cache open; each of 5 steps × 3 roots × 3 paths must print `BLOCKED out-inside` with rc 2.

## 4. Mutation table
Copied from `reports/REPORT-R9-S01-TRIM.md:44-52` (scratchpad copies of the old S012 reference draft `f2c9a55cb141`); RED runs no new mutants, since the stub has no real code to mutate (`LANE-R9-S01.md:177`).
| mutation | mutant sha256 (12) | rc | kept test that fails |
|---|---|---|---|
| shorter piece kept (`_lines(p) > _lines(q)` → `<`) | 6c498a855a99 | 1 | test_near_tie... and test_the_near_tie_bound... (2 failed, 2 passed) |
| swap with 2 overlapping kept pieces (`len(over) == 1` → `>= 1`) | 1a0817e5fd7e | 1 | test_the_near_tie_bound... (1 failed, 3 passed) |
| fix and loss swapped | c2ed9fc6a4fb | 1 | test_screen_counts... (1 failed, 3 passed) |
| out-inside check after open | e6c3680ce4d5 | 1 | test_every_step_refuses... (1 failed, 3 passed) |

## 5. Group counts
- middle: 2 (T near-tie `:59`, V screen `:98`)
- edges: 1 (T bound `:126`)
- bad: 1 (B out-inside `:194`)

## Notes
- FALLBACK:APPROACH full "Read, then work" step 2 code list → brief docs, rulings, `collapse.py` and the sealed tests now; `header_h.py`, `score_r10.py`, `engine.py`, `rerank.py`, `retrieval.py` ranges at GREEN start, because RED writes no code.
- First background attempt exited 127 for every run (zsh did not split the command held in a variable); re-run through a bash script with the same command, results above are from that re-run.
- Carried for GREEN from `REVIEW-R9-S01-BUILD-r2.md:40`: seam B test also sets `s012.RUNS` and the `LANE_LOG` env (`test_s012.py:208-209`).
- Open questions: none. Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]`, exit 0; 0 review comments.
- No model, `claude`, jina or Voyage call; H, N and r10-base were not opened for writing.
- This file replaced a 6-line placeholder (`# REPORT qf-p4-r9-s01-green`, `STATUS: IN PROGRESS`) that held no findings.

RED READY
REPORT COMPLETE
