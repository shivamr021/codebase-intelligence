"""Tests for round 6 steps 6b-6d: the stack's top 50 re-sorted by a cross-encoder reranker.

Each test names the break it catches. Expected orders, ranks and counts are hand-worked from the
fixtures, never computed by rerank.py. The reranker models are faked at the outside boundary
(fastembed's TextCrossEncoder); everything else is the real code. Runs in .venv-app.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def piece(i, repo="r1", file="src/a.py"):
    """Candidate i: lines 10i..10i+5 of src/a.py, read to its end, text t<i>."""
    return {"id": f"c{i}", "repo": repo, "file": file, "start_line": 10 * i, "end_line": 10 * i + 5,
            "read_end_line": 10 * i + 5, "text": f"t{i}"}


def by_text(scores, default=0.0):
    """Fake scorer: each text's score from a dict, the rest `default`."""
    return lambda query, texts: [scores.get(t, default) for t in texts]


def ids(ranked):
    return [c["id"] for c in ranked]


def tiny_tokenizer(limit):
    """A real `tokenizers` word-level tokenizer: [CLS] query [SEP] doc [SEP], cut at `limit`."""
    from tokenizers import Tokenizer, models, pre_tokenizers, processors
    vocab = {w: i for i, w in enumerate(["[UNK]", "[CLS]", "[SEP]", "where", "is", "x", "a", "b", "c", "d", "e", "f", "g", "h"])}
    tok = Tokenizer(models.WordLevel(vocab, unk_token="[UNK]"))
    tok.pre_tokenizer = pre_tokenizers.Whitespace()
    tok.post_processor = processors.TemplateProcessing(single="[CLS] $A [SEP]", pair="[CLS] $A [SEP] $B:1 [SEP]:1",
                                                       special_tokens=[("[CLS]", 1), ("[SEP]", 2)])
    tok.enable_truncation(max_length=limit)
    return tok


class FakeCrossEncoder:
    """Stands in for fastembed's TextCrossEncoder: records how it was built and what it scored;
    a document's score is its length in characters."""
    made = []

    def __init__(self, model_name, **kwargs):
        from types import SimpleNamespace
        self.model_name, self.kwargs, self.calls = model_name, kwargs, []
        self.model = SimpleNamespace(tokenizer=tiny_tokenizer(12))
        FakeCrossEncoder.made.append(self)

    def rerank(self, query, documents, batch_size=64):
        docs = list(documents)
        self.calls.append((query, docs))
        return iter([float(len(d)) for d in docs])


class TestRerankMiddle(unittest.TestCase):
    """Middle (round 6, 6b-6d): the reranker reaches into the whole top 50, not only the top 10."""

    def test_the_answer_at_rank_30_scored_highest_moves_to_rank_1(self):
        # Break: only the top 10 (or top k) re-sorted, so a rank-30 answer never moves; or the
        # sort ascending. Hand fixture: 40 candidates c1..c40, the answer is c30 (lines 300-305);
        # the fake scorer gives t30 1.0 and the rest 0.0. Query span 301-302. Before: rank 30.
        # After: c30 first, then c1..c29, c31..c40 in their old order; the strict rank is 1.
        from rerank import rerank
        from retrieval import first_hit_rank, span_hit
        query = {"repo": "r1", "file": "src/a.py", "start_line": 301, "end_line": 302}
        before = [piece(i) for i in range(1, 41)]
        after = rerank("how is the answer found", before, by_text({"t30": 1.0}))
        self.assertEqual((first_hit_rank(query, before, k=50, hit=span_hit), first_hit_rank(query, after, k=50, hit=span_hit)),
                         (30, 1))
        self.assertEqual(ids(after), ["c30"] + [f"c{i}" for i in range(1, 30)] + [f"c{i}" for i in range(31, 41)])

    def test_each_step_builds_its_pinned_model_from_local_files_and_returns_its_scores(self):
        # Break: a step mapped to the wrong model (6c and 6d swapped), the model fetched from the
        # network (local_files_only not set), the thread count dropped, or the scores of another
        # call returned. Hand values: 6b Xenova/ms-marco-MiniLM-L-6-v2, 6c
        # jinaai/jina-reranker-v1-turbo-en, 6d jinaai/jina-reranker-v2-base-multilingual; the fake
        # scores "a b" 3.0 and "c" 1.0 (their lengths).
        from rerank import CrossEncoderScorer
        FakeCrossEncoder.made.clear()
        got = [CrossEncoderScorer(step, "/models", 8, encoder_cls=FakeCrossEncoder)("where is x", ["a b", "c"])
               for step in ("6b", "6c", "6d")]
        self.assertEqual([(e.model_name, e.kwargs, e.calls) for e in FakeCrossEncoder.made],
                         [(name, {"cache_dir": "/models", "threads": 8, "local_files_only": True}, [("where is x", ["a b", "c"])])
                          for name in ("Xenova/ms-marco-MiniLM-L-6-v2", "jinaai/jina-reranker-v1-turbo-en",
                                       "jinaai/jina-reranker-v2-base-multilingual")])
        self.assertEqual(got, [[3.0, 1.0]] * 3)


