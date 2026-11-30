# REPORT S0-ONEINDEX: red checks for one index (QAD20)

Only tests changed; no product code; no commit. Full proof: `PROOF-S0-ONEINDEX.md` beside this file.

## 1. Result
- Changed: D1 rows in `test_questions.py` and `test_run.py`, plus D2 checks 1-7 in 3 new files.
- Verified: the 3 new files exit 1 with 13 of 13 checks red for their named reason, and 0 collection errors.
- Blocker for S2: `test_freeze_r9.py:98` still demands a byte-for-byte KEEP, which QAD20 overrules (BRIEF-WRONG below).
- Next: the owner approves the red checks and rules on BRIEF-WRONG, then S1 builds `index.py`.

BRIEF-WRONG `test_freeze_r9.py:98` observed=`assert json.dumps(recs["R5-python-03"]) == json.dumps(T.BY_ID["R5-python-03"])`, a byte-for-byte KEEP. QAD20 makes a KEEP re-derive its 5 unit fields, so this row turns red after S2. The file is not owned, so I left it alone. It needs a D1 row and a thaw.

FALLBACK:APPROACH `test_stale_index.py`→`test_stale_guard.py` because the `script_seal` hook blocked the brief's name. It read the path ending `index.py` as the sealed `fixplan/index.py`.

FALLBACK:APPROACH `test_run.py`: beyond `:44-53`, I edited the docstring `:4-10` and the CLI flags `:74-76`, which the guard-pass row `:69` needs.

FALLBACK:APPROACH the stamp helpers live in `test_units_n.py:40-87`. `test_questions.py:14-15` and `test_run.py:42-43` load them by path, which keeps `test_questions.py` at 200 lines.

## 2. Tests (command and exact failure lines: PROOF P-1; exit 1 per file)
| # | Test | Group | Tag | Red because |
|---|---|---|---|---|
| 1 | `test_units_n.py:97` | middle | new | `has no attribute 'units_n'` |
| 2 | `test_units_n.py:114` | middle | new | `--write-units` writes nothing |
| 3 | `test_unit_source.py:45` | edge | new | `no units-n writer` |
| 4 | `test_unit_source.py:74` (4 cases) | bad | new | `unrecognized arguments: --units-dir` |
| 5 | `test_unit_source.py:107` (2 cases) | middle | new | `unrecognized arguments: --units-dir` |
| 6 | `test_stale_guard.py:54` (2 cases) | bad | new | `run.py` is missing |
| 7 | `test_stale_guard.py:86`, `:97` | bad | new | `run.py` is missing |
| D1 | `test_questions.py:139` KEEP row | edge | new | `unrecognized arguments: --units-dir` |

D1 rows changed:
- `test_questions.py:3-5` docstring.
- `:14-15` helper load.
- `:21-22` `FIVE`/`KEPT`.
- `:103-105` commit, the stamped units-n file and the garbage old list.
- `:126` `--units-dir`.
- `:139-145` KEEP except the five fields.
- `:148` comment.
- `test_run.py:46-66` manifest `index_sha256` and `units`, the `data/tiny` checkout and its units-n file.

## 3. Test Rigor Check (per-test table and mutation table: PROOF P-2)
- Every expected value is a literal: unit rows were hand-checked against the source lines, and KEEP positions were worked out by hand and matched by `R.span_position`.
- Each check has a control twin that passes, so refuse-all and accept-all builds both fail.
- 16 mutations listed in PROOF P-2 are each caught by at least one check.
- Sanity runs (PROOF P-4) show each fixture edit changes only its own stamp field, and the audit hook catches a real `shared/data/units-flask.json` open.

## 4. Group counts (brief reasons `LANE-S0-ONEINDEX.md:77-79`)
- Middle 4 (checks 1, 2, 5 ×2): the new step, the writer and the manifest carry the index.
- Edge 2 (check 3, D1 KEEP): big files and kept questions are where the lists differ.
- Bad 8 (check 4 ×4, 6 ×2, 7 ×2): a stale or old source must stop the run.

## 5. Before and after (each file alone; PROOF P-5)
| File | Before | After | Why |
|---|---|---|---|
| `test_questions.py` | 14 passed, exit 0 | 14 failed, exit 1 | 14 of 14 fail on `--units-dir` (D1 `World.run`) |
| `test_run.py` | 23 failed, exit 1 | 23 failed, exit 1 | `run.py` not built |
| `test_freeze_r9.py` | 22 passed, exit 0 | 22 failed, exit 1 | 22 of 22 fail on `--units-dir`; green after S2 except `:98` |
| `test_integration.py` | 1 failed, 13 passed | 10 failed, 4 passed | 9 `test_xq_*` rows fail on `--units-dir`; `test_xbase` needs `rescore.py` |
| `test_rescore.py` | 10 failed | 10 failed | `rescore.py` not built |

Files changed (`wc -l`):
- `test_questions.py` 200; `test_run.py` 190; `test_units_n.py` 134 (new); `test_unit_source.py` 125 (new); `test_stale_guard.py` 121 (new).
- This report and its PROOF file.
- `.lane-done-check.<session>` (brief step 2).
- My scratch probes rewrote the cache `fixplan/__pycache__/index.cpython-311.pyc`; I removed the 5 `test_*.pyc` they created.
- No ledger row, because FILES OWNED forbids it; the parent adds it.

Open questions:
1. Units-n layout: flat keys `units`, `index_sha256`, `deps_sha256` (5 path keys), `repo_head`, `units_sha256` (`test_units_n.py:5-10`). blocking: no.
2. Interfaces:
   - `index.py --write-units --out D ROOT…`
   - `guard(..., units_dir, data)` with checkouts at `data/<repo>`
   - `questions.py --verify --manifest P --units-dir D`
   - blocking: no.
3. The questions loader checks `index_sha256`, `deps_sha256` and `repo_head`, not a fresh pass; the run guard does the fresh `units_sha256` check. blocking: no.
4. Check 7b pins `run.main(guard flags + --out D)` with a fake `retrieval.app_embedder`. F-RUN2 may extend the fixture (reranker fake, baselines). blocking: no.
5. BRIEF-WRONG `test_freeze_r9.py:98`: default is a D1 row plus a thaw before S2. blocking: yes for S2, no for S0.
6. The brief name `test_stale_index.py` is blocked by the seal hook; later briefs should say `test_stale_guard.py`. blocking: no.

## Verification
- P1: `test_units_n` exit 1 (2 failed), `test_unit_source` exit 1 (7 failed), `test_stale_guard` exit 1 (4 failed); 0 collection errors. Holds.
- P2: all 8 files were re-run at return time; exit codes above and verbatim in PROOF P-5. Holds.
- P3: only owned files changed (with the rename under FALLBACK); every test file is 200 lines or fewer. Holds.
- P4: `sha256sum` (exit 0) gives `index.py` `7c43c3bd…a98c4fd3` and `questions.py` `dc7083de…757798e1` (full in PROOF P-5); both equal their start values. `run.py` is absent. Holds.
- Review mailbox: `tuicr review list` printed `[]`, so there are 0 review comments.

NEXT: owner reviews the red checks and rules on BRIEF-WRONG `test_freeze_r9.py:98` before S1.
REPORT COMPLETE
