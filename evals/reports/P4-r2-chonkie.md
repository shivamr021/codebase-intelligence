# P4-r2-chonkie: Chonkie CodeChunker prototype, round 2

## 1. Result

- Changed: built `chonkie/` with wrapper, 9 tests, run, README and REPORT (`chonkie/main.py:35-80`, `chonkie/test_main.py:20-150`).
- Verified: 17 tests pass in `chonkie/.venv`, exit 0. All 12 mutants are caught. The two runs are stable (`chonkie/output-1.md:134`).
- Blocker: none. Chonkie raw scores 6/9 cases, rule 1 4/1, rule 2 29/21, 0 lines lost (`output-1.md:141`).
- Next: the orchestrator compares the three libraries in `p4-chunking/REPORT.md`.

## 2. Numbers

Installed (`uv pip show` in `chonkie/.venv`): chonkie 1.7.0, tree-sitter 0.26.1, tree-sitter-language-pack 1.25.2. Grammars: one `download_all()` in setup. 377 languages are in `~/.cache/tree-sitter-language-pack/v1.25.2/libs`. The timed runs use this cache. `CodeChunker.__init__` downloads only when it finds 19 or fewer grammars (`chonkie/chunker/code.py:106-108`).

| Number | Line windows (baseline) | Chonkie raw | Chonkie snapped | `chonkie/output-1.md` line |
|---|---|---|---|---|
| 9 cases passed | 9/9 | 6/9 | 6/9 | 32-34 |
| requests: rule 1, chunks over limit | 0 | 4 | 5 | 76 |
| requests: rule 1, max tokens | 512 | 533 | 533 | 78 |
| requests: unsplittable single lines | 0 | 0 | 0 | 80 |
| requests: rule 2, chunks with wrong lines | 0 | 29 | 0 | 82 |
| requests: rule 3, function lines lost | 0 | 0 | 0 | 84 |
| requests: chunks | 299 | 301 | 301 | 90 |
| requests: median tokens | 111 | 112 | 112 | 92 |
| requests: seconds | 0.6 | 0.23 | 0.24 | 94 |
| flask: rule 1, chunks over limit | 0 | 1 | 5 | 107 |
| flask: rule 1, max tokens | 512 | 516 | 524 | 109 |
| flask: unsplittable single lines | 0 | 0 | 0 | 111 |
| flask: rule 2, chunks with wrong lines | 0 | 21 | 0 | 113 |
| flask: rule 3, function lines lost | 0 | 0 | 0 | 115 |
| flask: chunks | 424 | 425 | 425 | 121 |
| flask: median tokens | 105 | 105 | 105 | 123 |
| flask: seconds | 0.78 | 0.3 | 0.31 | 125 |

The baseline column is from this run. Its numbers match the baseline's own `line-windows/REPORT.md` table, except seconds. Requests took 0.6 here and 0.58 there. Flask took 0.78 here and 0.75 there.

Snapped mode: rule 2 is true by construction. Rule 1 is not: snapping makes chunks larger, so the over-limit count goes from 4 to 5 (requests) and from 1 to 5 (flask).

Failed cases, raw and snapped (`output-1.md:39-69`):

- P4-E4: Chonkie has no line overlap. This is a library limit, and the wrapper does not fake it.
- P4-E7: Chonkie cuts inside line 4 at character 30. Chunk 2 is "w\nw w" and maps to lines 4-5.
- P4-B1: Chonkie cuts the 30-word line inside the line, so line 3 is in 3 chunks.

Research "unverified" items checked:

| Item | Result | Evidence |
|---|---|---|
| An HF `Tokenizer` object is accepted (`P4-libs-research.md:76`) | yes, but it counts without the 2 special tokens | `tokenizers.Tokenizer` maps to `TokenizersAutoTokenizer`, which encodes with `add_special_tokens=False` (`chonkie/tokenizer.py:638`). Probe: "def f(): return 1" gives 7 from Chonkie and 9 from the scorer |
| A plain counter is accepted | yes | A callable maps to `CallableAutoTokenizer`, whose `count_tokens` returns `self.tokenizer(text)` (`chonkie/tokenizer.py:684-708`). Probe: the scorer's `load_tokenizer` function gives 9. The wrapper uses this route, so the cases and the repos are sized with the scorer's own counter |
| Chonkie licence is MIT (`P4-libs-research.md:93`) | yes | `chonkie-1.7.0.dist-info/licenses/LICENSE:1` reads "MIT License" |
| Grammar download at first use (`P4-libs-research.md:99`) | yes | `code.py:106-108` calls `download_all()` when 19 or fewer grammars are cached |
| Signature `code.py:72-78`, size estimate `:156-163`, byte offsets `:185-186` | yes | Same lines in the installed 1.7.0 source |
| `chonkie[code]` needs `tree-sitter-language-pack>=1.8.0` (`P4-libs-research.md:51`) | yes, in practice | uv installed 1.25.2 with no conflict |

FALLBACK:SOURCE context7→installed library source because no context7 tool is loaded in this session. The signature check used `chonkie/chunker/code.py:72-78` in `chonkie/.venv`.

## 3. Tests

