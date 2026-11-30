# REPORT qf-proto-p4-r1

STATUS: DONE (resume 2). Attempt 2 built all files. This run checked them, added 1 test, ran the Mutation Check and wrote this report.

## 1. Result
- Changed: added `TestCaseRunner` at `p4-chunking/shared/test_scorer.py:111-127`, no product code changed in this resume.
- Verified: `.venv/bin/python -m pytest -q -p no:cacheprovider` from `p4-chunking/` gave `17 passed in 0.23s`, exit 0.
- Blocker: none, 4 mutants survive, each listed in section 4 with a `DEFER` id.
- Next: round 2 lanes call `Scorer.run_cases` and `Scorer.score_repo` with each library's splitter.

## 2. Baseline numbers per repo
Source: `ai-feature-lab/p4-chunking/line-windows/output-1.md`. Repos: psf/requests `3c7baaa05ab4`, pallets/flask `49943b5a9441`. Limit 512 tokens, real `tokenizer.json`, 2 special tokens counted.

| Measure | requests: char cut / line windows | flask: char cut / line windows | `output-1.md` lines |
|---|---|---|---|
| Files, functions, functions over 512 tokens | 25, 279, 16 | 49, 406, 13 | 76, 103 |
| Rule 1: chunks over limit | 16 / 0 | 13 / 0 | 80, 107 |
| Rule 1: max tokens | 1018 / 512 | 815 / 512 | 82, 109 |
| Unsplittable single lines | 0 / 0 | 0 / 0 | 84, 111 |
| Rule 2: chunks with wrong lines | 5 / 0 | 5 / 0 | 86, 113 |
| Rule 3: function lines lost | 152 / 0 | 229 / 0 | 88, 115 |
| Rule 3: functions losing lines | 5 / 0 | 5 / 0 | 90, 117 |
| Chunks | 279 / 299 | 406 / 424 | 94, 121 |
| Median tokens | 107 / 111 | 104 / 105 | 96, 123 |
| Seconds | 0.09 / 0.58 | 0.12 / 0.75 | 98, 125 |
| 9 P4 cases passed | char cut 1/9, line windows 9/9 | same | 29-30 |

- Reproduced loss: the char cut loses 152 lines in 5 functions (requests) and 229 lines in 5 functions (flask). This matches `evidence-v2/sweep.txt:1-2` (`'function': (5, 152)`, `'function': (5, 229)`).
- The sweep counts 388 / 530 chunks because it also holds class and module chunks. The scorer measures function units only, so it counts 279 / 406.
- Fresh run in this resume: `COLUMNS=120 ../.venv/bin/python main.py` from `line-windows/`, exit 0. Its output was the same as `output-1.md` on every line except the Seconds rows (diff with seconds masked: no difference).

## 3. Tests
Command for all: `.venv/bin/python -m pytest -q -p no:cacheprovider` from `p4-chunking/`. Result: `17 passed in 0.23s`, `pytest exit 0`.

Attempt 2 lost its red output in the power cut. So the red line here is a fresh red. Each test was run alone (by node id) against one mutant that removes the behaviour it guards. The runs used a scratch copy, never the real files. Each run gave exit 1 with the line shown.

