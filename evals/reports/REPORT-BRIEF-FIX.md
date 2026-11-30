# REPORT BRIEF-FIX — plan and 20 briefs now match the signed ownership map

Header: files-changed 8 (`tools/gen.py`, `tools/briefs.py`, `split-plan.json`, 5 briefs) plus this report and scratch copies · rows-placed 56 of 56, each in exactly one RT brief · open-questions 0 · BRIEF-WRONG 0.
FALLBACK:TOOL codebase-memory→Read/rg for `split-p4/tools/` and the map because they are not indexed (pre-declared in the brief).
FALLBACK:TOOL Bash heredoc→Write tool for this report because a hook blocked the heredoc write and asked for the Write tool.
This report replaced a placeholder stub (`STATUS: IN PROGRESS`, no findings) found at this path.

## 1. Result
- Rows 45-56 now reach their test lanes: RT-Q gets 45, 46, 47, 54; RT-T gets 49, 50, 55, 56; RT-X gets 48, 51; RT-R gets 52, 53 (checked against `OWNERSHIP-MAP.md:70-81`).
- RT-X now waits for RT-T, RT-Q, RT-I, RT-C and RT-R (`OWNERSHIP-MAP.md:7`); the `LANE-RT-X.md` CARD line shows `depends_on=DEC,CK-MAP,RT-T,RT-Q,RT-I,RT-C,RT-R`.
- RT-R's `parallel` is now `tab 2, alone, beside tab 1`; it no longer claims to run beside RT-X.
- The DEC done-check now expects 9 `blocking: no` lines; `rg -c 'blocking: no' DEC-p4-open-defaults.md` printed `9`.
- The CK-MAP brief is unchanged (no diff against the scratch copy).

## 2. Why `briefs.py` was edited too
- The "Your rows" table fills itself from the map, but each RT brief's "What varies" text, test-name prefixes and RT-X seam list are hard-coded in `briefs.py`.
- Without the edit, RT-X would say "Bad (3)" and give no test name or seam for rows 48 and 51, and RT-R would say "Bad total 5".
- So step 2's prefix rule could only reach the briefs through `briefs.py` (`RT_EXTRA`, `whatvaries`, `SPECIFIC["F-R"]`).

## 3. Test-name prefixes for the new rows
- RT-Q rows 45, 46, 47, 54 and RT-T rows 49, 50, 55, 56 keep `test_questions_` and `test_library_`; `--freeze` was already a `questions.py` mode named by F-Q1.
- RT-X row 48 uses the existing `test_xq_`, which F-Q1 already runs.
- RT-R rows 52 and 53 use the existing `test_run_guard_`, which F-RUN1 already runs.
- RT-X row 51 gets the one new prefix, `test_xbase_`, because it tests the new `--write-baselines` mode.
- F-R builds that mode, so its goal now ends "until `test_rescore.py` and the `test_xbase_` row are green", and its done-check runs `-k 'test_rescore_ or test_xbase_'` over both test files.

## 4. Changed files
Diff against `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/brieffix-before/`; counts are `diff | rg -c '^[<>]'`.

| file | changed lines | why |
|---|---|---|
| `tools/gen.py` | 22 | rows, RT-X depends/parallel/seam/prefix, RT-R parallel, DEC 9, F-R test command and goal |
| `tools/briefs.py` | 25 | What-varies text, test names, RT-X seams/cut/trap, F-R acceptance (section 2) |
| `split-plan.json` | 27 | regenerated from `gen.py` |
| `LANE-RT-Q.md` | 9 | 4 new rows and a What-varies note on them |
| `LANE-RT-T.md` | 7 | 4 new rows and a What-varies note on them |
| `LANE-RT-R.md` | 12 | 2 new rows, parallel text, bad total 7, guard test names |
| `LANE-RT-X.md` | 20 | 2 new rows, depends_on, parallel, seams S-RES/S-COL, What-varies, trap, read list |
| `LANE-F-R.md` | 8 | goal "until … green", acceptance, done-check command with `test_xbase_` |

- Unchanged briefs (no diff): CK-MAP, CK-RUN, F-C, F-I1, F-I2, F-Q1, F-RUN1, F-RUN2, F-T, Q2, Q3, Q4, RT-C, RT-I, VER.
- Finding (outside step 2, my own call): `LANE-RT-X.md` READ FIRST now also lists `excerpts/PF-I.L328-371.md`, because row 51 tests the baselines step of PF section I.
- Finding (outside step 2, my own call): the RT-X trap line now says row 51 stays red until F-C and F-R are built.
- `gen.py` also rewrites `.pieces-meta.json` on every run; it is not a brief and holds only card fields.

