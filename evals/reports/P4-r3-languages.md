# REPORT qf-proto-p4-r3

STATUS: BLOCKED before the first test

## 1. Result

- Changed: only the new venv `p4-chunking/.venv-app` (app pins tree-sitter 0.21.3 family, tokenizers 0.23.3, python-dotenv, pytest).
- Verified: the app's `walker` and `chunker` import read-only in `.venv-app`; `LANGUAGE_MAP` keys are python, javascript, typescript.
- Blocker: 8 files this brief tells me to change are sealed by `script_seal`; only the owner can thaw them.
- Next: the owner thaws the 8 files below, then this lane restarts at step 1 (`units.py` tests).

## BRIEF-WRONG

BRIEF-WRONG p4-r3-languages.md:17-18 observed=8 of the files listed under "Where (write only these)" are sealed by earlier lanes, and the Edit hook denies writes to them.

The hook said, for `shared/test_scorer.py`: "is sealed. Lane `qf-proto-p4-r1` wrote it, and its report ... ended with REPORT COMPLETE on `2026-11-19`." It also said: "Only the owner reopens it."

Output of `script_seal.py status`, run from `p4-chunking/`:

| File | Sealed by round |
|---|---|
| `shared/test_scorer.py` | lane-qf-proto-p4-r1 |
| `shared/fetch_corpus.sh` | lane-qf-proto-p4-r1 |
| `text-splitter/main.py` | lane-qf-proto-p4-r2-textsplit |
| `text-splitter/test_main.py` | lane-qf-proto-p4-r2-textsplit |
| `chonkie/main.py` | lane-qf-proto-p4-r2-chonkie |
| `chonkie/test_main.py` | lane-qf-proto-p4-r2-chonkie |
| `llamaindex/main.py` | lane-qf-proto-p4-r2-llamaindex |
| `llamaindex/test_main.py` | lane-qf-proto-p4-r2-llamaindex |

These files are not sealed: `shared/scorer.py`, `shared/cases.json`, `line-windows/main.py`, `line-windows/test_main.py`.

I did not try to get around the seal. The first test (for `units.py`) has to go into `shared/test_scorer.py`, so the TDD loop cannot start without a thaw.

How to unblock (owner only, from the hook's own text): run `go_ledger.py phase --file <path> --step thaw` for each file, give a go, then run `script_seal.py thaw <path>`. A lane card with `thaw=<path>` lines also works.

## What I found before the stop (useful for the restart)

- `MAX_FILES` default is 500 (`config.py:78`), and `walk_repo` stops at that many files (`walker.py:159-164`). A repo of up to about 3,000 files needs `MAX_FILES` raised in the `units.py` process. That is a config value, not an app code edit, but it needs the owner's ruling.
- The app's tokenizer cache is missing on this machine. `EMBED_CACHE_DIR` defaults to `<app>/models` (`config.py:117`), and Glob `models/**/tokenizer.json` in the app found nothing. So the 50-unit comparison (brief step 3) needs a downloaded copy of the file fastembed loads.
- Hugging Face API, live lookup on 2026-11-19: `BAAI/bge-small-en-v1.5` is at `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, and `Qdrant/bge-small-en-v1.5-onnx-Q` is at `aa8f8b060edb00e03bfdd08813a2949946c8ba55`. Both have a `tokenizer.json`. Which repo fastembed loads for this model is not checked here (fastembed is not installed in any lab venv), so that is unverified.
- The tokenizer removes a form feed instead of treating it as a space: `'w w\x0cw w'` gives `['[CLS]', 'w', 'w', '##w', 'w', '[SEP]']`. The P4-B2 real-code twins must be hand-counted with that in mind.
- `_chunk_by_ast` returns `chunk_type` but not the tree-sitter node type (`chunker.py:283-291`). The plan for `units.py` is to record the node type by wrapping `_extract_name` inside its own process; the app calls it once per emitted unit (`chunker.py:281`).
- The experiment-protocol skill wants a `PROPOSAL.md` and an approval before any run, but the brief limits writes to the paths it lists. Plan: put the proposal (tier 0, metrics, corpus, 2 runs) in this report and treat the owner's go on the fixed plan as the approval. This needs a yes at restart.

## Sections 2-7

Not started. There is no corpus, no runs, no tests and no mutation table yet.

NEXT: Owner thaws the 8 sealed files listed above, then this lane restarts at build step 1.
