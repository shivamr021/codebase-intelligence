# REPORT qf-proto-p4-r3b (P4 round 3, restart)

STATUS: DONE

## 0. Experiment proposal (experiment-protocol, written before the first measured run)

Owner ruling 3 (2026-11-19): this section is the proposal; the owner's go on the fixed plan counts as approval.

- Tier: 0 (probe). Claim: "which splitter keeps rules 1-3 on real app units in each language?" The result picks the round-4 top 2. It is not a published claim.
- Hypothesis: our line-window splitter keeps 0 / 0 / 0 on rules 1-3 in all 4 languages. Each library breaks at least one rule in at least one language.
- Unit of analysis: one app unit over 512 tokens (a `_chunk_by_ast` unit), grouped by language.
- Measures, fixed now: rules 1-3 (chunks over limit, chunks with wrong lines, unit lines lost); 9 real-code twins passed per language; repeated lines across units; ID collisions (final chunks sharing `file:name:start_line`); windows without the unit name (first window not counted); units the library raised on; chunk count; seconds (not compared).
- Corpus, fixed now: requests 3c7baaa05ab4, flask 49943b5a9441, Chart.js 56682e54a082, zod e32e08836e45, excalidraw 894589f39979 (`shared/fetch_corpus.sh:20-24`). The unit lists were built once by `shared/units.py` at app 5667733, `MAX_FILES` 5000.
- Tokenizer: Qdrant/bge-small-en-v1.5-onnx-Q at aa8f8b060edb00e03bfdd08813a2949946c8ba55, sha256 d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66.
- Runs: 2 full runs per candidate in its own venv, compared with seconds left out. "stable" only when every output matches.
- Gates: run dir `shared/data/runs/20261119-121905-p4-r3b-languages` (`new_run_dir.py`, exit 0). `stimulus_diff.py` over the 4 arms: only `splitter` (each `main.py`) may differ; units, tokenizer, cases, scorer, limit and run count must be identical. Result: `GATE PASS`, exit 0. It is re-run after the last `main.py` edit, before the measured runs.

## 1. Result

- Changed: shared units/scorer, 36 real-code twins, language hand-off in 4 `main.py`, round-3 reports (`p4-chunking/REPORT.md`, round 3).
- Verified: 4 suites pass (32/12/12/13, exit 0); 4 runs stable (`line-windows/output-r3.md:285`).
- Blocker: none; only line windows keep 0/0/0 on rules 1-3 in all 4 languages.
- Next: round 4 on line windows and text-splitter snapped; grammar packages need `requirements.txt` lines.

## 2. Corpus

App: `/home/anshu0312/worktrees/codebase-intelligence` at 5667733587d5. Units by `shared/units.py` through the app's `walk_repo` and `_chunk_by_ast`, `MAX_FILES` raised to 5000 inside the units.py process only (recorded as `max_files: 5000` in every `shared/data/units-*.json`). `.tsx` uses the TSX grammar in that process only (mirror of the approved app fix).

| Repo | Commit | Language | Indexed files | Units | Units over 512 |
|---|---|---|---|---|---|
| psf/requests | 3c7baaa05ab4 | python | 25 | 334 | 29 |
| pallets/flask | 49943b5a9441 | python | 49 | 459 | 33 |
| chartjs/Chart.js | 56682e54a082 | javascript / typescript / tsx | 735 | 1126 / 300 / 4 | 65 / 10 / 0 |
| colinhacks/zod | e32e08836e45 | typescript / tsx | 305 | 1905 / 89 | 185 / 11 |
| excalidraw/excalidraw | 894589f39979 | tsx / typescript / javascript | 639 | 4364 / 3197 / 67 | 465 / 279 / 6 |

Per language (pooled): python 793 units, 62 over; javascript 1193, 71; typescript 5402, 474; tsx 4457, 476. Every language is far above the 10-unit floor (`line-windows/output-r3.md:43,113,183,252`). Pins: `shared/fetch_corpus.sh:20-24`, last run exit 0.

Tokenizer: fastembed 0.9.1 loads `BAAI/bge-small-en-v1.5` from HF repo `Qdrant/bge-small-en-v1.5-onnx-Q` (fastembed `onnx_embedding.py:77`). Pinned revision aa8f8b060edb00e03bfdd08813a2949946c8ba55, `tokenizer.json` sha256 d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66 (`sha256sum --check` in `fetch_corpus.sh`, exit 0). Same bytes as round 2's tokenizer.

