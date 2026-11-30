# REPORT R8-H-BRIEF: the run-H brief

## 1. Result
- Changed: wrote `split-p4/LANE-R8-H-N.md` (sha256 `2e3e8f1b…2c70`), the run-H brief in the A brief's shape.
- Verified: `brief_preflight.py` on it exits 0; counts come from read-only scratch scripts, all exit 0.
- Blocker: none; OQ1 and OQ2 are blocking owner questions that must be answered before launch.
- Next: the owner answers OQ1 and OQ2, then the orchestrator writes `RULING-R8-H-N.md` and launches.

FALLBACK:TOOL Skill("tdd")→Skill("superpowers:test-driven-development") because no `tdd` skill is listed in this session.
FALLBACK:TOOL codebase-memory→Read/rg because `swap-rerun/`, `code-models/` and `rerankers/` are not in the graph project.
FALLBACK:SOURCE ADHD-R8-A-BRIEF.md "no findings"→23 gaps because that report finished during this lane; the gaps that fit H are applied (below).
FALLBACK:APPROACH report-only→report plus `reports/PROOF-R8-H-BRIEF.md` because `lane_report_cap_guard` caps the report at 8000 bytes; the proof tables moved there, no finding dropped.
The test-quality section is the A brief's, word for word, except that `seam M` became `seam H`.
The rebase of run A on H is deferred: DEFER:p4-r8-a-rebase-on-h. The docstring canary set stays unscored: DEFER:p4-r10-docstring-canary.

## 2. Pins table
`H:<n>` is a line of `split-p4/LANE-R8-H-N.md`. The evidence file:line for each item is in `PROOF-R8-H-BRIEF.md` section A.

| item | where the new brief pins it |
|---|---|
| 1 One change only | `H:44-55`: where N sets text, the call site `score_r10.py:259`, the three readers, what stays N's, the code pins |
| 2 Header rule | `H:56-60`: the exact string, `name` (not `app_name`), the already-headed test, header line not in the span |
| 3 512 cap (OQ2) | `H:21-26` (counts, hits, options (a)/(b), at-risk names); `H:61-62` (rule 5 and the named alternate) |
| 4 Index rebuild | `H:63-68` (the `HEADER` counts per repo, rules 7-9); `H:73-74` (build 1 and 2); `H:169` (time estimate) |
| 5 Parity first | `H:71-72`: fresh parity through H's own path with the header off; jina parity reused by sha `8fdcb3a3…`, with the reason |
| 6 Judging and OQ1 | `H:18-20` (OQ1 first); `H:137-152` (rule parts, read-once, at-risk hits, names in questions, reachable fixes) |
| 7 Run 2 | `H:74` (index rebuilt); `H:142` (flips, `BLOCKED (nondeterminism)`); `H:169` (fresh caches, 10,250 pairs per run) |
| 8 Report words | `H:209` (P6) and `H:226`: measured numbers and the rule's outcome; the decision stays the owner's |
| 9 Seams and tests | `H:86-96` (seams H, E, V, P, B, O, C); `H:111-128` (What varies, with the (b) alternate named) |
| 10 Prior evidence | `H:151`: `6a-all`, `6r1`, `I16`, r4 `+name`; the effect of H itself is UNKNOWN |
| 11 Canary and locale | `H:153`; Limits `H:172-181` |

Gaps from `reports/ADHD-R8-A-BRIEF.md:21-54`:
- Applied, each tagged `ADHD G<n>` in the brief: G2, G3, G4, G6-G16, G18-G21, G23, I4 and I7.
- Not applied: G1, G5, G17, G22, I1-I3, I5 and I6. They cover only run A's merge step (`H:37`).

Key measured inputs, from N's saved files:
- 3022 pieces already have the header, and 18168 gain it.
- 77 units go over 512 tokens only because of the header.
- Under (a) the gate stays at 0 with 21267 pieces. Under (b) 85 lines go unread (gap18 85), so N's own gate fails.

## 3. Test Rigor Check
The full table and the mutation table are in `PROOF-R8-H-BRIEF.md` sections B and C. Each of the 10 tests owns named breaks:
- H1, H2 and H3 catch the header rule, the 512 cap and the already-headed check. They use hand counts, and the splitter stub's call is asserted.
- E reproduces N with the header off. With the header on it checks 481 pieces, the exact windows and equal line coverage.
- V and V2 cover p values, the bars, flip tolerance and the two answer-key artifacts. All rows are hand literals.
- B, P, O and C cover N's folder, pins read from the real modules, read-once with `part4.holds`, and reuse of an old cache or store.
- All 34 mutations listed in the brief (`H:216-224`) have an owning test.

## 4. Group counts
- Middle: 3 tests (header rule, one question end to end, verdict); reason at `H:114`.
- Edges: 3 tests (the 512 cap, windows 2+ that already have the header, answer-key artifacts); reason at `H:118`.
- Bad: 4 tests (N's folder, pins, read-once, old cache or store); reason at `H:122`.
- Same as the case plan in `LANE-R8-H-BRIEF.md:47-51`; no change.

## 5. Owner questions
- **OQ1 (blocking: yes).** Should the gte keep rule, info-only clause included, judge run H unchanged?
  - Recommendation: yes.
  - Reason: one rule then judges gte, A and H, so the results compare and nothing is tuned to a question set.
- **OQ2 (blocking: yes).** Should a unit that goes over 512 only because of the header be split into two pieces?
  - Recommendation: (a), split it.
  - Reason: windows already count the header, and (b) leaves 85 lines unread, which N's own gate refuses.
  - Cost of (a): 77 extra pieces, some of them only 1-2 lines.
- No other open question. ADHD OQ-A and OQ-B are about merges only.

## 6. UNKNOWN list
- `UNKNOWN: the measured effect of a header on every piece, read by all three readers, on any index` (`H:151`).
- `UNKNOWN: whether the locale path tokens reach these 3 misses` (`H:150`).
- `UNKNOWN: the exact unique-text count under (a)` (`H:66`; information only, never a STOP).

## 7. Preflight
- Command: `python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-brief/scripts/brief_preflight.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/LANE-R8-H-N.md`
- Result: `PASS … (0 findings)`, exit 0, with 22 warnings. The A brief's own preflight also gives exit 0 with 22 warnings.
- `SECURITY_LINE_MISSING` is a false trigger: the brief names the file `auth.py`, and the lane does no auth work.
- The first run exited 1 with `TDD_BANNED_SKILL`. I fixed it by naming only `Skill("tdd")`.

VERDICT: PASS
WHY: The brief is written, preflight exits 0, every pin cites lines I read, and the 3 open facts are listed as UNKNOWN.
NEXT: The owner answers OQ1 and OQ2; the orchestrator records both in `RULING-R8-H-N.md`, then launches the lane.
REPORT COMPLETE
