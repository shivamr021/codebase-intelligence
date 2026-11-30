# REPORT ARCH-ONEINDEX: one index everywhere for P4

STATUS: DONE (design only). Design: `DESIGN-ONEINDEX.md`, beside this report. Verbatim proof is in its "Proof" section.

## Result

- **(a)** A question's unit is the shortest entry of index.py's unit pass (`index.py:70-71`) that holds the span; final pieces are not used. Of 26 draft spans, pieces hold 24, the unit pass 25 and the old lists 22 [C4].
- **(b)** Readers get pieces in three ways:
  - `questions.py` reads write-once `units-n-<repo>.json` files that index.py writes, stamped with sha256 values and the repo HEAD; a stale stamp is refused.
  - `run.py` calls `build_row_n` directly, and its guard checks the same stamp.
  - `rescore.py` needs no pieces.
- **(c)** Nothing in `shared/`, `index/` or `code-models/` changes, so r3-r8 stay reproducible [C6]. P4 names only units-n files, and a garbage `units-<repo>.json` in tests proves it is never opened.
- **(d)** 6 owner-approved rows change: 5 in `test_questions.py` and 1 in `test_run.py`. 9 new checks are listed; none were written.
- **(e)** Order: S0 checks → owner approval → S1 `index.py` → S2 `questions.py` → S2b narrow R5-tsx-07 → Q2 dry run → Q3 … CK-RUN.
- **(f)** 7 briefs need edits: Q3, Q4, F-R, F-RUN1, F-RUN2, VER and CK-RUN. No CK-Q brief exists [C8].
- **P2.** The `units-` search found 21 files [C2]; only `questions.py` and `test_questions.py` are P4-used.
- **Hidden readers.** `swaplab.py:91,130` read the old lists through `load_repo_units` [C3]. P4 does not use them, and F-RUN2 is banned from them.

**Ruling conflict (anchors named; the ruling wins, since following it is possible).** The ruling says old lists are never a P4 source (`LANE-ARCH-ONEINDEX.md:16`). The old rule says KEEP copies byte for byte (`questions.py:4,180-186`; `test_questions.py:135-139`). Under the design, KEEP re-derives its 5 unit fields. That changes the unit span of 56 of 153 kept questions and the position of 26; all 153 have a holder [C5].

## Commands and exit codes

All are read-only. Scripts ran with `PYTHONDONTWRITEBYTECODE=1`.

- [C1] The brief's `printf … > .lane-done-check…` marker → exit 0.
- [C2] `rg -n "units-" /home/anshu0312/personal/ai-feature-lab/p4-chunking --glob '!.venv*'` → exit 0, 179 lines. `rg -l "units-" . --glob '!.venv*' | wc -l` → `21`, exit 0. Run-folder files were counted by name only, never opened.
- [C3] Two searches, both exit 0:
  - `rg -n "load_repo_units|apply_names|baseline_chunks|load_corpus|load_units|…" swap-rerun shared/retrieval.py shared/scorer.py --glob '!**/runs/**'`
  - `rg -n "against_old|swaplab\.baseline|swaplab\.steps|window_doc|load_repo_units" --glob '*.py' --glob '!**/test_*' .`, run in `swap-rerun`
- [C4] `.venv-app/bin/python scratch/unitcheck.py` → exit 0: `SUMMARY new_none=1 old_none=4 pieces_none=2 same_position=22 same_unit=21 spans=26`. The draft verdict counts (`python -I -c …Counter`, exit 0) are `REMOVE-VAGUE 22, REPOINT 15, REPLACE 10, KEEP 1`.
- [C5] `.venv-app/bin/python scratch/keepcheck.py` → exit 0. Its parse step → exit 0: `keep 153 unit_span_differs 56 position_differs 26 new_none 0 diff_ids 56`.
- [C6] `sha256sum` of 16 old-round and P4 files → exit 0. The hashes are in DESIGN "Proof".
- [C7] Three commands, all exit 0:
  - `wc -l` on 7 fixplan files: index 92, questions 291, test_questions 194, test_run 176, test_index 200, test_integration 200, test_freeze_r9 172.
  - `stat` on App.tsx and v3 `types.ts`: 371543 and 160911 bytes.
  - `rg -n "50_000" semble/score.py`: `24:MAX_BYTES = 50_000`.
- [C8] Which briefs and P4 scripts exist:
  - `ls split-p4 | rg -c "LANE-(VER|CK-Q)\.md"` → exit 0, `1`; the match is `LANE-VER.md`.
  - `test -e fixplan/rescore.py` → exit 1 and `test -e fixplan/run.py` → exit 1, so neither exists yet.
- [C9] Graph `trace_path` inbound calls (MCP tools, so no exit code):
  - `load_repo_units`: 10 callers, all r4-r6.
  - `load_corpus`: `main_r3` only.
  - `baseline_chunks`: `write_baseline` and `main`.
- [C10] `find <lab> <prototypes> -newer scratch/marker -type f -not -path '*/.venv*'` → exit 0; it printed only `reports/DESIGN-ONEINDEX.md`.
- [C11] `rg -n -i "position|unit_tokens|\bunit\b"` over DEC, PF-I and the Q3, Q4, F-R, F-RUN2 and CK-RUN briefs → exit 1, no match.

`FALLBACK:TOOL codebase-memory→Read/rg` for `swap-rerun/` and the corpus checkouts, as the brief pre-declares (`:13`).
`FALLBACK:APPROACH proof in REPORT→proof in DESIGN "Proof" section because lane_report_cap_guard caps this report at 8000 bytes and DESIGN is the only other owned file.`

## Open questions

1. **Should KEEP re-derive its 5 unit fields?** Default: yes. The ruling wins, and no P4 score reads those fields (`retrieval.py:136-139`; [C11]). blocking: no (the owner sees it at S0 approval).
2. **Should the stamp cover only `index.py`, or its 5 imports too?** Default: the imports too, because they change the units (`index.py:14,24-25`). blocking: no.
3. **Do F-R's baselines, re-scored from M1 run-1's saved lists, break "one index"?** Default: no. They read no unit list and are the before-number (`LANE-F-R.md:29`). blocking: no.
4. **Should r9 `unit` names be the app's or round 6's?** Default: the app's, as index.py emits them. Round-6 names come from the old-list path (`names.py:164`). blocking: no.
5. **Who edits `question-repairs-r9.json:441` now that Q2 is closed?** Default: the tiny data slice S2b. blocking: no.
6. **`questions.py` is already 291 lines (`REPORT-F-Q1.md:64`).** Default: the units-n reader lives in `index.py` (`load_units_n`), so S2 only adds calls. blocking: no.

## Predicates

- P1 holds: DESIGN sections A-F cover (a)-(f) with file:line.
- P2 holds: all 21 files are in the DESIGN P2 table, each with a reason.
- P3 holds: each DESIGN number traces to [C2]-[C8] or [C11], or to a constant at a cited line.
- P4 holds: [C10] shows only DESIGN changed. This report and the [C1] marker are the only other writes, and scratch scripts stayed in the scratchpad.

NEXT: Owner reviews `DESIGN-ONEINDEX.md`, open question 1 first, then gives a go for the S0 check-writing lane.
REPORT COMPLETE
