# REPORT RT-FIX2: closing the four round-2 BLOCK lines in the split generator

## Header
- Files changed: 2 generator scripts (`split-p4/tools/gen.py`, `split-p4/tools/briefs.py`) and 6 regenerated outputs (`split-plan.json`, `.pieces-meta.json`, `LANE-RT-Q.md`, `LANE-RT-I.md`, `LANE-RT-R.md`, `LANE-RT-X.md`).
- Blockers: 4 FIXED, 0 MAP-CHANGE, 0 DISPUTED.
- Proposed rows: 0. No PROPOSED-ROW content exists, so none appears in any brief.
- Open questions: 1, non-blocking (see the last section).

## Result
- All four round-2 blockers are fixed inside rows the signed map already gives each lane.
- `split_check.py` prints `PASS` with exit 0, and all 20 briefs pass preflight with 0 `FAIL` lines.
- `LANE-RT-T.md` and `LANE-RT-C.md` show 0 changed lines, and the map's sha256 is unchanged.
- Next: the owner reads the four changed RT briefs and decides on CK-RED launch.

## BLOCK lines (one per round-2 BLOCK)
Before applying any fix, I read the code or design line each BLOCK cites.

- **RT-Q — FIXED.** `REVIEW-RT-Q-r2.md:45`.
  - Fact checked: `OWNERSHIP-MAP.md:16` says S-Q `--freeze` runs "all checks, then writes", and rows 9-11, 13, 14, 45, 46 and 59 are all RT-Q bad rows (`OWNERSHIP-MAP.md:34-39,70,71,84`).
  - Fix: the trap now makes each refusal row (9-11, 13, 14, 45, 46, 59) run both `--dry-run` and `--freeze` on the same bad draft, and assert the folder is byte-identical after each run (`LANE-RT-Q.md:121`).
  - Applied in `tools/briefs.py:117`, because the traps are held only in `briefs.py` `RT_EXTRA`; `gen.py` has no trap text.
- **RT-I — FIXED.** `REVIEW-RT-I-r2.md:57`.
  - Fact checked: `coverage.py:271` reads `units += [as_unit(... "whole-class", part=3) ...]`, and map row 57 (`OWNERSHIP-MAP.md:82`) names that break.
  - Fix: there is a new `existing:` line that breaks `coverage.py:271`; `test_index.py::test_lines_row_n_keeps_head_method_whole_class_pieces` must then go red (`LANE-RT-I.md:79`). The Goal now says rows "22-26, 57" (`LANE-RT-I.md:23`).
  - Applied in `tools/briefs.py:150` (the existing line) and `tools/gen.py:82` (the Goal rows).
- **RT-R — FIXED.** `REVIEW-RT-R-r2.md:51`.
  - Facts checked:
    - `coverage.py:393-396` seeds `self.v` from `R/freeze`'s `vectors.npy` when the embed settings match.
    - `PROOF-P4-fixplan.md:36` says "Run 2 starts from an empty vector store ... no start cache".
    - Map row 60 is RT-R's (`OWNERSHIP-MAP.md:85`).
  - Fix, in four places:
    - Goal rows "37-44, 52, 53, 60" (`LANE-RT-R.md:23`).
    - A new What varies reason line for row 60 (`LANE-RT-R.md:83`).
    - The bad total is now 8 (`LANE-RT-R.md:85`), and rows 42 and 60 use `test_run_store_…` (`LANE-RT-R.md:86`).
    - The trap cites `coverage.py:393-396` (`LANE-RT-R.md:110`).
  - Applied in `tools/gen.py:86` (Goal) and `tools/briefs.py:133,159-162` (trap and What varies).
- **RT-X — FIXED.** `REVIEW-RT-X-r2.md:76`.
  - Fact checked: `OWNERSHIP-MAP.md:16` makes a refused `--freeze` write nothing. Inside a refused run, a library file being accepted therefore has no observable result.
  - Fix: rows 12 and 48 now need a paired run on the same fixture with the test-file record removed. In that run `--freeze` exits 0 and the written r9 file holds the library span (`LANE-RT-X.md:98`). The Edges reason names that pairing (`LANE-RT-X.md:66`). The controls for rows 27 and 28 are unchanged in substance.
  - Applied in `tools/briefs.py:142` (Edges reason) and `tools/briefs.py:218` (trap).

