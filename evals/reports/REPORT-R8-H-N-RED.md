# REPORT R8-H-N — phase RED
Proof side file: `reports/PROOF-R8-H-N-RED.md` (verbatim commands, failing ids, E hand literals, interface, harness).

## 1. Result
- changed: 10 new tests in `swap-rerun/r8/test_header_h.py` (9) and `test_header_h_e2e.py:42` (1), plus a stub `header_h.py`.
- verified: both files exit 1 against the stub; all 10 fail on their own assertion, none on import.
- blocker: none; run folder D3 is not created and `r8/header_h.py` does no real work yet.
- next: the owner reviews the red tests; GREEN starts only on a prompt saying `GREEN`.

## 2. RED section
sha256 at RED end (GREEN keeps both test files unchanged):
- `test_header_h.py` `c4d0f004c2e9bb170257dcebd0cd3f69021730527bf67b6b9402d256c5f5908f`
- `test_header_h_e2e.py` `3d286121fd581a442a440738e7a4869fc5cd9671ed61e7a8bb48cfc71bbbf392`
- stub `header_h.py` `1968fc623ad568df273bcb446a2d369ae13123d64c8eb6bbe56e76253a64a04b`

| group | seam | test (file:line) |
|---|---|---|
| middle | H1 | `test_header_h.py:68` `test_every_piece_gets_its_own_name_header_once_and_window_2_stays_byte_equal` |
| middle | E | `test_header_h_e2e.py:42` `test_one_real_question_changes_only_through_the_piece_text` |
| middle | V | `test_header_h.py:123` `test_dev_verdict_follows_p_spread_and_run_2_and_part_3_uses_ns_bars` |
| edge | H2 | `test_header_h.py:188` `test_a_unit_crossing_512_only_with_its_header_is_recut_with_the_header_and_the_cap_is_inclusive` |
| edge | H3 | `test_header_h.py:213` `test_an_already_headed_window_is_unchanged_and_each_piece_gets_its_own_files_header` |
| edge | V2 | `test_header_h.py:230` `test_answer_key_artifact_fixes_count_0_but_their_losses_count_and_the_label_needs_3_counted_fixes` |
| bad | B | `test_header_h.py:299` `test_every_step_refuses_a_run_inside_ns_folder_or_the_r10_base_before_setup` |
| bad | P | `test_header_h.py:336` `test_pin_gate_refuses_a_changed_embedder_tokenizer_keyword_or_cap_setting` |
| bad | O | `test_header_h.py:370` `test_read_once_refuses_unseen_sets_before_a_matching_dev_verdict_and_before_any_open` |
| bad | C | `test_header_h.py:406` `test_score_refuses_an_existing_cache_and_build_an_existing_index_before_setup_or_any_store` |

- Order (R4): each test written, run alone as `<file>::<name>`, seen failing on its own assert, then the next.
- Unit file (Limits command) → exit 1, `9 failed in 0.15s`; E file (Limits command, 16G scope) → exit 1, `1 failed in 1.88s`.
- Failing ids: all 10 rows above, as `personal/ai-feature-lab/p4-chunking/swap-rerun/r8/<file>::<name>`; 0 import or name errors.
- Lane-start suites, exit 0: `test_score_r10.py` `13 passed`; `test_gte_e.py` `6 passed`.
- E literals come from a read-only scratch count (`PIECES 479 already 79 crossing 2 after 481`), cited in the PROOF file.

Declared:
- FALLBACK:APPROACH mutants of the stub→mutants of a scratchpad draft of the seams because the stub fails every test. The draft passes 9/9 and E 1/1; `r8/header_h.py` is still the stub.
- FALLBACK:TOOL codebase-memory→Read/sed for `shared/` too, because the brief cites exact line ranges.
- FALLBACK:SOURCE report-only→report plus `PROOF-R8-H-N-RED.md` because the report cap hook (8000 bytes) requires a proof side file.
- Information: the brief says no `merge_a.py` exists (`LANE-R8-H-N.md:80`); it now exists as run A's RED stub. H never imports it.