| Test | Group | Node id | Red line (mutant) |
|---|---|---|---|
| char cut loses 152 lines (requests) | middle | `shared/test_scorer.py::TestCharCutReproducesToday::test_char_cut_loses_152_function_lines_in_requests` | `AssertionError: 157 != 152` (S7) |
| char cut loses 229 lines (flask) | middle | `shared/test_scorer.py::TestCharCutReproducesToday::test_char_cut_loses_229_function_lines_in_flask` | `AssertionError: 234 != 229` (S7) |
| P4-M2 | middle | `line-windows/test_main.py::TestLineWindows::test_p4_m2_long_function_becomes_windows_covering_every_line` | `Lists differ: [(1, 8)] != [(1, 4), (5, 8)]` (L8) |
| windows touching end to start lose 0 | edge | `shared/test_scorer.py::TestScorerJudgesSplitters::test_windows_touching_end_to_start_lose_nothing` | `AssertionError: 2 != 0` (S1) |
| offsets to line triples | edge | `shared/test_scorer.py::TestOffsetsToChunks::test_character_offsets_become_line_triples` | `Lists differ: [(0, 1, 'ab\ncd'), (2, 3, 'ef\ngh'), (1, 2, 'd\nef')] != [(1, 2, 'ab\ncd'), (3, 4, 'ef\ngh'), (2, 3, 'd\nef')]` (S14) |
| P4-E1 | edge | `line-windows/test_main.py::TestLineWindows::test_p4_e1_exactly_at_the_limit_stays_one_chunk` | `Lists differ: [(1, 3), (4, 4)] != [(1, 4)]` (L1) |
| P4-E2 | edge | `line-windows/test_main.py::TestLineWindows::test_p4_e2_file_with_no_functions_is_windowed_whole` | `Lists differ: [(1, 12)] != [(1, 4), (5, 8), (9, 12)]` (L8) |
| P4-E3 | edge | `line-windows/test_main.py::TestLineWindows::test_p4_e3_module_lines_between_functions_are_windowed_without_gap` | `Lists differ: [(5, 44)] != [(5, 8), (9, 12), (13, 16), (17, 20), (21, 24)[46 chars] 44)]` (L8) |
| P4-E4 | edge | `line-windows/test_main.py::TestLineWindows::test_p4_e4_overlap_of_two_lines` | `Lists differ: [(1, 4), (5, 8)] != [(1, 4), (3, 6), (5, 8)]` (L3) |
| P4-E6 | edge | `line-windows/test_main.py::TestLineWindows::test_p4_e6_text_over_3000_characters_under_the_token_limit_stays_whole` | `AssertionError: 2332 != 3500` (L7) |
| P4-E7 | edge | `line-windows/test_main.py::TestLineWindows::test_p4_e7_the_two_special_tokens_count_against_the_limit` | `Lists differ: [(1, 5)] != [(1, 4), (5, 5)]` (S2) |
| splitter that drops a line | bad | `shared/test_scorer.py::TestScorerJudgesSplitters::test_splitter_that_drops_a_line_is_flagged` | `AssertionError: 0 != 1` (S4) |
| splitter with wrong line numbers | bad | `shared/test_scorer.py::TestScorerJudgesSplitters::test_splitter_that_reports_wrong_line_numbers_is_flagged` | `AssertionError: 0 != 2` (S5) |
| splitter with an over-limit chunk | bad | `shared/test_scorer.py::TestScorerJudgesSplitters::test_splitter_that_returns_an_over_limit_chunk_is_flagged` | `AssertionError: 1 != 0` (S3) |
| case runner fails the char cut on 8 of 9 | bad | `shared/test_scorer.py::TestCaseRunner::test_case_runner_fails_the_char_cut_on_8_of_9_rows` | `Lists differ: [('P4-M2', True), ('P4-E1', True), ('P4-E2', True), [96 chars]rue)] != [('P4-M2', False), ...` (S15) |
| P4-B1 | bad | `line-windows/test_main.py::TestLineWindows::test_p4_b1_one_line_alone_over_the_limit_becomes_its_own_window` | `Lists differ: [(1, 5)] != [(1, 2), (3, 3), (4, 5)]` (L8) |
| P4-B2 | bad | `line-windows/test_main.py::TestLineWindows::test_p4_b2_form_feed_is_not_a_line_break` | `Lists differ: [(1, 5), (6, 9), (10, 12)] != [(1, 4), (5, 8), (9, 12)]` (L6) |

The new test `TestCaseRunner` came after the Mutation Check found S15 and S16 alive. It was red against both mutants (`S15 cases always pass | exit=1`, `S16 cases ignore text | exit=1`). It was green against the real code (`1 passed in 0.01s`).

## 4. Test Rigor Check
Each test passed the "Name the Break" gate in `writing-good-tests.md`. Every expected value is a literal from `sweep.txt` or a P4-impl.md row. No test computes its expected value with the scorer or the splitter.

| Test | Break it catches | Expected literal | Why a fake or shallow build fails |
|---|---|---|---|
| 152 / 229 | partial last line counted as lost, classes taken as functions, wrong cut size, tokenizer truncation on | 152 lines in 5 functions, 229 in 5, at least 5 over the limit, max over 512 | The numbers come from a real walk of 2 pinned repos. A hard-coded return fails the other repo. |
| P4-M2 | lines dropped between windows, text from the wrong lines | windows (1,4), (5,8), text equals the file lines | One chunk per unit gives (1,8). |
| touching windows | coverage treats the window end as exclusive, a chunk at the limit counted as over | 0 lost, 0 wrong, 0 over | The `>=` mutant gives 2 over. |
| offsets | end offset taken as inclusive, trailing "\n" starts a new line, 0-based lines | (1,2,"ab\ncd"), (3,4,"ef\ngh"), (2,3,"d\nef") | Three offsets with different shapes. One wrong rule cannot pass all three. |
| P4-E1 | `<` where `<=` belongs, 3 special tokens | one window (1,4) | The `<` mutant gives (1,3), (4,4). |
| P4-E2 | fallback path left unwindowed | (1,4), (5,8), (9,12) | One chunk per unit fails. |
| P4-E3 | unit bounds ignored | 10 windows from (5,8) to (41,44) | Lines 1-4 and 45-48 are in the source, so a splitter that ignores the unit starts at line 1. |
| P4-E4 | overlap off by one, extra tail window | (1,4), (3,6), (5,8) | Overlap 1 or 3, or no final break, gives other windows. |
| P4-E6 | 3000-character cap kept | one window (1,3) of 3500 characters | The char cut keeps the range but cuts the text. |
| P4-E7 | special tokens not counted, 50-character minimum applied to windows | (1,4), (5,5), text "w w" | Without the +2, the 18 words fit in one chunk. |
| drops a line | coverage read from the range, not the text | 1 lost, 1 wrong | Range-based coverage gives 0 lost. |
| wrong line numbers | rule 2 compares rebuilt text with itself | 2 wrong, 8 lost | The self-compare always gives 0 wrong. |
| over-limit chunk | rule 1 skipped, `<` for `<=`, lone line counted as over | 1 over, max 40, honest split: 0 over, 1 unsplittable, max 32 | A lying and an honest splitter run on one input. One fixed rule cannot pass both. |
| case runner | every row marked passed, window text not checked | only P4-E1 passes, P4-E6 reason "window text is not the file's lines: 1-3" | Always-pass gives 9 True. A numbers-only check passes P4-E6. |
| P4-B1 | endless loop, long line dropped | (1,2), (3,3), (4,5), 30 words in window 2 | One chunk per unit gives (1,5). |
| P4-B2 | split on every line-break kind | (1,4), (5,8), (9,12), "\f" in window 1 | `splitlines()` gives 13 lines and shifted windows. |

