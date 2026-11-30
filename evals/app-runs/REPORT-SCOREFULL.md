# REPORT scorefull

One paid scoring run of the merged Voyage app (commit `2694b30`) on all 5 repos and all 205 questions. It ran once, finished with exit 0, and was not repeated.

## Result

| Pipeline | dev /100 | heldout /32 | github /33 | r10 /40 | unseen /105 |
|---|---|---|---|---|---|
| App `2694b30` (Voyage, this run) | 93 | 30 | 30 | 36 | 96 |
| App `5e48365` deployed (`base/app-5e48365-deployed/run-1/result.json`) | 15 | 6 | 8 | 7 | 21 |
| App `5e48365` no limit (`base/app-5e48365-nocap/run-1/result.json`) | 45 | 13 | 14 | 15 | 42 |
| Lab R1c run 1 (`base/saved/rescore.json` `R1c-run1` `rescored`) | 99 | 28 | 30 | 37 | 95 |

The three old rows were reread from those files during this run (Verification step 9), not copied from the brief.

- On unseen questions, the app now scores 96/105, which is level with lab R1c at 95/105.
- On dev it scores 93/100 against R1c's 99/100. Six of the seven lost dev points come from the 500-file limit on excalidraw (see Files cut).
- That makes it far above the old deployed app (21/105 unseen) and above the old app with no limit (42/105).

Per repo (this run, from `full-run-1/<repo>/result.json`):

| Repo | dev | heldout | github | r10 | unseen |
|---|---|---|---|---|---|
| requests | 12/12 | 4/4 | 5/5 | 7/8 | 16/17 |
| flask | 13/13 | 5/5 | 5/5 | 8/8 | 18/18 |
| chartjs | 29/30 | 9/9 | 10/10 | 7/8 | 26/27 |
| zod | 18/18 | 3/4 | 6/7 | 6/8 | 15/19 |
| excalidraw | 21/27 | 9/10 | 4/6 | 8/8 | 21/24 |

Scoring rule: `score_r10.score_row` (collapse_top K=5 + strict span_hit), after `retrieval.read_end_line`. read_end_line differed from end_line on 0 pieces. 0 questions were missing.

## Disagreements with R1c

There are 9 questions where this run and R1c run 1 disagree (R1c per-question `hit5` comes from the `path` result files in `rescore.json`).

| Id | Set | Repo | Side that hit |
|---|---|---|---|
| R4-javascript-02 | dev | excalidraw | R1c |
| R4-javascript-04 | dev | excalidraw | R1c |
| R4-javascript-06 | dev | excalidraw | R1c |
| R4-javascript-08 | dev | excalidraw | R1c |
| R4-javascript-10 | dev | excalidraw | R1c |
| R4-javascript-12 | dev | excalidraw | R1c |
| R6-javascript-01 | heldout | chartjs | this run |
| R6-javascript-02 | heldout | chartjs | this run |
| R10-typescript-09 | r10 | zod | R1c |

- All six excalidraw dev losses have their gold file outside the first 500 files the app walks, so the app never indexed those files (Verification step 10).
- So those six misses come from the deployed `MAX_FILES=500` limit, not from search quality.
- Only `R10-typescript-09` (zod) is a real ranking loss against R1c; this run won two chartjs heldout questions that R1c missed.

## Spend

| Repo | Tokens (app ledger delta) | Running total |
|---|---|---|
| requests | 526,963 | 526,963 |
| flask | 593,747 | 1,120,710 |
| chartjs | 1,149,270 | 2,269,980 |
| zod | 939,034 | 3,209,014 |
| excalidraw | 1,876,230 | 5,085,244 |

- Total: 5,085,244 tokens, below the 7,500,000 cap (`VOYAGE_TOKEN_CAP=7500000`, which was not reached) and below the 6.1M estimate.
- The app ledger (`repo_metadata.read_voyage_tokens`) started at 0, and the five per-repo deltas add up exactly to the end total.
- Lab ledger before: 28,849,851. Five lines were appended, one per repo, with build `viva-full-2694b30/<repo>`, kind `usage`, and one shared `ts`. After: 33,935,095.
- Headroom left under the 40,000,000 lab limit is 6,064,905 tokens.

## Files cut

The app's default limit applied: `MAX_FILES=500`, as deployed. "Found" is a free uncapped walk; "indexed" is the deployed walk.

| Repo | Files found | Files indexed (walked) | Files with pieces | Pieces | Stored points |
|---|---|---|---|---|---|
| requests | 25 | 25 | 25 | 470 | 470 |
| flask | 49 | 49 | 46 | 635 | 635 |
| chartjs | 740 | 500 | 497 | 2,251 | 2,251 |
| zod | 314 | 314 | 312 | 3,324 | 3,307 |
| excalidraw | 561 | 500 | 496 | 6,879 | 6,877 |

