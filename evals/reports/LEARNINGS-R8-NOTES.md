# P4 round 8 learnings — source notes (draft input for the lavish page)

Status: facts gathered, HTML page NOT written yet. Owner go 2026-11-25: "go" on "write one learnings page (lavish, diagrams) for P4 round 8: gte, D-prime, A, H; ceiling question with evidence for and against; what a GPU test must prove".

## Numbers (setup N baseline: dev 80/100, held-out 20/32, GitHub 23/33, r10 20/40)
| run | what changed | dev | fixes / losses (dev) | held-out | GitHub | r10 | source |
|---|---|---|---|---|---|---|---|
| D′ (Stack D′) | prefix + siblings + split stack on N | 83 | 4 / 1, p 0.375 | 22 | 23 | not scored | REPORT-R8-RUN1.md:86-95 |
| gte | gte reranker in place of jina | 83 | 8 / 5, p 0.581 | 22 | 23 | 25 | REPORT-R8-GTE-N.md:24-25, RULING-R8-GTE-N.md |
| A | merge tiny pieces (<50 chars) into neighbour, cap 512 | 80 | 0 / 0, p 1.0 | 21 | 23 | 20 | REPORT-R8-A-N.md:36-51; VERIFY-R8-A-N.md:27 PASS |
| H | "file :: name" header on every piece, re-split over 512 | 80 | 3 / 3, p 1.0 | 22 | 22 | 28 | REPORT-R8-H-N.md:39; OUTCOME-R8-H-N.md |

- H unseen 105: 10 fixes, 1 loss (R7-tsx-06), p 0.0117; flips 0 everywhere. H dev losses all typescript: R4-typescript-01/02/03.
- gte dev losses: R4-python-03, R4-typescript-03, R4-typescript-12, R5-javascript-05, R5-typescript-04 (typescript lost 3, gained 1).
- D′ GitHub loss R7-tsx-06 = same id H lost.
- Repeat fixes: R4-javascript-17 fixed by D′, gte and H. R4-tsx-07, R4-typescript-06, R5-tsx-07 fixed by both D′ and gte.
- Repeat loss: R4-typescript-03 lost by gte and H.
- A: only 2 tiny pieces ever reached a top 5 in N (both on N misses) — tiny pieces were never the bottleneck.

## Learnings to show
1. Every change keeps dev in 80-83: changes trade hits, they do not add them.
2. Typescript is the recurring loser (gte and H); a typescript-specific look is the cheapest next probe (no GPU).
3. H is the one strong unseen signal (r10 20→28, unseen 10 vs 1) but failed dev and GitHub by one; dev and unseen disagree.
4. Ceiling claim: proven only for cheap chunking/rerank tweaks on CPU; larger embedder/reranker models never tested, so a hardware ceiling is a hypothesis.
5. GPU test must show: a bigger model on the same N pieces and same keep rule moves dev past the sign-test bar (≥6 net fixes), with 0 flips.

## Design source
Match prior pages in /home/anshu0312/worktrees/.lavish/ (gte-losses.html: DaisyUI luxury theme, inline SVG with .fig classes). Playbooks to apply: explanation, comparison, diagram (text at /tmp/claude-1000/-home-anshu0312-worktrees/27436548-4114-48dd-94ce-7093950a9533/scratchpad/playbooks.txt, may be cleared; re-run `pnpm dlx lavish-axi playbook <id>`).
Target file: /home/anshu0312/worktrees/.lavish/p4-r8-learnings.html, then `pnpm dlx lavish-axi /home/anshu0312/worktrees/.lavish/p4-r8-learnings.html`.
