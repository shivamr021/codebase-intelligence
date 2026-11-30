# REPORT F-RUN2: run.py part 2 and run.sh (2026-11-24)

Files changed: 2 (`run.py` extended from 165 to 384 lines; `run.sh` new, 31 lines). Tests run: 27 passed, 0 failures, 0 test files edited. Findings: 0 blocker, 0 high, 1 medium, 3 low (open questions, all `blocking: no`). Proof detail: `PROOF-F-RUN2.md` beside this file.

## Result
- All 27 tests in `test_run.py` and `test_stale_guard.py` pass, including the 5 that failed before this lane.
- `run.py` now runs PF section I steps 2-7 after the guard: baselines check, row N and its gate, embed, score N and N-raw, freeze, run 2 from a fresh store, and the bar.
- Row N comes only from `index.build_row_n` and `index.gate_n`; the forbidden-name `rg` gives 0 hits.
- The fake-embedder run passed with a garbage `units-tiny.json` beside the data and printed every step through `VERDICT`.
- The real run was not started; the scratch checks on real inputs called no model.

## Per file
`/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/run.py` (full detail: `PROOF-F-RUN2.md`)
- `run.py:168` `fresh_store`: stops with `BLOCKED store-not-empty` on a path that exists; otherwise it returns an empty, unseeded `Vectors`.
- `run.py:183` `_meta`, `run.py:192` `_baselines` (step 2), `run.py:206` `_row_n` (step 3, gate with free-line pieces off for `line_mismatch`), and `run.py:222` `_questions`.
- `run.py:236` `_score` (step 5), `run.py:248` `_run2` (step 6b, fresh store, tolerances 1e-5 and 1e-4), and `run.py:344-360` (embed and freeze).
- `run.py:280` `_parts` (six bar parts), `run.py:301` `_info` (information only), and `run.py:322` `_run` with `run.py:365` `main`.

`/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/run.sh`
- `run.sh:1-31` copies `swap-rerun/coverage/run.sh:1-31` line for line. Only `here=$P4/swap-rerun/fixplan` (`run.sh:7`) and the comment (`run.sh:2-4`) differ.

PATTERN-REF lines followed
- `run.sh` follows `swap-rerun/coverage/run.sh:1-31`, with 0 deviations beyond the path and the comment.
- `run.py` follows `swap-rerun/index/verdict.py:1-15`:
  - `verdict.py:1-3` → `run.py:1-12`;
  - `verdict.py:8` → `run.py:16`;
  - `verdict.py:9-11` → `run.py:18-20`;
  - `verdict.py:12` → `run.py:21-22`.
- Deviation 1: `run.py:21` adds `import retrieval as R`, so the test's model-boundary fake applies at call time (`test_stale_guard.py:111`).
- Deviation 2: `_load` (`run.py:40`) loads local modules by path, copying `index.py:23-27`; `verdict.py` loads no local module.
- Deviation 3: `run.py:176` uses `object.__new__(C.Vectors)`, because `Vectors.__init__` seeds from R/freeze (`coverage.py:393-396`) and `coverage.py` is read-only.

## Commands and exit codes
- Second action `printf ... > .../.lane-done-check.3e98f8d9-8004-44c1-ac87-3acadc504c53` → exit 0.
- `sha256sum .../PROOF-P4-fixplan.md` matches `excerpts/INDEX.md:3`; the excerpt was read directly.
- VERIFICATION 1 / P1 (full command in `PROOF-F-RUN2.md`) → `27 passed in 1.19s`, exit 0.
- VERIFICATION 2 / P3: `wc -l run.py run.sh` → `384`, `31`, `415 total`, exit 0.
- P3: `fd -H -t f --changed-within 90min -E '.venv*' .` → only the two owned files plus `.lane-done-check` markers, exit 0.
- `rg -n "load_repo_units|apply_names|baseline_chunks|load_corpus|swaplab|units-\{" run.py` → 0 hits, exit 1.
- `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0: 0 review comments.

## Findings
- MEDIUM, diff budget exceeded: about 235 changed lines in `run.py` plus 31 in `run.sh`, against a budget of about 200.
  - I did not project the breach before writing, so I did not stop and propose slices first.
  - Proposed review slices: (1) `run.py:168-234`; (2) `run.py:236-278`; (3) `run.py:280-382` plus `run.sh`.
- 0 BRIEF-WRONG stops, 0 deferrals.
- `FALLBACK:TOOL codebase-memory→Read/rg` for `swap-rerun/`, pre-declared in the brief because it is not indexed.
- I did not write a verification-ledger row, because the brief limits writes to the owned files plus the report.

## Open questions
1. The common sets hold 33 GitHub and 32 held-out questions, against the plan's 34 and 34.
   - default: use the frozen manifest's counts, as PF I says.
   - blocking: no
2. `questions.unread` is set to 0 because `questions.py:305` refuses to freeze any changed question without a second read.
   - default: keep that.
   - blocking: no
3. A crashed run cannot resume into the same `--out` folder (`BLOCKED out-exists`).
   - default: start a new folder.
   - blocking: no

NEXT: owner reviews `run.py:168-382` in the three slices above, then gives a go for the real run through `run.sh`.
REPORT COMPLETE
