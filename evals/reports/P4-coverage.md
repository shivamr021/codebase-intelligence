# REPORT qf-p4-coverage

L = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`. RUN = `L/shared/data/runs/20261123-152446-p4-swap-coverage`. R = `L/shared/data/runs/20261122-205222-p4-swap-index`. C = `L/swap-rerun/coverage`. Full detail: `RUN/PROOF.md`.

## 1. Result

- Changed: row h now indexes every non-blank line of all 2,125 tracked code files (`RUN/coverage.json`).
- Verified: row e equals its saved hashes, and run 2 gave 0 flips, with every step exiting 0 (`RUN/PROOF.md:10-18`).
- Blocker: NOT KEPT, because h scores 22/40 on GitHub and +3/−6 against old 6d on the change set.
- Next: the owner decides how newly indexed test files share the top 5, since they crowd out code answers.

## 2. Pins, baseline, change set

- App `85d985a596b2fa609691bdc9dcf36b8ea8fd67ab`, with 0 tracked changes before and after every step. walker.py `b8a6050e…`, chunker.py `dc97f62f…`, vectors.py `dc679bc8…`, config.py `1b29bc87…`.
- Corpus heads: chartjs `56682e54a082`, excalidraw `894589f39979`, flask `49943b5a9441`, requests `3c7baaa05ab4`, zod `e32e08836e45`. All match R, and so do the question file hashes.
- Every result file has equal pins before and after, and `network_calls` 0.
- Baseline check: recomputing `R/baseline.json` gives `[99, 103, 23, 28]`, equal to the saved file. Old 6d scores 99/120 on dev and 28/40 on GitHub, and `bar` checks both.
- `changeset.json` sha256 `875f5cf9b5dcfc22f925de13e8b134651eb8d49bd81c0cce90e28b783c56b389` holds 66 questions: T 13, B 0, X 0, C 53. It was hashed by `pick` before any score was taken.
- `probes.json` sha256 `0ca0eaf9c74b951be182cf1c76730bd16a0a4ef6b405a523cbca770380fe399f` holds 60 probes, seed 20261123.

## 3. Coverage

The gate counts the non-blank lines of all tracked code files. A line counts only if a piece's final text holds it byte for byte.

| row | repo | code files | walked | added | non-blank | covered | lost | not-walked | min-chars | no-piece | line-mismatch | GAP-18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g | requests | 37 | 36 | 0 | 9841 | 9820 | 21 | 0 | 12 | 0 | 9 | 2 |
| g | flask | 83 | 80 | 0 | 14119 | 14085 | 34 | 0 | 29 | 0 | 5 | 6 |
| g | chartjs | 745 | 744 | 1 | 68560 | 67509 | 1051 | 0 | 378 | 0 | 673 | 23 |
| g | zod | 526 | 524 | 2 | 93013 | 84470 | 8543 | 0 | 961 | 0 | 7582 | 134 |
| g | excalidraw | 734 | 732 | 0 | 211212 | 205835 | 5377 | 0 | 413 | 0 | 4964 | 410 |
| h | requests | 37 | 36 | 0 | 9841 | 9841 | 0 | 0 | 0 | 0 | 0 | 0 |
| h | flask | 83 | 80 | 0 | 14119 | 14119 | 0 | 0 | 0 | 0 | 0 | 2 |
| h | chartjs | 745 | 744 | 1 | 68560 | 68560 | 0 | 0 | 0 | 0 | 0 | 7 |
| h | zod | 526 | 524 | 2 | 93013 | 93013 | 0 | 0 | 0 | 0 | 0 | 118 |
| h | excalidraw | 734 | 732 | 0 | 211212 | 211212 | 0 | 0 | 0 | 0 | 0 | 377 |
| h-no3 | requests | 37 | 36 | 0 | 9841 | 9841 | 0 | 0 | 0 | 0 | 0 | 0 |
| h-no3 | flask | 83 | 80 | 0 | 14119 | 14119 | 0 | 0 | 0 | 0 | 0 | 9 |
| h-no3 | chartjs | 745 | 744 | 1 | 68560 | 68560 | 0 | 0 | 0 | 0 | 0 | 10 |
| h-no3 | zod | 526 | 524 | 2 | 93013 | 93013 | 0 | 0 | 0 | 0 | 0 | 123 |
| h-no3 | excalidraw | 734 | 732 | 0 | 211212 | 211212 | 0 | 0 | 0 | 0 | 0 | 471 |

- For comparison only, row e covers 263,749 of 396,745 lines. Of the lines it loses, 123,084 are not-walked, 1,615 are min-chars and 8,297 are line-mismatch.
- Row g loses 15,026 lines in total. Rows h and h-no3 lose 0, so the hard gate passes.
- In row g, line-mismatch lines are mostly first lines that the app's AST text starts mid-line, such as `export class`, `const x =` and indented `def`.
- Of the 2,125 code files, 2,116 are walked and 3 are added. The 6 left over are empty files with no lines.
- Skip rules turned off in process for rows g and h (walker.py at `85d985a`):
  - `SKIP_DIRS`, `core/ingestion/walker.py:51-70`.
  - `SKIP_SUFFIXES`, `walker.py:77-84`.
  - `SKIP_FILENAMES`, `walker.py:87-94`.
  - `is_test_file`, `walker.py:97-113`.
  - The 50,000-byte skip at `walker.py:207` was already off through the row e "size" fix.
- The dot-folder prune at `walker.py:152` is inline code, so it stays on. Its files come back as `ADDED-OUTSIDE-WALKER`:
  - `chartjs:docs/.vuepress/config.ts`
  - `zod:.claude/skills/triage/scripts/reindex.mjs`
  - `zod:.configs/rollup.config.js`
- The walk returned 2,116 files, under the 5,000 cap. A walk at or over the cap would have stopped with `BLOCKED cap`.
- GAP-18 lines (for information): e 452, g 575, h 504, h-no3 613.
- Every whole-class piece in row h (part 3) is equal to a row g unit (`part3_not_in_g` 0).

## 4. Rows

| row | files | units | pieces stored | pieces by kind | answers in top 50 (GitHub / 120) | GitHub 40 | change set T / B / X / C (of 13 / 0 / 0 / 53) | 120 |
|---|---|---|---|---|---|---|---|---|
| e | 1716 | 17764 | 20775 | unit 19589, whole-class 1187 | 32 / 94 (saved) | 24 | 0 / 0 / 0 / 43 | 85 (saved ranks) |
| g | 2119 | 28088 | 33484 | unit 32239, whole-class 1376 | 28 / 105 | 21 | 10 / 0 / 0 / 41 | 93 |
| h | 2119 | 44591 | 49990 | unit 30291, whole-class 1376, method 2346, head 380, tail 63, between 2879, sweep 12801 | 28 / 105 | 22 | 11 / 0 / 0 / 43 | 96 |
| old 6d | from R | | | | | 28 | 11 / 0 / 0 / 46 | 99 |
| f (info) | from `R/run-1/jina.json` | | | | | 20 | | |

The 2,119 files are the 2,116 walked plus the 3 added. The "rest" of the 120 (the 54 questions outside the change set) score 42 in every row.

Fixes and losses (sign-test p), for information only:

| step | set | fixes | losses | p |
|---|---|---|---|---|
| g vs e | GitHub | none | R7-python-04, R7-python-05, R7-typescript-04 | 0.25 |
| g vs e | change set | R4-tsx-01, -03, -05, -11, -13, -17, R5-tsx-04, -05, -07, -10 (all tsx, all letter T) | R4-typescript-06, R5-python-10 (letter C) | 0.0386 |
| h vs g | GitHub | R7-javascript-01 | none | 1 |
| h vs g | change set | R4-tsx-09 (T), R5-javascript-08 (C), R5-python-02 (C) | none | 0.25 |
| h vs e | GitHub | R7-javascript-01 | R7-python-04, R7-python-05, R7-typescript-04 | 0.625 |
| h vs e | change set | 13: the g fixes plus R4-tsx-09, R5-javascript-08, R5-python-02 | R4-typescript-06, R5-python-10 | 0.00739 |
| h vs 6d | GitHub | none | R7-python-04, R7-python-05, R7-typescript-04, R7-typescript-06, R7-typescript-09, R7-tsx-06 | 0.0312 |
| h vs 6d | change set | R4-tsx-09, R5-javascript-08, R5-python-02 | R4-python-10, R4-python-11, R4-tsx-15, R4-typescript-06, R5-python-10, R5-typescript-08 | 0.508 |

- Rest of the 120: 0 fixes and 0 losses in every step.
- By language, all 11 T-letter fixes of h over e are tsx. Both h-over-e losses are in C, one python and one typescript.

Hits per piece kind count the kind of the first top-5 piece holding the gold span, one per hit question:

- Row e: unit 78, whole-class 31. Median hit width is 44 lines.
- Row g: unit 89, whole-class 25. Median hit width is 41.5 lines.
- Row h: unit 61, method 31, whole-class 23, head 3. Median hit width is 41.0 lines.

Who holds the top 5 for each lost question of h, against e or 6d (from `RUN/bar.json` `owners`):

| question | top-5 owners |
|---|---|
| R4-python-10 | the same class four times (head, method, whole-class, head again), a requests module unit and a test `between` piece |
| R4-python-11 | flask `app.py` methods and a whole-class, from other units |
| R4-tsx-15 | 5 test units (resize, duplicate and stickyNotes tests) |
| R4-typescript-06 | 3 test units and 2 other `to-json-schema.ts` units |
| R5-python-10 | 5 test pieces (`test_requests.py`, `test_testserver.py`) |
| R5-typescript-08 | 1 test spec, 3 `index.d.ts` units and 1 fixture |
| R7-python-04 | sessions.py whole-class, head and method, plus 2 test pieces |
| R7-python-05 | 5 test pieces from `tests/test_requests.py` |
| R7-tsx-06 | an App.tsx method and whole-class, plus other units and 1 test |
| R7-typescript-04 | 2 test units, ZodError unit and sweep for the same line 340, an errors.ts unit |
| R7-typescript-06 | 4 test units and 1 schemas.ts unit |
| R7-typescript-09 | 3 test units, 1 test sweep and 1 api.ts unit |

- Pieces labelled `test:` take top-5 slots in 10 of the 12 lost questions.
- R5-typescript-08's `test/specs/…` and `test/fixtures/…` pieces carry the `other:` label, so that count is a floor.
- The same class taking several slots shows up in R4-python-10 and R7-python-04.

Probes: on row h, 30 of 60 probe lines have a piece holding them in the fused top 50. No pass mark is set (DEFER:p4-cov-probe-bar).

## 5. Bar, run 2, peaks, commands

Flags printed by `bar`:

| # | part | result |
|---|---|---|
| 1 | coverage: h and h-no3 lose 0 lines | PASS |
| 2 | GitHub: h ≥ 28/40 | FAIL (22/40) |
| 3 | change set: h has more fixes than losses vs old 6d | FAIL (+3 / −6) |
| 4 | rest of the 120: h losses ≤ fixes vs e | PASS (0 / 0) |
| 5 | run 2 of h: 0 flips | PASS |

VERDICT: **NOT KEPT** (fails part 2, GitHub h ≥ 28/40, and part 3, change set h fixes > losses vs old 6d).

Run 2: `passage_max_diff` 0.0, `query_max_diff` 0.0, `score_max_diff` 0.0. The index, legs and fused lists are the same, the order is the same in 160 of 160 questions, and the flips list is empty (`RUN/run-2/jina.json`).

The highest peak RSS was 4,098,684 KiB, in run1. No step waited for memory.

| command (`C/run.sh RUN/logs/<step> coverage.py <step> RUN`) | exit | wall s |
|---|---|---|
| pick | 0 | 4 |
| trial A | 0 | 65 |
| trial B, killed with -9 | 137 | not recorded |
| trial B, resumed (same digest as A) | 0 | 40 |
| run1 | 0 | 1998 |
| run2 | 0 | 937 |
| bar | 0 | 0 |
| `cd C && PYTHONDONTWRITEBYTECODE=1 ../../.venv-app/bin/python -m pytest -v -p no:cacheprovider coverage_test.py` (twice) | 0, 0 | <1 |

## 6. Tests (`C/coverage_test.py`, all new, all pass in both runs)

| test | group |
|---|---|
| test_middle_python_attribute_between_methods_gets_its_own_piece | middle |
| test_middle_ts_field_after_last_method_is_a_tail_and_export_line_a_between | middle |
| test_middle_test_file_is_lost_in_row_e_and_kept_in_row_g | middle |
| test_middle_tracked_conftest_is_kept_in_row_g_and_its_short_import_swept_in_h | middle |
| test_middle_plain_module_two_functions_fully_covered_to_the_last_line | middle |
| test_edge_class_with_no_methods_stays_whole_and_survives_dropping_part_3 | edge |
| test_edge_nested_class_is_split_inner_first | edge |
| test_edge_decorated_method_starts_at_its_decorator | edge |
| test_edge_bracket_only_runs_get_their_own_pieces | edge |
| test_edge_one_line_constant_under_the_floor_is_kept | edge |
| test_edge_file_over_50000_bytes_is_walked_and_windowed | edge |
| test_bad_line_held_only_by_the_unit_text_field_counts_as_lost | bad |
| test_bad_form_feed_line_separator_and_lone_cr_keep_piece_lines_equal_to_source_lines | bad |
| test_bad_syntax_error_file_is_covered_by_the_sweep | bad |
| test_bad_untracked_file_never_enters_and_empty_file_counts_zero | bad |

Command: `cd C && PYTHONDONTWRITEBYTECODE=1 ../../.venv-app/bin/python -m pytest -v -p no:cacheprovider coverage_test.py`. Both runs exit 0, both report 15 passed, and the outcome per test is the same (`RUN/logs/pytest-1.log`, `pytest-2.log`).

## 7. Test Rigor Check

Each test builds a real git repo in a temp folder and runs the app's real tree-sitter chunker through the row builders. There are no mocks. Every expected value is a line number worked out by hand from the test's source text.

| test | break it catches | expected literal | why a shallow build fails |
|---|---|---|---|
| python attribute between methods | part 2 missing | h-no3 lost `{}`, with a `between` piece on the 17-character `kind = "flat"` line | without part 2, line 7 has no piece once part 3 is dropped |
| TS field after last method | tail or part 2 dropped | exact piece list for `src/box.ts`, h-no3 lost `{}` | `export ` is cut from the head, so line 1 needs a between piece |
| test file e vs g | is_test_file on in g, or walked-only denominator | e lost not-walked lines 1 and 2, g walked `["tests/test_math.py"]`, g lost `{}` | a walked-only denominator gives e lost `{}` |
| tracked conftest | SKIP_FILENAMES on in g, or no sweep | e not-walked lines 1, 4, 5, 6; g walked/added `(["conftest.py"], [])`; h `[("sweep",1,1),("unit",4,6)]` | the walked/added check stops the outside-walker backstop from hiding the skip |
| plain module to last line | sweep stops before the last line | g min-chars line 9; h `[("sweep",9,9),("unit",1,2),("unit",5,6)]` | an off-by-one sweep leaves line 9 lost |
| class with no methods | h-no3 drops every whole class | h `[("whole-class",1,3)]`, h-no3 lost `{}` | dropping by kind, not by part, loses lines 1-3 |
| nested class | inner class not cut, wrong tail label, wrong names | piece list plus names `{(2,2):"Outer",(5,6):"Inner"}` | outer-first naming gives "Outer" for 5-6 |
| decorated method | decorators fix lost for methods | label starts at the decorator line, h-no3 lost `{}` | without the fix the method starts one line later and reads as a plain unit |
| bracket-only runs | bracket runs skipped or merged | exact panel.js list; first.ts `[("sweep",1,2),("sweep",4,4),("unit",4,4)]`; sweep names `{1:"first.ts",4:"describeTheWidgetInDetail"}` | the `mirror._tails`-style skip leaves the `});` lines lost |
| constant under the floor | 50-character floor applied to the sweep | g lost line-mismatch 3 and min-chars 1; h has sweeps on 1 and 3 | with the floor, the 23-character line 1 stays lost |
| file over 50,000 bytes | size skip back on, or header not taken off | g walked `["big.py"]`, windows `[(1,1),(2,2)]`, lost `{}` | the second window carries a name header, which must be taken off before the line compare |
| line held only by `text` | gate reads `text`, not the final text | g line-mismatch lines 1 and 3 of price.js; h sweeps 1 and 3 | the unit `text` holds whole lines and would show lost `{}` |
| \x0c,  , lone \r | wrong line splitter | g `[("unit",1,6)]`, line-mismatch lines 1-4; h `[("sweep",1,4),("unit",1,6)]`; exact sweep text | `splitlines()` splits on \x0c,   and \r and shifts every line number |
| syntax-error file | sweep skips files chunked to nothing | g min-chars lines 1 and 2; exact h unit list | skipping empty-chunk files leaves both lines lost |
| untracked, empty, dot-folder | file list from walk or disk, or empty file counted | `code_files == [".tools/run.py","app.py","empty.py"]`; walked/added `(["app.py"],[".tools/run.py"])` | a disk scan picks up the untracked file, and a walk-only list misses `.tools/run.py` |

Mutation table: `RUN/audit/mutate.py` makes each change to `coverage.py`, runs the suite, then restores the file.

| # | mutant | tests failed | caught |
|---|---|---|---|
| 1 | blank part 2 | 5 | yes |
| 2 | gate reads unit text, not final text | 8 | yes |
| 3 | denominator = walked files only | 3 | yes |
| 4 | sweep skips each file's last line | 1 | yes |
| 5 | test-file filter left on in g | 1 | yes |
| 6 | skip-by-name left on in g | 1 | yes |
| 7 | size skip back on in g | 1 | yes |
| 8 | name header not taken off | 1 | yes |
| 9 | h-no3 drops every whole class | 1 | yes |
| 10 | sweep keeps the 50-char floor | 6 | yes |
| 11 | bracket-only runs skipped in part 2 | 1 | yes |
| 12 | splitlines in the line rule | 1 | yes |
| 13 | outer class first in part 2 | 1 | yes |
| 14 | not-walked cause dropped | 2 | yes |
| 15 | no ADDED-OUTSIDE-WALKER | 1 | yes |
| 16 | whole-class copy taken after `_respan` (no copy) | 5 | yes |

All 16 were caught. Mutant 6 first survived; the conftest test then gained the walked/added check, and the rerun caught it.

## 8. Group counts

| group | tests | brief's reason count | match |
|---|---|---|---|
| middle | 5 | 5 | yes |
| edge | 6 | 6 | yes |
| bad | 4 | 4 | yes |

## 9. Open doubts

- With 40 GitHub questions, ±2 is noise. Still, h vs 6d is −6 with p 0.0312, which is beyond noise.
- Most losses trace to newly indexed test files taking top-5 slots. The owner ruling requires indexing them, which conflicts with this bar.
- In R4-python-10 and R7-python-04, whole-class, head and method pieces of one class take several top-5 slots.
- The strict byte-for-byte rule adds 12,801 sweep pieces. They exist only because app texts start mid-line, a literal reading of the brief.
- The probe pool is 99.6% test lines, so the 30/60 probe count mostly measures test-file recall.
- Change-set letters B and X have 0 questions, so they say nothing.
- Row e's 120 score reuses the saved ranks, as the brief asks. Rows g and h were scored fresh.
- Process gaps, one line each:
  - Non-test code is 553 lines, over about 500, and nothing is left to write.
  - Tests after the first passed on their first run because the code already existed. Red was shown by mutation instead.
  - The tdd skill's "confirm seams" and "stop after failing tests" steps were not done, because the brief fixed the seams and the order.
  - FALLBACK:TOOL codebase-memory→rg/Read because these lab folders are not indexed.
  - FALLBACK:APPROACH copy R/freeze vectors→read in place because R is read only. The embed settings were checked equal first.

NEXT: owner rules whether tracked test files stay in the same top-5 list as code or get a separate labelled list.
REPORT COMPLETE
