# P4 round 7: 40 real-world questions from GitHub issues

Output file: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/queries-r7-github.json`.
Written 2026-11-20. No search, retrieval, BM25, embedder or reranker was run. No run folder, `output-r*.md`, other `P4-r*-*.md` report or `ATTACK-*.md` file was read.

## What this is

- Each of the 40 questions rewrites one real GitHub issue, using the words the asker wrote, including their error text.
- Every gold span was read at the pinned commit in `shared/data/<repo>`. The clones stayed on their pins.
- Unit fields come from the stored `shared/data/units-<repo>.json`. `shared/units.py` built those files at app commit `5667733587d5`, the same `units_app_commit` that `queries-r6-heldout.json` records. Limit is 512.
- `position` uses `retrieval.span_position` with the pinned tokenizer, the same counter as `units.py:59-64`. The unit is the smallest app unit that holds the gold span.
- `shared_identifiers` uses `bm25.shared_identifiers` (`bm25.py:27-32`) on the gold span lines. It is reported only and never used as a filter.
- Builder: `reports/github-questions-scratch/build_questions.py`. Hand-written rows: `reports/github-questions-scratch/r7_rows.py`. Raw issue JSON: `reports/github-questions-scratch/issues/`.

## How issues were found

- Title searches per repo, with pull requests filtered out: `gh search issues --repo <repo> "<word> in:title"` for `why`, `where`, `how`, `error`, `option`.
- Searches for caller-type issues: `"called twice"`, `"not called"`, `"triggered"`, `"fired"` in titles (Chart.js, zod, excalidraw).
- zod: title or body searches for `"Encountered Promise during synchronous parse"`, `_errors`, `multipleOf`, `email`, `flatten`, `error.message`, `prettifyError`, `floating point`.
- flask: title searches for `"called twice"`, `"not called"`, `"teardown"`, `"triggered"`, `"get_send_file_max_age"`, `"url_for"`, `"session cookie"`.
- excalidraw: exact UI error strings from `packages/excalidraw/locales/en.json`, for example `"Couldn't decrypt data"` and `"Unsupported file type"`.
- Each candidate was read with `gh issue view <n> -R <repo> --json number,title,body,comments,url,state`.
- GitHub Discussions were not searched, because issues gave enough candidates.

## The 40 questions

| id | kind | issue | question (short) |
|---|---|---|---|
| R7-python-01 | behaviour | https://github.com/psf/requests/issues/3759 | Why does cookies.py replace an escaped quote with nothing? |
| R7-python-02 | behaviour | https://github.com/psf/requests/issues/6528 | Why is the encoding hard-coded to ISO-8859-1? |
| R7-python-03 | error | https://github.com/psf/requests/issues/6319 | Where is the `405 Client Error:  for url` message built? |
| R7-python-04 | where | https://github.com/psf/requests/issues/2773 | Where does requests decide to read `.netrc`? |
| R7-python-05 | behaviour | https://github.com/psf/requests/issues/5176 | Why does HTTPDigestAuth log a 401 and a 200 for one request? |
| R7-python-06 | where | https://github.com/pallets/flask/issues/1508 | Where is SESSION_REFRESH_EACH_REQUEST used? |
| R7-python-07 | error | https://github.com/pallets/flask/issues/4668 | Where is "The name ... is already registered for this blueprint" raised? |
| R7-python-08 | props-or-options | https://github.com/pallets/flask/issues/1488 | Can add_url_rule take provide_automatic_options, and what is the default? |
| R7-python-09 | behaviour | https://github.com/pallets/flask/issues/5912 | Why does Config.from_file(silent=True) still raise on ENOTDIR? |
| R7-python-10 | callers | https://github.com/pallets/flask/issues/1691 | Who calls get_send_file_max_age when a blueprint serves a static file? |
| R7-javascript-01 | error | https://github.com/chartjs/Chart.js/issues/11049 | Where is `"arc" is not a registered element` thrown? |
| R7-javascript-02 | error | https://github.com/chartjs/Chart.js/issues/6402 | Why "Failed to create chart: can't acquire context from the given item"? |
| R7-javascript-03 | behaviour | https://github.com/chartjs/Chart.js/issues/12191 | Why does `.splice(0)` on data throw RangeError: Invalid array length? |
| R7-javascript-04 | where | https://github.com/chartjs/Chart.js/issues/9257 | Why is "touchend" gone, and where is the default events list? |
| R7-javascript-05 | where | https://github.com/chartjs/Chart.js/issues/422 | Where are gridlines drawn? |
| R7-javascript-06 | behaviour | https://github.com/chartjs/Chart.js/issues/2437 | Why does a custom legend onClick cancel the default action? |
| R7-javascript-07 | behaviour | https://github.com/chartjs/Chart.js/issues/11459 | Why does the tooltip titleSpacing option have no effect? |
| R7-javascript-08 | where | https://github.com/chartjs/Chart.js/issues/10700 | Where is the warning for `fill: true` without the filler plugin? |
| R7-javascript-09 | behaviour | https://github.com/chartjs/Chart.js/issues/7542 | Why are the scale ids `_index_`/`_value_` and not x/y? |
| R7-javascript-10 | callers | https://github.com/chartjs/Chart.js/issues/10384 | What triggers the legend onLeave callback? |
| R7-typescript-01 | behaviour | https://github.com/colinhacks/zod/issues/6682 | Why does prettifyError drop an empty-string key from the path? |
| R7-typescript-02 | behaviour | https://github.com/colinhacks/zod/issues/3486 | Why does multipleOf go wrong from 7 decimal places? |
| R7-typescript-03 | error | https://github.com/colinhacks/zod/issues/4980 | Where does "Encountered Promise during synchronous parse" come from? |
| R7-typescript-04 | behaviour | https://github.com/colinhacks/zod/issues/2342 | Why does ZodError.message look like an array of objects? |
| R7-typescript-05 | behaviour | https://github.com/colinhacks/zod/issues/1861 | Why are flatten() error messages always arrays? |
| R7-typescript-06 | error | https://github.com/colinhacks/zod/issues/5186 | Where is "expected number, received number" built for Infinity? |
| R7-typescript-07 | where | https://github.com/colinhacks/zod/issues/6176 | Where is the `.length()` error wording (">=4" vs "exactly 4") decided? |
| R7-typescript-08 | where | https://github.com/colinhacks/zod/issues/5789 | Where is the `new Function("")` probe, and does jitless skip it? |
| R7-typescript-09 | props-or-options | https://github.com/colinhacks/zod/issues/5197 | What options decide when a refinement runs (a `when`)? |
| R7-typescript-10 | props-or-options | https://github.com/colinhacks/zod/issues/4826 | What options does toJSONSchema take, and is there an exclude? |
| R7-tsx-01 | behaviour | https://github.com/excalidraw/excalidraw/issues/9963 | Why is Cascadia a hidden font? |
| R7-tsx-02 | error | https://github.com/excalidraw/excalidraw/issues/10713 | Where is "canvas too big" thrown when saving as png? |
| R7-tsx-03 | where | https://github.com/excalidraw/excalidraw/issues/7425 | Where is the default library button rendered? |
| R7-tsx-04 | where | https://github.com/excalidraw/excalidraw/issues/6199 | Where is it decided whether the Background option shows? |
| R7-tsx-05 | behaviour | https://github.com/excalidraw/excalidraw/issues/9050 | Why does Export Image show "Only selected" only sometimes? |
| R7-tsx-06 | callers | https://github.com/excalidraw/excalidraw/issues/5548 | What triggers tab-sync? |
| R7-tsx-07 | error | https://github.com/excalidraw/excalidraw/issues/6221 | Where does "Couldn't save to the backend database ... too big" come from? |
| R7-tsx-08 | props-or-options | https://github.com/excalidraw/excalidraw/issues/8988 | How do I turn on Text to Mermaid in the package, and what does it need? |
| R7-tsx-09 | props-or-options | https://github.com/excalidraw/excalidraw/issues/7683 | What options are there to hide or replace the default toolbars? |
| R7-tsx-10 | where | https://github.com/excalidraw/excalidraw/issues/10047 | How do I turn on the command palette with the package? |

## Skipped issues (one reason each)

Biggest finding: the app's walker skips every file over 50,000 bytes (`core/ingestion/walker.py:207` in the app repo). Those files have no units, so a gold span in them cannot be scored. They include `flask/app.py`, `zod/v4/core/schemas.ts`, `zod/v4/classic/schemas.ts`, `excalidraw/components/App.tsx` and `excalidraw/actions/actionProperties.tsx`.

- flask #5380 (after_request returns None): the answer (`process_response`) is in `src/flask/app.py`, which the walker skips.
- flask #3535 (silent chdir to the `.env` folder): an `rg chdir` over `cli.py` found nothing, so the behaviour is likely gone at the pin.
- flask #6044 (teardown errors lost on Python < 3.11): closed as a duplicate.
- zod #6545, #5670, #5957, #3876: the answers are in `v4/core/schemas.ts`, which the walker skips.
- zod #3187 (zero is not positive), #6074 (expected Buffer2): the answers are in `v4/classic/schemas.ts`, which the walker skips.
- zod #5771 (refine runs after min/max fails): same gold as #5197.
- zod #1403 (stop on first error): the real switch (`abortEarly`) is in the skipped `schemas.ts`, so there is no single best indexed span.
- zod #5221 (optional/default order): the answer needs 2+ spans in the skipped `schemas.ts`.
- requests #5185 (bad timeout value): requests already had 5, though `adapters.py:681-689` would have been a fine gold.
- requests #6408 (`400 Client Error`): same gold as #6319.
- Chart.js #10272 (category is not a registered scale): same gold as #11049.
- Chart.js #12235, #11893, #11741, #4210: Chart.js already had 10.
- excalidraw #8742, #3014, #9091, #8647, #7267, #7214: the answers are in `components/App.tsx`, which the walker skips.
- excalidraw #9118 (stroke width options): the answer is in `actions/actionProperties.tsx`, which the walker skips.
- excalidraw #6959 (Draw on P, Diamond on D): the answer is the top-level `TOOLS` constant in `components/Tools.tsx`, and no unit covers it.
- excalidraw #10161 (background on open lines): same span as #6199.
- excalidraw #5377, #10182, #9497, #10649: the answers are in `.ts` files, not `.tsx`.
- excalidraw #8669 (Couldn't decrypt data): the asker was on a third-party site whose message Excalidraw lacks.
- excalidraw #12679 (unload policy error): the SDK listener is in the skipped `App.tsx`.
- excalidraw #11846 (two files in two tabs): same tab-sync span as #5548.

## Counts

- Languages: python 10 (requests 5, flask 5), javascript 10, typescript 10, tsx 10.
- Kinds: behaviour 14, where 10, error 8, props-or-options 5, callers 3. Every kind meets the minimum of 3.
- Positions: inside 34, past 5, crossing 1.
- `shared_identifiers`: 0 in 26 questions, 1 in 12, 2 or more in 2.

## Check

Command, run from `reports/github-questions-scratch/`:

```
python3 -I check_questions.py
```

Output of the final run (`check-run.txt`):

```
languages {'python': 10, 'javascript': 10, 'typescript': 10, 'tsx': 10}
kinds {'behaviour': 14, 'error': 8, 'where': 10, 'props-or-options': 5, 'callers': 3}
PASS
exit=0
```

The first run failed check 3 on 3 spans that touched a blank line (R7-python-02, R7-python-03, R7-javascript-10). Those spans were tightened and the check was run again.

## Open doubts

- The 50,000-byte walker limit shaped this set. Users ask most about the biggest files (`App.tsx`, `schemas.ts`, `flask/app.py`), and the app cannot index them. This set does not measure that gap.
- R7-tsx-06 and R7-tsx-10 answer with `excalidraw-app` code. That shows how excalidraw.com does it, not what the package does by itself.
- R7-typescript-04 is about the zod v3 `ZodError`, which still ships at the pin. A v4 user would get a different answer.
- R7-python-06: the asker wanted the key in `default_config`. The gold is where the key is used (`sessions.py`). The `default_config` line in the skipped `app.py` is listed as a rival.
- R7-javascript-02's gold is a `console.error`, not a throw. The question still quotes the asker's error text.
- Check 4 accepts a quote from the body or from any comment, as the brief allows.

REPORT COMPLETE
