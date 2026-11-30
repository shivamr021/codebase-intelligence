| # | file | what the mutant breaks | result | test that went red |
|---|---|---|---|---|
| 1 | lt_core.py | name for an invalid code (kh -> 'Unknown language [kh]') | KILLED | `test_new_middle_locale_files_get_their_english_name_and_unmapped_codes_are_listed_not_guessed` |
| 2 | lt_core.py | locale-folder gate off | KILLED | `test_new_middle_a_folder_of_ordinary_source_files_is_not_a_locale_folder_even_when_two_stems_parse` |
| 3 | lt_core.py | locale-folder size gate off | KILLED | `test_new_middle_a_folder_with_fewer_than_ten_files_gets_no_names_even_when_every_stem_is_a_language_code` |
| 4 | lt_core.py | L1 name tokens never added | KILLED | `test_new_middle_a_question_naming_the_language_lifts_the_locale_file_through_bm25_and_rrf` |
| 5 | lt_core.py | BM25 leg keeps zero-score chunks | KILLED | `test_new_middle_a_question_naming_the_language_lifts_the_locale_file_through_bm25_and_rrf` |
| 6 | lt_core.py | L2 boost sign flipped | KILLED | `test_new_middle_matching_the_question_word_lifts_the_locale_chunk_by_delta_only_when_it_crosses` |
| 7 | lt_core.py | L2 boosts without a question-word match | KILLED | `test_new_middle_matching_the_question_word_lifts_the_locale_chunk_by_delta_only_when_it_crosses` |
| 8 | lt_core.py | T1 rewards shared words | KILLED | `test_new_middle_s1_boosts_first_then_penalises_on_the_boosted_logits` |
| 9 | lt_core.py | T1 gate inverted | KILLED | `test_new_middle_gate_applies_the_penalty_only_when_rank4_and_rank7_are_within_0_2_logits` |
| 10 | lt_core.py | T1 gate threshold moved | KILLED | `test_new_middle_gate_applies_the_penalty_only_when_rank4_and_rank7_are_within_0_2_logits` |
| 11 | lt_core.py | fixes and losses swapped | KILLED | `test_new_middle_flips_count_fixes_and_losses_per_language_from_hand_listed_questions` |
| 12 | lt_core.py | keep bar 5 fixes | KILLED | `test_new_edge_five_fixes_is_keep_6d` |
| 13 | lt_core.py | keep bar 2 languages | KILLED | `test_new_edge_six_fixes_in_only_two_languages_is_keep_6d` |
| 14 | lt_core.py | keep rule ignores losses | KILLED | `test_new_edge_nine_fixes_with_one_loss_is_keep_6d` |
| 15 | lt_core.py | one passing run is enough | KILLED | `test_new_edge_run_one_passes_and_run_two_fails_is_keep_6d` |
| 16 | lt_core.py | scorer marks every query a hit | KILLED | `test_new_bad_a_scorer_that_marks_every_query_a_hit_is_caught_by_wrong_file_late_rank_and_cut_off_gold` |
| 17 | lt_core.py | strict hit@5 counts hits down to rank 10 | KILLED | `test_new_bad_a_scorer_that_marks_every_query_a_hit_is_caught_by_wrong_file_late_rank_and_cut_off_gold` |
| 18 | lt_core.py | re-sort ascending | KILLED | `test_new_middle_resort_is_descending_by_score_and_stable_on_equal_scores` |
| 19 | lt_core.py | changed counts only the top 5 | KILLED | `test_new_middle_changed_counts_a_question_when_any_rank_inside_the_top_10_moves` |
| 20 | lt_core.py | S1 skips the L2 stage | KILLED | `test_new_middle_s1_boosts_first_then_penalises_on_the_boosted_logits` |
| 21 | lt_core.py | pick ignores the zero-loss rule | KILLED | `test_new_middle_pick_takes_most_fixes_among_zero_loss_variants_then_fewer_changed_questions` |
| 22 | lt_cache.py | cache with other settings reused | KILLED | `test_new_bad_a_score_cache_written_under_other_settings_is_never_reused` |
| 23 | lt_cache.py | torn middle line skipped | KILLED | `test_new_bad_a_torn_last_line_is_skipped_not_parsed_and_a_torn_middle_line_stops_the_load` |
| 24 | lt_cache.py | torn tail line parsed | KILLED | `test_new_bad_a_complete_looking_last_line_without_its_newline_is_a_cut_append_and_is_not_used` |
| 25 | lt_cache.py | missing() repeats a text | KILLED | `test_new_middle_old_scores_are_read_missing_pairs_are_listed_and_added_pairs_land_only_in_the_new_file` |
| 26 | lt_cache.py | run JSON overwritten | KILLED | `test_new_bad_write_once_never_overwrites_an_existing_run_json_and_leaves_no_temp_file` |

tests green after restore: True