Command for each red: `chonkie/.venv/bin/python -m pytest -q -p no:cacheprovider chonkie/test_main.py` (with `-k <name>` from test 2 on), run from `p4-chunking/`, exit 1.

| # | Test | Group | Node id | First red line |
|---|---|---|---|---|
| 1 | offsets inside the unit map to full-file lines | middle | `chonkie/test_main.py::TestMiddle::test_offsets_inside_the_unit_map_to_full_file_lines` | `AssertionError: Lists differ: [] != [(4, 6, 'def f():\n    a = 1\n    return a')]` |
| 2 | byte offsets after a non-ASCII line give the right line | edge | `chonkie/test_main.py::TestEdge::test_byte_offsets_after_a_non_ascii_line_give_the_right_line` | `ImportError: cannot import name 'to_file_offsets'`. After a stub that adds bytes as characters: `AssertionError: Lists differ: [(30, 42)] != [(28, 40)]` |
| 3 | byte offset inside a multi-byte character stops with a clear error | bad | `chonkie/test_main.py::TestBad::test_byte_offset_inside_a_multi_byte_character_stops_with_a_clear_error` | `AssertionError: "byte offset 19 falls inside a multi-byte character" does not match "'utf-8' codec can't decode byte 0xc3 in position 18: unexpected end of data"` |
| 4 | a gap between two chunks shows as lost lines | bad | `chonkie/test_main.py::TestBad::test_a_gap_between_two_chunks_shows_as_lost_lines` | `TypeError: make_splitter() got an unexpected keyword argument 'build'` (the fake-library seam did not exist yet) |
| 5 | a whitespace-only unit gives no chunk, and its lines count as lost | bad | `chonkie/test_main.py::TestBad::test_a_whitespace_only_unit_gives_no_chunk_and_its_lines_count_as_lost` | no red: passed on its first run. Red proved by mutant "empty unit gets a whole-unit chunk" (section 4) |
| 6 | the chunker sizes with the scorer's own counter | edge | `chonkie/test_main.py::TestEdge::test_the_chunker_sizes_with_the_scorers_own_counter` | no red: passed on its first run (test 1 already wired the counter). Red proved by mutant "default tokenizer" |
| 7 | a chunk over the limit counts as a rule-1 failure | edge | `chonkie/test_main.py::TestEdge::test_a_chunk_over_the_limit_counts_as_a_rule_1_failure` | no red: passed on its first run. Red proved by mutant "over-limit chunks dropped" |
| 8 | snapped mode moves a start inside a line back to its line start | edge | `chonkie/test_main.py::TestEdge::test_snapped_mode_moves_a_start_inside_a_line_back_to_its_line_start` | `AssertionError: Lists differ: [(1, 2, 'cd\nef')] != [(1, 2, 'ab cd\nef gh')]` |
| 9 | the repo run gives one row per repo and mode with every rule column | middle | `chonkie/test_main.py::TestMiddle::test_the_repo_run_gives_one_row_per_repo_and_mode_with_every_rule_column` | `ImportError: cannot import name 'run_repos' from 'main'` |

Tests 5-7 did not go red first, because earlier code already had the behavior. This breaks the strict red-first order. The mutation check below shows that each of them fails when its behavior is broken.

Final run, from `p4-chunking/`: `chonkie/.venv/bin/python -m pytest -q -p no:cacheprovider shared chonkie` → `17 passed in 0.32s`, exit 0 (8 shared + 9 chonkie).

## 4. Test Rigor Check

| # | Break it catches | Expected literal | Why a fake or shallow build cannot pass |
|---|---|---|---|
| 1 | Unit start offset not added, so the chunk maps to the file header | `[(4, 6, "def f():\n    a = 1\n    return a")]` | An empty list, or offsets from 0, gives `[]` or lines 1-3 |
| 2 | Byte offsets used as character offsets | `[(28, 40)]`, then `[(4, 4, "    return s")]` | Bytes as characters give `(30, 42)`, which runs into line 5 |
| 3 | Mid-character offset decoded with "ignore"/"replace" into a wrong line | `ValueError` matching `byte offset 19 falls inside a multi-byte character` | The raw codec error has other text. "ignore" raises nothing |
| 4 | Wrapper fills a gap between chunks | chunks `[(1, 1), (3, 3)]`, `lost == 1` | Stretching or rebuilding from lines gives `lost == 0` |
| 5 | Crash on no chunks, or an invented chunk for blank lines | `chunks == []`, `lost == 2` | A whole-unit fallback chunk gives `lost == 0` |
| 6 | Chunker built with a default tokenizer | the unit text `"def f():\n    a = 1\n    return a"` is in the spy's inputs | With `"character"` the spy is never called |
| 7 | Over-limit chunks dropped, clamped or hidden | `tokens[:2] == [43, 41]`, `over_limit == 2` | Dropping them gives other tokens and `over_limit == 0` |
| 8 | Snap not applied, start only, end only, or wrong line | raw `[(1, 2, "cd\nef")]`, snapped `[(1, 2, "ab cd\nef gh")]` | Each partial snap gives a different text |
| 9 | A mode or a repo left out of the run, or a column missing | dict with raw and snapped, repos one `(1, 1, 1, 0, 0, 0, 0)` and two `(1, 2, 2, 0, 0, 0, 0)` | A missing mode, repo or key fails the dict match or raises `KeyError` |

