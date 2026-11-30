"""Tests for pool-recall/pool.py (runs in .venv-app; no model is ever loaded).
Run from pool-recall/: PYTHONDONTWRITEBYTECODE=1 ../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_pool.py
POOL_RETRIEVAL=<path> points pool.py at a scratch copy of shared/retrieval.py (break proofs).
Every expectation below is worked out by hand in the test's docstring or comments."""
import json
import os
import tempfile
import unittest

import pool


def fillers(prefix, n):
    return [f"{prefix}{i}" for i in range(1, n + 1)]


class TestFuse(unittest.TestCase):
    def test_rrf_constant_and_leg_depth_change_the_fused_pool(self):
        """x sits only at vector rank 1; y at rank 30 of both legs.
        K=60: y = 2/90 = .0222 > x = 1/61 = .0164 -> y first. K=20: x = 1/21 = .0476 > y = 2/50 = .04 -> x first.
        z sits at rank 60 of both legs: depth 50 never sees it; depth 100 gives 2/120 = 1/60, above every
        single-leg filler (1/(60+i), i >= 1) and above y (2/90 < 1/60? no: .0222 > .0167), so z is 2nd at K=60."""
        vec = ["x"] + fillers("v", 28) + ["y"] + fillers("w", 29) + ["z"] + fillers("u", 20)
        kw = fillers("b", 29) + ["y"] + fillers("c", 29) + ["z"] + fillers("d", 20)
        self.assertEqual(len(vec), 80)
        self.assertEqual(vec.index("z") + 1, 60)
        self.assertEqual(kw.index("z") + 1, 60)
        k60 = pool.fuse([vec, kw], k=60, depth=50)
        k20 = pool.fuse([vec, kw], k=20, depth=50)
        self.assertEqual(k60[:2], ["y", "x"])
        self.assertEqual(k20[0], "x")
        self.assertNotIn("z", k60)
        self.assertEqual(len(k60), 50)
        d100 = pool.fuse([vec, kw], k=60, depth=100)
        self.assertEqual(d100[:3], ["y", "z", "x"])
        self.assertEqual(len(d100), 50)


def piece(i, file="f.py", start=None, end=None, read_end=None, repo="r"):
    start = 10 * i + 1 if start is None else start
    end = start + 4 if end is None else end
    return {"id": f"p{i}", "repo": repo, "file": file, "name": f"fn{i}", "unit_start": start, "start_line": start,
            "end_line": end, "read_end_line": end if read_end is None else read_end}


class TestLegRecall(unittest.TestCase):
    def test_first_strict_hit_rank_per_leg_and_recall_at_50_and_200(self):
        """Pieces p0..p199 of f.py, p_i spans lines 10i+1..10i+5 and reads to its end; extra piece "cut" spans
        lines 2001..2050 but reads only to 2003. q1 asks lines 31..32 (inside p3 only); q2 asks 2010..2012
        (inside "cut" but past what it reads: never a strict hit); q3 asks lines 9001..9002 (no piece).
        Vector leg: p0..p199 in order -> q1 first hit rank 4. BM25 leg: "cut", then p199..p0 -> q1 p_i at rank 201 - i, so p3 = 198.
        q2: never a hit in either leg. Recall@50: vector 1 (q1), bm25 0; recall@200: vector 1, bm25 1."""
        by_id = {f"p{i}": piece(i) for i in range(200)}
        by_id["cut"] = piece(999, start=2001, end=2050, read_end=2003)
        vec = [f"p{i}" for i in range(200)]
        kw = ["cut"] + [f"p{i}" for i in reversed(range(200))]
        qs = [{"id": "q1", "repo": "r", "file": "f.py", "start_line": 31, "end_line": 32, "language": "python"},
              {"id": "q2", "repo": "r", "file": "f.py", "start_line": 2010, "end_line": 2012, "language": "python"},
              {"id": "q3", "repo": "r", "file": "f.py", "start_line": 9001, "end_line": 9002, "language": "python"}]
        legs = {q["id"]: {"vector": vec, "bm25": kw} for q in qs}
        ranks = pool.leg_ranks(qs, legs, by_id)
        self.assertEqual(ranks["q1"], {"vector": 4, "bm25": 198})
        self.assertEqual(ranks["q2"], {"vector": None, "bm25": None})
        self.assertEqual(ranks["q3"], {"vector": None, "bm25": None})
        self.assertEqual(pool.recall_counts(ranks, ks=(50, 200)),
                         {"vector": {50: 1, 200: 1}, "bm25": {50: 0, 200: 1}})


