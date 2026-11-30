# REPORT-R1C-TIE (lane qf-p4-r1c-tie) — R1c judged; R1b copy re-judged

## Result
- changed: new `r1c_tie.py` and its 11 tests; R1c reran in a new folder; R1b's old runs were re-judged on a copy.
- verified: all six test files exit 0; R1c and R1b each pass all five parts; protected files and old folder unchanged.
- blocker: none.
- next: the owner decides whether to keep R1c, R1b or neither; this lane makes no pick.

## What happened, in plain words
- The new rule (c1-m) was written and tested before any new score; all 16 planned code breaks fail a test.
- **R1c** scored 99/100 on dev in both runs, and run 2 kept the exact same order, so the old dev tie did not come back.
- On the unseen sets R1c scored 28/32, 30/33 and 37/40; run 2 matched, with one merge-cascade in r10.
- **R1b** was re-judged free on a byte copy of its old paid runs: 29/32, 27/33 and 37/40.
- Its old r10 stop (`R10-python-13`) is now a merge-cascade: gap 0.000814557 is under drift 0.00132626.

## Stage table (hit5, run 1)
| set | H | V1 | R1c | R1b |
|---|---|---|---|---|
| dev | 80/100 | 84/100 | 99/100 | 98/100 (old `dev-verdict.json`) |
| heldout | 22/32 | 23/32 | 28/32 | 29/32 |
| github | 22/33 | 23/33 | 30/33 | 27/33 |
| r10 | 28/40 | 30/40 | 37/40 | 37/40 |
H and V1 from `REPORT-R1.md`; R1c and R1b from each `run-1/<set>/result.json` (`RESULT` lines in `PROOF-R1C-TIE.md`).

## Every merge-cascade (rule c1-m; none on dev, heldout or github)
- R1c: `merge-cascade r10 R10-python-13 depth 6 inversions bdf4f3ab4cc6d65acb5408f6daf55ae1/c6612bfc5072741d6f54af8c53a78306 gap 0.000814557 drift 0.00111616`
- R1b: `merge-cascade r10 R10-python-13 depth 6 inversions bdf4f3ab4cc6d65acb5408f6daf55ae1/c6612bfc5072741d6f54af8c53a78306 gap 0.000814557 drift 0.00132626`

## Rule parts
- R1c dev: part 1 holds (18 counted fixes, 0 losses, p 7.63e-06), part 2 holds, part 4 holds (0 flips).
- R1c: `part 3: holds (one look: heldout 28/32 bar 22, github 30/33 bar 22, r10 37/40 bar 28; ties pass)`; fixes 24, losses 1.
- R1b: `part 3: holds (one look: heldout 29/32 bar 22, github 27/33 bar 22, r10 37/40 bar 28; ties pass)`; fixes 24, losses 3.
- `OUTCOME r1c part1 holds part2 holds part3 holds part4 holds part5 holds (arms 3, each alone) label promising info-only no decision: owner`
- `OUTCOME r1b part1 holds part2 holds part3 holds part4 holds part5 holds (arms 3, each alone) label none info-only no decision: owner`
- Each verdict's `run2_rule` (3(c)) and CAVEAT are inherited from `rerank_r1.py`; `<arm>/tie-rule.json` supersedes them.

## Paid passes (step 6 paid 0)
| arm | run | sets | wall s | tokens | ledger before → after |
|---|---|---|---|---|---|
| smoke | - | hand | 2 | 162 | 22140102 → 22140264 |
| r1c | 1 | dev | 70.1 | 1527945 | 22140264 → 23668209 |
| r1c | 2 | dev | 69.7 | 1527945 | 23668209 → 25196154 |
| r1c | 1 | unseen | 70.4 | 1563367 | 25196154 → 26759521 |
| r1c | 2 | unseen | 70.0 | 1563367 | 26759521 → 28322888 |
- Lane total 6,182,786 tokens; ledger 28,322,888 ≤ 40,000,000, and the same before and after step 6.
- Cost: $0.31 at $0.05 per million tokens (unverified list price; free-token status unconfirmed).

