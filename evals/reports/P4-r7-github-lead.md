# P4 round 7 lead check: 6r2 + I11 V1 on the 40 GitHub questions only

Status: done 2026-11-23. Section 2 was written first, before any check, score or gold line. Its sha256 (the block from its heading to its last line, `github-lead-scratch/sec2.txt`) was `cc66ce2a5a6279689c5f2a14b7a3c5bb5ff76a968cf5c4b64e87f83f9ea8dc83` when written (`logs/sec2.sha`). Every row's top 10 was locked in `results/orders.json` (sha256 `8a788b2414d309051ab4079c48d6ad15d3a53b7d2f5423d87f8f6ccdefd653de`) before the gold lines were loaded; the hash still matched after scoring. No app code, query file, run folder, `replay-scratch/` or `combined-scratch/` file was changed.

## 1. Summary

- **Lead-check flag: `LEAD HOLDS`**, but only just: 2 fixes against 1 loss, which is well inside noise.
- **GitHub strict span-hit@5:** 6d 28/40 → +6r2 28/40 → +I11 V1 (final) 29/40.
- **Fixes:** R7-javascript-03 and R7-typescript-10. **Loss:** R7-typescript-04. Sign test p = 1.
- **All of the change comes from I11 V1.** The 6r2 sibling step alone made 0 fixes and 0 losses here.
- **Next step:** treat this as "not disproved", not as proof; a ship decision needs a larger fresh question set.

## 2. Pre-registered variant (written before any check, score or gold line; never changed after)

Copied from the brief `qf-p4-r7-github-lead.md` "The one variant". Same rules as `P4-r7-combined.md` section 2 steps 1-2, on the GitHub 40 with the bge-gate first stage:

1. 6d order = saved GitHub run-1 `6d.json` order. Check: rescoring the run-1 GitHub 6-base 50 with plain text must rebuild it for 40/40.
2. Pool: 6r2 — the run-1 6-base 50, then every other window of the units of 6d's top 10, in the app's order. Ties stay stable over the run-1 6-base order.
3. Reranker input: I11 V1 for every pool window; sort by V1 score, stable over pool order.

No I6 and no I1.

Rows: 6d → +6r2 (plain text) → +I11 V1 (final). Metric: strict span-hit@5 with no alternates, everywhere.

Lead-check bar (owner-approved 2026-11-23): final row vs 6d, GitHub strict span-hit@5: more fixes than losses → `LEAD HOLDS`; equal (0 and 0 included) or fewer → `LEAD FAILS`; headroom 0-1 → `UNTESTABLE`.

## 3. Baseline check

All commands ran from `reports/github-lead-scratch/` with `P4/.venv-app/bin/python -I`, under `systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`.

| command | result | exit |
|---|---|---|
| `gh_step0.py` (`step0.out`) | 9/9 pinned code files match. GitHub file sha256 `b85237298afc…095e4` equals 6d.json and 6-base.json `github_sha256`. Chunk file `r4-chunks-line-windows+name.json` sha256 `f8868e262dbb769c…` matches; units fingerprint recomputed `1b01559272524e43…` matches; app HEAD `85d985a596b2` matches. From saved `span_ranks`: 6d 28/40, 6-base 24/40; sum of `span[lang]["all"]` hit5 = 28. 6d and 6-base hold the same 50 windows for 40/40. Run-2 6-base order equals run-1 for 40/40. 0 6-base windows missing from the rebuilt chunk ids. Ends `ALL OK []`. | 0 |
| `gh_step0.py` siblings | 450 sibling windows in total; 38/40 questions have at least one (R7-python-09 and R7-typescript-03 have 0). Per-question counts are in `step0.out`. | 0 |
| `ghlead.py devcheck` (`devcheck.out`) | The edited copies rebuild the saved dev 6r2 top 10 (`20261120-115839-p4-r6-6r2/run-1/6r2.json`) for 160/160 questions, 0 missing pairs. | 0 |
| `ghlead.py orders A` / `orders B` | Plain-text rescore of the run-1 GitHub 6-base 50 rebuilds the saved 6d order for 40/40 (whole 50, and top 10). Sibling sets from the rescored order equal those from the saved 6d order for 40/40. | 0 / 0 |

The GitHub question file's `identifier_rule` value: `bm25.shared_identifiers (round 5 rule), code = gold span lines; reported, never filtered on`. Results are not split by it.

## 4. Scoring

