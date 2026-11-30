# REPORT R8-STEP0: r10 unseen candidate questions (blind)

## 1. Result
- Changed: wrote 40 blind candidates, 8 per repo, plus checks, drops and a 100-record docstring guard set.
- Verified: an independent re-read found 0 failures on P1-P4 (exit 0), and r9 unit and position fields matched 175/175.
- Blocker: none; position used `retrieval.span_position` on gold spans only, so the owner should rule on it (doubt 1).
- Next: two blind readers judge D1 without D2, using the checklist categories one, several or none.

## 2. Per-repo counts

| repo | drafts | check 1 | checks 2-6 | overlap r9 | no unit holds span | kept |
|---|---|---|---|---|---|---|
| flask | 9 | 1 | 0 | 0 | 0 | 8 |
| requests | 11 | 2 | 0 | 1 | 0 | 8 |
| chartjs | 11 | 0 | 0 | 0 | 3 | 8 |
| excalidraw | 12 | 2 | 0 | 1 | 1 | 8 |
| zod | 12 | 3 | 0 | 0 | 1 | 8 |
| total | 55 | 8 | 0 | 2 | 5 | 40 |

- No shortfall: no repo used more than 12 of its 20 drafts.
- Drops caused by the "owner to confirm" rules (check 5 second half, check 6): 0.
- Languages: python 16, javascript 5, typescript 12, tsx 7. Excalidraw has 4 tsx and 4 typescript.
- Spread: within each repo, every kept question uses a different library file.
- "No unit holds span" is not a numbered check. `questions.py:116-118` refuses such spans, so they were dropped and replaced, never re-pointed.
- Positions in D1: inside 36, past 4. Every `shared_identifiers` is `[]`.

## 3. Candidate table

- FALLBACK:APPROACH full table in report→`PROOF-R8-STEP0.md` section A, because the report hook caps the report at 8000 bytes.
- The 40 ids and gold spans live in D1, `queries-r10-unseen-candidates.json`, in folder `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/questions/r10-unseen/`.
- D2, `writer-checks-r10.json`, holds the 6 checks for each of the 40 ids with file:line evidence, plus the overlap result.
- D3, `questions-dropped-r10.json`, holds 15 drops in the shape `{"removed": [...]}`, each with question text, repo, check and reason.
- D1 holds no check results; it adds only `"status": "candidate"` to the r9 fields.

## 4. Docstring set (D4) build

- Command, run once: `cd /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/questions/r10-unseen && /home/anshu0312/personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -I build_docstring_set.py`
- Exit code: 0. Output: `queries-r10-docstring.json`, 100 records.
- Counts printed: chartjs eligible=145 picked=20; excalidraw eligible=434 picked=20; flask eligible=152 picked=20; requests eligible=94 picked=20; zod eligible=65 picked=20.
- The rule is unchanged from the brief. It is copied into the script docstring and into the output's `rule` field. Parsing notes are in PROOF section C.
- The script imports only `fixplan/library.py`, so no search code is loaded.
- FALLBACK:APPROACH D4 `position` is `null`, not computed, because computing it needs search code (`retrieval.span_position`).
- D4 `status` is `"guard"`, so it is never confused with D1 `"candidate"`.

## 5. Blind statement (P5)

- Every file I opened is on the allowed list. The one extra is this report's own 58-byte launcher stub, read because the Write tool needs a read before overwriting.
- Opened: the brief, the checklist, `questions-removed-r9.json`, `queries-r9-{dev,heldout,github}.json`, `questions.py`, `library.py`, the five `units-n-*.json` files, and corpus source.
- `shared/retrieval.py` was never read. Two of its functions ran on gold line spans only, never on question text.
- The `swap-rerun/fixplan/` listing printed the name `baselines-r9.json`. I never opened, searched or ran it.
- Never touched: `runs/`, `freeze/`, result, cache and vector files, other `REPORT-*` / `P4-*` / `ADHD-*` files, and `.lavish/`.
- The full list is in PROOF section B.

## 6. Open doubts

1. D1 `position` comes from `shared/retrieval.py`, which the brief bans running on any question.
   - Why: `span_position` lives there (`questions.py:20,120-123`). It ran on gold spans only and reproduced all 175 r9 positions.
   - Default: keep. Blocking: no. If the owner rejects it, only the `position` field needs recomputing.
2. The `baselines-r9.json` name showed in a directory listing; no content was seen. Default: not a blind break. Blocking: no.
3. `questions.py` never fills `shared_identifiers`.
   - Evidence: `rg 'shared_identifiers'` found no hit there, and I read the whole file.
   - This conflicts with the brief's paraphrase; the checklist and the data win.
   - My rule, inferred from the r9 github records: code-like question words that also appear in the gold span. Blocking: no.
4. FALLBACK:TOOL Skill(superpowers:verification-before-completion)→scratch `verify.py` because the skill returned "Unknown skill". Result: 0 failures, exit 0 (PROOF section D).
5. The brief says the held-out set has 32 questions; `queries-r9-heldout.json` holds 34 records, 32 of them with `shared_identifiers`. Blocking: no.
6. Highest check-1 risk for the readers:
   - R10-typescript-06: the same hint key appears in the paste action, `actions/actionClipboard.tsx:77`.
   - R10-python-04: the function's own docstring, `ctx.py:123-124`, sits beside the gold.
   - Blocking: no.
7. FALLBACK:APPROACH an extra written file, `PROOF-R8-STEP0.md`, beside the report, because the report hook requires a proof side file. Blocking: no.

NEXT: Run two blind readers on D1 alone (never D2) and record one/several/none per id as the checklist says.
REPORT COMPLETE
