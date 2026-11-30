# Line windows (baseline)

## What it shows

This is our own splitter. It is the baseline that each library in round 2 must match. It cuts a function into windows of whole lines. Each window grows one line at a time while its text fits the token limit. The model's own `tokenizer.json` counts the tokens, and the 2 special tokens count against the limit.

The run compares this splitter with today's char cut, which cuts each function at 3000 characters (`chunker.py:260-264` in the app).

## Setup

```bash
cd ..   # p4-chunking/
uv venv --python 3.11
uv pip install -r line-windows/requirements.txt
bash shared/fetch_corpus.sh
```

## Run

```bash
../.venv/bin/python main.py
```

The run does all cases and both repositories twice.

## What to look for

| Output | What it tests |
|---|---|
| Case Report | Each of the 9 P4 cases, PASS or FAIL for the char cut (before) and the line windows (after) |
| Failure Details | For each failed case: the expected windows, the windows that came out, and why it failed |
| Repo tables | Rules 1-3 on psf/requests and pallets/flask with the real tokenizer and a limit of 512 |
| Score bars | The part of all chunks that fit the limit |
| Repeat runs | "stable" when run 1 and run 2 give the same outputs, seconds excluded |

## Expected output

See `output-1.md`. The line windows pass 9/9 cases. On both repositories they have 0 chunks over the limit, 0 chunks with wrong lines, and 0 lines lost.

## Key takeaway

Whole-line windows meet rules 1-3 on both repositories. They make 20 more chunks in requests and 18 more in flask than the char cut.

Limit: no test covers an overlap together with a line over the limit. The code always moves forward at least 1 line, so it cannot loop. But it can make a short window that repeats lines (`DEFER:P4-proto-overlap-long-line`).
