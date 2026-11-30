# P4 round 8 plan — DRAFT (not yet attacked, not yet approved)

Status: draft written 2026-11-24 by the orchestrator. Next: an independent ADHD lane attacks it, then the owner sees it in lavish. Nothing here has run.

## Goal

- Raise strict span-hit@5 on the one fixed index (r9 questions). Today: dev 80/100, held-out 20/32, GitHub 23/33 (`REPORT-CK-RUN.md`).
- Owner rule (2026-11-24): never tune to a question set. A change must work on any valid question about the app. So every idea is one fixed variant, written down before it runs, with no weight grid picked on dev.
- Owner target: 95 of 100 on dev. Honest estimate: the dev-miss audit puts the reachable score near 91-93 (`REPORT-DEV-MISS.md` section 4), so 95 likely needs a new kind of idea.

## Where we are (one-index runs)

- The one-index chain fixed the index itself: big files are no longer skipped, test files are left out, every library line is covered, and questions were re-pointed to r9 (`DESIGN-ONEINDEX.md`, `P4-fixplan.md`, `P4-coverage.md`).
- The fixed-index run was NOT KEPT: held-out 20 against 21, one question short (`REPORT-CK-RUN.md`).
- After the run, `baselines-r9.json` was rebuilt by RS-BASE. Against it, dev is 80 with 3 fixes and 3 losses, not 5 and 4 (`REPORT-RS-BASE.md`, `REPORT-DEV-MISS.md` section 5). The verdict must be re-read against the corrected baseline.
- The 20 dev misses: 6 split across pieces, 6 dropped by the reranker, 5 vocabulary gap, 2 locale lookalikes, 1 lost when overlaps were merged (`REPORT-DEV-MISS.md`).
- New problem the one index created: tiny "free-line" pieces of 2-5 lines (chartjs 156, excalidraw 111, zod 37), with no BM25 score of their own (`REPORT-CK-RUN.md` other prints; `REPORT-DEV-MISS.md` rows R4-python-14, R4-tsx-14).

## Already tried — do NOT repeat (old index, 120 dev questions)

- 128+ arms measured; none beat the kept stack 6d at sign-test p<0.05; best clean gain +4/0 (`P4-lab2-fullscan.md`).
- Rank blend of reranker and RRF orders (I6), score blend (I7): failed (`P4-r7-replay.md:162-169`); I6 also undid sibling fixes (`P4-r7-combined.md`).
- Return the whole function (small-to-big): -10 span hits (`P4-r5-strategy.md:170`); a trap in round 7.
- Locale language-name field and boost (L1, L2): fixed nothing (`P4-lab-locale-tie.md:59`). A hand-made language table is question tuning, so it is out under the owner rule.
- One piece per unit (I3 hard), per-file caps (I18), 30-line slices (I26), question splitting (I22), BM25 tweaks (I14-I16, I21, I23, I27): losses or zero effect.
- Code embedders (model 1: 98; CodeRankEmbed as a third list F2: 101, not kept), Qwen reranker (100), gte+F2 (104 but 3 losses).

## Leads carried forward (measured, 0 losses, never pre-registered together)

- Sibling pool 6r2: add the other pieces of the top-10 units to the reranker pool. +3/0 on dev (`P4-r7-combined.md` row +6r2).
- Identifier split for reranker input (I11 V1): `captureUpdate` becomes `capture Update`. +3/0 alone; with 6r2 it reached 104 (+5/0), a lead only.
- Containment collapse (I1): drop a piece that sits inside an earlier kept piece. Small but clean.
- gte reranker: dev 101 but held-out 28 against 23 — the best unseen-set gain ever seen (`P4-lab-swap.md`, `P4-lab2-fullscan.md` 6b). Fits 3 s on ZeroGPU (`P4-zerogpu.md`).

## Round 8 ideas (each one fixed variant, written before it runs)

