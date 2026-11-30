# REPORT F-R — P5 re-scorer `rescore.py` and `baselines-r9.json`

Header: files-changed 2 (both owned, both new) / tests-run 11 passed, 0 failed (13 deselected) / findings-by-severity: 0 blocker, 0 major, 0 minor; 2 open questions, both non-blocking.
Verbatim proof: `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/PROOF-F-R.md`.

## Result

- `rescore.py` re-scores the saved `ranked` lists of M1 run 1 exactly as saved, with no model and no index.
- The live reproduce printed `REPRODUCED dev=98 heldout=23 github=28` in two separate runs that matched.
- `--write-baselines` ran once against the frozen r9 gold and wrote `baselines-r9.json`.
- The baselines are `BASELINE dev=79 heldout=21 github=23` with `collapse_top` on, and `RAW dev=80 heldout=21 github=24` on the raw top 5.
- `baselines-r9.json` sha256 is `731b4a46af975e3383aff96ffc921519c28a2ae1e1d924515573a8adfa5904e4`; the printed hash matches the bytes on disk.
- Miss rate among removals compared with the whole set (DEC q6): dev 4/20 against 22/120, held-out 7/8 against 17/40, GitHub 3/7 against 12/40.
- Held-out removals lean heavily toward 6d misses. This repeats the PF S7 warning (PROOF-P4-fixplan.md:398) and is reported for information only.
- No row N score existed when the baselines were written. An `fd` search of `swap-rerun` found no run output under `fixplan/` except `index-n/`.

## Per-file evidence

### `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/rescore.py` (new, 161 lines)
- `rescore.py:47-53` `load_source`: accepts only a path ending `20261120-152608-p4-r7-m1-6d/run-1/6d.json` whose file says `"run": 1, "step": "6d"`. Anything else prints `BLOCKED source`.
- `rescore.py:56-59` `hit`: strict span-hit@5 through `retrieval.span_hit` (shared/retrieval.py:891, which reaches 183-185 and 136-139). There is no re-sort and no alternates. With collapse on, it scores the `collapse_top` top 5 (collapse.py:22).
- `rescore.py:66-75` `reproduce`: compares each set's hits with the sum of `<set>.span.<lang>.all.hit5`. A mismatch, or a gold id with no saved list, prints `BLOCKED <set>`.
- `rescore.py:78-85` `_check_frozen`: a gold file in `swap-rerun/questions/` must match its MANIFEST-r9 sha256, otherwise it prints `BLOCKED gold <name>`. The real run passed this check.
- `rescore.py:88-104` `baselines`: `-r9` ids get `"n/a"` and are never counted. Other ids are scored with collapse into `main`, and are also counted raw. Widened ids are also copied into the `widened` table.
- `rescore.py:107-117` `removal_misses`: for each set, counts 6d misses (old gold, strict raw top 5) among the removed ids, against all misses in the set.
- `rescore.py:142-143`: refuses to overwrite an existing `--out` file, which enforces "run `--write-baselines` once".
- `rescore.py:145-153`: writes the source and gold paths with their sha256, plus `sets`. It prints the `BASELINE`, `RAW`, `REMOVALS` and `sha256` lines.

PATTERN-REF followed (`swap-rerun/index/verdict.py:1-15`):
- verdict.py:1-3 module docstring → rescore.py:1-5.
- verdict.py:8 `sys.dont_write_bytecode = True` → rescore.py:12.
- verdict.py:9-12 `SHARED` realpath, guarded `sys.path.append`, `from retrieval import ...  # noqa: E402` → rescore.py:14-19.

Deviations from PATTERN-REF:
- rescore.py:16-18 also adds `HERE` to `sys.path`. Reason: the brief requires `collapse_top` from the sibling `collapse.py`.
- rescore.py:120-157 adds an argparse CLI, which verdict.py does not have. Reason: seam S-RES is a CLI (OWNERSHIP-MAP.md:19, test_rescore.py:4-10).

### `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/baselines-r9.json` (new, 219 lines)
- Written by the single real `--write-baselines` run.
- dev has 108 ids: 8 `n/a`, 79 hits, and widened `{"R4-javascript-04": true, "R4-tsx-14": true}`.
- held-out has 34 ids: 2 `n/a` and 21 hits. GitHub has 33 ids: 0 `n/a` and 23 hits.

## Commands and exit codes (re-run at return time; full output in PROOF-F-R.md)

| # | Command | Exit | Key output |
|---|---------|------|------------|
| P1 | `pytest ... test_rescore.py test_integration.py -k 'test_rescore_ or test_xbase_'` (VERIFICATION 1, verbatim in proof) | 0 | `11 passed, 13 deselected in 0.25s` |
| P2 run 1 | `rescore.py --reproduce --source .../20261120-152608-p4-r7-m1-6d/run-1/6d.json` | 0 | `REPRODUCED dev=98 heldout=23 github=28` |
| P2 run 2 | same command | 0 | `REPRODUCED dev=98 heldout=23 github=28` |
| write | `rescore.py --write-baselines --source .../run-1/6d.json` (ran once) | 0 | `sha256 731b4a46...04e4` |
| P4 | `rg -n "units-\|load_repo_units\|apply_names\|baseline_chunks" rescore.py` | 1 | 0 hits |
| wc | `wc -l rescore.py baselines-r9.json` | 0 | 161 and 219 lines |
| mailbox | `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` | 0 | `[]`, so 0 review comments |

Only the two owned files changed at or after this lane's start marker (02:55:55). The other file this lane wrote is the brief-mandated `.lane-done-check.<session>` marker.

Predicates: P1, P2, P3 and P4 all hold at return time.

Fallbacks: `FALLBACK:TOOL codebase-memory→Read/rg because swap-rerun/ is not indexed` (pre-declared in the brief). `shared/retrieval.py` was read through the graph.

## Open questions

1. Which gold and which top 5 does the removal miss rate use?
   - default: the old gold for each removed id, scored strict on the raw saved top 5 (the 6d result), with the whole old set as the denominator. This matches PF S7 (PROOF-P4-fixplan.md:398).
   - blocking: no
2. The GitHub main set has 33 questions, but DEC q4 says 34.
   - default: score the frozen file as it is (40 minus 7 removals). Its sha256 matches MANIFEST-r9.json:5, and freezing belongs to another lane.
   - blocking: no

## Findings

0 findings.

NEXT: Owner reviews the held-out removal miss rate (7/8 against 17/40) before any row N score is run.
REPORT COMPLETE
