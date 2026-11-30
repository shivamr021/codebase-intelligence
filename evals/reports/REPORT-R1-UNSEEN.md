# REPORT-R1-UNSEEN (lane qf-p4-r1-unseen) — R1a judged; R1b BLOCKED api-noise r10

## Result
- changed: new `open_unseen.py` opened the unseen sets for R1a and R1b; R1a was judged and its confirm.json was written.
- verified: all five test files exit 0, alone and together; the three byte-equal files are unchanged, and r1c/ is untouched.
- blocker: R1b's repeat check stopped with `BLOCKED api-noise r10 1 questions R10-python-13`, so R1b has no confirm.json.
- next: the owner decides Q1 below; the default is that R1b stays unjudged on the unseen sets.

## What happened, in plain words
- **R1a** (Voyage alone) scored 28/32, 21/33 and 30/40. It fails part 3 because github 21/33 is under the bar of 22.
- **R1b** (rerank-3 on Voyage's top 50) scored 29/32, 27/33 and 37/40 in run 1, and run 2 gave the same hit5 counts.
- **Why R1b stopped:** in `R10-python-13`, two pieces were nearly tied (0.66214 and 0.66133 in run 1) and swapped places in run 2.
- My reading (from the ranked lists, not proven): those two pieces overlap, so the swap changed which one survives the merge. That is the same cascade that stopped R1c on dev.
- So V1's rule saw swaps with gaps up to 0.0172426, against a drift of 0.00132626. hit5 is True with first-hit rank 1 in both runs.
- heldout and github passed the repeat check (`same-hits` and `same-set`). The rule is V1's and is unchanged; nothing was tuned.

## Stage table (hit5, run 1)
| set | H | V1 | R1a | R1b (run 1, not judged) |
|---|---|---|---|---|
| heldout | 22/32 | 23/32 | 28/32 | 29/32 |
| github | 22/33 | 23/33 | 21/33 | 27/33 |
| r10 | 28/40 | 30/40 | 30/40 | 37/40 |
H and V1 come from `REPORT-V1-FAST.md:20-23`; R1a and R1b come from each arm's `run-1/<set>/result.json` (`RESULT` lines in `PROOF-R1-UNSEEN.md`).

## Rule parts per arm
- R1a `OUTCOME` verbatim: `OUTCOME r1a part1 fails part2 fails part3 fails part4 holds part5 holds (arms 3, each alone) label none info-only yes decision: owner`
- R1a part 3: `part 3: fails (one look: heldout 28/32 bar 22, github 21/33 bar 22, r10 30/40 bar 28; ties pass)`; unseen 105 questions, 18 fixes, 11 losses, p 0.26493089646101.
- R1b: there is no OUTCOME line, because judge did not run. Parts 1, 2 and 4 hold on dev (`REPORT-R1.md`); part 3 and the unseen part 4 were not judged.
- R1b's replay and judge were not run, as the brief says for an api-noise stop. R1a ran in full.

## VERIFICATION (key lines verbatim; every line is in `PROOF-R1-UNSEEN.md`)
```
ONE CALL (5 files) 82 passed in 29.90s / EXIT 0
r1/test_open_unseen.py 9 passed / EXIT 0
r1/test_rerank_r1.py 21 passed / EXIT 0
v1/test_voyage_v1.py 24 passed / EXIT 0
v1/test_voyage_v1_e2e.py 2 passed / EXIT 0
v1/test_voyage_v1_fast.py 26 passed / EXIT 0
BLOCKED open_unseen.py needs --owner-open
OWNER-OPEN r1a owner 2026-11-26 "ok, go": open unseen sets for R1a and R1b before R1c's dev verdict
OWNER-OPEN r1b owner 2026-11-26 "ok, go": open unseen sets for R1a and R1b before R1c's dev verdict
RERANK r1b run-1 heldout,github,r10 requests 105 max-request 25992 total-estimate 1969807 workers 4
VOYAGE tokens 1569537 requests 105 retries 0 ledger 20570565
RERANK r1b run-2 heldout,github,r10 requests 105 max-request 25992 total-estimate 1969807 workers 4
VOYAGE tokens 1569537 requests 105 retries 0 ledger 22140102
NETWORK host=ai.mongodb.com calls=105   (each paid pass; every free step: NETWORK calls=0)
REPEAT r1b heldout level same-hits drift 0.00159824 near-tie-swaps 2 near-tie-flips 0
REPEAT r1b github level same-set drift 0.00145465 near-tie-swaps 1 near-tie-flips 0
FLIPS r1a heldout 0 [] / FLIPS r1a github 0 [] / FLIPS r1a r10 0 []
UNSEEN r1a 105 fixes 18 losses 11 p 0.26493089646101
LEAK-CHECK matches 0
```
- RED: `9 failed, 73 passed`, EXIT 1 (`REPORT-R1-UNSEEN-RED.md`). Step 0's no-flag run printed the expected line and exited 1.
- Ledger: 19,001,028 → 20,570,565 (pass 1) → 22,140,102 (pass 2), which is ≤ 40,000,000. Each pass used 1,569,537 tokens, under its 5,000,000 budget.
- Cost: 3,139,074 tokens is $0.16 at $0.05 per million (unverified list price; free-token status unconfirmed).
- The three byte-equal files had the same sha256 before step 0 and after step 4: `rerank_r1.py` `7d52f414…bea22`, `test_rerank_r1.py` `b032bc20…44e18`, `LANE-R1.md` `b3ec648f…3fa8c`.
- Both dev verdicts are unchanged (`55c98365…`, `0690286b…`). The 4 r1c/ files have the same sha256 as before work.
- Leak check scope: the run folder (with both owner-open.json files), all step logs, both reports, `swap-rerun/r1` (with `open_unseen.py`), the ledger, `voyage-cache/` and the scratchpad.

## Override record
| arm | confirm.json sha256 | owner-open.json sha256 | owner-open-log.jsonl rows (step, UTC time) |
|---|---|---|---|
| r1a | `5e7324b2d899f77ef58edec169997a986d17646ed84fd2e9769041d53096d471` | `269d47dbc093899c1b1f0fc85a12f1456d091de03334b13901695e085da49f4f` | score 15:13:38, replay 15:13:52, judge 15:13:53 |
| r1b | none (api-noise stop) | `66f1de4b5ba71e480da5706807b9edc5d056f34e90439f535e9a8b68397933f2` | rerank 15:14:06, rerank 15:15:34, repeat-check 15:17:01 |
Each owner-open.json records the ruling, the `rerank_r1.py`, `open_unseen.py` (`ad1eae5f…13d8`) and `LANE-R1.md` sha256, and `covers` that one arm only.

## Caveats
- From every verdict: the arms were chosen after reading V1's dev and unseen results (`ANALYSIS-V1-LOSSES.md`), so the unseen sets are no longer fully unseen for this choice.
- Override: the unseen sets were opened before R1c's dev verdict, by owner override.
- So R1c's later tie rule is written without seeing R1c's unseen scores, but after seeing R1a's and R1b's.
- The keep decision is the owner's.

## DONE-CHECK audit
- G1 met: 8 ids (9 cases) failed for their own reason; the other suites were unchanged.
- G2 met: all five files exit 0.
- G3 met: the three files are byte-equal, and nothing under r1c/ changed.
- G4 met: R1a's confirm.json was written; R1b stopped `BLOCKED api-noise` with no confirm.json.
- G5 met: the ledger is 22,140,102 ≤ 40,000,000, and `LEAK-CHECK matches 0`.
- G6 met: the numbers per arm per set, each rule part, both caveats and "decision: owner" are above.

## Questions for the owner
- **Q1** (blocking: yes, for an R1b unseen verdict): should R10-python-13's merge-step cascade be judged by the tie rule that lane `LANE-R1C-TIE.md` is writing?
  - Default: no; R1b stays unjudged on the unseen sets.
  - Recommendation: extend DEFER:p4-r1c-merge-tie-rule to R1b, because both stops look like the same merge cascade.
  - Then rerun R1b's unseen check under the new rule in a new folder. Changing the rule here would tune after a score was seen.

## Substitutions and deferrals
- FALLBACK:TOOL codebase-memory-mcp → Read/rg because `swap-rerun/` is not indexed (declared in the brief).
- DEFER:p4-r1c-merge-tie-rule carries R1c's G4 (from the brief), and Q1 asks to add R1b's r10 stop to it.
- `report` was not run, as the brief says. Pass 1 appended its 105 replies to `rerank-3.jsonl`, which now has 305 lines.

REPORT COMPLETE
