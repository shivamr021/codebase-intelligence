# REPORT qf-p4-lab-locale-tie

STATUS: IN PROGRESS (section 0 written 2026-11-21 before any arm was measured; Gate and trial runs happened earlier and are not arm results)

## 0. Experiment proposal (pre-registered) and dev verdict

Tier (experiment-protocol): tier 0, a lab probe. The keep result is "a measurement, not a ship decision". The owner's go in the brief counts as approval of this proposal. `stimulus_diff.py` was not run: the reranker input text is identical in every arm and only pool membership or order differs, so there is no prompt channel to diff. Raw run JSON is write-once (`os.link`, never overwrite).

**Hypotheses and measures.**
- H-P5: telling the reranker pool and ranking which locale file is which, by language name, fixes locale misses (R4-ts-18, R5-ts-01, R5-ts-07, R5-ts-10 on dev).
- H-P3: removing the "more shared words wins" tilt inside near-tied pieces fixes near-tie misses without losing hits.
- Measure: dev 120 strict span-hit@5 against `6d` (99/120), fixes (6d miss → arm hit), losses (6d hit → arm miss), fix languages. Also reported: with-alternates, unit-hit@5, near@10, recall@50, held-out 40, GitHub 40, questions changed (top-10 id list differs from 6d).

**Fixed inputs.**
- Questions: dev `queries-r5.json` (120), held-out `queries-r6-heldout.json` (40), GitHub `queries-r7-github.json` (40).
- Pool: the 6-base fused 50 (bge-small vectors + BM25, RRF K=60, 50 per leg). I rebuild it from the saved vector leg (`runs/20261120-152608-p4-r7-bge-gate/run-<n>/legs.json`, top 200) and a re-run BM25 leg.
- Reranker: `jinaai/jina-reranker-v2-base-multilingual`, plain chunk text as input (the 6d input), cached scores for old pairs, new pairs scored with batch 4, memory pool off, max length 1024.
- `6d` order = pool sorted by reranker score, best first, stable over pool order.
- Every re-sort below is stable over the incoming order.

**Arms (values fixed now).**
- `L1` locale-name field.
  - Name = `langcodes` `Language.get(<file stem>).display_name()`; a stem counts only if it matches `^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$` and `is_valid()` is true; codes langcodes cannot map are listed, not guessed.
  - Locale-folder gate (research pick 1): names are used only in a folder holding at least 10 indexed files of which at least 80% map.
  - The name's `code_tokens` are appended to the BM25 text of every chunk of that file, nothing else. Query tokens are unchanged.
  - BM25 leg re-run per repo, RRF K=60 with the saved vector top 50 (unchanged) and the new BM25 top 50. The reranker input stays the plain chunk text.
- `L2` locale boost, on the 6-base pool in 6d order. Key = reranker logit + δ when a lowercase word of the chunk's locale name (same table as L1) is a word of the question. δ ∈ {0.1, 0.3, 0.7} on the raw logit (the report's stated grid, `RESEARCH-p4-p5-locale.md:70`; the brief's {0.05, 0.1} z-scored fallback is not used because the report states a grid).
- `T1` near-tie word penalty (report pick 1, `RESEARCH-p4-p3-word-overlap.md:67`), on the 6-base pool in 6d order.
  - Formula: key = z − β · zw. z = min-max (0..1) of the reranker logits in the pool. zw = min-max (0..1) of w, where w = number of distinct question words (`bm25.code_tokens(question)` minus the stop list of `replay-scratch/lib.py` STOP) found among the `code_tokens` of the chunk text. The report says "z-score"; I use min-max for both so the two terms share the 0..1 scale (an interpretation, stated here before any run).
  - β ∈ {0.05, 0.1, 0.2, 0.4}, each ungated and gated. Gated = apply only when logit(rank 4) − logit(rank 7) < 0.2 in the 6d order, else keep the 6d order. 8 variants.
- `S1` stack = best L arm + best T arm.
  - Best L arm = the better of L1 and the best L2 variant; best T = the best T1 variant.
  - If the best L arm is L1: pool and logits of L1, then the T1 key inside that pool. If it is an L2 variant: boosted logits first, then the T1 key (and gate) on the boosted logits in the boosted order.
