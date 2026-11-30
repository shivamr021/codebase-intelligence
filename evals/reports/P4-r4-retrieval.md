# P4 round 4: does splitting help search find the right code?

Root: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/`. Run dir: `shared/data/runs/20261119-131748-p4-r4-retrieval-nonet` (called RD below).

## 0. Proposal (experiment-protocol, tier 0)

- Tier 0 (probe). The claim stays inside this lab report.
- Hypothesis: for answers past a unit's first 512 tokens, the splitter arms reach the top 5 more often than the baseline. For answers inside the first 512 tokens, they do no worse.
- Measure: hit@1, hit@5 and MRR@10 per language, split into inside and past 512. The hit rule is the brief's: a chunk from the answer's file whose lines overlap the answer span.
- Arms: `baseline`, `line-windows`, `line-windows+name`, `text-splitter-snapped`. Only the chunk file differs.
- The `stimulus_diff.py --manifest RD/manifest.json` gate passed with exit 0: `"allowed_diff": ["chunks"], "violations": []`.
- Fixed inputs:
  - `queries.json`, frozen before any arm ran. Its sum is in `RD/queries.sha256` and every run checks it.
  - Unit lists, tokenizer, model, `retrieval.py`, limit 512, top 10 and `EMBED_THREADS` 4.
- Runs: 2 per arm into `RD/run-1/` and `RD/run-2/`. Raw files are write-once.
- Approval: the brief fixes arms, measure and runs. The owner's go of 2026-11-19 covered the reruns.
- Proposal file: `RD/PROPOSAL.md`.

## 1. Result

- The baseline scores best: hit@5 is 56/80, against 47 (line-windows), 53 (+name) and 48 (text-splitter).
- The brief's hit rule credits the baseline's whole unit line range, even text cut off at 512 tokens.
- The name header helps the windows: hit@5 rises from 47 to 53, and javascript MRR from 0.544 to 0.627.
- The app's ID key drops 5596 text-splitter chunks, because snapped windows share start lines.

## 2. Queries, model, app

- Queries: 80 in total, 20 per language (python, javascript, typescript, tsx). Each language has 10 inside and 10 past 512.
  - Seed 20261119; sha256 `3b18c8cfcfac080516eb94a731b7ceaf6da54987c9b8d9aee6276bb38f0422d6`.
  - Written from code only before any arm ran: 0 questions copy more than one answer identifier.
- Model: `Qdrant/bge-small-en-v1.5-onnx-Q` revision `aa8f8b060edb00e03bfdd08813a2949946c8ba55`.
  - `model_optimized.onnx` sha256 is `51f1bd0addd6e859e42c2c8021a5e5461385bb676a649f4b269aa445449f2431`.
  - `tokenizer.json` sha256 is `d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66`, the same bytes as round 3.
- App HEAD: `8626c8b64d69`. Every run JSON records `"app_head": "8626c8b64d69"`.
  - The unit lists were built at `5667733587d5`. Re-run at 8626c8b, units.py gives the same units in all 5 repos.
  - `baseline_chunks` re-checks this on every write and raises `GateFail` on any drift.
- Network: every run JSON has `"network_calls": 0`, both runs of all 4 arms.

## 3. Scores per language (hit@1 / hit@5 / MRR@10), from `RD/all-arms.md`

| Language | Arm | inside 512 (n=10) | past 512 (n=10) | all (n=20) | line |
|---|---|---|---|---|---|
| python | baseline | 4 / 8 / 0.570 | 5 / 8 / 0.660 | 9 / 16 / 0.615 | 45 |
| python | line-windows | 3 / 7 / 0.483 | 1 / 8 / 0.342 | 4 / 15 / 0.412 | 47 |
| python | line-windows+name | 3 / 8 / 0.493 | 1 / 9 / 0.357 | 4 / 17 / 0.425 | 49 |
| python | text-splitter-snapped | 3 / 8 / 0.512 | 3 / 6 / 0.448 | 6 / 14 / 0.480 | 51 |
| javascript | baseline | 4 / 8 / 0.540 | 5 / 6 / 0.579 | 9 / 14 / 0.560 | 121 |
| javascript | line-windows | 5 / 7 / 0.570 | 4 / 6 / 0.517 | 9 / 13 / 0.544 | 123 |
| javascript | line-windows+name | 5 / 7 / 0.570 | 6 / 7 / 0.683 | 11 / 14 / 0.627 | 125 |
| javascript | text-splitter-snapped | 4 / 5 / 0.433 | 2 / 6 / 0.398 | 6 / 11 / 0.415 | 127 |
| typescript | baseline | 5 / 7 / 0.562 | 3 / 7 / 0.489 | 8 / 14 / 0.525 | 215 |
| typescript | line-windows | 5 / 5 / 0.514 | 2 / 3 / 0.237 | 7 / 8 / 0.375 | 217 |
| typescript | line-windows+name | 3 / 5 / 0.417 | 2 / 6 / 0.368 | 5 / 11 / 0.392 | 219 |
| typescript | text-splitter-snapped | 3 / 7 / 0.432 | 2 / 6 / 0.342 | 5 / 13 / 0.387 | 221 |
| tsx | baseline | 3 / 6 / 0.463 | 3 / 6 / 0.417 | 6 / 12 / 0.440 | 321 |
| tsx | line-windows | 6 / 6 / 0.639 | 1 / 5 / 0.270 | 7 / 11 / 0.455 | 323 |
| tsx | line-windows+name | 6 / 6 / 0.624 | 2 / 5 / 0.343 | 8 / 11 / 0.483 | 325 |
| tsx | text-splitter-snapped | 4 / 6 / 0.492 | 2 / 4 / 0.294 | 6 / 10 / 0.393 | 327 |

Index facts (all 5 repos), from `line-windows/output-r4.md:311-323` and `text-splitter/output-r4.md:235-247`:

| Measure | baseline | line-windows | line-windows+name | text-splitter-snapped |
|---|---|---|---|---|
| Chunks made | 11845 | 14396 | 14396 | 19962 |
| Chunks indexed | 11825 | 14248 | 14248 | 14366 |
| Chunks overwritten by ID collisions | 20 | 148 | 148 | 5596 |
| Indexed chunks over 512 tokens | 1067 | 5 | 1218 | 456 |
| Seconds, embed + search, run 1 (not compared) | 466.1 | 631.1 | 620.2 | 574.4 |

- 2-run match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`RD/all-arms.md:409`, `line-windows/output-r4.md:326`, `text-splitter/output-r4.md:250`).
- Independent check: comparing each pair of run JSONs with seconds removed printed `identical` for all 4 arms.
- Independent recount from the raw `ranks`: hit@5 is 56 / 47 / 53 / 48, matching `RD/all-arms.md:414-420`.
- Why the text-splitter arm loses chunks: the app's ID is md5 of file, name and start line, with no end line (embedder.py:83). Snapped windows reuse start lines, so 4974 windows overwrite each other.

## 4. Tests

Commands, run from `p4-chunking/` with `PYTHONDONTWRITEBYTECODE=1`, all after the last code change:
- `.venv-app/bin/python -m pytest -q -p no:cacheprovider shared/test_retrieval.py` printed `15 passed in 1.09s`, exit 0.
- `.venv/bin/python -m pytest -q -p no:cacheprovider` printed `35 passed, 4 subtests passed in 10.20s`, exit 0. This covers test_scorer and line-windows.
- `text-splitter/.venv/bin/python -m pytest -q -p no:cacheprovider text-splitter/test_main.py` printed `13 passed in 0.88s`, exit 0.

| # | Test (node id) | Group | First red line |
|---|---|---|---|
| 1 | `shared/test_retrieval.py::TestSpanPosition::test_span_starting_at_the_first_dropped_token_is_past_one_line_earlier_is_crossing` | Edge (span at token 512) | `E   ModuleNotFoundError: No module named 'retrieval'` |
| 2 | `shared/test_retrieval.py::TestPickUnits::test_picks_take_turns_over_repos_skip_units_at_the_limit_and_other_languages` | Middle | `E   ImportError: cannot import name 'pick_units' from 'retrieval'` |
| 3 | `shared/test_retrieval.py::TestHitRule::test_same_lines_in_another_file_or_another_repo_are_not_hits` | Bad (other file, same lines) | `E   ImportError: cannot import name 'is_hit' from 'retrieval'` |
| 4 | `shared/test_retrieval.py::TestHitRule::test_span_crossing_a_window_boundary_is_hit_by_both_windows_and_not_by_a_neighbour` | Edge (crossing a boundary; first window 1-9) | none: green on its first run; mutant R7 proves it |
| 5 | `shared/test_retrieval.py::TestScores::test_scorer_that_marks_every_query_a_hit_fails_these_hand_counted_ranks` | Bad (pass-all scorer) | `E   ImportError: cannot import name 'score_queries' from 'retrieval'` |
| 6 | `shared/test_retrieval.py::TestScores::test_overlapping_windows_that_both_hit_count_once_in_hit_at_5` | Edge (overlap counted once) | same as #5, written in the same step |
| 7 | `shared/test_retrieval.py::TestIdCollisions::test_a_chunk_overwritten_by_an_id_collision_cannot_be_returned` | Edge (overwritten chunk) | `E   ImportError: cannot import name 'RepoIndex' from 'retrieval'` |
| 8 | `shared/test_retrieval.py::TestGates::test_a_changed_queries_file_fails_the_gate_and_the_frozen_one_passes` | Bad (changed queries.json) | `E   ImportError: cannot import name 'GateFail' from 'retrieval'` |
| 9 | `shared/test_retrieval.py::TestGates::test_an_arm_that_saw_different_units_fails_the_gate` | Bad (different units) | `E   ImportError: cannot import name 'build_arm' from 'retrieval'` |
| 10 | `shared/test_retrieval.py::TestNameHeader::test_header_line_is_on_windows_2_and_3_only_and_only_in_the_header_arm` | Edge (header only in arm 3) | `E       TypeError: build_arm() got an unexpected keyword argument 'header'` |
| 11 | `shared/test_retrieval.py::TestBaselineIsTheApp::test_app_text_is_cut_at_3000_characters_and_starts_at_the_node` | Middle | `E   ImportError: cannot import name 'baseline_chunks' from 'retrieval'` |
| 12 | `shared/test_retrieval.py::TestBaselineIsTheApp::test_unit_list_that_differs_from_what_the_app_emits_now_is_refused` | Bad (app drift) | same as #11, written in the same step |
| 13 | `line-windows/test_main.py::TestRound4Chunks::test_both_line_window_arms_share_windows_and_only_the_name_arm_has_headers` | Edge (header only in arm 3, real data) | `E   ImportError: cannot import name 'r4_chunks' from 'main'` |
| 14 | `line-windows/test_main.py::TestRound4Chunks::test_a_past_512_answer_lands_whole_in_windows_that_fit_the_model_per_language` | Middle (4 subtests, 1 per language) | `E               NameError: name 'LineWindowStrategy' is not defined` (my import); then green with no code change |
| 15 | `text-splitter/test_main.py::TestRound4Chunks::test_snapped_chunks_are_whole_file_lines_lose_no_unit_line_and_carry_no_header` | Edge | `E       ImportError: cannot import name 'r4_chunks' from 'main'` |
| 16 | `shared/test_retrieval.py::TestUnitsUnderTheLimit::test_two_units_with_one_key_get_the_app_texts_in_order` | Edge | my fixture first (`Lists differ: ['src/a.py:3-3', ...]`); then green; mutant R23 proves it |
| 17 | `shared/test_retrieval.py::TestUnitsUnderTheLimit::test_a_unit_of_exactly_512_tokens_is_one_unsplit_chunk_and_513_is_windowed` | Edge | added for survivor R20; red under R20: `E       AssertionError: Lists differ: [('at', 1, 3, 'l1\nl2\nl3'), ...` |
| 18 | #2 extended | Middle | added for survivor R3; red under R3: `E       AssertionError: 8 != 7` |
| 19 | `line-windows/test_main.py::TestRound4Chunks::test_asking_for_one_repo_that_is_not_first_writes_only_that_repo` | Edge | added for survivor L3; red under L3: `E       AssertionError: Items in the first set but not the second:` |
| 20 | `shared/test_retrieval.py::TestNoNetwork::test_ids_and_vectors_come_from_the_app_with_zero_socket_calls` | Bad (any network call) | `E       AssertionError: 1 != 0 : ["AttributeError: module 'retrieval' has no attribute 'no_network'"]`; then the right reason: `E       AssertionError: Lists differ: ['socket.getaddrinfo localhost'] != []` |
| 21 | #20 extended | Bad | added for survivor R29; red under R29: `E       AssertionError: 1 != 2` |

## 5. Test Rigor Check and mutation table

- Every expectation is a hand-derived literal or a figure from the round-3 report. No test builds its expected value with the code under test.
- One-at-a-time was broken twice: #5 with #6, and #11 with #12. #4, #14 and #16 went green with no code change; mutants prove them.
- Change detector: one was removed (`assertNotIn("alpha", embed.calls)` in #7).
- Mutation script: scratchpad `mutate.py`, which applies one mutant, runs the suite and restores. Afterwards `sha256sum --check` printed `restore 0`.

| id | mutant | result | after the new test |
|---|---|---|---|
| R1-R2 | inside `<` limit, past `>` limit | KILLED (#1) | |
| R3 | pick `>=` limit | SURVIVED | KILLED (#18) |
| R4 | pick ignores language | KILLED (#2) | |
| R5-R7, R10 | hit ignores file or repo; overlap `<`; pass-all | KILLED (#3, #4) | |
| R8-R9, R11, R26 | ranks from 0; hit@10; last hit; rank 1 skipped | KILLED (#5, #6) | |
| R12-R14, R24 | first write wins; overwritten off by 1; ID without start; search ascending | KILLED (#7) | |
| R15-R17 | queries gate off; units gate first arm only; fingerprint without end line | KILLED (#8, #9) | |
| R18-R19, R25 | header on first window; header in every arm; file and name swapped | KILLED (#10) | |
| R20 | unit at the limit windowed | SURVIVED | KILLED (#17) |
| R21-R22 | baseline not sorted; baseline gate off | KILLED (#11, #12) | |
| R23 | text lookup without count | KILLED (#16) | |
| R27-R28 | guard records nothing; ID via full embedder import | KILLED (#20) | |
| R29 | name lookups not guarded | SURVIVED | KILLED (#21) |
| L1-L2 | name arm without headers; char cut as windows | KILLED (#13) | |
| L3 | repo filter replaced by first repo | SURVIVED | KILLED (#19) |
| T1-T2 | raw mode as snapped; header outside arm 3 | KILLED (#15) | |

## 6. Group counts

- Middle: 4 tests (#2, #11, #14 with 4 language subtests, #18). The brief asks for 4 middle cases, one per language; #14 supplies them.
- Edge: 11 tests (#1, #4, #6, #7, #10, #13, #15, #16, #17, #19; #4 also covers the first window). The brief asks for at least 8.
- Bad: 6 tests (#3, #5, #8, #9, #12, #20 with #21). The brief asks for at least 4.

## 7. Template checklist (sections 1-5)

- [x] 1: result in 4 bullets of at most 20 words.
- [x] 2: query counts, seed and sha256; model revision and sha256; app HEAD.
- [x] 3: a table per language and arm, traced to output lines, plus the 2-run match.
- [x] 4: name, group, node id, first red line, command and exit code for every test.
- [x] 5: Test Rigor Check and the mutation table.

## Deviations and fallbacks

- FALLBACK:SEARCH Qdrant→numpy exact cosine, because a local index needs no server. The search is a stable sort over the top 10.
- FALLBACK:THREADS EMBED_THREADS 2→4, because 8 runs ran in parallel on 32 cores. Batch 1 and batch 50 gave identical vectors.
- FALLBACK:ID-IMPORT `from core.embeddings.embedder import _chunk_id`→`_chunk_id` compiled from embedder.py's source, because importing the module builds a QdrantClient (embedder.py:30) and its version check is a network call. Owner go, fix 2.
- FALLBACK:UNITS unit lists from 5667733 used at app 8626c8b, because units.py at 8626c8b gives equal units, files and tsx errors in all 5 repos.
- VOID run dir `shared/data/runs/20261119-130217-p4-r4-retrieval`: those runs made the Qdrant version-check call. They were killed and replaced; see `VOID.txt`.
- `shared/test_scorer.py:361` now pins `8626c8b` (owner go, fix 1). The baseline was rebuilt at 8626c8b and both baseline runs were redone.
- `rich` was installed into `.venv-app`, which has no `requirements.txt`; the README Round 4 setup records it. The candidates gained no new package.

NEXT: owner decides whether to re-score with a stricter hit rule that only counts chunk text the model actually reads, then pick an arm.
REPORT COMPLETE
