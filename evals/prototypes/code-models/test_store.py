"""Vector store: written by the embed scripts (code-models/.venv), read by the wrapper (.venv-app).
Run: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider test_store.py"""
import json
import os
import tempfile
import unittest

from store import MissingVector, StaleVector, VectorStore

REV = "rev-a"
P = "passage: "


class TestRoundTrip(unittest.TestCase):
    # Break: a reader that returns None, a zero vector or "the nearest key" for a text never
    # stored, or that swaps rows, would pass a run with vectors no model made.
    def test_two_stored_vectors_load_back_and_a_third_text_raises_without_embedding(self):
        with tempfile.TemporaryDirectory() as d:
            w = VectorStore(d)
            w.put(REV, "passage", P, "def a(): pass", [0.5, 0.75])
            w.put(REV, "passage", P, "def b(): pass", [1.0, 0.0])
            w.flush()
            r = VectorStore(d)
            self.assertEqual(r.get(REV, "passage", P, "def b(): pass").tolist(), [1.0, 0.0])
            self.assertEqual(r.get(REV, "passage", P, "def a(): pass").tolist(), [0.5, 0.75])
            with self.assertRaises(MissingVector):
                r.get(REV, "passage", P, "def c(): pass")
            self.assertEqual(len(r), 2)  # the miss added nothing


class TestKeyParts(unittest.TestCase):
    # Break: a key built from the text alone (or text + model) would hand one model's passage
    # vector to another model, or a passage vector to a query.
    def test_an_entry_stored_for_another_model_role_or_prefix_is_never_returned(self):
        with tempfile.TemporaryDirectory() as d:
            w = VectorStore(d)
            w.put(REV, "passage", P, "where is the retry loop", [0.5, 0.5])
            w.flush()
            r = VectorStore(d)
            for model_rev, role, prefix in (("rev-b", "passage", P), (REV, "query", P), (REV, "passage", "query: ")):
                with self.subTest(model_rev=model_rev, role=role, prefix=prefix), self.assertRaises(MissingVector):
                    r.get(model_rev, role, prefix, "where is the retry loop")
            self.assertEqual(r.get(REV, "passage", P, "where is the retry loop").tolist(), [0.5, 0.5])


class TestStaleEntry(unittest.TestCase):
    # Break: a reader that trusts the index row without re-checking the text hash would serve a
    # vector of another text after the index file was edited or rows were shifted.
    def test_an_entry_whose_text_hash_does_not_match_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            w = VectorStore(d)
            w.put(REV, "passage", P, "def a(): pass", [0.5, 0.75])
            w.flush()
            path = os.path.join(d, "index.json")
            with open(path) as fh:
                index = json.load(fh)
            (entry,) = index.values()
            entry["text_sha256"] = "0" * 64  # the row now claims another text
            with open(path, "w") as fh:
                json.dump(index, fh)
            with self.assertRaises(StaleVector):
                VectorStore(d).get(REV, "passage", P, "def a(): pass")


if __name__ == "__main__":
    unittest.main()
