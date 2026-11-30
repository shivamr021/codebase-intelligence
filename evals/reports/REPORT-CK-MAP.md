# REPORT CK-MAP — split review (variant B) of the P4 ownership map

Header: files-changed 2 (this report; proof side file) · tests-run 0 · findings: BLOCK 8, NOTE 13, BRIEF-WRONG 0.
Proof (full tables, notes): `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/PROOF-CK-MAP.md`.
Rulings: `/home/anshu0312/dispatch/skill-router-tdd-rule-2026-11-11/RULINGS-OWNER.md`.
FALLBACK:APPROACH full tables in report→proof side file because `lane_report_cap_guard` caps this report at 8000 bytes; `report_only_write_guard` allowed the proof only under the lab `.lane-reports/`.

## 1. Result
- Verdict BLOCK: 8 design behaviors have no map row, so test lanes would have to invent them.
- 4 gaps trace to the ADR source-of-truth line; 4 trace to PROOF sections B, D and I.
- 0 doubles; all 44 rows carry a seam, a tier and a design source.
- Next: the architect adds the 8 rows; a round-2 review checks only those.

## 2. Blind behavior list (written 18:33:51, before the map was opened; full table PROOF §A)
- Questions: B01 KEEP copy (m), B02 REPOINT re-derive (m), B03 REPLACE `-r9` (m), B04-B07 named edges (e), B08 old gold in rivals only if it answers (e), B09 widened (e), B10 A9 rule (e), B11 vague removed (m), B12 pin stop (b), B13 removal reads (b), B14 bad span (b), B15 second-read set (b), B16 blind check (b), B17 no search (b), B18 miss-rate print (e), B19 freeze manifest + 0 test golds (m).
- Library: B20 two common (m), B21 7 test edges (e), B22 2 library edges (e), B23 docs/examples/`excalidraw-app` (e), B24 `Tests/`+`./` (b), B25 basename (b), B26 vitest import (b), B27 signal independent (b), B28 `library_files` (m), B29 DEC q2/q3 (e).
- Index: B30 whole lines (m), B31 decorator (e), B32 `\x0c`/`\r` existing (e), B33 512 windows (e), B34 mid-line control (b), B35 re-add filtered (b), B36 gate list (b), B37 free-line scope (e).
- Collapse: B38-B40 three kinds (m), B41-B43 edges (e), B44-B45 bad (b), B46 same collapse for baselines (m).
- Re-score/run: B47 98/23/28 (m), B48 `n/a` (e), B49 widened tables (e), B50 source (b), B51 mismatch stop (b), B52 hash before N (e), B53 used store (b), B54 guard three checks (b), B55 caution (e).

## 3. Comparison (row-by-row table: PROOF §B)
- ok: B01-B07, B09, B11-B14, B16, B20-B22, B24-B26, B28, B30-B36, B38-B45, B47-B51, B53; map row 44 (bar) checked against PF:354-362.
- GAP: B08, B15, B19, B23, B27, B29, B46+B52, B54 (K1-K8 below). Doubles: 0.
- Cross-lane rows 12, 27, 28 go to RT-X after its siblings (`OWNERSHIP-MAP.md:7`): correct.
- Seams (`OWNERSHIP-MAP.md:13-20`): ok; anchors `mirror.py:40`, `coverage.py:57`, `coverage.py:154` read (PROOF §C).
- DEC q5, q6, q8 ok; q7 too narrow (K6).