FALLBACK:SOURCE tokenizer.json only → tokenizer.json + tokenizer_config.json + special_tokens_map.json + config.json because fastembed's own `load_tokenizer` (`preprocessor_utils.py:74`) needs all 4 to run the comparison; same pinned revision, same repo.

50-unit comparison: `.venv-app/bin/python shared/units.py --compare shared/data/units-{requests,flask,chartjs,zod,excalidraw}.json --sample 50` → `{"sampled": 50, "differ": 0, "differing": [], "app_truncation_max_length": 512, "sampled_over_truncation": 4}`, exit 0. Our counter (no truncation) matches fastembed on all 50; the app's embedder truncates at 512, and 4 of the 50 are over that.

TSX ERROR counts (`.tsx` files with an ERROR node; `units-*.json` `tsx_error_files`):

| Repo | .tsx files | TypeScript grammar (app today) | TSX grammar |
|---|---|---|---|
| chartjs | 3 | 3 | 0 |
| zod | 34 | 32 | 0 |
| excalidraw | 319 | 297 | 3 |
| total | 356 | 332 | 3 |

## 3. Per-language tables per splitter

Full tables with a source line for every number:
- line windows: `p4-chunking/line-windows/REPORT.md`, "Round 3" (traced to `line-windows/output-r3.md`).
- text-splitter: `p4-chunking/text-splitter/REPORT.md`, "Round 3".
- Chonkie: `p4-chunking/chonkie/REPORT.md`, "Round 3".
- LlamaIndex: `p4-chunking/llamaindex/REPORT.md`, "Round 3".
- All side by side, one table per language: `p4-chunking/REPORT.md`, "Round 3".

Rules 1-3 summed over the 4 languages (over / wrong / lost), from those tables:

| Splitter | python | javascript | typescript | tsx | Twins (of 36) |
|---|---|---|---|---|---|
| line windows | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 36 |
| text-splitter raw | 0/369/0 | 0/520/0 | 0/3730/0 | 0/4574/0 | 20 |
| text-splitter snapped | 43/0/0 | 52/0/0 | 224/0/0 | 325/0/0 | 20 |
| Chonkie raw | 25/232/0 | 37/284/0 | 193/1251/0 | 144/1813/0 | 21 |
| Chonkie snapped | 39/0/0 | 51/0/0 | 252/0/0 | 253/0/0 | 21 |
| LlamaIndex raw | 0/330/465 | 0/543/738 | 0/4222/5593 | 0/5484/9057 | 20 |
| LlamaIndex snapped | 13/0/156 | 19/0/435 | 85/0/4037 | 137/0/7140 | 20 |

Verdict lines: `text-splitter/output-r3.md:311`, `chonkie/output-r3.md:306`, `llamaindex/output-r3.md:313`.

2-run match, per candidate, each run in its own venv, stderr empty (`shared/data/runs/20261119-121905-p4-r3b-languages/*.stderr`, 0 bytes):

| Candidate | Command | Exit, time | Match line |
|---|---|---|---|
| line windows | `.venv/bin/python line-windows/main.py --r3 > line-windows/output-r3.md` | 0, 59 s | `line-windows/output-r3.md:285` "Repeat runs: stable (run 1 = run 2, seconds excluded)" |
| text-splitter | `text-splitter/.venv/bin/python text-splitter/main.py --r3 > text-splitter/output-r3.md` | 0, 129 s | `text-splitter/output-r3.md:297` same line |
| Chonkie | `chonkie/.venv/bin/python chonkie/main.py --r3 > chonkie/output-r3.md` | 0, 82 s | `chonkie/output-r3.md:294` same line |
| LlamaIndex | `llamaindex/.venv/bin/python llamaindex/main.py --r3 > llamaindex/output-r3.md` | 0, 129 s | `llamaindex/output-r3.md:299` same line |

Gate re-check after the runs: `sha256sum --check --quiet shared/data/runs/20261119-121905-p4-r3b-languages/inputs.sha256` → exit 0 (scorer, cases, unit lists unchanged since the gate).

