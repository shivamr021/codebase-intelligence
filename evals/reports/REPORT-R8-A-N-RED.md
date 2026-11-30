# REPORT R8-A-N — phase RED
Proof side file: `reports/PROOF-R8-A-N-RED.md` (commands verbatim, red reasons, hand literals, substitutions, harness).

## 1. Result
- changed: 10 new tests, 9 in `swap-rerun/r8/test_merge_a.py:85-442` and 1 in `test_merge_a_e2e.py:40`, plus stub `merge_a.py`.
- verified: both files exit 1 against the stub; all 10 fail on their own assertion, none on import.
- blocker: none; no run folder exists yet and `merge_a.py:20-46` does no real work.
- next: the owner reviews the red tests; GREEN starts only on a prompt saying `GREEN`.

## 2. RED section
sha256 at RED end (GREEN keeps both test files unchanged):
- `test_merge_a.py` `d432963f6f217fbcb81247d2301457d73f49fa0e83ab6f4a7d419849fcd7908b`
- `test_merge_a_e2e.py` `4514ed6d8dc20f94b896f08740a94d5ee40d8c73d4a823fcd7cab118beb18495`
- stub `merge_a.py` `c2862a2427f2b5775eff9c1949f9e87343a1e6507cd4a66a46bfbee9ac2f3e7d`

| group | seam | test (`test_merge_a.py` unless named) |
|---|---|---|
| middle | M | `:85` `test_a_tiny_piece_merges_into_its_smaller_neighbour_with_the_gap_and_the_neighbours_fields` |
| middle | E | `test_merge_a_e2e.py:40` `test_one_real_question_changes_only_through_the_piece_list` |
| middle | V | `:140` `test_dev_verdict_follows_p_spread_and_run_2_and_part_3_uses_ns_bars` |
| edge | M cap | `:179` `test_the_cap_is_512_inclusive_and_the_merged_text_is_recounted_not_summed` |
| edge | M ends | `:197` `test_file_ends_files_repos_and_containing_pieces_bound_the_neighbours_and_list_order_is_kept` |
| edge | V art | `:242` `test_answer_key_artifact_fixes_count_0_their_losses_count_and_the_label_needs_3_counted_fixes_and_0_losses` |
| bad | B | `:311` `test_no_step_writes_into_ns_run_or_the_r10_base_and_another_source_is_refused` |
| bad | P | `:348` `test_pin_gate_refuses_a_changed_embedder_tokenizer_keyword_or_fusion_setting_or_cap` |
| bad | O | `:380` `test_unseen_sets_stay_locked_until_a_matching_dev_verdict_with_part_4_holding` |
| bad | C | `:414` `test_score_refuses_an_old_cache_and_build_an_old_index_folder_before_any_start_cache_or_store` |

Each test was written, run alone, and seen failing on its own assert before the next one (R4).
Red runs (commands verbatim in PROOF), `.venv-app`, from `/home/anshu0312`:
- `test_merge_a.py` → exit 1, `9 failed in 0.64s`.
- `test_merge_a_e2e.py` under the 16G scope → exit 1, `1 failed in 1.59s`.
- Failing ids: all 10 rows above as `swap-rerun/r8/<file>::<name>`; 0 import or name errors.
- Lane start, exit 0: `test_score_r10.py` `13 passed`; `test_gte_e.py` `6 passed`.

Substitutions (detail in PROOF): FALLBACK:APPROACH span-lines→non-blank lines because rule-4 gap lines are blank and the gate counts only non-blank lines; FALLBACK:APPROACH stub mutation→draft mutation because mutating a stub shows nothing; FALLBACK:APPROACH copied-file breaks→mirror-lab breaks because `score_r10.py:20-21` finds the lab from its own path.

## 3. Test Rigor Check
| test | the one mutation it catches |
|---|---|
| M `:85` | tie goes after (250/250 must merge before) |
| E `e2e:40` | jina input with a header added |
| V `:140` | part 3 bar 22 |
| cap `:179` | cap `<` not `<=` |
| ends `:197` | merge into a containing piece |
| art `:242` | artifact fixes counted |
| B `:311` | out-inside check after `_setup` |
| P `:348` | pin gate ignoring `bm25.py` |
| O `:380` | read-once gate off |
| C `:414` | cache guard after `E.start` |

## 4. Mutation table
Each is one change on a scratchpad copy of a draft `merge_a.py` (draft: 10 passed), run against its test file.

| # | mutation | test that fails | observed |
|---|---|---|---|
| 1 | neighbour before always | M | rc=1, 1 failed |
| 2 | tie goes after | M | rc=1, 1 failed |
| 3 | merged count = sum of counts | M, cap | rc=1, 2 failed |
| 4 | cap `<` not `<=` | cap | rc=1, 1 failed |
| 5 | cap 510 | cap | rc=1, 1 failed |
| 6 | cap 1024 | cap | rc=1, 1 failed |
| 7 | merge across files | ends | rc=1, 1 failed |
| 8 | merge into a containing piece | ends | rc=1, 1 failed |
| 9 | tiny piece kept beside its merge | M, cap, ends | rc=1, 3 failed |
| 10 | fields from the tiny piece | M, ends | rc=1, 2 failed |
| 11 | gap lines dropped from the text | M, ends | rc=1, 2 failed |
| 12 | neighbour header lost | M | rc=1, 1 failed |
| 13 | tiny threshold `<=` 50 | M | rc=1, 1 failed |
| 14 | merge skipped for non-free kinds | M, cap | rc=1, 2 failed |
| 15 | merge off ignored in the e2e path | E | rc=1, 1 failed (`KeyError` in the N-only lookup) |
| 16 | query vector with a prefix | E | rc=1, 1 failed |
| 17 | fused cut 49 | E | rc=1, 1 failed (`score_r10.Blocked: plan 49 ...`) |
| 18 | jina input with a header added | E | rc=1, 1 failed |
| 19 | flips not passed to the verdict | V | rc=1, 1 failed |
| 20 | N and A columns swapped | V, art | rc=1, 2 failed |
| 21 | artifact fixes counted | art | rc=1, 1 failed |
| 22 | artifact loss discounted | art | rc=1, 1 failed |
| 23 | part 3 bar 22 | V | rc=1, 1 failed |
| 24 | part 3 with `>` | V | rc=1, 1 failed |
| 25 | mixed-sets judge allowed | O | rc=1, 1 failed |
| 26 | read-once gate off | O | rc=1, 1 failed |
| 27 | `dev-verdict.json` sha check skipped | O | rc=1, 1 failed |
| 28 | out-inside check after `_setup` | B | rc=1, 1 failed |
| 29 | cache guard after `E.start` | C | rc=1, 1 failed |
| 30 | existing index folder reused | C | rc=1, 1 failed |
| 31 | pin gate ignoring `RRF_PER_LEG` | P | rc=1, 1 failed |
| 32 | pin gate ignoring `bm25.py` | P | rc=1, 1 failed |
| 33 | per-file walk in reverse file order | ends | rc=1, 1 failed |

33 of 33 caught. The 4 reused-code break lines each fail their named test (`test_score_r10.py:104`, `:61`, `:301`; `test_gte_e.py:121`); table in PROOF.

## 5. Group counts
- middle: 3 (M, E, V).
- edges: 3 (cap, file ends, artifacts).
- bad: 4 (B, P, O, C).

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, rc 0; 0 review comments. Owner questions: none new.

NEXT: owner reviews the 10 red tests, then sends a prompt saying `GREEN`.
RED READY
REPORT COMPLETE
