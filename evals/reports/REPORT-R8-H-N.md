# REPORT R8-H-N — phase GREEN

## 1. Result
- changed: `swap-rerun/r8/header_h.py` written (sha256 `edef08da…b036`); run folder `shared/data/runs/20261125-184640-p4-r8-h-n/`.
- verified: tests 9 + 1 passed; every step exit 0, including `judge-unseen-2` exit 0 and `report-2` exit 0.
- blocker: none; the pre-registered rule gives parts 1, 2 and 3 fails, parts 4 and 5 hold.
- next: the owner records the keep/drop decision for run H against the measured outcome below.

## 2. GREEN section
Step 6, re-judge after the owner restored the ruling (`RULING-R8-H-N.md` sha256 `58a33cb3…3570`, equal to the `dev-verdict.json` pin). Commands as before; new logs only.
- `judge --sets heldout,github,r10` → `<run>/judge-unseen-2.log`, `judge-unseen-2.log.exit` = `0`.
- `FLIPS heldout 0 []`, `FLIPS github 0 []`, `FLIPS r10 0 []`.
- `UNSEEN 105 fixes 10 losses 1 p 0.01171875` (information only). Fixes: `R6-tsx-01`, `R6-typescript-06`, `R10-python-09`, `R10-python-10`, `R10-tsx-03`, `R10-tsx-06`, `R10-tsx-07`, `R10-typescript-04`, `R10-typescript-07`, `R10-typescript-08`; loss: `R7-tsx-06`.
- `INFO heldout H 22/32 baselines-r9 main 22/32`; `INFO github H 22/33 baselines-r9 main 23/33`.
- `part 3: fails (one look: heldout 22/32 bar 20, github 22/33 bar 23, r10 28/40 bar 20; ties pass)`.
- `OUTCOME part1 fails part2 fails part3 fails part4 holds part5 holds label none info-only yes decision: owner`.
- `WROTE confirm.json sha256 9783b8fce1ebe8e5778a3307dfb006d8bbeeef17202cdab96315fbd0c59c4f51` (re-hashed at return: equal).
- `report` → `<run>/report-2.log` (258 lines, per-question table), `report-2.log.exit` = `0`; it reads `confirm.json` with the sha256 above.
- History: the first `judge-unseen.log` exited 1 with `BLOCKED read-once heldout: brief-changed` because the ruling was edited at 21:08:13; it was restored, and `judge-unseen.log` and `report.log` are kept.
- Core move (owner "move H"): `score-dev-2` was moved to cores 8-15 by the orchestrator while it ran. `score-unseen-1/2` ran with `CPUS=8-15`, and the return-time e2e test ran with `taskset -c 8-15`. Thread counts are unchanged.

Step exits (each log prints `HEADER_H sha256 edef08da…`): parity 0, build-1 0, build-2 0, score-dev-1 0, score-dev-2 0, score-unseen-1 0, score-unseen-2 0, judge-dev 0, judge-unseen 1, report 0.

Parity (`parity/parity-h.json` sha256 `c4f10ecb7bca988c0fe92d2b27c1d73dbfd83b99f43dd1a3643a51a4ce930abf`):
- `PARITY vectors 20047/20047 max-diff 0`; qv9 175/175, qv10 40/40, fused9 175/175, fused10 40/40, keys 215/215, ranked9 175/175, ranked10 40/40, hits9 175/175, hits10 40/40.
- `PARITY totals dev 80/100 heldout 20/32 github 23/33 r10 20/40`; `PARITY parity_ok True`; `NETWORK calls=0`.

Header rule, build-1 and build-2 (identical lines):
- `HEADER chartjs pieces 2385 already 240 headed 2145 crossing 6 after 2391`; excalidraw 10820/1946/8874/54/10874; flask 737/158/579/2/739; requests 479/79/400/2/481; zod 6769/599/6170/13/6782.
- `HEADER total pieces 21190 already 3022 headed 18168 crossing 77 after 21267`; `RECUT windows 154`.
- `HEADER-BODY unchanged 21113/21113 recut 154/154`.
- `GATE {"test_files_indexed": 0, "test_signal_failures": 0, "lost_library_lines": 0, "line_mismatch": 0, "gap18": 0}`.
- `OVER512 70`; `OVER512 multi-line 0`; `RECUT-ORACLE units 1250 windows 4272 equal 4272`.
- `TEXTS unique 20795 unchanged-from-N 3012`; `EMBED texts 20795 seeded 0 reused 0`; `EMBED-PARITY 3012/3012 max-diff 0`.
- `RUN-2 BUILD pieces.json equal True texts.json equal True vectors max-diff 0`.
- Index sha256: manifest `15a5c7aa…a984` (run 1 = run 2), pieces `64271f0a…1102`, header.json `c1e9582b…6cec`.