## VERIFICATION (key lines verbatim; all lines in `PROOF-R1C-TIE.md`)
```
r1/test_r1c_tie.py 11 passed EXIT 0; r1/test_rerank_r1.py 21 passed EXIT 0; r1/test_open_unseen.py 9 passed EXIT 0
v1/test_voyage_v1.py 24 passed EXIT 0; v1/test_voyage_v1_e2e.py 2 passed EXIT 0; v1/test_voyage_v1_fast.py 26 passed EXIT 0
PARITY v1 hit5+first_hit_rank 205/205 totals dev 84/100 heldout 23/32 github 23/33 r10 30/40
PARITY h hit5+first_hit_rank 205/205 totals dev 80/100 heldout 22/32 github 22/33 r10 28/40
RERANK max-request 52378 total-estimate 7679637
SMOKE rerank max-diff 0.000277
REPEAT r1c dev rule c1-m level exact-order drift 0.0029673 near-tie-swaps 0 near-tie-flips 0 merge-cascades 0
REPEAT r1c heldout rule c1-m level same-hits drift 0.000882149 near-tie-swaps 3 near-tie-flips 0 merge-cascades 0
REPEAT r1c github rule c1-m level exact-order drift 0.00181413 near-tie-swaps 0 near-tie-flips 0 merge-cascades 0
REPEAT r1c r10 rule c1-m level same-hits drift 0.00111616 near-tie-swaps 1 near-tie-flips 0 merge-cascades 1
REPEAT r1b heldout rule c1-m level same-hits drift 0.00159824 near-tie-swaps 2 near-tie-flips 0 merge-cascades 0
REPEAT r1b github rule c1-m level same-set drift 0.00145465 near-tie-swaps 1 near-tie-flips 0 merge-cascades 0
REPEAT r1b r10 rule c1-m level same-hits drift 0.00132626 near-tie-swaps 1 near-tie-flips 0 merge-cascades 1
UNSEEN r1c 105 fixes 24 losses 1 p 1.5497207641601562e-06
UNSEEN r1b 105 fixes 24 losses 3 p 4.9233436584472656e-05
LEAK-CHECK matches 0
```
- Every FLIPS line reads 0 (r1c dev and 3 unseen sets; r1b 3 unseen sets).
- `_repeat_step`'s own second `REPEAT <arm> <set> level ...` line per set is inherited and does not count.
- 18 PIN lines `ok`. Free steps: `NETWORK calls=0`; paid: `NETWORK host=ai.mongodb.com calls=` 2, 100, 100, 105, 105.
- Protected sha256, unchanged from before step 0 to after step 6: `rerank_r1.py` `7d52f414…bea22`, `test_rerank_r1.py` `b032bc20…44e18`, `LANE-R1.md` `b3ec648f…3fa8c`, `open_unseen.py` `ad1eae5f…13d8`, `test_open_unseen.py` `be691352…84f8`.
- Old folder: 95 files, sha256 list identical before step 0 and before and after step 6.
- R1b manifest: 22 files, 2 skipped, 0 mismatches. `r1c_tie.py` `03b86107…aa4a`; tests `a253e158…248a`.

## Caveats
- The merge-aware rule was written after R1c's first run stopped on R4-tsx-14, before any score in this folder.
- R1a's and R1b's unseen results may already have been read.
- R1b's re-judge was added after its r10 run 2 stopped on R10-python-13; the orchestrator checked that question first.
- So R1b's unseen result is post-hoc and info-only; "rule written 20:32:36" is a record, not a hash.
- From every verdict: the arms were chosen after reading V1's results. The keep decision is the owner's.

## DONE-CHECK audit
- G1 met: 11 new ids failed for their own reason; other suites unchanged (`REPORT-R1C-TIE-RED.md`).
- G2 met: all six test files exit 0.
- G3 met: the five protected files and the old folder's 95 files are unchanged.
- G4 met: `r1c/dev-verdict.json` (born 21:28:26) predates `r1c/run-1/heldout` (21:29:54); both `confirm.json` written; ledger flat in step 6.
- G5 met: ledger 28,322,888 ≤ 40,000,000, and `LEAK-CHECK matches 0`. G6 met: the sections above.

## Questions for the owner (not blocking)
- **Q1**: dev did not exercise c1-m, because R1c's run 2 matched exactly; is one r10 cascade per arm enough evidence?
  - Default and recommendation: keep the rule as written, because changing it now would tune after scores were seen.

## Additions and substitutions
- FALLBACK:APPROACH the step-6 copy is a wrapper-only step `copy-r1b --run R`, because the brief names no mechanism.
- FALLBACK:TOOL codebase-memory-mcp → Read/rg because `swap-rerun/` is not indexed (declared in the brief).
- The wrapper also writes `r1c-tie.json` at parity and refuses r1b on dev; `report` was not run, as the brief says.

REPORT COMPLETE

## Owner decision (2026-11-26)
- The owner picked "Keep R1c (Recommended)". R1c becomes the new P4 search setup; R1b stays info-only.
