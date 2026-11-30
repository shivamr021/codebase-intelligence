# REPORT qf-proto-p4-r2-textsplit

## 1. Result
- Changed: built `p4-chunking/text-splitter/` (7 files). Wrapper at `text-splitter/main.py:30-53`, run at `:92-98`.
- Verified: 17 tests passed, exit 0. Real run stable (`output-1.md:121`). Raw 7/9, snapped 7/9.
- Blocker: none. Library fails rule 2 raw (65/45) and rule 1 snapped (6/8) (`output-1.md:130-132`).
- Next: orchestrator writes `p4-chunking/REPORT.md` once LlamaIndex and Chonkie lanes finish.

## 2. Numbers
Library installed: `semantic-text-splitter` 0.33.3 (`uv pip show`). Also tokenizers 0.23.3, tree-sitter 0.26.1, tree-sitter-python 0.25.0. Limit 512, real `tokenizer.json`, 2 special tokens counted.

| Number | Line windows (baseline) | Raw | Snapped | `text-splitter/output-1.md` line |
|---|---|---|---|---|
| 9 cases passed | 9/9 | 7/9 | 7/9 | 31-33 |
| requests: rule 1, chunks over limit | 0 | 0 | 6 | 63 |
| requests: rule 1, max tokens | 512 | 511 | 521 | 65 |
| requests: unsplittable single lines | 0 | 0 | 0 | 67 |
| requests: rule 2, chunks with wrong lines | 0 | 65 | 0 | 69 |
| requests: rule 3, function lines lost | 0 | 0 | 0 | 71 |
| requests: lines cut short | 0 | 46 | 0 | 75 |
| requests: chunks | 299 | 330 | 330 | 77 |
| requests: median tokens | 111 | 105 | 105 | 79 |
| requests: seconds | 0.63 | 0.23 | 0.27 | 81 |
| flask: rule 1, chunks over limit | 0 | 0 | 8 | 94 |
| flask: rule 1, max tokens | 512 | 511 | 536 | 96 |
| flask: unsplittable single lines | 0 | 0 | 0 | 98 |
| flask: rule 2, chunks with wrong lines | 0 | 45 | 0 | 100 |
| flask: rule 3, function lines lost | 0 | 0 | 0 | 102 |
| flask: lines cut short | 0 | 31 | 0 | 106 |
| flask: chunks | 424 | 439 | 439 | 108 |
| flask: median tokens | 105 | 102 | 103 | 110 |
| flask: seconds | 0.79 | 0.29 | 0.28 | 112 |

The baseline column matches `line-windows/REPORT.md` (299 / 424 chunks, max 512). So the shared scorer and the baseline import work from this venv.

Research "unverified" items checked:

| Item (research ref) | Checked | Evidence |
|---|---|---|
| Argument order of the constructor (`P4-libs-research.md:55`) | yes | Stub `.venv/lib/python3.11/site-packages/semantic_text_splitter/__init__.pyi:343`: `from_callback(language, callback, capacity, overlap=0, trim=True)`. Used at `main.py:48`. |
| `tree_sitter_python.language()` accepted (`:94`) | yes | All runs use it (`main.py:48`). The wrapped form `Language(tree_sitter_python.language())` is rejected with `TypeError`: "Expected a pointer for the language. Try calling `language()` on the tree-sitter language." |
| Released version, 0.33.3 or 0.33.2 (`:95`) | yes, 0.33.3 | `uv pip show semantic-text-splitter` printed `Version: 0.33.3`. |
| `chunk_indices` gives character offsets, not bytes (`:56`) | yes | Probe: after `'é é\n'` the next chunk starts at offset 4 (bytes would give 6). Test `test_non_ascii_line_before_the_unit_still_maps_to_the_right_line`. |
| Default `trim=True` drops edge whitespace (`:58`) | yes | Probe and test `test_trim_off_keeps_the_blank_line_and_the_indentation`: trim gives `(1, 1, 'def g():'), (2, 2, 'a = 1'), (4, 4, 'return a')`. |
| 2 special tokens need `from_callback` (`:59`) | yes | `from_callback` with the scorer's counter. Test `test_size_hook_counts_the_two_special_tokens`. |
| Overlap is in sizer units, not lines (`:61`) | yes, by stub | `__init__.pyi:358` documents overlap in the units of the callback. Wrapper passes 0, so P4-E4 fails (`output-1.md:38-41`). |
| A line over the limit is cut inside the line (`:62`) | yes | P4-B1 gives `[[1, 2], [3, 3], [3, 3], [4, 5]]` (`output-1.md:43-46`). |
| fastembed tokenizer passed directly (`:96`) | not checked | Not needed: the run loads `tokenizer.json` through `shared/scorer.py:117-121`. |

Extra finding: the library cuts after the indent of the next line. So a raw chunk ends with the spaces of that line, and the next chunk starts inside the line. This gives the 65 / 45 rule-2 faults. Snapping fixes rule 2, but a chunk then grows by up to 24 tokens (536 against 512).