## 3. Test Rigor Check (one mutation each, observed in section 4)
- H1: header from `app_name` (#4) gives `a/b.py :: anonymous`; only H1 fails.
- E: jina fed texts without the header (#20) moves N's scores past 1e-4.
- V: flips not passed to the verdict (#21) lets the 0.00011 run-2 move hold part 4.
- H2: headed count summed (#13) re-cuts TOTAL (14 + 500), whose recount is 511.
- H3: a neighbour file's header (#8) gives the a/c.py piece `a/b.py :: m`.
- V2: an artifact loss discounted (#24) turns 6-1 into 6-0, a false pass.
- B: `_setup` before the out-inside check (#30) hits the `_setup` tripwire.
- P: the gate ignoring `bm25.py` (#34) accepts a changed bm25 sha256.
- O: `dev-verdict.json` sha check skipped (#29) accepts a wrong run-2 sha256.
- C: an existing index folder reused (#32) gets no `store-exists` refusal.

## 4. Mutation table (scratchpad copies of the draft; all rc 1)
| # | mutation | fails | observed |
|---|---|---|---|
| 1 | header twice on windows 2+ | H1 H3 | 2 failed |
| 2 | window 1 left bare | H1 | 1 failed |
| 3 | whole units left bare | H1 H2 H3 | 3 failed |
| 4 | header from `app_name` | H1 | 1 failed |
| 5 | header from another piece's name | H1 H2 H3 | 3 failed |
| 6 | header without trailing newline | H1 H2 H3 | 3 failed |
| 7 | `start_line` moved by header | H1 H2 H3 | 3 failed |
| 8 | neighbour file's header | H3 | 1 failed |
| 9 | crossing unit kept whole | H2 | 1 failed |
| 10 | cap `<` not `<=` | H2 | 1 failed |
| 11 | cap 510 | H2 P | 2 failed |
| 12 | cap 1024 | H2 P | 2 failed |
| 13 | count(head) + count(text) | H1 H2 H3 | 3 failed |
| 14 | splitter sized without header | H2 | 1 failed |
| 15 | re-cut window without header | H2 | 1 failed |
| 16 | re-cut fields from wrong piece | H2 | 1 failed |
| 17 | header off ignored (always on) | E | 1 failed, KeyError |
| 18 | query vector with a prefix | E | 1 failed, fused 27/50 |
| 19 | fused cut 49 | E | 1 failed, fused 49/50 |
| 20 | jina input without header | E | 1 failed, scores |
| 21 | flips not passed to verdict | V | 1 failed |
| 22 | N and H columns swapped | V V2 | 2 failed |
| 23 | artifact fixes counted | V2 | 1 failed |
| 24 | artifact loss discounted | V2 | 1 failed |
| 25 | part 3 bar 22 | V | 1 failed |
| 26 | part 3 with `>` | V | 1 failed |
| 27 | mixed-sets judge allowed | O | 1 failed |
| 28 | read-once gate off | O | 1 failed |
| 29 | dev-verdict sha check skipped | O | 1 failed |
| 30 | out-inside after `_setup` | B C | 2 failed, tripwire |
| 31 | cache guard after `E.start` | C | 1 failed, tripwire |
| 32 | existing index folder reused | C | 1 failed |
| 33 | pin gate ignores `RRF_PER_LEG` | P | 1 failed |
| 34 | pin gate ignores `bm25.py` | P | 1 failed |

34 of 34 mutants killed; 0 survived. #17-20 ran the E file under the 16G scope.

## 5. Group counts
- middle 3 (H1, E, V), edges 3 (H2, H3, V2), bad 4 (B, P, O, C).

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0; 0 review comments.

NEXT: owner reviews the 10 red tests, then sends `GREEN`.
RED READY
REPORT COMPLETE
