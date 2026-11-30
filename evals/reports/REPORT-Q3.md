# REPORT-Q3: blind second and third reads for criterion B2

Header: files-changed = 85 new records in `swap-rerun/questions/r9-reads/`, plus this report and `PROOF-Q3.md`. tests-run = 0 (the brief names none; the `--dry-run --reads` check was run). findings = 0 blocker, 0 BRIEF-WRONG, 1 open question.

## Result

- All 69 questions gated by `questions.py` got one blind second read each (69 records, 9 reader agents).
- The script found 16 disagreements; a fresh agent re-read each with the same packet (16 records, 5 agents).
- The third read settled 3 of them: R7-python-06, R7-python-09 and R7-javascript-07.
- The other 13 are still tied and are listed below for the owner (CK-Q).
- P1 holds: the check printed `DRY-RUN OK n=178 unread=0 ties=13` and exited 0.

## D1: `swap-rerun/questions/r9-reads/`

- Record names are `<id>.<reader>.json`; second readers are `r2-<repo>-<a..d>` and third readers are `r3-<repo>`. None is `owner`.
- Record keys follow `questions.py:33`, and every record passes `blind_fault` (`questions.py:126-141`); the dry-run gave 0 refusals.
- The set of questions came from the script's own `unread` list (`questions.py:187-193`, gates at `:204`, `:212`, `:231`, `:234`, `:241`).
- Each packet (DEC q5, `DEC-p4-open-defaults.md:28-31`) holds the stem, repo, pin and library candidates, shuffled with seed `q3:<id>`.
- The stem is the reworded one where a REPOINT has one, and `n.question` for `-r9` questions.
- Pins come from `queries-r7-github.json`. All 5 checkouts matched their pin at `HEAD` and had no local changes.
- Packets never held the verdict, `sure?`, first-read why/category, hit, rank, score, `measured`, `6d` or a run path.
- Each prompt carried the two style lines, the tooling line, the exact `LANE:IN-PROCESS` line, the `STOP WHEN` line, the bans, and an `opened` list.
- `settle` (`questions.py:157-168`) compared the reads; I judged no question.

### Ties for CK-Q (13). Script output: the `agrees()` clause each read failed.

| id | verdict | r2 | r3 |
|---|---|---|---|
| R4-python-12 | REMOVE-VAGUE | cat one≠several; `adapters.py:661-663` false (first: true) | same |
| R4-javascript-04 | REPOINT | `woff2-vite-plugins.js:77-92` false (first: true) | same |
| R4-typescript-14 | REMOVE-VAGUE | cat one≠several; `focus.ts:430-434` true (first: false) | cat none≠several |
| R4-tsx-14 | REPOINT | `blog-toc.tsx:76-78` false (first: true) | same |
| R4-tsx-17 | REPOINT | cat several≠one (extra `shortcuts.ts:115`) | same |
| R4-tsx-19 | REMOVE-VAGUE | cat one≠several; `ExcalidrawPlusIframeExport.tsx:147-150` false | same |
| R5-python-02 | KEEP | cat several≠one | same |
| R6-tsx-02 | REPOINT | cat several≠one (extra `App.selectionTool.ts:258-274`, `:771-776`) | cat several≠one |
| R6-tsx-05 | REPOINT | cat several≠one (extra `App.viewport.ts:51-57`) | same |
| R7-python-04 | KEEP | cat several≠one | same |
| R7-typescript-03 | KEEP | cat several≠one | same |
| R7-tsx-04 | REPOINT | cat several≠one; `Actions.tsx:172-176` true (first: false) | cat several≠one |
| R7-tsx-09 | REMOVE-VAGUE | `index.tsx:127-136` false (first: true) | same |

## Per-file `file:line` and PATTERN-REF

- PATTERN-REF: none (brief line 24). The records match `questions.py:33` and `:126-141` with 0 deviations.
- Batches: one repo each, at most 10 questions. flask 4, requests 7, chartjs 7, excalidraw 4×10, zod 6+5.
- Third-read batches: requests 3, excalidraw 8, zod 2, flask 2, chartjs 1.
- `wc -l` for every owned file is in `PROOF-Q3.md`; the records total 1922 lines.

## Deviations (named, with reasons)

- `FALLBACK:APPROACH reader-writes→coordinator-writes because Explore agents are read-only.`
  - Readers returned their records as JSON, and `save.py` saved them byte for byte.
  - `save.py` only checks that the answer keys equal the candidates and that the category is valid.
- `FALLBACK:APPROACH single-report→REPORT+PROOF-Q3.md because lane_report_cap_guard caps this file at 8000 bytes.`
- The candidates go beyond the DEC q5 minimum: they add the old alternates, the label spans and the first-read span keys.
  - These are unlabelled library spans, so no verdict leaks.
  - They are needed so `questions.py:162` has answers to compare.
- I gave readers more bans than the brief lists; the details are in PROOF-Q3. No `opened` list touches a banned path.

## Commands with exit codes

The full verbatim list is in `PROOF-Q3.md`. The key run:

```
cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/questions.py --dry-run --repairs personal/ai-feature-lab/p4-chunking/swap-rerun/questions/question-repairs-r9.json --reads personal/ai-feature-lab/p4-chunking/swap-rerun/questions/r9-reads --units-dir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index-n
DRY-RUN OK n=178 unread=0 ties=13
exit=0
changed-file scan (mtime after this lane's .lane-done-check marker)   → changed-other 0 []
```

## Predicates

- P1: holds; the check printed `unread=0` and exited 0.
- P2: holds; VERIFICATION 1 was re-run at return time (exit 0), and VERIFICATION 2 is in PROOF-Q3.
- P3: holds; only `r9-reads/`, this report and PROOF-Q3 changed. The scan found 0 other lab files.

## Open questions

1. The 13 ties need an owner ruling at CK-Q, because `--freeze` refuses ties (`questions.py:305-306`).
   - default: the owner writes one `<id>.owner.json` per tie. An owner record decides alone (`questions.py:164-166`).
   - Mechanism note: in R4-javascript-04, R4-tsx-14 and R7-tsx-09, both blind reads match the verdict's category and gold.
   - They fail only because `questions.py:162` requires them to accept a narrower span that the first read accepted.
   - blocking: yes for the freeze; no for Q3.

NEXT: The owner rules on the 13 CK-Q ties by writing owner records into r9-reads, then the freeze lane runs.
REPORT COMPLETE
