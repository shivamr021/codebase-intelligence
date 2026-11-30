# REPORT qf-p4-v1-fast — RED

## 1. Result

- Changed: new file `swap-rerun/v1/test_voyage_v1_fast.py` with 17 tests, which make 22 ids, plus the three change-2 edits in `test_voyage_v1.py`.
- Verified: the new file fails 22 of 22 ids; the old unit file fails only tests 12, 15 and the pin test; e2e passes.
- Blocker: none. `voyage_v1.py` is untouched, and its sha is the same as at lane start.
- Next: the owner go of 2026-11-26 says to go straight into GREEN, so the lane continues without a RED review.

## 2. RED section

Commands and verbatim results: `PROOF-V1-FAST-RED.md` section A. Each result line is quoted from the run:

```
test_voyage_v1_fast.py rc 1
22 failed in 15.57s
test_voyage_v1.py rc 1
3 failed, 21 passed in 0.20s
test_voyage_v1_e2e.py rc 0
2 passed in 7.74s
```

- Failing ids and the RED reason of each test: `PROOF-V1-FAST-RED.md` section B.
- Each test was written and run alone before the next one, and its RED reason was seen.
- Ids: 16 single tests plus 6 cases of test 13 make 22. Only test 13 is parametrized.
- Old file failing ids: test 12 (`test_voyage_v1.py:221`), test 15 (`:256`) and the pin test. These are the three the brief expects.

Test file sha256 values (`sha256sum`, run after the RED run):

```
53779801088a8d70c4e5448d211778bcca3ccc35f8b732c0ab94a865520557b5  test_voyage_v1.py (old, lane start)
7c7592ba539870ebe467134c53c7cae57ee39a58fc7469f6eafca1835ca9ee46  test_voyage_v1.py (new, RED end)
4d436270df88dc27fab4e169d29005b79f0d102622676e49922e0bc4ee39a756  test_voyage_v1_e2e.py (unchanged)
ca065799aed4cb91b31ee6c1d6de51d8cc7e4a87059e98a715857f4e36bb1f42  test_voyage_v1_fast.py (new, RED end)
c518e129ba5b24742eb8c4b957ccd658267031e8305d153110254fff170ebc7e  voyage_v1.py (unchanged)
```

The three change-2 edits in `test_voyage_v1.py`, and nothing else:
- (i) The `VOYAGE` literal (`:469-472`) now has `"lane_cap": 40000000` and `"workers": 8`.
- (ii) Test 12 (`:221`) is renamed to `..._pass_40000000`. A ledger of 39,980,000 plus 20,000 sends once. A ledger of 39,990,000 plus 20,000 stops at `lane-cap` with 0 sends.
- (iii) Test 15 (`:256`) seeds the one ledger with `old/run-1` at 30,000,000. Folder a spends 5,000,000; folder b's 5,500,000 then stops at `lane-cap` with 0 sends.

`LEAK-CHECK matches 0`. The scope was the three test files, `voyage_v1.py`, `voyage-ledger.jsonl` and `shared/data/voyage-cache/`.

Interface the tests pin, for GREEN:
- `request_all(..., workers=1)`, with `V.WORKERS = 8` and `"workers": 8` in the pin.
- `repeat_vectors(v1, v2, q1, q2)` prints the two NOISE lines and raises `api-noise vectors`.
- `top5_check(set, one, two, by_id)` raises `api-noise <set> <k> questions`.
- `replay_compare(set, run1_doc, replay_doc)` raises `replay <set>`.
- `replay_question(...)` re-scores one question, as `one_question` does.
- The new step `replay` writes `replay-1/<set>/{result.json,replay-pass.json}`, and `score --n 2` writes `run-2/<set>/repeat-pass.json`.
- Judge refuses with `repeat-pass <set>` or `replay <set>` when a pass file is missing.

## 3. Test Rigor Check

Per test: the break it catches, its expected literal, and why a fake or shallow build cannot pass. See `PROOF-V1-FAST-RED.md` section C.

## 4. Mutation table

Each realistic mutation, with the test that catches it, is in `PROOF-V1-FAST-RED.md` section D. GREEN runs these mutations on a scratchpad copy and records what it observes.

## 5. Group counts

- Middle 6: tests 1-6. The brief's reason is "the paths every redo passes through". The work matches it: parallel send, order, the call site, noise, and replay twice.
- Edge 5: tests 7-11. The brief's reason is "the limits of the new rules, two of them money limits". The work matches it: the 429 pause, the in-flight gate and the race are money limits; the floor and the question-or-piece cases are the others.
- Bad 6: tests 12-17. The brief's reason is "each guard that could hide a wrong result or waste money". The work matches it, with one test per guard.

## 6. Notes

- FALLBACK:TOOL codebase-memory-mcp→Read/rg because `swap-rerun/` is not indexed (`LANE-V1-FAST.md:7`).
- Tests 3, 4 and 11 use a tmp stand-in for H's index: 300 or 1100 hand texts, with `V.H_RUN`, `V.H_TEXTS_SHA` and `V.H_TEXTS` monkeypatched, as `test_voyage_v1.py:623-625` does. The 205 real questions and the real tokenizer still run.
- Owner question Q1: should `smoke` keep its 1e-5 repeat stop, since change 3 replaces only step 3's rule? Default: yes, unchanged. blocking: no.
- Nothing was committed. No subagent was spawned.

RED READY
REPORT COMPLETE