### Mutation table
A scratch script copies `p4-chunking/` (no `.venv`, data linked), applies one mutant, and runs the whole suite. The real files were never changed. "Killed" means pytest exit 1.

| Id | Mutant | Result | Killed by |
|---|---|---|---|
| S1 | rule 1 `>` to `>=` | killed | touching windows |
| S2 | `count_words` without +2 | killed | P4-E7 |
| S3 | lone line counted as over | killed | over-limit chunk |
| S4 | rule 2 skipped | killed | drops a line, wrong line numbers |
| S5 | rule 2 compares rebuilt text with itself | killed | drops a line, wrong line numbers |
| S6 | coverage taken from the range | killed | 152, 229, drops a line, wrong line numbers |
| S7 | partly cut line counted as lost | killed | 152, 229 |
| S8 | classes taken as units | killed | 152, 229 |
| S9 | walker keeps `test_*.py` files | survived | none: no kept test file has a function that loses lines. `DEFER:P4-proto-walker-count` |
| S10 | `MIN_CHUNK_CHARS` 0 | survived | none: short functions lose no lines, so only the unit count moves. `DEFER:P4-proto-walker-count` |
| S11 | `MAX_CHUNK_CHARS` 2000 | killed | 152, 229 |
| S12 | tokenizer truncation on at 512 | killed | 152 |
| S13 | offsets keep the trailing "\n" | killed | offsets |
| S14 | offsets give 0-based lines | killed | offsets |
| S15 | case runner marks every row passed | survived before the new test, killed after | case runner |
| S16 | case runner ignores window text | survived before the new test, killed after | case runner |
| S17 | median takes the smallest value | survived | none: no test pins the median. `DEFER:P4-proto-median` |
| S18 | function finder returns no units | killed | 152, 229 |
| L1 | window grows while `< limit` | killed | 7 case tests |
| L2 | overlap off by one | killed | 7 case tests |
| L3 | overlap ignored | killed | P4-E4 |
| L4 | no "move forward 1 line" guard | survived | none: only an overlap of at least the window size needs it. `DEFER:P4-proto-overlap-long-line` (already in `line-windows/README.md:44`) |
| L5 | no break after the last window | killed | P4-E4 |
| L6 | `splitlines()` | killed | P4-B2 |
| L7 | window text one line off | killed | 9 case tests |
| L8 | one chunk per unit | killed | 7 case tests |

Score: 22 of 26 mutants killed (20 of 26 before the new test). The 4 survivors touch only counts that no rule uses for pass or fail (unit count, median), or a guard that no P4 row reaches.

## 5. Group counts
| Group | Brief | Actual | Brief reason | Difference |
|---|---|---|---|---|
| middle | 2 | 3 | one normal long function, one real repo run matching today's numbers | The repo run is one case on 2 repos, so it is 2 tests (152 and 229). |
| edge | 7 | 8 | the bugs live at the limit, the overlap and the paths | Added the `offsets_to_chunks` test. The brief asks `shared/` for this round-2 adapter, so it needs a test. |
| bad | 5 | 6 | inputs that break line math and splitters that lie | Added the case-runner test. The Mutation Check showed that a lying case runner passed every test. |

Total: 17 tests (brief: 14 cases).

## 6. Template checklist
Template: `ai-feature-lab/_template/PROTOTYPE-TEMPLATE.md`, sections 1-4. Section 5 is not for this lane. Paths below are under `ai-feature-lab/`.

