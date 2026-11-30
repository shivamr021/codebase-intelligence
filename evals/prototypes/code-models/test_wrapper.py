"""Wrapper over the frozen round 5 snapshot (code-models/snapshot-r5). Runs in .venv-app.
Run from code-models/: PYTHONDONTWRITEBYTECODE=1 ../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_wrapper.py

The 10-query fixture (one repo "r", one file "f.py"), worked out by hand:
- 12 chunks in upload order c10, c11, c0 .. c9. Chunk ci spans lines 10i+1 .. 10i+5 of its own
  unit fn<i>, text "def fn<i>():\\n    return word<i>" (short, so it is read to its end line).
- Query qi asks lines 10i+2 .. 10i+3 of fn<i>: only ci holds the answer.
- Odd i asks "where is word<i> returned": its BM25 leg is exactly [ci] (word<i> is in ci only;
  where/is/returned are in no chunk). Even i asks "where is thing<i> returned": empty BM25 leg.
"""
import importlib.util
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "snapshot-r5")
UPLOAD = [10, 11] + list(range(10))


def chunk(i):
    return {"repo": "r", "file": "f.py", "name": f"fn{i}", "language": "python", "unit_start": 10 * i + 1,
            "start_line": 10 * i + 1, "end_line": 10 * i + 5, "text": f"def fn{i}():\n    return word{i}"}


CHUNKS = [chunk(i) for i in UPLOAD]
QUERIES = [{"id": f"R5-python-{i:02d}", "repo": "r", "file": "f.py", "unit": f"fn{i}", "unit_start": 10 * i + 1,
            "start_line": 10 * i + 2, "end_line": 10 * i + 3, "language": "python", "position": "inside",
            "question": f"where is {'word' if i % 2 else 'thing'}{i} returned"} for i in range(10)]
UNIT_END = {("r", "f.py", f"fn{i}", 10 * i + 1): 10 * i + 5 for i in UPLOAD}


def offsets(text):
    """Fake tokenizer: one token per whitespace-separated word (far under 510)."""
    return [m.span() for m in re.finditer(r"\S+", text)]


def one_hot(text):
    """Fake app embedder: word<i> / thing<i> -> unit vector e_i of 12."""
    v = [0.0] * 12
    v[int(re.search(r"(?:word|thing)(\d+)", text).group(1))] = 1.0
    return v


def fake_app_embedder():
    return (lambda texts: [one_hot(t) for t in texts]), one_hot


