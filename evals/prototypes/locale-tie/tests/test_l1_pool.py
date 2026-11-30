"""L1: locale name added to the BM25 text of that file's chunks only; BM25 leg and RRF re-run, vector leg unchanged."""
from lt_core import l1_pool

CHUNKS = [  # hand-built corpus: ids a, b, c (c is eo.ts), d
    {"id": "a", "file": "src/core.ts", "text": "function alpha return beta"},
    {"id": "b", "file": "src/util.ts", "text": "function gamma return delta"},
    {"id": "c", "file": "src/locales/eo.ts", "text": "const error invalid string"},
    {"id": "d", "file": "src/other.ts", "text": "const value number zero"},
]
VEC = ["b", "a", "c", "d"]  # saved vector leg, best first


def test_new_middle_a_question_naming_the_language_lifts_the_locale_file_through_bm25_and_rrf():
    # Without names no chunk holds "esperanto": BM25 leg empty, pool = vector order.
    assert l1_pool(CHUNKS, VEC, "Which file holds Esperanto text", {}) == ["b", "a", "c", "d"]
    # With the name on eo.ts chunks: BM25 leg = [c]; RRF c = 1/63 + 1/61 = 0.03226 > b = 1/61 = 0.01639.
    got = l1_pool(CHUNKS, VEC, "Which file holds Esperanto text", {"src/locales/eo.ts": "Esperanto"})
    assert got == ["c", "b", "a", "d"]