| Item | Done | Shown at |
|---|---|---|
| 1. Lab index: folder, question, status | yes | `README.md:7-9` |
| 1. Feature README, `shared/`, candidate folder | yes | `p4-chunking/README.md`, `p4-chunking/shared/`, `p4-chunking/line-windows/` |
| 1. Feature `REPORT.md` | no, by the brief | the brief gives it to round 2 (`p4-r1-harness.md:24`) |
| 1. Candidate files: README, main.py, requirements.txt (no pins), test_main.py, output-1.md, REPORT.md | yes | `p4-chunking/line-windows/requirements.txt:1-5` and the 5 other files |
| 2. `rich` header Panel with title, subtitle, run size | yes | `line-windows/main.py:173-175`, `output-1.md:1-5` |
| 2. One class per strategy, one evaluator class, `print_results` | yes | `line-windows/main.py:45-63`, `shared/scorer.py:124`, `line-windows/main.py:90` |
| 2. Summary Table and Verdict Panel | yes | `line-windows/main.py:150-169`, `output-1.md:131-141` |
| 3.1 Before/after table, totals, regressions, fixes | yes | `line-windows/main.py:93-112`, `output-1.md:7-32` |
| 3.2 Score bars, green / yellow / red | yes | `line-windows/main.py:82-87`, same as `prototypes-ai/evals/main.py:69-75`, `output-1.md:100-101` |
| 3.3 Repeat runs | yes: "stable" | `line-windows/main.py:76-79,177-178`, `output-1.md:130` |
| 3.4 README sections in order | yes | `line-windows/README.md:3,9,18,26,36,40`, `p4-chunking/README.md:3,30,39,46,60,64` (plus a "Candidates" section at `:19`) |
| 3.5 Failure details: expected, got, reason | yes | `line-windows/main.py:114-122`, `output-1.md:33-73` |
| 4. REPORT.md: question and answer | yes | `line-windows/REPORT.md:3-7` |
| 4. Number table traced to `output-1.md` lines | yes | `line-windows/REPORT.md:9-36` |
| 4. Two-run match | yes | `line-windows/REPORT.md:38-40` |
| 4. What failed and why | yes | `line-windows/REPORT.md:42-47` |
| 4. Recommendation and next step | yes | `line-windows/REPORT.md:49-53` |

Two-run match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-1.md:130`). The fresh run in this resume printed the same line.

Plain-English check: `python3 ~/.claude/skills/ste-writing/scripts/ste_lint.py README.md p4-chunking/README.md p4-chunking/line-windows/README.md p4-chunking/line-windows/REPORT.md --mode lite`, exit 0, 0 fails. The 13 warnings kept are possessives ("model's", "today's") and 3 passive phrases that read clearly.

Code size: `shared/scorer.py` 216 lines + `line-windows/main.py` 183 lines = 399 lines, under the ~400 limit.

### What round 2 lanes must call
- Put `shared/` on `sys.path`, as at `line-windows/main.py:11`. Each library venv needs `tokenizers`, `tree-sitter`, `tree-sitter-python` and `rich`.
- Write a factory `make_splitter(count_tokens, overlap)` that returns `split(source, unit_start, unit_end, limit) -> [(start_line, end_line, text)]`. Lines are 1-based and split on "\n" only.
- A library that gives character offsets maps them with `offsets_to_chunks(source, [(start_off, end_off)])` (`shared/scorer.py:77-89`). Do not rebuild the text from line numbers, or rule 2 cannot fail.
- Cases: `Scorer(count_words, limit=18).run_cases(make_splitter)`. Repos: `Scorer(load_tokenizer(".../tokenizer.json"), limit=512).score_repo(make_splitter(count_tokens, 0), repo_dir)` (`line-windows/main.py:66-73`).
- Compare with the baseline: put `LineWindowStrategy` as "before" and the library as "after" in `STRATEGIES`.

### Proposals (template and brief gaps, no template edits)
- Template 3.4 gives fixed README sections. A feature README also needs a "Candidates" section. Proposal: allow it between "What it shows" and "Setup".
- Template 1 gives one `requirements.txt` per candidate, but round 2 needs one venv per library (`P4-libs-research.md:51`). Proposal: say that each candidate has its own `.venv` when its packages clash.
- Template 3.3 asks for 2 runs but does not say which outputs to leave out. Proposal: always leave out wall-clock time, and say so in the output.
- The brief's case list had no test for the case runner, the Mutation Check found the gap. Proposal: a brief that asks for a scorer lists "a scorer that passes every case" as a bad case.

NEXT: orchestrator launches the round-2 lanes (text-splitter, LlamaIndex CodeSplitter, Chonkie) against this scorer.
REPORT COMPLETE
