# REPORT-R1-UNSEEN-RED (lane qf-p4-r1-unseen)

## Result
- changed: new `swap-rerun/r1/test_open_unseen.py` holds 8 test ids (9 cases), run against a stub `open_unseen.py`.
- verified: all 9 cases failed on their own assertion; the other four suites passed and stayed byte-equal.
- blocker: none.
- next: GREEN code, then steps 0-4 in the existing R1 run folder (the brief says do not stop).

## RED
Command, run from `swap-rerun/` with `.venv-app` (`../.venv-app/bin/python`):
```
python -m pytest -q -p no:cacheprovider --rootdir . r1/test_open_unseen.py r1/test_rerank_r1.py v1/test_voyage_v1.py v1/test_voyage_v1_e2e.py v1/test_voyage_v1_fast.py -rf
9 failed, 73 passed in 30.89s
EXIT 1
```
- Each file alone: `test_open_unseen.py` 9 failed, EXIT 1; the other four suites 21, 24, 2 and 26 passed, each EXIT 0.
- The 9 failing ids and the failure each one showed are listed verbatim in `PROOF-R1-UNSEEN-RED.md`.
- Each test was written alone, run alone, and seen failing on its own assertion, never on an import or a fixture.
- The RED stub strips `--owner-open` and calls `rerank_r1.main` with the original gate, so each test failed on its own missing behaviour.
- test sha256 `be6913528da52c74ddb4782ae89a415e43b7e76dab92dd020b9f77ada42d84f8` (the same after GREEN).
- RED stub sha256 `1af91e90dcf1d2236d9428177252d782a11eb77fe26d80381d5d2f9203e75786`.
- Byte-equal files at RED: `rerank_r1.py` `7d52f414…bea22`, `test_rerank_r1.py` `b032bc20…44e18`, `LANE-R1.md` `b3ec648f…3fa8c`, all equal to the values before work.
- `LEAK-CHECK matches 0` (over `swap-rerun/r1`, `reports/`, `voyage-ledger.jsonl`, `shared/data/voyage-cache`, the R1 run folder and the scratchpad).

## Test Rigor Check
| # | break it catches | expected literal | why a fake or shallow build cannot pass |
|---|---|---|---|
| 1 | gate not swapped, a copy patched, original not restored, no OWNER-OPEN line | original: `read-once unseen sets need all 3 dev verdicts first: r1c has no readable dev-verdict.json (FileNotFoundError)`; wrapper: rc 0, one `_judge` call for r1b on 3 sets with the gate patched, `OWNER-OPEN r1b <RULING>` | The step stub records whether the gate in force is not the original; identity after return is checked. |
| 2 | written after the step, rewritten, a field or hash missing, log not appended | 6 keys; 3 hashes from `hashlib` on the real files; same bytes, mtime_ns and inode after call 2; log steps `["rerank","judge"]`; only 2 new files | The test computes the hashes itself; each stubbed step checks the file already exists. |
| 3 | part-4 check dropped | `BLOCKED read-once r1b: dev part 4 (flips) does not hold` | The verdict is otherwise valid by the real `_verdict_ok`. |
| 4 | repeat check dropped, exists-only, or a writing check | `BLOCKED repeat-pass dev - no readable <path> (FileNotFoundError)`; `BLOCKED repeat-pass dev - run-2/dev/result.json differs from <path>` | The real `repeat_check` wrote the file, and the verdict stays valid. |
| 5 | bare call runs or falls into argparse | `BLOCKED open_unseen.py needs --owner-open` for `[]` and for a full judge call | A fall-through gives `SystemExit 2` or the original gate's text. |
| 6 | override reaches r1c | `BLOCKED owner-open covers r1a and r1b only` | All three arms are valid, so only the arm rule refuses; the original gate passes this folder. |
| 7 | blank accepted, no strip, ruling not compared | `""` and `"   "` give `BLOCKED owner-open needs ruling text`; RULING with `"   "` gives `BLOCKED owner-open ruling differs from RULING` | `RULING` is patched so equality holds, leaving only the blank check. |
| 8 | `_verdict_ok` bypassed or reworded | `BLOCKED r1b replay-1/dev/result.json differs from its dev-verdict.json sha256` | Repeat-pass does not name replay-1, so only `_verdict_ok` sees the byte. |

- Fixtures use rerank_r1's own writers: `rerank_row` for rows, `repeat_check` for repeat-pass, `_stamp` + `_publish` for dev-verdict.json.
- Every refusal case also asserts rc 1, no step call and no new file.
- The autouse guard is copied from `test_rerank_r1.py:499-527` (temp key, ledger and cache; sockets blocked).

## Mutation table
Each mutant is a scratchpad copy of the GREEN `open_unseen.py` with one change, run against the unchanged test file. Runner `mutate.py` printed `MUTANTS 11 survived []`, EXIT 0; the unchanged control copy gave `9 passed`.

| mutation | test that fails | observed |
|---|---|---|
| gate skipped (never swapped) | 1, 2, 3, 4, 6, 7, 8 | 8 failed, 1 passed |
| r1c allowed | 6 | 1 failed, 8 passed |
| empty ruling allowed | 7 | 1 failed, 8 passed |
| part4 check dropped | 3 | 1 failed, 8 passed |
| repeat-pass check dropped | 4 (both cases) | 2 failed, 7 passed |
| `_verdict_ok` bypassed (file exists only) | 8 | 1 failed, 8 passed |
| owner-open.json rewritten each call | 2 | 1 failed, 8 passed |
| original gate not restored | 1 | 1 failed, 8 passed |
| log overwritten, not appended | 2 | 1 failed, 8 passed |
| ruling equality check dropped | 7 | 1 failed, 8 passed |
| flag check dropped (bare call runs) | 5 | 1 failed, 8 passed |

## Group counts
- middle 2: the path the override opens (the gate opens with no r1c verdict, plus the once-only record and log).
- edges 2: the original gate's own-arm parts that are kept (part 4, and r1b's dev repeat-pass in 2 cases).
- bad 4: wrong arm, missing ruling (no flag, or a blank or wrong ruling) and a tampered verdict.
- The counts match the brief.

## Notes
- Test 7 patches `open_unseen.RULING`, because `main` refuses any ruling unequal to RULING before the blank check runs.
- There is no r1a gate-pass test, because the brief lists none; the real r1a unseen steps use that path.
- FALLBACK:TOOL codebase-memory-mcp → Read/rg because `swap-rerun/` is not indexed (declared in the brief).

RED READY
REPORT COMPLETE
