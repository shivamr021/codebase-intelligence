# REPORT qf-p4-swap-index

## 1. Result

- Changed: the repaired index is frozen with hashes, and jina's two fresh runs match exactly.
- Verified: baseline, six fix rows, 118 tests, hashes and a same-lane recount all pass.
- Watch: jina fell from 99 to 79; 9 of the 13 countable fixes only win back old hits.
- Next: owner reads sections 4, 6 and 8, then decides on the models card.

L = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`
R = `L/shared/data/runs/20261122-205222-p4-swap-index`
I = `L/swap-rerun/index`
Detail, settings, all hashes and every loss's cause: `R/PROOF.md`.

| check | result |
|---|---|
|P1|pass: mirror 34 and verdict 84 passed, exit 0; both test hashes unchanged|
|P2|pass: saved ranks, lists and search legs match both old runs|
|P3|pass: six rows, losses by id|
|P4|pass: hashes, two equal runs, 13 countable, `network_calls: 0` in every result|

## 2. Baseline (saved before the power cut, not rerun)

120: 99 hits (alternates 103), 109 in top 50. Held-out: 23. GitHub: 28.

## 3. Count only, none fixed

Cells are files/lines of code lost.

|gap|requests|flask|chartjs|zod|excalidraw|answers lost|
|---|---|---|---|---|---|---|
|05|2/54|3/136|0|0|0|0|
|09|0|0|1/392|3/152|1/18|0|
|10|0|0|0|1/92|0|0|
|11, 12|0|0|0|0|0|0|
|20|9/15|12/19|159/777|107/902|251/525|0; R4-python-14 in part|
|21|0|0|40/125|2/3|0|0|
|27|0|0|23/41|1/1|4/20|0|
|26, 35|0|0|0|0|0|0|

Gaps 21 and 27 are inside 20, so do not add them. Gap 26 is noise: 2,353 callback units. Gap 35 merged 1 identical piece.
`ext` admits 0 test files by name and 2 in test folders (chartjs).
The ten already-fixed checks (02, 14, 15, 16, 29, 34, 40, 46, 52, 132) are true on the first and last build. The largest repo has 743 files.

## 4. Fixes, cumulative, on the 120

|step|files|units|top 50|hits|alternates|gain|loss|
|---|---|---|---|---|---|---|---|
|a rebuild|1667|9247|98|89|93|1|11|
|b ext|1689|9346|98|89|93|0|0|
|c size|1716|13062|97|87|91|0|2|
|d module|1716|17776|94|85|88|0|2|
|e decorators|1716|17764|94|85|88|0|0|
|f class_head|1716|18223|92|79|81|1|7|

|step|hits gained|hits lost|also left top 50|
|---|---|---|---|
|a|R5-tsx-03|R4-tsx-01, R4-tsx-03, R4-tsx-05, R4-tsx-11, R4-tsx-13, R4-tsx-15, R4-tsx-17, R5-tsx-04, R5-tsx-05, R5-tsx-07, R5-tsx-10|R4-tsx-09|
|b|none|none|none|
|c|none|R4-python-11, R5-tsx-03|none|
|d|none|R4-python-10, R5-typescript-08|R4-tsx-10, R4-tsx-14, R4-typescript-10|
|e|none|none|none|
|f|R5-python-02|R4-python-03, R4-python-12, R4-typescript-06, R5-javascript-05, R5-javascript-06, R5-python-03, R5-typescript-06|R5-javascript-08|

Step a equals the old units and chunks minus the four test types, in order, with vector diff 0.0.
Why a fell: 13 answers sit in skipped files. The final score is 79/120, or 79/107 answerable.
Why f fell: all seven lost hits came from big class pieces, which this fix removes by design.

## 5. Frozen index and jina runs

Index `ac2f626b49e5893a1db1549699cec8ca9703c62d1fb339415e47452409453615`, 20,401 stored pieces, 200 questions.

|file in R|sha256|
|---|---|
|freeze/manifest.json|a42726f5c844c35caed516dfcb93600e2600aeb0901a4d2920174ad194b28fa0|
|freeze/units.json|0df293ec567387377de8272371de8face555420846d5bb388eb48377d301b57a|
|freeze/chunks.json|09584f4f1f3ac26d09e0ac9e011806a218b910fb5636058668eb44cea9ac667d|
|freeze/vectors.npy|e24e7b8642b43b4c88ad5c79b2dbac150392f75e0b4f74105400e41dcb4c0e4f|
|freeze/query-vectors.json|acc290fe214f217ffdfa07bd2fd705c52f894de3b380f0a74d57f1415d4e2aed|
|freeze/questions.json|146eb15d6458d057abada0c1700d4085978014a025b24376fedfbc0a8d1c1c18|
|freeze/legs.json|e270d7c0b1f6497c0b1ee9e30981ff5336e7aa8f3574426bf6eaf4ebd8137729|
|freeze/fused.json|0ecebc4e2347febd67e16cdf98d7d3175b9a3603623e4e37e74a718d8863024b|
|run-1/jina.json|a08be3f6ac0a14426d3e59410b41abae1f951f52f2a7af04574d834217ff1a93|
|run-2/jina.json|209de4eb52d3ab89727a0c0674e40498f7e912b0e6aa05c629fd06110095ca1f|

Run 2: fresh query vectors and 500 fresh passages, diff 0.0. Scores: diff 0.0, 0 flips, 200/200 same order.
Ranks on the 120: `R/step-f.json`, `measured.questions`. The sets of 40 are scored and saved, not evaluated.

## 6. Countable fixes still open: 13 (bar 6)

|kind|ids|
|---|---|
|9 hit on the old index|R4-python-10, R4-python-11, R4-python-12, R4-typescript-06, R5-javascript-05, R5-javascript-06, R5-python-03, R5-typescript-06, R5-typescript-08|
|4 also missed on the old index|R4-python-15, R4-tsx-04, R4-tsx-07, R5-javascript-04|

A model could pass only by winning back old hits. Recommendation: keep the rule and show both kinds in the models report.

## 7. Commands and peaks

Each is `I/run.sh R/logs/<step> <script> <args>`; full commands in `R/PROOF.md`.

|step|exit|peak RSS MiB|
|---|---|---|
|trial, kill drill|0; 137 then 0|2447|
|baseline|0|2877|
|counts-first|0|1104|
|steps a-c|none, power cut during d|3119|
|steps d-f, resumed|0|3417|
|counts-last|0|1105|
|freeze|0|1105|
|score1|0|2796|
|score2|0|3179|
|close|0|1105|

## 8. New and open gaps

- New: `class_head` drops 625 non-blank lines, 473 more than brackets; `R/audit/classhead.txt`.
- New: that fix cut two lines of R4-python-14's answer (`src/requests/models.py:812-813`).
- Proposed fix, owner's call: give lines between methods their own piece, as a separate change.

Still open: 18 (286 long pieces, 70 long lines), 112, 113, 127, 128, and all kept-out rows in `R/PROOF.md` section 7.

## 9. Limits

- The restart reran nothing finished and changed no code; nine saved files kept their hashes.
- Code is 741 lines (894 with comments and blanks), over about 700; none was left to write.
- The recount is this lane's own; the plan's fresh verifier has not run.
- No ledger row or commit, because the brief limits what this lane writes.

Both requirements files in I match their venvs, diff exit 0.
FALLBACK:APPROACH one report → report plus `R/PROOF.md` because reports have an 8000-byte guard.
FALLBACK:TOOL codebase-memory → Read for I because that folder is not indexed.

NEXT: Owner reads sections 4, 6 and 8, then decides the go for qf-p4-swap-models.
REPORT COMPLETE