Other FALLBACKs and gaps:
- FALLBACK:INSTALL requirements.txt → `uv pip install` into each venv because `requirements.txt` is not in the write list: text-splitter `tree-sitter-javascript` 0.25.0 + `tree-sitter-typescript` 0.23.2; Chonkie `tree-sitter-language-pack` 1.25.2; LlamaIndex `tree-sitter-language-pack` 0.13.0.
- New non-test code: about 454 lines (scorer +257, units 157, mains +40), under the 500 stop.

## 4. Tests

Command for each suite, run from `p4-chunking/` with `PYTHONDONTWRITEBYTECODE=1`:
- `.venv/bin/python -m pytest -q -p no:cacheprovider` → `32 passed in 1.03s`, exit 0 (shared + line-windows).
- `text-splitter/.venv/bin/python -m pytest -q -p no:cacheprovider text-splitter/test_main.py` → `12 passed`, exit 0.
- `chonkie/.venv/bin/python -m pytest -q -p no:cacheprovider chonkie/test_main.py` → `12 passed`, exit 0.
- `llamaindex/.venv/bin/python -m pytest -q -p no:cacheprovider llamaindex/test_main.py` → `13 passed`, exit 0.

New round-3 tests (node id `file::Class::test`). "First red line" is the first failing line seen before the code existed.

