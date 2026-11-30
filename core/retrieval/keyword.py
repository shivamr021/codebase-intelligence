"""
core/retrieval/keyword.py — the BM25 leg of the R1c search.

Copied from the lab (ADR 0001, shared/bm25.py): the code-token rule and BM25Okapi with its
defaults; a search returns the pieces scoring above 0, best first, ties in corpus order.

The index is built from the piece texts stored in Qdrant, so it survives a restart with no
file of its own and never touches the repo metadata payload. It is kept in memory per
(collection, commit) and dropped whenever the embedder writes to that collection.

Corpus order (the tie order) is (file, start line, end line, name): the lab used upload order,
which an incremental ingest no longer has as one sequence.
"""

import re
import threading
from collections import OrderedDict

import numpy as np
from qdrant_client.models import FieldCondition, Filter, MatchValue

WORD = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*|[0-9]+")
CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
SCROLL_PAGE = 1000  # points per scroll page when loading a corpus

MAX_BM25_INDEXES = 8  # (collection, commit) indexes kept in memory, least recently used evicted first (F7)

_cache: "OrderedDict[tuple[str, str | None], BM25Index]" = OrderedDict()  # least recently used first
_writes: dict[str, int] = {}  # writes seen per collection, so an index built across a write is not kept
_lock = threading.Lock()


def code_tokens(text: str) -> list[str]:
    """Each identifier or number, lowercased; when it splits into 2 or more parts (on _ and $,
    at camelCase and ACRONYMWord boundaries), each lowercased part follows it."""
    out = []
    for word in WORD.findall(text):
        out.append(word.lower())
        parts = [p.lower() for piece in re.split(r"[_$]+", word) for p in CAMEL.split(piece) if p]
        if len(parts) > 1:
            out += parts
    return out


class BM25Index:
    """One corpus of (point id, payload); search gives the ids scoring above 0, best first."""

    def __init__(self, docs: list[tuple[str, dict]]):
        from rank_bm25 import BM25Okapi
        self.docs = docs
        self.bm25 = BM25Okapi([code_tokens(p["text"]) for _, p in docs]) if docs else None

    def search(self, question: str, k: int) -> list[tuple[str, dict]]:
        if self.bm25 is None:
            return []
        scores = self.bm25.get_scores(code_tokens(question))
        order = np.argsort(-scores, kind="stable")[:k]
        return [self.docs[i] for i in order if scores[i] > 0]


def _corpus(client, coll: str, commit_hash: str | None) -> list[tuple[str, dict]]:
    flt = Filter(must=[FieldCondition(key="commit_hash", match=MatchValue(value=commit_hash))]) if commit_hash else None
    docs, offset = [], None
    while True:
        page, offset = client.scroll(coll, scroll_filter=flt, limit=SCROLL_PAGE, offset=offset,
                                     with_payload=True, with_vectors=False)
        docs += [(str(p.id), p.payload) for p in page]
        if offset is None:
            break
    return sorted(docs, key=lambda d: (d[1]["file_path"], d[1]["start_line"], d[1]["end_line"], d[1]["name"]))


def search(client, coll: str, commit_hash: str | None, question: str, k: int) -> list[tuple[str, dict]]:
    """The BM25 top k of one collection (only `commit_hash` points when given)."""
    key = (coll, commit_hash)
    with _lock:
        index, generation = _cache.get(key), _writes.get(coll, 0)
        if index is not None:
            _cache.move_to_end(key)  # now the most recently used
    if index is None:
        index = BM25Index(_corpus(client, coll, commit_hash))
        with _lock:
            if _writes.get(coll, 0) == generation:  # no write landed while it was built
                _cache[key] = index
                _cache.move_to_end(key)
                while len(_cache) > MAX_BM25_INDEXES:
                    _cache.popitem(last=False)
    return index.search(question, k)


def forget(coll: str) -> None:
    """Drop every cached index of a collection (called after each write to it)."""
    with _lock:
        _writes[coll] = _writes.get(coll, 0) + 1
        for key in [key for key in _cache if key[0] == coll]:
            del _cache[key]
