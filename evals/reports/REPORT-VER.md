# REPORT qf-p4-ver — plain review of the P4 fixplan code, with live proof

Lane VER, 2026-11-24, claude-opus-5-5, profile reviewer, skill `code-review`, one round.
Proof, full findings and deviation detail: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/PROOF-VER.md`.

VERDICT: PASS

| Aggregate | Value |
|---|---|
| Files changed | 2 lane files (this report and the proof side file); 0 lab product files |
| Live proof | 5 of 5 commands exit 0, run twice (at the start and at return time) |
| Tests run | 152 fixplan passed, 15 `coverage_test.py` passed; 0 failures, 0 skips |
| Blockers (regression, crash or false claim) | 0 |
| Findings by severity | CRITICAL 0, HIGH 1, MEDIUM 4, LOW 4; architecture WATCH 3 |
| Owner questions | 1 (OQ1, blocking: no) |
| `code-review` synthesis | code-reviewer COMMENT, architect WATCH, so the skill's final recommendation is REQUEST CHANGES, because the HIGH finding F1 is still open |

Why PASS: this brief counts only a regression, a crash or a false claim as a blocker. F1 is a test-coverage gap, so it stays a NOTE. The owner should still read it before the CK-RUN go.

## Live proof (return-time run, finished 2026-11-24 14:39:07; full commands in PROOF-VER.md)

| # | Command | Exit | Result line |
|---|---|---|---|
| 1 | `pytest … swap-rerun/fixplan` | 0 | `152 passed in 21.89s` |
| 2 | `pytest … swap-rerun/coverage/coverage_test.py` | 0 | `15 passed in 0.47s` |
| 3 | `questions.py --verify --manifest …/MANIFEST-r9.json` | 0 | `MANIFEST OK` |
| 4 | `rescore.py --reproduce --source …/M1/run-1/6d.json` | 0 | `REPRODUCED dev=98 heldout=23 github=28` |
| 5 | `run.py --guard-only …` | 0 | `GUARD OK` |

## Other checks (run by VER)

- The 3 old question files match their pins (`questions.py:27-29`): `c7f29ed7…`, `7a5aee2b…`, `b8523729…`.
- The r9 files have 0 golds in test files across 175 questions, checked with `library.is_library_file`. There are no `alternates` keys.
- D2 check 8: `holder_mismatch=0 tie_ambiguous=0`. All 175 unit fields equal the innermost units-n holder.
- D2 check 9: 12 of 12 [C6] hashes for `shared/` and `swap-rerun/index/` match (`DESIGN-ONEINDEX.md:199-215`).
- `fixplan/index.py` and `questions.py` differ from [C6], as expected, because S1 and S2 changed them on purpose.
- 0 lab files that existed before CK-RED (2026-11-23, `GATES.md:6`) were modified after it. The sweep covered 8208 files using birth time and mtime.
- `run.py` makes 0 calls to `swaplab.baseline|against_old|steps`, `load_repo_units`, `apply_names`, `baseline_chunks` or `load_corpus`.
- The fixplan tests contain 0 `skip`, `xfail` or `importorskip` markers.

## Findings (all NOTE; 0 blockers)

- **F1 HIGH** — the run.py part-2 bar inputs are untested (`run.py:216`, `:229`, `:277`). Three mutants left 152 tests green (code-reviewer lane).
- **F2 MEDIUM** — the `test_signal` wiring in `gate_n` is never exercised (`index.py:172`). A mutant survived (code-reviewer lane).
- **F3 MEDIUM** — the guard checks 2 of 4 stamp fields, never `deps_sha256` or `repo_head` (`run.py:105-124`). Confirmed by VER. See OQ1.
- **F4 MEDIUM** — `--write-baselines` skips the 98/23/28 reproduce check (`rescore.py:135-144`). Confirmed by VER. No impact today.
- **F5 MEDIUM** — the bar's `questions` part hard-codes `manifest_ok` and `unread` (`run.py:283`).
- **F6 LOW** — `_check_frozen` has gaps, and its output opens with `"w"`, not `"x"` (`rescore.py:78-85`, `:147`).
- **F7 LOW** — questions.py and the index split lines differently on a lone `\r` (`questions.py:78`). 0 r9 gold files are affected.
- **F8 LOW** — malformed inputs crash instead of being refused (`questions.py:110`, `:164`, `:181`).
- **F9 LOW** — maintainability: a long `build` (`questions.py:171-246`), a stale test name (`test_questions.py:139`), a missing info line.
- **W2 WATCH** — the stamp covers 5 of at least 9 unit-pass inputs (`index.py:95-96`). QAD20 accepted this default.
- **W3 WATCH** — `guard-inputs/gate-n.json` was put together by hand, and the test-log check accepts any `N passed` line (`run.py:84-102`).

## Owner question

- **OQ1 — does "stops `BLOCKED not-fixed index` on a stamp mismatch" mean all four stamp fields?**
  - SOURCE-OF-TRUTH anchor: `codebase-intelligence.md:41` (QAD20). It names four stamp fields.
  - NON-AUTHORITATIVE anchor: `DESIGN-ONEINDEX.md:64` and `:74`. The guard "checks two things".
  - The code follows the approved design, so this is an ambiguous reading, not a proven divergence. It is reported and not resolved.
  - Default: keep the two checks. Corpus HEAD drift is still caught at run start by `E.pins()` (`engine.py:54-66`).
  - Recommendation: add `ix.load_units_n(...)` inside `run._index` (about 3 lines). That closes the deps-only gap.
  - blocking: no (for VER). The owner should rule on it before the CK-RUN go.

## Deviations

- FALLBACK:APPROACH `git diff`→file-list scope, because the lab is not a git repo and every fixplan file is new.
- FALLBACK:PATH: a hook denied the scratchpad paths for the reviewer reports, so both lanes wrote into `swap-rerun/.lane-reports/`. VER moved both files to the scratchpad and removed the folder.
- FALLBACK:PATH report→report + `p4-chunking/.lane-reports/PROOF-VER.md`, because `lane_report_cap_guard` caps this report at 8000 bytes. The hook allows proof side files only in that folder.
- No verification-ledger row was written, because FILES OWNED allows only this report.

## Files changed

| File | `wc -l` |
|---|---|
| `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/REPORT-VER.md` | 82 |
| `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/PROOF-VER.md` | 103 |

Sub-reports are in the session scratchpad: `review-code-reviewer.md` (COMMENT, F1-F9) and `review-architect.md` (WATCH, W1-W3).

NEXT: Owner rules on OQ1 (four stamp fields or two), then gives the CK-RUN go or asks for the F1/F2 tests first.
REPORT COMPLETE