ST = {"model": "fake-reranker", "batch": 4, "mem_pool": "off", "threads": 8, "max_length": 1024}


class Recording:
    """A fake reranker: score = the text's length / 10; every call's texts are recorded."""

    def __init__(self):
        self.calls = []

    def __call__(self, question, texts):
        self.calls.append(list(texts))
        return [len(t) / 10 for t in texts]


def header(st):
    return json.dumps({"header": st, "fp": pool.fingerprint(st)}) + "\n"


class TestScoreCache(unittest.TestCase):
    def test_only_missing_pairs_are_scored_once_appended_and_read_back(self):
        """Old (read-only) cache holds q1/"old" = 7.5. Asking q1 for [aa, bbbb, aa, old] sends only [aa, bbbb]
        (0.2, 0.4) to the scorer; asking again for [bbbb, ccc] sends only [ccc] (0.3). A fresh cache object over
        the same file reads all three back with no scorer call; the old file is never written."""
        with tempfile.TemporaryDirectory() as d:
            old = os.path.join(d, "old.jsonl")
            with open(old, "w") as fh:
                fh.write(header(ST) + json.dumps({"q": "q1", "h": pool.sha("old"), "s": 7.5}) + "\n")
            before = open(old).read()
            new = os.path.join(d, "new.jsonl")
            fake = Recording()
            q = {"id": "q1", "question": "where?"}
            c = pool.ScoreCache(new, ST, readonly=[old])
            self.assertEqual(c.scores(q, ["aa", "bbbb", "aa", "old"], fake, label="t"), [0.2, 0.4, 0.2, 7.5])
            self.assertEqual(c.scores(q, ["bbbb", "ccc"], fake, label="t"), [0.4, 0.3])
            self.assertEqual(fake.calls, [["aa", "bbbb"], ["ccc"]])
            again, fake2 = pool.ScoreCache(new, ST, readonly=[old]), Recording()
            self.assertEqual(again.scores(q, ["ccc", "aa", "bbbb", "old"], fake2, label="t"), [0.3, 0.2, 0.4, 7.5])
            self.assertEqual(fake2.calls, [])
            self.assertEqual(open(old).read(), before)
            self.assertEqual(len(open(new).read().splitlines()), 4)  # header + 3 pairs

    def test_a_cache_written_under_other_settings_is_never_reused(self):
        """Both an old read-only cache and the lane's own cache, written at batch 64, are refused for a batch-4
        arm before any score is read or sent: StaleCache, no scorer call, neither file changed."""
        other = dict(ST, batch=64)
        with tempfile.TemporaryDirectory() as d:
            for role in ("readonly", "own"):
                path = os.path.join(d, f"{role}.jsonl")
                with open(path, "w") as fh:
                    fh.write(header(other) + json.dumps({"q": "q1", "h": pool.sha("aa"), "s": 9.0}) + "\n")
                before, fake = open(path).read(), Recording()
                with self.assertRaises(pool.StaleCache):
                    c = (pool.ScoreCache(os.path.join(d, "fresh.jsonl"), ST, readonly=[path]) if role == "readonly"
                         else pool.ScoreCache(path, ST))
                    c.scores({"id": "q1", "question": "?"}, ["aa"], fake, label="t")
                self.assertEqual(fake.calls, [])
                self.assertEqual(open(path).read(), before)

    def test_a_torn_last_line_is_skipped_not_parsed_and_the_next_append_is_clean(self):
        """The file holds the header, q1/aa = 0.5, then a cut line for q1/bbbb with no newline. Loading keeps
        aa = 0.5 (no call), treats bbbb as missing (one call: [bbbb] -> 0.4), and the file afterwards parses
        line by line: header, aa, bbbb. A bad line in the middle is not skipped: StaleCache."""
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "own.jsonl")
            with open(path, "w") as fh:
                fh.write(header(ST) + json.dumps({"q": "q1", "h": pool.sha("aa"), "s": 0.5}) + "\n")
                fh.write('{"q": "q1", "h": "' + pool.sha("bbbb")[:20])
            fake, q = Recording(), {"id": "q1", "question": "?"}
            c = pool.ScoreCache(path, ST, log=open(os.devnull, "w"))
            self.assertEqual(c.scores(q, ["aa", "bbbb"], fake, label="t"), [0.5, 0.4])
            self.assertEqual(fake.calls, [["bbbb"]])
            rows = [json.loads(line) for line in open(path).read().splitlines()]
            self.assertEqual([r.get("h") for r in rows[1:]], [pool.sha("aa"), pool.sha("bbbb")])
            mid = os.path.join(d, "mid.jsonl")
            with open(mid, "w") as fh:
                fh.write(header(ST) + "not json\n" + json.dumps({"q": "q1", "h": pool.sha("aa"), "s": 0.5}) + "\n")
            with self.assertRaises(pool.StaleCache):
                pool.ScoreCache(mid, ST)


