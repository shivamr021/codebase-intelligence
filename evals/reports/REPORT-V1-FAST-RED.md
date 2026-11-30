# REPORT qf-p4-v1-fast — RED, round 4

## Result
- Changed: tests 10, 11, 12 rewritten and tests 18-21 added in `swap-rerun/v1/test_voyage_v1_fast.py`.
- Verified: those 7 ids fail for their own reason; the other 19 ids, `test_voyage_v1.py` and the e2e file pass.
- Blocker: none; RED does not stop for review (owner go 2026-11-26), so GREEN follows at once.
- Next: code change 3 (new rule) and the `repeat-check` step in `voyage_v1.py`, then resume the run.

## RED section
Command, verbatim summary lines and each failing assertion: `PROOF-V1-FAST-RED-R4.md` sections A-C.

```
test_voyage_v1_fast.py: 7 failed, 19 passed in 17.23s   EXIT 1
test_voyage_v1.py:      24 passed in 0.14s              EXIT 0
test_voyage_v1_e2e.py:  2 passed in 7.81s               EXIT 0
```

| # | failing id (short) | its own reason |
|---|---|---|
| 10' | `..._0_999_passes_0_99899_stops_and_run_2s_worst_0_9993_passes` | the floor is still 0.9999 |
| 11' | `..._at_0_99899_and_passes_both_at_0_9993` | `embed --n 2` refuses 0.9993 |
| 12' | `..._across_a_real_gap_..._writes_no_pass_file` | the stop does not list gap and drift (c3) |
| 18 | `..._near_tie_swap_passes_at_level_same_set_...` | exact equality refuses a near tie |
| 19 | `..._gap_equals_drift_stops_and_half_that_gap_passes` | the half-gap swap is refused |
| 20 | `..._hit_flips_pass_only_when_..._near_tie` | a near-tie hit flip is refused |
| 21 | `..._repeat_check_judges_stored_vectors_...` | no `repeat-check` step exists (argparse exit 2) |

| file | sha256 before round 4 | after RED |
|---|---|---|
| `test_voyage_v1_fast.py` | `ca065799aed4cb91b31ee6c1d6de51d8cc7e4a87059e98a715857f4e36bb1f42` | `2a6c98cd88523d4c231957aeee1054051d158783746e348fc1ff95635f71c0db` |
| `test_voyage_v1.py` | `7c7592ba539870eb…ee46` | unchanged |
| `test_voyage_v1_e2e.py` | `4d436270…a756` | unchanged |
| `voyage_v1.py` | `17cfb5ecbe87d298…f931f` | unchanged |

- Amended after the GREEN mutation check: test 18 now moves F (collapsed 6th), not D, so a top-5 drift scope fails it.
- Final `test_voyage_v1_fast.py` sha256 is `088386f8ce18f82e3e56c140d86b5ee26b5f485825db964d8a37f468606ad30d` (`PROOF-V1-FAST-R4.md` B).
- Tests 10-12 keep their numbers and place; their names changed because the old names held the old numbers (old names: proof D).
- Interface named by the lane: `top5_check` returns `{questions, level, drift, near_tie_swaps, near_tie_flips}`.
- New `repeat_pass(run, name, by_id)` alone writes `run-2/<set>/repeat-pass.json`; `score --n 2` calls it.
- New step `repeat-check --n 2 --run <run>` writes `run-2/index/repeat-vectors.json` on a pass.
- An id's score is read through `fused` (score stores `scores` aligned to `fused`, `voyage_v1.py:1349`).

## Test Rigor Check
| # | break it catches | expected literal | why a shallow build fails |
|---|---|---|---|
| 10' | floor 0.9999; `>` for `>=`; loose floor; float32 cosine | 0.999 and 0.9993 pass; 0.99899 `api-noise vectors` | the 0.999 pair is 0.99899995 in float32 (asserted) |
| 11' | floor on one kind only; not in `embed --n 2`; embed at 0.9999 | 2 × exit 1 `api-noise vectors`, then exit 0 | the real embed step must refuse 0.99899 and pass 0.9993 for both kinds |
| 12' | raw `ranked[:5]`; set compare; no gap test; no gap/drift listed; file after stop | `api-noise dev 1 questions`, gap 0.05, drift 0.001, no file | raw top 5 and the collapsed set are equal by arrangement |
| 18 | exact equality; drift scope; level; swap count; no file | `same-set`, drift 0.001, swaps 1, flips 0, file written | drift 0.001 comes only from D's row; the pair alone gives 0.0003 |
| 19 | `<=` for `<`; exact equality | equal gap stops; half gap `same-set` | dyadic scores make gap == drift exactly (asserted) |
| 20 | flips always refused or passed; raw or run-2 5th/6th; level | near `same-average`, 2, 2; far `dev 1 questions`, D-1 only | raw ranks 5/6 (A5, B) are 0.05 apart |
| 21 | re-embed; no guard; ledger touched; file on stop; score without file | exit 0, `NETWORK calls=0`, ledger 3000000 both; stop exit 1; score `repeat-vectors run-2` | tripwires on `make_send`, `E.start`, `_setup`, `ScoreCache`; guard spy sees 2 calls |

## Mutation table (planned; observed after GREEN in `REPORT-V1-FAST.md`)
| mutation | test that should fail |
|---|---|
| `COS_FLOOR` left 0.9999 | 10', 11' |
| `>` for `>=` at the floor | 10' |
| float32 cosine (`einsum` on float32) | 10' (closes DEFER:V1F-COS32 if seen) |
| floor on pieces only / questions only | 11' (a) / 11' (b) |
| top 5 compared as sets | 12' (closes DEFER:V1F-ORDER if seen) |
| top 5 on raw `ranked[:5]` | 12' |
| near tie `gap <= drift` | 19 |
| exact equality kept | 18, 19, 20 |
| drift over the swapped pair only | 18 |
| score read by `ranked` position | 18, 20 |
| hit flip without the 5th/6th test | 20 |
| 5th/6th gap from raw ranks | 20 |
| level `exact-order` when only the set holds | 18 |
| pass file written before the check | 12' |
| `repeat-check` builds a sender | 21 |
| `repeat-check` without `R.no_network` | 21 |
| `score --n 2` gate removed | 21 |
| `repeat-vectors.json` on a failed floor | 21 |

## Group counts
| group | brief | written | brief's reason | match |
|---|---|---|---|---|
| middle | 6 (1-6) | 6, unchanged | paths every redo passes through | yes |
| edge | 5 (7-11) | 5; 10, 11 rewritten | limits of the new rules | yes |
| bad | 6 (12-17) | 6; 12 rewritten | guards that could hide a wrong result | yes |
| round 4 | 4 (18-21) | 4 | near-tie rule and free repeat-check | yes |

Ids in the file: 20 single tests plus 6 parametrized cases of test 13 = 26, matching `7 failed, 19 passed`.

## Notes
- FALLBACK:TOOL codebase-memory-mcp→Read/rg because `swap-rerun/` is not indexed.
- Tests 12' and 20 (far case) give run-2 `ranked` that disagrees with run-2 `scores`: a swap across gap 0.05 with drift 0.001 cannot happen with sorted scores.
- No paid call, no run-folder file and no product code changed in RED.

RED READY
REPORT COMPLETE
