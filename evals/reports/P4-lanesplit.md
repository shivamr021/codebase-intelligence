# REPORT qf-p4-lanesplit (2026-11-23)

The approved P4 fix plan (QAD19) is cut into 23 pieces. Each piece has a brief in `split-p4/`, and the plan file is `split-p4/split-plan.json`. `split_check.py` passes, and every brief passes its preflight. No lane was launched, no product code or test was written, and nothing was committed. Detail is in `reports/PROOF-P4-lanesplit.md` (cited as PS).

## 1. Pieces

All briefs are `split-p4/LANE-<id>.md`. Reports go to `reports/REPORT-<id>.md`.

| id | what it does | profile | depends on | brief |
|---|---|---|---|---|
| DEC | 8 open questions with defaults | architect | - | `DEC-p4-open-defaults.md` |
| CK-MAP | split review of the ownership map; owner signs it | reviewer | DEC | `LANE-CK-MAP.md` |
| RT-T | red tests: test rule and `test_signal` | coder | DEC, CK-MAP | `LANE-RT-T.md` |
| RT-Q | red tests: question repair | coder | DEC, CK-MAP | `LANE-RT-Q.md` |
| RT-I | red tests: whole-line index and gate | coder | DEC, CK-MAP | `LANE-RT-I.md` |
| RT-C | red tests: `collapse_top` | coder | DEC, CK-MAP | `LANE-RT-C.md` |
| RT-R | red tests: re-scorer, guard, bar, run 2 | coder | DEC, CK-MAP | `LANE-RT-R.md` |
| RT-X | red tests: the 3 cross-lane rows | coder | RT-T, RT-Q, RT-I | `LANE-RT-X.md` |
| CK-RED | the owner's one red-test go | owner | all RT | (gate) |
| F-T | build `library.py` (110 lines) | coder | CK-RED | `LANE-F-T.md` |
| F-C | build `collapse.py` (50) | coder | CK-RED | `LANE-F-C.md` |
| F-Q1 | build `questions.py` (180) | coder | F-T | `LANE-F-Q1.md` |
| F-I1 | `index.py` part 1: file list, whole lines, windows (120) | coder | F-T | `LANE-F-I1.md` |
| Q2 | write the draft question repairs | coder | F-Q1 | `LANE-Q2.md` |
| Q3 | blind second and third reads | coder | Q2 | `LANE-Q3.md` |
| CK-Q | the owner settles any tie that is left | owner | Q3 | (gate) |
| Q4 | freeze the r9 files and manifest | coder | CK-Q | `LANE-Q4.md` |
| F-I2 | `index.py` part 2: free-line pieces, gate (90) | coder | F-I1 | `LANE-F-I2.md` |
| F-R | build `rescore.py` and baselines (110) | coder | F-C, Q4 | `LANE-F-R.md` |
| F-RUN1 | `run.py` guard and bar (90) | coder | F-I2, F-R | `LANE-F-RUN1.md` |
| F-RUN2 | `run.py` run steps and `run.sh` (110) | coder | F-RUN1 | `LANE-F-RUN2.md` |
| VER | plain review with a live proof | reviewer | F-RUN2, Q4 | `LANE-VER.md` |
| CK-RUN | the one run | coder | VER | `LANE-CK-RUN.md` |

- Slices I and C were over 200 lines, so they were cut further (PS 3).
- Every piece stays at or under 180 product lines.

## 2. Build order and parallel pieces

1. CK-MAP runs first. Then RT-T, RT-Q, RT-I and RT-C run in tab 1, and RT-R in tab 2. RT-X starts after RT-T, RT-Q and RT-I.
2. After CK-RED, F-T and F-C run in parallel.
3. After F-T, F-Q1 and F-I1 run in parallel.
4. Then Q2, Q3, CK-Q and Q4 run in order, alongside F-I2. F-C can still be running.
5. After that, F-R, F-RUN1, F-RUN2, VER and CK-RUN run one at a time.

No two parallel pieces share a file; `split_check.py` R3 proves it.

## 3. Checkpoints and their gates

- **CK-MAP:** waits for a `VERDICT: PASS` split review, then the owner's one signature on the map and its seam table.
- **Test-brief reviews:** each RT brief names its own review report (`REVIEW-<id>-r1.md`). It needs a PASS before its dry run.
- **CK-RED:** waits for all six red-test reports. One owner go opens every fix piece.
- **CK-Q:** waits for Q3. It passes at once if no tie is left; otherwise the owner rules on each tied question.
- **VER:** `reviewer` profile, `skills=code-review`, `STOP AFTER 1 round of review`. It runs five live commands itself (see its brief).
- **CK-RUN:** waits for a VER PASS plus a separate owner go in `GATES.md`. A build go never covers the run.

Q3 gets independent readers as fresh in-process reader agents, each holding only a blind packet. Separate lanes would add launch cost without more blindness (PS 9).

## 4. Open questions

All 8 are in `DEC-p4-open-defaults.md`. None blocks a lane.

| # | question | default | blocking |
|---|---|---|---|
| 1-4 | the plan's own four (PF D) | as written in the plan | no |
| 5 | how a blind reader judges a question | an unlabelled candidate packet; a script compares the results | no |
| 6 | where the removal miss rate is printed | in F-R, after the freeze, so the question lanes stay blind | no |
| 7 | the guard and bar have no test case | RT-R adds 2 bad cases | no |
| 8 | the seams and command modes | the seam table in the map, signed at CK-MAP | no |

- Skill picks are proposals. I advise dropping `tdd` and `tuicr` on the fix lanes, and `evaluate-rag+eval-audit` on Q3 (PS 7).
- `hypothesis` is missing from `.venv-app`. The RT briefs fall back to literal tables (PS 8).

## 5. split_check

```
python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-split/scripts/split_check.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/split-plan.json --root /home/anshu0312 --source /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/PROOF-P4-fixplan.md --source /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/P4-fixplan.md
```

- Output: `PASS`, exit 0, on round 3.
- Rounds 1 and 2 failed on R2/R4 and R2 (PS 5).
- Preflight: exit 0 with 0 `FAIL` lines on all 20 briefs (PS 6).
- Paths: 100 checked with `test -e`, and 0 lack a parent (PS 8).

## 6. Next

NEXT: owner reviews the skill picks on the cards, then a go launches CK-MAP's split review via `herdr-lanes` (dry run first).
REPORT COMPLETE
