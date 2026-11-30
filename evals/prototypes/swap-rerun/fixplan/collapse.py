"""Two-way overlap collapse after the reranker (QAD19 fix 3, PF A4). Pure data: no model and no files.
Walk the top 50 ranked pieces, drop any piece that shares a line with a higher kept piece in the same repo and file,
and return the first 5 kept. L7 `overlap` (r2collapse.py:9) plus a repo key; lines are start_line..read_end_line."""
import sys

sys.dont_write_bytecode = True

WALK = 50


def _read_end(piece):
    if "read_end_line" not in piece:
        raise ValueError(f"piece {piece.get('id')!r} has no read_end_line")
    return piece["read_end_line"]


def _overlaps(a, b):
    return (a["repo"] == b["repo"] and a["file"] == b["file"]
            and a["start_line"] <= _read_end(b) and _read_end(a) >= b["start_line"])


def collapse_top(ranked, k=5):
    """The first `k` pieces of the top 50 that overlap no higher kept piece; fewer when fewer survive."""
    kept = []
    for piece in ranked[:WALK]:
        _read_end(piece)
        if len(kept) < k and not any(_overlaps(piece, higher) for higher in kept):
            kept.append(piece)
    return kept
