# REPORT R8-GTE-N — phase GREEN
Run folder: `shared/data/runs/20261125-151441-p4-r8-gte-n/`. Proof side file: `reports/PROOF-R8-GTE-N.md` (verbatim `report` output with the full 205-row table, return-time checks, every step log).

## 1. Result
- changed: `swap-rerun/r8/gte_e.py` is now the real code (sha256 `9e849416…f83def`), and the run folder holds all six steps.
- verified: 6 + 4 tests pass, the test files are unchanged, and both runs match byte for byte in every set.
- blocker: none; pre-registered rule parts 1 and 2 fail on dev, so all five do not hold.
- next: the owner decides keep or drop; this report makes no decision.

## 2. What the run found, set by set (plain English)
- **Dev (100 questions):** gte found 83 answers, row N 80. It gained 8 and lost 5, too close to count as better.
- **Dev by language:** gte did better on JavaScript and TSX and broke even on Python, but TypeScript lost 3 and gained 1.
- **Held-out (32):** gte found 22, row N 20, above the bar of 20. This was gte's second look at these questions.
- **GitHub (33):** gte found 23, the same as row N, so it meets the bar of 23 exactly.
- **r10 (40):** gte found 25, row N 20, above the bar of 20. This was gte's first look at these questions.
- **Repeat runs:** scoring everything twice gave identical numbers, and no step used the network.
- **Meaning:** dev failed its two rules, so the three unseen sets are information only. They are not a lead for later work.

## 3. GREEN section
Pairs checks (`pairs.log`): `PAIRS-CHECK query vectors r9 165/165 max-diff 0 r10 40/40 max-diff 0`; `PAIRS-CHECK fused r9 165/165 r10 40/40; lists of 50 205/205`; `PAIRS-CHECK jina keys 205/205`.
Replay (`replay.log`): `REPLAY totals dev 80/100 heldout 20/32 github 23/33 r10 20/40`; `REPLAY parity_ok True sha256 0cad80b804ce9cf8df6305837ba16e04b9dfc62385698ec08963c728b12b9da3`.

Dev line and verdict as written before step 5 (`dev-verdict.json` 15:46:18; the first unseen file, `run-1/gte-heldout.jsonl`, is from 15:51:47):
- `DEV gte 83/100 N 80/100 fixes [R4-javascript-17, R4-python-10, R4-tsx-07, R4-typescript-06, R5-javascript-04, R5-javascript-08, R5-tsx-07, R5-tsx-09] losses [R4-python-03, R4-typescript-03, R4-typescript-12, R5-javascript-05, R5-typescript-04] counted 8-5 p 0.5810546875`
- `part 1: fails (sign test: counted fixes 8, losses 5, p 0.5810546875; needs fixes > losses and p < 0.05; artifact fixes not counted [])`
- `part 2: fails (spread, counted fixes/losses by language: javascript 3/1, python 1/1, tsx 3/0, typescript 1/3)`
- `part 4: holds (dev run-2 flips 0 [])`; `part 5: holds (declared pick: 1 arm, 0 variants, no pick)`; `label: none`; `decision: owner`

Unseen (`judge-unseen.log`), information only (I9):
- `part 3: holds (one look: heldout 22/32 bar 20, github 23/33 bar 23, r10 25/40 bar 20; ties pass)`. Held-out: second look for gte; GitHub: second look; r10: first look (G12).
- `INFO heldout gte 22/32 vs baselines-r9 main 22/32 (information only)`; `INFO github gte 23/33 vs baselines-r9 main 23/33 (information only)`
- `UNSEEN 105 fixes 9 losses 2 p 0.0654296875` (decides nothing, I5).
- Unseen fixes: R6-tsx-01, R6-tsx-03, R6-typescript-06, R7-javascript-03, R10-python-14, R10-tsx-07, R10-typescript-01, R10-typescript-04, R10-typescript-11. Losses: R6-javascript-02, R7-javascript-01.
- `outcome: pre-registered rule parts 1 fails, 2 fails, 3 holds, 4 holds, 5 holds; all five hold: no; label: none; decision: owner`

