# REPORT MAP-FIX — 8 CK-MAP gaps closed in the P4 ownership map

Header: files-changed 3 (`OWNERSHIP-MAP.md`; this report; scratch copy `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/OWNERSHIP-MAP.before.md`) · rows-added 12 (45-56) · open-questions 3 (none blocking) · BRIEF-WRONG 0.
FALLBACK:TOOL codebase-memory→Read/rg for the map, the plan and the ADR because they are planning files outside the indexed `shared/` project (pre-declared in the brief).
This report replaced a 56-byte placeholder stub (`STATUS: IN PROGRESS`, no findings) found at this path.

## 1. Result
- The map now has 12 new rows, 45-56, closing all 8 BLOCK lines from `REPORT-CK-MAP.md:29-36`.
- Line 7 now names RT-X's siblings as RT-T, RT-Q, RT-I, RT-C, RT-R (fix from BLOCK 5).
- Rows 1-44, the seam table and the signature line are unchanged.
- No conflict found between the ADR (`codebase-intelligence.md:40`) and the plan lines used.

## 2. New rows (map lines `OWNERSHIP-MAP.md:70-81`)
| row | map line | closes | design source | brief that needs it |
|---|---|---|---|---|
| 45 | 70 | BLOCK 1 (`REPORT-CK-MAP.md:29`) | PF:21, ADR | `LANE-RT-Q.md` |
| 46 | 71 | BLOCK 1 (`REPORT-CK-MAP.md:29`) | PF:21 | `LANE-RT-Q.md` |
| 47 | 72 | BLOCK 2 (`REPORT-CK-MAP.md:30`) | PF:19, PF:24, PF:128, ADR | `LANE-RT-Q.md` |
| 48 | 73 | BLOCK 2 (`REPORT-CK-MAP.md:30`) | PF:19, ADR | `LANE-RT-X.md` |
| 49 | 74 | BLOCK 3 (`REPORT-CK-MAP.md:31`) | PF:50, ADR | `LANE-RT-T.md` |
| 50 | 75 | BLOCK 4 (`REPORT-CK-MAP.md:32`) | PF:31, ADR | `LANE-RT-T.md` |
| 51 | 76 | BLOCK 5 (`REPORT-CK-MAP.md:33`) | PF:47, PF:131, PF:340, PF:371, ADR | `LANE-RT-X.md` |
| 52 | 77 | BLOCK 6 (`REPORT-CK-MAP.md:34`) | PF:37, PF:330 | `LANE-RT-R.md` |
| 53 | 78 | BLOCK 6 (`REPORT-CK-MAP.md:34`) | PF:37, PF:330 | `LANE-RT-R.md` |
| 54 | 79 | BLOCK 7 (`REPORT-CK-MAP.md:35`) | PF:26 | `LANE-RT-Q.md` |
| 55 | 80 | BLOCK 8 (`REPORT-CK-MAP.md:36`) | PF:59, PF:240, DEC:13-14 | `LANE-RT-T.md` |
| 56 | 81 | BLOCK 8 (`REPORT-CK-MAP.md:36`) | PF:60, DEC:17-18 | `LANE-RT-T.md` |

Sibling fix: `OWNERSHIP-MAP.md:7` (BLOCK 5); `LANE-RT-X.md` must now wait for RT-C and RT-R too.

## 3. Where the review's fix text and PF/ADR differ (PF/ADR followed)
- BLOCK 1: the review asked for one row; PF:21 names two KEEP groups (vague-labelled, rival-listed), so rows 45 and 46 split them.
- BLOCK 1: the ADR names only vague-labelled KEEP rows; PF:21 adds rival-listed ones, so row 46 cites PF only. PF is a superset, not a contradiction, so no stop.
- BLOCK 2: PF:19 also bans test-file alternates and keeps the old files' sha256; rows 47 and 48 include both.
- BLOCK 5: PF:340 says raw is also printed; row 51 includes it.
- BLOCK 8: the review names `resolution/src/index.ts`; PF:240 and DEC:13 name `index.{ts,cts,mts}`, so row 55 has all three.

## 4. Open questions (each with a default)
- Q1: The counts line at `OWNERSHIP-MAP.md:83` still says "Total 44 rows"; the brief allowed only appended rows and line 7. Default: the next map edit sets RT-Q 17, RT-T 11, RT-X 5, RT-R 10, total 56. blocking: no.
- Q2: Row 56's files sit at repo root, so `karma.conf.cjs` alone is a bare basename, which row 20 refuses. Default: RT-T passes `./karma.conf.cjs` and `./vitest.config.ts` (row 19: a leading `./` gives the same answer). blocking: no.
- Q3: The plan names no library file under flask `examples/`. Default: RT-T picks a tracked non-test file there at the pin, as row 49 says. blocking: no.

## 5. Verification (re-run at return)
- V1 before: `sha256sum OWNERSHIP-MAP.md` → `60e49ffec7da95801422d43c84eb01a99044d1855f1acf5bbe0eb0c6299117f7`, exit 0 (matches `REPORT-CK-MAP.md:45`).
- V1 after: `sha256sum OWNERSHIP-MAP.md` → `783f266e8add3e9429ff82ce170d6d2b4dfe4d28fa8a901974f7132408e59598`, exit 0.
- V2: `diff OWNERSHIP-MAP.before.md OWNERSHIP-MAP.md` → exit 1 (differences found, as expected); hunks only `7c7` and `69a70,81`.
- V2 counts: `rg -c '^>'` on the diff → 13 lines added (12 rows + new line 7); `rg -c '^<'` → 1 line removed (old line 7).
- P4: `find /home/anshu0312/personal/ai-feature-lab/p4-chunking -newer OWNERSHIP-MAP.before.md -type f` → no output, exit 0; no other lab file changed after the scratch copy.

## 6. Done-check
- P1 met: each of the 8 BLOCK lines maps to at least one new row in section 2.
- P2 met: the diff touches only line 7 and appends after line 69.
- P3 met: V1 and V2 re-run at return; exit codes listed above.
- P4 met: only the map, this report and the scratch copy changed.

NEXT: Run a round-2 CK-MAP review on rows 45-56 and line 7 only, at a new report path.
REPORT COMPLETE