## 4. BLOCK lines
- `BLOCK OWNERSHIP-MAP.md:38 — R3 — row 13 covers only changed questions; PF:21 and ADR also need vague or rival-listed KEEP rows read — fix: add RT-Q/S-Q bad row "such a KEEP row with no second read: refused".`
- `BLOCK OWNERSHIP-MAP.md:26-39 — R3 — no row checks freeze output (PF:19, PF:24, PF:128, ADR) — fix: add RT-Q/S-Q --freeze row "manifest hashes equal written files, removed ids carry reasons", and RT-X/S-Q+S-LIB bad row "KEEP of a test-file gold: freeze refused".`
- `BLOCK OWNERSHIP-MAP.md:43 — R3 — row 18 names only bench; PF:50 and ADR also make docs, examples, excalidraw-app library — fix: add RT-T/S-LIB edge cases for one path in each.`
- `BLOCK OWNERSHIP-MAP.md:40-46 — R3 — nothing proves test_signal never calls N1 (PF:31, ADR "independent") — fix: add RT-T/S-LIB bad row "test_signal unchanged when is_library_file is replaced by a raiser".`
- `BLOCK OWNERSHIP-MAP.md:62-69 — R3 — no row shows baselines use collapse_top and are hashed before N (PF:47, PF:131, PF:340, PF:371) — fix: add RT-X/S-RES+S-COL middle row, and add RT-C, RT-R to RT-X siblings at OWNERSHIP-MAP.md:7.`
- `BLOCK OWNERSHIP-MAP.md:68 — R3 — row 43 and DEC q7 cover only a manifest mismatch; PF:37 and PF:330 also stop on a red test log or failed gate — fix: add two RT-R/S-RUN bad rows for those.`
- `BLOCK OWNERSHIP-MAP.md:27 — R3 — no row pins PF:26 "old gold joins rivals only if it still answers" — fix: add RT-Q/S-Q edge row with one old gold that answers and one that does not.`
- `BLOCK OWNERSHIP-MAP.md:40-46 — R3 — DEC q2/q3 are asked by RT-T (DEC:16, DEC:20) with no row — fix: add RT-T/S-LIB cases "resolution/src/index.ts is test input" and "vitest.config.ts, karma.conf.cjs are library".`

## 5. NOTE lines (full text PROOF §D)
- `NOTE OWNERSHIP-MAP.md:9 — says CK-MAP writes SIGNED; LANE-CK-MAP.md:28-31 give it to the owner, so the map is unedited.`
- `NOTE LANE-CK-MAP.md:60 — P2 needs a map edit outside FILES OWNED; it cannot hold at this lane's return.`
- `NOTE OWNERSHIP-MAP.md:49 — row 24 is existing; its brief needs a break-the-code proof.`
- N4-N13: row 14 scope, q6 print owner, `library_files` row, free-line scope, row 41 wording, process rows, CK-RUN caution, S-COL `k`, RT-T count 15 not 14, PF vs ADR read set.

## 6. Verification (re-run at return)
- V1 `sha256sum worktrees/.lane-reports/quality-fix/prototypes/split-p4/OWNERSHIP-MAP.md` → `60e49ffec7da95801422d43c84eb01a99044d1855f1acf5bbe0eb0c6299117f7`, exit 0.
- V2 blind list (§2) precedes comparison (§3); first written 18:33:51, sha256 `9e02d075…`, before map hash.
- Excerpt rule: PF sha256 `c278c790…` equals INDEX; 4 excerpts `cmp` exit 0. FALLBACK:TOOL codebase-memory→Read/rg for `swap-rerun/` (pre-declared).
- P1 `rg -n '^VERDICT: PASS' …/REPORT-CK-MAP.md` → exit 1. P2 `rg -n '^Owner signature: SIGNED' …/OWNERSHIP-MAP.md` → exit 1.
- P4 `find personal/ai-feature-lab/p4-chunking -newer OWNERSHIP-MAP.md -type f` → only `.lane-done-check.871ce47d…` and `.lane-reports/PROOF-CK-MAP.md` (both new); no existing lab file changed.

BRIEF-SHA256: 60e49ffec7da95801422d43c84eb01a99044d1855f1acf5bbe0eb0c6299117f7  worktrees/.lane-reports/quality-fix/prototypes/split-p4/OWNERSHIP-MAP.md
VERDICT: BLOCK
NEXT: Architect adds the 8 BLOCK rows to OWNERSHIP-MAP.md, then a round-2 review checks only those rows at a new report path.
REPORT COMPLETE
