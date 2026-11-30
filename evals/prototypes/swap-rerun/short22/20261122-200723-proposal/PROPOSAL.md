# Experiment proposal: qf-p4-swap-22

Status: approved in advance by the owner's "go 22" of 2026-11-23, as recorded in the lane brief. Written before any score.

## Claim and tier

- Claim if the result holds: gte or Qwen is worth confirming against jina on the repaired index.
- Tier: 0, probe. No result here is a "kept" verdict.
- H1: at least one model fixes 6 or more of jina's 13 fixable misses and meets the other rules below.
- H0, worth reporting: both models fail those rules.

## Measure

- Unit: one question.
- Hit: a strict span hit in the top 5 of the 50 re-ranked pieces (`shared/retrieval.py`, `span_hit`).
- Fix: jina misses and the model hits. Loss: jina hits and the model misses.
- "fail": under 6 fixes, or sign test not met, or fixes in under 2 languages, or a language with more losses than fixes.
- "worth confirming": no fail reason, a clean exit and all 22 scored.
- Losses are a lower bound, because 70 of jina's passes are untested.
- Judge: the runner, sha256 `72304654da794deed9e4a3a7c42d623dade20405496efe4f4dc7cea73b8f5741`.

## Arms and stimulus channels

- Arms: gte and Qwen variant C, each compared with jina's saved scores. Jina is not rescored.
- Declared manipulation: the model package (model, weights, prompt format, score head).
- Manifest: `stimulus-manifest.json` in this folder. It compares the two new arms only; the runner checks jina's saved inputs.

## Execution

- Questions: 22 fixed before any score, 1,100 pairs per model.
- Runs: one per model, gte first, after one gate question each (max diff 1e-4).
- Settings: batch 4, 8 threads, float32, max length 8192, CPUs 0-7, 16 GB, no swap, no network.
- Cost: no hosted model. The time limit is 40 minutes from START=1795377992.

## Gates already green

| gate | exit | artifact |
|---|---|---|
| new_run_dir | 0 | this folder |
| stimulus_diff | 0 | `stimulus-manifest.json` |
| runner `check` | 0 | `CHECK OK pairs=1100 jina_on_22=9 hits, 13 misses jina_on_120=79` |

## Approval

- [x] Owner's "go 22", 2026-11-23, quoted in the brief. The brief says not to wait again.
- Any departure is written in the lane report.