LANGS = ["python"] * 5 + ["javascript"] * 5 + ["typescript"] * 5 + ["tsx"] * 5
DEV = [{"id": f"d{i}", "language": LANGS[i]} for i in range(20)]
BASE = {f"d{i}": (1 if i % 5 == 4 else None) for i in range(20)}  # 6d hits d4, d9, d14, d19 only


def arm(fixed, lost=()):
    """6d's ranks with the ids in `fixed` now hit (rank 3) and the ids in `lost` now missed (rank 6)."""
    out = dict(BASE)
    out.update({i: 3 for i in fixed})
    out.update({i: 6 for i in lost})
    return out


SIX_IN_3 = ["d0", "d1", "d5", "d6", "d10", "d11"]  # python 2, javascript 2, typescript 2


class TestKeepRule(unittest.TestCase):
    def test_six_fixes_in_three_languages_and_no_loss_in_both_runs_keeps_the_arm(self):
        out = pool.keep_rule(DEV, [arm(SIX_IN_3), arm(SIX_IN_3)], [BASE, BASE], name="F2")
        self.assertEqual(out["verdict"], "keep F2")
        self.assertEqual(out["runs"][0]["fixes"], SIX_IN_3)
        self.assertEqual(out["runs"][0]["languages"], 3)

    def test_edges_below_the_bar_keep_6d(self):
        cases = {"5 fixes in 3 languages": ([arm(SIX_IN_3[:4] + ["d10"])] * 2),
                 "6 fixes in 2 languages": ([arm(["d0", "d1", "d2", "d5", "d6", "d7"])] * 2),
                 "9 fixes with 1 loss": ([arm(SIX_IN_3 + ["d12", "d15", "d16"], lost=["d4"])] * 2),
                 "run 1 passes, run 2 fails": [arm(SIX_IN_3), arm(SIX_IN_3[:5])]}
        for why, runs in cases.items():
            with self.subTest(why):
                self.assertEqual(pool.keep_rule(DEV, runs, [BASE, BASE], name="F2")["verdict"], "keep 6d")
        # a ranks dict where the 6d hit d4 drops to rank 6 counts as a loss, not a no-change
        self.assertEqual(pool.keep_rule(DEV, cases["9 fixes with 1 loss"], [BASE, BASE], name="F2")["runs"][0]["losses"],
                         ["d4"])


