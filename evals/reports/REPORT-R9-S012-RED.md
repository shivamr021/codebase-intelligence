# REPORT R9-S012 — phase RED
Proof side file: `reports/PROOF-R9-S012-RED.md` (verbatim commands, full sha256, failing ids, observed E lines).

## 1. Result
- changed: 10 new tests in `swap-rerun/r9/test_s012.py` (9) and `test_s012_e2e.py:50` (1), plus a stub `s012.py`.
- verified: both files exit 1 against the stub; all 10 fail on their own assertion, none on import.
- blocker: none; no run folder or summary cache exists yet, and `r9/s012.py` does no real work.
- next: the owner reviews the red tests; GREEN starts only on a prompt saying `GREEN`.

## 2. RED section
sha256 at RED end (GREEN keeps both test files unchanged):
- `test_s012.py` `b7708c98e7e131c064f4091abb5a2bbaae61b60e9f1c198405acf3569ad13ff4`
- `test_s012_e2e.py` `29695d1249a34f59c92d114d195d9923c0fe0f80aca42af84c4fc27e27aa0ed4`
- stub `s012.py` `b71a8ff75fc862a988fe0004aa70fc561b31e077370b6638da97a650777e4266`

| group | seam | test (file:line) |
|---|---|---|
| middle | T | `test_s012.py:88` `test_near_tie_puts_the_longer_overlapping_piece_in_the_higher_ones_slot_and_rule_off_equals_collapse_top` |
| middle | V | `test_s012.py:127` `test_screen_counts_fixes_and_losses_against_the_base_and_the_near_miss_bar_1` |
| middle | J | `test_s012_e2e.py:50` `test_the_summary_goes_in_front_of_h_text_for_each_piece_and_nothing_else_reaches_jina` |
| edge | T2 | `test_s012.py:155` `test_the_near_tie_bound_is_inclusive_comes_from_all_50_scores_and_never_swaps_two_overlaps_or_after_5_kept` |
| edge | J2 | `test_s012.py:213` `test_jina_limit_counts_the_pair_with_the_summary_and_a_cut_keeps_the_summary_and_header_whole` |
| edge | K | `test_s012.py:337` `test_a_summary_cache_miss_refuses_scoring_before_jina_and_keys_carry_model_and_prompt` |
| bad | B | `test_s012.py:370` `test_every_step_refuses_a_run_or_cache_inside_h_n_or_the_r10_base_before_any_open` |
| bad | S | `test_s012.py:460` `test_haiku_sees_only_the_prompt_and_piece_text_with_tools_off_in_an_empty_cwd_and_stops_on_a_usage_limit` |
| bad | K2 | `test_s012.py:491` `test_a_scoring_step_never_starts_claude_on_a_full_cache_or_on_a_missing_key` |
| bad | C | `test_s012.py:518` `test_a_model_step_refuses_an_existing_jina_cache_before_start_or_any_score_cache` |

- Order (R4): each test written, run alone as `<file>::<name>`, seen failing on its own assert, then the next.
- Unit file (Limits command) → exit 1, `9 failed in 0.84s`; E2E file (Limits command, 16G scope) → exit 1, `1 failed in 0.73s`.
- Failing ids: all 10 rows above, as `personal/ai-feature-lab/p4-chunking/swap-rerun/r9/<file>::<name>`; 0 import or name errors.
- Lane-start suites, exit 0: `test_score_r10.py` `13 passed`; `test_header_h.py` `9 passed`; `fixplan/test_collapse.py` `22 passed`.
- Their break checks, rc 1 each: lower piece kept → `test_collapse.py:53`; SCORE_TOL 1e-3 → `test_score_r10.py:115`; cache guard removed → `test_score_r10.py:320`.

Declared:
- FALLBACK:APPROACH mutants of the stub→mutants of a scratchpad draft because the stub fails every test. The draft passes 9/9 and E2E 1/1; `r9/s012.py` is still the stub.
- FALLBACK:TOOL codebase-memory→Read/rg for the lab, because the brief cites exact line ranges in files the graph does not hold.
- FALLBACK:SOURCE report-only→report plus `PROOF-R9-S012-RED.md` because the report cap hook (8000 bytes) requires a proof side file.
- Interface: `join(fused, texts, summaries, model_id)` adds `model_id`, since each key needs it (S0-K 1); `claude --version` also goes through `run_claude`.
- UNKNOWN: the `claude -p` JSON fields in the test double come from memory, not a live call; GREEN's first HAIKU-TIME line checks them.
- Safety net: an autouse fixture puts a `claude` that exits 1 first on PATH; it asserts nothing (`test_s012.py:57`).
- Question (blocking: no): keep `model_id` in `join`? Default: yes.