Totals per set and language (N/gte/n; `report.log`):
- dev N 80 gte 83/100: javascript 24/26/28, python 23/23/25, tsx 11/14/20, typescript 22/20/27
- heldout N 20 gte 22/32: javascript 7/6/9, python 9/9/9, tsx 1/3/6, typescript 3/4/8
- github N 23 gte 23/33: javascript 8/8/10, python 10/10/10, tsx 3/3/6, typescript 2/2/7
- r10 N 20 gte 25/40: javascript 4/4/5, python 8/9/16, tsx 3/4/7, typescript 5/8/12

Flips (run 2 vs run 1): dev 0, held-out 0, GitHub 0, r10 0; the score files and caches of run 1 and run 2 have equal sha256 in every set.
At-risk hits: `R4-typescript-12` lost, `R5-typescript-04` lost, `R7-javascript-01` (GitHub) lost.
Expectation (written before the run): about 2 reachable dev fixes against 2 at-risk hits, so rule 1 was expected to fail; it failed.
Caveat (brief): N was built and judged with jina in the loop, so its dev hits may lean toward jina; this is stated, not corrected.
Per-question table: 24 changed rows are in `report.log`; all 205 rows, columns as the brief says, are in the PROOF file.

E′ run folders ever created: `20261125-151441-p4-r8-gte-n`, last step `report`, exit 0 (G06).

## 4. VERIFICATION (re-run at return time; verbatim lines in PROOF)
1. Both test files: `rc=0 6 passed in 0.04s`; `rc=0 4 passed in 9.03s`. sha256 `test_gte_e.py` `1e2d6f90…558840`, `test_gte_e_model.py` `bf0a3c9a…42ecef`, both equal to the RED end values.
2. Other suites: `test_score_r10.py rc=0 13 passed`, `test_stack_d.py rc=0 16 passed`, `rerankers/test_lane.py rc=0 11 passed`, `rerankers/test_scoring.py rc=0 3 passed`; same counts as at start.
3. Pairs 165/165 and 40/40, jina keys 205/205, `parity_ok True`, totals 80/20/23/20 (above).
4. Every `.exit` file is 0, for the nine steps pairs, replay, score-dev-1, score-dev-2, judge-dev, score-unseen-1, score-unseen-2, judge-unseen and report.
   - PLAN lines: `dev 5000 heldout 1600 github 1650 r10 2000 total 10250`, then 5000, 5000, 5250, 5250.
   - Each of the 4 score logs has one `NETWORK calls=0` line. `GTE_E sha256 9e8494…` is the same in all 8 step logs that print it.
   - Every file hash re-computed at return time equals the hash its step printed.
   - `ANCHOR R7-tsx-10 pairs 50 max-diff 0` in all 4 score logs; `BATCH1 max-diff 5.66e-06`.
   - `LAB-OVERLAP pairs 454 max-diff 3.46e-06` (dev) and `pairs 237 max-diff 1.74e-06` (unseen).
- File sha256: `dev-verdict.json` `785d4b883363487dfd5a537cbd902bfe717b1796d9ba1f56247897e34b5308ba`; `confirm.json` `f295a72d13c4edb7b85376d2a76c885de775b80a90f8053fc5ae516fb76387a1`; all pairs, scores and cache hashes are in PROOF.
- Review mailbox: `tuicr review list` → `[]`, exit 0; 0 review comments.

## 5. Declared
- FALLBACK:APPROACH `report` output pasted verbatim into the report→pasted verbatim into `PROOF-R8-GTE-N.md` because `lane_report_cap_guard` caps this report at 8000 bytes.
- After RED and before install, one gate was added to the draft: `pairs` refuses a `--source` other than the fixed-index run. The mutation table ran on the earlier draft; both test files pass on the installed file.
- No owner questions.

NEXT: owner reads sections 2-3 and decides keep or drop for gte on row N.
REPORT COMPLETE
