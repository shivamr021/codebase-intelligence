# P4-zerogpu: can jina, gte and Qwen rerank under 3 s per question on a free ZeroGPU Space?

Status: DONE (reopened 2026-11-22 on the owner's go; ZeroGPU rows measured on `shivamr021`). All three models have a row. Unit tests exit 0. The probe Space is paused.

## 0. Experiment proposal and facts re-check

Experiment proposal (tier 0 probe, hypothesis, measure, arms, schedule, quota rule, gates): `/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/20261121-130126-p4-zerogpu/PROPOSAL.md`. stimulus_diff exit 0. Approved by the owner's go ("Ok, lets test it out") plus the later rulings (Qwen on the 6 canary questions, queue split, host account `shivamr021`).

Docs re-fetch of `https://huggingface.co/docs/hub/spaces-zerogpu`, 2026-11-22, HTTP 200. `FALLBACK:TOOL mcp__fetch__fetch->xh because the fetch tool is not installed in this session`. Every fact the owner approved is unchanged: up to 2 free ZeroGPU Spaces (verified email, account older than 30 days), Gradio SDK only, free daily quota 5 minutes, reset exactly 24 hours after the first GPU usage, `large` = half RTX Pro 6000 Blackwell 48 GB at 1x quota, `xlarge` 2x (never used), PyTorch 2.8.0 to 2.13.0, Python 3.12.12 / 3.10.13.

Owner rulings since the proposal:
- 2026-11-22: host account is `shivamr021`, Space private (was `jarvisonplay`).
- 2026-11-22 18:28: pass 2 runs at once, same hour as pass 1, "we don't care about at which hour it runs". This replaces the different-hours condition of brief line 53. Both passes are labelled "same hour, owner ruling". The 19:00 timer was killed before it ran (PID 1710821, confirmed gone; no p2 file existed before the start).

Deviations, each with its reason:
- `FALLBACK:VERSION gradio sdk_version 6.32.0->5.49.1 because the first build failed: transformers 4.57.6 (the lab version) needs huggingface-hub<1.0, gradio 6.32.0 needs >=1.16.0`. Model code and scores are not affected. Space ran torch 2.8.0+cu128, transformers 4.57.6 (`/info` reply).
- Queue part (a) as the brief defined it (poll `job.status()` for PROCESSING) is not trustworthy, see section 4. I added a no-GPU round-trip floor (12 `/info` calls twice, no quota) and part (e) "beyond floor". This is an addition, not a replacement.

## 1. Result

- Done: all three models measured on a private ZeroGPU Space, two passes (jina, gte n=20; Qwen n=6), `summary.out`.
- gte fits 3 s (warm p90 2.56 and 2.57 s, rank-5 20/20); jina fits in pass 2 only (NOISY); Qwen does not fit.
- Floor: an empty call already takes about 1.8 s from this machine, so only about 1.2 s is left for GPU work.
- Next: owner decides on gte; Space paused, deletion is the owner's call. Report path is this file.

Facts:
- Space URL: https://huggingface.co/spaces/shivamr021/p4-zerogpu-probe. Visibility private. Hardware `zero-a10g` (ZeroGPU), size `large`, `@spaces.GPU(duration=20)`.
- Paused: yes. `get_space_runtime` printed `stage PAUSED`, `private True` after `HfApi().pause_space`.
- Network calls: 98 probe calls to the Space (ledger rows) + 24 no-GPU `/info` round trips + 2 `/info` checks. About 30 further calls to huggingface.co for docs, whoami, space info, create, 2 uploads, runtime polls and 3 log fetches were not counted one by one (`UNPROVEN` exact total).
- Quota used: 63.79 s of 240 s by the lane's ledger (in-function seconds from the Space's own timer). The account's real quota meter was not read, so the true charge (it may include GPU start and model move) is `UNPROVEN`. No quota block, no paid credits, no `xlarge`.
- Final non-test lines: 461 (`client.py` 47, `ledger.py` 23, `match.py` 15, `sample.py` 21, `prepare.py` 69, `deploy.py` 26, `probe.py` 54, `summary.py` 83, `noop.py` 11, `space/app.py` 101, `space/app_core.py` 11, wc over those files). Under 500.

## 2. Setup

