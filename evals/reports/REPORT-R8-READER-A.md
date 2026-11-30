# REPORT: blind reader A, r10 candidate questions (lane qf-p4-r8-reader-a)

Date: 2026-11-25. Brief: `split-p4/LANE-R8-STEP0-READER-A.md`. Checklist: `reports/P4-r8-question-checklist.md`.

## 1. Result
- Changed: wrote `r8-readers/A/VERDICTS.json` with 40 verdict rows, plus this report and `PROOF-R8-READER-A.md`.
- Verified: the JSON check passed with exit 0, and the counts are 40 one, 0 several, 0 none.
- Blocker: none; no blind rule was broken, and no codebase-memory, context7 or fetch tool was called.
- Next: the orchestrator scores reader A against reader B, using the fixed rule.

## 2. Counts

Command:
```
python3 -I /tmp/claude-1000/-home-anshu0312-worktrees--lane-reports-quality-fix-prototypes-r8-cwd-A/b408f6e5-b376-4268-a1dd-dc25b99c340a/scratchpad/check.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/r8-readers/A/VERDICTS.json /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/r8-readers/A/PACKET.json --counts; echo "exit=$?"
```
Output:
```
chartjs {'one': 8, 'several': 0, 'none': 0}
excalidraw {'one': 8, 'several': 0, 'none': 0}
flask {'one': 8, 'several': 0, 'none': 0}
requests {'one': 8, 'several': 0, 'none': 0}
zod {'one': 8, 'several': 0, 'none': 0}
total {'one': 40, 'several': 0, 'none': 0}
OK
exit=0
```

## 3. JSON check
The script `check.py` (same scratchpad path) checks these things: reader is "A"; there are 40 rows; the ids equal the packet ids with no duplicates; each category is one, several or none; the span count fits the category (one = 1, several ≥ 2, none = 0); `check` fits the category; `copied_words` is yes or no; every span and runner_up matches `^[^:\s]+:\d+-\d+$`, with start ≤ end and at most 30 lines.

Command:
```
python3 -I /tmp/claude-1000/-home-anshu0312-worktrees--lane-reports-quality-fix-prototypes-r8-cwd-A/b408f6e5-b376-4268-a1dd-dc25b99c340a/scratchpad/check.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/r8-readers/A/VERDICTS.json /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/r8-readers/A/PACKET.json; echo "exit=$?"
```
Output:
```
OK
exit=0
```

## 4. Blind statement
- I opened 43 distinct paths for reading: the brief, the checklist, the packet, and 40 repo source files under `shared/data/<repo>/`. All of them are on the allowed list.
- I also saw search-hit lines from 2 more repo files, plus my own tool-output and scratch files. The full list is in `reports/PROOF-R8-READER-A.md`.
- FALLBACK:TOOL codebase-memory→rg/Read because the brief pre-declares it (the graph also indexes `data/runs/`).
- Cross-check searches using words that describe the behaviour were run for every id. The log is `scratchpad/altsearch.txt`. My locale exclusion glob made the Q12 and Q15 cross-checks return 0 hits, so for those two ids the earlier direct searches are the evidence.

## 5. Hard calls
- Q16: the QR component returns null on error, so the answer is "nothing is shown". I kept it as `one`, not as a false premise (check 4).
- Q39: `MethodView.dispatch_request` decides the fallback from HEAD to GET. A plain `View` relies on the routing layer instead, which I did not count as a second place.
- Q06: I chose the `ConnectTimeout(ConnectionError, Timeout)` class line over the line in `adapters.py` that raises the error (that line is the runner_up).
- Q05: there are two Firefox clipboard hints. The paste one in `actionClipboard.tsx` does not match the question's "copy as image", so the copy one in `data/index.ts` is the answer.
- Q30: I chose the `with sessions.Session()` line in `api.py` over `Session.close` (that is the runner_up).

Questions for the owner: none.

REPORT COMPLETE