## 5. Verification (all re-run after the last regeneration)
- Regenerate: `python3 -I gen.py && python3 -I briefs.py` from `split-p4/tools/` → `pieces 23`, `briefs written`, exit 0.
- V1: `python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-split/scripts/split_check.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/split-plan.json --root /home/anshu0312 --source /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/PROOF-P4-fixplan.md --source /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/P4-fixplan.md` → `PASS`, exit 0, on round 1.
- V2: `python3 ~/.claude/skills/lane-brief/scripts/brief_preflight.py <brief>` on all 20 briefs → every exit 0; `rg -c FAIL` on the combined output found no match (0 `FAIL` lines).
- V3: `sha256sum OWNERSHIP-MAP.md` → `9afcc3e8b0601504ad432c0efea3faf51eab35b70c488e404773d5f0fcf19b82` at start and at return.
- V4: rows per brief → RT-Q 17, RT-T 11, RT-I 5, RT-X 5, RT-C 8, RT-R 10, total 56, matching `OWNERSHIP-MAP.md:83`; 0 rows in 0 or 2+ briefs.
- P4: `find /home/anshu0312/personal/ai-feature-lab/p4-chunking -newer <scratch split-plan.json> -type f`, excluding `.lane-reports/` and the done-check marker → no output, exit 0.

## 6. Done-check
- P1 met: V1 prints `PASS`, exit 0, after the last regeneration.
- P2 met: V2 has 0 `FAIL` lines.
- P3 met: all 56 rows land in exactly one RT brief; the RT-X CARD names RT-C and RT-R in depends_on.
- P4 met: only FILES OWNED changed (plus `.pieces-meta.json`, which `gen.py` always rewrites); map sha256 unchanged.

## 7. Coverage table
Map row → the one RT brief whose "Your rows" table holds it (`rg -l '^\| <n> \| ' LANE-RT-*.md`).

| row | brief |
|---|---|
| 1 | `LANE-RT-Q.md` |
| 2 | `LANE-RT-Q.md` |
| 3 | `LANE-RT-Q.md` |
| 4 | `LANE-RT-Q.md` |
| 5 | `LANE-RT-Q.md` |
| 6 | `LANE-RT-Q.md` |
| 7 | `LANE-RT-Q.md` |
| 8 | `LANE-RT-Q.md` |
| 9 | `LANE-RT-Q.md` |
| 10 | `LANE-RT-Q.md` |
| 11 | `LANE-RT-Q.md` |
| 12 | `LANE-RT-X.md` |
| 13 | `LANE-RT-Q.md` |
| 14 | `LANE-RT-Q.md` |
| 15 | `LANE-RT-T.md` |
| 16 | `LANE-RT-T.md` |
| 17 | `LANE-RT-T.md` |
| 18 | `LANE-RT-T.md` |
| 19 | `LANE-RT-T.md` |
| 20 | `LANE-RT-T.md` |
| 21 | `LANE-RT-T.md` |
| 22 | `LANE-RT-I.md` |
| 23 | `LANE-RT-I.md` |
| 24 | `LANE-RT-I.md` |
| 25 | `LANE-RT-I.md` |
| 26 | `LANE-RT-I.md` |
| 27 | `LANE-RT-X.md` |
| 28 | `LANE-RT-X.md` |
| 29 | `LANE-RT-C.md` |
| 30 | `LANE-RT-C.md` |
| 31 | `LANE-RT-C.md` |
| 32 | `LANE-RT-C.md` |
| 33 | `LANE-RT-C.md` |
| 34 | `LANE-RT-C.md` |
| 35 | `LANE-RT-C.md` |
| 36 | `LANE-RT-C.md` |
| 37 | `LANE-RT-R.md` |
| 38 | `LANE-RT-R.md` |
| 39 | `LANE-RT-R.md` |
| 40 | `LANE-RT-R.md` |
| 41 | `LANE-RT-R.md` |
| 42 | `LANE-RT-R.md` |
| 43 | `LANE-RT-R.md` |
| 44 | `LANE-RT-R.md` |
| 45 | `LANE-RT-Q.md` |
| 46 | `LANE-RT-Q.md` |
| 47 | `LANE-RT-Q.md` |
| 48 | `LANE-RT-X.md` |
| 49 | `LANE-RT-T.md` |
| 50 | `LANE-RT-T.md` |
| 51 | `LANE-RT-X.md` |
| 52 | `LANE-RT-R.md` |
| 53 | `LANE-RT-R.md` |
| 54 | `LANE-RT-Q.md` |
| 55 | `LANE-RT-T.md` |
| 56 | `LANE-RT-T.md` |

NEXT: Owner reviews the five changed briefs, then a go launches the six RT test-brief reviews.
REPORT COMPLETE