## 3. Test Rigor Check (one mutation each, observed in section 4)
- T: shorter piece kept (#2) puts A over B in `tie`; a build copying `collapse_top` fails the swap rows.
- V: fix and loss swapped (#20) flips the hand-worked `carry` row; counts are literals, not recomputed.
- J: summary after the text (#7) breaks the 50 hand sha256 `summary+"\n"+text` slots on the real question.
- T2: swap with 2 overlaps (#3) changes `two-overlap` from `["A","C"]`; bounds are hand literals 0.125, 0.1.
- J2: `>=` for `>` (#11) flags the real-tokenizer 1024-token pair; 1024/1025 were counted by hand first.
- K: put overwrites (#14) loses the `cache-dup` refusal and changes the file bytes.
- B: out-inside after open (#25) creates a folder inside a protected root; the tree check sees it.
- S: tools left on (#17) drops `--tools ""` from the recorded argv; the double records every call.
- K2: a miss turns into a live call (#15) touches the fake `claude` marker instead of refusing.
- C: cache guard after `E.start` (#26) hits the `E.start` tripwire and keeps no `cache-exists` line.

## 4. Mutation table (scratchpad copies of the draft; commands and full sha256 in the PROOF file)
| # | mutation | sha256 (12) | rc | fails |
|---|---|---|---|---|
| 1 | near-tie swap for a non-tie | `d2def1a1315e` | 1 | T T2 |
| 2 | shorter piece kept | `2c0cf059209b` | 1 | T |
| 3 | swap with 2 overlapping kept pieces | `532e4d1314db` | 1 | T2 |
| 4 | bound `<` for `<=` | `6edb71096153` | 1 | T T2 |
| 5 | swap allowed after 5 kept | `64f07fb88f49` | 1 | T2 |
| 6 | rule-off path differs from collapse_top | `a681e1a83451` | 1 | T |
| 7 | summary after the text | `4daae2ae4f9d` | 1 | J |
| 8 | join without "\n" | `bd84219a94c7` | 1 | J |
| 9 | header dropped from the join | `d33da690ee41` | 1 | J |
| 10 | summary from another key | `fa9969fa3a9d` | 1 | J |
| 11 | jina-limit `>=` for `>` | `0ded131e71b7` | 1 | J2 |
| 12 | cache key without model id | `491f87ad24e5` | 1 | K2 K |
| 13 | cache key without prompt sha | `7ad754ed43dd` | 1 | K2 K |
| 14 | put overwrites | `75e14112bf88` | 1 | K |
| 15 | miss turns into a live call | `98460bc4af14` | 1 | K2 K |
| 16 | question text in the summarizer input | `5d34b65dabe7` | 1 | S |
| 17 | tools left on | `78d55c62cffe` | 1 | S |
| 18 | cwd inside the lab | `378015c5a1d0` | 1 | S |
| 19 | retry after a usage-limit message | `e8f07cf2eba9` | 1 | S |
| 20 | fix and loss swapped | `c2ed9fc6a4fb` | 1 | V |
| 21 | a non-near-miss loss counted as near-miss | `010c65dcb906` | 1 | V |
| 22 | `>=` for `fixes > losses` | `644d8a819192` | 1 | V |
| 23 | near-miss bar 2 | `6be54af93695` | 1 | V |
| 24 | run-2 hit5 ignored | `e0c861270ddd` | 1 | V |
| 25 | out-inside check after open | `e6c3680ce4d5` | 1 | B |
| 26 | cache guard after `E.start` | `090620ae746c` | 1 | C |
| 27 | lines from end_line, not read_end_line | `ab5e5c7dc667` | 1 | T |
| 28 | swap appended instead of taking the slot | `4e07fceb8ff7` | 1 | T |
| 29 | bound from the ranked top 5 only | `1164e31914c7` | 1 | T2 |
| 30 | bound fraction 1/10 | `e6b20fd3c45f` | 1 | T2 |
| 31 | whole parent env passed | `438bf1de8df6` | 1 | S |
| 32 | exit-0 limit text not checked | `8c07023ace00` | 1 | S |
| 33 | get returns None on a miss | `319bdddaa1cf` | 1 | K |
| 34 | texts not in sha256 order | `29520dfca25b` | 1 | S |
| 35 | summary-missing names another key | `edb03b371037` | 1 | K2 K |
| 36 | chain: replaced piece still checked | `821d52ae00d1` | 1 | T |

36 of 36 mutants killed; 0 survived. #7-10 ran the E2E file under the 16G scope; the rest ran the unit file.

## 5. Group counts
- middle 3 (T, V, J), edges 3 (T2, J2, K), bad 4 (B, S, K2, C).

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0; 0 review comments.

NEXT: owner reviews the 10 red tests, then sends `GREEN`.
RED READY
REPORT COMPLETE
