# REPORT R8-A-N — phase GREEN
Proof side file: `reports/PROOF-R8-A-N.md` (log lines copied exactly, every sha256, return-time test runs, the full 205-row table).

## 1. Result
- changed: `swap-rerun/r8/merge_a.py` (sha256 `77be6ef1…`), and run folder `shared/data/runs/20261125-183854-p4-r8-a-n/`.
- verified: parity passed 175/175 and 40/40; 0 flips in every set; all 10 step exits are 0.
- outcome: dev 80/100 with 0 fixes and 0 losses; parts 1 and 2 fail; label none.
- next: the owner decides keep or drop for run A; this report decides nothing.

## 2. GREEN section
Code:
- `merge_a.py` = the RED draft (`drafts/merge_a.draft.txt`, `7c8e660d…`) plus the 3 edits planned in `REPORT-R8-A-N-SEAL-STOP.md`. None was chosen from a score:
  - the body header comes from `R.name_header` (`merge_a.py:185-187`);
  - the `cause`/`WIDTH` definitions (`merge_a.py:70-73`), with a `targets` list in `merge.json` (`merge_a.py:284-286`);
  - `INDEX … lost` stops a repo only when A loses more points than N (`merge_a.py:502-512`).
- The test files did not change: `test_merge_a.py` `d432963f…` and `test_merge_a_e2e.py` `4514ed6d…` equal their RED-end values.

Parity: `parity_ok True`, `parity-a.json` `f1db779b…`.
- vectors 20047/20047 (max-diff 0); query vectors, fused, ranked and hits 175/175 (r9) and 40/40 (r10); jina keys 215/215.
- totals: dev 80, held-out 20, GitHub 23, r10 20.

Merge counts:
- `PIECES total before 21190 tiny 1515 merged 1489 no-fit 18 after 19701` (8 no-fit, 10 no-neighbour).
- 1489 merges is within the bounds 1..2735.
- Per repo, merged/tiny: chartjs 231/236, excalidraw 435/451, flask 16/17, requests 9/9, zod 798/802.
- `merge.json` by kind, largest first: `sweep->unit` 977, `between->method` 225, `sweep->sweep` 137, `between->unit` 47.
- `NEW-OVERLAP total merges 54 pieces 55` (information only). `lost 0` in every repo, for both N and A.

Gate, cap, embed, run 2:
- The gate shows all 5 counts at 0 for 19701 pieces.
- `CAP merged pieces 1263 all <= 512 tokens, read_end_line == end_line`.
- `EMBED texts 19310 seeded 0 reused 0`; `EMBED-PARITY 18063/18063 max-diff 0`.
- `RUN 2 build pieces/texts byte-equal True vector max-diff 0`.

Dev line and verdict, as written into this report before step 5:
- `DEV run A 80/100 (N 80/100) counted fixes 0 losses 0 p 1.0 fix ids [] loss ids []`.
- part 1 fails (p 1.0); part 2 fails (0 counted fixes in any language); part 4 holds (0 flips); part 5 holds.
- Label: none. `decision: owner`.

Unseen sets (info-only clause: part 1 failed):
- `part 3: holds (one look: heldout 21/32 bar 20, github 23/33 bar 23, r10 20/40 bar 20; ties pass)`.
- `UNSEEN 105 fixes 1 losses 0 p 1.0`. The one fix is `R6-typescript-06` (held-out, typescript), cause `collapse`.
- `OUTCOME part1 fails part2 fails part3 holds part4 holds part5 holds label none info-only yes decision: owner`.

Totals (run 1 = run 2), N → A:
| set | N | A | A by language |
|---|---|---|---|
| dev | 80/100 | 80/100 | js 24/28, py 23/25, tsx 11/20, ts 22/27 |
| heldout | 20/32 | 21/32 | js 7/9, py 9/9, tsx 1/6, ts 4/8 (N ts 3/8) |
| github | 23/33 | 23/33 | js 8/10, py 10/10, tsx 3/6, ts 2/7 |
| r10 | 20/40 | 20/40 | js 4/5, py 8/16, tsx 3/7, ts 5/12 |

Fixes, losses and flips:
- dev has 0 fixes and 0 losses.
- The unseen sets have 1 fix (`R6-typescript-06`) and 0 losses.
- Flips are 0 in dev, held-out, GitHub and r10; the jina caches of run 1 and run 2 are byte-equal.

At-risk: all 5 listed in `at-risk.json` held.
- They are dev `R5-javascript-06`, GitHub `R7-javascript-01`, `R7-javascript-10` and `R7-typescript-03`, and r10 `R10-python-04`.
- `R7-javascript-01` is the unseen at-risk hit named in the brief.

WIDTH (information only):
- merged pieces in the top 5: dev 9, held-out 2, GitHub 9, r10 5;
- fixes that hit only on absorbed lines: 0;
- fixes whose hitting piece is unchanged: 1 (held-out).

Expectation (written before the run): part 1 was expected to fail with dev reach about 1. Measured: 0 dev fixes, so part 1 failed.

Order (P4):
- `dev-verdict.json` was written at 20:12:06.52; the first unseen file appeared at 20:22:37.80.
- Only one run-A folder was ever created, and its last step (`report`) exited 0.

## 3. VERIFICATION (re-run at return time)
1. `test_merge_a.py` `9 passed` rc=0; `test_merge_a_e2e.py` `1 passed` rc=0.
2. `test_score_r10.py` `13 passed` and `test_gte_e.py` `6 passed`, rc=0 at the start of GREEN and again at return.
3. `parity-a.json` re-read: `parity_ok True` with every count above.
4. All 10 `<log>.exit` files are `0`.
   - `NETWORK calls=0` appears in all 7 model steps.
   - PLAN shows 10,250 pairs per run, 20,500 in all.
   - `merge_a.py` `77be6ef1…` is the same in all 10 logs.
5. Every listed sha256 re-hashed equal to the value its step printed (list in PROOF).
- Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` → `[]`, rc 0; 0 review comments.
- Audit: P1-P7 all hold. Owner questions: none new.

NEXT: owner reads this report and decides keep or drop for run A.
REPORT COMPLETE
