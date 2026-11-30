"""Embed script (code-models/.venv). Real models are never loaded here: a fake loader stands in.
Run from code-models/: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider test_embed.py"""
import tempfile
import unittest

import numpy as np

from store import VectorStore


class FakeEncoder:
    """One token per whitespace word plus 2 specials; hidden state of token j = [len(word), j]."""

    def __init__(self, seen):
        self.seen = seen

    def count(self, text):
        return len(text.split()) + 2

    def hidden(self, texts, limit):
        self.seen.extend(texts)
        rows = [[[float(len(w)), float(j)] for j, w in enumerate(t.split()[:limit - 2])] for t in texts]
        width = max(len(r) for r in rows)
        h = np.zeros((len(rows), width, 2))
        m = np.zeros((len(rows), width), dtype=np.int64)
        for i, r in enumerate(rows):
            h[i, :len(r)] = r
            m[i, :len(r)] = 1
        return h, m


def recording_loader(log, seen):
    def load(model_id, revision):
        log.append((model_id, revision))
        return FakeEncoder(seen)
    return load


class TestModelChoice(unittest.TestCase):
    # Break: a loader called with "main", a revision of another model, or one model id for all
    # three would embed with weights nobody pinned.
    def test_each_model_id_loads_its_own_pinned_revision(self):
        import embed
        want = [
            ("jinaai/jina-embeddings-v2-base-code", "516f4baf13dec4ddddda8631e019b5737c8bc250"),
            ("nomic-ai/CodeRankEmbed", "3c4b60807d71f79b43f3c4363786d9493691f8b1"),
            ("jinaai/jina-code-embeddings-0.5b", "4db235132dafbe56a8b9c5f59b59795ecf58a4a7"),
        ]
        log = []
        for model_id, _ in want:
            with tempfile.TemporaryDirectory() as d:
                embed.embed_texts(model_id, "passage", ["def a(): pass"], VectorStore(d), loader=recording_loader(log, []))
        self.assertEqual(log, want)


class TestPoolingPerCard(unittest.TestCase):
    # Break: one pooling for every model (mean everywhere), hidden[:, -1] that reads a padding
    # row, or a mean over padding rows, gives another vector than each card asks for.
    def test_literal_hidden_states_give_the_card_pooling_normalized(self):
        import embed
        h = np.array([[[1.0, 0.0], [0.0, 1.0], [3.0, 4.0]],
                      [[0.0, 2.0], [6.0, 8.0], [9.0, 9.0]]])
        m = np.array([[1, 1, 1],
                      [1, 1, 0]])  # second text: its third row is padding
        last = embed.pool(h, m, embed.MODELS["jinaai/jina-code-embeddings-0.5b"]["pooling"])
        np.testing.assert_allclose(last, [[0.6, 0.8], [0.6, 0.8]], atol=1e-12)  # [3,4]/5 and [6,8]/10
        mean = embed.pool(h, m, embed.MODELS["jinaai/jina-embeddings-v2-base-code"]["pooling"])
        # [4/3, 5/3] -> [4, 5]/sqrt(41); [3, 5] -> [3, 5]/sqrt(34)
        np.testing.assert_allclose(mean, [[0.6246950475544243, 0.7808688094430304],
                                          [0.5144957554275265, 0.8574929257125441]], atol=1e-12)
        cls = embed.pool(h, m, embed.MODELS["nomic-ai/CodeRankEmbed"]["pooling"])
        np.testing.assert_allclose(cls, [[1.0, 0.0], [0.0, 1.0]], atol=1e-12)


class TestPrefixes(unittest.TestCase):
    # Break: the query prefix put on passages (or the reverse), a prefix added twice, or a
    # prefix left off the store key, embeds or reads text the card never asked for.
    def test_the_card_strings_reach_their_own_role_once_each(self):
        import embed
        seen = []
        with tempfile.TemporaryDirectory() as dq, tempfile.TemporaryDirectory() as dp:
            loader = recording_loader([], seen)
            embed.embed_texts("jinaai/jina-code-embeddings-0.5b", "query", ["parse a date"], VectorStore(dq), loader=loader)
            embed.embed_texts("jinaai/jina-code-embeddings-0.5b", "passage", ["def f(): pass"], VectorStore(dp), loader=loader)
            self.assertEqual(seen, ["Find the most relevant code snippet given the following query:\nparse a date",
                                    "Candidate code snippet:\ndef f(): pass"])
            # the store key holds the prefix the vector was made with: the bare text is not found
            VectorStore(dq).get("4db235132dafbe56a8b9c5f59b59795ecf58a4a7", "query",
                                "Find the most relevant code snippet given the following query:\n", "parse a date")
            from store import MissingVector
            with self.assertRaises(MissingVector):
                VectorStore(dq).get("4db235132dafbe56a8b9c5f59b59795ecf58a4a7", "query", "", "parse a date")
        seen.clear()
        with tempfile.TemporaryDirectory() as dq, tempfile.TemporaryDirectory() as dp:
            loader = recording_loader([], seen)
            embed.embed_texts("nomic-ai/CodeRankEmbed", "query", ["parse a date"], VectorStore(dq), loader=loader)
            embed.embed_texts("nomic-ai/CodeRankEmbed", "passage", ["def f(): pass"], VectorStore(dp), loader=loader)
        self.assertEqual(seen, ["Represent this query for searching relevant code: parse a date", "def f(): pass"])