- Lane folder `P4/zerogpu-probe/`; own venv `.venv` (uv): Python 3.13.16, pytest 9.2.0, gradio_client 2.7.2, huggingface_hub 2.4.0. Space pins: torch 2.8.0, transformers 4.57.6, gradio sdk 5.49.1 (`space/requirements.txt`, `space/README.md`).
- Run folder: `P4/shared/data/runs/20261121-130126-p4-zerogpu/`: `sample.json`, `requests.json`, `reference.json`, `manifest.json`, `PROPOSAL.md`, `calls-<model>-p1|p2.jsonl`, `ledger.jsonl`, `probe-<model>-p1|p2.out`, `noop-18h.out`, `noop-18h-b.out`, `summary.out`, `pytest-final.out`.
- Space revisions (from `/info`): jina `9cfeff2d...`, gte `f7481e60...`, Qwen `e61197ed...`. fp32, batch 4, max length jina 1024, gte 8192, Qwen 8192, as the lab.
- Reference caches: jina fastembed ONNX (batch 4, max 1024), gte and Qwen torch fp32 CPU. The Space runs torch fp32 on GPU for all three.
- Sample, fixed before any call, seed 20261121: 20 dev questions for jina and gte (0 swaps), 6 canary questions for Qwen (row label `n=6, long-input canary (14,556-21,547 tokens)`). Data sent: query and chunk text only, pair numbers "0".."49" as ids.
- Schedule per model and pass: 1 cold call (sample question 1), then 20 warm calls (Qwen 6). Cold is only first-call-after-wake in pass 1; the pass 2 first call is labelled cold in the files but the Space was awake, so it is not reported as cold. Qwen's pass 1 "cold" is the third model on an awake Space: cold here means first call of that model.
- Hours (IST): pass 1 18:17-18:19 for the three models, pass 2 18:28-18:31. All calls are hour 18. Same hour, owner ruling.
- `space/app.py`, `probe.py`, `summary.py`, `noop.py` have no unit tests. They were checked against live data: jina pass 1 sorted warm e2e (18th of 20 = 4.856 s) equals `summary.out` p90 4.86.

## 3. Gate result

Gate: every sampled question's scores returned in request order and in the right count (client raises otherwise; no call raised), and match computed against the lab caches. 98 of 98 calls returned. Local gates: stimulus_diff exit 0; unit tests exit 0.

## 4. Arms

Command per model and pass: `env -u HF_TOKEN python probe.py <model> <p1|p2>`; each exit 0 (`probe-*-p*.out`).

