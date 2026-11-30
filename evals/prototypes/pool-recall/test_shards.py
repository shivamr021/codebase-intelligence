"""Tests for pool-recall/shards.py: restart-safe sharded vector stores (no model loads).
Run from pool-recall/: PYTHONDONTWRITEBYTECODE=1 ../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_shards.py"""
import os
import tempfile
import unittest

import numpy as np

import shards

REV, ROLE, PREFIX = "rev1", "passage", ""


class Killed(Exception):
    pass


class FakeEmbed:
    """vector(t) = [len(t), ord(t[0])]; records each shard it is given; `kill_at` raises on that call."""

    def __init__(self, kill_at=None):
        self.calls, self.kill_at = [], kill_at

    def __call__(self, texts, store):
        self.calls.append(list(texts))
        if len(self.calls) == self.kill_at:
            store.put(REV, ROLE, PREFIX, texts[0], [0.0, 0.0])  # half a shard, then the power cut
            raise Killed()
        for t in texts:
            store.put(REV, ROLE, PREFIX, t, [len(t), ord(t[0])])


class TestShards(unittest.TestCase):
    def test_a_kill_mid_shard_leaves_only_whole_shards_and_the_resume_embeds_only_the_rest(self):
        """Texts a, bb, a, ccc, dd, e -> unique a, bb, ccc, dd, e -> shards [a, bb], [ccc, dd], [e] (size 2).
        Run 1 dies inside shard 2 after storing a zero vector for ccc; a stale temp dir of shard 3 also lies
        there. The resume embeds only [ccc, dd] and [e]; every text then reads its hand vector (ccc = [3, 99],
        not the half-written zeros), and no temp dir is left."""
        texts = ["a", "bb", "a", "ccc", "dd", "e"]
        with tempfile.TemporaryDirectory() as out:
            with self.assertRaises(Killed):
                shards.embed_shards(texts, out, FakeEmbed(kill_at=2), size=2)
            os.makedirs(os.path.join(out, ".shard-0002.tmp-999"))
            with open(os.path.join(out, ".shard-0002.tmp-999", "index.json"), "w") as fh:
                fh.write('{"torn')
            self.assertEqual(shards.done_shards(out), ["shard-0000"])
            again = FakeEmbed()
            facts = shards.embed_shards(texts, out, again, size=2)
            self.assertEqual(again.calls, [["ccc", "dd"], ["e"]])
            self.assertEqual(facts, {"unique": 5, "shards": 3, "skipped": 1, "embedded": 2})
            got = shards.read_all(out, REV, ROLE, PREFIX, ["a", "bb", "ccc", "dd", "e"])
            self.assertEqual([v.tolist() for v in got], [[1, 97], [2, 98], [3, 99], [2, 100], [1, 101]])
            self.assertEqual(sorted(n for n in os.listdir(out) if n.startswith(".")), [])


if __name__ == "__main__":
    unittest.main()
