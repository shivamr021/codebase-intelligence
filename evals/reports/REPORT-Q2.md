# REPORT Q2: draft `question-repairs-r9.json`

Header: files-changed 1 (+ this report, `PROOF-Q2.md`) | tests-run 0 (brief: TESTS none) | dry-run 1 (exit 1, REFUSED 4) | findings: BRIEF-WRONG 2, open questions 4 (blocking 1)

**STATUS: BRIEF-WRONG stop.** P1 does not hold. The draft is written, but `questions.py --dry-run` refuses 4 re-point spans that PF section H names, because no unit in `units-<repo>.json` holds them. I did not work around it: every way round changes an architect-picked gold, a verdict, or a file I do not own.

## BRIEF-WRONG stops

1. `BRIEF-WRONG swap-rerun/fixplan/questions.py:96-99 observed=units-excalidraw.json and units-zod.json hold 0 units for any file over 50,000 bytes (largest unitized 49,432 B / 49,756 B), so REPOINT targets in packages/excalidraw/components/App.tsx (371,543 B; R6-tsx-02 6055-6060, R6-tsx-03 9958-9976) and packages/zod/src/v3/types.ts (160,911 B; R7-typescript-02 1354-1361) cannot get a re-derived unit.`
   - The brief and QAD19 (ADR line 40) require re-points to re-derive `unit`. The code cannot do that for these files; `queries-r8-bigfile.json` App.tsx golds also carry `unit: None`.
   - No workaround: A9 allows only v3 `types.ts`, and PF H fixes both App.tsx spans.
2. `BRIEF-WRONG packages/element/src/stickyNote.ts:406-423 (R5-tsx-07) observed=the span crosses two units, getBaseFontSize 406-413 and getBaseFontSizeUpdate 416-424; no single unit holds it.`
   - A one-unit span would change the architect-picked gold, so I did not make that change.

## Result

- Wrote 48 records to `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/questions/question-repairs-r9.json` (764 lines). By verdict: 15 REPOINT, 10 REPLACE, 22 REMOVE-VAGUE (21 vague plus 1 bogus) and 1 KEEP (`R4-python-04`). This matches PF H.
- 44 of the 48 records pass the checks; the 4 refused records are listed above.
- All 10 replacement spans passed `check_span`. Each has one library gold of 7 to 29 lines, with its reasoning in `first_read.why`.
- A9 was applied to every zod v3/v4 question:
  - `R7-typescript-02` goes to v3 `types.ts:1354-1361`; its v4 candidates are marked false.
  - `R7-typescript-04` and `R7-typescript-05` are removed as vague.
  - The 17 zod v4 KEEP rows stay KEEP, because each asks about v4-only behaviour. An `rg` of `src/v3` found 0 hits, and `v3/locales` holds only `en.ts`.
- Kept the run blind: I ran no search and no score, and opened no run file, `6d.json`, `baseline.json` or hit list.

## Per-file lines and PATTERN-REF

- The record shape follows `swap-rerun/fixplan/questions.py:162`, `:178-221` and the fixture shape at `test_questions.py:45-53,70-76` (`first_read = {"answers":{span:bool},"category"}` plus `why`).
- PATTERN-REF: none (brief). Named deviations:
  - `FALLBACK:APPROACH R4-python-04 KEEP carries a first_read → brief asks reasoning as first read; it is gated only when vague or with rivals (questions.py:184).`
  - `FALLBACK:APPROACH stems of R4-tsx-17 and R5-tsx-04 reworded though their rows do not say so → old stems name a test.`
  - `FALLBACK:APPROACH R4-typescript-14 REMOVE-BOGUS encoded as REMOVE-VAGUE with a "bogus" reason → questions.py:26,219-223 know no REMOVE-BOGUS.`
  - `.ts` golds keep the `tsx` slot. Re-points do the same, and `questions.py:214` copies `language` from the old record.
  - `R4-tsx-11` uses `actionDuplicateSelection.tsx:86-98` over its basis `App.duplicate.ts:71-87`.
- ADR gate: `manage_adr` outline returned 0 headings, and no mirror exists for the `p4-chunking-shared` project, so I restored nothing. I read the SOURCE-OF-TRUTH `codebase-intelligence.md:40` through its hash-matched excerpt.
- `FALLBACK:TOOL codebase-memory→Read/rg` for `swap-rerun/` and the corpus checkouts. The brief pre-declares this.

## Commands and exit codes

All commands and output are verbatim in `PROOF-Q2.md`, beside this report. Summary:
- Excerpt sha256 checks: all match, exit 0.
- Draft build script: exit 0, 48 records written.
- VERIFICATION 1 (`questions.py --dry-run --repairs …question-repairs-r9.json`): **exit 1**, `REFUSED 4 n=178 unread=69 ties=0`.
- `wc -l question-repairs-r9.json`: 764, exit 0.

## Predicates

- P1: FAIL. The dry-run exits 1 with no `DRY-RUN OK`, because of the two BRIEF-WRONG stops.
- P2: FAIL. VERIFICATION 1 was re-run at return time and exited 1.
- P3: HOLDS for this lane.
  - Changed by me: `question-repairs-r9.json` (764 lines, new) and the `.lane-done-check` marker the brief requires.
  - `swap-rerun/fixplan/index.py` changed after this lane started, but not by Q2; it is likely a parallel F-I lane's work.

## Open questions

1. How do re-points into files over 50,000 bytes get a `unit`? This covers `R6-tsx-02`, `R6-tsx-03` and `R7-typescript-02`.
   - default: F-Q1 lets `derive()` accept a big-file span with `unit: null`, as `queries-r8-bigfile.json` does.
   - blocking: yes
2. Should R5-tsx-07 narrow to `stickyNote.ts:416-424` (`getBaseFontSizeUpdate`)?
   - default: yes, if the architect agrees, because that one unit answers which field is updated.
   - blocking: no
3. With no REMOVE-BOGUS verdict, a blind `none` read on `R4-typescript-14` will tie at freeze.
   - default: F-Q1 adds `"REMOVE-BOGUS": "none"` to EXPECT.
   - blocking: no (only the freeze step is affected)
4. `R7-tsx-04` may have a rival in `comparisons.ts:3-14` (`hasBackground`, freedraw at `:11`).
   - default: leave it to the blind second read.
   - blocking: no

NEXT: owner or F-Q1 rules on open question 1 (big-file units); then re-run Q2's dry-run.
REPORT COMPLETE
