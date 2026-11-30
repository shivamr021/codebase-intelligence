# REPORT qf-proto-p4-r1

STATUS: BLOCKED before the first test

## 1. Result
- Changed: venv, pinned clones, tokenizer, `shared/cases.json`, `shared/fetch_corpus.sh`, `line-windows/requirements.txt`, `.gitignore`.
- Verified: `shared/fetch_corpus.sh` exit 0; requests at `3c7baaa05ab4`, flask at `49943b5a9441`; tokenizer.json 711396 bytes.
- Blocker: hook `script_seal` denies writing `shared/test_scorer.py`; this session was not launched as a TDD lane.
- Next: relaunch this brief via `herdr_lane_up.py` as a test lane with `skills=tdd` and a passing review.

## BLOCKER
Writing the first test, `/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/test_scorer.py`, was denied. The hook said, verbatim:

```
PreToolUse:Write hook error: script_seal: /home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/test_scorer.py is a test file, and this session is not a TDD lane (its brief /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/p4-r1-harness.md is not test work). Test files are written only by a lane that herdr_lane_up.py launched with a test brief (skills=tdd and a passing review), so the TDD rules hold even when nobody repeats them. Put this work in a test brief and launch it as its own lane.
```

The contract says never to route around a hook. The brief's R4 order (one red test before any code, `p4-r1-harness.md:51`) means I cannot write `scorer.py` or `main.py` first either. So I stopped before any product code. None of the STOP bar is met: there are no tests, no scorer, no baseline run, and no `output-1.md`.

## What exists now (all under `/home/anshu0312/personal/ai-feature-lab/p4-chunking/`)
| Path | State |
|---|---|
| `.venv/` | `uv venv --python 3.11`, exit 0. Installed: tree-sitter 0.26.1, tree-sitter-python 0.25.0, tokenizers 0.23.3, rich 15.0.0, pytest 9.2.0 |
| `.gitignore` | `.venv/`, `shared/data/`, `__pycache__/` |
| `shared/fetch_corpus.sh` | clones both pinned repos and downloads `BAAI/bge-small-en-v1.5` `tokenizer.json`; ran with exit 0 |
| `shared/data/` | `requests/`, `flask/`, `tokenizer.json` |
| `shared/cases.json` | the 9 P4 rows from `P4-impl.md:35-43`, with hand-derived expected windows, limit 18 (4 lines × 4 words + 2 special tokens) |
| `line-windows/requirements.txt` | rich, tokenizers, tree-sitter, tree-sitter-python, pytest (no pins, per the template) |

Not written: both READMEs, `scorer.py`, `test_scorer.py`, `main.py`, `test_main.py`, `output-1.md`, `REPORT.md`, and the lab index `ai-feature-lab/README.md`.

## Design already worked out (for the relaunched lane)
- **Splitter interface:** `splitter(source, unit_start, unit_end, limit) -> list[(start_line, end_line[, text])]`. The optional text lets rule 2 catch a splitter that reports wrong line numbers. Round 2 libraries get an `offsets_to_chunks(source, [(start_off, end_off)])` adapter. Cases need overlap, so the case runner takes a factory `make_splitter(count_tokens, overlap)`.
- **Lines:** split on `"\n"` only (P4-B2). Token count = `len(tok.encode(text).ids)` with truncation and padding off; that includes [CLS] and [SEP], which are the 2 special tokens. The fake tokenizer for the cases is `len(text.split()) + 2`.
- **Reproducing 152 / 229:** `CharCutSplitter` copies `_chunk_by_ast` from `chunker.py:190-302` at `5667733`: `function_definition` nodes only, cut at 3000 chars plus `"\n... [truncated]"`. Coverage aligns the chunk's lines with the file's lines. A line counts as covered when its chunk line is a substring of the file line, which keeps the partly cut last line. That matches the old formula `(end-start+1) - text.count("\n")` (`sweep.py:30`) in both cut cases. A separate count records lines that were cut short.
- **Corpus:** both repos are Python only. `fd -e js -e ts -e jsx -e tsx` found no files in either, so only the Python grammar is needed.
- **Test plan (14, as the brief lists):** middle 2 (P4-M2, char-cut gives 152 / 229); edge 7 (P4-E1, E2, E3, E4, E6, E7, plus touching windows give 0 lost); bad 5 (P4-B1, P4-B2, plus a splitter that drops a line, one that reports wrong lines, one that returns an over-limit chunk).

## Proposals (brief and template gaps, not edits)
- The `tdd` skill rule 6 says "A lane stops after its failing tests for owner review, before any product code". The brief (`p4-r1-harness.md:51`) wants red→green for every test in one lane. The relaunch brief should say which rule wins.
- `P4-libs-research.md:51` says LlamaIndex and Chonkie cannot share one venv. Brief line 20 says one venv. Round 2 needs one venv per library.

NEXT: orchestrator relaunches `p4-r1-harness.md` via `herdr_lane_up.py` as a test lane (skills=tdd, passing review), resuming from this report.
REPORT COMPLETE
