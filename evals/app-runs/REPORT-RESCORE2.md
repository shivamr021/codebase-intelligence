# REPORT-RESCORE2: chartjs + excalidraw rescore at app c0ddafa (MAX_FILES 2000)

One paid run, exit 0. No files were cut. Excalidraw dev went from 21/27 to 27/27. Chartjs did not change. Spend was 3,385,852 tokens, under the 3,500,000 cap.

`$D` = `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/viva/build/viva-check`.

## Result

Hit@5, strict span rule (`score_r10.score_row: collapse_top K=5 + strict span_hit`). "unseen" = heldout + github + r10.

| repo | source | dev | heldout | github | r10 | unseen |
|---|---|---|---|---|---|---|
| chartjs | this run (c0ddafa, MAX_FILES 2000) | 29/30 | 9/9 | 10/10 | 7/8 | 26/27 |
| chartjs | full-run-1 (2694b30, MAX_FILES 500) | 29/30 | 9/9 | 10/10 | 7/8 | 26/27 |
| chartjs | lab R1c (run-1) | 29/30 | 7/9 | 10/10 | 7/8 | 24/27 |
| excalidraw | this run (c0ddafa, MAX_FILES 2000) | 27/27 | 9/10 | 4/6 | 8/8 | 21/24 |
| excalidraw | full-run-1 (2694b30, MAX_FILES 500) | 21/27 | 9/10 | 4/6 | 8/8 | 21/24 |
| excalidraw | lab R1c (run-1) | 27/27 | 9/10 | 4/6 | 8/8 | 21/24 |

Both repos together, this run: dev 56/57, heldout 18/19, github 14/16, r10 15/16, unseen 47/51.

Sources, all reread from file:
- This run: `$D/rescore2-run-1/chartjs/result.json` and `$D/rescore2-run-1/excalidraw/result.json`.
- full-run-1: `$D/full-run-1/chartjs/result.json` and `$D/full-run-1/excalidraw/result.json`. A recount from their per-question rows gave the same totals.
- R1c: `build/base/saved/rescore.json` holds totals only. The per-question rows come from the saved files it names, `.../20261126-212436-p4-r1c-tie/r1c/run-{1,2}/<set>/result.json`. R1c run-1 and run-2 agree on every selected row (0 differ).

### Derived 5-repo totals

These are "derived": full-run-1 rows for requests, flask and zod, plus this run's chartjs and excalidraw rows.

| set | derived 5-repo | full-run-1 5-repo (from `$D/full-run-1/result.json`) |
|---|---|---|
| dev | 99/100 | 93/100 |
| heldout | 30/32 | 30/32 |
| github | 30/33 | 30/33 |
| r10 | 36/40 | 36/40 |
| unseen | 96/105 | 96/105 |

## Changes vs full-run-1

Six questions changed. All are excalidraw dev questions, and all went from miss to hit. Chartjs had no changes.

| id | repo | set | this run | full-run-1 |
|---|---|---|---|---|
| R4-javascript-02 | excalidraw | dev | hit | miss |
| R4-javascript-04 | excalidraw | dev | hit | miss |
| R4-javascript-06 | excalidraw | dev | hit | miss |
| R4-javascript-08 | excalidraw | dev | hit | miss |
| R4-javascript-10 | excalidraw | dev | hit | miss |
| R4-javascript-12 | excalidraw | dev | hit | miss |

## Disagreements with R1c

Two questions disagree. In both, this run hits and R1c misses. Excalidraw agrees with R1c on every row.

| id | repo | set | this run | R1c |
|---|---|---|---|---|
| R6-javascript-01 | chartjs | heldout | hit | miss |
| R6-javascript-02 | chartjs | heldout | hit | miss |

## Spend

| repo | tokens (app ledger delta) |
|---|---|
| chartjs | 1,413,574 (ingest 587,442) |
| excalidraw | 1,972,278 (ingest 1,215,580) |
| total | 3,385,852 |

- The app ledger started at 0 and ended at 3,385,852, which is under the 3,500,000 cap (`$D/rescore2-run-1/app-ledger.json`).
- The lab ledger `voyage-ledger.jsonl` was 33,935,095 before (as expected) and 37,320,947 after, a delta of 3,385,852.
- Two lines were appended: `viva-rescore2-c0ddafa/chartjs` (1413574) and `viva-rescore2-c0ddafa/excalidraw` (1972278). The ledger went from 1723 to 1725 lines.
- The spend was 385,852 more than the brief's ~3M estimate, because more files means more pieces (chartjs 3170 vs 2251, excalidraw 7685 vs 6879).

