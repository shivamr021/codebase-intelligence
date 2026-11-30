# REPORT qf-p4-swap-22

STATUS: DONE. Both models have one scored run on the 22, and both outcomes are "fail".

Paths used below:

- L = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`
- W = `L/swap-rerun/short22`
- RUN = `L/shared/data/runs/20261123-013742-p4-swap-22`
- E = `W/20261122-200723-proposal`

## 0. Proposal

Saved as `E/PROPOSAL.md` before any score. The owner's "go 22", recorded in the brief, approved it in advance.

| item | proposal |
|---|---|
| claim and tier | Tier 0 probe: is gte or Qwen worth confirming against jina on the repaired index? |
| hypothesis | At least one model fixes 6 or more of jina's 13 fixable misses and meets the other rules. |
| null | Both models fail the rules. |
| measure | Per question: a strict `span_hit` in the top 5 of the 50 re-ranked pieces. |
| what differs | The model package only: model, weights, prompt format and score head. |
| questions and runs | 22 fixed questions, 1,100 pairs, one run per model, gte first. |
| fail | Under 6 fixes, sign test not met, fixes in under 2 languages, or a language losing more than it won. |
| worth confirming | No fail reason, a clean exit and all 22 scored. This is not a pass. |
| limit | 40 minutes from START=1795377992. |

## 1. Result

- Neither gte nor Qwen passed, so neither has been shown to be better than jina.
- gte fixed 9 of jina's 13 misses but broke 3 good answers, too many to rule out luck.
- Qwen fixed 12 of 13 but broke 6 good answers, all TypeScript, where it fixed only 3.
- At very best, either reaches 85 of 120: possibly above jina's 79, never above the earlier 85.

The 85 is an upper limit and was not measured. Losses are a lower bound, because 70 of jina's passes are untested.

## 2. Tables from `RUN/result.md`

| model | state | scored | repair fixes (of 6) | other fixes (of 7) | losses found | best possible on 120 | can beat 85 | can beat 79 | outcome |
|---|---|---|---|---|---|---|---|---|---|
| gte | done | 22/22 | 5 | 4 | 3 | 85 (limit) | no | yes | fail |
| qwen | done | 22/22 | 6 | 6 | 6 | 85 (limit) | no | yes | fail |

| question | group | language | jina rank | gte rank | Qwen rank |
|---|---|---|---|---|---|
| R4-python-12 | class-change repair | python | 7 | 5 | 2 |
| R4-typescript-06 | class-change repair | typescript | 12 | 7 | 1 |
| R5-javascript-05 | class-change repair | javascript | 6 | 5 | 5 |
| R5-javascript-06 | class-change repair | javascript | 11 | 2 | 4 |
| R5-python-03 | class-change repair | python | 15 | 1 | 1 |
| R5-typescript-06 | class-change repair | typescript | 8 | 1 | 1 |
| R4-python-10 | other fixable miss | python | 14 | 9 | 2 |
| R4-python-11 | other fixable miss | python | 6 | 4 | 3 |
| R5-typescript-08 | other fixable miss | typescript | 6 | 1 | 1 |
| R4-python-15 | other fixable miss | python | 7 | 2 | 2 |
| R4-tsx-04 | other fixable miss | tsx | 9 | 13 | 3 |
| R4-tsx-07 | other fixable miss | tsx | 9 | 5 | 6 |
| R5-javascript-04 | other fixable miss | javascript | 24 | 11 | 1 |
| R4-typescript-05 | pass broken before | typescript | 1 | 2 | 7 |
| R4-typescript-12 | pass broken before | typescript | 3 | 10 | 20 |
| R4-typescript-19 | pass broken before | typescript | 1 | 3 | 8 |
| R5-python-08 | pass broken before | python | 2 | 6 | 2 |
| R5-typescript-04 | pass broken before | typescript | 5 | 16 | 7 |
| R5-typescript-09 | pass broken before | typescript | 1 | 1 | 8 |
| R4-javascript-17 | narrow pass | javascript | 3 | 1 | 1 |
| R4-typescript-02 | narrow pass | typescript | 5 | 1 | 3 |
| R5-typescript-03 | narrow pass | typescript | 5 | 2 | 7 |

Why each failed, as `RUN/result.json` records it:

| model | `why` | `p_at_best` |
|---|---|---|
| gte | sign test not met | 0.14599609375 |
| qwen | sign test not met; a language lost more than it won | 0.237884521484375 |

## 3. Pins and gates

- Runner sha256: `72304654da794deed9e4a3a7c42d623dade20405496efe4f4dc7cea73b8f5741`, the value in the brief.
- `RUN/driver.exit`: 0.
- `RUN/result.json` has the same pins before and after, with app HEAD `85d985a596b2fa609691bdc9dcf36b8ea8fd67ab`.
- `RUN/machine.json`: CPUs 0-7, `memory_max` 17179869184, `swap_max` 0.

| gate | question | scores | `max_diff` | limit | exit | `network_calls` |
|---|---|---|---|---|---|---|
| gte | R4-python-01 | 50 | 0.0 | 1e-4 | 0 | 0 |
| qwen | R4-javascript-09 | 50 | 0.0 | 1e-4 | 0 | 0 |

## 4. Minutes and peak memory

The runner ended 11.6 minutes after START (`minutes_from_lane_start`), inside the 40. Its log shows no memory wait.

| step | seconds | peak RSS MB | scores | exit | `network_calls` |
|---|---|---|---|---|---|
| gate-gte | 10.7 | 1060 | 50 | 0 | 0 |
| gate-qwen | 24.3 | 3857 | 50 | 0 | 0 |
| run-gte | 158.2 | 1229 | 1,100 | 0 | 0 |
| run-qwen | 429.4 | 3859 | 1,100 | 0 | 0 |

## 5. Commands and exit codes

L, W, RUN and E are shortened below. The commands ran with full paths. PY = `L/rerankers/.venv/bin/python`. S is the experiment-protocol skill's `scripts` folder.

| command | exit |
|---|---|
| `cp qf-p4-swap-22-run.py W/run.py` | 0 |
| `sha256sum -c -` on `W/run.py` | 0 |
| `PY -B W/run.py check` | 0 |
| `python3 -B S/new_run_dir.py --base W --label proposal` | 0 |
| `python3 -B S/stimulus_diff.py --manifest E/stimulus-manifest.json` | 0 |
| `setsid nohup PY -B W/run.py all --run RUN --start 1795377992 > W/driver-20261123-013742.log 2>&1 < /dev/null &` | 0 (`driver.exit`) |
| `timeout 2325 tail --pid=1984371 -f /dev/null` | 0 |

`check` printed `CHECK OK pairs=1100 jina_on_22=9 hits, 13 misses jina_on_120=79`.

The runner started the four scorer steps below, each with exit 0:

```
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 timeout -k 5 2148 taskset -c 0-7 PY -B L/rerankers/score.py score --arm gte-6d --select RUN/gate-gte/select.jsonl --cache-dir RUN/gate-gte --threads 8 --batch 4
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 timeout -k 5 2138 taskset -c 0-7 PY -B L/qwen-r2/run2.py score --variant C --order RUN/gate-qwen/order.json --cache-dir RUN/gate-qwen --threads 8
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 timeout -k 5 2113 taskset -c 0-7 PY -B L/rerankers/score.py score --arm gte-6d --pairs RUN/pairs.jsonl --cache-dir RUN/run-gte --threads 8 --batch 4
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 timeout -k 5 1955 taskset -c 0-7 PY -B L/qwen-r2/run2.py score --variant C --order RUN/order.json --pairs RUN/pairs.jsonl --cache-dir RUN/run-qwen --threads 8
```

## 6. Open

- R4-python-14's partial answer loss is open: the class change cut two answer lines, `src/requests/models.py:812-813`.
- That loss is recorded at `reports/P4-swap-index.md:118`. This lane did not re-check or score it.

## 7. Limits

- One run per model on 22 chosen questions: no repeat-run check and no score on the 120.
- The six "pass broken before" questions were chosen as known risks, so this is no random sample.
- The runner's verdicts are copied from its files. No second party recomputed them.
- The brief's PATTERN-REF `score.py` was not opened. The runner checked its hash and ran it unchanged.
- No verification-ledger row or commit, because the shared rules limit what this lane writes.

NEXT: Owner closes this swap with jina kept and no confirmation run, because both models failed the agreed screen.
REPORT COMPLETE