class TestRerankEdges(unittest.TestCase):
    """Edge (round 6, 6b-6d): ties, short lists and the depth wall."""

    def test_equal_scores_keep_the_stacks_order(self):
        # Break: an unstable sort, a sort by text or id on ties, or a reversed tie order.
        # Hand fixture: c1..c5 scored 0.2, 0.9, 0.5, 0.9, 0.2 -> c2, c4 (0.9, old order), c3,
        # then c1, c5 (0.2, old order).
        from rerank import rerank
        got = rerank("q", [piece(i) for i in range(1, 6)], by_text({"t1": 0.2, "t2": 0.9, "t3": 0.5, "t4": 0.9, "t5": 0.2}))
        self.assertEqual(ids(got), ["c2", "c4", "c3", "c1", "c5"])

    def test_a_list_shorter_than_50_is_re_sorted_whole_and_none_is_lost(self):
        # Break: a list under 50 padded, cut to the top 10, or left unsorted because it is short.
        # Hand fixture: 7 candidates; t7 scores 3, t6 2, t5 1, the rest 0 -> c7, c6, c5, c1..c4.
        from rerank import rerank
        got = rerank("q", [piece(i) for i in range(1, 8)], by_text({"t7": 3.0, "t6": 2.0, "t5": 1.0}))
        self.assertEqual(ids(got), ["c7", "c6", "c5", "c1", "c2", "c3", "c4"])

    def test_candidate_51_never_enters_even_with_the_best_score(self):
        # Break: the depth wall off by one (51 read), or the whole fused list (up to 100) re-sorted.
        # Hand fixture: 60 candidates; t51 scores 9 and t50 scores 1, the rest 0. The result is
        # 50 long, starts with c50, holds no c51..c60, and keeps c1..c49 in order after c50.
        from rerank import rerank
        seen = []

        def score(query, texts):
            seen.append(len(texts))
            return by_text({"t51": 9.0, "t50": 1.0})(query, texts)
        got = rerank("q", [piece(i) for i in range(1, 61)], score)
        self.assertEqual((seen, ids(got)), ([50], ["c50"] + [f"c{i}" for i in range(1, 50)]))

    def test_an_input_over_the_models_limit_is_cut_at_the_limit_query_whole_and_counted(self):
        # Break: no cut recorded (the model's silent truncation hides it), the query cut instead
        # of the text, the cut one token short or long, or a fitting text cut too. Hand-worked with
        # the fake's tokenizer, limit 12: "where is x" is 3 tokens and the pair adds [CLS] and 2
        # [SEP], so a text fits in 6 tokens. "a b c d e f g h" (8) -> "a b c d e f"; "a b" stays.
        # Counts: 2 inputs, 1 cut, 0 still over the limit after the cut.
        from rerank import CrossEncoderScorer
        FakeCrossEncoder.made.clear()
        scorer = CrossEncoderScorer("6b", "/models", 8, encoder_cls=FakeCrossEncoder)
        scores = scorer("where is x", ["a b c d e f g h", "a b"])
        self.assertEqual((FakeCrossEncoder.made[0].calls, scores, scorer.limit, scorer.counts()),
                         ([("where is x", ["a b c d e f", "a b"])], [11.0, 3.0], 12,
                          {"inputs": 2, "cut": 1, "over_after_cut": 0}))


class TestRerank2k(unittest.TestCase):
    """Edge (round 6, step 6c-2k): the same jina-turbo model, its input limit raised to 2048."""

    def test_6c_2k_runs_the_6c_model_at_2048_tokens_so_a_text_6c_cuts_goes_in_whole(self):
        # Break: 6c-2k pointed at another model, the limit raised only in the counter (the model's
        # own tokenizer still cuts at its old 12), or the old limit kept. Hand fixture: the fake's
        # tokenizer starts at 12; "where is x" + "a b c d e f g h" is 3 + 3 + 8 = 14 tokens, so 6c
        # cuts it to "a b c d e f" and 6c-2k sends it whole: 0 cuts, the model's truncation 2048.
        from rerank import CrossEncoderScorer
        FakeCrossEncoder.made.clear()
        scorers = [CrossEncoderScorer(step, "/models", 8, encoder_cls=FakeCrossEncoder) for step in ("6c", "6c-2k")]
        for s in scorers:
            s("where is x", ["a b c d e f g h"])
        self.assertEqual([(e.model_name, e.calls[0][1], e.model.tokenizer.truncation["max_length"], s.limit, s.counts()["cut"])
                          for e, s in zip(FakeCrossEncoder.made, scorers)],
                         [("jinaai/jina-reranker-v1-turbo-en", ["a b c d e f"], 12, 12, 1),
                          ("jinaai/jina-reranker-v1-turbo-en", ["a b c d e f g h"], 2048, 2048, 0)])


def unit_piece(i, unit, start):
    """Window i of unit `unit` (starting at line `start`) in src/a.py, text t<i>."""
    return dict(piece(i), name=unit, unit_start=start)


