# REPORT R8-GTE-N — phase RED
Proof side file: `reports/PROOF-R8-GTE-N-RED.md` (failing ids verbatim, hand literals, deviations, harness).

## 1. Result
- changed: 10 new tests in `swap-rerun/r8/test_gte_e.py` (6) and `test_gte_e_model.py` (4), plus a stub `gte_e.py`.
- verified: both files exit 1 against the stub; all 10 fail on their own assertion, none on import.
- blocker: none; the run folder D3 is not created and `gte_e.py` does no real work yet.
- next: the owner reviews the red tests; GREEN starts only on a prompt saying `GREEN`.

## 2. RED section
sha256 at RED end (GREEN keeps both test files unchanged):
- `test_gte_e.py` `1e2d6f90886e1197900bf3f2aa5cd4a93ebfc2ff4e08ff6cb7a145e999558840`
- `test_gte_e_model.py` `bf0a3c9ae018f0fd740b095bdfdd5a676d489e89ef98fd606bea3b2ffc42ecef`
- stub `gte_e.py` `a382db98ed962243a72607b90df8d5fae75f09715cfcd176e43d157c744d4585`

| group | seam | test (file:line) |
|---|---|---|
| middle | K | `test_gte_e.py:37` `test_one_real_question_is_reranked_by_its_scores_only_and_the_count_is_checked` |
| middle | V | `test_gte_e.py:88` `test_verdict_parts_follow_p_spread_and_n_bars_and_name_no_decision` |
| middle | G1 | `test_gte_e_model.py:60` `test_gte_scorer_gives_the_lab_raw_logits_on_4_real_pairs_with_a_2512_token_text` |
| edge | V-art | `test_gte_e.py:121` `test_answer_key_artifact_fixes_count_0_but_their_losses_count_and_the_label_needs_3_counted_fixes` |
| edge | D | `test_gte_e.py:136` `test_flips_on_gte_scale_rows_use_1e_4_on_all_50_scores_and_a_changed_hit` |
| edge | P | `test_gte_e.py:151` `test_pair_plan_counts_each_fused_list_and_its_gate_refuses_a_short_one` |
| bad | O | `test_gte_e.py:172` `test_read_once_refuses_unseen_sets_before_the_dev_verdict_and_before_any_open` |
| bad | G2 | `test_gte_e_model.py:77` `test_pin_gate_refuses_a_wrong_revision_weight_sha_or_snapshot_folder_before_any_load` |
| bad | G3 | `test_gte_e_model.py:102` `test_offline_gate_refuses_an_open_hub_and_the_end_check_counts_a_blocked_call` |
| bad | C | `test_gte_e_model.py:131` `test_score_refuses_an_existing_gte_cache_before_the_scorer_or_any_score_cache` |

Each test was written, then run alone (`<file>::<name>`), and seen failing on its own assert before the next one (R4).

Red runs (from `/home/anshu0312`):
- `PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/r8 personal/ai-feature-lab/p4-chunking/swap-rerun/r8/test_gte_e.py` → exit 1, `6 failed in 0.05s`.
- The same with `personal/ai-feature-lab/p4-chunking/rerankers/.venv/bin/python` and `test_gte_e_model.py` → exit 1, `4 failed in 0.02s`.
- Failing ids: all 10 rows of the table above, as `swap-rerun/r8/<file>::<name>` (verbatim list in the PROOF file).

Other suites at lane start, each run alone, exit 0:
- `test_score_r10.py` `13 passed`, `test_stack_d.py` `16 passed` and `rerankers/test_lane.py` `11 passed`, all in `.venv-app`.
- `rerankers/test_scoring.py` `3 passed`, in `rerankers/.venv`.

Snapshot hashes (G04). Folder: `rerankers/models/models--Alibaba-NLP--gte-reranker-modernbert-base/snapshots/f7481e6055501a30fb19d090657df9ec1f79ab2c/`.
- `config.json` `c9316ff715158502dad782f35454eee18de984160618dc30afe7508feb46b7ce`
- `tokenizer.json` `2aea6ff4701d063e7e029b6be695a1659f2caaa2ae4fb0e8b18285818271becd`
- `tokenizer_config.json` `626c86908d7c711f93b0feffd8657b782cc2727b391f9be190240e8cafb626d5`
- `special_tokens_map.json` `ea97ecdbcc73713039d8d64dbb05e3689495c96657fbd9a18f5bed381be81049`

