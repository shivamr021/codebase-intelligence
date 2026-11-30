"""
core/ingestion/windows.py — the R1c chunk units: whole-line windows with a `file :: name` header.

Copied from the lab (the source of truth, ADR 0001):
  - line-windows/main.py `make_splitter` (overlap 0): greedy whole-line windows that grow
    while their text fits the limit;
  - shared/retrieval.py `name_header`: the header line `file :: name`;
  - swap-rerun/r8/header_h.py `header` with fixplan/index.py `finalize_n`: every piece starts
    with its own header, and windows are sized with the header counted.
Together: each chunker unit becomes the windows of its whole lines, sized so that
header + window fits WINDOW_TOKENS, each window's text = header + its lines.

Tokens are counted with the bge-small tokenizer (lab R.pinned_tokenizer: truncation and
padding off, the 2 special tokens counted), read from the baked model cache.
"""

import threading
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

import config  # EMBED_CACHE_DIR is read at first count, not at import

WINDOW_TOKENS = 512  # lab R.LIMIT and header_h.CAP: the bge-small window, 2 special tokens included
TOKENIZER_REPO = "Qdrant/bge-small-en-v1.5-onnx-Q"  # lab header_h.EMBED_MODEL id; its tokenizer.json is baked

_tokenizer = None
_lock = threading.Lock()


def name_header(file: str, name: str) -> str:
    """The header line every piece starts with (lab retrieval.name_header)."""
    return f"{file} :: {name}"


def count_tokens(text: str) -> int:
    """bge-small tokens in text, specials included, never truncated (lab engine.counter)."""
    global _tokenizer
    with _lock:
        if _tokenizer is None:
            from tokenizers import Tokenizer
            repo = Path(config.EMBED_CACHE_DIR, "models--" + TOKENIZER_REPO.replace("/", "--"))
            snapshot = (repo / "refs" / "main").read_text().strip()
            tok = Tokenizer.from_file(str(repo / "snapshots" / snapshot / "tokenizer.json"))
            tok.no_truncation()
            tok.no_padding()
            _tokenizer = tok
    return len(_tokenizer.encode(text).ids)


def line_windows(lines: list[str], start: int, end: int, limit: int,
                 count: Callable[[str], int]) -> list[tuple[int, int, str]]:
    """(first line, last line, text) of each window over lines start..end (1-based), lab make_splitter, overlap 0."""
    out, first = [], start
    while first <= end:
        last = first
        while last < end and count("\n".join(lines[first - 1:last + 1])) <= limit:
            last += 1
        out.append((first, last, "\n".join(lines[first - 1:last])))
        if last == end:
            break
        first = last + 1
    return out


def unit_pieces(chunk: dict, lines: list[str], count: Callable[[str], int] = count_tokens,
                limit: int = WINDOW_TOKENS) -> list[dict]:
    """One chunker unit -> its headed windows; every other chunk field is kept.
    Windows cover the unit's full node span (`_node_end_line`, else end_line), so the lines a cut unit's
    text left out are still stored; `_node_end_line` itself never reaches a piece."""
    head = name_header(chunk["file_path"], chunk["name"]) + "\n"
    end = chunk.get("_node_end_line", chunk["end_line"])
    windows = line_windows(lines, chunk["start_line"], end, limit, lambda text: count(head + text))
    base = {k: v for k, v in chunk.items() if k != "_node_end_line"}
    return [dict(base, start_line=first, end_line=last, text=head + body) for first, last, body in windows]


def headed_windows(chunks: Iterable[dict], file_list: list[dict]) -> Iterator[dict]:
    """The pieces of a chunk stream; each file is read once, as the chunker reads it."""
    paths = {f["rel_path"]: f["path"] for f in file_list}
    current, lines = None, []
    for chunk in chunks:
        if chunk["file_path"] != current:
            current = chunk["file_path"]
            with open(paths[current], encoding="utf-8", errors="replace") as fh:
                lines = fh.read().split("\n")
        yield from unit_pieces(chunk, lines)
