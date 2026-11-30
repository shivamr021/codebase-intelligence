# REPORT R8-GTE-BRIEF — pre-registered brief for run E′ (gte on row N)

## 1. Result
- Changed: wrote `split-p4/LANE-R8-GTE-N.md`, a 10-test brief for gte replacing jina on row N.
- Verified: `brief_preflight.py` exits 0 with 0 findings; the 10 size and output-path warnings do not change the exit code.
- Blocker: owner question OQ1 (the keep rule's move to base N) must be answered before the lane launches.
- Next: the orchestrator asks the owner OQ1, writes the answer into the brief, then sends it for attack.

## 2. Pins table
| item | where the new brief pins it | evidence checked |
|---|---|---|
| 1. One change only; jina call sites; gte's one call site | "What runs" steps 1 and 4, the "Jina call sites" paragraph | `run.py:239,264,347`; `engine.py:195-219` (scorer `:209`, re-sort `:215`, plain text `:200`, key `:201-202`); `score_r10.py:163-168,209-251,259,267`; `shared/rerank.py:8,11-16,58-68` |
| 2. gte runtime: pin, revision, sha, raw logit, max length, threads, offline; loader and scorer | "What runs" step 3, seams G1-G3 | `P4-lab-swap.md:18-25,69,84`; `rerankers/score.py:16-18,25-33,36-46,101-107`; `scoring.py:26,29-43,76-87`; `run_heavy.sh:11`; `logs/download.json:2-8`. All of it is imported, not copied. |
| 3. Pair counts, PLAN line, time, heartbeat | "What runs" steps 1 and 3; D3 "Pairs" paragraph; seam P | dev 100, held-out 32, GitHub 33 (from an inline read of `baselines-r9.json` `main` bools); r10 40; all fused lists hold 50; 10,250 pairs per run; `P4-lab-swap.md:94,127`; `score.py:93-98` |
| 4. Parity: chosen to reuse, and why | "What runs" steps 1 and 2 | E′ reuses jina's proven parity by `parity.json` sha256 `8fdcb3a3…` (`REPORT-R8-R10-BASE.md:15-19`). It re-proves the rest with a no-model replay of N's saved scores, plus a jina-key text check. |
| 5. Judging: rule 6b, owner status, read-once order, at-risk hits, artifacts | "OWNER QUESTION" (first section), "Judging", seams V and O, D3 steps 4-6 | `P4-lab2-keep-rule-RULING.md:3-14`; `P4-r8-plan-draft.md:80-83`; `REPORT-R8-RUN1.md:96`; `GATES.md:5-8`; `DEC-p4-open-defaults.md:15-56`; at-risk `R4-typescript-12` and `R5-typescript-04` are N hits `[true, true]` in fixed-index `result.json` (`P4-lab-swap.md:145`; `ADHD-P4-r8-plan.md:24,76`) |
| 6. Run 2: fresh cache, all pairs re-scored, flips by seam D, 0 flips | "What runs" step 3 (new cache per run), seams C and D, Judging part 4, P5 | `score_r10.py:34,171-182`; `scorecache.py:27-35,48-49` |
| 7. Report words: numbers plus rule outcome; the decision stays the owner's | GOAL; Judging; seam V middle test (`decision: owner`, no verdict words); P6 | `LANE-R8-R10-BASE.md:82` was the pattern for the no-verdict-word check |
| 8. Seams and tests in the r10 table shape; test-quality rulings | "Seams" table (9 rows), "What varies", "Test quality" | `LANE-R8-R10-BASE.md:41-55,84-88` (the Test quality text is copied word for word, with one added bullet for the boundary-mock rule from this lane's brief `:37`) |
| 9. Docstring canary stays unscored | "Limits", last bullet | DEFER:p4-r10-docstring-canary |

## 3. Test Rigor Check
| test | break it catches | why a fake or shallow build cannot pass |
|---|---|---|
| M1 gte score (G1) | sigmoid, reversed pair, 512 or 1024 cap, wrong batch | It loads the real model and checks 4 hand-copied lab logits within 1e-4. Line 9963 holds 2512 tokens, so any cap below 8192 moves its score. |
| M2 one question (K) | something besides the reranker changes; depth cut; ties re-ordered; short score list accepted | It uses N's real saved scores, which must reproduce `freeze/ranked.json`. Equal scores must keep fused order, index 49 must reach rank 1, and 49 scores must be refused. |
| M3 verdict (V) | the bar taken from a table, a spread rule missing, verdict words in the output | The hand p literals 0.0390625 and 0.0703125 split pass from fail. The 1-language case fails only on rule 2. The no-word check needs a non-empty output that names each part. |
| E1 artifacts (V) | artifact fixes counted; artifact loss discounted | Counting the artifacts turns a fail (p = 0.0625) into a pass, and dropping the loss turns p = 0.125 into a pass. |
| E2 flip tolerance (D) | tolerance not 1e-4; only `scores[0]` compared; hit change missed | The 0.00009 and 0.00011 moves at index 37 straddle the tolerance, and an equal-score hit change must still count as a flip. |
| E3 short list (P) | plan hardcoded to 50 per question; short list scored silently | The 37-entry list gives 87, not 100, and the gate must refuse with that plan text. |
| B1 pin (G2) | revision or sha check skipped | Two separate fixtures each need their own refusal text before `scoring.load` (tripwire). |
| B2 network (G3) | offline check removed; guard not installed; calls not reported | The missing environment variable must be refused, a real localhost connect must raise, and the end check must refuse `network calls 1`. |
| B3 read-once (O) | held-out, GitHub or r10 read before the dev verdict | The paths do not exist, so only a refusal made before opening (not `FileNotFoundError`) passes. `dev` and a present verdict must be allowed. |
| B4 old cache (C) | an old gte cache reused or truncated | Tripwires on the loader and on `ScoreCache` must fire before the refusal, the file bytes must be unchanged, and a run with no file must pass this guard. |

Mutation table (19 rows, each mutation beside its catching test) and the sign-test and data re-checks: `reports/PROOF-R8-GTE-BRIEF.md`.

## 4. Group counts
- Middle 3 (three normal paths decide the measured number: gte scoring, one question end to end, the verdict): M1, M2, M3.
- Edges 3 (three known boundary cases in this data: artifacts, float-noise flips, short lists): E1, E2, E3.
- Bad 4 (four ways the run can be silently wrong): B1, B2, B3, B4.
- Changes from the case plan: none in count or group. All 10 cases stay `new`. E2 notes that the flip rule itself is existing code (`score_r10.py:171-182`, covered by `test_score_r10.py:104`). B2 was refined into the offline-env check, the socket guard and the end count, because the lab runtime uses all three (`run_heavy.sh:11`, `score.py:25-33`).
- Design fact: the work is split across two venvs (`.venv-app` has no torch; `rerankers/.venv` has no fastembed), so there are two test files and three run steps.

## 5. Owner questions
- OQ1 (blocking: yes, before the lane launches): should the 6b keep rule apply to E′ with base N, held-out 32 and GitHub 33, and r10 40 added as a third one-look set? Recommendation: yes, because it keeps all five approved parts (`P4-lab2-keep-rule-RULING.md:7-14`) and changes only the base and the sets.
- Orchestrator note (not a question): preflight gives size warnings (34,218 characters, 86 paths). The brief is not split, because its three steps share one script and one oracle; the r10 brief had the same shape.

## 6. UNKNOWN list
- UNKNOWN: the gte token lengths of N's pieces were not counted, so the 47-minute-per-run time comes from the old 6d pairs (`P4-lab-swap.md:94`).
- UNKNOWN: it was not tested whether `shared/retrieval.py` and `fixplan/rescore.py` import cleanly in `rerankers/.venv`. The brief avoids the need: `judge` and `replay` run in `.venv-app`.

## 7. Preflight
Command: `python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-brief/scripts/brief_preflight.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/LANE-R8-GTE-N.md`
Result line: `PASS /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/LANE-R8-GTE-N.md (0 findings)`, exit=0 (re-run, exit=0). Warnings: `BRIEF_MANY_FILES`, `BRIEF_MANY_REPORTS`, `BRIEF_LONG`, and 7 `BRIEF_MISSING_PATH` lines, all for run outputs that do not exist yet.

VERDICT: PASS
WHY: the brief pins all nine items with checked file:line evidence, and preflight exits 0; its launch waits on OQ1.
NEXT: Orchestrator gets the owner's OQ1 answer, writes it into LANE-R8-GTE-N.md, then sends the brief for attack.
REPORT COMPLETE
