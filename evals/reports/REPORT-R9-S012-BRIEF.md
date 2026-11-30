# REPORT R9-S012-BRIEF

## 1. Result
- changed: wrote `split-p4/LANE-R9-S012.md` (sha256 `569e23db…1611`), the stage 0-2 brief with 10 planned tests.
- verified: `brief_preflight.py` on it exits 0; the plan's 30/1,193/1.23M recount equals option (c) exactly.
- blocker: the plan's "6 H dev misses" is wrong: H has 20 dev misses, so short-list composition is owner question OQ0.
- next: orchestrator asks the owner OQ0 and OQ1, writes `reports/RULING-R9-S012.md`, then edits the pending lines.

All counts were read-only stdin Python runs (`.venv-app/bin/python -I -B`, exit 0) on H's saved files. No model was loaded. The only model file read was the jina `tokenizer.json`, after checking its sha256 `3a56def2…2a20`. CLI flags came from the local `claude --help` (no model call).
FALLBACK:TOOL codebase-memory→Read/rg for `swap-rerun/`, `code-models/` and `shared/rerank.py`, pre-declared because those folders are not indexed.
FALLBACK:APPROACH scratch files→stdin heredocs because this lane writes only the brief and the report.
FALLBACK:APPROACH one report→report plus `reports/PROOF-R9-S012-BRIEF.md` because the report cap hook (8000 bytes) refused the full report; proof moved there, no finding dropped.

## 2. Pins table
| item | pinned at `LANE-R9-S012.md` | evidence |
|---|---|---|
| 1 freeze | OQ0 `:20-26`, S0-F `:59-63` | `H/run-1/dev/result.json` `first_hit_rank`; scores in fused order `engine.py:200-214` |
| 2 cache | S0-K `:64-70` | the BRIEF item 2 rules; torn-line trap `LANE-R8-H-N.md:112` |
| 3 Haiku | S0-H `:71-79` | `PLAN-R9-STAGES.md:12`; `claude --help` flags |
| 4 near-tie | OQ1 `:27-35`, S1 `:80-82` | `collapse.py:17-29`; `rerank.py:15` |
| 5 reranker summary | S2 `:83-88` | `engine.py:195-219`; `wrapper_r7.py:63`; `rerank.py:101-122` |
| 6 screen | Judging `:95-98` | `PLAN-R9-STAGES.md:27-28`; `RULING-R9-PLAN.md:5-6,12` |
| 7 determinism | `:99` | `score_r10.py:171-182` |
| 8 parity | S0-P `:89-91` | frozen recount 100/100 |
| 9 speed | `:92-94`, OQ2 `:37` | `engine.py:205-206,216`; `H/score-dev-1.log` |
| 10 seams | `:122-131`, `:144-160` | `LANE-R8-H-N.md:94-103` |
| 11 report words | P7 `:209`, `:224` | `LANE-R8-H-N.md:217,234` |

## 3. Test Rigor Check
The full table is at `reports/PROOF-R9-S012-BRIEF.md` (Test Rigor Check and mutation table). In short, each test has hand literals that a build which always does, or never does, the thing fails:
- near-tie: 3 hand lists with literal kept ids; edge bound: binary-exact literals at and above the bound.
- join: real jina cache text sha256 per pair; screen: 4 worked cases including 0/0.
- jina limit: real tokenizer, 1024 vs 1025; cache miss and live call: tripwires and a PATH marker.
- leak: planted canary strings; H folder and old cache: rc 2 or refusal before `E.start`, bytes unchanged.
Gap: no test checks directly that the cache key changes with the model id; the coder lane must show that mutation caught or report the gap.

## 4. Group counts
- Middle 3: near-tie rule on a hand pair, summary join into the jina input, screen verdict on hand rows.
- Edges 3: pieces exactly at the near-tie bound, a joined text past jina's limit, a cache miss during scoring.
- Bad 4: a write into H's folder, the summarizer seeing a question or gold, a live Haiku call in scoring, an old jina cache reused.

## 5. Owner questions
- OQ0 (blocking: yes), the short list. Recommend (b), all 20 H misses plus the 24 near-misses, because a written rule picks no ids by hand.
- OQ1 (blocking: yes), what counts as near-tied. Recommend (b), a gap of at most 5% of the question's score range, because it stays fair when stage 2 shifts scores.
- OQ2 (blocking: no), speed. H's reranker already takes about 17.6 s per question; the stage 5 brief must define the 3 s gate.
- OQ3 (blocking: no), cache location. Recommend `shared/data/summaries/r9-haiku/` so later stages reuse it and nothing is regenerated.
- The lane also stops after timing 20 Haiku calls, so the owner sees the usage before more than 1,100 further calls.

## 6. Re-counts vs the plan
- "6 lost questions": H has 20 dev misses. Of the 6 named ids, 3 are H misses and 3 are H rank-1 hits.
- The 24 near-misses: equal.
- 30 / 1,193 / 1.23M and the repo split: equal under (c). By unique text, 1,191 texts (1,229,172 characters) need Haiku.
- Under (a): 27 questions / 1,118 pool pieces. Under (b): 44 / 1,666. The jina longest pair is 613 (652) tokens, 0 over 1024.
Per-id lists and the timing arithmetic are in `reports/PROOF-R9-S012-BRIEF.md`.

## 7. UNKNOWN list
- `UNKNOWN: the exact JSON field names of claude -p --output-format json`.
- `UNKNOWN: per-call overhead tokens`.
- `UNKNOWN: H's per-question query and search seconds`.
- `UNKNOWN: stage 2 reach`.
- Unverified: whether `--setting-sources ""` is accepted; a refusal is a STOP (`BLOCKED summarizer-flags`).

## 8. Preflight
`python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-brief/scripts/brief_preflight.py split-p4/LANE-R9-S012.md` (cwd `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes`) → `PASS split-p4/LANE-R9-S012.md (0 findings)`, exit=0. 8 warnings (size, report count, and output paths not created yet); none changes the exit code.

VERDICT: PASS
WHY: the brief is written, preflight exits 0, and every pin cites a checked file:line; launch waits on OQ0 and OQ1.
NEXT: the orchestrator asks the owner OQ0 and OQ1 and records the exact answers in `reports/RULING-R9-S012.md`.
REPORT COMPLETE
