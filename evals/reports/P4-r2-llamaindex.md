# P4-r2-llamaindex: LlamaIndex CodeSplitter prototype, round 2

## 1. Result
- Changed: built `llamaindex/` (main.py 258 lines, 9 tests, README, REPORT, output-1.md, requirements, .gitignore).
- Verified: 17/17 tests pass, exit 0; real run exit 0; 13/13 mutations killed.
- Blocker: none. CodeSplitter fails rules 1-3 in both modes; 0/9 cases (`llamaindex/output-1.md:30-31,201-203`).
- Next: orchestrator compares three candidates in `p4-chunking/REPORT.md` and README candidates table.

## 2. Numbers

Library installed (`uv pip show`): `llama-index-core` 0.14.26, `tree-sitter-language-pack` 0.13.0, `tree-sitter` 0.26.1, `tree-sitter-python` 0.25.0, `tokenizers` 0.23.3. Python 3.11.17.

Run: `llamaindex/.venv/bin/python llamaindex/main.py` from `p4-chunking/`, `COLUMNS=150`, exit 0, saved as `llamaindex/output-1.md`.

| Measure | Line windows (baseline) | LlamaIndex raw | LlamaIndex snapped | `output-1.md` line |
|---|---|---|---|---|
| 9 cases passed | 9/9 | 0/9 | 0/9 | 29-31 |
| case units whose parse raised | 0 | 9 | 9 | 29-31 |
| requests: chunks over limit (rule 1) | 0 | 0 | 3 | 131 |
| requests: max tokens | 512 | 512 | 559 | 133 |
| requests: unsplittable single lines | 0 | 0 | 0 | 135 |
| requests: chunks with wrong lines (rule 2) | 0 | 242 | 0 | 137 |
| requests: function lines lost (rule 3) | 0 | 245 | 9 | 139 |
| requests: units whose parse raised | - | 0 | 0 | 145 |
| requests: chunks | 299 | 324 | 324 | 147 |
| requests: median tokens | 111 | 105 | 105 | 149 |
| requests: seconds | 0.64 | 1.5 | 1.48 | 151 |
| flask: chunks over limit (rule 1) | 0 | 0 | 3 | 164 |
| flask: max tokens | 512 | 512 | 526 | 166 |
| flask: unsplittable single lines | 0 | 0 | 0 | 168 |
| flask: chunks with wrong lines (rule 2) | 0 | 312 | 0 | 170 |
| flask: function lines lost (rule 3) | 0 | 312 | 4 | 172 |
| flask: units whose parse raised | - | 0 | 0 | 178 |
| flask: chunks | 424 | 435 | 435 | 180 |
| flask: median tokens | 105 | 104 | 104 | 182 |
| flask: seconds | 0.81 | 1.18 | 1.25 | 184 |

The baseline chunk counts (299, 424) and 0 / 0 / 0 match round 1 (`line-windows/output-1.md:94,121,137`).

Snapped mode: rule 2 is true by construction, and the run confirms 0 wrong chunks. Rule 1 can now fail, and it fails 3 times per repo. A probe of the snapped run showed that every lost line is an empty line (`''`) between two chunks, for example `shared/data/requests/src/requests/adapters.py:694`.

Research items checked (each from `P4-libs-research.md`; its section 5 says "Nothing was run"):
- `tree-sitter-language-pack<1.0` shares a venv with the `tree-sitter`/`tree-sitter-python` that `shared/` imports: **yes**. Install exit 0, versions above; 8 scorer tests pass in this venv.
- Size is `len(tokenizer(text))`, and a sized list works as the hook: **yes**. Raw max tokens is exactly 512 on both repos (`output-1.md:133,166`); the `size_hook` test passes.
- Every chunk is stripped (`code.py:306`): **yes**. Raw wrong chunks 242 and 312; installed `code.py:306` holds `chunk.strip()`.
- A parse error at the first child raises `ValueError` (`code.py:301-315`): **yes**. Probe `")))\nx = 1"` raised `ValueError: Could not parse code with language python.`; all 9 case units raised.
- `chunk_lines` / `chunk_lines_overlap` are not read by `_chunk_node`: **yes**, by a read of installed `code.py:169-234`. New fact: `chunk_lines_overlap=0` raises a pydantic `ValidationError` (`gt=0`).
- An oversize leaf is hard-split, not dropped (`code.py:199-207,236-275`): **yes**. Raw "Lines cut short" is 3 per repo with 0 unsplittable lines (`output-1.md:143,176`).
- The other "unverified" items in section 5 (PyPI dates, text-splitter grammar objects, semantic-text-splitter version, fastembed tokenizer) are about other libraries. This lane does not depend on them and did not check them.

FALLBACK:API "pass overlap 0" → wrapper does not pass `chunk_lines_overlap` at all, because the library rejects 0 (`gt=0`) and never reads the field. The wrapper keeps the `overlap` argument and ignores it (`llamaindex/main.py:67-72`). P4-E4 is recorded as a library limit (`output-1.md:194`).

## 3. Tests