class TestRerankPool(unittest.TestCase):
    def test_pool_is_resorted_by_cached_or_new_scores_ties_keep_fused_order_and_run2_overrides_win(self):
        """Fused pool a, bb, cc, dddd (texts as named). Fake scores = len/10: a .1, bb .2, cc .2, dddd .4; the
        old cache says a = 9.0. Order: a (9.0), dddd (.4), bb, cc (tie: fused order kept). Saved entries come back
        without text. With a run-2 override {(q1, sha(cc)): 5.0}: a, cc, dddd, bb."""
        with tempfile.TemporaryDirectory() as d:
            old = os.path.join(d, "old.jsonl")
            with open(old, "w") as fh:
                fh.write(header(ST) + json.dumps({"q": "q1", "h": pool.sha("a"), "s": 9.0}) + "\n")
            entries = [{"id": t, "repo": "r"} for t in ("a", "bb", "cc", "dddd")]
            texts = {e["id"]: e["id"] for e in entries}
            q = {"id": "q1", "question": "?"}
            cache = pool.ScoreCache(os.path.join(d, "new.jsonl"), ST, readonly=[old])
            out = pool.rerank_pool(q, entries, texts, cache, Recording(), label="t")
            self.assertEqual([e["id"] for e in out], ["a", "dddd", "bb", "cc"])
            self.assertNotIn("text", out[0])
            over = pool.rerank_pool(q, entries, texts, cache, Recording(), label="t",
                                    override={("q1", pool.sha("cc")): 5.0})
            self.assertEqual([e["id"] for e in over], ["a", "cc", "dddd", "bb"])


class TestTrialSample(unittest.TestCase):
    def test_one_percent_stratified_by_length_plus_the_64_longest(self):
        """1000 inputs with lengths 1000-i (input 0 longest). The 64 longest are inputs 0..63, always in.
        The other 936, by length, split into 10 strata of 94,94,94,94,94,94,93,93,93,93 (inputs 64..157,
        158..251, ...); 1% of 1000 = 10 picks, exactly one per stratum. Same seed -> same picks."""
        lengths = [1000 - i for i in range(1000)]
        got = pool.trial_sample(lengths, seed=7)
        self.assertEqual(len(got), 74)
        self.assertTrue(set(range(64)) <= set(got))
        bounds = [64, 158, 252, 346, 440, 534, 628, 721, 814, 907, 1000]
        rest = [i for i in got if i >= 64]
        self.assertEqual([sum(lo <= i < hi for i in rest) for lo, hi in zip(bounds, bounds[1:])], [1] * 10)
        self.assertEqual(got, pool.trial_sample(lengths, seed=7))


class TestRunMatch(unittest.TestCase):
    def test_runs_match_only_within_the_tolerance_over_every_shared_key(self):
        """Scores tolerance 1e-4: run 2 off by 5e-5 at k2 matches; off by 2e-4 at k2 does not. A key run 1
        lacks is an error, never skipped. The worst diff is reported (largest, not the first or last)."""
        one = {"k1": 0.5, "k2": 0.25, "k3": -1.0}
        self.assertEqual(pool.run_match(one, {"k1": 0.5, "k2": 0.25005, "k3": -1.0}, tol=1e-4)["match"], True)
        bad = pool.run_match(one, {"k1": 0.50001, "k2": 0.2502, "k3": -1.00003}, tol=1e-4)
        self.assertEqual(bad["match"], False)
        self.assertAlmostEqual(bad["max_abs_diff"], 2e-4, places=9)
        self.assertEqual(bad["compared"], 3)
        with self.assertRaises(KeyError):
            pool.run_match(one, {"k4": 0.1}, tol=1e-4)


class TestPickCell(unittest.TestCase):
    def test_best_dev_recall_wins_and_ties_go_to_k60_then_depth_50_then_no_prefix(self):
        """Cells are (K, depth, prefix on). Highest recall 111 is unique -> (20, 100, True).
        Three cells tie at 110: (20, 50, False), (60, 100, True), (60, 100, False) -> K=60 first, then depth 100
        both, then no prefix: (60, 100, False). Two tie at 109: (20, 100, False), (20, 50, True) -> depth 50 wins."""
        self.assertEqual(pool.pick_cell({(60, 50, False): 109, (20, 100, True): 111, (60, 100, True): 110}),
                         (20, 100, True))
        self.assertEqual(pool.pick_cell({(20, 50, False): 110, (60, 100, True): 110, (60, 100, False): 110,
                                         (60, 50, True): 108}), (60, 100, False))
        self.assertEqual(pool.pick_cell({(20, 100, False): 109, (20, 50, True): 109}), (20, 50, True))


if __name__ == "__main__":
    unittest.main()
