# REPORT-RT-FIX: round-1 blockers in the six red-test briefs

## Header

- Files changed: 10. These are `tools/briefs.py`, `tools/gen.py`, `split-plan.json`, `LANE-RT-{Q,T,I,C,R,X}.md` and `LANE-F-I2.md`. One generator output outside FILES OWNED also changed (Findings).
- Blockers: 26 total; FIXED 22, MAP-CHANGE 4, DISPUTED 0.
- Proposed rows: 4 (57-60). Open questions: 3, none blocking.
- The RT brief text lives only in `briefs.py` (`RT_EXTRA`, `rt_brief`), so most edits are there. `gen.py` builds only the plan, so its one edit adds DEC q9 to RT-T's open questions (`gen.py:78`).
- Evidence for every check: `PROOF-RT-FIX.md` beside this report.

## Result

- Changed: 22 blockers are fixed in the generator, and the six RT briefs are regenerated with `-r2.md` REVIEW paths.
- Verified: split_check prints `PASS` with exit 0, and the 20 briefs show 0 preflight `FAIL` lines.
- Blocker: `gen.py:196` also rewrote `split-p4/.pieces-meta.json`, which is not an owned file.
- Next: the owner signs or rejects PROPOSED-ROW 57-60, then round 2 reviews run.

## 1. BLOCK lines (cited lines read first; evidence in PROOF-RT-FIX.md section A)

1. `REVIEW-RT-Q-r1.md:48`: FIXED at `LANE-RT-Q.md:118` (rows 4-6 load S-LIB; observable named per row).
2. `REVIEW-RT-Q-r1.md:49`: FIXED at `LANE-RT-Q.md:119` (spans 64-77 and 64-79; see Q-1).
3. `REVIEW-RT-Q-r1.md:50`: MAP-CHANGE, PROPOSED-ROW 59.
4. `REVIEW-RT-Q-r1.md:51`: FIXED at `LANE-RT-Q.md:120` (refusals leave the folder byte-identical; row 47 runs a `--dry-run` control).
5. `REVIEW-RT-Q-r1.md:52`: FIXED at `LANE-RT-Q.md:117` (`--reads` now cites `gen.py:138`; see Q-2).
6. `REVIEW-RT-Q-r1.md:53`: FIXED at `LANE-RT-Q.md:127` (shared-suite limit).
7. `REVIEW-RT-T-r1.md:84`: MAP-CHANGE, PROPOSED-ROW 58.
8. `REVIEW-RT-T-r1.md:85`: FIXED at `LANE-RT-T.md:105` (R8 is a fixed list; cites `vitest.config.ts:22` and PF:240).
9. `REVIEW-RT-T-r1.md:86`: FIXED at `LANE-RT-T.md:29` and `:48` (DEC q9; root comes from the current directory; see Q-3).
10. `REVIEW-RT-T-r1.md:87`: FIXED at `LANE-RT-T.md:106` (three allow-list fixtures).
11. `REVIEW-RT-T-r1.md:88`: FIXED at `LANE-RT-T.md:113`.
12. `REVIEW-RT-I-r1.md:48`: FIXED at `LANE-RT-I.md:99`, plus `LANE-F-I2.md:29` (free-line pieces are the `between` and `sweep` kinds).
13. `REVIEW-RT-I-r1.md:49`: FIXED at `LANE-RT-I.md:100` (scratch proof that `gap18` > 0 is required before red counts).
14. `REVIEW-RT-I-r1.md:50`: MAP-CHANGE, PROPOSED-ROW 57.
15. `REVIEW-RT-C-r1.md:49`: FIXED at `LANE-RT-C.md:101` (no `read_start_line` exists).
16. `REVIEW-RT-C-r1.md:50`: FIXED at `LANE-RT-C.md:102` (method ranked above whole-class; a copy of `r2collapse.py:8` must fail).
17. `REVIEW-RT-C-r1.md:51`: FIXED at `LANE-RT-C.md:109`.
18. `REVIEW-RT-R-r1.md:81`: FIXED at `LANE-RT-R.md:110` (guard pass control; `<what>` names the failed check).
19. `REVIEW-RT-R-r1.md:82`: FIXED at `LANE-RT-R.md:109` (`span_ranks` trap plus a stale-ranks fixture).
20. `REVIEW-RT-R-r1.md:83`: MAP-CHANGE, PROPOSED-ROW 60.
21. `REVIEW-RT-R-r1.md:84`: FIXED at `LANE-RT-R.md:108` (cites PF:343 and `swaplab.py:61-63`).
22. `REVIEW-RT-R-r1.md:85`: FIXED at `LANE-RT-R.md:117`.
23. `REVIEW-RT-X-r1.md:89`: FIXED at `LANE-RT-X.md:96` (dot-folder fixture reaches the re-add list, plus a by-name fixture).
24. `REVIEW-RT-X-r1.md:91`: FIXED at `LANE-RT-X.md:97` (a folder-rule or R8 fixture for rows 12, 27 and 48).
25. `REVIEW-RT-X-r1.md:93`: FIXED at `LANE-RT-X.md:98` and `:66` (library control inside each bad test).
26. `REVIEW-RT-X-r1.md:95`: FIXED at `LANE-RT-X.md:105`.