Command for every red run: `llamaindex/.venv/bin/python -m pytest -q -p no:cacheprovider llamaindex -k <name>`, run from `p4-chunking/`. Each test was written and run alone before its code (R4).

| # | Test | Group | Node id | First red line |
|---|---|---|---|---|
| 1 | chunk inside a unit maps to the full file's lines | middle | `llamaindex/test_main.py::TestOffsetMapping::test_middle_chunk_inside_a_unit_maps_to_the_full_files_lines` | `E   ModuleNotFoundError: No module named 'main'` (exit 2) |
| 2 | two chunks with the same text map to two places | edge | `llamaindex/test_main.py::TestOffsetMapping::test_edge_two_chunks_with_the_same_text_map_to_two_places` | `E   ImportError: cannot import name 'map_offsets' from 'main'` |
| 3 | chunk not found after the previous end stops with an error | bad | `llamaindex/test_main.py::TestOffsetMapping::test_bad_chunk_not_found_after_the_previous_end_stops_with_an_error` | `E       AssertionError: LookupError not raised` |
| 4 | size hook length is the scorer's count with 2 special tokens | edge | `llamaindex/test_main.py::TestSizeHook::test_edge_size_hook_length_is_the_scorers_count_with_2_special_tokens` | `E   ImportError: cannot import name 'size_hook' from 'main'` |
| 5 | unit whose parse raises is counted, lost, and the run goes on | bad | `llamaindex/test_main.py::TestLibraryFaults::test_bad_unit_whose_parse_raises_is_counted_lost_and_the_run_goes_on` | `E               ValueError: Could not parse code with language python.` |
| 6 | stripped chunk maps where its text starts, so rule 2 reports it | edge | `llamaindex/test_main.py::TestOffsetMapping::test_edge_stripped_chunk_maps_where_its_text_starts_so_rule_2_reports_it` | none: passed on its first run (`1 passed, 5 deselected`) |
| 7 | snapped mode moves a stripped start back to its line's start | edge | `llamaindex/test_main.py::TestSnappedMode::test_edge_snapped_mode_moves_a_stripped_start_back_to_its_lines_start` | `E       TypeError: make_splitter() got an unexpected keyword argument 'snap'` |
| 8 | empty unit gives no chunk and no crash | bad | `llamaindex/test_main.py::TestLibraryFaults::test_bad_empty_unit_gives_no_chunk_and_no_crash` | none: passed on its first run (`1 passed, 7 deselected`) |
| 9 | repo run writes a row per repo and mode with every rule column | middle | `llamaindex/test_main.py::TestRepoRun::test_middle_repo_run_writes_a_row_per_repo_and_mode_with_every_rule_column` | `E   ImportError: cannot import name 'score_repos' from 'main'` |

Tests 6 and 8 were green at once. The code for test 1 already kept the stripped text, and the library already returns `[]` for empty text. Mutations M12 and M13 below make each one fail, so neither test is a false positive.

Final run: `llamaindex/.venv/bin/python -m pytest -v -p no:cacheprovider shared llamaindex` from `p4-chunking/`, exit 0, `17 passed in 0.70s` (8 scorer + 9 wrapper).

## 4. Test Rigor Check

| # | Break it catches | Expected literal | Why a fake or shallow version cannot pass |
|---|---|---|---|
| 1 | unit offset not added | `[(3, 4, "def f():\n    return 1")]` | Without the offset the chunk reports lines 1-2; a hardcoded list fails tests 5 and 9. |
| 2 | each chunk searched from offset 0 | `[(0, 5), (6, 11)]` | A search from 0 gives `(0, 5)` twice. |
| 3 | `find` -1 used as an offset, or a silent search from 0 | `LookupError` matching `chunk 2 .*'b'.*offset 3` | Silent code returns offsets and raises nothing; a `ValueError` would be eaten by the parse catch. |
| 4 | hook drops the 2 special tokens | `5` for `"a b c"` | A word count gives 3; an int return has no `len`. |
| 5 | parse error kills the run, is hidden by a fallback, or is not counted | `([], 2, 1)`, then `[(4, 5, "def f():\n    return 1")]`, raised still `1` | A fallback gives chunks, a crash gives no result, a missing count gives 0. |
| 6 | wrapper rebuilds text from whole lines and hides the strip | 3 chunks, one is `"a = 1 1 1 1\n    b = 2 2 2 2"`; `wrong_lines == 2` | Rebuilt text has the indent and 0 wrong lines. |
| 7 | snap start or end not moved | indent restored on lines 2-5; `(1, 1, "a = 1; b = 2")` twice | Raw text lacks the indent; no end snap gives `"a = 1;"`. |
| 8 | phantom `""` chunk, crash on no chunks, empty counted as raised | `[]`, `[]`, raised `0` | A `[""]` piece maps to a chunk at line 2 or line 1. |
| 9 | one mode scored twice, repo skipped, `raised` or a rule column missing | full dicts for `raw` (wrong 1, lost 1) and `snapped` (wrong 0, lost 0) | The same mode twice gives equal rows; a missing key fails the dict compare. |