def fresh_snapshot(name):
    """The snapshot's retrieval.py as it is, under its own module name (no wrapper)."""
    if SNAP not in sys.path:
        sys.path.insert(0, SNAP)
    spec = importlib.util.spec_from_file_location(name, os.path.join(SNAP, "retrieval.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ids(ranked):
    return {q: [c["name"] for c in cs] for q, cs in ranked.items()}


class TestWrapperChangesNothing(unittest.TestCase):
    # Break: a wrapper that reorders, drops the BM25 leg, re-sorts ties or loads a live
    # shared/retrieval.py would give another top 10 than the snapshot run as it is.
    def test_with_the_app_embedder_patched_in_the_top_10_is_the_snapshots_own_hybrid_ranking(self):
        import wrapper
        snap = wrapper.load_snapshot()
        wrapper.install(snap, fake_app_embedder())
        got = ids(wrapper.rank_hybrid(snap, CHUNKS, QUERIES, offsets, UNIT_END))
        plain = fresh_snapshot("plain_snapshot_retrieval")
        embed, qv = fake_app_embedder()
        want = ids(plain.arm_rankings("hybrid", CHUNKS, QUERIES, embed, qv, offsets, UNIT_END))
        self.assertEqual({q: names[:10] for q, names in got.items()}, want)
        # by hand: both legs (odd) or the vector leg (even) put fn<i> first
        self.assertEqual([got[q["id"]][0] for q in QUERIES], [f"fn{i}" for i in range(10)])
        # depth: the wrapper keeps every one of the 12 chunks (k=50), the snapshot as it is keeps 10
        self.assertEqual({len(v) for v in got.values()}, {12})
        self.assertEqual({len(v) for v in want.values()}, {10})
        self.assertEqual(os.path.dirname(snap.__file__), SNAP)
        self.assertEqual(os.path.realpath(snap.R5_QUERIES), os.path.realpath(os.path.join(HERE, "..", "shared", "queries-r5.json")))


def entry(file, start, end):
    return {"repo": "r", "file": file, "name": "u", "unit_start": start, "start_line": start, "end_line": end,
            "read_end_line": end}


class TestDepth(unittest.TestCase):
    # Break: recall cut at 10 (the snapshot's TOP_K) or at the list's own length, or hit@5 read
    # from the recall depth, would report answers the top 5 / top 50 never held.
    def test_gold_at_ranks_3_15_20_30_51_gives_hit5_1_and_recall_1_3_4_of_5(self):
        import wrapper
        snap = wrapper.load_snapshot()
        queries, ranked = [], {}
        for j, rank in enumerate((3, 15, 20, 30, 51)):
            qid = f"R5-python-{j:02d}"
            queries.append({"id": qid, "repo": "r", "file": "gold.py", "unit": "u", "unit_start": 1, "start_line": 5,
                            "end_line": 6, "language": "python", "position": "inside"})
            rows = [entry("decoy.py", 1, 9) for _ in range(51)]  # 51 rows: rank 51 sits past the top 50
            rows[rank - 1] = entry("gold.py", 1, 9)
            ranked[qid] = rows
        got = wrapper.depth(snap, queries, ranked)
        self.assertEqual(got, {"n": 5, "hit5": 1, "recall@10": 1, "recall@20": 3, "recall@50": 4})


class TestConstantVectors(unittest.TestCase):
    # Break: a pass-all scorer (10), a hybrid that drops the BM25 leg (3), or a stored-vector
    # reader that hands back the one-hot "right" vectors (10) all miss the hand count of 7.
    def test_constant_stored_vectors_on_the_fixture_give_exactly_7_of_10_span_hits_at_5(self):
        # By hand. Vector leg: every cosine ties, so upload order c10, c11, c0 .. c9: ci at rank i + 3.
        # Odd i: BM25 leg [ci] adds 1/61, so ci is first: 5 hits (q1 q3 q5 q7 q9).
        # Even i: vector leg only: q0 rank 3, q2 rank 5 hit; q4 7, q6 9, q8 11 miss. Total 5 + 2 = 7.
        import wrapper
        from store import VectorStore
        snap = wrapper.load_snapshot()
        with tempfile.TemporaryDirectory() as d:
            w = VectorStore(d)
            for c in CHUNKS:
                w.put("rev-c", "passage", "", c["text"], [1.0, 1.0, 1.0])
            for q in QUERIES:
                w.put("rev-c", "query", "Q: ", q["question"], [1.0, 1.0, 1.0])
            w.flush()
            wrapper.install(snap, wrapper.stored_embedder(VectorStore(d), VectorStore(d), "rev-c", query_prefix="Q: ",
                                                          passage_prefix=""))
            ranked = wrapper.rank_hybrid(snap, CHUNKS, QUERIES, offsets, UNIT_END)
        self.assertEqual(wrapper.depth(snap, QUERIES, ranked)["hit5"], 7)


class TestDimension(unittest.TestCase):
    # Break: with no check of its own, the wrapper leaves the size clash to numpy's ValueError
    # inside search (retrieval.py:299), or, if numpy broadcast, a silent wrong cosine.
    def test_a_384_query_vector_against_768_passage_vectors_raises_before_search(self):
        import wrapper
        from store import VectorStore
        snap = wrapper.load_snapshot()
        with tempfile.TemporaryDirectory() as dp, tempfile.TemporaryDirectory() as dq:
            w, wq = VectorStore(dp), VectorStore(dq)
            for c in CHUNKS:
                w.put("rev-d", "passage", "", c["text"], [1.0] * 768)
            for q in QUERIES:
                wq.put("rev-d", "query", "", q["question"], [1.0] * 384)
            w.flush()
            wq.flush()
            wrapper.install(snap, wrapper.stored_embedder(VectorStore(dp), VectorStore(dq), "rev-d", query_prefix="",
                                                          passage_prefix=""))
            with self.assertRaises(wrapper.DimensionMismatch) as caught:
                wrapper.rank_hybrid(snap, CHUNKS, QUERIES, offsets, UNIT_END)
        self.assertIn("dimension 384 != 768", str(caught.exception))


class TestHeldoutGate(unittest.TestCase):
    # Break: no sha256 gate (the round 5 gate at retrieval.py:354 cannot check this file), or a
    # gate run after scoring, would score a held-out set that changed after it was frozen.
    def test_a_one_byte_change_to_the_heldout_file_raises_gatefail_before_any_scoring(self):
        import shutil
        import wrapper
        snap = wrapper.load_snapshot()
        calls = []
        snap.arm_rankings = lambda *a, **k: calls.append(a) or {}
        real = os.path.join(HERE, "..", "shared", "queries-r6-heldout.json")
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, "queries-r6-heldout.json")
            shutil.copyfile(real, copy)
            with open(copy, "rb") as fh:
                raw = bytearray(fh.read())
            raw[-2] = ord(" ") if raw[-2] != ord(" ") else ord("\t")  # one byte: the last newline becomes a space (still valid JSON, same queries)
            with open(copy, "wb") as fh:
                fh.write(raw)
            with self.assertRaises(snap.GateFail):
                wrapper.score_heldout(snap, d, 1, heldout_path=copy)
            self.assertEqual(calls, [])
            self.assertEqual(os.listdir(d), ["queries-r6-heldout.json"])  # nothing written


LANGS = ("python", "javascript", "typescript", "tsx")
Q12 = [{"id": f"R5-{lang}-{n:02d}", "language": lang} for lang in LANGS for n in (1, 2, 3)]  # 3 per language


def ranks(hit_ids):
    """{query id: strict span rank}: rank 1 for a hit, None for a miss."""
    return {q["id"]: 1 if q["id"] in hit_ids else None for q in Q12}


class TestQad19(unittest.TestCase):
    # Break: comparing against round 5 baseline instead of bge hybrid, skipping the held-out
    # clause, using p < 0.05 instead of 0.0167, or reading run 1 only, would propose wrongly;
    # an always-"keep" function fails the propose row.
    def test_beating_baseline_only_or_one_fewer_heldout_hit_is_keep_and_a_clean_win_is_propose(self):
        import wrapper
        n1 = {f"R5-{lang}-01" for lang in LANGS}
        n12 = {q["id"] for q in Q12}
        bge = [ranks(n1), ranks(n1)]               # bge hybrid: 4 of 12, one per language
        win = [ranks(n12), ranks(n12)]             # model: 12 of 12 -> flips 8 / 0, p = 2/256, 4 languages
        tie = [ranks(n1), ranks(n1)]               # model = bge hybrid; round 5 baseline (0 of 12) would lose 4 / 0
        h_bge = {f"H-{i}": 1 if i < 4 else None for i in range(6)}       # 4 held-out hits
        h_less = {f"H-{i}": 1 if i < 3 else None for i in range(6)}      # 3: one fewer
        h_same = {f"H-{i}": 1 if i in (0, 1, 4, 5) else None for i in range(6)}  # 4, other queries
        six = n1 | {f"R5-{lang}-02" for lang in LANGS} | {"R5-python-03", "R5-javascript-03"}
        # six: 4 + 4 + 2 = 10 hits; flips over bge 6 / 0 -> p = 2/64 = 0.03125: under 0.05, not under 0.0167
        cases = [
            ("ties bge hybrid, beats baseline", tie, h_same, "keep bge-small"),
            ("wins the 120, one fewer held-out hit", win, h_less, "keep bge-small"),
            ("wins the 120, equal held-out hits", win, h_same, "propose"),
            ("wins run 1 only", [ranks(n12), ranks(n1)], h_same, "keep bge-small"),
            ("6 / 0 flips, p 0.03125", [ranks(six), ranks(six)], h_same, "keep bge-small"),
        ]
        for label, model, held, want in cases:
            with self.subTest(label):
                self.assertEqual(wrapper.qad19(model, bge, held, h_bge, queries=Q12), want)


class TestQad19LanguagesAndTotal(unittest.TestCase):
    # Break (added after mutants W11, W13 survived): a QAD19 that skips the 3-of-4 languages
    # check, or the "beats bge in total" check, proposes a model that wins in 2 languages only,
    # or that loses 17 answers in one language while winning 3 others by one.
    def test_significant_flips_in_two_languages_or_a_total_loss_are_keep(self):
        import wrapper
        # Case A: 5 queries per language; bge 0 hits; model hits 4 python + 4 javascript.
        # flips 8 / 0 -> p = 2/256 = 0.0078 < 0.0167; languages won 2 -> keep.
        qa = [{"id": f"R5-{lang}-{n:02d}", "language": lang} for lang in LANGS for n in range(1, 6)]
        hits_a = {f"R5-{lang}-{n:02d}" for lang in ("python", "javascript") for n in range(1, 5)}
        model_a = [{q["id"]: 1 if q["id"] in hits_a else None for q in qa}] * 2
        bge_a = [{q["id"]: None for q in qa}] * 2
        # Case B: 17 python queries bge hits and the model misses; 1 query each in javascript,
        # typescript, tsx the model hits and bge misses. flips 3 / 17 -> p = 2 x (1+20+190+1140)/2^20
        # = 0.00258 < 0.0167; languages won 3; total 3 < 17 -> keep.
        qb = [{"id": f"R5-python-{n:02d}", "language": "python"} for n in range(1, 18)] + \
             [{"id": f"R5-{lang}-01", "language": lang} for lang in LANGS[1:]]
        model_b = [{q["id"]: None if q["language"] == "python" else 1 for q in qb}] * 2
        bge_b = [{q["id"]: 1 if q["language"] == "python" else None for q in qb}] * 2
        held = {"H-0": 1}
        self.assertEqual(wrapper.qad19(model_a, bge_a, held, held, queries=qa), "keep bge-small")
        self.assertEqual(wrapper.qad19(model_b, bge_b, held, held, queries=qb), "keep bge-small")
        self.assertEqual(wrapper.qad19_120(model_b, bge_b, qb)["p"], 2 * 1351 / 2 ** 20)


if __name__ == "__main__":
    unittest.main()
