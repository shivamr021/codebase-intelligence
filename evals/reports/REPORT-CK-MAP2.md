# REPORT CK-MAP2 — round-2 review of OWNERSHIP-MAP rows 45-56 + RT-X siblings

Header: files-changed 1 (this report; brief-mandated `.lane-done-check` marker in lab) · findings: GAP 0, DOUBLE 0, WRONG 0, NOTE 3, new questions 1 (blocking: no), BRIEF-WRONG 0.
FALLBACK:TOOL codebase-memory→Read/rg for map, PF, ADR, corpus paths because they sit outside indexed `shared/` code (pre-declared in brief).

## 1. Blind closing-row list (written 18:57, before OWNERSHIP-MAP.md or REPORT-MAP-FIX.md opened)
Sources: `REPORT-CK-MAP.md:29-36`; PF = `PROOF-P4-fixplan.md`; ADR = `codebase-intelligence.md:40`; DEC = `DEC-p4-open-defaults.md`.
- K1 (B15, CK-MAP:29): RT-Q/S-Q bad — KEEP row labelled vague, or with listed rival, lacking second read → refused. PF:21; ADR "vague-labelled KEEP row".
- K2a (B19, CK-MAP:30): RT-Q/S-Q `--freeze` — `MANIFEST-r9.json` sha256 equals written r9 files + `questions-removed-r9.json`; each removed id has reason. PF:24, PF:128.
- K2b (B19): RT-X/S-Q+S-LIB bad — KEEP of test-file gold (N1) → freeze refused. PF:19; ADR.
- K3 (B23, CK-MAP:31): RT-T/S-LIB edge — one path each in docs, examples, `excalidraw-app` → library. PF:50 (A8); ADR.
- K4 (B27, CK-MAP:32): RT-T/S-LIB bad — `test_signal` unchanged when `is_library_file` replaced by raiser. PF:31; ADR "independent".
- K5 (B46+B52, CK-MAP:33): RT-X/S-RES+S-COL middle — baselines re-scored with `collapse_top`; `baselines-r9.json` hashed before any N score; RT-C, RT-R in line-7 siblings. PF:47, PF:131, PF:340, PF:371.
- K6 (B54, CK-MAP:34): two RT-R/S-RUN bad — red P1-P5 test log → `BLOCKED not-fixed <what>`; failed gate → same. PF:37, PF:330.
- K7 (B08, CK-MAP:35): RT-Q/S-Q edge — old gold that still answers joins `rivals`; one that does not stays out. PF:26.
- K8 (B29, CK-MAP:36): RT-T/S-LIB — `packages/resolution/src/index.ts` → test input (R8); `vitest.config.ts`, `karma.conf.cjs` → library. DEC:13-20.

## 2. Comparison (rows at `OWNERSHIP-MAP.md:70-81`)
| BLOCK | closing row(s) | PF/ADR check | lane/seam/tier vs `OWNERSHIP-MAP.md:13-20` | status |
|---|---|---|---|---|
| K1 | 45 (`:70`), 46 (`:71`) | PF:21 names both groups; ADR names vague only (PF superset, no conflict) | RT-Q, S-Q, bad | closed |
| K2 | 47 (`:72`), 48 (`:73`) | PF:19 (3 files, alternates, old sha256), PF:24, PF:128 match | 47 RT-Q S-Q middle; 48 RT-X S-Q+S-LIB bad, cross-lane like row 12 | closed |
| K3 | 49 (`:74`) | PF:50 A8; paths match PF:283 (requests docs gold, `R4-python-04`) and PF:296 | RT-T, S-LIB, edge | closed |
| K4 | 50 (`:75`) | PF:31 "never calls N1" | RT-T, S-LIB, bad | closed |
| K5 | 51 (`:76`) + `OWNERSHIP-MAP.md:7` | PF:47, PF:131, PF:340 (raw printed), PF:371 match | RT-X, S-RES `--write-baselines` + S-COL, middle, cross-lane; line 7 now lists RT-T, RT-Q, RT-I, RT-C, RT-R | closed |
| K6 | 52 (`:77`), 53 (`:78`) | PF:330 "green P1-P5 test log, and the gate"; PF:37 B11 | RT-R, S-RUN `guard(...)`, bad | closed |
| K7 | 54 (`:79`) | PF:26 "old gold joins `rivals` only if it still answers" | RT-Q, S-Q, edge | closed |
| K8 | 55 (`:80`), 56 (`:81`) | PF:59, PF:240 name `index.{ts,cts,mts}`; PF:60, DEC:13-18 match | RT-T, S-LIB, edge | closed |