Mutation table. Each mutation ran on a temp copy in the scratchpad, never on the real file. The runner exited 0 both times.

| Mutation | Result | Tests that fail |
|---|---|---|
| M1 unit offset not added | KILLED | 1, 5, 9 |
| M2 search from 0 | KILLED | 2, 3 |
| M3 not-found raise removed | KILLED | 3 |
| M4 hook drops 2 special tokens | KILLED | 4, 6, 7 |
| M5 `ValueError` not caught | KILLED | 5 |
| M6 line-window fallback on parse error | KILLED | 5 |
| M7 raised not counted | KILLED | 5 |
| M8 snap start not moved | KILLED | 7, 9 |
| M9 snap end not moved | KILLED | 7 |
| M10 snap flag dropped in repo run | KILLED | 9 |
| M11 `raised` column missing | KILLED | 9 |
| M12 text rebuilt from whole lines | KILLED | 6, 9 |
| M13 phantom empty chunk | KILLED | 8 |

13 of 13 killed; 0 survived. I moved test 3 into its correct class and ran the check again; it gave the same 13 kills.

Not covered by a test: the case-raised count in `run_all` (`llamaindex/main.py:138-147`) is print code. The run shows it works: 9 raised per library mode (`output-1.md:30-31`).

## 5. Group counts

| Group | Brief | Built | Brief reason |
|---|---|---|---|
| middle | 2 | 2 (tests 1, 9) | one plain function in a bigger file; one repo run |
| edge | 4 | 4 (tests 2, 4, 6, 7) | bugs in the in-order search and in stripped text |
| bad | 3 | 3 (tests 3, 5, 8) | inputs that make the library raise or lie |

No difference. Test 9 uses a small temp repo with the word counter, not the real repos. The real repos run in `main.py` (`output-1.md:126-191`).

## 6. Template checklist

| Item | Done | Where |
|---|---|---|
| 1. Folder layout: README, main.py, requirements.txt (no pins), test_main.py, output-1.md, REPORT.md | yes | `llamaindex/` |
| 2. rich header Panel with title, subtitle, run size | yes | `llamaindex/main.py:248-250`, `output-1.md:1-5` |
| 2. One class per strategy, evaluator class, `print_results` | yes | `main.py:106-127` (baseline class loaded by path at `main.py:32-34`), `Scorer` at `shared/scorer.py:124`, `main.py:157` |
| 2. Summary Table and Verdict Panel | yes | `main.py:224-244`, `output-1.md:195-208` |
| 3.1 Before/after table with delta and totals | yes | `main.py:160-182`, `output-1.md:6-33` |
| 3.2 Score bars | yes | `main.py:214-218`, `output-1.md:153-158,186-191` |
| 3.3 Repeat runs | yes | `main.py:221-222`, `output-1.md:193` |
| 3.4 README sections in order | yes | `llamaindex/README.md:3,12,23,33,44,48` |
| 3.5 Failure details | yes | `main.py:184-192`, `output-1.md:34-125` |
| 4. REPORT question and answer | yes | `llamaindex/REPORT.md:3-7` |
| 4. Number table traced to `output-1.md` | yes | `llamaindex/REPORT.md:9-40` |
| 4. Two-run match | yes | `llamaindex/REPORT.md:42-44` |
| 4. What failed and why | yes | `llamaindex/REPORT.md:46-53` |
| 4. Recommendation and next step | yes | `llamaindex/REPORT.md:55-59` |

Two-run match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-1.md:193`).

Plain-English check: `python3 ~/.claude/skills/ste-writing/scripts/ste_lint.py README.md --mode lite` exit 0, 0 fails, 1 warn kept ("model's" is a possessive). `ste_lint.py REPORT.md --mode lite` exit 0, 0 fails, 0 warns.

Code size: `llamaindex/main.py` 258 lines, under the ~300 limit.

Proposals (I made no edits to the brief, the template or the scorer):
- The brief cites `P4-libs-research.md:48-56` for the LlamaIndex facts. Those facts are at lines 64-73; line 56 is in the text-splitter sketch. Proposal: fix the line numbers in later briefs.
- The research says to catch the `ValueError` and use the line fallback (`P4-libs-research.md:72`). The brief says no fallback. I followed the brief. Proposal: mark the research line as replaced.
- Scorer gap: `Scorer.run_cases` builds its own splitters, so it cannot report library faults such as a parse error. I counted them in my folder (`main.py:138-147`). Proposal: let `run_cases` return an optional per-case fact from the splitter.
- Case gap: the 9 P4 cases are not Python, so any parser-based library fails all of them at the parse step. They cannot tell a good code splitter from a bad one. Proposal: add a Python version of each case for round 2 libraries.
- Brief gap: the brief says "pass overlap 0", but the library rejects 0. Proposal: say "do not pass `chunk_lines_overlap`".

NEXT: orchestrator writes `p4-chunking/REPORT.md` from the three round-2 lane reports.
REPORT COMPLETE