Extra finding: with `trim=False`, a whitespace-only text gives one whitespace chunk, not zero. Probe: `chunk_indices('   \n  ')` gave `[(0, '   \n  ')]`. The empty text `''` gives `[]`. The brief's bad case says "an empty or whitespace-only unit gives no chunk". This is true for the empty unit only, so the test uses an empty unit.

## 3. Tests
Command for all rows, from `p4-chunking/`: `text-splitter/.venv/bin/python -m pytest -q -p no:cacheprovider shared text-splitter`. Final run: `17 passed in 0.31s`, exit 0 (8 in `shared/test_scorer.py`, 9 in `text-splitter/test_main.py`).

| Test | Group | Node id | First red line |
|---|---|---|---|
| offsets map to full-file lines | middle | `text-splitter/test_main.py::TestMiddle::test_offsets_inside_the_unit_map_to_full_file_lines` | `E   ModuleNotFoundError: No module named 'main'` (exit 2) |
| repo run, one row per repo per strategy | middle | `text-splitter/test_main.py::TestMiddle::test_repo_run_gives_one_row_per_repo_for_baseline_raw_and_snapped` | `E   ImportError: cannot import name 'run_all' from 'main'` |
| trim off keeps blank line and indent | edge | `text-splitter/test_main.py::TestEdge::test_trim_off_keeps_the_blank_line_and_the_indentation` | Green on first run. Red with trim=True put in: `AssertionError: Lists differ: [(1, 1, 'def g():'), (2, 2, 'a = 1'), (4, 4, 'return a')] != ...` |
| size hook counts 2 special tokens | edge | `text-splitter/test_main.py::TestEdge::test_size_hook_counts_the_two_special_tokens` | Green on first run. Red with the counter minus 2: `AssertionError: Lists differ: [(1, 4, 'def g():\n    a = 1\n\n    return a')] != ...` |
| non-ASCII line before the unit | edge | `text-splitter/test_main.py::TestEdge::test_non_ascii_line_before_the_unit_still_maps_to_the_right_line` | Green on first run. Red with byte offsets: `AssertionError: Lists differ: [(2, 3, 'f(a):\n    b = '), ...` |
| snapped start moves back | edge | `text-splitter/test_main.py::TestEdge::test_snapped_mode_moves_a_start_inside_a_line_back_to_its_line_start` | `E       TypeError: make_splitter() got an unexpected keyword argument 'snap'` |
| trim=True caught by rule 2 | bad | `text-splitter/test_main.py::TestBad::test_a_trim_on_wrapper_is_caught_by_rule_2_through_our_code_path` | `E       TypeError: make_splitter() got an unexpected keyword argument 'trim'` |
| repo counter truncation off | bad | `text-splitter/test_main.py::TestBad::test_the_repo_counter_has_truncation_off` | `ImportError while importing test module` (no `repo_counter` yet) |
| empty unit, no chunk, line lost | bad | `text-splitter/test_main.py::TestBad::test_an_empty_unit_gives_no_chunk_and_its_line_counts_as_lost` | Green on first run. Red with an invented chunk: `AssertionError: Lists differ: [(2, 2, '')] != []` |

R4 deviation: 4 tests passed on their first run. The code for test 1 already passed `trim=False`, the real counter and character offsets, and gave no chunk for empty text. For each of these 4 tests I put the bug in by hand, saw the red line above, then took the bug out and saw green. So every test has failed for its own reason at least once.

## 4. Test Rigor Check
| Test | Break it catches | Expected literal | Why a fake or shallow version cannot pass |
|---|---|---|---|
| offsets map | unit offset not added, or off by one | `[(4,5,"def f(a):\n    "), (5,6,"b = a + 1\n    "), (6,7,"c = b + 2\n    return c")]` | Line numbers and exact text are both checked. A shifted offset moves the slice. |
| repo run | modes swapped, snap ignored, baseline missing, repo row missing | `{"Line windows": (1,1,0,0,0,0), "text-splitter raw": (1,1,0,3,0,2), "text-splitter snapped": (1,1,1,0,0,0)}` | Each strategy has a different tuple, worked out by hand. |
| trim off | trim=True | `[(1,2,"def g():\n    "), (2,4,"a = 1\n\n    "), (4,4,"return a")]` | Trimmed text has no `"\n\n"` and no edge spaces. |
| size hook | counter without the 2 special tokens, or a character count | `[(1,2,"def g():\n    "), (2,4,"a = 1\n\n    return a")]` | 6 words fit a limit of 7 only without the 2 special tokens, which gives 1 chunk. |
| non-ASCII | byte offsets | `[(2,3,"def f(a):\n    "), (3,4,"b = a + 1\n    "), (4,5,"c = b + 2\n    return c")]` | 4 extra bytes on line 1 shift every slice by 4 characters. |
| snapped | start not moved back, end not moved on, flag ignored | `[(4,5,"def f(a):\n    b = a + 1"), (5,6,"    b = a + 1\n    c = b + 2"), (6,7,"    c = b + 2\n    return c")]` | Whole-line texts that share lines. The raw output differs. |
| trim=True caught | trim not passed on, or text rebuilt from lines | `(wrong_lines, lost) == (2, 3)` | Text rebuilt from lines gives 0 wrong chunks. Trim not passed on gives 0 lost lines. |
| counter | truncation at 512 | `602` | A capped counter gives 512. |
| empty unit | crash, or an invented chunk | `[]` and `(lost, max_tokens) == (1, 0)` | An invented chunk covers the line, so lost would be 0. |