- Secondary row (no verdict): `S1` on top of G-B (6r2 + containment collapse; see the G-B rows of the replay report). Defined where it is run (section 4).

**Variant pick (dev only, fixed now).** Among variants with 0 dev losses, the most dev fixes. If none has 0 losses, the best fixes − losses. Ties go to fewer changed questions, then to the earlier-listed variant. Picking among 3 (L2) and 8 (T1) variants is a selection effect; the keep rule below applies to the picked variant in both runs, and held-out and GitHub are the overfit check.

**Keep rule (same for every arm, fixed before the first measured run).** Against `6d` on dev strict span-hit@5, in both runs: at least 6 fixes, 0 losses, fixes in at least 3 languages. Otherwise "keep 6d". A `BLOCKED` arm has no verdict. Target 114/120; the gap is reported, never tuned for.

**Two runs.** Run 1 = full computation. Run 2 = a fresh process that rebuilds every pool from the run-2 copy of the saved legs and recomputes every arm for all 200 questions; plus a seeded 500-pair rescore (seed recorded) with max abs diff ≤ 1e-4. Every run JSON records `network_calls`.

**Gate (run before any arm).** My code path (saved 6-base pool, cached scores, stable re-sort) vs the saved `6d` order.
- 160/160 questions: top-10 ids equal `P4/shared/data/runs/20261120-103916-p4-r6-6d-3/run-1/6d.json`. Strict span-hit@5: dev 99/120, held-out 23/40.
- Plus two rebuild checks: my BM25 leg equals the saved bm25 leg top 50 and my RRF pool equals the saved 6-base pool, 200/200 questions.
- GitHub base: the new pairs of the 40 GitHub pools are scored, then the re-sort must equal the saved bge-gate 6d top 10 (40/40; saved GitHub strict 28/40). A mismatch is `BRIEF-WRONG`.

**Dev verdict (run 1, written before held-out and GitHub numbers were read; those stay in the run JSON until now).** Source: `shared/data/runs/20261121-135518-p4-lab-<arm>/run-1/<arm>.json`. `6d` dev strict = 99/120.

| arm / variant | dev strict | fixes (6d miss → hit) | losses (6d hit → miss) | questions changed | dev verdict (run 1) |
|---|---|---|---|---|---|
| L1 | 99 | 0 | 0 | 2 | keep 6d (0 fixes < 6) |
| L2 δ=0.1 / 0.3 / 0.7 | 99 / 99 / 99 | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 3 / 3 | keep 6d; pick δ=0.1 (tie, earlier-listed) |
| T1 β=0.05 / 0.1 / 0.2 / 0.4, ungated | 98 / 99 / 95 / 89 | 1 / 2 / 2 / 2 | 2 / 2 / 6 / 12 | 83 / 106 / 115 / 118 | keep 6d |
| T1 β=0.05 / 0.1 / 0.2 / 0.4, gated | 98 / 98 / 96 / 93 | 1 / 1 / 1 / 1 | 2 / 2 / 4 / 7 | 22 / 25 / 28 / 28 | keep 6d |
| S1 = L1 + T1 (β=0.1, ungated) | 99 | 2 | 2 | 106 | keep 6d |

- Picks (dev only): L2 δ=0.1; T1 β=0.1 ungated (no T1 variant has 0 losses, so the best fixes − losses wins: β=0.1 ungated has net 0; every other variant is negative, from −1 to −10); S1 best L = L1 (ties L2 at 0 fixes / 0 losses, 2 changed against 3).
- Every arm is "keep 6d" on dev. The 6-fix bar is not reached by any variant (best: 2 fixes).
- Fixes: T1 β=0.1 ungated fixes R4-tsx-04 and R4-tsx-09 (both tsx); it loses R4-javascript-17 and R5-typescript-05. L1 and L2 fix nothing.
- Why L1 fixes nothing on dev: it does bring `eo.ts` and `gu.ts` into the pool (R5-typescript-01 and R5-typescript-07, recall@50 109 → 111) but they sit at pool rank 6 and 10, the same ranks the research report predicted. `km.ts` (R4-typescript-18) and `fr.ts` (R5-typescript-10) stay out of the pool: with the name token added their answer windows rank 121 and 142 in the BM25 leg, behind generic `checks.ts` and `json-schema-processors.ts` pieces.

(sections 1 to 7 follow once the runs finish)
