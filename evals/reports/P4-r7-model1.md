# P4 round 7, model 1: `jinaai/jina-embeddings-v2-base-code` under the kept 6d stack

STATUS: COMPLETE

Brief: `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/qf-p4-r7-model1.md`. Lab only; the app was not touched.

## 0. Experiment proposal (written before any score) and the dev verdict

### Proposal

- Claim and tier: tier 0 (probe), as every round-6 step (`shared/data/runs/20261119-181439-p4-r6-base/PROPOSAL.md:8`). A "keep m1" result is a measurement, not a ship decision.
- Hypothesis H1: swapping the first-stage vector model from bge-small to model 1 lifts strict span-hit@5 of the kept stack `6d` on the dev 120.
- Null H0: the swap gives fewer than 6 dev fixes, any dev loss, or fixes in fewer than 3 languages, in either run ("keep bge-small").
- The one change: which model makes the first-stage vectors (passages and questions). Same chunks, name header, BM25 leg, RRF K=60, 50 per leg, depth 50, 6d reranker and its inputs, questions and scorer.
- Measure: strict span-hit@5 per dev question (the unit), from `retrieval.span_hit` over `read_end_line` (bge's 512-token view).
- Keep rule, fixed now: `m1-6d` vs bge `6d`, dev strict span-hit@5, in both runs: at least 6 fixes, 0 losses, fixes in at least 3 languages. Code: `code-models/wrapper_r7.py` `keep_rule`.
- Held-out 40 and GitHub 40 are scored and printed beside the verdict; they never decide it.
- Arms: `bge-base` and `bge-6d` (gate reruns, plus the first bge GitHub scores), `m1-base`, `m1-6d`. Run folders: `shared/data/runs/20261120-152608-p4-r7-bge-gate`, `20261120-152608-p4-r7-m1-base`, `20261120-152608-p4-r7-m1-6d`.
- Runs: 2. Run 1 embeds all 13936 distinct passages and all 200 questions. Run 2 re-embeds a seeded sample of 500 passages (seed 20261120) and all 200 questions; vectors must match run 1 within 1e-5.
- Settings: fastembed 0.9.1 ONNX fp32, no prefixes, mean pooling, L2 normalised, 768 dimensions, 8 threads, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`.
- Changed setting before run 1, from the brief's memory rules: token cap 2048 (not 8192), budget 8192 padded tokens (not 16384). Why: section 2, "Memory".
- Approval: the owner's go on the brief counts as approval (brief `:26`).
- Timing note: this section reached disk about one minute after run 1's embed process started (a write to the existing stub failed first). No score existed then; embedding scores nothing.

### Dev verdict

Written 2026-11-21, after the chain ended at 00:00:32, from `report_r7.py --dev-only` alone (dev 120 only); held-out and GitHub numbers were not opened yet.

- Verdict: **keep bge-small**. The owner keep rule fails in both runs.
- Run 1 and run 2 are the same: `m1-6d` has 1 fix (`R5-tsx-03`), 2 losses (`R4-typescript-12`, `R5-typescript-04`), fixes in 1 language. The bar is 6 fixes, 0 losses, 3 languages.
- Dev strict span-hit@5: `m1-6d` 98/120 vs `bge-6d` 99/120, both runs.
- A keep would have been a measurement only; this is a no-keep measurement, not a ship decision.

## 1. Result

- Changed: the round-7 wrapper now has run safety: batch-4 reranking, settings, safe writes, resume and a lane probe (`code-models/wrapper_r7.py:63-160`, `code-models/lane_probe.py`).
- Verified: model 1 scores 98/120 on dev against bge's 99/120; it gives 1 fix and 2 losses, so the verdict is keep bge-small (`code-models/output-r7-model1.md:167,410`).
- Blocker: none. The bge gate reproduces 6d-3 exactly, and all 4 arms are stable over 2 runs (`output-r7-model1.md:10-13,401-407`).
- Next: run model B (`nomic-ai/CodeRankEmbed`) in its own lane on this same wrapper and chain.

## 2. Setup

Gate 1, live files: `sha256sum -c` was run on the brief's 11 hashes, and it printed 11 `OK` with exit 0. The same check ran before each 6d arm (`logs/gate1-6d-<n>.out`).

| file | sha256 (brief = live) |
|---|---|
| `shared/retrieval.py` | f5d09745d27163f630bc59549c013295cc6b6574a55ea15a80e7e69bcfdd4795 |
| `shared/rerank.py` | 68a650e79e13de72c727020c2d38e5b7a3914be1d6759798c5f07696a9185920 |
| `shared/bm25.py` | c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7827 |
| `shared/units.py` | 881e7efe0a50390c3fbe6fc1393a509d9a41df1ad991f81fbee5deddd676c0f3 |
| `shared/scorer.py` | 0dbfa7232a1daa2cbd268caf06a265dc9dd75baa55143fd2ac9f4f39f1d5fca0 |
| `shared/names.py` | f8b3d4b4d316c15363ba80bff3ccee2aad4fe09b1d27423295609afa52e89ce5 |
| `line-windows/main.py` | 3e55805515fe59a7be0c8dd4b643384569c386621ed420acd058637ed87da77c |
| `shared/data/r4-chunks-line-windows+name.json` | f8868e262dbb769c481c6bb611255b7b0977973d5b8fa663a6d13b210d201f44 |
| `shared/queries-r5.json` | c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5 |
| `shared/queries-r6-heldout.json` | 7a5aee2ba2132b673017fa9c3c593950878224b58cb30c5d354718800962b5eb |
| `shared/queries-r7-github.json` | b85237298afcc0f82c23081699ea86240a63b03df7ac5b742d33321291d095e4 |

- Gate 2: the model 1 weight file `onnx/model.onnx` has sha256 63363fc178428b74620c6f3780cbc7191883fa5c7f84c0945c45eb5c4256733b. That equals `code-models/logs/download.json`, and the check printed `gate2 True`. The revision is 516f4baf13dec4ddddda8631e019b5737c8bc250.
- Card quotes (`code-models/cards/jinaai--jina-embeddings-v2-base-code.md`): `:13` "license: apache-2.0"; `:98` "Please apply mean pooling when integrating the model."; `:35` "it supports **8192** sequence length". The card names no query or passage prefix, so none is used. The bge baseline also sends its questions with no instruction (r2 row 4).
- Versions: fastembed 0.9.1, onnxruntime 1.32.0 (`.venv-app`). Threads: `EMBED_THREADS=8` and `OMP_NUM_THREADS=8` in every measured run (`run_r7.sh:9-11`).
- Token lengths (model 1's own tokenizer, special tokens included), from `output-r7-model1.md:420`: 13936 passages, min 11, median 101, p95 455, max 10758. Over 512: 68. Over 2048: 3. Over 8192: 1.
- Cuts: the cap was 2048 (budget 8192), so 3 passages were cut. All 3 are one-line windows of `ExcalidrawLogo.tsx` (lines 11, 29 and 37). Model 1 still reads the same line bge reads, and 0 gold spans are lost (`output-r7-model1.md:416-418`). At the 8192 cap, 1 passage would be cut. Questions: 0 over 512.
- Memory: the 6d runs peaked at 2.8 GB (bge) and 2.4 GB (m1), from the systemd scope journal lines. The embed peak was 3.78 GB (run 1 passages). Everything fits 16 GB.

### Run safety

- Batch proof (`shared/data/runs/20261120-222543-p4-r7-trial-batch/run-1/batch.json`): 20 saved pairs, batch 4 with the pool off against batch 64 with the pool on. The max abs diff is 0.0 and the order is the same. I loaded both scorers and confirmed batch 4 / pool `False` against batch 64 / pool `True`.
- 2 vs 8 threads, on the 64 longest inputs (614 to 2632 tokens before the cut): max abs diff 0.0, 0 questions change order, and the global order is the same (`...-trial-space/run-1/threads.json`).
- Trial shaped like the Space (16G, no swap, `AllowedCPUs=0,1`, 2 threads), on a 1% sample (100 pairs) plus 63 extra long inputs. Peak RSS was 2231 MB and the scope peak 2.1 GB. Seconds: load 1.0, sample 18.47 (0.185 s per pair), longest 20.9 (0.33 s per pair).
- Projections (with a 20% margin): Space, 37.0 min per 6d run and 148 min for 4 runs. Lab (8 threads), 17.7 min per run and 70.8 min for 4 runs.
- Real lab wall time for the 4 runs was 91 min (22:29:40 to 00:00:32). That is 28% over the lab projection, because the 1% sample under-weights long inputs. It is still under 3 hours.
- Power-cut drill (`...-trial-drill`): `kill -9` of pid 698229 after `PROGRESS done=1 total=80`, giving exit 137. No run JSON existed, so none was torn. The probe said `EXITED rc=137`, and resume said `redo` and renamed the 4 log files to `.crash`. The redo exited 0, and its ranks and scores equal the uninterrupted Space trial (True, True, 95 questions). Result: PASS.
- Probe verdicts seen: `RUNNING pid 711569 done None->8` (bge 6d run 1, live, 60 s window); `EXITED rc=137 exit file present` (drill).

## 3. Gate

- bge 6-base, runs 1 and 2: 0 of 160 dev + held-out lists differ from `20261119-181439-p4-r6-base` (all 50 per question), with dev 88/120 and held-out 19/40 (`output-r7-model1.md:10-11`).
- bge 6d, runs 1 and 2, at batch 4 with the pool off: 0 of 160 differ from `20261120-103916-p4-r6-6d-3`, with dev 99/120 and held-out 23/40 (`:12-13`). Gate 3 passes.
- GitHub baseline (first bge GitHub scores, both runs the same): `bge-base` 24/40 and `bge-6d` 28/40 strict span-hit@5 (`:302-305`).

## 4. Model 1

The one change: the first-stage vector model, for both passages and questions. Everything else is the same: chunks, name header, BM25 leg, RRF, depth 50, reranker, inputs, questions and scorer.

| set | arm | span@5 | alt@5 | unit@5 | near@10 | span recall@10/20/50 | unit recall@50 | source |
|---|---|---|---|---|---|---|---|---|
| dev 120 | bge-base | 88 | 90 | 91 | 93 | 97/102/109 | 113 | `:19-20` |
| dev 120 | bge-6d | 99 | 103 | 104 | 101 | 105/106/109 | 113 | `:21-22` |
| dev 120 | m1-base | 87 | 90 | 91 | 91 | 96/105/111 | 114 | `:23-24` |
| dev 120 | m1-6d | 98 | 102 | 103 | 100 | 103/107/111 | 114 | `:25-26` |
| held-out 40 | bge-base / bge-6d | 19 / 23 | - | 21 / 23 | 21 / 25 | 24/29/32, 27/30/32 | 33 / 33 | `:204-207` |
| held-out 40 | m1-base / m1-6d | 18 / 23 | - | 24 / 22 | 23 / 25 | 26/29/32, 27/31/32 | 33 / 33 | `:208-211` |
| GitHub 40 | bge-base / bge-6d | 24 / 28 | - | 22 / 22 | 25 / 30 | 29/31/32, 29/32/32 | 33 / 33 | `:302-305` |
| GitHub 40 | m1-base / m1-6d | 27 / 28 | - | 21 / 21 | 28 / 30 | 31/33/34, 30/32/34 | 30 / 30 | `:306-309` |

- Per language (run 1): span hit@1/hit@5/MRR@10, unit hit@5, inside/past (crossing for GitHub) and recall are in `output-r7-model1.md:32-39` (dev). The held-out and GitHub per-language tables follow their set tables. The GitHub crossing question gets its own cell (`crossing:0/1` or `1/1` per arm), so `r5_scores` handles it.
- 2-run match: for every arm, run 1 equals run 2 on dev, held-out and GitHub (0 lists differ, seconds excluded; `:401-407`). The run-2 vectors (500 passages + 200 questions) match run 1 with max abs diff 0.0 (`:414-415`). `network_calls` is 0 in every run JSON and every embed `facts.json`.
- Flip table, m1-6d against bge-6d. Dev: fix `R5-tsx-03`; losses `R4-typescript-12`, `R5-typescript-04` (`:97,149,158,167`). Held-out: fix `R6-typescript-06`, loss `R6-typescript-01` (`:269`). GitHub: fix `R7-tsx-01`, loss `R7-typescript-09` (`:379`).
- Secondary row (no verdict), vector swap alone, m1-base against bge-base: dev 6 fixes and 7 losses (87 against 88); held-out 4 and 5; GitHub 6 and 3 (`:168,270,380`).
- Keep rule: **keep bge-small**. Each run has 1 fix, 2 losses and 1 language, below the bar of 6 fixes, 0 losses and 3 languages (`:410-411`).
- Recall@50 bound: bge 6-base has 109/120 span recall@50 and m1-base has 111/120. Model 1 beats the bound by 2, so it could in principle lift 6d. But the reranker turns its lists into 98, not more.
- Top-10 diff against round 5 (expected for model 1, count only): 120 of 120 dev questions for m1-base, 0 for bge-base.
- Gold lost by the 50 cut (in a leg's own top 200, not in the fused 50, span), dev: bge 9 (vector 7, BM25 6), m1 8 (vector 7, BM25 3) (`:197-198`). Held-out: bge 6, m1 7 (`:295-296`). GitHub: bge 7, m1 5 (`:398-399`).
- GAP-01 (no chunk for the gold file): 0 dev, 0 held-out and 0 GitHub questions (`:413`). So "GitHub reachable" is all 40, and its table equals the all-40 table (`:315-322`). With no unreachable ids, no pin byte sizes were needed.
- Time: embed run 1 took 804.6 s for passages and 3.8 s for questions. Base ranking took 24.0 s / 15.2 s (m1, stored vectors) against 341.9 s / 263.6 s (bge, embeds live). 6d rank took 1350.9 s / 1280.4 s (m1, 8.4 / 8.0 s per question) against 1384.8 s / 1424.5 s (bge).
- Vector bytes: 14396 chunks × 768 × 4 = 44,224,512, against bge's 22,112,256 (`:419`).
- Run settings: every 6d run JSON carries `settings` (reranker onnx sha256 0ef3f797…6012, batch 4, `mem_arena` false, threads 8, max length 1024, fastembed 0.9.1, onnxruntime 1.32.0). The 4 base runs date from before that change, so they have no `settings` key. They hold no reranker scores and were reused as the brief allows.

## 5. Summary table

| arm | dev | with-alternates | held-out | GitHub all | GitHub reachable | unit-hit@5 (dev) | near@10 (dev) | recall@50 (dev span) | gold lost by 50 cut (dev) |
|---|---|---|---|---|---|---|---|---|---|
| bge-base | 88 | 90 | 19 | 24 | 24 | 91 | 93 | 109 | 9 |
| bge-6d | 99 | 103 | 23 | 28 | 28 | 104 | 101 | 109 | 9 (its base) |
| m1-base | 87 | 90 | 18 | 27 | 27 | 91 | 91 | 111 | 8 |
| m1-6d | 98 | 102 | 23 | 28 | 28 | 103 | 100 | 111 | 8 (its base) |

## 6. Tests

Commands (run from `code-models/`, `PYTHONDONTWRITEBYTECODE=1`):
- `.venv/bin/python -m pytest -q -p no:cacheprovider test_embed.py test_store.py test_lane_probe.py` gave `13 passed, 3 subtests passed`, exit 0.
- `../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_wrapper_r7.py test_wrapper.py` gave `23 passed, 9 subtests passed`, exit 0.

| test (node id under `code-models/`) | group | first red line |
|---|---|---|
| `test_lane_probe.py::TestProbe::test_done_grows_10_to_14_with_the_same_pid_and_start_time_is_running` | middle | `ModuleNotFoundError: No module named 'lane_probe'` |
| `test_lane_probe.py::TestProbe::test_one_read_alone_is_unknown_even_with_a_done_line` | edge | `TypeError: 'NoneType' object is not subscriptable` |
| `test_lane_probe.py::TestProbe::test_done_unchanged_but_a_waiting_mem_line_newer_than_read_1_is_waiting_mem` | edge | `AssertionError: 'STALLED' != 'WAITING-MEM'` |
| `test_lane_probe.py::TestProbe::test_pid_alive_with_another_start_time_is_dead` | bad | `AssertionError: 'RUNNING' != 'DEAD'` |
| `test_wrapper_r7.py::TestResumeCheck::test_torn_and_other_settings_arms_go_to_crash_and_only_the_good_arm_is_reused` | bad | `AttributeError: module 'wrapper_r7' has no attribute 'resume_check'` |
| `test_wrapper_r7.py::TestRerankSettings::test_6d_scores_at_batch_4_with_the_pool_off_and_says_so_in_the_run_json` | middle (extra) | `KeyError: 'batch_size'` |
| `test_wrapper_r7.py::TestSwapReachesTheVectorLeg::test_vector_leg_scores_are_the_one_hot_cosines` | middle (extra) | green on live code; red under the `swap-not-patched` mutation: `Lists differ: [..., 0.7978719386944566] != [..., 1.0]` |
| `test_wrapper_r7.py::TestWrapperSwap::test_one_hot_swap_gives_hand_top1_depth_and_span_hits_equal_to_plain_run_r6` | middle, plus bad (strict_hit break) | break proof: `R5-python-08': 1, 'R5-python-09': 1} != {... None, None}` |
| `test_wrapper_r7.py::TestLegSaving::test_each_leg_saves_its_own_top_200_and_the_fused_50_stays_as_it_was` | middle | earlier session (before the power cut): red line not recorded; mutation `legs-50` killed |
| `test_wrapper_r7.py::TestRerankBase::test_rerank_reads_the_base_folder_it_was_given` | middle | earlier session: not recorded; mutation `no-repoint` killed |
| `test_wrapper_r7.py::TestRerankBase::test_rerank_left_on_the_bge_base_raises_base_mismatch_before_scoring` | bad | earlier session: not recorded; mutation `no-basemismatch` killed |
| `test_wrapper_r7.py::TestGithubSet::test_github_hit5_and_recall50_are_hand_counts_and_dev_is_unchanged` | middle | earlier session: not recorded; mutation `github-as-dev` killed |
| `test_wrapper_r7.py::TestGithubSet::test_a_github_file_changed_by_one_byte_fails_the_gate_before_any_scoring` | bad | earlier session: not recorded; mutation `github-gate-off` killed |
| `test_wrapper_r7.py::TestKeepRule::test_six_fixes_in_three_languages_no_loss_in_both_runs_keeps_m1` | middle | earlier session: not recorded; mutation `keep-bar-7` killed |
| `test_wrapper_r7.py::TestKeepRule::test_held_out_and_github_worse_for_m1_never_change_a_dev_keep` | middle | earlier session: not recorded |
| `test_wrapper_r7.py::TestKeepRule::test_edges_below_the_bar_keep_bge_small` (4 subtests: 5 fixes, 6 in 2 languages, 9 with 1 loss, run 2 fails) | 4 edges | earlier session: not recorded; mutations `keep-bar-5`, `keep-langs-2`, `keep-losses-ok`, `keep-one-run` killed |
| `test_wrapper_r7.py::TestSideScores::test_three_hand_questions_give_near10_and_with_alternates_counts` | middle | earlier session: not recorded; mutations `near-11`, `alt-ignored` killed |
| `test_wrapper_r7.py::TestUnreachableGold::test_gold_file_with_no_chunk_in_its_repo_is_listed_and_dropped_alone` | middle | earlier session: not recorded; mutation `unreach-file-only` killed |
| `test_wrapper_r7.py::TestCutCounts::test_fake_lengths_give_counts_over_each_of_three_caps` | edge | earlier session: not recorded; mutation `cut-ge` killed |
| `test_wrapper_r7.py::TestCrossingCell::test_a_crossing_question_is_counted_in_its_own_cell_and_in_all` | edge [existing] | break proof: `AssertionError: {'all': {'10': 1, '20': 2, '50': 2}} != {'crossing': ...}` |
| `test_embed.py::TestTokenBudgetBatches::test_hand_lengths_give_longest_first_batches_within_the_padded_budget` | middle | earlier session: not recorded; mutations `batch-shortest`, `batch-raw-tokens`, `batch-lt` killed |
| `test_store.py::TestKeyParts::test_an_entry_stored_for_another_model_role_or_prefix_is_never_returned` | bad [existing] | break proof: `store.StaleVector: stored entry f29da078abef does not match its key on role` (an error, as the review note said) |

- Break proofs ran on scratch copies, never on `shared/`. In the crossing proof, `sd` changed both copies of the line (`retrieval.py:215` and `:1224`). The test still names `recall_at` at `:1224`.
- `test_embed.py:132` was not changed. Its two texts both count 5 fake tokens (`len(text.split()) + 2`), so longest-first keeps input order and the pinned order `["x = 1", "y = 22", "z = 333"]` still holds.
- Test Rigor Check: every expectation is a hand-worked literal. No real model loads in a unit test; the reranker is the recording `ReverseScorer`/`KwScorer`, and the probe uses a fake `/proc` and clock. No source greps.
- One-at-a-time note: the 3 later probe tests were written in one edit, but each ran alone and was red before its code.

Mutation check (scratch copy per mutation, script `.../scratchpad/mut/run_mut.py`): 27 of 27 killed after the added test, and 26 of 27 before it.

| mutation | file | killed by |
|---|---|---|
| keep bar 5 / 7, languages 2, losses allowed, one run enough | `wrapper_r7.py` | `TestKeepRule` |
| near slack 11, alternates ignored | `wrapper_r7.py` | `TestSideScores` |
| unreachable by file only | `wrapper_r7.py` | `TestUnreachableGold` |
| leg depth 50 | `wrapper_r7.py` | `TestLegSaving` |
| no base repoint, no BaseMismatch | `wrapper_r7.py` | `TestRerankBase` |
| GitHub gate off, GitHub scored with dev file | `wrapper_r7.py` | `TestGithubSet` |
| embedder swap not patched | `wrapper_r7.py` | SURVIVED `TestWrapperSwap`; killed by the new `TestSwapReachesTheVectorLeg` |
| resume: no settings compare, no parse, no rename | `wrapper_r7.py` | `TestResumeCheck` |
| reranker batch 64, pool on | `wrapper_r7.py` | `TestRerankSettings` |
| cut count `>=` | `wrapper_r7.py` | `TestCutCounts` |
| probe: one read decides, `done >=`, pid without start time, WAITING-MEM ignored | `lane_probe.py` | `test_lane_probe.py` |
| batching: shortest first, raw tokens, `<` budget | `embed.py` | `TestTokenBudgetBatches` |

## 7. Group counts

| group | brief | tests | difference |
|---|---|---|---|
| middle | 10 | 12 | +2: the batch-4 / pool-off scorer and its `settings` (from the memory rules, a new path with no case in the brief), and the vector-leg swap proof (closes a surviving mutation) |
| edges | 8 | 8 | none (the 4 keep-rule edges are subtests of one test) |
| bad | 6 | 6 | none (the strict_hit break uses the middle wrapper-swap test, as the brief says) |

## 8. Template checklist (items 1-5)

1. Before/after table: yes. It is `code-models/report_r7.py:98-112`, with output at `output-r7-model1.md:43-167`.
2. Score bars: yes. They are `report_r7.py:30-33`, with output at `output-r7-model1.md:19-26`.
3. Repeat runs: yes, and they say "seconds excluded". They are `report_r7.py:146-152`, with output at `output-r7-model1.md:401-407`.
4. README sections: yes, `code-models/README.md` (new; what it shows, candidates, setup, run, what to look for, expected output, key takeaway).
5. Failure details: yes. They are `report_r7.py:115-121`, with output at `output-r7-model1.md:169,271,381`.

## 9. Gap to 114

- m1-6d scores 98/120, which is 16 short of 114. bge-6d scores 99/120, which is 15 short.
- Recall@50 for m1-base is 111/120. A perfect re-sort of its top 50 could reach 111 at most, so 114 is out of reach of any reranker on this first stage alone.
- The 8 dev golds that sit in a leg's top 200 but not in the fused 50 point at the next step: feed the reranker both legs' 50 (a later lane, per the brief).

## Deviations

- Brief line cites `chain_6d_r7.sh:112` and `run_r7.sh:139`; the files were 20 and 19 lines. The cited content was at `:12` and `:14-15`. Both are fixed (16G, no swap, `nocap` removed). Recorded in `shared/data/code-models/r7-jina-v2/logs/DEVIATIONS.md`.
- Run JSON writes: `retrieval.py:1339` opens the file before its dump. The wrapper replaces that empty placeholder atomically (temp + fsync + `os.replace`), because `os.link` cannot target an existing name. A cut before the replace leaves an empty file, and the resume check redoes the arm. Recorded in DEVIATIONS.md.
- Ledger (`20261120-152608-p4-r7-m1-6d/DEVIATIONS.tsv`): 2 rows, the batch-4/pool-off/16G change and the `6d-1.crash` redo.
- New non-test code for the whole round-7 lane is above the 500-line guide: `wrapper_r7.py` 404, `report_r7.py` 200, `trial_r7.py` 146, `embed_r7.py` 109, `lane_probe.py` 84. This session added about 360 of those lines. Nothing is left to list.
- Owner TDD rule 6 says to stop after the red tests for review. This brief's STOP bar asks for finished runs, so I followed the brief.
- No fresh verifier lane was run. This lane is itself the one job of the brief.

NEXT: launch model B (`nomic-ai/CodeRankEmbed`) as its own lane on `wrapper_r7.py` and `chain_6d_r7.sh`.
REPORT COMPLETE