| # | Node id | Group | First red line |
|---|---|---|---|
| 1 | `shared/test_scorer.py::TestUnitsFromTheApp::test_python_units_are_what_the_app_emits` | middle | `units.py exit 2: ... can't open file '.../shared/units.py': [Errno 2] No such file or directory` |
| 2 | `shared/test_scorer.py::TestUnitsFromTheApp::test_tsx_unit_is_cut_by_the_tsx_grammar_not_the_typescript_one` | edge | `First differing element 0: ('ui/panel.tsx', 'typescript', 'function_declaration', 'Panel', 1, 12)` |
| 3 | `shared/test_scorer.py::TestUnitsFromTheApp::test_two_anonymous_arrows_on_one_jsx_line_stay_two_units` | edge | `Lists differ: [] != [('src/pair.jsx', 'javascript', 'arrow_fun...` (my fixture: arrows were 46 chars, under the app's 50-char minimum). After the fixture fix it passed with no code change. |
| 4 | `shared/test_scorer.py::TestUnitsFromTheApp::test_max_files_override_reaches_the_app_walker_and_is_recorded` | edge | none: green on its first run, because I had written the override in step 1 before this test. Proven by mutant U4. |
| 5 | `shared/test_scorer.py::TestUnitsFromTheApp::test_tokenizer_compare_flags_a_unit_whose_count_differs_from_fastembed` | bad | `units.py: error: unrecognized arguments: --compare /tmp/tmpc9m9pqwj/units.json` |
| 6 | `shared/test_scorer.py::TestLanguageNumbers::test_class_and_method_windows_repeat_the_method_lines` | edge | `ImportError: cannot import name 'WrongCommit' from 'scorer'` |
| 7 | `shared/test_scorer.py::TestLanguageNumbers::test_unit_exactly_at_the_limit_is_stored_whole_not_windowed` | edge | added after the Mutation Check; red only under mutant S11 (`>=` for `>`) |
| 8 | `shared/test_scorer.py::TestLanguageNumbers::test_two_anonymous_arrows_on_one_line_collide` | edge | same ImportError as #6 (written in the same step) |
| 9 | `shared/test_scorer.py::TestLanguageNumbers::test_splitter_that_drops_the_name_from_every_window_is_flagged` | bad | same ImportError; then `Tuples differ: (1, 2) != (3, 2)`: my literal was wrong (only line 1 held the name); fixture fixed |
| 10 | `shared/test_scorer.py::TestLanguageNumbers::test_unit_list_from_another_app_commit_is_refused` | bad | same ImportError as #6 |
| 11 | `shared/test_scorer.py::TestCorpusLoader::test_units_are_grouped_by_language_and_kept_apart_per_repo` | edge | `ImportError: cannot import name 'load_corpus' from 'scorer'` |
| 12 | `shared/test_scorer.py::TestRealCodeTwins::test_twin_literals_still_match_their_text_and_the_pinned_tokenizer` | edge | `ImportError: cannot import name 'run_twins' from 'scorer'` |
| 13 | `shared/test_scorer.py::TestRealCodeTwins::test_twin_runner_passes_the_char_cut_only_on_the_e1_twins` | bad | same ImportError as #12 |
| 14 | `line-windows/test_main.py::TestLineWindowsOnRealCode::test_all_9_twins_pass_in_each_of_the_4_languages` | middle + edge + bad (36 twins) | `('P4-M2-python', False, 'splitter raised [...]` (TypeError: no `language` argument) |
| 15 | `line-windows/test_main.py::TestLineWindowsOnRealCode::test_windows_do_not_depend_on_the_language` | edge | `TypeError` as #14; then a test bug (a lambda stored on the class bound `self`), fixed with `staticmethod` |
| 16 | `text-splitter/test_main.py::TestRound3Language::test_each_language_gets_a_grammar_that_parses_its_code` | edge | `ImportError: cannot import name 'grammar' from 'main'` |
| 17 | `text-splitter/test_main.py::TestRound3Language::test_make_splitter_hands_the_library_the_units_grammar` | edge | `TypeError: make_splitter() got an unexpected keyword argument 'language'` |
| 18 | `text-splitter/test_main.py::TestRound3Language::test_every_library_strategy_passes_the_language_on` | edge | added after the Mutation Check; red only under mutant T4 |
| 19 | `chonkie/test_main.py::TestRound3Language::test_each_language_maps_to_a_grammar_name_that_parses_its_code` | edge | `ImportError: cannot import name 'language_name' from 'main'` |
| 20 | `chonkie/test_main.py::TestRound3Language::test_make_splitter_builds_chonkie_with_the_units_language` | edge | `TypeError: make_splitter() got an unexpected keyword argument 'language'` |
| 21 | `chonkie/test_main.py::TestRound3Language::test_every_library_strategy_passes_the_language_on` | edge | added after the Mutation Check; red only under mutant C4 |
| 22 | `llamaindex/test_main.py::TestRound3Language::test_each_language_maps_to_a_grammar_name_that_parses_its_code` | edge | `ImportError: cannot import name 'language_name' from 'main'` |
| 23 | `llamaindex/test_main.py::TestRound3Language::test_tsx_unit_is_split_with_the_tsx_grammar_not_python` | edge | `TypeError: make_splitter() got an unexpected keyword argument 'language'` |
| 24 | `llamaindex/test_main.py::TestRound3Language::test_every_library_strategy_passes_the_language_on` | edge | added after the Mutation Check; red only under mutant L4 |
| 25 | `llamaindex/test_main.py::TestRound3Language::test_codesplitter_is_built_with_the_units_language` | edge | added after the Mutation Check; red only under mutant L1 |

Process gaps, said plainly:
- "One test at a time" was broken 4 times: #6/#8/#9/#10, #12/#13, #14/#15 and each candidate's first 2 tests were written together, then run together red.
- #3 and #4 never failed against missing code. #3 failed only on my own fixture; #4 passed at once because the code came first. Both are proven by mutants (U5, U4).

## 5. Test Rigor Check

| # | Break it catches | Expected literal | Why a fake or shallow version fails |
|---|---|---|---|
| 1 | own walk instead of the app's; classes skipped; 50-char minimum lost; special tokens left out | 3 units (class 1-6, hello 2-3, bye 5-6), bye 18 tokens, 1 file, commit starts `5667733` | a hardcoded list fails on `test_greeter.py` (walker skips it) and on the 18 (hand-counted wordpieces + 2) |
| 2 | `.tsx` parsed with the TypeScript grammar | Box 14-18, render 15-17, no anonymous 9-10; error files 1 / 0 | the TS grammar gives 14-17 and 15-16 (probe), so the app's own path fails |
| 3 | units deduped by `file:name:start_line` | 2 identical anonymous rows | a dict keyed by the ID keeps 1 (mutant U5 killed) |
| 4 | `MAX_FILES` set after config import | 2 files, `max_files` 2 | the app's default 500 walks 3 files (mutant U4 killed) |
| 5 | comparison reads its own stored counts | 3 sampled, 1 differs, `greeter.py:bye:5` | a self-compare gives 0 differ (mutant U6 killed) |
| 6 | repeats counted per unit; small unit left out of final chunks; first window counted | repeated 4, no-name 2, chunks 4, collisions 0 | each of S1, S2, S5, S12 changes one of the literals |
| 7 | `>=` for `>` at the limit | 1 chunk, 0 units over | the mutant windows the unit: 3 chunks |
| 8 | ID key without start line; collisions summed wrong | 2 collisions, 3 chunks | S3 (n-1) gives 1 |
| 9 | name check reads the unit, not the window | honest 0 / 0; liar 3 wrong, 2 no-name | S4 and S12 change the liar's numbers |
| 10 | unit list from another app commit used | `WrongCommit` raised | S6 (check removed) passes silently |
| 11 | tsx filed under typescript; same path in 2 repos merged | 2 typescript files with different text, 1 tsx | S10 (no repo prefix) merges the sources |
| 12 | twin text edited without its literals; tokenizer swapped; form feed lost | 36 sha256 and line_tokens lists; 4 B2 twins hold `\f` | any edit to a twin line or to the tokenizer changes a hash or a count |
| 13 | runner passes everything; text not checked; other languages run | only `P4-E1-typescript` passes; E6 reason `1-3` | S7 (no language filter) gives 36 rows; S8 (no text check) passes E6 |
| 14 | special tokens, overlap, `<=`, long line, form feed, twin limit | 0 failing twins in each language | W1, W2, S9 each fail a twin |
| 15 | splitter branches on language | windows (1,4), (5,8) for all 4 names | — (design proof, no mutant: the splitter has no language branch to mutate) |
| 16, 19, 22 | tsx mapped to the TS grammar; all mapped to python; unknown name falls back | no ERROR per language snippet; TS grammar errors on TSX; `KeyError` for `ruby` | T2/T3, C2/C3, L2/L3 killed |
| 17, 20, 25 | library built with Python whatever the language | spy sees a grammar that parses TSX / `["tsx"]` | T1, C1, L1 killed |
| 18, 21, 24 | a mode's factory drops its language | `["tsx", "tsx"]` | T4, C4, L4 killed |
| 23 | TSX parse path raises on valid TSX | raised 0, chunks reach 1 to 12 | does NOT catch a Python grammar (L1 survived it; #25 added) |

Mutation table (`/tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab/b5332e4f-bbe9-4f83-b19d-bb896f8cde3e/scratchpad/mutate.py`: apply one mutant, run its suites, restore). First round: `/tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab/b5332e4f-bbe9-4f83-b19d-bb896f8cde3e/scratchpad/mutants.tsv` (S1 not applied, then S11, U2, T4, C4, L1, L4 survived). Final round after the fixes: `python3 /tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab/b5332e4f-bbe9-4f83-b19d-bb896f8cde3e/scratchpad/mutate.py > /tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab/b5332e4f-bbe9-4f83-b19d-bb896f8cde3e/scratchpad/mutants-final.tsv` → exit 0, `34 KILLED`; restore check `sha256sum --check --quiet /tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab/b5332e4f-bbe9-4f83-b19d-bb896f8cde3e/scratchpad/pre-mut.sha` → exit 0.

| Id | File | Mutant | Result | Killed by |
|---|---|---|---|---|
| S1 | scorer.py | repeated `> 1` → `>= 1` | first try not applied (pattern missed); fixed pattern, killed | #6 |
| S2 | scorer.py | ID key without start line | killed | #6 |
| S3 | scorer.py | collisions `n` → `n - 1` | killed | #8 |
| S4 | scorer.py | no-name over all windows | killed | #9 |
| S5 | scorer.py | under-limit units not in final chunks | killed | #6 |
| S6 | scorer.py | commit check removed | killed | #10 |
| S7 | scorer.py | twin language filter removed | killed | #13 |
| S8 | scorer.py | twin text check removed | killed | #13 |
| S9 | scorer.py | twin limit → 512 | killed | #14 |
| S10 | scorer.py | source key without repo | killed | #11 |
| S11 | scorer.py | `> limit` → `>= limit` | survived, then killed after #7 was added | #7 |
| S12 | scorer.py | no-name test inverted | killed | #6 |
| U1 | units.py | `.tsx` not given the tsx language | killed | #2 |
| U2 | units.py | error counts from swapped grammars | first try survived as an equivalent mutant (it swapped the key too); rewritten, killed | #2 |
| U3 | units.py | special tokens left out | killed | #1 |
| U4 | units.py | `MAX_FILES` env line removed | killed | #4 |
| U5 | units.py | units deduped by ID key | killed | #3 |
| U6 | units.py | compare reads stored counts | killed | #5 |
| U7 | units.py | node types in reverse order | killed | #1 |
| U8 | units.py | app commit taken from the repo | killed | #1 |
| T1-T4 | text-splitter/main.py | Python grammar; tsx→TS; unknown→Python; snapped drops language | T1-T3 killed; T4 survived, then killed after #18 | #17, #16, #16, #18 |
| C1-C4 | chonkie/main.py | same 4 | C1-C3 killed; C4 survived, then killed after #21 | #20, #19, #19, #21 |
| L1-L4 | llamaindex/main.py | same 4 | L1 and L4 survived, then killed after #25 and #24; L2-L3 killed | #25, #22, #22, #24 |
| W1 | line-windows/main.py | special tokens not counted | killed | `test_p4_e7_the_two_special_tokens_count_against_the_limit` |
| W2 | line-windows/main.py | `splitlines()` | killed | `test_p4_b2_form_feed_is_not_a_line_break` |

Final state: 34 mutants, 34 killed. S11, T4, C4, L1, L4 needed a new test; S1 and U2 needed a fixed mutant.

## 6. Group counts

| Group | Brief asks | Built | Reason (brief) | Difference |
|---|---|---|---|---|
| middle | 4 | 4 twins (P4-M2 × 4 languages) + test #1 | one normal long unit per language | +1: test #1 checks the app's own units on normal code |
| edge | ≥24 | 24 twins (E1, E2, E3, E4, E6, E7 × 4) + repeated lines (#6) + ID collision (#3, #8) + TS-cut tsx unit (#2) + 14 more (#4, #7, #11, #12, #15-#25 minus bad) | limit, overlap, nesting, parse path | above the floor; the extra edge tests guard the language hand-off in each candidate |
| bad | ≥8 | 8 twins (B1, B2 × 4) + wrong commit (#10) + name-dropping splitter (#9) + compare (#5) + pass-all runner (#13) | inputs that break line math, splitters that lie | +4: the template asks for "a scorer that passes every case" (#13), and the tokenizer check needs a lie to catch (#5) |

The twins are checked by `run_twins` inside test #14 (line windows must pass all 36) and are run for every candidate in `output-r3.md`.

## 7. Template checklist (sections 1-4)

| Item | Done | Where |
|---|---|---|
| 1. Folder layout: shared scorer and cases, one folder per candidate | yes | `shared/scorer.py`, `shared/cases.json`, `shared/units.py` |
| 1. `output-*.md` a saved real run, as printed | yes | `*/output-r3.md` |
| 1. `requirements.txt` one package per line | no | the new grammar packages were installed in `text-splitter/.venv`, but `requirements.txt` is not in this brief's write list. Proposal: add `tree-sitter-javascript`, `tree-sitter-typescript` there; `.venv-app` needs its own list. |
| 2. rich header Panel with run size | yes | `scorer.py` `main_r3` ("2 runs × N strategies × 4 languages × ...") |
| 2. One class per strategy, one evaluator, `print_results` | partly | strategies stay classes in each `main.py`; the round-3 evaluator and printer are shared (`score_language`, `print_r3` in `scorer.py`) so all 4 candidates print the same tables |
| 2. Summary Table and Verdict Panel | yes | `print_r3`, end of every `output-r3.md` |
| 3.1 Before/after table with delta and totals | yes | per language in each `output-r3.md` |
| 3.2 Score bars | yes | "over-limit units losing no line" bar per strategy per language |
| 3.3 Repeat runs, seconds excluded | yes | `r3_without_seconds`; "Repeat runs:" line in each `output-r3.md` |
| 3.4 README sections in order, plus Candidates | yes | `p4-chunking/README.md` |
| 3.5 Failure details | yes | "Failure Details (<language>)" in each `output-r3.md` |
| 4. REPORT.md: question, numbers traced to output lines, runs matched, failures, recommendation | yes | each candidate `REPORT.md` round-3 section, `p4-chunking/REPORT.md` |
| 4. "a scorer that passes every case" is a bad case | yes | test #13 |

Proposals (not template edits):
- Twin rows reuse the word cases' titles ("18 words = limit", "30 words"). For twins they should say "line tokens". Cosmetic; it changes no number.
- The template names `output-1.md`; round files need a rule such as `output-r<N>.md`.

NEXT: owner picks the round-4 top 2 (recommended: line windows and text-splitter snapped).
REPORT COMPLETE
