# REPORT F-RUN1: run.py guard and bar (2026-11-24)

Files changed: 1 (`run.py`, new, 165 lines). Tests run: 22 passed, 5 deselected, 0 failures. Findings: 0 blocker, 0 high, 0 medium, 2 low (open questions below, both `blocking: no`).

## Result
- `run.py` did not exist before this lane; it is now created with `guard`, `bar` and `--guard-only`.
- All 22 selected rows (`test_run_guard_`, `test_run_bar_`, `test_guard_only_`) pass; 0 test files were edited.
- The guard checks four things in order: manifest hashes, the test log, the gate, and the one index (QAD20).
- The index check re-hashes `index.py` and re-runs `index.units_n`, then `units_fingerprint`; it never opens `units-<repo>.json`.
- `fresh_store` and the run steps (`main` without `--guard-only`) are part 2, lane F-RUN2; they are not built here.

## Per file
`/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/run.py`
- `run.py:1-7` module docstring naming the seam, modes and refusals.
- `run.py:43` `_manifest`: every file listed in `files`, named relative to the manifest, must exist and match its sha256; else `BLOCKED not-fixed manifest <name> ...`.
- `run.py:62` `_test_log`: the last non-blank line must match `run.py:25` (`N passed in Xs`, N > 0, only `passed`); else `BLOCKED not-fixed test-log ...`.
- `run.py:73` `_gate`: each of the five counts at `run.py:24` must be 0; else `BLOCKED not-fixed gate <key>=<value> ...`.
- `run.py:84` `_index`: manifest `index_sha256` equals sha256 of `index.py` now; for each repo in the manifest `units` map, `units-n-<repo>.json` matches its pin, and the fresh `units_fingerprint([(repo, {"units": index.units_n(data/<repo>, repo)})])` equals the file's `units_sha256`; else `BLOCKED not-fixed index ...`.
- `run.py:108` `guard`: runs the four checks; each refusal prints one line and raises `SystemExit(1)`.
- `run.py:116` `_fails` and `run.py:138` `bar`: the six parts of PF section I; prints `SIGN-TEST dev fixes= losses= p=` via `retrieval.sign_test`; returns `KEEP-CANDIDATE` or `NOT KEPT <part> (<why>); ...` naming every failed part, in bar order. A missing or malformed part counts as failed.
- `run.py:149` `main`: `--guard-only` prints `GUARD OK` and returns 0; without it, it prints `BLOCKED not-built run steps 2-7 (part 2, lane F-RUN2)` and returns 2.

PATTERN-REF lines followed (`swap-rerun/index/verdict.py:1-15`):
- `verdict.py:1-3` docstring shape → `run.py:1-7`.
- `verdict.py:8` `sys.dont_write_bytecode = True` → `run.py:16`.
- `verdict.py:9-11` `SHARED` path and `sys.path.append` → `run.py:18-20`.
- `verdict.py:12` `from retrieval import sign_test  # noqa: E402` → `run.py:21` (adds `units_fingerprint`, which the brief names).
- Deviation: `index.py` is loaded by path with `importlib` (`run.py:92-94`), not imported, because `verdict.py` has no local module load; the shape copies `index.py:23-27` `_load`, and the load is lazy so manifest, log and gate refusals never pay for the tokenizer.

## Commands and exit codes
- `printf '{"report": "%s"}' ".../REPORT-F-RUN1.md" > ".../p4-chunking/.lane-done-check.1ada318a-c347-49e8-bf6c-97d855b1a0e4"` → exit 0.
- `sha256sum .../reports/PROOF-P4-fixplan.md` → `180e5fbfe2a4e9a7725174893b50da633922ab44ad5739a54da55b3524ad91e1`, matching `excerpts/INDEX.md:3`; the excerpt `PF-I.L328-371.md` was read directly.
- VERIFICATION 1 / P1, fresh run at return time:
  `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_run.py personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_stale_guard.py -k 'test_run_guard_ or test_run_bar_ or test_guard_only_'`
  ```
  ......................                                                   [100%]
  22 passed, 5 deselected in 0.47s
  exit 0
  ```
- VERIFICATION 2 / P3: `wc -l swap-rerun/fixplan/run.py` → `165 swap-rerun/fixplan/run.py`, exit 0.
- P3 changed-file check: `fd -H -t f --changed-within "2026-11-24 13:56:30" -E '.venv*' -E '.lane-done-check*' .` in the lab → only `swap-rerun/fixplan/run.py`, exit 0. The lane's own `.lane-done-check.1ada318a-...` marker is the brief's required second action.
- `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0: 0 review sessions, 0 review comments.

## Open questions
1. Should a P1-P5 log whose summary also lists warnings (`41 passed, 2 warnings in 2.1s`) count as green?
   - default: no; the guard only accepts `N passed` and blocks anything else, which is the safe side.
   - blocking: no
2. Should `units-n-<repo>.json` matching its manifest `units` pin count as an `index` check rather than a `manifest` check?
   - default: `index`, because the file is the index stamp (DESIGN-ONEINDEX section C4); a mismatch prints `BLOCKED not-fixed index`.
   - blocking: no

0 BRIEF-WRONG stops. 0 deferrals. 0 FALLBACK declarations: every tool and source was used as the brief named.

NEXT: launch lane F-RUN2 to build `fresh_store` and the run steps on top of `run.py`.
REPORT COMPLETE
