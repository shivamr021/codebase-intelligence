"""L2: add delta to the reranker logit of a chunk whose locale name shares a word with the question."""
from lt_core import l2_order

ORDER = ["x", "y", "z"]          # 6d order, best first
SCORES = [1.00, 0.95, 0.92]      # reranker logits, aligned
NAMES = {"y": "French (Canada)", "z": "Khmer"}   # chunk id -> locale name (L1 table)


def test_new_middle_matching_the_question_word_lifts_the_locale_chunk_by_delta_only_when_it_crosses():
    q = "Which file translates the error messages into Khmer"
    assert l2_order(ORDER, SCORES, NAMES, q, 0.1) == ["z", "x", "y"]   # z = 0.92 + 0.1 = 1.02 > 1.00
    assert l2_order(ORDER, SCORES, NAMES, q, 0.05) == ["x", "z", "y"]  # z = 0.97 < 1.00 but > 0.95
    assert l2_order(ORDER, SCORES, NAMES, "Which file validates strings", 0.7) == ORDER  # no name word in question
