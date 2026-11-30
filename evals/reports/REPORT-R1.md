# REPORT-R1 (lane qf-p4-r1) — BLOCKED api-noise (R1c dev repeat check)

## Result
- changed: `rerank_r1.py` was built; parity, precheck, smoke and all three arms' dev passes ran.
- verified: all four test files exit 0; parity 205/205; the R1a and R1b dev verdicts were written.
- blocker: R1c's run-2 check stopped with `BLOCKED api-noise dev 1 questions R4-tsx-14`, so the unseen sets stayed closed.
- next: the owner rules on Q1 below; without a ruling, R1c stays unjudged and step 4 does not run.

## What happened, in plain words
- **R1a** (Voyage's own top 50, no reranker) scored 87/100 on dev, against H's 80/100. It fails part 1 (16 fixes, 9 losses, p 0.2295) and part 2.
- **R1b** (rerank-3 on Voyage's top 50) scored 98/100 on dev. It holds parts 1, 2 and 4 (18 counted fixes, 1 loss, p 7.63e-05), and its run 2 passed the repeat check.
- **R1c** (rerank-3 on V1's fused 50) scored 99/100 on dev in both runs, but its repeat check stopped.
- **Why R1c stopped:** in `R4-tsx-14`, two pieces of `blog-toc.tsx` were nearly tied (line 85 at 0.5841; line 56 moved from 0.5840 to 0.5852). Their swap changed which overlapping pieces survive the merge step, so V1's pre-registered rule saw swaps with gaps up to 0.2577 against a drift of 0.0029673. Every score moved by under 0.01, and hit5 is True in both runs. The rule is V1's and is unchanged; nothing was tuned.
- **Unseen sets:** the brief opens them only after all 3 dev verdicts exist. R1c has none, so no arm read held-out, GitHub or r10 (step 4 not run).

## Stage table (hit5, run 1; from `report-r1.md`)
| set | H | V1 | R1a | R1b | R1c |
|---|---|---|---|---|---|
| dev | 80/100 | 84/100 | 87/100 | 98/100 | 99/100 |
| heldout | 22/32 | 23/32 | - | - | - |
| github | 22/33 | 23/33 | - | - | - |
| r10 | 28/40 | 30/40 | - | - | - |

## Paid passes (wall time per pass)
| arm | run | sets | wall s | tokens | requests | retries | ledger before → after |
|---|---|---|---|---|---|---|---|
| smoke | - | hand | 1 | 162 | 2 | 0 | 12820068 → 12820230 |
| r1b | 1 | dev | 70.6 | 1562454 | 100 | 0 | 12820230 → 14382684 |
| r1b | 2 | dev | 69.9 | 1562454 | 100 | 0 | 14382684 → 15945138 |
| r1c | 1 | dev | 69.7 | 1527945 | 100 | 0 | 15945138 → 17473083 |
| r1c | 2 | dev | 70.1 | 1527945 | 100 | 0 | 17473083 → 19001028 |

- Lane total: 6,180,960 tokens (19,001,028 − 12,820,068); ledger 19,001,028 ≤ 40,000,000.
- Cost: $0.31 at $0.05 per million tokens (unverified list price; free-token status unconfirmed).

## VERIFICATION (key lines verbatim; every PIN, RERANK, SMOKE, VOYAGE, NETWORK, REPEAT and flip line is in `PROOF-R1.md`)
```
r1/test_rerank_r1.py 21 passed in 3.20s / EXIT 0
v1/test_voyage_v1.py 24 passed in 0.20s / EXIT 0
v1/test_voyage_v1_e2e.py 2 passed in 12.54s / EXIT 0
v1/test_voyage_v1_fast.py 26 passed in 20.45s / EXIT 0
PARITY v1 hit5+first_hit_rank 205/205 totals dev 84/100 heldout 23/32 github 23/33 r10 30/40
PARITY h hit5+first_hit_rank 205/205 totals dev 80/100 heldout 22/32 github 22/33 r10 28/40
RERANK max-request 52378 total-estimate 7679637
SMOKE rerank max-diff 0.000277
REPEAT r1b dev level same-set drift 0.00141037 near-tie-swaps 2 near-tie-flips 0
FLIPS r1a dev 0 []
FLIPS r1b dev 0 []
LEAK-CHECK matches 0
```
- RED: `21 failed in 6.68s`, EXIT 1 (`REPORT-R1-RED.md`).
- `sha256sum -c` on the V1 code, the V1 tests, `score_r10.py`, `collapse.py` and `run.sh`: all OK after GREEN and the runs.
- 18 PIN lines, all `ok`. Steps that should not touch the network logged `NETWORK calls=0`; paid steps logged `NETWORK host=ai.mongodb.com calls=<n>`, with n = 2 for smoke and 100 per pass.
- File sha256 values: `PROOF-R1.md` "sha256 of every written file". Code `rerank_r1.py` 7d52f414…bea22; tests b032bc20…44e18.

## DONE-CHECK audit
- G1 met: 18 ids (21 cases) failed for their own reason, and the V1 suites were unchanged.
- G2 met: all four test files exit 0.
- G3 met: `parity_ok True`, 205/205 for both V1 and H.
- G4 met: no unseen folder exists for any arm.
- G5 met: R1b passed with a REPEAT line; R1c stopped `BLOCKED api-noise` with no verdict; R1a's replay was byte-equal.
- G6 met: ledger 19,001,028 ≤ 40,000,000, and `LEAK-CHECK matches 0`.
- G7 met: the numbers per arm, each rule part, the caveat and "decision: owner" are above and in each verdict.
- Part 3 (unseen bars) was not measured for any arm, because of the R1c stop.

## Caveat (as in every verdict)
The arms were chosen after reading V1's dev and unseen results (`ANALYSIS-V1-LOSSES.md`), so the unseen sets are no longer fully unseen for this choice. The keep decision is the owner's.

## Questions for the owner
- **Q1** (blocking: yes, for step 4): should V1's near-tie rule treat a merge-step cascade like R4-tsx-14 as noise?
  - Default: no change; R1c stays unjudged and no unseen set is read.
  - Recommendation: write a new brief that pre-registers a merge-aware swap rule, then rerun in a NEW folder, because changing the rule here would tune after a score was seen.
- **Q2** (blocking: no): the verdict text keeps gte_e's line `part 5: holds (declared pick: 1 arm, 0 variants, no pick)`, and the R1 line `part 5 (R1): arms 3 …` comes after it.
  - Default: the R1 line rules.
  - Recommendation: drop the gte_e line in the next brief's code.

## Substitutions and deferrals
- FALLBACK:SOURCE reply key `results` → `data` because the Voyage reranker reference shows `data` (details in `REPORT-R1-RED.md`).
- FALLBACK:APPROACH a plain 400 stops as `voyage 400` with no split, because one request is one question.
- DEFER:p4-r1-pair-cache: per-pair cache reuse across R1b and R1c was not done (from the brief).
- A misfired first launch of `2a-r1a-score` (a zsh word split) wrote only a stray log pair; it is explained in `PROOF-R1.md`.

REPORT COMPLETE