Pins: `sha256sum` of all 9 ORACLE files equals each literal at RED time.

Declared: FALLBACK:APPROACH mutation copies of the stub→mutation copies of a scratchpad draft implementation because a stub already fails every test, so mutating it shows nothing. The draft passes 6/6 and 4/4 unmutated; `r8/gte_e.py` is still the stub.

Added inside the V middle test (not a new test): the case 13-4, p 0.049041748046875, part 1 holds. Without it, mutation 14 survived.

## 3. Test Rigor Check (one mutation each, observed in section 4)
- K: rerank depth 49 (#8) puts fused[0] first in case 3 and gives 49 entries.
- V middle: bar 22 from `baselines-r9.json` (#23) fails the 20/32 tie case.
- G1: a sigmoid (#1) puts all 4 values under 1, so none is within 1e-4 of the lab value.
- V-art: discounting the `R5-python-02` loss (#13) gives 6-0, p 0.03125, so part 1 wrongly holds.
- D: comparing only `scores[0]` (#17) misses Q2's move at index 37.
- P: a plan hardcoded to 50 per question (#18) gives 100, not 87.
- O: with the read-once gate off (#19), the unseen sets come back as paths with no dev verdict.
- G2: with the folder name unchecked (#27), case 3 gives `pin sha`, not `pin path`.
- G3: without the guard (#7), the connect raises `ConnectionRefusedError` and nothing is counted.
- C: with the cache guard off (#20), the first call stops at `BLOCKED parity`.

## 4. Mutation table (scratchpad copies; full test file of the venv)
| # | mutation | fails | observed |
|---|---|---|---|
| 1 | sigmoid added | G1 | 1 failed, 3 passed |
| 2 | pair reversed | G1 | 1 failed, 3 passed |
| 3 | max length 512 | G1 | 1 failed, 3 passed |
| 4 | revision check skipped | G2 | 1 failed, 3 passed |
| 5 | sha check skipped | G2 | 1 failed, 3 passed |
| 6 | offline check removed | G3 | 1 failed, 3 passed |
| 7 | network guard not installed | G3 | 1 failed, 3 passed |
| 8 | rerank depth 49 | K | 1 failed, 5 passed |
| 9 | ties re-ordered | K | 1 failed, 5 passed |
| 10 | 49 scores accepted | K | 1 failed, 5 passed |
| 11 | 51 scores accepted | K | 1 failed, 5 passed |
| 12 | artifact fixes counted | V, V-art | 2 failed, 4 passed |
| 13 | artifact loss discounted | V-art | 1 failed, 5 passed |
| 14 | bar from the fix table instead of p | V | 1 failed, 5 passed |
| 15 | spread with 1 language | V | 1 failed, 5 passed |
| 16 | flip tolerance 1e-3 | D | 1 failed, 5 passed |
| 17 | only `scores[0]` compared | D | 1 failed, 5 passed |
| 18 | plan hardcoded to 50 per question | P | 1 failed, 5 passed |
| 19 | read-once gate off | O | 1 failed, 5 passed |
| 20 | existing gte cache reused | C | 1 failed, 3 passed |
| 21 | sign test without fixes > losses | V | 1 failed, 5 passed |
| 22 | part 3 `>` for `≥` | V | 1 failed, 5 passed |
| 23 | part 3 bar 22 from `baselines-r9.json` | V | 1 failed, 5 passed |
| 24 | artifact fix counted for spread | V | 1 failed, 5 passed |
| 25 | promising label from raw fixes | V-art | 1 failed, 5 passed |
| 26 | `dev-verdict.json` sha check skipped | O | 1 failed, 5 passed |
| 27 | snapshot folder name unchecked | G2 | 1 failed, 3 passed |

All 27 mutants ran with rc=1; 0 survived.

## 5. Group counts
- middle 3, edges 3, bad 4.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0; 0 review comments.

NEXT: owner reviews the 10 red tests, then sends `GREEN`.
RED READY
REPORT COMPLETE