- GAP: 0. Each of the 8 BLOCKs has at least one closing row.
- DOUBLE: 0. Checked against near rows: 45/46 vs 10, 13; 47 vs 9; 48 vs 4, 12; 49 vs 18; 50 vs 21; 51 vs 37; 52/53 vs 43; 54 vs 2, 7; 55 vs 17. Each tests a different input or output.
- WRONG: 0. Every row 45-56 restates its cited PF/ADR/DEC line; no added claim.
- Rows 1-44 unchanged: `diff OWNERSHIP-MAP.before.md OWNERSHIP-MAP.md` hunks only `7c7`, `69a70,81`.

## 3. Open questions from `REPORT-MAP-FIX.md:39-41`
- Q1 (stale "Total 44 rows", `OWNERSHIP-MAP.md:83`): accept default. Recount from the rows: RT-Q 17, RT-T 11, RT-I 5, RT-X 5, RT-C 8, RT-R 10, total 56. Fix it in the same edit as the signature line, so the map changes only once.
- Q2 (row 56 root files vs row 20): reject default. Row 19 (`OWNERSHIP-MAP.md:44`) says a leading `./` gives the same answer, so `./karma.conf.cjs` meets the same row-20 refusal. Both files sit at repo root (`shared/data/chartjs/karma.conf.cjs`, `shared/data/zod/vitest.config.ts`). See Q4.
- Q3 (flask `examples/` path): accept default. Non-test files exist, e.g. `shared/data/flask/examples/celery/make_celery.py`; the lane confirms it is tracked at the pin.
- Q4 (new): how does `is_library_file` tell a root-level file from a bare basename (PF:160)? Default: a slash-free `rel` that is a tracked file at the temp git repo root is a root path; row 20 refuses only a slash-free `rel` with no such root file. RT-T row 56 uses the real root paths. blocking: no (owner may override in DEC).

## 4. NOTE lines
- `NOTE OWNERSHIP-MAP.md:78 — PF:121 shows run.py uses L6 and N1 directly; if guard runs the gate itself, row 53 needs S-LIB. Default: guard reads a gate result record, RT-R only.`
- `NOTE OWNERSHIP-MAP.md:72 — --freeze runs "all checks" (OWNERSHIP-MAP.md:16), including N1 span checks; same RT-Q-only pattern as rows 1-3, which passed round 1.`
- `NOTE OWNERSHIP-MAP.md:9 — signature line still says CK-MAP writes SIGNED; round-1 NOTE stands, the owner signs, this lane leaves the map unedited.`

## 5. Verification (re-run at return)
- V1 `sha256sum split-p4/OWNERSHIP-MAP.md` → `783f266e8add3e9429ff82ce170d6d2b4dfe4d28fa8a901974f7132408e59598`, exit 0; equals expected.
- V2 blind list §1 written 18:57 to this path before the map was read; comparison §2 follows it.
- Rows-1-44 check: `diff …/p4-chunking/.lane-reports/OWNERSHIP-MAP.before.md split-p4/OWNERSHIP-MAP.md` → exit 1, hunks `7c7`, `69a70,81`; before-file sha256 starts `60e49ffec7da9580` (= `REPORT-CK-MAP.md:45`).
- P4: only this report written by this lane (it replaced a 56-byte `STATUS: IN PROGRESS` stub), plus the brief-mandated `.lane-done-check` marker.

BRIEF-SHA256: 783f266e8add3e9429ff82ce170d6d2b4dfe4d28fa8a901974f7132408e59598  split-p4/OWNERSHIP-MAP.md
VERDICT: PASS
NEXT: Owner fixes the row-count line, rules on Q4 in DEC (or keeps the default), then signs OWNERSHIP-MAP.md once.
REPORT COMPLETE
