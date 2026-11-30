"""Tests for pool-recall/arms.py seams that need no model and no saved data (.venv-app).
Expectations are worked out by hand in each docstring."""
import unittest

import arms


class TestVectorLeg(unittest.TestCase):
    def test_a_stored_vector_leg_ranks_by_cosine_ties_in_index_order_and_cuts_at_depth(self):
        """Repo r holds a=[1,0], b=[0,1], c=[2,0], d=[1,1] in index order; query [3,1].
        cosine: a = 3/sqrt(10) = .949, c = 6/(2 sqrt(10)) = .949 (tie, a first by index order),
        d = 4/(sqrt(2) sqrt(10)) = .894, b = 1/sqrt(10) = .316. Depth 3 -> [a, c, d].
        A dot product without normalising would put c (6) before a (3)."""
        vecs = {"ta": [1, 0], "tb": [0, 1], "tc": [2, 0], "td": [1, 1]}
        corpus = object.__new__(arms.Corpus)
        corpus.index = {"r": [{"id": x, "text": f"t{x}"} for x in "abcd"]}
        corpus.mats = {}
        seen = []

        def passage_vec(texts):
            seen.append(list(texts))
            return [vecs[t] for t in texts]
        self.assertEqual(corpus.vector_leg("cre", "r", passage_vec, [3, 1], depth=3), ["a", "c", "d"])
        self.assertEqual(corpus.vector_leg("cre", "r", passage_vec, [0, 1], depth=2), ["b", "d"])
        self.assertEqual(seen, [["ta", "tb", "tc", "td"]])  # the passage matrix is built once per (store, repo)


if __name__ == "__main__":
    unittest.main()
