# REPORT qf-p4-fixplan (revision 1, 2026-11-23)

The full plan, tables and proof are in `reports/PROOF-P4-fixplan.md` (cited as PF). Revision 1 follows `ADHD-p4-fixplan.md`. All 17 findings are marked fixed in PF K, and none were rejected. This lane ran no score, no embedding and no search.

## 1. Result

- Changed: fixed all 4 blocking and 10 should-fix findings, plus 3 notes (PF K).
- Verified: re-checked saved lists; `M1/run-1/6d.json` scores 98/23/28, and baseline dev 99 differs (PF A).
- Blocker: none; owner rulings settle the library-code question and `R4-python-04` (PF D).
- Next: the owner gives the design go, then `lane-split` cuts build steps 1-7.

## 2. Design handoff (six parts)

1. **Verdict:** a full plan, with 5 fixes, 7 build steps and 1 run.
2. **Acceptance criteria (PF B, 11 items).** The new ones:
   - Two blind reads cover every changed question and every vague-labelled KEEP; a tie goes to a third reader, then to the owner.
   - Re-points re-derive `unit`, `position` and `rivals`, with a 30-line cap and widened ids scored apart.
   - The gate counts lines over `library_files`, checked by an independent `test_signal`.
   - `gap18` must be 0.
   - Run 2 starts from an empty vector store.
   - Every baseline comes from one run.
3. **Decisions (PF C, A1-A10).** The changes in this revision:
   - The test rule is applied after the re-add step (`coverage.py:154`).
   - A10 adds test inputs, rule R8.
   - A9 sets one version rule for zod v3 and v4.
   - A6 takes baselines from one run, with no re-sort.
   - The collapse option not taken is one-way containment, which was the owner's pick. Overlap covers it.
4. **Open questions (PF D):** 4 remain, none blocking. They cover re-point vs replace, `packages/resolution/src` as a test input, test configs, and the 34-question GitHub size.
5. **Skills (PF E):**
   - Fired: `blueprint`.
   - Skipped: `mermaid-diagrams` (FALLBACK:SKILL, hand-drawn), `lane-split` and `herdr-lanes` (forbidden by the brief), `tdd`, `codebase-design` and `evaluate-rag`.
6. **Pieces → files (PF F, Files):**
   - Six new modules in `L/swap-rerun/fixplan/`, plus new r9 question files.
   - The ledger now has N3 `test_signal`, and L8 is `Vectors` (`coverage.py:385`).
   - `check_ledger.py PROOF-P4-fixplan.md --root /home/anshu0312` gave `PASS`, exit 0.

## 3. Per-question table

The table is in PF H, and the evidence for all 153 KEEP rows is in PF L.

| set | keep | re-point | replace | removed | after (common + new) |
|---|---|---|---|---|---|
| dev 120 | 92 | 8 | 8 | 12 | 100 + 8 |
| held-out 40 | 29 | 5 | 2 | 4 | 34 + 2 |
| GitHub 40 | 32 | 2 | 0 | 6 | 34 + 0 |

- Totals: 153 keep, 15 re-point, 10 replace and 22 remove, which sums to 200. The old "152" was the count before the override.
- Removals lean toward misses: 8 of 22 (36%) against 25% for the whole set, and all 4 held-out removals were misses. That is why the second readers are blind to results.

## 4. Test-file definition (PF G)

A file is a test if any of 8 rules holds: R1-R7 as before, plus R8 for test inputs. R8 covers files named in vitest `setupFiles`, fixtures a test loads by path, and packages that exist only to be tested.

- R8 adds 28 zod files (299 lines), and none of them holds a gold.
- Library code is now 1,015 files and 224,614 non-blank lines (script recount by `index.py` gate_n, 2026-11-23).
- `src/flask/testing.py` stays library code, on the `test_signal` allow-list.

## 5. The one run (PF I)

- Rows:
  - **N:** the fixed index, collapse on.
  - **N-raw:** the same with collapse off.
  - **6d\*:** `M1/run-1/6d.json` re-scored.
  - **e\*:** info only, labelled `mixed-run`.
- The bar needs all six:
  - The gate is clean, including `test_signal` and `gap18` = 0.
  - Every changed question has two blind reads.
  - GitHub-r9 common: N ≥ 6d\*.
  - Dev-r9: losses ≤ fixes.
  - Held-out-r9: N ≥ 6d\*.
  - Run 2 from an empty store shows 0 flips.

## 6. Open doubts

- With 34 GitHub questions, ±2 is still noise.
- Re-pointed golds may move old 6d's score by chance.
- Collapse can drop a hit; N-raw shows how often.
- An empty run-2 store doubles embed time, to about 4,000 s.
- The rev1 brief numbers the owner's rulings "2" and "3"; both match old question 3 (PF D).

NEXT: owner gives the design go on revision 1, then `lane-split` cuts build steps 1-7 into lanes.
REPORT COMPLETE
