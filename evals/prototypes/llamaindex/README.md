# LlamaIndex CodeSplitter (round 2)

## What it shows

This prototype measures one library, LlamaIndex `CodeSplitter` from `llama-index-core` 0.14.26. It uses the shared scorer and compares the library with our line-window baseline. The library gets the lines of one function at a time. The model's own `tokenizer.json` sets the size, and the 2 special tokens count against the limit.

The library gives back text only, with no positions. Our wrapper finds each piece in the function text, in order, and maps it back to the line numbers of the file. The wrapper never repairs a fault of the library. The run scores two modes:

- **raw**: the text exactly as the library gives it. This is the main number.
- **snapped**: each piece grows to whole lines. Then the text always matches the file lines (rule 2), but a piece can now go over the token limit (rule 1).

## Setup

```bash
cd ..   # p4-chunking/
uv venv --python 3.11 llamaindex/.venv
VIRTUAL_ENV=llamaindex/.venv uv pip install -r llamaindex/requirements.txt
bash shared/fetch_corpus.sh
```

This prototype has its own `.venv`. LlamaIndex needs `tree-sitter-language-pack<1.0`, and the other libraries need a newer one.

## Run

```bash
cd ..   # p4-chunking/
llamaindex/.venv/bin/python llamaindex/main.py
llamaindex/.venv/bin/python -m pytest -q -p no:cacheprovider shared llamaindex
```

The run does all cases and both repositories twice.

## What to look for

| Output | What it tests |
|---|---|
| Case Report | Each of the 9 P4 cases: PASS or FAIL for line windows (before), LlamaIndex raw (after) and LlamaIndex snapped |
| Case units whose parse raised | How many case units made the library stop with a parse error |
| Failure Details | For each failed case: the expected windows, the windows that came out, and why it failed |
| Repo tables | Rules 1-3 on psf/requests and pallets/flask with the real tokenizer and a limit of 512 |
| Score bars | The part of all chunks with the exact file lines, and the part within the limit |
| Repeat runs | "stable" when run 1 and run 2 give the same outputs, seconds excluded |

## Expected output

See `output-1.md`. LlamaIndex passes 0 of 9 cases in both modes, because the case files are not Python and the library stops on each one. On the repositories, raw mode keeps every chunk within the limit. But it removes the indent at the start of most chunks, so many chunks do not match the file lines. Snapped mode fixes the text, but 3 chunks per repository go over the limit and a few blank lines between chunks are lost.

## Key takeaway

`CodeSplitter` does not meet rules 1-3 in either mode. Our line windows meet all three on both repositories. The library also has no line overlap: it never reads `chunk_lines_overlap`, so case P4-E4 cannot pass.