class TestSiblingWindows(unittest.TestCase):
    """Step 6r2 (miss repair): the other windows of the reranked top 10's units join the re-sort."""

    def test_a_gold_window_outside_the_50_but_in_the_top_units_unit_lands_first(self):
        # Break: siblings never added, added but never scored, or scored but put after the 50.
        # Hand fixture: 3 candidates c1 (unit U, line 1), c2, c3 (unit V); unit U also has c9,
        # which is not a candidate. The fake gives t9 5.0, t1 1.0, the rest 0. Result: c9, c1, c2, c3.
        from rerank import rerank_expand
        cands = [unit_piece(1, "U", 1), unit_piece(2, "V", 20), unit_piece(3, "V", 20)]
        units = {("r1", "src/a.py", "U", 1): [unit_piece(1, "U", 1), unit_piece(9, "U", 1)],
                 ("r1", "src/a.py", "V", 20): [unit_piece(2, "V", 20), unit_piece(3, "V", 20)]}
        got = rerank_expand("q", cands, units, by_text({"t9": 5.0, "t1": 1.0}))
        self.assertEqual(ids(got), ["c9", "c1", "c2", "c3"])

    def test_only_units_in_the_reranked_top_10_bring_siblings_and_none_comes_twice(self):
        # Break: the top-10 wall off by one or read before the re-sort, or a sibling that is
        # already a candidate scored and listed again. Hand fixture: 11 candidates c1..c11, each its
        # own unit Ui; the fake scores t11 0.9, t12 9.0 and the rest by -i/100 (c1 best of those).
        # After the first re-sort c11 is rank 1 (0.9), then c1..c10, so the top 10 are c11, c1..c9;
        # c10 is rank 11. U11 has sibling c12 -> it enters and goes first (9.0). U10 has sibling c13
        # -> it never enters. U1 lists c1 itself again -> no second c1. Seen texts: 11, then 1.
        from rerank import rerank_expand
        cands = [unit_piece(i, f"U{i}", 10 * i) for i in range(1, 12)]
        units = {("r1", "src/a.py", f"U{i}", 10 * i): [unit_piece(i, f"U{i}", 10 * i)] for i in range(1, 12)}
        units[("r1", "src/a.py", "U11", 110)].append(unit_piece(12, "U11", 110))
        units[("r1", "src/a.py", "U10", 100)].append(unit_piece(13, "U10", 100))
        seen = []

        def score(query, texts):
            seen.append(len(texts))
            return [{"t11": 0.9, "t12": 9.0}.get(t, -int(t[1:]) / 100) for t in texts]
        got = rerank_expand("q", cands, units, score)
        self.assertEqual((seen, ids(got)), ([11, 1], ["c12", "c11"] + [f"c{i}" for i in range(1, 11)]))

    def test_a_sibling_tied_with_a_candidate_comes_after_it(self):
        # Break: siblings put before the old list on ties, so a sibling with the same score
        # pushes a candidate out of the top 5. Hand fixture: c1 (unit U) and its sibling c9 both
        # score 1.0 -> c1, c9.
        from rerank import rerank_expand
        units = {("r1", "src/a.py", "U", 1): [unit_piece(1, "U", 1), unit_piece(9, "U", 1)]}
        got = rerank_expand("q", [unit_piece(1, "U", 1)], units, lambda q, ts: [1.0] * len(ts))
        self.assertEqual(ids(got), ["c1", "c9"])


class TestRerankBad(unittest.TestCase):
    """Bad (round 6, 6b-6d): a reranker that says nothing must change nothing."""

    def test_a_constant_score_reranker_over_10_queries_gives_the_stacks_exact_order_and_hits(self):
        # Break: the rerank shuffling on ties (sorted by text, id or reversed), texts matched to
        # the wrong ids, saved entries changed, or a query dropped. Hand fixture: 10 queries
        # q1..q10, each with 12 saved pieces c1..c12 (no text saved); query qi's answer is piece
        # ci (lines 10i+1..10i+2), so its strict rank is i. Texts come from the id map. Constant
        # score 0.5: every order stays c1..c12, and strict hit@5 stays 5 (q1..q5).
        from rerank import rerank_saved
        from retrieval import first_hit_rank, in_top5, span_hit
        saved = {f"q{n}": [{k: v for k, v in piece(i).items() if k != "text"} for i in range(1, 13)] for n in range(1, 11)}
        texts = {f"c{i}": f"t{i}" for i in range(1, 13)}
        queries = [{"id": f"q{n}", "repo": "r1", "file": "src/a.py", "start_line": 10 * n + 1, "end_line": 10 * n + 2,
                    "question": f"question {n}"} for n in range(1, 11)]
        got = rerank_saved(queries, saved, texts, lambda query, ts: [0.5] * len(ts))
        self.assertEqual(got, saved)
        self.assertEqual(sum(in_top5(first_hit_rank(q, got[q["id"]], k=50, hit=span_hit)) for q in queries), 5)


if __name__ == "__main__":
    unittest.main()
