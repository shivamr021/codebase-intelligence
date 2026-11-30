# REPORT qf-proto-p4-r6-code

STATUS: IN PROGRESS. Setup done; gate running.

## 0. Experiment proposal (written before the first measured run)

- File: `shared/data/runs/20261119-182448-p4-r6-code-proposal/PROPOSAL.md`, tier 0 (probe). Approval: the owner's go of 2026-11-19 on this brief.
- Hypothesis: at least one code model beats bge `hybrid` (88/120 strict span-hit@5). Null: no model passes QAD19, so every verdict is "keep bge-small".
- QAD19, word for word, fixed before the first run: "A model is proposed only if, on strict span-hit@5 over the 120 frozen queries, its `hybrid` beats the bge `hybrid` in both runs and in at least 3 of 4 languages, the per-question flip table passes a two-sided sign test at p < 0.0167 (0.05 split over three models), and on the 40 held-out queries it scores at least as many hits. Held-out is scored only after the 120-set verdict is written in section 0; no tuning after. Otherwise "keep bge-small". A model stopped by the time or memory cap is a `BLOCKED` row with no verdict, never "keep bge-small". Model changes ship last (owner): a "propose" is a measurement, not a ship decision."
- Gates: `new_run_dir.py --base shared/data/runs --label p4-r6-code-<x>` exit 0 for 5 folders (`proposal`, `bge`, `jina-v2-base-code`, `coderankembed`, `jina-code-0-5b`); `stimulus_diff.py --manifest …-proposal/manifest.json` exit 0, `GATE PASS`, 13 channels, only `vectors` differs.
- Time cap pre-check (200 passages each, 3 in parallel, 8 threads): 14.5 s, 30.2 s, 52.5 s, so the projections are about 17, 35 and 61 minutes. All are under 3 hours.

### 120-set verdict (written before any held-out scoring)

(pending)