Dev line and verdict (written into this report before step 5; `dev-verdict.json` sha256 `bda8939c…00ba`, 20:48:39):
- `DEV N 80/100 H 80/100 fixes ['R4-javascript-17', 'R4-python-14', 'R4-tsx-04'] losses ['R4-typescript-01', 'R4-typescript-02', 'R4-typescript-03'] p 1.0`
- part 1: fails (3 counted fixes, 3 losses, p 1.0). part 2: fails (typescript 0/3). part 4: holds (dev run-2 flips 0). part 5: holds. label: none. decision: owner.
- At-risk (N→H hit5): `R4-python-12` true→true (recut); name-via-header `R4-python-03`, `-17`, `R4-typescript-17`, `R4-tsx-02` all true→true; plausible fix `R4-tsx-04` false→true; locale misses `R4-typescript-18`, `R5-typescript-01`, `R5-typescript-07` stay false.
- Expectation (pre-registered): part 1 expected to fail; it failed.
- Dev by language, N→H: javascript 24→25/28, python 23→24/25, tsx 11→12/20, typescript 22→19/27.
- `RECUT dev recut-in-top5 4 both-windows-in-top5 1 fixes 0 losses 0`; jina `cut 0` in every set.

Unseen totals. Run 1 equals run 2, with 0 flips; part 1 failed, so these are information only under the info-only clause.
- held-out 22/32 (N 20/32, bar 20): holds.
- GitHub 22/33 (N 23/33, bar 23): fails.
- r10 28/40 (N 20/40, bar 20): holds.
- `RECUT heldout 1/0/0/0`, `github 1/0/0/0`, `r10 5/0/0/0`.
- `PLAN new reranker pairs`: dev 5000 (×2); unseen 1600, 1650 and 2000 (×2); 20,500 in all. `NETWORK calls=0` in every model step.

Per-question table and per-language totals: `<run>/report-2.log` (columns as the brief requires plus `cause`).

P4 file times: `dev-verdict.json` 20:48:39, before `run-1/heldout` 20:54:05, `run-1/github` 20:58:17, `run-1/r10` 21:02:06 and `run-2/*` from 21:05:41.

Run-H folders ever created: only `20261125-184640-p4-r8-h-n` (last step `report-2`, exit 0).

## VERIFICATION (return time, exit codes)
- `test_header_h.py` (Limits command): rc 0, `9 passed in 0.08s`.
- `test_header_h_e2e.py` (16G scope): rc 0, `1 passed in 19.60s`.
- `test_score_r10.py`: rc 0, `13 passed in 0.32s` (start 13).
- `test_gte_e.py`: rc 0, `6 passed in 0.04s` (start 6).
- Both test files are equal to their RED sha256 (`c4d0f004…908f`, `3d286121…f392`).
- All 14 result, index and verdict files re-hashed at return time; each equals the sha256 its step printed.

Predicates:
- P1 holds (RED); P2 holds; P3 holds.
- P4 holds (step 6 holds after the re-judge, `judge-unseen-2.log.exit` 0).
- P5 holds: 0 flips in dev, held-out, GitHub and r10.
- P6 holds; P7 holds.

Declared:
- FALLBACK:TOOL codebase-memory→Read/rg (pre-declared, `LANE-R8-H-N.md:36`).
- FALLBACK:APPROACH: dry checks of the step helpers ran on real data in the scratchpad (no model, no run-folder writes) before launch.
- A shell edit of `header_h.py` was denied; all edits used Edit/Write.

Review mailbox: `tuicr review list` → `[]`, exit 0; 0 review comments.

The keep/drop decision stays the owner's; `reports/OUTCOME-R8-H-N.md` holds the owner's outcome lines.

NEXT: orchestrator closes run H with the owner's recorded outcome (`reports/OUTCOME-R8-H-N.md`).
REPORT COMPLETE
