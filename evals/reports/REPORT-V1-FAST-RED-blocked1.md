# REPORT qf-p4-v1-fast (RED)

STATUS: BLOCKER: test files sealed. The `script_seal` hook refuses every write under the `test_voyage_v1` name rule, so no RED test exists and GREEN did not start.

## 1. Result

- Changed: nothing. All three `swap-rerun/v1/*.py` files hash exactly as they did at the start of the lane.
- Verified: the baseline suites pass: score_r10 13, header_h 9, v1 unit 24, v1 e2e 2, each rc 0.
- Blocker: the hook blocks the three change-2 edits and also the new file `test_voyage_v1_fast.py`.
- Next: the owner thaws `swap-rerun/v1/test_voyage_v1.py`, then relaunches this lane with the same brief.

## 2. What happened, and why

- The brief says "The thaw covers `test_voyage_v1.py`" (`split-p4/LANE-V1-FAST.md:27`). No thaw is in force.
- The first Edit, change 2 (i) on the `VOYAGE` literal, was denied. Here is the hook text (start of the message):
  `script_seal: /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/v1/test_voyage_v1.py is sealed. Lane qf-p4-v1 wrote it, and its report .../reports/REPORT-V1-RED.md ended with REPORT COMPLETE on 2026-11-26.`
- Changes 2 (ii) and 2 (iii) were denied the same way.
- Writing the new file `swap-rerun/v1/test_voyage_v1_fast.py` was also denied. The deny named `test_voyage_v1.py`, so the seal's name rule covers the new file as well.
- The hook names only owner routes as the fix. One is a lane card with `thaw=/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/v1/test_voyage_v1.py` and a go after that card. The other is `go_ledger.py phase --file <path> --step thaw`, a go, then `script_seal.py thaw <path>`.
- I did not run any thaw, and I did not try to write the files another way. The contract says "never tunnel around a hook".
- `script_seal.py status` (rc 0, 43 lines) had no line for `test_voyage_v1`. So the deny comes from the name rule, not from a per-file seal row. This is labelled a reading, not verified.
- The owner's go in this session (skip the RED review and go straight to GREEN) does not unlock the seal. The brief also keeps every STOP and BLOCKED rule.
- GREEN needs all of RED's tests seen red first (owner rule 6, brief step 3). So GREEN did not start. Nothing paid ran, no ledger row was added, and no run folder was made.

## 3. RED section

The commands below are the baseline at lane start. No RED run happened because no test file could be written.

```
cd /home/anshu0312; P=personal/ai-feature-lab/p4-chunking; env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1 $P/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir <dir> <file>
r8/test_score_r10.py rc=0  13 passed in 0.39s
r8/test_header_h.py rc=0   9 passed in 0.10s
v1/test_voyage_v1.py rc=0  24 passed in 0.17s
systemd-run --user --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 env OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 EMBED_THREADS=8 <same env> taskset -c 0-7 $P/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir $P/swap-rerun/v1 $P/swap-rerun/v1/test_voyage_v1_e2e.py
e2e rc=0  2 passed in 8.89s
```

File hashes at lane end (`sha256sum`, run again just before this report). They are the same as at the start:

```
53779801088a8d70c4e5448d211778bcca3ccc35f8b732c0ab94a865520557b5  test_voyage_v1.py
4d436270df88dc27fab4e169d29005b79f0d102622676e49922e0bc4ee39a756  test_voyage_v1_e2e.py
c518e129ba5b24742eb8c4b957ccd658267031e8305d153110254fff170ebc7e  voyage_v1.py
```

- `test_voyage_v1_fast.py`: does not exist (`ls`: "No such file or directory").
- The brief hash is `3867bc9caa4320029f273d3201d638ef0a9271b46a82be6ada605993be398327`. This equals the hash in round-5 review PASS (`REVIEW-BRIEF-V1-FAST-r5.md:216`).
- Failing ids: none, because no new tests exist.

## 4. Design worked out before the block (for the relaunch; GREEN still implements it)

This is the interface the 17 tests were going to pin. It is listed so the relaunch does not have to work it out again.

- Seam A: `request_all(..., workers=1)`, and `V.WORKERS = 8`. The pin adds `"workers": 8` and sets `"lane_cap": 40000000`.
- Seam C, vectors: `V.repeat_vectors(v1, v2, q1, q2)` prints the two `NOISE` lines. It raises `api-noise vectors` when any cosine is under 0.9999.
- Seam C, top 5: `V.top5_check(set, one, two, by_id)` compares each question's ordered `collapse_top` ids and its hit5. A failure raises `api-noise <set> <k> questions`.
- Seam D, replay: `V.replay_compare(set, run1_doc, replay_doc)` does the per-field byte check. `V.replay_question(run, record, pieces, meta, cache_dir)` re-scores one question.
- Seam D, files: `replay` writes `replay-1/<set>/replay-pass.json` only when the check passes. Judge refuses unless `repeat-pass.json` and `replay-pass.json` both exist.
- Exact float32 hand pairs for tests 10 and 11, checked with numpy (float64 formula, then float32):
  - Against `e0`, the vector `(9999, 141, 10, 3, 3, 0…)` gives cosine 0.9999 exactly in float64. In float32 it gives 0.9998999834060669.
  - Against `e0`, the vector `(99989, 1483, 23, 6, 5, 0…)` gives 0.99989 in float64.
- Test 9 seeds the ledger with 19,990 rows of 2,000 (39,980,000 tokens) and uses estimates of 10,000. That leaves room for exactly 2 sends. The many rows make a non-atomic gate race likely.

## 5. Test Rigor Check, Mutation table, Group counts

- None of these exist: no test was written, so there is no test to check or mutate.
- The planned groups stay as the brief says: middle 6, edge 5, bad 6, for 22 failing ids. Only test 13 is parametrized (6 cases).

## 6. Open question

- Q1: should the owner thaw `test_voyage_v1.py` (which also unblocks `test_voyage_v1_fast.py`) before the relaunch? Recommendation: yes, because the brief already rules this thaw in. blocking: yes.
- Also unverified: whether `voyage_v1.py` itself is sealed. I did not try to edit it, because GREEN cannot start without RED. If it is sealed, GREEN needs the same thaw.

## 7. AUDIT GATE (DONE-CHECK)

- F1 RED: NOT met. No new file exists, and the change-2 edits are blocked by the hook. `test_voyage_v1_e2e.py` sha is unchanged (`4d436270…a756`).
- F2-F5 GREEN: NOT met, because GREEN did not start. Nothing paid ran and no run folder exists (`ls` found no `*p4-v1-fast*` folder).
- Nothing was committed. No subagent was spawned. No sealed file was changed.

NEXT: the owner thaws `swap-rerun/v1/test_voyage_v1.py` through the seal's owner route, then relaunches `LANE-V1-FAST.md` with the GREEN-continue go.
REPORT COMPLETE
