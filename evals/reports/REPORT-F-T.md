# REPORT F-T: S-LIB `library.py` (N1 `is_library_file`, N3 `test_signal`, `library_files`)

Header: files-changed 1 (`swap-rerun/fixplan/library.py`, new, 76 lines) / tests-run 17 (`test_library.py`) / findings-by-severity: 0 critical, 0 high, 0 medium, 0 low.

## Result
- `library.py` built; `test_library.py` 17 passed, exit 0.
- Rules R1-R8 in `is_library_file`; `test_signal` never calls it (tested by row 50).
- Corpus run: 1,015 library files (matches PF-G); 0 `test_signal` failures over all five repos.
- Non-blank library lines by my count: 224,614. PF-G says 224,613 (off by 1); see open question 1.
- R8 scan: 0 extra files beyond the PF-G list (below).

## Per-file lines
- `swap-rerun/fixplan/library.py:1-76`. R1 at :45 (copy of app `walker.py:97-113`), R2-R8 at :46-:55, `library_files` :66, `test_signal` :70.
- PATTERN-REF `swap-rerun/index/verdict.py:1-15` followed: module docstring (:1-4), `sys.dont_write_bytecode = True` (:12), path constant from `__file__` (:13).
- Deviation 1: no `SHARED`/`retrieval` import; this module needs no shared code.
- Deviation 2: R1 is inlined, not imported from the app walker. Reason: loading the walker needs app config and env; the inline copy is pinned by `test_library_r1_app_tests_are_never_library` (393 files vs the real walker).
- FALLBACK:TOOL codebase-memory→Read/rg for `swap-rerun/` and corpus checkouts (pre-declared); the app walker was found with `search_graph`, then Read.
- Brief said "read `library.py` first"; it did not exist (this lane creates it). Not a contradiction: it is a new deliverable.
- Excerpt rule: `sha256sum` of `PROOF-P4-fixplan.md` = `c278c790fbeb460ada25e1eff8f6f62d5c7b7ffca66eb36196e29cc86c0b9d47`, matches `INDEX.md`; excerpt used as is.

## R8 scan (every corpus repo's test configs)
- Configs found: chartjs `karma.conf.cjs`; zod `vitest.config.ts`, `vitest.compile.config.ts`, `vitest.root.mjs`, `packages/{docs,mini,resolution,zod}/vitest.config.ts`; excalidraw `vitest.config.mts`; requests and flask 0.
- zod `vitest.config.ts:22` and `vitest.root.mjs:20`: `scripts/fail-on-console.ts` (already in R8).
- zod `vitest.compile.config.ts:29`: `scripts/fail-on-console.ts`, `scripts/enable-compile.ts` (already in R8).
- excalidraw `vitest.config.mts:82`: `./setupTests.ts` (already a test by R5).
- chartjs `karma.conf.cjs:103,108`: `test/fixtures/**`, `test/index.js` (already tests by R2).
- Extra files beyond PF-G R8: 0.
- Test-import scan: only the `test_signal` gate over all 1,015 library files (0 failures); no separate by-path-load scan was done.

## Commands and exit codes
- `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_library.py` → exit 0, `17 passed in 0.14s` (re-run at return time).
- Corpus counts script (`python -I`, `library_files` + `test_signal` per repo) → exit 0: requests 22, flask 35, chartjs 106, zod 286, excalidraw 566 = 1,015.
- `wc -l swap-rerun/fixplan/library.py` → 76.
- `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → exit 0, `[]`. 0 review comments.

## P1-P3
- P1 holds (exit 0, `passed`). P2 holds (commands above re-run). P3: I created only `library.py`; other newer files in `fixplan/` (`collapse.py`, other tests) belong to parallel lanes, not me.

## Open questions
1. Library non-blank lines: 224,614 by my count vs 224,613 in PF-G. Default: the build gate's `coverage.read_lines` recount is the number of record (PF-G:33). blocking: no.

NEXT: run the build gate recount over `library_files` and compare with 224,613.
REPORT COMPLETE
