# REPORT R8-R10-BASE — phase RED (13 tests; brief sha256 46900f83…3dd54)

## 1. Result
- Changed: added test 12 (`test_score_r10.py:277`), test 13 (`:301`), and the `table` stub (`score_r10.py:48`).
- Verified: the full red run exits 1 with 13 failed, each on its own assertion, with no ImportError, NameError or TripwireHit.
- Blocker: none; test 9 was also changed, by owner note 1 (tripwires), and not because of a stub change.
- Next: the owner reviews the 13 red tests; GREEN starts only when a prompt says `GREEN`.

## 2. RED section
Stub `swap-rerun/r8/score_r10.py`: sha256 `3884fdfceb7eaf45b8173451cc3089beab44e1b6b60c1caf957675f86989b220`. Every seam returns a wrong value, `table` returns `""`, and `main` returns 0.
Test file at RED end: sha256 `ab0185b1b279407d197410ac9166b1f5b4f41d4dee658f85374b54759963f3af`. GREEN must keep this value.
Command: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/r8 personal/ai-feature-lab/p4-chunking/swap-rerun/r8/test_score_r10.py`
Result: `13 failed in 0.12s`, exit `1`. A search of the log for `ImportError|NameError|TripwireHit` found 0 lines.
Node ids start with `personal/ai-feature-lab/p4-chunking/swap-rerun/r8/test_score_r10.py::`. Each was also run alone, and each failed on its own `AssertionError`.

| # | group | seam | test name | line |
|---|---|---|---|---|
| 1 | middle | A2 | `test_sha_gate_loads_the_real_40_and_refuses_a_pin_or_manifest_mismatch` | 41 |
| 2 | middle | B | `test_hit_rule_is_collapsed_strict_span_hit_at_5_with_1_based_first_rank` | 61 |
| 3 | middle | C | `test_question_vectors_are_the_pinned_query_path_on_the_question_only` | 88 |
| 4 | middle | D | `test_flip_is_a_changed_hit_or_any_of_50_scores_moving_past_1e_4` | 104 |
| 5 | edge | A3 | `test_record_count_must_be_40_with_8_per_repo` | 126 |
| 6 | edge | A3 | `test_unscorable_records_are_listed_by_id_and_test_golds_still_scored` | 137 |
| 7 | bad | A1 | `test_name_rule_refuses_the_candidates_file_before_any_open` | 159 |
| 8 | bad | A2 | `test_one_changed_byte_in_the_r10_file_is_refused_by_the_sha_gate` | 174 |
| 9 | bad | E | `test_main_refuses_an_out_inside_the_source_run_before_start_or_any_cache` | 226 |
| 10 | bad | F | `test_source_check_rehashes_every_freeze_file` | 250 |
| 11 | bad | G | `test_parity_gate_needs_parity_json_saying_parity_ok_true` | 265 |
| 12 | bad | H | `test_table_writer_gives_header_and_sorted_rows_and_no_verdict_word` | 277 |
| 13 | bad | E2 | `test_run2_refuses_an_existing_jina_cache_before_start_or_any_cache` | 301 |

Stub failures seen when run alone:
- Test 12: `assert (False, [], []) == (True, ['R10-... | miss'], [])`.
- Test 13: `At index 0 diff: 0 != 1`.
- Test 9, after its edit: `At index 0 diff: (0, None, ['']) != (2, None, ['BLOCKED', 'out-inside-source'])`.

Test 12 writes the header and all 3 rows as literal strings. The banned whole words, in any case, are: keep, keeps, keeping, kept, drop, dropped, adopt, winner, win, best, better, worse, verdict.

New tripwires (owner note 1), in the fixture `tripwires` at `:200`:
- `engine.start` and `engine.scorecache.ScoreCache` raise `TripwireHit`.
- Test 9 now asserts that no tripwire was hit. Its LANE_LOG and byte checks stay.
- Test 13 asserts the `cache-exists` refusal, unchanged bytes, and no tripwire hit.
- Test 13 then removes the file. The same call must reach the `E.start` tripwire and never print `cache-exists`.

Order (R4): tests 12 and 13 were each written, run alone, and seen red. Test 9 was re-run alone after its edit. The earlier R4 slip for tests 6-11 stands as reported before. The other 10 tests are unchanged.
Suites at lane start were all exit 0: `test_stack_d.py` 16, `test_run.py` 23, `test_collapse.py` 22, `test_integration.py` 14 passed (`PROOF-R8-R10-BASE-RED.md`).

## 3. Test Rigor Check (the one mutation each test catches)
| # | mutation it catches |
|---|---|
| 1 | The manifest pin is skipped, so only the pin argument is compared. |
| 2 | The collapse depth is 6 instead of 5, so the gold at collapsed rank 6 counts. |
| 3 | `stack_d.PREFIX` is put in front of the question before embedding. |
| 4 | The flip tolerance is 1e-3, so a move of 0.00011 at index 37 is missed. |
| 5 | The per-repo check is removed, so 9 flask and 7 zod are accepted. |
| 6 | Unscorable records are dropped silently, so the list comes back empty. |
| 7 | The candidates file name is accepted. |
| 8 | The gate trusts the parsed records, not the sha of the file bytes. |
| 9 | The out-inside-source guard is removed. |
| 10 | Freeze files are checked for existence only, not re-hashed. |
| 11 | The gate checks only that `parity_ok` exists, so `false` is accepted. |
| 12 | The table writer adds a `Keep row N.` line. |
| 13 | Run 2 opens an existing `jina-cache.jsonl`, so it runs on into `E.start`. |

## 4. Mutation table
FALLBACK:APPROACH mutate `r8/score_r10.py` → mutate scratchpad copies of a reference `score_r10.py` because the r8 file must stay a stub until GREEN (P1).
The reference passes `13 passed`. The full 26-row table is in `PROOF-R8-R10-BASE-RED.md`.

| mutation | test that fails | observed |
|---|---|---|
| prefix added to the question | 3 | rc=1, 1 failed, 12 passed |
| candidates file accepted | 7 | rc=1, 1 failed, 12 passed |
| UNSCORABLE record dropped silently | 6 | rc=1, 1 failed, 12 passed |
| hit@5 counts collapsed rank 6 | 2 | rc=1, 1 failed, 12 passed |
| scorer uses `end_line` not `read_end_line` | 2 | rc=1, 1 failed, 12 passed |
| collapse removed | 2 | rc=1, 1 failed, 12 passed |
| flip tolerance 1e-3 | 4 | rc=1, 1 failed, 12 passed |
| writes into the source folder | 9 | rc=1, 1 failed, 12 passed |
| run 2 opens an existing `jina-cache.jsonl` | 13 | rc=1, 1 failed, 12 passed (reached the `E.start` tripwire) |
| table writer adds a `keep` line | 12 | rc=1, 1 failed, 12 passed |

## 5. Group counts
- middle: 4
- edges: 2
- bad: 7

Open questions (blocking: no):
- When a record is unscorable, A3 skips the per-repo check; the CLI stops on any unscorable id. Default: keep this.
- `hit5_raw` comes from `raw_hit5`, beside seam B's `(hit5, first_hit_rank)`.

Review mailbox: `tuicr review list` printed `[]`, exit 0, so there are 0 review comments.

RED READY
REPORT COMPLETE
