
### 3.2 Overfit check (T1 and L2, dev beside held-out and GitHub)

| arm (dev pick) | dev fix / loss | held-out fix / loss | GitHub fix / loss | held-out / GitHub questions changed |
|---|---|---|---|---|
| T1 β=0.1 ungated | +2 / −2 | +0 / −0 | +0 / −1 (R7-python-04) | 36 / 35 |
| L2 δ=0.1 | +0 / −0 | +0 / −0 | +0 / −0 | 2 / 0 |

- T1: the two dev fixes (R4-tsx-04, R4-tsx-09) do not repeat on held-out or GitHub. It changes the top 10 of 36 of 40 held-out and 35 of 40 GitHub questions, yet flips no hit@5 on held-out and loses one on GitHub. That is a re-shuffle with no net effect, not a gain that generalises.
- L2: δ=0.1 moves 3 dev, 2 held-out and 0 GitHub questions and flips no hit. The other L2 values do not matter for the verdict: δ=0.7 fixes R6-typescript-05 on held-out, which dev could not have chosen (dev is flat at 0 fixes for every δ).
- L1 (no variant to pick): held-out +1 (R6-typescript-09), dev 0, GitHub 0. One question is below any bar and the dev rule decides, so this is not a keep.
- Picking among 8 T1 variants and 3 L2 variants on dev is a selection effect, as section 0 said. With 0 held-out and GitHub gain for the picked variants, there is no sign it was exploited either.

### 3.3 Per-id result for every P3 and P5 id

Cell = rank of the first span-hit piece in the whole re-ordered pool (hit@5 needs 5 or less); `OUT` = no span-hit piece in the pool. `L2 pick` = δ=0.1, `T1 pick` = β=0.1 ungated, `S1` = L1 pool + that T1.