## Per-file changed lines (diff against `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/rtfix2-before/`, counted as `<`/`>` lines)
| file | changed lines | traced to |
|---|---|---|
| `split-plan.json` | 4 | RT-I and RT-R Goal rows (the `meta.rows` and `goal` fields) |
| `.pieces-meta.json` | 4 | the same two `rows` fields |
| `LANE-RT-Q.md` | 2 | RT-Q (`:121`) |
| `LANE-RT-I.md` | 3 | RT-I (`:23`, `:79`) |
| `LANE-RT-R.md` | 10 | RT-R (`:23`, `:83-86`, `:110`) |
| `LANE-RT-X.md` | 4 | RT-X (`:66`, `:98`) |
| `LANE-RT-T.md` | 0 | — |
| `LANE-RT-C.md` | 0 | — |
| every other `LANE-*.md` | 0 | — |

Every change traces to one of the four BLOCK lines: 0 untraced changes. The `REVIEW:` line in every RT brief is unchanged (each `diff` showed 0 `REVIEW:` lines).

## Coverage table (map rows 1-60, each in exactly one RT brief's rows table, lane same as in the map)
| brief | rows |
|---|---|
| RT-T | 15-21, 49, 50, 55, 56, 58 (12) |
| RT-Q | 1-11, 13, 14, 45-47, 54, 59 (18) |
| RT-I | 22-26, 57 (6) |
| RT-C | 29-36 (8) |
| RT-R | 37-44, 52, 53, 60 (11) |
| RT-X | 12, 27, 28, 48, 51 (5) |

The script printed `rows 60 bad []`, meaning 0 rows were missing, doubled or in the wrong lane. The counts match `OWNERSHIP-MAP.md:89`.

## Commands and exit codes
- Regenerate, from `split-p4/tools/`:
  - `python3 -I gen.py` → `pieces 23`, exit 0.
  - `python3 -I briefs.py` → `briefs written`, exit 0.
- VERIFICATION 1: `python3 /home/anshu0312/.local/share/mac_dotfiles/claude-config/skills-curated/lane-split/scripts/split_check.py /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/split-plan.json --root /home/anshu0312 --source /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/PROOF-P4-fixplan.md --source /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/P4-fixplan.md` → `PASS`, exit 0.
  - It passed on round 1 and ran after the last regeneration.
- VERIFICATION 2: `python3 ~/.claude/skills/lane-brief/scripts/brief_preflight.py LANE-<id>.md` ran on all 20 briefs that `briefs.py` writes, following `PROOF-P4-lanesplit.md:66` → 20 of 20 exit 0, 0 `FAIL` lines.
- VERIFICATION 3: `sha256sum split-p4/OWNERSHIP-MAP.md` → `cc2717c7eff6740092d69f895a52af61026dc05be80b9a54455ad022042626d7`, at both start and return.
- VERIFICATION 5: `diff -q` of `LANE-RT-T.md` and `LANE-RT-C.md` against the scratch copies → identical, exit 0.

## Declarations
- FALLBACK:TOOL codebase-memory→Read/rg because `split-p4/tools/` and `swap-rerun/` are not indexed (pre-declared in the brief).
- Before any change, scratch copies of `split-plan.json`, `.pieces-meta.json` and every `LANE-*.md` were saved to `/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lane-reports/rtfix2-before/`.
- No hand edits to any generated file. No commits. The map, DEC, GATES, the review reports and lab files were not touched.

## Open questions
- Q-1: the RT-Q Goal row list still omits row 59, because the RT-Q BLOCK line does not ask for it. Row 59 is in the brief's rows table and in the `:121` refusal list.
  - The same goes for two other review NOTEs: `REVIEW-RT-Q-r2.md:48-49` and `REVIEW-RT-I-r2.md:62-65`.
  - Default: leave them as review NOTEs, below this lane's bar.
  - blocking: no.

NEXT: The owner reads the four changed RT briefs (Q, I, R, X) and gives or withholds the CK-RED launch go.
REPORT COMPLETE
