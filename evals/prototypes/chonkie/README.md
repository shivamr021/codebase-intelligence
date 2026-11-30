# Chonkie CodeChunker (round 2)

## What it shows

This prototype measures one library, Chonkie `CodeChunker` 1.7.0, with the shared P4 scorer. It compares the library with our line-window baseline on the 9 P4 cases and on two real repositories.

Our wrapper gives the function text to the library. The library returns UTF-8 byte offsets. The wrapper changes them to character offsets in the full file, then calls `offsets_to_chunks` from `shared/scorer.py`. The run scores two modes:

- **Raw**: the library's offsets as they come. This is the main number.
- **Snapped**: each chunk starts at the start of its first line and stops at the end of its last line. Rule 2 is true by construction in this mode. Rule 1 can fail more often, because the chunks get larger.

The chunker counts tokens with the scorer's own counter. Chonkie accepts a plain function as its tokenizer, so the cases and the repositories are sized with the same counter that scores them.

## Setup

```bash
cd chonkie/
uv venv --python 3.11
uv pip install "chonkie[code]" tokenizers tree-sitter tree-sitter-python rich pytest
.venv/bin/python -c "import tree_sitter_language_pack as t; t.download_all()"
```

The last line downloads the grammars one time, into `~/.cache/tree-sitter-language-pack/v1.25.2/libs`. Chonkie downloads all grammars when it finds 19 or fewer in the cache (`chonkie/chunker/code.py:106-108`). After this step, the runs use the cache and do not use the network.

This folder has its own `.venv`. Chonkie needs a newer `tree-sitter-language-pack` than LlamaIndex, so the two libraries cannot share one.

## Run

```bash
cd ..   # p4-chunking/
chonkie/.venv/bin/python chonkie/main.py
chonkie/.venv/bin/python -m pytest -q -p no:cacheprovider shared chonkie
```

The run does all cases and both repositories two times, and compares the two runs.

## What to look for

| Output | What it tests |
|---|---|
| Case Report | Each of the 9 P4 cases: line windows (before), Chonkie raw (after), the delta, and Chonkie snapped |
| Failure Details | For each failed case: the expected windows, the windows that came out, and why it failed |
| Repo tables | Rules 1-3 on psf/requests and pallets/flask with the real tokenizer and a limit of 512 |
| Score bars | The part of all chunks that fit the limit, and the part with the right lines |
| Repeat runs | "stable" when run 1 and run 2 give the same outputs, seconds excluded |

## Expected output

See `output-1.md`. Chonkie raw passes 6/9 cases. On requests it has 4 chunks over the limit, 29 chunks with wrong lines and 0 lines lost. On flask it has 1, 21 and 0. Snapped mode has 0 chunks with wrong lines, but 5 chunks over the limit in each repository.

## Key takeaway

Chonkie loses no line, but it does not meet rule 1 or rule 2. Its size is an estimate in bytes, so some chunks go over the limit. Its cuts can fall inside a line. Snapping to whole lines fixes rule 2, but it makes more chunks go over the limit. Chonkie has no line overlap, so P4-E4 cannot pass.