- The limit cut chartjs (240 files) and excalidraw (61 files).
- In chartjs, no question's gold file was cut. In excalidraw, 7 gold files were cut: the 6 dev rows above, plus `R6-tsx-03` (heldout), which both sides miss.
- zod stored 17 fewer points than pieces and excalidraw 2 fewer. That is probably duplicate point ids being merged, but it was not investigated (DEFER:SCOREFULL-STORED-GAP).

## Verification

Commands, in order (D = `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/viva/build/viva-check`, V = `/home/anshu0312/worktrees/.venvs/ci-voyage-search/bin/python`):

1. `cp -n $D/check_run.py $D/full_run.py && cp -n $D/check_score.py $D/full_score.py` → exit 0. Both copies were then rewritten for 5 repos; the originals were not edited. The network hook block in `full_run.py` is byte-identical to `check_run.py` (`diff` of the `NET = ... def main` span → `same-net`, exit 0).
2. Syntax check: `V -c "import ast; ast.parse(...)"` on both new scripts → `ok`, exit 0.
3. Fake ranked file covering all 205 questions (alternating rows hold the gold span or a wrong file), built by inline python into `$D/fake-full-1` → `EXPECTED {'dev': 50, 'heldout': 16, 'github': 17, 'r10': 20, 'unseen': 53} rows 205`, exit 0.
4. `V $D/full_score.py $D/fake-full-1` → `RESULT dev 50/100 heldout 16/32 github 17/33 r10 20/40 unseen 53/105 missing=0 read_end_differs=0 NETWORK calls=0`, exit 0. This matches the expected counts exactly.
5. Lab ledger sum before the paid call (inline python) → `ledger_total 28849851 plus_cap 36349851 ok`, exit 0.
6. Paid run: `V $D/full_run.py $D/full-run-1 > $D/full-run-1.stdout 2>&1` → exit 0. `full-run-1/run.log` ends with `exit=0` and `NETWORK allowed=548 refused=0`. 205/205 questions were answered.
7. Ledger append (inline python, `voyage_v1.py:233-241` format) → `LEDGER before 28849851 appended {'requests': 526963, 'flask': 593747, 'chartjs': 1149270, 'zod': 939034, 'excalidraw': 1876230} sum 5085244 after 33935095`, exit 0.
8. `V $D/full_score.py $D/full-run-1` → `RESULT dev 93/100 heldout 30/32 github 30/33 r10 36/40 unseen 96/105 missing=0 read_end_differs=0 NETWORK calls=0`, exit 0.
9. Compare (inline python over the saved files, no network): this `[93, 30, 30, 36, 96]`, deployed run-1 `[15, 6, 8, 7, 21]`, nocap run-1 `[45, 13, 14, 15, 42]`, R1c run1 `[99, 28, 30, 37, 95]`, `DISAGREE 9`, exit 0.
10. Gold-file-vs-walk check (inline python, app `walk_repo` only, network hook on, no paid call) → `chartjs ... gold outside walk 0`, `excalidraw ... gold outside walk 7`, exit 0.

Network counts for the paid run: 548 connects allowed, all to `ai.mongodb.com` (the host of `config.VOYAGE_BASE_URL`), and 0 refused. 548 = 138 embed batches of up to 100 pieces (5+7+23+34+69) + 205 query embeds + 205 reranks. The scorer made 0 network calls in both runs.

Pipeline: the same as `REPORT-SCORECHECK.md` `## Pipeline`, using the app's own ingest and search path, with one `QdrantClient(":memory:")` shared by `embedder`, `retriever` and `repo_metadata` (asserted to be the same object). Each repo has its own collection named after the repo.

Outputs: `$D/full-run-1/ranked.json`, `result.json`, `<set>/result.json` (4), `<repo>/result.json` (5), `run.log`, `app-ledger.json`.

The key was read into the process env only; it was not printed, logged or written.

## Not done

- No second paid run, as the brief requires. Run-to-run noise from Voyage is therefore not measured for this commit.
- Two files were written in `$D` outside `full-run-1/`: `fake-full-1/` (the offline scorer test, same as the check's `fake-1/`) and `full-run-1.stdout`. Both are free and contain no key.
- The gap between stored points and pieces in zod and excalidraw was not investigated (DEFER:SCOREFULL-STORED-GAP).
- Whether to raise `MAX_FILES` above 500 is an owner decision. Raising it would likely recover the 6 excalidraw dev misses, at an extra embed cost.

REPORT COMPLETE
