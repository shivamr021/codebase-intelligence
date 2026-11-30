# REPORT qf-p4-swap-models

BLOCKER: P3 is not reached. The brief's jina batch contradicts the frozen baseline, so nothing was scored.

BRIEF-WRONG qf-p4-swap-models.md:28 observed=jina batch 4 in both frozen runs and their code; the brief pins batch 64.

L = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`
P = `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes`
R = `L/shared/data/runs/20261122-205222-p4-swap-index`
A = `/home/anshu0312/worktrees/codebase-intelligence`

## 0. Proposal and verdict on the 120

`experiment-protocol` was loaded before any measured run. The card's go approved this proposal as the brief states it. A changed setting needs a fresh go.

|item|proposal|
|---|---|
|tier|1, posted finding|
|claim|gte or Qwen re-sorts the same top 50 better than jina|
|null|neither passes the five-part rule|
|one change|the second model; same top 50, text, questions and scorer|
|unit and measure|question; strict hit in top 5|
|runs|two whole runs per model, max diff 1e-4, 0 flips|
|variants|gte: 1; Qwen path C: 1|

|model|verdict|reason|part 1|part 2|part 3|part 4|part 5|verdict-120 file and sha256|
|---|---|---|---|---|---|---|---|---|
|gte|BLOCKED (BRIEF-WRONG)|brief line 28|not reached|not reached|not reached|not reached|1 declared|not written|
|Qwen|BLOCKED (BRIEF-WRONG)|brief line 28|not reached|not reached|not reached|not reached|1 declared|not written|

This says nothing about either model's quality. The verdict-120 files are write-once, so I left both names free for the relaunch.

## 1. Result

- Both models are blocked by a wrong jina batch in the brief, and nothing was scored.
- The frozen jina runs used batch 4, while brief line 28 says batch 64.
- All other pins listed in section 3 match, and the lab has no new files from this lane.
- Fix line 28 to batch 4, then relaunch this lane with a fresh go.

## 2. What is wrong, why, and the fix

|fact|source|
|---|---|
|The brief pins batch 64|`P/qf-p4-swap-models.md:28`|
|Both frozen runs record batch 4, max length 1024, arena off|`R/run-1/jina.json`, `R/run-2/jina.json`, key `settings.jina`|
|The index engine uses the batch 4 wrapper|`L/swap-rerun/index/engine.py:79,206`, `L/code-models/wrapper_r7.py:63,86`|
|The 64 was copied from a default that the wrapper overrides|`P/reports/PROOF-p4-swap-adhd.md:110`, `L/shared/rerank.py:84`|
|Batch 64 was killed above 4 GB|`P/reports/P4-memory-audit.md:25`|
|The stop is required|`P/qf-p4-swap-common.md:45`|

Step 5 scores jina on the fresh questions. At batch 64 its settings would differ from the jina baseline on the other three sets.

Fix in brief line 28: replace `batch 64, 8 threads` with `batch 4, max length 1024, memory arena off, 8 threads`.

I recommend this over rescoring jina at 64, because it keeps the frozen baseline and the known memory peak.

Old evidence says scores do not move: 20 pairs differed by 0.0 (`L/shared/data/runs/20261120-222543-p4-r7-trial-batch/run-1/batch.json`), and 10,000 pairs gave 0 flips (`P/reports/P4-lab2-fullscan.md:231`). Both used the old index, so I did not substitute 4 without a go.

## 3. Gate

|check|result|
|---|---|
|10 frozen index and jina run hashes|match|
|App HEAD, 4 file hashes, 0 tracked changes|match|
|5 corpus commits, 0 changes|match|
|3 old question files, `verdict.py`|match|
|gte, Qwen and jina weights|match|
|torch 2.9.1+cpu, transformers 4.57.6 in `L/rerankers/.venv`|match|
|Index report|complete, no `BLOCKED` or `BRIEF-WRONG`|
|Questions report|complete, records `08f7b5b28f6ee892cd156d11351e3764e846ecaf7e28fe2c9fab99df1bc4d564`|
|Gate inputs: gte run 1, Qwen path A trial|present, 10,000 and 115 rows, batch 4|
|Saved Qwen C against A|max 1.03e-05 on the canary (`P/reports/P4-lab2-qwen.md:220`), not rerun|
|Re-sort jina's saved scores|not reached|
|50-pair gate per model|not reached|
|Kill and resume drill|not reached|
|jina tokenizer, other library versions|not checked|

## 4. Per-set tables

|set|jina on the new index|gte|Qwen|
|---|---|---|---|
|120|79 hits, 92 in top 50, from the index report|not reached|not reached|
|held-out 40|not evaluated|not reached|not reached|
|GitHub 40|not evaluated|not reached|not reached|
|fresh|file not opened or hashed|not reached|not reached|

## 5. Done-check

|check|result|
|---|---|
|P1|not reached; no unblocked model, so no run files|
|P2|met through the blocked marking only|
|P3|not reached; no verdict-120 file exists|
|P4|met through the written reason for each model|

## 6. Peaks

No model was loaded, so there is no RSS peak, projection or input-over-limit count.

## 7. Commands and exit codes

|command|exit|
|---|---|
|`jq '.settings.jina.batch' R/run-1/jina.json`, the same for run 2; both give 4|0, 0|
|`rg -n -o "batch 64, 8 threads" P/qf-p4-swap-models.md`|0|
|`rg -n RERANK_BATCH L/code-models/wrapper_r7.py`|0|
|`sha256sum --quiet -c <list of 20 pins>`|0|
|`sha256sum` on jina's `onnx/model.onnx`|0|
|`git --no-optional-locks -C A rev-parse HEAD`|0|
|`git rev-parse` and `status --porcelain` per corpus repo|0|
|`rg -n "BLOCKED\|BRIEF-WRONG" P/reports/P4-swap-index.md`|1, no match|
|`fd -H -I -t f --changed-within '2026-11-22 23:51:30' . L`|0 files listed|

## 8. New gaps

- The plan review took a setting from a function default, without reading the saved run's settings.
- Proposed mechanism fix: copy each brief's pins from `settings` in the saved run file.

FALLBACK:TOOL codebase-memory → Read because `swap-rerun`, `rerankers` and `qwen-r2` are not indexed.

NEXT: Owner approves batch 4 in qf-p4-swap-models.md:28 and relaunches this lane.
REPORT COMPLETE
