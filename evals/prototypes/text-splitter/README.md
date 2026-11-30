# text-splitter (semantic-text-splitter `CodeSplitter`)

## What it shows

This prototype measures one library, `semantic-text-splitter` 0.33.3, with its `CodeSplitter` and the Python grammar. The shared scorer in `shared/scorer.py` gives the numbers. The line-window baseline in `line-windows/` is the "before" side.

The library cuts a function where its syntax tree says. It returns character offsets. Our wrapper adds the start offset of the unit in the file, then maps the offsets to lines with `offsets_to_chunks`. The run scores two modes:

- raw: the offsets as the library gives them. This is the main number.
- snapped: each chunk starts at the start of its first line and ends at the end of its last line. Rule 2 is then true by construction, but rule 1 can fail, and the run counts it.

The library sizes each chunk with our own token counter (`from_callback`), so the 2 special tokens count. The library counts overlap in tokens, not lines. The wrapper always gives it 0, so case P4-E4 cannot pass.

## Setup

```bash
cd text-splitter
uv venv --python 3.11
uv pip install semantic-text-splitter tokenizers tree-sitter tree-sitter-python rich pytest
cd ..
bash shared/fetch_corpus.sh
```

This folder has its own `.venv`, because the round-2 libraries need different package versions.

## Run

From `p4-chunking/`:

```bash
text-splitter/.venv/bin/python text-splitter/main.py
text-splitter/.venv/bin/python -m pytest -q -p no:cacheprovider shared text-splitter
```

The run does all cases and both repositories two times.

## What to look for

| Output | What it tests |
|---|---|
| Case Report | Each of the 9 P4 cases: PASS or FAIL for the line windows (before), raw (after) and snapped |
| Failure Details | For each failed case: the expected windows, the windows that came out, and why it failed |
| Repo tables | Rules 1-3 on psf/requests and pallets/flask with the real tokenizer and a limit of 512, for all three |
| Score bars | The part of all chunks that fit the limit, and the part with the right lines |
| Repeat runs | "stable" when run 1 and run 2 give the same outputs, seconds excluded |

## Expected output

See `output-1.md`. Raw and snapped each pass 7/9 cases. P4-E4 and P4-B1 fail. Raw has 0 chunks over the limit and 0 lines lost, but 65 chunks in requests and 45 in flask start or end inside a line. Snapped has 0 wrong chunks, but 6 chunks in requests and 8 in flask go over 512 tokens.

## Key takeaway

The library loses no line, but it cuts inside lines. Raw mode breaks rule 2, and snapped mode breaks rule 1. The line-window baseline stays the only one with 0 / 0 / 0 on both repositories.