Test 7 uses the real library. Its literals come from the library output for that input, checked by hand (13 words per dense line). A new Chonkie version can change them.

Mutation table. Script: `mutate.py` in the session scratchpad. It copies `main.py` to a scratch folder, applies one mutant and runs `chonkie/test_main.py`. Each mutant gave exit 1.

| Mutant | Exit | Tests that fail |
|---|---|---|
| unit offset not added | 1 | 1, 9, 2 |
| bytes used as characters | 1 | 2 |
| mid-character check removed, decode with errors="ignore" | 1 | 3 |
| default tokenizer ("character") | 1 | 1, 7, 6 |
| gap filled: chunk stretched to the next start | 1 | 4 |
| over-limit chunks dropped | 1 | 7 |
| empty unit gets a whole-unit chunk | 1 | 5 |
| snap start not moved | 1 | 8 |
| snap end not moved | 1 | 8 |
| snap flag ignored | 1 | 8 |
| snapped mode left out of the repo run | 1 | 9 |
| one repo only | 1 | 9 |

0 mutants survived.

## 5. Group counts

| Group | Brief | Built | Brief reason |
|---|---|---|---|
| Middle | 2 | 2 (tests 1, 9) | one long function inside a bigger file, and one real repo run |
| Edge | 4 | 4 (tests 2, 6, 7, 8) | the bugs live in byte offsets and in the size estimate |
| Bad | 3 | 3 (tests 3, 4, 5) | inputs that make offsets lie |

No difference from the brief. Test 9 uses two small temporary repos, not the real clones. The real clones run in `main.py` and land in `output-1.md`.

## 6. Template checklist

| Item | Done | Evidence |
|---|---|---|
| 1. Folder: README, main.py, requirements.txt (no pins), test_main.py, output-1.md, REPORT.md, .gitignore | yes | `chonkie/` holds all 7, `requirements.txt:1-6`, `.gitignore:1` |
| 2. rich header Panel with title, subtitle, run size | yes | `main.py:230-233`, `output-1.md:1-6` |
| 2. One class per strategy, one evaluator class, `print_results` | yes | `main.py:83-105`, evaluator `Scorer` at `shared/scorer.py:124`, `main.py:193` |
| 2. Summary Table and Verdict Panel naming the winner and its number | yes | `main.py:199-225`, `output-1.md:135-148` |
| 3.1 Before/after table with delta and totals | yes | `main.py:131-152`, `output-1.md:8-36` |
| 3.2 Score bars | yes | `main.py:189-190`, `output-1.md:96-101`, `:127-132` |
| 3.3 Repeat runs | yes | `main.py:197,235-236`, `output-1.md:134` |
| 3.4 README sections in order | yes | `README.md:3,14,27,37,47,51` |
| 3.5 Failure details: expected, got, reason | yes | `main.py:154-164`, `output-1.md:37-69` |
| 4. REPORT: question and answer | yes | `REPORT.md:3-7` |
| 4. Number table traced to `output-1.md` lines | yes | `REPORT.md:9-36` |
| 4. Two-run match | yes | `REPORT.md:38-40` |
| 4. What failed and why | yes | `REPORT.md:42-50` |
| 4. Recommendation and next step | yes | `REPORT.md:52-56` |

Two-run match: "Repeat runs: stable (run 1 = run 2, seconds excluded)" (`output-1.md:134`).

Plain-English check: `python3 ~/.claude/skills/ste-writing/scripts/ste_lint.py README.md REPORT.md --mode lite` in `chonkie/`, exit 0. README has 0 fails and 3 warns (2 possessives, 1 passive "are sized"). REPORT has 0 fails, 0 warns. The same lint on this lane report gives exit 0 with 0 fails. The lint checks form only, not truth.

Code size: `chonkie/main.py` is 241 lines, under the ~300 limit.

Not done: no row in `~/.claude/state/verification-ledger.tsv`, because the brief limits writes to `chonkie/` and this report.

Proposals (no edits made):

- Scorer gap: `run_cases` gives "windows differ from the row" first, so it never shows that a raw chunk also has wrong text (for example P4-B1). Proposal: print both reasons when both are true.
- Brief gap: the brief puts "the chunker uses the scorer's tokenizer" in the edge group, but an earlier test can already make it pass. Proposal: a brief that lists wiring tests says which one comes first, or accepts a mutation as the red.
- Template gap: the template does not say how a library with two modes (raw, snapped) fills the before/after table. This lane added a "Snapped" column beside "Delta". Proposal: allow extra mode columns after the delta.
- Research gap: `P4-libs-research.md:76` says an HF `Tokenizer` "is assumed to work". It works but drops the 2 special tokens. Proposal: P4 libraries take a plain counter function when they accept one.

NEXT: orchestrator compares Chonkie with text-splitter and LlamaIndex CodeSplitter in `p4-chunking/REPORT.md`.
REPORT COMPLETE
