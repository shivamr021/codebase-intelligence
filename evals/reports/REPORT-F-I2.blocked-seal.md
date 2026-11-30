# REPORT qf-p4-f-i2: `gate_n` over `library_files` with `test_signal`

STATUS: BLOCKER

BLOCKER: the owned file `swap-rerun/fixplan/index.py` is sealed by `script_seal`, so no edit was possible.

Header: files changed 0 / tests run 31 (P1: 16 selected, 2 failed, 14 passed; P2: 15 passed) / findings: 1 blocker, 0 high, 0 medium, 0 low.

## Result

- BLOCKER: every Edit to `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py` is denied by the `script_seal` PreToolUse hook.
- The hook says lane `qf-p4-f-i1` sealed the file when `REPORT-F-I1.md` ended `REPORT COMPLETE` on 2026-11-23.
- This brief's CARD line (`LANE-F-I2.md:9`) has no `thaw=` entry for this file, and no owner go to thaw it was found.
- P1 fails: two `test_xgate_` cases are red (exit 1); P2 holds (exit 0, 15 passed).
- The file is unchanged: 79 lines, sha256 `01539afd5728c0da21a6822deaf9f0cfde1d2cd93d0cb53d12a48bf4e9506901`.

Hook deny text (verbatim, opening):

```
PreToolUse:Edit hook error: script_seal: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py` is sealed. Lane `qf-p4-f-i1` wrote it, and its report `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/REPORT-F-I1.md` ended with REPORT COMPLETE on `2026-11-23`.
```

Root-cause attempts (EFFORT FLOOR):
1. Edit attempt: denied by `script_seal`. The cause is the seal, not the code.
2. A read-only `script_seal.py status` check, to see whether an open thaw already exists, was denied by the code-discovery hook (`BLOCKED: raw shell code discovery in indexed repo project="home-anshu0312-.local-share-mac_dotfiles"`). Per the contract, I did not retry it by another route.

## What the fix is (ready to apply after a thaw)

State found: free-line pieces already work. All 14 `test_lines_`/`test_gate_`/`test_xlist_` cases pass, because `build_row_n` runs `h_units` with `finalize_n` patched in (`index.py:70`). That means `held_lines` (`coverage.py:273`, `coverage.py:279`) sees whole-line text, and `between`/`sweep` pieces (`coverage.py:277`, `coverage.py:292`) are made only for lines no piece holds.

The only red part is `gate_n` (`index.py:75-79`). It calls `coverage.gate`, which counts every tracked file (`coverage.py:321`), so it gets 6 files and 14 lines where 3 and 8 are expected.

Proposed `gate_n`, replacing `index.py:75-79` (about 12 changed lines, far under the 200-line budget):

```python
def gate_n(root, pieces):
    """coverage.gate (coverage.py:316) over `library_files(root)` in place of every tracked file (coverage.py:321), so
    `nonblank` is the library-line count of record (PF:259); a file with a piece counts as chunked. Adds
    `test_signal`: library files the independent N3 check flags (a test-framework import, not allow-listed), and
    `ok`: 0 lost lines, `gap18` 0 and 0 `test_signal` hits. Drop kinds between and sweep first to check line-mismatch."""
    count, offsets = _tools()
    library = L.library_files(root)
    files = sorted({p["file"] for p in pieces})
    with C.mirror.patched(C, code_files=lambda _root: library):
        out = C.gate(root, {"chunks": pieces, "walked": files, "added": []}, offsets, count)
    out["test_signal"] = [rel for rel in library if not L.test_signal(rel, root)]
    out["ok"] = not sum(out["lost"].values()) and not out["gap18"] and not out["test_signal"]
    return out
```

Why this should be safe (reasoned, not yet run):
- `library.py` loads its own copy of `coverage.py` (`library.py:59-63`), so patching `C.code_files` does not change what `library_files` returns.
- `mirror.patched` on module `C` is already used the same way at `index.py:70`.
- The docstring at `index.py:4` should also say that `gate_n` counts over `library_files` and adds `test_signal` hits.

The library-line count of record (PF:259, expected 224,613) was not measured. It needs this `gate_n`, which could not be written.

## Per-file `file:line` and PATTERN-REF

- `swap-rerun/fixplan/index.py`: not changed (sealed).
- The proposed code keeps the PATTERN-REF shape from `swap-rerun/index/verdict.py:1-15`: a module docstring, `sys.dont_write_bytecode` (already at `index.py:9`), and the `SHARED` path import (already at `index.py:11-14`).
- New files: 0. Deviations from the PATTERN-REF: 0.

## Commands and exit codes (re-run at return time)

1. P1: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_index.py personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_integration.py -k 'test_lines_ or test_gate_ or test_xlist_ or test_xgate_'` exited 1 with `2 failed, 14 passed, 10 deselected in 1.03s`.
   - Failures: `test_xgate_counts_library_files_not_every_tracked_file[all-pieces]` and `[no-testing-py]`.
   - Both fail with `assert (6, 14, ...) == (3, 8, ...)`, where 6 is every tracked file and 3 is the library files.
2. P2: `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider personal/ai-feature-lab/p4-chunking/swap-rerun/coverage/coverage_test.py` exited 0 with `15 passed in 0.42s`.
3. `wc -l /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py` gave `79` (unchanged).
4. `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` exited 0 and printed `[]`.

Predicates:
- P1: not met (exit 1).
- P2: met (exit 0).
- P3: met; both commands were re-run at return time, with the exit codes above.
- P4: met; 0 files changed.

## Review mailbox

0 review comments: `tuicr review list` returned `[]`, so there are no sessions to read.

## Open questions

1. Should the owner thaw `index.py` for F-I2?
   - Default: yes. Add `thaw=/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/index.py` to the F-I2 card, give a go, then relaunch the lane to apply the code above.
   - blocking: yes
2. Should `gate_n` also count pieces on non-library files ("0 test files indexed", PF:355)?
   - Default: no. This brief does not ask for it, and `test_xlist_` already guards it at build time.
   - blocking: no

NEXT: Owner thaws `index.py` (`thaw=` on the F-I2 card plus a go), then relaunches F-I2 to apply the `gate_n` code above.
REPORT COMPLETE
