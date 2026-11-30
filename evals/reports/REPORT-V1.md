# REPORT qf-p4-v1-green

STATUS: BLOCKER: `BLOCKED (nondeterminism) embed vectors 0.000869 query 0 ids True` in step 3 (embed --n 2), exit 4.

Verbatim proof: `PROOF-V1-RUN2.md` (this attempt) and `PROOF-V1.md` (first attempt), both in this folder.

First attempt: folder `20261126-142009-p4-v1-voyage` stopped in smoke at `BLOCKED voyage 429 batch=3 retries=6`. It was kept, not resumed.

## Result

- Owner Q2 is done: a 429 now logs the server `detail` text (`voyage_v1.py:351-354`). All 26 frozen tests still pass.
- Parity, precheck, smoke, embed 1 and build 1 all exited 0 in the new folder `20261126-145121-p4-v1-voyage`.
- Embed 2 stopped: run 2's piece vectors differ from run 1's by up to 0.000869, against a 1e-5 limit.
- By the brief's rule P3, this means `BLOCKED (nondeterminism)` with no verdict. Steps 3b-6 did not run.
- There is no V1 score, no dev verdict, and no keep/drop number. No score was read.

## What went wrong, and why

- Voyage gave slightly different vectors for the same texts on two calls.
- Of 20,795 piece vectors, 20,327 are identical, 453 differ by less than 1e-5, and 15 differ by more than 1e-4.
- The lowest cosine between a run-1 and run-2 vector is 0.9999741. The question vectors are identical (max diff 0).
- Guess, not verified: server-side batching or hardware gives small float noise on a few texts.
- Smoke had shown repeat diff 0, but on only 6 requests, too few to catch 15 texts in 20,795.

## How to fix (owner decides)

- Q4: accept a looser run-2 limit for piece vectors, set before any score. Default: no. blocking: yes.
- Q5: or redefine run 2 as a rerank-only repeat on run 1's vectors. Default: no. blocking: yes.
- Either choice changes a pre-registered rule, so it needs a brief change and an owner go.
- A new attempt needs a new folder and about 6.3M new tokens, but only 2,516,528 remain under the 9M cap.
- So a full rerun with two fresh builds cannot fit the lane cap; the owner must raise the cap or reuse run 1.

## Tokens and cost

- Ledger total: 6,483,472 tokens, made of 6,336,668 real Voyage usage tokens plus 146,804 failed-request estimates.
- Per build: 3,151,565 Voyage tokens each, under the 6,000,000 build budget; smoke used 33,466.
- Cost at $0.12 per million tokens (unverified list price): $0.778 for the ledger total.
- Atlas gives 200M free tokens per model, so the real bill is likely $0 (unverified).

## Step results

| step | log | exit |
|---|---|---|
| 0 parity | parity.log | 0 |
| 1a precheck | precheck.log | 0 |
| 1b smoke | smoke.log | 0 |
| 2 embed --n 1 | embed-1.log | 0 |
| 2 build --n 1 | build-1.log | 0 |
| 3 embed --n 2 | embed-2.log | 4 |
| 3 build --n 2 to 6 | not run | - |

The last 3 lines of `embed-2.log`, verbatim:

```
QVEC run2 max-diff 0 ids-and-sha-equal True
BLOCKED (nondeterminism) embed vectors 0.000869 query 0 ids True
wall 419 s
```

## AUDIT GATE (DONE-CHECK P1-P8)

- P1 (RED done): met.
- P2 (GREEN tests exit 0, test shas unchanged): met after the Q2 edit; see the proof.
- P3 (parity; run 2 equals run 1, or `BLOCKED (nondeterminism)` with no verdict): met through the BLOCKED branch.
- P4 (dev-verdict.json written before any unseen folder): NOT met; no score or verdict exists.
- P5 (tokens per build ≤ 6M, ledger ≤ 9M, voyage-usage.json written): met; 3,151,565 per build, ledger 6,483,472.
- P6 (LEAK-CHECK matches 0): met.
- P7 (numbers, rule parts, label, caveat, owner decides): NOT met; there are no V1 numbers to state.
- P8 (VERIFICATION re-run at return): met for every command that applies to the steps that ran.

## Notes

- FALLBACK:TOOL codebase-memory-mcp→Read/rg because the lab folder is not an indexed git repo.
- FALLBACK:TOOL mcp fetch→curl because the MCP fetch tool was not loaded in this lane.
- DEFER:V1-REUSE-CACHE: `--reuse-cache` always refuses. The cache now holds run 1's 21,000 vectors.
- Nothing was committed. No subagent was spawned. Neither run folder was deleted or resumed.
- The review mailbox is empty: `tuicr review list` gave rc 0 and `[]`.
- The decision on V1 stays the owner's; this run gives no evidence for or against it.

NEXT: the owner picks Q4 or Q5 and whether to raise the 9M cap; then a new lane brief.
REPORT COMPLETE
