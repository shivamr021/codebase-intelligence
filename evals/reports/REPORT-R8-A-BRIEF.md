# REPORT R8-A-BRIEF

## 1. Result
- Changed: wrote the run-A coder brief `split-p4/LANE-R8-A-N.md` (222 lines), template `LANE-R8-GTE-N.md` section by section.
- Verified: `brief_preflight.py` exit 0, 0 findings; sign-test p values re-run through `retrieval.sign_test`, exit 0.
- Blocker: none; two owner questions (OQ1 keep rule, OQ2 merge rule) block launch, `LANE-R8-A-N.md:15-34`.
- Next: owner answers OQ1 and OQ2, then the orchestrator cards and dry-runs the lane.

## 2. Pins
| item | pinned at (LANE-R8-A-N.md) | evidence |
|---|---|---|
| 1 one change only | :51-60 | call site `score_r10.py:259`; pieces built `score_r10.py:231-243`, `index.py:80-84`, `run.py:212,261` |
| 2 merge rule | :62-73, OQ2 :22-34 | `chunker.py:127,258`; `coverage.py:201-202,229`; `retrieval.py:22,145-153`; `index.py:59` |
| 3 index rebuild | :79-80 | `run.py:168-180,342`; `engine.py:86-99`; seed trap `coverage.py:393-396` |
| 4 parity first | :77-78 | `parity.json` sha `8fdcb3a3…` (`LANE-R8-GTE-N.md:30`); `engine.py:200-202`; `score_r10.py:33` |
| 5 judging / keep rule | OQ1 :18-21 (first), :139-149 | `LANE-R8-GTE-N.md:17-18,109-116`; conflict `ADHD-P4-r8-plan.md:78`; `DEC-p4-open-defaults.md:21-24` |
| 6 run 2 | :80, :145 | `run.py:248-273`; `score_r10.py:171-182` |
| 7 report words | :143, :149, :200-206 | `gte_e.py:271-311` (`decision: owner`) |
| 8 seams table | :92-101 (M, E, V, P, B, O, C) | `test_score_r10.py:195-223`; `gte_e.py:314-345` |
| 9 docstring canary unscored | :175 | DEFER:p4-r10-docstring-canary |

## 3. Test Rigor Check (planned tests, each with the mutation it must catch)
| test | mutation caught |
|---|---|
| Middle M merge | tie goes after; fields from tiny piece; gap lines dropped; neighbour header lost |
| Middle E e2e R4-python-14 | merge-off path ignored; fused cut 49; jina input header added; query prefix |
| Middle V verdict | flips not passed; N/A columns swapped; judgement word printed; part 3 bar 22 |
| Edge cap | merged count = sum of counts; `<` for `<=`; cap 510 or 1024 |
| Edge file ends | merge across files or repos; merge into containing whole-class piece |
| Edge artifacts | artifact fix counted; artifact loss discounted |
| Bad B out guard | out-inside check after `_setup` |
| Bad P pins | pin gate ignores `RRF_PER_LEG` or `bm25.py` sha |
| Bad O read-once | gate off; `dev-verdict.json` sha check skipped; mixed-sets judge allowed |
| Bad C cache/store | cache guard after `E.start`; existing index folder reused |
The full 32-row mutation list the coder lane must run is at `LANE-R8-A-N.md:216`. Existing reused code keeps its own tests, with break lines at `LANE-R8-A-N.md:116`.

## 4. Group counts
- Middle 3, Edges 3, Bad 4; all tagged `new`, because `merge_a.py` does not exist yet.
- Reasons: Middle, three paths decide the number; Edges, three known data boundaries; Bad, four silent-wrong ways.
- Change from case plan: R4-tsx-04 halves are not tiny under the 50-character rule, so the cap test uses hand counts in that shape.
- Change from case plan: the e2e test uses requests pieces only, because legs and fusion run per repo (`wrapper_r7.py:221-229`).

## 5. Owner questions (open)
- OQ1 (blocking): carry the gte keep rule over unchanged, dev decides; recommended, because GitHub 33 is small (`REPORT-CK-RUN.md:40`).
- OQ2 (blocking): tiny = body under 50 characters, cap 512 bge tokens; recommended, because product and embedder already fix both.

## 6. UNKNOWN
- The "tiny" definition behind 23 vs 19 GitHub/dev slots (`ADHD-P4-r8-plan.md:78`); under the 50-character rule it is 1 and 1.
- Whether the window splitter can leave more than one short window per unit; the 2735 bound assumes one.
- N's build log is gone (`REPORT-CK-RUN.md:73`); time estimates come from N's file times only.
- Citation note: the brief cites `P4-r8-plan-draft.md:41` for row A, but row A is at `:39`; not a code conflict.

## 7. Preflight
Command: `python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-brief/scripts/brief_preflight.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/LANE-R8-A-N.md`
Result line: `PASS /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/LANE-R8-A-N.md (0 findings)`, exit 0.
WARN only: 119 paths, 9 report names, 52666 characters, and 15 run-time output paths that do not exist yet.
Sign-test check: `.venv-app/bin/python -I -B -c "…R.sign_test…"` gave `0.0390625, 0.0703125, 0.03125, 0.0625, 0.125, 0.03125, 0.03857421875, 0.03515625`, exit 0, matching every p in the brief.

VERDICT: PASS
WHY: the brief pins items 1-9, passes preflight with exit 0, and lists its unknowns.
NEXT: owner answers OQ1 and OQ2 under `LANE-R8-A-N.md:18` and `:22`.
REPORT COMPLETE