## 2. Proposed rows (MAP-CHANGE; in no brief)

PROPOSED-ROW 57 | row N keeps row h's head, method and whole-class (part 3) pieces of one class; break `coverage.py:271` and the test goes red | PF:338, ADR-QAD19.L40.md:1 | RT-I | S-IDX | middle | cross-lane no
PROPOSED-ROW 58 | R5 edges `setupTests.ts` and `packages/excalidraw/components/Sidebar/siderbar.test.helpers.tsx` are tests (2 cases) | PF:237, PF:254 | RT-T | S-LIB | edge | cross-lane no
PROPOSED-ROW 59 | a reader packet that carries the first verdict (labels the proposed gold) fails the blind check | PF:22 | RT-Q | S-Q | bad | cross-lane no
PROPOSED-ROW 60 | run 2's new store on an empty path holds 0 seeded vectors (no `R/freeze` start cache, `coverage.py:393-396`) | PF:36 | RT-R | S-RUN | bad | cross-lane no

## 3. NOTE lines (41 total)

- Applied: 2, because the same edit already fixes a BLOCK.
  - `REVIEW-RT-T-r1.md:92` (a `pytest` case) is covered by fix #10.
  - `REVIEW-RT-I-r1.md:59` (the shape of `pieces`) is covered by fix #12.
- Not applied: 39; the list is in PROOF section D.

## 4. Changed files (compared with `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/rtfix-before/`)

| file | lines | traced to |
|---|---|---|
| `tools/briefs.py` | 37 | the 22 FIXED lines and the REVIEW r2 line |
| `tools/gen.py` | 2 | #9 |
| `split-plan.json` | 3 | #9 |
| `LANE-RT-Q.md` | 9 | REVIEW line, #1, 2, 4, 5, 6 |
| `LANE-RT-T.md` | 11 | REVIEW line, #8-11 |
| `LANE-RT-I.md` | 4 | REVIEW line, #12, 13 |
| `LANE-RT-C.md` | 7 | REVIEW line, #15-17 |
| `LANE-RT-R.md` | 8 | REVIEW line, #18, 19, 21, 22 |
| `LANE-RT-X.md` | 10 | REVIEW line, #23-26 |
| `LANE-F-I2.md` | 2 | #12 |

The other 13 generated briefs have 0 changed lines. I found 0 changes that do not trace to a BLOCK or the REVIEW line.

## 5. Findings

- `BRIEF-WRONG tools/gen.py:196 observed=gen.py also writes split-p4/.pieces-meta.json, which is not in FILES OWNED`.
  - The only change is RT-T `meta.oq` gaining `"DEC q9"`, which matches the plan.
  - I saved no copy before regenerating, so there is no line diff.
  - Fix: add the file to FILES OWNED for generator lanes, or accept the change.

## 6. Open questions

- Q-1: Is a rival lying inside the new gold removed (R7-tsx-04)? Default: yes. blocking: no.
- Q-2: Is `--reads <dir>` part of seam S-Q? Default: yes, as lane-split named it. blocking: no.
- Q-3: Does `is_library_file(rel)` resolve `rel` against the current directory? Default: yes. blocking: no.

## 7. Coverage

All 56 map rows sit in exactly one RT brief, in the lane the map gives them; the script printed `rows 56 extra [] mismatch 0` (table in PROOF section C). `rg` for PROPOSED-ROW content in `LANE-RT-*.md` finds 0 hits outside `LANE-RT-FIX.md`.

## 8. Commands and exit codes (re-run at return; no regeneration after the run below)

- `python3 -I gen.py && python3 -I briefs.py` (run in `split-p4/tools`): printed `pieces 23` and `briefs written`, exit 0.
- `python3 …/lane-split/scripts/split_check.py …/split-p4/split-plan.json --root /home/anshu0312 --source …/PROOF-P4-fixplan.md --source …/P4-fixplan.md`: printed `PASS`, exit 0, on round 1 and again at return.
- `brief_preflight.py <brief>` on all 20 briefs: 20 × exit 0; `rg -c FAIL` found no match (rg exit 1), so 0 FAIL lines.
- `sha256sum split-p4/OWNERSHIP-MAP.md`: `9afcc3e8b0601504ad432c0efea3faf51eab35b70c488e404773d5f0fcf19b82`, at start and at return.
- `rg -n '^REVIEW:' split-p4/LANE-RT-*.md`: 6 lines, all `-r2.md`.
- Predicates: P1, P2 and P3 hold. P4 is not fully met, because of the `.pieces-meta.json` finding.

NEXT: Owner signs or rejects PROPOSED-ROW 57-60 and rules on the `.pieces-meta.json` finding, then launches the round-2 reviews.
REPORT COMPLETE
