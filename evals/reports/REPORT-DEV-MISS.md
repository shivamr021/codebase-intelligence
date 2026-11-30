# REPORT qf-p4-dev-miss — why the 20 dev misses of the fixed-index run missed

Lane DEV-MISS, 2026-11-24, claude-opus-5-5. A read-only probe; no lab file was changed. The method and the full evidence are in `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/PROOF-DEV-MISS.md`.

## 1. Result

- Changed: this report and the proof file only; the probe output stays in the session scratchpad.
- Verified: 20 dev misses among the 100 common questions; the rebuilt fused top 50 equals `freeze/fused.json` for all 22 misses (`ok 22 True`, exit 0).
- Blocker: none. 10 misses never reach the reranker's pool, and 10 lose in the reranker or the collapse step.
- Next: the owner picks the next prototype; the suggested order is unit-level pieces, then a path header, then a reranker blend.

## 2. Miss table

Pool rank is the best gold piece's vector / BM25 / fused rank (`–` = outside that leg's top 50, or no BM25 score). Rerank rank is from `freeze/ranked.json`.

| id | gold file:lines | pool v/b/f | rerank | top-5 winner (#1) | cause | evidence |
|---|---|---|---|---|---|---|
| R4-javascript-16 | `core.scale.js:185-197` | 397/587/– | – | `core.layouts.js` update | vocabulary gap | "layout box" pulls all 5 slots to `core.layouts.js` |
| R4-javascript-17 | `core.layouts.js:392-403` | 13/46/11 | 11 | same unit, piece 345-376 | split across chunks | 2 of 3 pieces of `update` without the gold lines are #1 and #3 |
| R4-typescript-10 | `helpers.canvas.ts:237-243` | 36/284/70 | – | same unit, piece 167-214 | split across chunks | the gold piece is at fused 70, its sibling is #1 |
| R5-javascript-04 | `core.animation.js:67-72` | 6/297/17 | 24 | `core.animations.js` configure | reranker dropped | the plural-named file wins after rerank |
| R5-javascript-08 | `plugin.tooltip.js:536-543` | 21/18/5 | 8 | `Tooltip` 773-812 | split across chunks | 5 sibling `Tooltip` pieces; `getTitle` is at v617 |
| R4-tsx-07 | `TextToDiagram.tsx:105-109` | 112/5/22 | 9 | `TextToDiagram.tsx` 152-163 | reranker dropped | chat files take #2 to #5 |
| R5-tsx-01 | `actionDeleteSelected.tsx:311-316` | 188/1328/– | – | `App.selection.ts` | vocabulary gap | "undo" vs `captureUpdate` |
| R5-tsx-03 | `Hyperlink.tsx:157-159` | 41/478/79 | – | `Hyperlink.tsx` 345-362 | vocabulary gap | "analytics event" vs `trackEvent` |
| R5-tsx-07 | `stickyNote.ts:416-424` | 17/23/10 | 12 | `stickyNote.ts` 373-379 | reranker dropped | neighbor units score 1.37 vs gold 0.14 |
| R5-tsx-09 | `actionFlip.ts:128-131` | 407/22/40 | 16 | `binding.ts` 1422-1459 | reranker dropped | arrow-binding code from other files fills the top 5 |
| R5-tsx-10 | `App.arrowText.ts:83-90` | 7/4/2 | 7 | `renderElement.ts` 1193-1241 | reranker dropped | fused #2, demoted below fused 21-24 |
| R4-python-10 | `adapters.py:226-237` | 6/9/5 | 7 | `HTTPAdapter` 158-199 | reranker dropped | fused #5, demoted to 7 |
| R4-python-14 | `models.py:812-816` | 28/84/55 | – | `adapters.py` init_poolmanager | split across chunks | the gold lines sit in 2-line pieces with no BM25 score |
| R4-typescript-06 | `registries.ts:37-41` | 11/64/22 | 5 | `to-json-schema.ts` finalize | collapse dropped gold | raw hit `[false, true]`; it overlaps `get` 60-72 at #4 |
| R4-typescript-18 | `locales/km.ts:6-12` | 66/1217/– | – | `locales/he.ts` | near-duplicate took slot | 5 locale clones; "Khmer" 0 times in file, no path in text |
| R4-tsx-04 | `github-star-pill.tsx:4-6` | 9/27/9 | 12 | same unit, half 7-10 | split across chunks | the other half of `GitHubMark` is #1 |
| R4-tsx-10 | `blog/[slug]/page.tsx:45-50` | 49/326/88 | – | `blog-toc.tsx` BlogToc | vocabulary gap | "table of contents" pulls in `blog-toc.tsx` |
| R4-tsx-14 | `blog-toc.tsx:73-78` | 52/758/– | – | `scroller.tsx` | split across chunks | the effect sits in tiny pieces 71-78 and 73-77 |
| R5-typescript-01 | `locales/eo.ts:70-72` | 64/143/– | – | `locales/sl.ts` | near-duplicate took slot | 5 locale clones; "Esperanto" 0 times in file |
| R5-typescript-07 | `locales/gu.ts:105-109` | 729/128/– | – | `schemas.ts` 2756-2804 | vocabulary gap | "discriminator" pulls in core code; "Gujarati" 0 times in file |

Not counted: 2 new `-r9` misses. `R4-tsx-11-r9` was dropped by the reranker (fused 8). `R5-tsx-05-r9` lost to sibling pieces (fused 47).

## 3. Cause counts and fixes

| cause | n | fix it points to | most it could win back |
|---|---|---|---|
| split across chunks | 6 | Score and return whole units; merge tiny pieces into their unit | 6; about 4 likely (js-08, ts-10 units are large) |
| reranker dropped | 6 | Blend the fused rank with the rerank rank (for example RRF) | 6; about 2-3 likely (fused 2, 5, 10) |
| vocabulary gap | 5 | Query expansion or rewriting (HyDE, code terms) | 5; about 1-2 likely |
| near-duplicate took slot | 2 | Put the file path on every piece; map locale codes to names | 2, plus gu.ts |
| collapse dropped gold | 1 | Keep the union or the wider piece of overlapping top-5 pieces | 1 |
| question or gold doubtful | 0 | — | — |

## 4. Reachable estimate (estimate, not measured)

- Ceiling: 100 of 100, since no miss is labeled doubtful.
- Likely: 80 + 1 + about 4 + about 3 + about 2-3 + about 1-2 gives about 91 to 93 of 100, which is below the 95 target.
- Losses among today's 80 hits were not probed, because the brief limits probes to the 20 misses.

## 5. Open doubts

- `baselines-r9.json` changed after the run. Its sha256 is now `2b5d6746…`, not the `731b4a46…` the run printed, and its time stamp is 16:13, after the run's 15:25. Against the file now, dev 6d* is 80 with fixes 3 and losses 3, not 79, 5 and 4. The 20 misses come from `result.json` and are unaffected.
- R4-typescript-06's gold covers only `add`; the id lookup itself is in `get` 60-72, so the gold is narrow but not wrong.
- R5-tsx-10's expected answer ("text containerId rect") is not in gold lines 83-90, so the gold is weak, but it is kept.
- FALLBACK:TOOL codebase-memory→Read/rg, pre-declared. The Write tool was denied for scratchpad files, so the probes ran as inline `python -c`.

REPORT COMPLETE
