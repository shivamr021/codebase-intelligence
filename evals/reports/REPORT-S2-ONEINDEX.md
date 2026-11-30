# REPORT qf-p4-s2-oneindex — S2-ONEINDEX: `questions.py` reads units only from the one index

STATUS: DONE

Header: files-changed 1 (`swap-rerun/fixplan/questions.py`) / tests-run 147 (whole `fixplan` folder) + 15 (coverage suite) / findings-by-severity: 0 blocker, 0 high, 0 medium, 4 open questions (all `blocking: no`).

## Result
- `questions.py` now takes every unit from `index.load_units_n` through the new `--units-dir` option (default `swap-rerun/fixplan/index-n/`).
- A missing or stale units-n file is a refusal that writes nothing, using the loader's own text.
- KEEP re-derives its five unit fields from the shortest units-n holder and copies every other key and byte.
- `MANIFEST-r9.json` now records `index_sha256` and `units`; `--verify --manifest P --units-dir D` re-hashes both.
- All P1-P5 predicates hold on the final re-run (commands and exit codes below).

## Per-file changes (`/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/questions.py`)
- `questions.py:3-5` docstring: units come only from `index.load_units_n`; KEEP re-derives five unit fields (owner ruling (b) beats the old line 3-4 text).
- `questions.py:22-24`: `index.py` loaded by path as module `IX`, the same way `index.py:23-27` loads its own dependencies.
- `questions.py:46-47`: `units_n_path(units_dir, repo)` names the file `index.py:127-128` reads; used only to hash it.
- `questions.py:74`: `Build.unit_sha` holds repo → sha256 of each units-n file used.
- `questions.py:102-117` `derive()`: calls `IX.load_units_n(units_dir, repo, data/repo)`; a `ValueError` becomes `<id>: <loader text>` once per repo; the no-holder refusal now reads `no unit in units-n-<repo>.json holds …`; the shortest-holder tie rule is unchanged (`questions.py:118`).
- `questions.py:205-207` KEEP: `new = dict(rec)` then `b.derive(new, repo, *old_gold)`, so key order and every other byte stay as in the old record.
- `questions.py:246, 266-267`: `build` returns the hashes; `freeze` adds `index_sha256` (sha256 of `index.py`) and `units` (sorted repo → sha256) to the manifest.
- `questions.py:271-279` `verify(path, units_dir)`: re-hashes the r9 files, `index.py` against `index_sha256`, and each `units-n-<repo>.json` in `units_dir`.
- `questions.py:296-299`: `--units-dir` option; `--verify` passes it through.

## PATTERN-REF followed (`swap-rerun/fixplan/questions.py:236-254`, pre-change file)
- Manifest write: the new keys go into the same single `write_json(... MANIFEST ...)` call (`questions.py:266-267`), hashed with the same `sha()` helper.
- `--verify`: same output contract — `MANIFEST OK` / `MANIFEST MISMATCH`, one `<name>: want <h> got <sha|missing>` line per mismatch, exit 1 on any mismatch.
- Deviation 1: `verify` now builds a `name → (path, wanted hash)` map before the mismatch list, because it must cover three sources (r9 files, `index.py`, units-n files) instead of one folder.
- Deviation 2: a manifest without `index_sha256` now prints a mismatch for `index.py` (wanted `None`), because accepting it would let a pre-QAD20 manifest pass the new gate.

## Commands and exit codes (final re-run, after the last edit; no code change since)
Prefix P = `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan`

```
V1  P …/test_unit_source.py …/test_questions.py …/test_freeze_r9.py   exit=0   43 passed in 14.69s
V2  P …/test_units_n.py …/test_index.py                               exit=0   14 passed in 1.22s
V3  P …/test_integration.py -k test_xq_                               exit=0   9 passed, 5 deselected in 4.64s
V4  cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider personal/ai-feature-lab/p4-chunking/swap-rerun/coverage/coverage_test.py
                                                                      exit=0   15 passed in 0.45s
V5  P personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan -rfE     exit=1   38 failed, 109 passed in 20.78s
V6  wc -l personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/questions.py   317
P3  rg -n 'units-\{' personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/questions.py   exit=1 (0 matches)
P5  find /home/anshu0312/personal/ai-feature-lab/p4-chunking -newer <pre-edit copy of questions.py> -type f   → ./swap-rerun/fixplan/questions.py only
```

V5 red check: a script split the V5 output into its 38 failure sections; all 38 name a missing `fixplan/run.py` or `fixplan/rescore.py` (`No such file or directory`, `can't open file`, or `not built:`); 0 sections fail for another reason.

## Before / after counts, whole `fixplan` folder (before = same V5 command on the pre-edit file)
| test file | tests | failed before | failed after |
|---|---|---|---|
| test_unit_source.py | 7 | 7 | 0 |
| test_questions.py | 14 | 14 | 0 |
| test_freeze_r9.py | 22 | 22 | 0 |
| test_integration.py | 14 | 10 | 1 (`test_xbase_*`, needs `rescore.py`) |
| test_units_n.py | 2 | 0 | 0 |
| test_index.py | 12 | 0 | 0 |
| test_library.py | 17 | 0 | 0 |
| test_collapse.py | 22 | 0 | 0 |
| test_run.py | 23 | 23 | 23 (needs `run.py`) |
| test_rescore.py | 10 | 10 | 10 (needs `rescore.py`) |
| test_stale_guard.py | 4 | 4 | 4 (needs `run.py`) |
| **total** | **147** | **90 failed, 57 passed** | **38 failed, 109 passed** |

## Size
- `wc -l questions.py`: 291 → 317 (+26 lines, inside the ~30 target); 52 changed lines by `diff`, inside the ~200 budget.
- The units-n format stays owned by `index.py`; `questions.py` only names the file to hash it.

## Judgment cases left for the model pass
- 0 cases; every change has one checkable right answer.

## Review mailbox
- `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, exit 0: 0 review comments.

## Open questions
1. Manifest `units` keys are repo names (`excalidraw`), as `test_unit_source.py:115` demands, not file names as the brief's "name → sha256" might read. Default: repo names. blocking: no.
2. The units-n file is opened twice, once by the loader and once to hash it, so a file swapped between the two reads would record a hash of other bytes. Default: accept, since the files are write-once (`index.py:117`). blocking: no.
3. When a data checkout is not a git repo, `index.stamp` raises `CalledProcessError` (`index.py:97`, `check=True`), not `ValueError`, so `questions.py` crashes instead of refusing. Default: leave to the `index.py` owner; it is outside this lane's files. blocking: no.
4. `--verify` treats a manifest with no `index_sha256` as a mismatch (Deviation 2). Default: keep it strict, since no real r9 manifest exists yet. blocking: no.

NEXT: Run the S2b draft-data slice, then a real `questions.py --dry-run` against `index-n/` for Q3.
REPORT COMPLETE
