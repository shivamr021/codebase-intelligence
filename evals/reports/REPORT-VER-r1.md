# REPORT qf-p4-ver: fixplan review with live proof (2026-11-24)

Header aggregates:
- Files changed: 1 (this report, which replaced a 6-line `STATUS: IN PROGRESS` stub written at 14:14:00), plus the brief-mandated marker `p4-chunking/.lane-done-check.7c87062d-0890-4226-b0cf-f59ffa28150d`.
- Tests run: 167 (152 fixplan suite, 15 `coverage_test.py`); 0 failures.
- Live commands: 4 of 5 exit 0; command 5 exits 2.
- Findings by severity: BRIEF-WRONG 1; CRITICAL 0; HIGH 0; MEDIUM 0; LOW 0 (review stopped before the code read).

VERDICT: BLOCK

## Summary

- The lane stopped under the brief's BRIEF-WRONG rule at live command 5.
- The brief's `run.py --guard-only` command has no arguments, but `run.py` requires five, by design.
- The code review round (`Skill("code-review")`, two agents) was not launched, so this is not a verdict on the code.
- The BLOCK comes from the unmet predicate P2, not from a regression found in the code.

## BRIEF-WRONG

BRIEF-WRONG `swap-rerun/fixplan/run.py:367-369` observed=`--guard-only` needs `--manifest`, `--test-log`, `--gate`, `--units-dir` and `--data` (all `required=True`); the brief's bare command exits 2.

Root-cause attempts (more than the 2 the effort floor asks for):
1. Ran the brief's command as written. It exited 2, and the last line was: `run.py: error: the following arguments are required: --manifest, --test-log, --gate, --units-dir, --data`.
2. Read the argument parser and the module docstring. `run.py:8` documents the usage as `--guard-only --manifest P --test-log P --gate P --units-dir P --data P  prints `GUARD OK``. `run.py:369` sets `required=True` on those five flags. So the code matches its own design, and the brief command is the part that is wrong.
3. Checked earlier lanes. `REPORT-F-RUN1.md:34` and `PROOF-F-RUN2.md:29` prove the guard only through pytest (`test_run.py`, `test_stale_guard.py`), never through the bare command. `PROOF-F-RUN2.md:39-40` shows `GUARD OK` printed only inside the fake-embedder test.

Source of the wrong command: `split-p4/tools/briefs.py:328` builds `{FX}/run.py --guard-only` with no paths.

I did not guess paths for the five flags, because the brief says never to work around a BRIEF-WRONG.

## Live proof (run 2026-11-24 about 14:14 +0530, in the background, from `/home/anshu0312`)

1. `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan`
   - exit 0; result line: `152 passed in 22.49s`
2. `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider personal/ai-feature-lab/p4-chunking/swap-rerun/coverage/coverage_test.py`
   - exit 0; result line: `15 passed in 0.38s`
3. `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/questions.py --verify --manifest personal/ai-feature-lab/p4-chunking/swap-rerun/questions/MANIFEST-r9.json`
   - exit 0; result line: `MANIFEST OK`
4. `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/rescore.py --reproduce --source personal/ai-feature-lab/p4-chunking/shared/data/runs/20261120-152608-p4-r7-m1-6d/run-1/6d.json`
   - exit 0; result line: `REPRODUCED dev=98 heldout=23 github=28`
5. `cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/run.py --guard-only`
   - exit 2; result line: `run.py: error: the following arguments are required: --manifest, --test-log, --gate, --units-dir, --data`

## Checks done before the stop

- The excerpt source `PROOF-P4-fixplan.md` has sha256 `180e5fbfe2a4e9a7725174893b50da633922ab44ad5739a54da55b3524ad91e1`, which matches `excerpts/INDEX.md`. No FALLBACK:SOURCE was needed.
- The excerpts `ADR-QAD19.L40.md`, `PF-A-build.L1-131.md`, `PF-B.L17-37.md` and `PF-I.L328-371.md` match their INDEX sha256 prefixes.
- `ADR-QAD19.L40.md` equals the anchor's line 40 byte for byte (both have sha256 `95a1649d9e60c694…`).
- I saw no conflict between the SOURCE-OF-TRUTH (`codebase-intelligence.md:40-41`) and the excerpts I read.
- Lab writes in this lane: 0 product files. `fd --changed-within 40min` lists only the `.lane-done-check.*` markers plus `run.py` and `run.sh`. Both of those were changed at 14:09 by lane F-RUN2, before this lane began at 14:14.

## Checks NOT done (stopped by the BRIEF-WRONG rule)

- The two-agent code review (`code-reviewer` + `architect`) of every `fixplan/` file and the r9 question files was not launched. Its status is `independent review unavailable`.
- The old question file pins, the mtime sweep against the CK-RED date, and the scan for 0 test golds in the r9 files were not run.
- DESIGN-ONEINDEX D2 checks 8-9 were not run: the r9 `unit_start`/`unit_end` against the units-n holders, and the [C6] sha256 list.

## Predicates (audit gate)

- P1: holds. This report has the line `VERDICT: BLOCK`.
- P2: FAILS. Command 5 exits 2 (see above).
- P3: holds. The only files written are this report and the brief-mandated marker. The line count from `wc -l` is in the final chat message.

## Open questions

- Which paths should `--manifest`, `--test-log`, `--gate`, `--units-dir` and `--data` take for the VER guard check? Default: the owner or the brief author fixes `briefs.py:328` and re-issues LANE-VER. blocking: yes.

NEXT: Fix the guard command in `split-p4/tools/briefs.py:328` to pass the five required flags, then re-launch lane VER.
REPORT COMPLETE