| # | idea | targets | cost |
|---|---|---|---|
| A | Merge tiny free-line pieces into the neighbouring piece up to a fixed size floor (floor set from the reranker's token limit, not from scores) | split 6, collapse 1 | re-index + re-embed, about 35-70 min |
| B | Sibling pool 6r2 on the new index | split | rerank new pairs only |
| C | Identifier split in reranker input (I11 V1) | vocabulary gap | rerank new pairs only |
| D | B + C + I1 as one pre-registered stack | all of the above | rerank new pairs only |
| E | gte reranker in place of jina on the D pool | reranker dropped | rerank all pairs |

Not in round 8: question rewriting by a model (no local generative model, `P4-lab-pool.md` notes test). DEFER:p4-r8-query-rewrite.

Owner ruling 2026-11-24 (answers page note on part C, "ok"): run 4 merges tiny pieces of every kind, not only free-line ones.

## Logged ideas (owner 2026-11-24: test them, timing is mine, do not forget them)

| id | idea | owner note | blocker |
|---|---|---|---|
| DEFER:p4-ctx-line | A written context line per piece, made once at index time (Anthropic contextual retrieval) | worth trying, as its own separate step | needs a text-writing model at index time |
| DEFER:p4-r8-query-rewrite | Helper model rewrites the question into code-style words, then search again; test always-on and triggered (best reranker score below 0) as two fixed variants | worth trying; "what if we always use these rewrites?" | needs a text-writing model at question time |
| DEFER:p4-llm-listwise | Paid model reads the whole top list at once and re-orders it | a paid model run can test it easily | paid models allowed (owner 2026-11-24); chat model not yet picked |
| DEFER:p4-voyage-code-4 | Paid code embedding model voyage-code-4 for meaning search | owner suggested Mongo's model, 200M free tokens | allowed; now runs V1-V3; checked live 2026-11-24: $0.12 per 1M tokens, 200 million free tokens (mongodb.com/docs/voyageai/management/billing.md); voyage-code-3 has 0 free tokens |
| DEFER:p4-comment-glue | Glue each comment-only piece onto the code right after it, under the 512 cap | can be tried, but needs edits before being tried | edits to be written down before it runs |

Dropped by the owner 2026-11-24: a reranker trained on code ("not a proper solution").

## Settled 2026-11-24 (owner notes on the answers page)

- Paid models are allowed for the logged ideas (note 6: "a paid model run can test it easily"; note 8: test them, timing is mine).
- Run 4 merges tiny pieces of every kind (note on part C: "ok").
- Call-edge pool starts from the top 10 after the reranker, before collapse (my default; matches the sibling pool; owner may override).
- ~~Voyage's general reranker rerank-3 is NOT added: too close to the reranker idea the owner dropped.~~ Corrected 2026-11-26: that line was an assistant inference, not the owner's ruling. Owner 2026-11-26: "Yes, add the separate reruns" (rerank-3 runs R1, R2 below). Local rerankers on CPU stay out: too slow at long inputs (owner tests; Qwen3-Reranker 20.60 s/query at 2 threads, `P4-lab2-qwen.md:387`).

## Voyage runs (DEFER:p4-voyage-code-4), one change each

| # | run | why | cost |
|---|---|---|---|
| V1 | voyage-code-4 replaces bge-small for meaning search, same pieces, nothing else changed | clean one-change test of a stronger code model | about 3.65M tokens per build (sum of `tokens` over `index-n/units-n-*.json` = 3,649,974; Voyage tokenizer may differ), inside the 200M free tokens |
| V2 | V1 plus no 512 cut: whole functions stay one piece (voyage-code-4 reads 32,000 tokens) | 6 practice misses are answers split across pieces; the 512 cut hurt rounds 4, 5 and the one-index build | one more build; risk: big pieces can rank worse (part 1: a 501-token window ranked 55th) |
| R1a | Voyage alone: V1's own vector top 50 (`run-1/<set>/vec-leg.jsonl` of `20261126-165810-p4-v1-fast`), no keyword merge, no jina; scored by H's collapse and span-hit rule | V1's misses are ranking losses: 38 of 45 had the answer in the 50, 25 in Voyage's own top 5; Voyage alone looked ahead on 3 of 4 sets (loose hit rule) (`ANALYSIS-V1-LOSSES.md`) | free: re-scores saved lists, no API call |
| R1b | rerank-3 reorders Voyage's own top 50 (R1a's list), no keyword merge | does Voyage's own reranker keep Voyage's wins and fix the rest | paid, see R1 cost below; about 3.8M tokens per pass, 2 passes (run 2 repeat) |
| R1c | rerank-3 replaces jina on V1's fused 50 (`run-1/<set>/result.json` `fused`, keyword merge kept) | is rerank-3 a better judge than jina, with the same candidates; splits "merge hurts" from "jina hurts" | paid, as R1b |
| R1 (replaced 2026-11-26 by R1a/R1b/R1c, owner "Ok, as you recommended" after `ANALYSIS-V1-LOSSES.md`; was: rerank-3 on H's saved lists) | cost note for R1b and R1c | 205 questions x 2 passes x 2 arms, about 15.2M tokens; ledger 12,820,068 of the 40M cap (`REPORT-V1-FAST.md`) | rerank-3 $0.05 per 1M tokens, 200M free (context7 /websites/voyageai, docs.voyageai.com/docs/pricing, 2026-11-26; free-token text lists only rerank-2.5/2 family, table says 200M for rerank-3: confirm on dashboard before run). Tokens = question tokens x 50 + sum of piece tokens; about 18,591 per question (`P4-lab2-qwen.md:53`, Qwen tokenizer) |
| R2 | V2's 50-piece lists reranked by rerank-3 instead of jina | jina reads only 1024 tokens (H run-1/dev/result.json), so V2's whole-function pieces are cut before judging; rerank-3 reads 32,000 per question+piece | larger than R1 (uncapped pieces); per-request cap 600K tokens (docs.voyageai.com/docs/reranker), check before run |
| V3 | voyage-context-4: each piece is embedded together with its whole file | the context-line idea (DEFER:p4-ctx-line) without a chat model writing notes | price not checked live yet |

Order (owner 2026-11-24): every paid run goes last, after all free local runs, because paid models are a big jump that would hide what the local fixes do. Paid runs: V1, R1, V2, R2, V3, DEFER:p4-llm-listwise, DEFER:p4-r8-query-rewrite, DEFER:p4-ctx-line. Known cost: run 4's merge rule is built on the 512 cap; if V2 wins later, run 4 may need a redo. Limits from mongodb.com/docs/voyageai/models.md, opened 2026-11-24.

### Speed rule for every step moved to a paid API (owner 2026-11-26)

Owner, 2026-11-26: going forward, every piece moved to an API run gets a faster way of running, because the API makes it possible. This applies to R1, V2, R2, V3 and the chat-model groups 3 and 4. Owner 2026-11-26, after V1 stopped on `BLOCKED (nondeterminism)`: "Also we should now update the v1 speed as well. Because it has already stopped." So V1's redo follows this rule too (`split-p4/LANE-V1-FAST.md`).

Owner rulings for every paid embedding run, 2026-11-26:
- Repeat check, "Both checks": run 2 reuses run 1's vectors and must give byte-equal results; a fresh re-embed must keep every question's top 5 and hit5. Voyage repeats differ slightly (V1: 15 of 20,795 vectors past 1e-4, `REPORT-V1.md:20`), so raw floats are never held to 1e-5.
- Token cap: "40M" lane-wide, replacing 9M (the ledger already holds 6,483,472).
- Background: `reports/VOYAGE-NOTES.md`.

Why: the V1 code sends one batch at a time, which is the right choice for a local model. V1's first build took 416 s for 168 batches, about 2.5 s each (`runs/20261126-145121-p4-v1-voyage/embed-1.log`). Tier 1 allows `voyage-code-4` 2,000 requests and 8,000,000 tokens per minute (mongodb.com/docs/voyageai/management/rate-limits, opened 2026-11-26), and V1 uses about 24 requests per minute.

Every brief for a paid-API run must include these four things, and each one needs its own failing test first:

1. Parallel requests. Choose N so that N x tokens per request x (60 / seconds per request) stays under half the model's tokens-per-minute limit. Write the chosen N and the arithmetic in the brief. Limits differ by model: `rerank-3` is 2,000,000 tokens per minute and `voyage-context-4` is 3,000,000 at tier 1, so their N will be lower.
2. Same results as running one at a time. Results go back in input order, so the vectors, scores and file hashes match a run with N = 1.
3. Same spend safety. Every request is counted in the ledger, even when requests run at the same time, and the 9M-style hard cap still stops the run before any request that would cross it. Retries on 429 stay as they are, and every parallel worker waits when one gets a 429.
4. Shared result cache. Each result is saved under its text, model and settings. A later run reuses a saved result instead of paying for it again. The only exception is a run's deliberate second pass, which checks that the API gives the same answer twice.

Known gain: when R1 moves reranking to `rerank-3`, the local jina step goes away. That step took most of H's 224 s run (`runs/20261125-022948-p4-r8-r10-base/run-1.log`). Not measured yet: R1's real time with N parallel requests.

## How we judge (generalisation first)

- Keep rule: the fullscan 6b proposal (sign test p<0.05 on dev, 1 loss allowed per 2 extra fixes, fixes in 2+ languages, held-out and GitHub each no worse, run 2 has 0 flips, pick rule declared) — needs the owner's approval.
- Held-out and GitHub are read once, after the dev verdict is written, and never tune anything.
- Small sets are noise (32 and 33 questions). Before the verdicts, add fresh unseen questions (DEFER:p4-gh-topup) so "works on any valid question" can be tested.
- Answer-key artifacts R4-tsx-14 and R5-python-02 count 0 as fixes.

## Order

1. Re-read the fixed-index verdict against the corrected baseline; owner rules on the 2 held-out losses.
2. Grow the unseen set (written by a lane that never sees results).
3. Cheap arms B, C, D on saved run data.
4. A (re-index), then D on top of A.
5. E only if D is kept or promising.

## Open questions for the attack lane

- Is A really new, or did a round-2 chunker test (chonkie, llamaindex, text-splitter) already cover it?
- Does D's 104 lead survive the move to the new index, or was it tied to old line windows?
- Is the 95 target reachable at all without a model that rewrites questions?

## Four groups, in run order (owner yes, 2026-11-24)

1. Free local changes: step 0 (new unseen questions), then runs 1-5. Local models only.
2. Voyage alone: V1, R1, V2, R2, V3 (run order). Nearly free (one build is about 2% of the 200M free tokens).
3. Chat models alone, on today's search model: question rewrites (always-on and triggered), then the whole-list reranker.
4. Chat models with Voyage: only the winners of groups 2 and 3, stacked.

Context line per piece: try the Voyage version (V3, voyage-context-4) first; the chat-model version (about 18,168 paid calls) runs only if V3 fails.
Helper rewrites: no free option fits (Gemini free limits unpublished; one user report of 20 requests a day; a run needs 175 calls, 350 with the flip check). Local 8B/16B on CPU ruled out by the owner. Chat-model prices to be checked live before group 3.
