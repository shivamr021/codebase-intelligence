# Where V1 loses, and how to win (2026-11-26)

Read-only analysis of run `shared/data/runs/20261126-165810-p4-v1-fast` (run 1) against base H (`20261125-184640-p4-r8-h-n`).
Script: `/tmp/claude-1000/-home-anshu0312-worktrees/03591161-5612-4a7d-ab9d-1e543a96f6e5/scratchpad/loss_map.py`; rows: `loss_rows.json`, summary: `loss_summary.txt` in the same folder.

## How the pipeline works
1. Two searches each pick candidates: Voyage vectors and keyword search (BM25).
2. They are merged into one list of 50 ("fused").
3. The jina reranker reorders those 50; the top 5 is the answer.

## What the data says
- V1 misses 45 questions across the four sets.
- In 38 of those 45, the right piece WAS in the 50 candidates; the jina reranker pushed it below rank 5.
- In 25 of those 38, Voyage's own search had already put it in its top 5.
- Only 7 misses are search misses (right piece never reached the 50).
- Both of V1's losses against H (`R4-python-14`, `R6-typescript-06`): Voyage ranked the right piece 1st and 3rd; merging and jina pushed it to 9th.
- Long pieces are not the cause: the median right piece is 1,479 characters, and none is over 4,000, so jina's 1,024-token cut rarely bites.

## Top-5 hits at each stage (V1 run 1)
| set | final (after jina) | Voyage alone | merged, before jina | final OR Voyage alone |
|---|---|---|---|---|
| dev | 84/100 | 86/100 | 81/100 | 96/100 |
| heldout | 23/32 | 26/32 | 22/32 | 30/32 |
| github | 23/33 | 20/33 | 19/33 | 26/33 |
| r10 | 30/40 | 31/40 | 27/40 | 35/40 |

- Voyage alone beats the full pipeline on 3 of 4 sets; it loses only on github.
- Merging with keyword search makes things worse before jina even runs.
- The last column is a ceiling, not a method: no single ranker reaches it yet.

## Caveats
- The "Voyage alone" and "merged" columns use a looser hit rule (full piece lines, no duplicate collapse), so each can be off by a few.
- These columns were not set in advance; the held-out sets stay the honest test for any change picked from this.

## How we win
- The loss is in ranking, not in search: Voyage finds the answer, then jina and the merge bury it.
- R1 (Voyage rerank-3 replaces jina) aims at exactly this stage, so it is the right next run.
- Change to R1: run it on V1's Voyage candidate lists, not H's old lists, because V1's lists already hold the answer far more often.
- Add two free control arms to R1: "Voyage alone, no rerank" and "rerank Voyage's list only, without keyword merge".
