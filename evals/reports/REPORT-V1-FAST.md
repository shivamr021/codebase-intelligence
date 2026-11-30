# REPORT qf-p4-v1-fast — GREEN, round 4 (resumed run)

STATUS: done. Run folder `shared/data/runs/20261126-165810-p4-v1-fast`. Proof: `PROOF-V1-FAST-R4.md` (tests, mutations, step lines, sha256); RED: `REPORT-V1-FAST-RED.md`.

## Result
- Changed: `voyage_v1.py` now has the round-4 run-2 rule, a free `repeat-check` step and a `score --n 2` gate.
- Verified: all five suites exit 0, and the resumed run finished every step with exit 0 and 0 new tokens.
- Blocker: none; run 2 passed at level `exact-order` on all four sets, and every replay was byte-equal.
- Next: the owner decides on V1; dev parts 1 and 2 fail, so the rule says no keep.

## What happened, and why
- Run 2's stored vectors were judged by the new rule: the lowest piece cosine 0.99930 is above the 0.999 floor.
- Run 2 then gave the same top 5, in the same order, as run 1 on every question; drift was 0.
- The replay of run 1's own vectors matched run 1 byte for byte, so our own code repeats.
- V1 beats H on every set, but dev has 5 fixes and 1 loss, which is not enough for the sign test.

## Measured numbers
| set | H hit5 | V1 run 1 | V1 run 2 | replay | REPEAT level | vec-leg gold@50 H → V1 |
|---|---|---|---|---|---|---|
| dev | 80/100 | 84/100 | 84 | pass 100/100 | exact-order | 92 → 98 |
| heldout | 22/32 | 23/32 | 23 | pass 32/32 | exact-order | 23 → 32 |
| github | 22/33 | 23/33 | 23 | pass 33/33 | exact-order | 21 → 30 |
| r10 | 28/40 | 30/40 | 30 | pass 40/40 | exact-order | 32 → 39 |

- Dev fixes: `R4-typescript-02`, `R5-javascript-08`, `R5-tsx-03`, `R5-tsx-10`, `R5-typescript-01`; dev loss: `R4-python-14`.
- Unseen: 5 fixes and 1 loss (`R6-typescript-06`), p 0.21875, information only.
- `JINA-SAME` held with max-diff 0: dev 3509/3509, heldout 1098/1098, github 1079/1079, r10 1347/1347.

## Rule parts (pre-registered; verbatim lines in proof C)
- Part 1 fails: counted fixes 5, losses 1, p 0.21875, and the rule needs p < 0.05.
- Part 2 fails: python has 0 fixes and 1 loss, so one language has more losses than fixes.
- Part 3 holds: heldout 23/32 (bar 22), github 23/33 (bar 22), r10 30/40 (bar 28).
- Part 4 holds: 0 flips in every set, judged on run 1 against replay-1 (`part4_pair` "run-1 vs replay-1").
- Part 5 holds; label none; not `underpowered`, because fixes plus losses is 6.
- `OUTCOME part1 fails part2 fails part3 holds part4 holds part5 holds label none info-only yes decision: owner`.
- Caveat, stated not corrected: H was built and judged with bge in the loop, and jina still reads only 1024 tokens.

## NOISE and REPEAT lines (verbatim)
```
NOISE pieces max-diff 0.00385746 min-cos 0.9992969081204789 over1e-4 6937/20795
NOISE questions max-diff 0.000792708 min-cos 0.9999798129358046 over1e-4 27/205
LEDGER total before 12820068 after 12820068
REPEAT run2 vectors pass (cosine >= 0.999) for 20795 pieces and 205 questions
REPEAT dev level exact-order drift 0 near-tie-swaps 0 near-tie-flips 0
REPEAT heldout level exact-order drift 0 near-tie-swaps 0 near-tie-flips 0
REPEAT github level exact-order drift 0 near-tie-swaps 0 near-tie-flips 0
REPEAT r10 level exact-order drift 0 near-tie-swaps 0 near-tie-flips 0
```