- **Script changes (copies only; originals untouched, their hashes in `copied-originals.sha256`):**
  - `common.py`: added `GH_RUN`, `GH_FILE`, `GH_SHA`, `gh_run()` and `gh_questions(gold=False)`; without `gold=True` it keeps only id, language, repo and question.
  - `lib.py`: GitHub question stubs (no gold) join `QBY` / `PART` as part `github`; `Env` also loads the `github` part of the bge-gate run-1 `6d.json` and `6-base.json`.
  - `run_combined.sh`: `cd` path changed to `github-lead-scratch/`.
  - New `gh_step0.py` (Step 0) and new `ghlead.py` (built from `combined.py`: steps 1-2 only, no I6 and no I1; merges both read-only caches). `cache.py`, `ideas.py`, `fp.py`, `score_need.py` are unchanged.
- **Fingerprint:** `70ee21e7ff95` (batch 4, ONNX memory pool off, 8 threads, max length 1024, pinned 6d model). The gate `fp.py` passed 9/9 before each scoring process (`fp.out`).
- **Caches read only:** `replay-scratch/scores-70ee21e7ff95.jsonl` (68,752 pairs) and `combined-scratch/scores-70ee21e7ff95.jsonl` (1,670 pairs), loaded with `fix=False`. They hold no GitHub pairs, as expected.
- **New pairs:** planned 4,808 over 40 questions before scoring (`plan.out`), inside the expected 4,000-5,000 and under the 8,000 stop. They are plain text and V1 text over the pool of 2,450 windows (2,000 6-base + 450 siblings); 62 windows had V1 text equal to plain text and reuse the plain score, and repeated texts are scored once. Written to `github-lead-scratch/scores-70ee21e7ff95.jsonl` with the replay header.
- **Time and memory:** 510.0 s reranker time for 4,808 pairs (budget 1 hour). Peak RSS 2.81 GB (main) and 2.37 GB (run 2), so both fit 16 GB. `network_calls` 0 in every log. Each scoring process wrote `.pid`, `PROGRESS` lines and `.exit` = 0. No crash, so no resume was needed.
- **Two-run check (a):** 10 evenly spaced questions (`round(i × 40 / 10)`), 1,137 pairs rescored into `scores-run2-70ee21e7ff95.jsonl` in 120.4 s. Max abs diff 0, 0 pairs missing: **PASS** (`cmp_run2.out`).
- **Two-run check (b):** all rows computed twice in two separate processes (`results/orders.json`, `results/orders-B.json`). Top 10 equal for 120/120 row-question pairs, 40/40 questions: **PASS** (`cmp_orders.out`). The two files differ only in their `tag` field.
- **One sample only:** the saved run-2 GitHub 6-base lists equal run-1 for 40/40, so this is one sample checked twice, not two agreeing runs.

## 5. Rows

GitHub strict span-hit@5, no alternates (`ghlead.py score`, `score.out`, `results/score.json`).

| row | GitHub span@5 | python | javascript | typescript | tsx | vs previous row | vs 6d |
|---|---|---|---|---|---|---|---|
| 6d | 28/40 | 10 | 8 | 6 | 4 | - | - |
| +6r2 | 28/40 | 10 | 8 | 6 | 4 | +0 / −0 | +0 / −0 |
| +I11 V1 (final) | 29/40 | 10 | 9 | 6 | 4 | +2 / −1 | +2 / −1 |

- **Final vs 6d by language:** python +0/−0; javascript +1 (R7-javascript-03)/−0; typescript +1 (R7-typescript-10)/−1 (R7-typescript-04); tsx +0/−0. Totals +2/−1, which add up.
- **Step credit:** +6r2 vs 6d: +0/−0, sign p 1. +I11 V1 vs +6r2: +2/−1, sign p 1. Final vs 6d: sign p 1.
- **Lead-check flag: `LEAD HOLDS`** (2 fixes > 1 loss, headroom 5).
- **Owner keep rule, for information only:** `FAIL: 2 fixes <6, 1 losses, 2 languages <3`.
- **Headroom:** 5 of the 12 6d misses have gold lines inside their pool: R7-javascript-03, R7-typescript-02, R7-typescript-10, R7-tsx-01, R7-tsx-03. The other 7 can never be fixed by this variant.
- **V1 effect:** V1 changed 2,388 of 2,450 pool windows (43-83 per question; all windows in 19 questions). Of 59 gold-holding pool windows, 0 go past the 1,024-token input cut, under plain text and under V1 alike.

## 6. Open doubts

- **40 questions is small.** A swing of ±2 is noise here; +2/−1 has sign-test p = 1.
- **One sample only.** Run-2 first-stage lists equal run-1, so the two-run checks prove the code is repeatable, not that the result is stable.
- **Little room to move.** Only 5 of 12 misses were reachable, and the variant fixed 2 of them.
- **6r2 did nothing on GitHub.** The sibling step gave 0 fixes here, so "6r2 + I11 V1" is in practice "I11 V1" on this set.
- **No artifact screen.** No fixed test checks whether the 2 fixes are real wins or label quirks (DEFER:gh-lead-artifact-screen, from the gap check).

REPORT COMPLETE
