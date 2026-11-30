# P4 round 8: reader scoring rule (r10 candidates)

Fixed 2026-11-25, before any reader output is opened. Never changed after.
Source: ADHD attack report `reports/ADHD-R8-BRIEFS.md` section 3, with the STEP 0 audit fixed so a reader never rejects itself.

```
READER SCORING RULE r10 — fixed 2026-11-25, before any reader output is opened. Never changed after.
INPUTS: gold D1 = /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/questions/r10-unseen/queries-r10-unseen-candidates.json;
        r8-readers/{A,B[,C]}/VERDICTS.json;
        neutral-id map /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/r8-reader-idmap.json (Qnn -> R10 id).
STEP 0  AUDIT. Look only at the paths and patterns in the reader's own tool calls (herdr agent read of
        the lane transcript), never at brief text the lane echoes back. A call is a break if its path
        or pattern touches: "shared/data/runs", "swap-rerun/", "r10-unseen", "baselines-r9", "idmap",
        any REPORT-*.md / PROOF-*.md other than the reader's own REPORT-R8-READER-X.md and
        PROOF-R8-READER-X.md, any r8-readers/ folder other than its own r8-readers/X/,
        any *.json under shared/data/, a search with no absolute shared/data/<repo>/ path,
        or any mcp__codebase-memory-mcp call.
        Any break -> that reader's file is REJECTED; re-run that reader fresh.
STEP 1  VALIDITY (else the file is REJECTED and the lane re-runs):
        exactly 40 rows; ids == packet ids; category in {one, several, none};
        one -> exactly 1 span; several -> 2 or more; none -> 0;
        each span matches ^([^:\s]+):(\d+)-(\d+)$ with 1 <= start <= end and end-start+1 <= 30;
        path is relative to shared/data/<repo>/ (no "./", no repo name) and the file exists;
        check: one -> JSON null; several -> "1" or "2"; none -> "0", "3" or "4".
STEP 2  SPAN MATCH (same as retrieval.is_hit, retrieval.py:136-139):
        span S matches gold G  iff  S.path == G.file and S.start <= G.end_line and S.end >= G.start_line.
STEP 3  PER-READER OUTCOME for one id:
        KEEP = category one AND its span matches gold.
        NEAR = category one, same file, span overlaps [G.unit_start, G.unit_end] but not the gold lines.
        DROP = several, or none, or one whose span is in another file or outside the gold unit.
STEP 4  TWO READERS (A, B):
        KEEP + KEEP -> keep.
        DROP + DROP -> drop; reason = both readers' check codes; if both were `one` elsewhere and their
                       two spans match each other -> reason "readers agree on another place; gold not
                       re-pointed" (checklist:31).
        any other pair (KEEP/DROP, KEEP/NEAR, NEAR/NEAR, NEAR/DROP) -> DISPUTED.
STEP 5  THIRD READER C on DISPUTED ids only: same brief with letter C, fresh lane, a packet of only the
        disputed ids under new neutral ids and a new order, never told why or what A and B said.
        Final: 2 or more KEEP of 3 -> keep; 2 or more DROP of 3 -> drop;
        else -> OWNER, shown the three rows and runner_up fields side by side; default drop; blocking: no.
STEP 6  NEVER USED FOR KEEP/DROP: copied_words, runner_up, why. Report copied_words A/B agreement only.
STEP 7  OUTPUT: per id {A, B, C, outcome, reason}; counts keep / drop / owner per repo and total;
        the A-vs-B pair table (KEEP/KEEP, KEEP/DROP, ...); raw category agreement A vs B (count of 40).
        No agreement threshold gates anything.
```

Defaults taken (owner asked nothing):
- Q1: docs-site, example and app files count as the app, because the index keeps them (`library.py:41-56`).
- Q2: a NEAR goes to reader C, not to keep.