## Speed, workers, tokens and cost
- `WORKERS = 8` for run 1 and run 2 (`EMBED wall ... workers 8` in both embed logs); compare runs only at 8 workers.
- Arithmetic: 3,151,565 tokens / 168 requests ≈ 18,760 per request; 8 workers ≈ 3.6M TPM and 192 RPM.
- Embed wall time: run 1 70.1 s and run 2 57.4 s (round 3), against the old serial 416 s.
- Round 4 embedded nothing.
- Ledger: 12,820,068 tokens in 693 lines before and after round 4; the ledger file sha256 is unchanged (`39166715…9b97`).
- Each build used 3,151,565 tokens (≤ 6,000,000); the ledger is under the 40,000,000 cap.
- Cost at $0.12 per million tokens (unverified list price): $0 for round 4, $1.5384 for the whole ledger.

## Step results (all round-4 steps free, each exit 0)
`repeat-check`, `build-2`, `score-1-dev`, `replay-dev`, `score-2-dev`, `judge-dev`, `score-1-unseen`, `replay-unseen`, `score-2-unseen`, `judge-unseen`, `report`.
- Every step printed `NETWORK calls=0`; no `embed` or `smoke` ran, so no Voyage send happened.
- `RUN-2 BUILD pieces.json equal True texts.json equal True`; build-2 wrote the run-2 pieces, texts and manifest.
- `dev-verdict.json` (18:55:30) was written before `run-1/heldout` (18:58:56), which meets P4.
- Files present before round 4 keep their old times (16:59 to 17:02); 79 new files were added; nothing was deleted.
- The old folders `…142009-p4-v1-voyage` and `…145121-p4-v1-voyage` have 0 files changed in the last 4 hours.

## Tests and sha256
- `test_voyage_v1.py` 24 passed, `test_voyage_v1_e2e.py` 2 passed, `test_voyage_v1_fast.py` 26 passed, each EXIT 0.
- `r8/test_score_r10.py` 13 passed and `r8/test_header_h.py` 9 passed, each EXIT 0.
- `test_voyage_v1.py` `7c7592ba539870eb…ee46` and `test_voyage_v1_e2e.py` `4d436270…a756` are unchanged.
- `test_voyage_v1_fast.py` is `088386f8…d30d`, and `voyage_v1.py` is `8e29cdd718d5b856…4020`.
- Mutation check: 20 realistic mutations, all 20 caught after the test 18 fix (proof B).
- DEFER:V1F-ORDER closed: the set-compare mutation fails tests 12', 18 and 19.
- DEFER:V1F-COS32 closed: the float32 cosine mutation fails test 10'.
- `LEAK-CHECK matches 0` over the run folder, both reports, both proof files, code, tests, ledger and cache.

## Changes to the code (`voyage_v1.py`)
- `COS_FLOOR` is 0.999 (`:69`); `top5_check` applies the near-tie rule and returns level, drift and lists (`:666`).
- `repeat_pass` alone writes `repeat-pass.json` (`:721`); `_score` calls it for run 2.
- New: the `repeat-check` step (`:1501`) and the `score --n 2` gate `_repeat_vectors_gate` (`:741`, called at `:1773`).
- FALLBACK:APPROACH parity pin → `RESUME_R4` because the R4-3 resume runs new code in a folder pinned to the old code.
- `RESUME_R4` (`:73`) lets `_parity_gate` accept the round-3 sha `17cfb5ec…` for this one folder only, and each step prints it.

## AUDIT GATE (DONE-CHECK)
- F1 met: 7 round-4 ids failed for their own reason, all other ids passed, and both other test files kept their sha.
- F2 met: all three V1 files exit 0, and `test_voyage_v1.py` is `7c7592ba539870eb…`.
- F3 met: parity held (205/205); `repeat-check` printed `NETWORK calls=0` and an unchanged ledger; all replays byte-equal.
- F6 met: the ledger total was 12,820,068 before and after round 4.
- F4 met: embed wall time per run, `WORKERS` and its arithmetic are above.
- F5 met: P4 times above; P5 ≤ 6M per build and ≤ 40M lane; P6 leak 0; P7 above; P8 re-run at return.

## Notes
- FALLBACK:TOOL codebase-memory-mcp→Read/rg because `swap-rerun/` is not indexed.
- The judge text says "dev run-2 flips 0"; that wording comes from `gte_e`, but the pair judged is run 1 against replay-1.
- Nothing was committed, no subagent was spawned, and the keep or drop decision on V1 stays with the owner.

NEXT: the owner reads this verdict and decides on V1; the rule's own answer is no keep, because parts 1 and 2 fail.
REPORT COMPLETE