Mutation table: each mutant went into `main.py` one at a time, then `text-splitter/test_main.py` ran, then the file was put back. The script and its log are in the session scratchpad, not in the lab. Bytecode was off (`PYTHONDONTWRITEBYTECODE=1`).

The first try left `__pycache__` on and gave a wrong M10 row. M9 and M10 have the same file size and were written in the same second, so Python ran stale bytecode. The table holds the second run. `cmp` showed that `main.py` was put back byte for byte.

| Mutant | Tests that fail |
|---|---|
| M1 unit offset not added | 4: offsets, non-ASCII, repo run, snapped |
| M2 unit offset off by one | 6 |
| M3 offset in UTF-8 bytes | 1: non-ASCII |
| M4 trim default True | 6 |
| M5 counter without 2 special tokens | 7 |
| M6 snapped start not moved back | 2: snapped, repo run |
| M7 snapped end not moved on | 2: snapped, repo run |
| M8 snap flag ignored | 2: snapped, repo run |
| M9 empty unit gets an invented chunk | 1: empty unit |
| M10 repo counter truncation on (cap 512) | 1: counter |
| M11 raw and snapped swapped | 1: repo run |
| M12 line overlap passed to the library as token overlap | **0, not caught** |
| M13 baseline taken out of `STRATEGIES` | 1: repo run |

M12 is not protected. Every test uses overlap 0, and the brief's case list has no overlap case. P4-E4 in `output-1.md` would change, but no test checks it. See the proposal in section 6.

## 5. Group counts
| Group | Brief | Built | Brief reason |
|---|---|---|---|
| middle | 2 | 2 | one long function inside a bigger file, and one real repo run |
| edge | 4 | 4 | bugs live at whitespace, the limit and the offset kind |
| bad | 3 | 3 | settings and inputs that hide a lie |

One difference: the "real repo run" middle test uses a one-file repo in a temp folder, not requests or flask. A hand-worked expected value needs a file small enough to work out by hand. The real repos run in `output-1.md:58-119`.

## 6. Template checklist
| Item | Done | Where |
|---|---|---|
| 1. Folder layout: README, main.py, requirements.txt (no pins), test_main.py, output-1.md, REPORT.md | yes | `text-splitter/`, plus `.gitignore` listing `.venv/` |
| 2. rich header Panel with title, subtitle, run size | yes | `main.py:193-197`, `output-1.md:1-5` |
| 2. One class per strategy, one evaluator class, `print_results` | yes | `main.py:71-89` (baseline class imported), evaluator `shared/scorer.py:124`, `main.py:101` |
| 2. Summary Table and Verdict Panel | yes | `main.py:166-183`, `output-1.md:124-137` |
| 3.1 Before/after table with delta and totals | yes | `main.py:107-125`, `output-1.md:7-35` |
| 3.2 Score bars | yes | `main.py:158-159`, `output-1.md:83-88,114-119` |
| 3.3 Repeat runs | yes | `main.py:199-200`, `output-1.md:121` |
| 3.4 README sections in order | yes | `README.md:3,14,26,37,47,51` |
| 3.5 Failure details | yes | `main.py:127-135`, `output-1.md:36-56` |
| 4. REPORT question and answer | yes | `REPORT.md:3-7` |
| 4. Number table traced to `output-1.md` | yes | `REPORT.md:9-38` |
| 4. Two-run match | yes | `REPORT.md:40-42` |
| 4. What failed and why | yes | `REPORT.md:44-51` |
| 4. Recommendation and next step | yes | `REPORT.md:53-57` |

Two-run match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-1.md:121`).

Plain-English check: `python3 ~/.claude/skills/ste-writing/scripts/ste_lint.py README.md REPORT.md --mode lite`, exit 0, 0 FAIL, 0 WARN. The lint checks the form of the text only. It cannot prove that the text is true. This report: same lint, exit 0, 0 FAIL, 5 WARN kept (2 passive phrases, 3 possessives that read clearly).

Code size: `text-splitter/main.py` has 205 lines, under the ~300 limit.

Proposals (no edits made):
- Brief gap: no case protects "pass 0 overlap to the library" (M12). Proposal: add a bad case where overlap=2 must give the same chunks as overlap=0.
- Brief wording: "an empty or whitespace-only unit gives no chunk" holds for an empty unit only. With `trim=False`, the library returns one chunk for whitespace-only text. Proposal: say "empty unit" in the case lists of the other lanes.
- Mutation check: it needs bytecode off (`PYTHONDONTWRITEBYTECODE=1`). Without it, a same-size mutant can run stale code. Proposal: add this to `writing-good-tests.md` or to the lane brief template.
- Scorer: no gap. `offsets_to_chunks` and `Scorer` scored both modes without a change.

NEXT: orchestrator merges this with the LlamaIndex and Chonkie reports into `p4-chunking/REPORT.md`.
REPORT COMPLETE