Per-model table (seconds; warm = 20 calls, Qwen 6; overhead = end-to-end minus in-function; rank-5 = same top-5 set as the lab fp32 cache; max abs diff = largest score difference over all pairs of the model's questions):

| Model | Cold e2e (in-function) | Warm e2e median/p90/max, pass 1 | Warm e2e median/p90/max, pass 2 | In-function median/p90/max (both passes) | Overhead median (p1/p2) | Rank-5 match | Max abs diff | Verdict |
|---|---|---|---|---|---|---|---|---|
| jina | 3.60 (0.59) | 2.51/4.86/10.30 | 2.37/2.56/2.70 | 0.37/0.42/0.64 | 2.14 / 2.00 | 20/20 + 20/20 | 4.89e-06 | NOISY: p90 passes in pass 2 (2.56), fails pass 1 (4.86); p90 ratio 1.898. Failing part: GPU grab wait on 3 pass-1 calls (8.24, 6.75, 2.59 s). Not proven to fit. |
| gte | 6.40 (4.71) | 2.39/2.56/2.60 | 2.39/2.57/6.17 | 0.41/0.45/1.94 | 1.99 / 1.98 | 20/20 + 20/20 | 1.39e-05 | `fits 3 s` (p90 2.56 and 2.57, ratio 1.004). One pass-2 call took 6.17 s (grab 2.40 s, in-function 1.94 s). |
| Qwen `n=6, long-input canary (14,556-21,547 tokens)` | 3.01 (1.42) | 3.36/3.61/3.61 | 4.25/5.98/5.98 | 1.61/1.87/1.93 | 1.78 / 2.50 | 6/6 + 6/6 | 1.09e-05 | No fit: p90 3.61 and 5.98 (ratio 1.656, NOISY). Failing part: in-function 1.6-1.9 s plus the 1.8 s floor; pass 2 adds GPU grab waits up to 2.28 s. |

Notes: jina max abs diff is float-noise size although its reference is fastembed ONNX, so ONNX and torch fp32 agree here. Cold gte (4.71 s in-function) includes first-use GPU warm-up.

Full tables (`summary.out`, command `python summary.py p1 p2`, exit 0):

| Model | Pass (hour IST) | n | Cold e2e (in-fn) | Warm e2e med/p90/max | In-function med/p90/max | Overhead med/p90/max | Queue share med | Rank-5 | Max abs diff | p90<=3.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| jina | p1 (18) | 20 | 3.60 (0.59) | 2.51/4.86/10.30 | 0.36/0.62/0.64 | 2.14/4.25/9.68 | 1.06 (2/20 seen) | 20/20 | 4.89e-06 | NO |
| jina | p2 (18) | 20 | n/a (Space awake) | 2.37/2.56/2.70 | 0.37/0.39/0.42 | 2.00/2.16/2.33 | nan (0/20 seen) | 20/20 | 4.89e-06 | yes |
| gte | p1 (18) | 20 | 6.40 (4.71) | 2.39/2.56/2.60 | 0.41/0.44/0.44 | 1.99/2.15/2.21 | nan (0/20 seen) | 20/20 | 1.39e-05 | yes |
| gte | p2 (18) | 20 | n/a (Space awake) | 2.39/2.57/6.17 | 0.42/0.48/1.94 | 1.98/2.13/4.23 | 0.83 (1/20 seen) | 20/20 | 1.39e-05 | yes |
| qwen | p1 (18) | 6 | 3.01 (1.42) | 3.36/3.61/3.61 | 1.58/1.66/1.66 | 1.78/1.96/1.96 | 0.81 (6/6 seen) | 6/6 | 1.09e-05 | NO |
| qwen | p2 (18) | 6 | n/a (Space awake) | 4.25/5.98/5.98 | 1.75/1.93/1.93 | 2.50/4.05/4.05 | 0.80 (6/6 seen) | 6/6 | 1.09e-05 | NO |

No-GPU round-trip floor (median of noop-*.out): 1.782 s

| Model | Part | median/p90/max s (all warm calls, all passes) |
|---|---|---|
| jina | (a) gradio queue wait | 2.40/2.50/2.50 (n=2) |
| jina | (b) GPU grab wait | 0.10/0.14/8.24 (n=40) |
| jina | (c) in-function | 0.37/0.42/0.64 (n=40) |
| jina | (d) rest | -0.87/-0.84/-0.84 (n=2) |
| jina | (e) beyond floor = e2e - floor - grab - in-function | 0.11/0.34/0.55 |
| jina | split unknown (PROCESSING never seen) | 38 of 40 calls |
| gte | (a) gradio queue wait | 2.70/2.70/2.70 (n=1) |
| gte | (b) GPU grab wait | 0.10/0.14/2.40 (n=40) |
| gte | (c) in-function | 0.41/0.45/1.94 (n=40) |
| gte | (d) rest | -0.87/-0.87/-0.87 (n=1) |
| gte | (e) beyond floor = e2e - floor - grab - in-function | 0.08/0.26/0.33 |
| gte | split unknown (PROCESSING never seen) | 39 of 40 calls |
| qwen | (a) gradio queue wait | 2.55/2.60/2.60 (n=12) |
| qwen | (b) GPU grab wait | 0.10/1.46/2.28 (n=12) |
| qwen | (c) in-function | 1.61/1.87/1.93 (n=12) |
| qwen | (d) rest | -0.84/-0.71/-0.64 (n=12) |
| qwen | (e) beyond floor = e2e - floor - grab - in-function | -0.11/-0.00/0.08 |
| qwen | split unknown (PROCESSING never seen) | 0 of 12 calls |

p90 ratio jina: 1.898 NOISY
p90 ratio gte: 1.004 ok
p90 ratio qwen: 1.656 NOISY

ledger: 98 calls, cumulative in-function 63.79 s of 240 s cap
  jina: 42 calls, 16.70 s, mean 0.398 s per call
  PROJECTION jina: 300 s / 0.387 s mean warm in-function = 775 questions per day per free account
  gte: 42 calls, 24.77 s, mean 0.590 s per call
  PROJECTION gte: 300 s / 0.454 s mean warm in-function = 661 questions per day per free account
  qwen: 14 calls, 22.32 s, mean 1.594 s per call
  PROJECTION qwen: 300 s / 1.616 s mean warm in-function = 186 questions per day per free account


Reading the queue split (owner: "we also measure how much time the queue consumes"):
- Part (a) as specified (client send to the first poll that shows PROCESSING) is INVALID: it reads 2.4-2.7 s, which is more than the call has left (part (d) rest comes out negative, -0.64 to -0.87 s). PROCESSING reaches the client late, after the function has already started. It was seen in only 2 of 40 jina, 1 of 40 gte, and 12 of 12 Qwen warm calls, so "queue share" is `UNPROVEN`; the table prints it with its seen count.
- What is measured and sound: (b) GPU grab wait, server clock, median 0.10 s for all three models, p90 0.14 s for jina and gte, 1.46 s for Qwen; max 8.24 s (jina pass 1), 2.40 s (gte), 2.28 s (Qwen). (c) in-function. (e) beyond-floor is about 0.1-0.3 s p90 for jina and gte.
- The no-GPU floor: an `/info` call that touches no GPU takes median 1.78-1.82 s end to end from this machine (24 calls). About 1.8 s of the 2.0 s overhead of every call is this fixed network and Gradio cost, not queue and not GPU. It is the main reason the 3 s bar is tight. The floor depends on where the client sits; a client in a Space next to the Hub may see less (`UNPROVEN`, not tested).
- Two passes ran in the same hour (owner ruling), so the NOISY ratios say nothing about time of day.

PROJECTION (300 s free daily quota / mean warm in-function seconds per question, in-function only, real charge `UNPROVEN`): jina 775, gte 661, Qwen 186 questions per day per free account.

Quota ledger summary: 98 rows, cumulative 63.79 s of 240 s (jina 16.70 s in 42 calls, gte 24.77 s in 42, Qwen 22.32 s in 14). No call refused.

Not run: bf16 row. `DEFER:P4-ZG-BF16` (optional in the brief, quota would allow it: about 64 s counted so far; the stop bar is met without it).

## 5. Summary table

| Model | n | Cold | Warm median/p90/max (pass 1; pass 2) | In-function | Queue share of end-to-end | Rank-5 match | Max abs diff | Verdict |
|---|---|---|---|---|---|---|---|---|
| jina | 20 | 3.60 s | 2.51/4.86/10.30; 2.37/2.56/2.70 | 0.37 s median | `UNPROVEN` (a invalid); grab wait median 0.10 s | 20/20, 20/20 | 4.89e-06 | NOISY, not proven to fit |
| gte | 20 | 6.40 s | 2.39/2.56/2.60; 2.39/2.57/6.17 | 0.41 s median | `UNPROVEN`; grab wait median 0.10 s | 20/20, 20/20 | 1.39e-05 | `fits 3 s` |
| Qwen (n=6, long-input canary) | 6 | 3.01 s | 3.36/3.61/3.61; 4.25/5.98/5.98 | 1.61 s median | `UNPROVEN`; grab wait median 0.10 s | 6/6, 6/6 | 1.09e-05 | no fit |

## 6. Tests

Command: `cd P4/zerogpu-probe && PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider -v`. Exit code 0, `14 passed in 0.04s` (full output `pytest.out`). Unit tests load no model and make no network call; fake clock and fake Space/Job objects in `fakes.py`.

### Test Rigor Check

| # | Test (file) | Group | Break it catches | First red line |
|---|---|---|---|---|
| 1 | `test_two_questions_from_each_of_ten_length_bands` (test_sample.py) | middle, new | picker that ignores bands | `ModuleNotFoundError: No module named 'sample'` |
| 2 | `test_question_missing_from_a_reference_cache_is_swapped_for_the_next_seeded_one` (test_sample.py) | EXTRA | no swap, or dropped without replacement | `TypeError: pick_sample() got an unexpected keyword argument 'usable'` |
| 3 | `test_rows_carry_running_total_and_survive_reload` (test_ledger.py) | middle, new | total that restarts or is lost on reload | collection error, no module `ledger` |
| 4 | `test_call_that_would_land_exactly_on_cap_is_refused` (test_ledger.py) | edge, new | `<=` at the cap | `TypeError` (`Ledger()` has no `cap`) |
| 5 | `test_same_rank5_set_and_largest_difference_reported` (test_match.py) | middle, new | signed or mean diff, wrong end of the sort | collection error, no module `match` |
| 6 | `test_tie_at_rank_5_and_6_follows_the_lab_pool_order` (test_match.py) | edge, new | ties broken the wrong way | none: passed on first run (see note) |
| 7 | `test_pool_with_fewer_than_six_pieces_compares_without_crashing` (test_match.py) | edge, new | index past the end | none: passed on first run (see note) |
| 8 | `test_different_rank5_set_is_not_a_match` (test_match.py) | bad, new | match check that marks every question a match | none: passed on first run (see note) |
| 9 | `test_queue_split_wall_seconds_hour_and_request_are_recorded` (test_client.py) | middle, new | wrong request, wrong wait span, wrong rest, share without grab, UTC hour | `TypeError` at `test_client.py:17` (new arguments) |
| 10 | `test_reply_with_fewer_scores_than_pairs_raises` (test_client.py) | bad, new | truncated reply kept | `Failed: DID NOT RAISE` |
| 11 | `test_reply_with_pairs_in_another_order_raises` (test_client.py) | bad, new | scores matched to wrong chunks | `Failed: DID NOT RAISE` |
| 12 | `test_call_finished_before_any_poll_saw_processing_leaves_gradio_wait_unknown` (test_client.py) | EXTRA | crash or made-up wait | `TypeError` at `client.py:34` |
| 13 | `test_summary_median_p90_and_max_use_nearest_rank_p90` (test_client.py) | EXTRA | p90 as max, wrong median | failed (no `summarize`) |
| 14 | `test_serve_uses_the_named_models_scorer_echoes_ids_and_times_gpu_grab_and_scoring` (test_app_core.py) | middle, new | wrong scorer, ids not echoed, wrong grab or in-function timing | collection error, then `TypeError` at `test_app_core.py:29` after the queue-split edit |

Note on tests 6, 7, 8: the match code already used a stable sort and a set compare, so these passed on their first run and have no red line. Their protection is shown by the mutation table (mutants "ties broken by reverse pool order", "top 4", "every question a match", "signed diff" fail them). This is a departure from red-first; no other test was written green-first.

Departure on tests 10 and 11: both were written, then each run alone and seen red, before the check code was added (not one test then code, then the next).

### Group counts against the brief's reasons

- Middle: 5 required (sample picker, ledger, match, client, app code), 5 present (tests 1, 3, 5, 9, 14).
- Edges: 3 required (cap exactly 240, tie at rank 5/6, fewer than 6 pieces), 3 present (tests 4, 6, 7).
- Bad: 3 required (fewer scores, wrong order, match-all marks every question), 3 present (tests 8, 10, 11).
- EXTRA, not on the orchestrator's list: 3 (tests 2, 12, 13). I added them because the code has the behavior (swap, unknown wait, p90) and a wrong p90 or swap would produce a wrong verdict. Drop them if the list is meant to be strict.
- Total 14.

### Mutation table (24 mutants on copies, full suite each; `P4`-side script in the scratchpad `mutate.py`)

All 24 caught, 0 missed. One mutant ("wrong scorer") was MISSED on the first pass because the target scorer was first in the dict; I changed the test (`test_app_core.py`, dict order jina then gte) and it is caught now.

| File | Mutation | Caught by |
|---|---|---|
| ledger.py | cap uses `<=` | test 4 |
| ledger.py | total not reloaded | test 3 |
| ledger.py | total never grows | tests 3, 4 |
| client.py | no score-count check | test 10 |
| client.py | no order check | test 11 |
| client.py | queue share drops grab wait | test 9 |
| client.py | rest keeps grab wait | test 9 |
| client.py | UTC hour as IST | test 9 |
| client.py | p90 = max | test 13 |
| client.py | median = upper middle | test 13 |
| client.py | unknown wait crashes | test 12 |
| client.py | e2e rounded to poll end | test 12 (not test 9: its numbers align with the poll step) |
| client.py | overhead = e2e | test 9 |
| match.py | ties broken by reverse pool order | test 6 |
| match.py | every question a match | tests 6, 8 |
| match.py | signed diff | test 6 |
| match.py | top 4 | test 6 |
| sample.py | 1 per band | tests 1, 2 |
| sample.py | no swap | test 2 |
| sample.py | wrong band size | tests 1, 2 |
| space/app_core.py | grab sign flipped | test 14 |
| space/app_core.py | wrong scorer | test 14 |
| space/app_core.py | ids not echoed | test 14 |
| space/app_core.py | gpu_s includes extra second | test 14 |


## 7. What is left

- Owner: decide whether gte on ZeroGPU is worth a bigger test (more questions, other hours, a client closer to the Hub). The 1.8 s floor decides how much GPU time fits in 3 s.
- Owner: the Space `shivamr021/p4-zerogpu-probe` is paused, not deleted. Deleting it is the owner's call.
- Not done: bf16 row `DEFER:P4-ZG-BF16`; a valid queue-wait measure (needs a server-side event stamp, not a client poll); the account's real quota meter was not read.

NEXT: owner reads the section 5 table and decides whether to run a larger gte test on ZeroGPU or delete the probe Space.
REPORT COMPLETE
