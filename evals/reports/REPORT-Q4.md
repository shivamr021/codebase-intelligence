# REPORT-Q4: r9 freeze

Header: files-changed 5 (+ this report) / tests-run 0 (brief: none; `--verify` is the check) / findings-by-severity: 0 findings

## Result
- Freeze wrote the three `queries-r9-*.json`, `questions-removed-r9.json` and `MANIFEST-r9.json`.
- Freeze output: `FROZEN n=175 unread=0 ties=0 widened=R4-javascript-04,R4-tsx-14`.
- Real counts (common + new; "new" = ids ending `-r9`): dev 100 + 8 = 108; heldout 32 + 2 = 34; github 33 + 0 = 33.
- Planned: dev 100 + 8, heldout 34 + 2, github 34 + 0. dev matches; heldout common is 2 lower and github common is 1 lower, because reads changed verdicts.
- Removed ids: 35 in `questions-removed-r9.json`.
- `MANIFEST-r9.json` holds `index_sha256` and `units` sha256 for chartjs, excalidraw, flask, requests, zod.
- Old pinned files `shared/queries-r5.json`, `queries-r6-heldout.json`, `queries-r7-github.json`: sha256 unchanged (`sha256sum -c` OK).
- No hit results printed.

## Files and PATTERN-REF
- Written only by `fixplan/questions.py:255-268` (`freeze`, `write_json` mode "x", never overwrites). PATTERN-REF none; no deviation.
- Source of truth followed: ADR mirror `codebase-intelligence.md:40-41` (QAD19/QAD20); units from `index-n` only.

## Commands and exit codes
- `questions.py --freeze --repairs .../question-repairs-r9.json --reads .../r9-reads --out .../questions --units-dir .../fixplan/index-n` → exit 0.
- `questions.py --verify --manifest .../MANIFEST-r9.json --units-dir .../fixplan/index-n` → exit 0, `MANIFEST OK` (run after the freeze, at return time).
- `sha256sum -c` on the three old files → exit 0.

## wc -l (stands in for git diff --stat)
- 1661 queries-r9-dev.json
- 557 queries-r9-heldout.json
- 717 queries-r9-github.json
- 144 questions-removed-r9.json
- 26 MANIFEST-r9.json

## Predicates
- P1 holds (verify exit 0, `MANIFEST OK`). P2 holds. P3 holds: only the five owned files were created; no existing lab file changed.

## Open questions
- Heldout 34 and github 33 are below plan. Default: accept as frozen (frozen files are never overwritten). blocking: no.

NEXT: run the re-scorer (F-R) against the frozen r9 files.
REPORT COMPLETE