SMALL = {"revision": "rev-s", "query_prefix": "", "passage_prefix": "", "pooling": "mean", "limit": 5}  # 3 words + 2 specials


class TestCut(unittest.TestCase):
    # Break: no limit passed to the encoder (the whole text embedded), a cut count that counts
    # every text or none, or a cut that moves between runs, misreports what each model read.
    def test_a_text_over_the_limit_is_cut_the_same_way_every_run_and_counted(self):
        import embed
        texts = ["a bb ccc dddd eeeee", "a bb"]  # 5 words + 2 = 7 tokens > 5: cut; 4 tokens: whole
        runs = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as d:
                facts = embed.embed_texts("small", "passage", texts, VectorStore(d), loader=recording_loader([], []), cfg=SMALL)
                runs.append((facts["cut"], VectorStore(d).get("rev-s", "passage", "", texts[0]).tolist()))
        # kept words a, bb, ccc: hidden rows [1,0], [2,1], [3,2] -> mean [2, 1] -> [2, 1]/sqrt(5)
        self.assertEqual(runs[0], runs[1])
        self.assertEqual(runs[0][0], 1)
        np.testing.assert_allclose(runs[0][1], [0.8944271909999159, 0.4472135954999579], atol=1e-6)


class TestDedupe(unittest.TestCase):
    # Break: no dedupe (a text embedded once per copy), or a second call that re-embeds texts
    # already stored, wastes model time and lets two copies of one text get two vectors.
    def test_identical_texts_are_embedded_once_and_read_back_from_the_store(self):
        import embed
        seen = []
        with tempfile.TemporaryDirectory() as d:
            loader = recording_loader([], seen)
            facts = embed.embed_texts("small", "passage", ["x = 1", "y = 22", "x = 1"], VectorStore(d), loader=loader, cfg=SMALL)
            again = embed.embed_texts("small", "passage", ["y = 22", "z = 333"], VectorStore(d), loader=loader, cfg=SMALL)
            store = VectorStore(d)
            self.assertEqual(seen, ["x = 1", "y = 22", "z = 333"])
            self.assertEqual((facts["unique"], facts["embedded"], again["unique"], again["embedded"]), (2, 2, 2, 1))
            self.assertEqual(len(store), 3)
            # "y = 22": words y, =, 22 -> rows [1,0], [1,1], [2,2] -> mean [4/3, 1] -> [4, 3]/5
            np.testing.assert_allclose(store.get("rev-s", "passage", "", "y = 22"), [0.8, 0.6], atol=1e-6)


class TestTokenBudgetBatches(unittest.TestCase):
    # Break: batching by raw (not padded) tokens, shortest first, a fixed batch size, or a budget
    # check that lets a batch's padded size pass 16,384 changes what shares a batch and how much
    # memory the longest text's batch takes.
    def test_hand_lengths_give_longest_first_batches_within_the_padded_budget(self):
        import embed
        lengths = [9000, 10, 10, 7000, 5]
        # padded = batch size x its longest: [9000]+7000 -> 18000 > 16384; [7000, 10] -> 14000,
        # + 10 -> 21000 > 16384; [10, 5] -> 20
        got = embed.token_batches(lengths, 16384)
        self.assertEqual(got, [[0], [3, 1], [2, 4]])
        self.assertEqual([[lengths[i] for i in b] for b in got], [[9000], [7000, 10], [10, 5]])
        self.assertEqual(embed.token_batches([8192, 8192, 1], 16384), [[0, 1], [2]])  # exactly at the budget: one batch


if __name__ == "__main__":
    unittest.main()
