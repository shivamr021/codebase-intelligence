# REPORT CK-RUN — the one P4 fixed-index run

Lane CK-RUN, 2026-11-24, claude-sonnet-5-5, zero code changes. Gate: `GATES.md:8` holds `CK-RUN: GO 2026-11-24`.

| Aggregate | Value |
|---|---|
| Files changed | 1 (this report); 0 lab product files |
| Tests run | 0 (this lane runs the experiment; VER ran the tests) |
| Findings by severity | CRITICAL 0, HIGH 0, MEDIUM 0, LOW 0 |

## Verdict (verbatim)

`VERDICT NOT KEPT heldout (N=20 < base=21)`

Index stamp: `index_sha256` in `MANIFEST-r9.json` = `5d3c39be88ec812da856a821fdb7244f047e11dc58f6f93c90a56f9a21a2da23`; the guard's live value (sha256 of `index.py` now) = `5d3c39be88ec812da856a821fdb7244f047e11dc58f6f93c90a56f9a21a2da23`. Equal; `GUARD OK` printed.

## Run

- `run.sh <log> run.py --manifest …/MANIFEST-r9.json --test-log …/test-log-p1-p5.txt --gate …/gate-n.json --units-dir …/index-n --data …/shared/data --out …/runs/20261124-145210-p4-fixed-index`, in the background.
- `<log>.exit` = `0`; `wall 2018 s`; log in the session scratchpad (`ck-run.log`).
- Run folder: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/20261124-145210-p4-fixed-index/`.
- `BASELINES sha256 731b4a46af975e3383aff96ffc921519c28a2ae1e1d924515573a8adfa5904e4`; gold of dev, heldout, github = `frozen`.
- `EMBED texts 20047 seeded 19953 reused 0`; `GATE-N` pieces 21190.

## Bar, six parts (raw numbers re-derived from `result.json` `hits` by a scratchpad script; equal to the run's prints)

| # | Part | Raw numbers | Holds |
|---|---|---|---|
| 1 | Gate | test_files_indexed 0, test_signal_failures 0, lost_library_lines 0, line_mismatch 0, gap18 0 | yes |
| 2 | Questions | manifest_ok True, test_golds 0, unread 0 (last two hard-coded at `run.py:283`, VER F5) | yes |
| 3 | GitHub-r9 common | N=23, 6d*=23, of 33 common | yes |
| 4 | Dev-r9 common | N=80, 6d*=79, of 100; fixes=5, losses=4; `SIGN-TEST dev fixes=5 losses=4 p=1` | yes |
| 5 | Held-out-r9 common | N=20, 6d*=21, of 32; fixes=1, losses=2 | **NO** |
| 6 | Run 2, empty store | `RUN 2 flips 0 []`; same_texts True, same_fused True, seeded 0, reused 0, vector_max_diff 0.0, query_max_diff 0.0 | yes |

Failed part: 5, by 1 question. The raw numbers are copied for hand-check because the bar inputs are untested (`DEFER:P4-ver-f1-bar-tests`).

## Small-set caution (DEC q4, `DEC-p4-open-defaults.md:21-24`)

GitHub-r9 main is a small set; a 23 vs 23 tie on 33 questions is weak evidence. A top-up waits for a separate go (`DEFER:p4-gh-topup`).
Observation: `queries-r9-github.json` holds 33 questions, not the 34 the brief names. The run used the frozen file.

## Held-out, both ways (information only; ruling (b))

Read-only scratchpad script `heldout_both.py`; source `6d.json` `heldout.span_ranks` (hit = rank ≤ 5) and `questions-removed-r9.json`.

- Old method, all 40 held-out: 23 hits, 17 misses.
- Old method, the 8 removed: 1 hit, 7 misses.
- Old method, the 32 kept (old gold): 22 hits.
- New method N, the same 32 kept (r9 gold): 20 hits.
- 6d* rescored on r9 gold, 32 common: 21 hits (the bar baseline).

## Other prints (information only)

- N vs N-raw: dev 80 vs 81; held-out 20 vs 19; GitHub 23 vs 21.
- e* (`mixed-run`): dev e*=80, N=80 of 100; GitHub e*=22, N=23 of 33; held-out has no e* list.
- New questions: dev N=6 of 8; held-out N=2 of 2; GitHub 0 of 0.
- By language `[N, 6d*, n]`, held-out: javascript [7,7,9], python [9,9,9], tsx [1,1,6], typescript [3,4,8].
- Dev by language: javascript [24,25,28], python [23,23,25], tsx [11,12,20], typescript [22,19,27].
- GitHub by language: javascript [8,8,10], python [10,10,10], tsx [3,3,6], typescript [2,2,7].
- Widened ids: dev `R4-javascript-04` [N true, 6d* true], `R4-tsx-14` [N false, 6d* true]; held-out, GitHub none.
- Free-line pieces (between/sweep): chartjs 156/70, excalidraw 111/306, flask 2/8, requests 3/7, zod 37/757.
- Not printed by `run.py`: miss rate among removals (F-R) and top-5 owners of each loss.

## Verification

1. `<log>.exit` holds `0`; the verdict line is quoted above. Pass.
2. Run 2 flip count (bar part 6): `RUN 2 flips 0`. Pass.

## Deviations

- FALLBACK:TOOL codebase-memory→Read, pre-declared in the brief; used for `run.py`.
- The log sits in the scratchpad, not the run folder, because `run.py` refuses an existing `--out`.
- 0 BRIEF-WRONG stops. The `PF-I` excerpt source sha256 matched `INDEX.md`.

## Files changed

| File | `wc -l` |
|---|---|
| `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/REPORT-CK-RUN.md` | 85 |

Open question: re-read the 2 held-out losses before accepting `NOT KEPT`? Default: yes; blocking: no.

NEXT: Owner reviews the 2 held-out losses and 1 fix, then rules on re-reading them or accepting NOT KEPT.
REPORT COMPLETE
