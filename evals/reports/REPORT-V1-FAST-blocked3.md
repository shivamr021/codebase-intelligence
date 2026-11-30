# REPORT qf-p4-v1-fast — GREEN

STATUS: BLOCKER: `BLOCKED api-noise vectors under cosine 0.9999: pieces 5 questions 0` in step 3 (`embed --n 2`), exit 1.

Run folder: `shared/data/runs/20261126-165810-p4-v1-fast`. Verbatim proof: `PROOF-V1-FAST.md` (tests, mutations, ledger, leak) and `PROOF-V1-FAST-RUN.md` (step lines, pins, sha256).

## Result

- Changed: `swap-rerun/v1/voyage_v1.py` now has changes 1-4; the test files are untouched since RED end.
- Verified: all three V1 test files and both older suites exit 0 at return time.
- Blocker: in run 2, 5 piece vectors fell under the 0.9999 cosine floor, so change 3(b) stopped the lane.
- Next: the owner decides how to treat this noise (Q2 below); no score, replay or verdict exists yet.

## What happened, and why

- Parity, precheck, smoke, embed 1 and build 1 all exited 0; embed 2 stopped at the new floor.
- Run 2's lowest piece cosine is 0.99930, which is under the 0.9999 floor; question vectors passed at 0.99998.
- This time 6,938 of 20,795 piece rows changed between runs; the old serial run changed only 15.
- Guess, not verified: sending 8 requests at once may change how Voyage batches them on its side.
- By rule F3 this is the `BLOCKED api-noise` branch: no `dev-verdict.json` and no `confirm.json` exist.

## NOISE lines (`embed-2.log`, verbatim)

```
NOISE pieces max-diff 0.00385746 min-cos 0.9992969081204789 over1e-4 6937/20795
NOISE questions max-diff 0.000792708 min-cos 0.9999798129358046 over1e-4 27/205
BLOCKED api-noise vectors under cosine 0.9999: pieces 5 questions 0 (min pieces 0.9992969081204789 questions 0.9999798129358046)
```

## Replay result per set

- dev, heldout, github and r10: not run, because the lane stopped before any `score` step.

## Speed (change 1)

- `WORKERS = 8` (`voyage_v1.py:61`), pinned as `"workers": 8` in `VOYAGE_PIN`.
- Arithmetic: 3,151,565 tokens / 168 requests is about 18,760 tokens per request.
- At about 2.5 s per request, one worker sends 24 requests and 450,000 tokens a minute.
- 8 workers send about 3.6M tokens and 192 requests a minute, under 8M TPM and 2,000 RPM.
- Embed wall time: run 1 took 70.1 s and run 2 took 57.4 s, against the old 416 s. Neither run had any retries or 429s.

```
embed-1.log:EMBED wall 70.1 s workers 8 requests 168
embed-2.log:EMBED wall 57.4 s workers 8 requests 168
```

## Tokens and cost

- Ledger total: 12,820,068 tokens in 693 lines, under the 40,000,000 lane cap; 27,179,932 remain.
- This run used 6,336,596 tokens: smoke 33,466, then 3,151,565 for each build, each under the 6,000,000 build budget.
- Cost at $0.12 per million tokens (unverified list price): $0.7604 for this run, $1.5384 for the whole ledger.

## Step results

| step | log | exit |
|---|---|---|
| 0 parity | parity.log | 0 |
| 1a precheck | precheck.log | 0 |
| 1b smoke | smoke.log | 0 |
| 2 embed --n 1 | embed-1.log | 0 |
| 2 build --n 1 | build-1.log | 0 |
| 3 embed --n 2 | embed-2.log | 1 |
| 3 build --n 2 to 6, replay | not run | - |

- `PARITY parity_ok True` with 205/205 and totals of dev 80/100, heldout 22/32, github 22/33 and r10 28/40.
- `SMOKE repeat max-diff 0`, `NORM min 1 max 1`, `READ-END same-as-H 21267/21267`, and `LEAK-CHECK matches 0`.
- `run-2/index/` keeps its partial store (vectors only), and nothing was deleted or resumed.

## Mutation check

- 21 of the 23 realistic mutations are caught by the named tests (`PROOF-V1-FAST.md` B).
- The first version of the "stop halts" mutation was partial and survived; the full version is caught.
- Survivor: a float32 cosine written with `einsum` passes test 10. DEFER:V1F-COS32.
- Survivor: comparing top-5 as sets passes test 12, because no test swaps only the order. DEFER:V1F-ORDER.
- Neither survivor changes this run's outcome: the float64 floor fired, and 3(c) never ran.

## Owner questions

- Q1 (from RED): smoke keeps its 1e-5 repeat stop. Default: yes. blocking: no. It held: smoke max-diff was 0.
- Q2: run 2 needs a new rule, either a lower floor or one embed at `WORKERS = 1`. Default: no change. blocking: yes.
- Q3: should a free check compare this run 1 with the old serial run 1? Default: no, since the brief forbids reuse. blocking: no.

## AUDIT GATE (DONE-CHECK F1-F5)

- F1 RED: met (`REPORT-V1-FAST-RED.md`).
- F2 GREEN: met; all three files exit 0, and `test_voyage_v1.py` sha is `7c7592ba…ee46`.
- F3: met through the `BLOCKED api-noise vectors` branch, with no verdict. Parity held; the replay never ran.
- F4: met; the embed wall time is printed for each run, and `WORKERS` and its arithmetic are above.
- F5, P4: NOT met; no dev verdict exists, because no score ran.
- F5, P5: met; each build is ≤ 6M, the ledger is ≤ 40M, and `voyage-usage.json` is written in both runs.
- F5, P6: met. P7: NOT met, because there are no V1 hit numbers to state. P8: met for the steps that ran.

## Notes

- FALLBACK:TOOL codebase-memory-mcp→Read/rg because `swap-rerun/` is not indexed.
- Nothing was committed and no subagent was spawned; the two old run folders were not touched.
- The decision on V1 stays with the owner; this run gives no evidence for or against it.

NEXT: the owner answers Q2; after that, a new folder and about 6.3M tokens rerun steps 0-6.
REPORT COMPLETE