## Files cut

| repo | files found | files indexed | with pieces | pieces | stored points |
|---|---|---|---|---|---|
| chartjs | 740 | 740 | 737 | 3170 | 3170 |
| excalidraw | 561 | 561 | 557 | 7685 | 7683 |

No files were cut. MAX_FILES was the app default of 2000 (`config.py:78`), never overridden. The run asserts it is 2000 before any work.

## Verification

Each command is listed with its exit code.

1. `mkdir $D/app-c0ddafa && git -C /home/anshu0312/worktrees/ci-voyage-viva archive c0ddafa | tar -x -C $D/app-c0ddafa` → exit 0. Then `rg -n MAX_FILES $D/app-c0ddafa/config.py` → `78:MAX_FILES: int = int(os.getenv("MAX_FILES", "2000"))`, exit 0.
2. `cp -n full_run.py rescore2_run.py && cp -n full_score.py rescore2_score.py` (in `$D`) → exit 0. These edits were then made with the Edit tool:
   - run script: app path set to `app-c0ddafa`, REPOS set to chartjs and excalidraw, CAP set to 3_500_000, the MAX_FILES assert changed from 500 to 2000, `app_commit`/log label changed to c0ddafa, and a QUESTIONS log line added per repo.
   - score script: REPOS set to chartjs and excalidraw.
   - The originals were not edited.
3. `V -I <scratchpad>/make_fake.py $D/../base/records-by-set.json $D/rescore2-fake-1` → `EXPECTED {'dev': 29, 'heldout': 10, 'github': 8, 'r10': 8, 'unseen': 26} rows 108`, exit 0.
4. `V $D/rescore2_score.py $D/rescore2-fake-1` → `RESULT dev 29/57 heldout 10/19 github 8/16 r10 8/16 unseen 26/51 missing=0 read_end_differs=0 NETWORK calls=0`, exit 0. This matches the expected counts exactly, including per repo.
5. Lab ledger sum before the paid call → `LEDGER_TOTAL 33935095 plus_cap 37435095 ok`, exit 0.
6. `V $D/rescore2_run.py $D/rescore2-run-1 > $D/rescore2-run-1.stdout 2>&1` → exit 0. `run.log` ends with `exit=0` and `NETWORK allowed=325 refused=0`.
   - Question counts logged at start, read from the file: chartjs dev=30 heldout=9 github=10 r10=8; excalidraw dev=27 heldout=10 github=6 r10=8.
   - Answered 108/108.
7. Lab ledger append (inline python, same line format as `voyage_v1.py:233-241`) → `LEDGER before 33935095 after 37320947 delta 3385852`, exit 0.
8. `V $D/rescore2_score.py $D/rescore2-run-1` → `RESULT dev 56/57 heldout 18/19 github 14/16 r10 15/16 unseen 47/51 missing=0 read_end_differs=0 NETWORK calls=0`, exit 0.
9. `python3 -I <scratchpad>/compare.py $D <scratchpad>/compare.json` → exit 0. It asserts that the question id sets match across this run, full-run-1 and R1c for each repo.

Network:
- The paid run allowed 325 connections, all to `ai.mongodb.com`, and refused 0.
- The scorer made 0 network calls in both the fake and real scoring.

Here `V` = `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python` and `<scratchpad>` = `/tmp/claude-1000/-home-anshu0312-worktrees-ci-voyage-viva/b6ee74fb-babe-4d89-9efd-9a382d057bae/scratchpad`.

## Not done

- No second paid run, as the brief requires. So run-to-run noise for c0ddafa is not measured.
- Three files were written outside the brief's write list:
  - `$D/rescore2-run-1.stdout`, the run's stdout. It is the same practice as `full-run-1.stdout` and contains no key.
  - `make_fake.py` and `compare.py`, both in the session scratchpad, not in `$D`.
  - FALLBACK:LOCATION brief write list→scratchpad + one stdout file because the fake builder and compare needed a script home outside `$D`.
- The causes of the remaining misses (chartjs dev 1, r10 1; excalidraw heldout 1, github 2) were not looked into.
- Why chartjs heldout beats R1c (R6-javascript-01, R6-javascript-02) was not looked into.

REPORT COMPLETE
