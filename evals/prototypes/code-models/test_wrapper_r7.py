"""Round 7 wrapper over the live shared/retrieval.py run_r6 (never edited). Runs in .venv-app.
Run from code-models/: PYTHONDONTWRITEBYTECODE=1 ../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_wrapper_r7.py
R7_RETRIEVAL=<path> points the tests at a scratch copy of retrieval.py (break proofs).

The run fixture (one repo "r", one file "f.py"), worked out by hand:
- 12 chunks in upload order c10, c11, c0 .. c9; ci spans lines 10i+1 .. 10i+5 of its own unit fn<i>,
  text "def fn<i>():\\n    return word<i>" (4 fake tokens: read to its end line).
- Dev q0..q7 ask lines 10i+2 .. 10i+3 (inside ci); q8, q9 ask 10i+7 .. 10i+8, lines no chunk holds.
- Odd i asks "where is word<i> returned" (BM25 leg [ci]); even i "where is thing<i> returned" (no BM25 hit).
- Fake embedder: word<i> / thing<i> -> e_i of 12, so the vector leg puts ci first, then upload order.
"""
import hashlib
import json
import os
import re
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "shared"))
RETRIEVAL = os.environ.get("R7_RETRIEVAL", os.path.join(SHARED, "retrieval.py"))
UPLOAD = [10, 11] + list(range(10))
M = {"id": "fake/one-hot", "revision": "fixture"}


def chunk(i):
    return {"repo": "r", "file": "f.py", "name": f"fn{i}", "language": "python", "unit_start": 10 * i + 1,
            "start_line": 10 * i + 1, "end_line": 10 * i + 5, "text": f"def fn{i}():\n    return word{i}"}


def question(qid, i, lines, word, language="python", position="inside"):
    return {"id": qid, "repo": "r", "file": "f.py", "unit": f"fn{i}", "unit_start": 10 * i + 1, "start_line": lines[0],
            "end_line": lines[1], "language": language, "position": position, "question": f"where is {word} returned"}


DEV_Q = [question(f"R5-python-{i:02d}", i, (10 * i + 2, 10 * i + 3) if i < 8 else (10 * i + 7, 10 * i + 8),
                  f"{'word' if i % 2 else 'thing'}{i}") for i in range(10)]
HELD_Q = [question("R6-python-00", 10, (102, 103), "word10"), question("R6-python-01", 11, (112, 113), "thing11")]
# G-0 asks about word3 but its gold is fn5 (a miss in the top 5, inside the top 50); G-1 asks thing7, gold fn7
GIT_Q = [question("R7-python-00", 5, (52, 53), "word3", position="crossing"), question("R7-python-01", 7, (72, 73), "thing7")]


def offsets(text):
    return [m.span() for m in re.finditer(r"\S+", text)]


def one_hot(text):
    v = [0.0] * 12
    v[int(re.search(r"(?:word|thing)(\d+)", text).group(1))] = 1.0
    return v


def fake_embedder():
    return (lambda texts: [one_hot(t) for t in texts]), one_hot


def _write(path, doc):
    with open(path, "w") as fh:
        json.dump(doc, fh)
    return path


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class Fixture:
    """A temp data dir and query files; the live module's paths and slow gates pointed at them."""

    def __init__(self, chunks=None, dev=DEV_Q, held=HELD_Q, git=GIT_Q):
        import wrapper_r7
        self.tmp = tempfile.TemporaryDirectory()
        d = self.dir = self.tmp.name
        self.R = R = wrapper_r7.load_retrieval(RETRIEVAL)
        units = [{"file": c["file"], "name": c["name"], "start_line": c["start_line"], "end_line": c["end_line"], "tokens": 4}
                 for c in (chunks or [chunk(i) for i in UPLOAD])]
        repo_units = [("r", {"app_commit": R.UNITS_APP_COMMIT, "units": units})]
        fp = R.units_fingerprint(repo_units)
        os.makedirs(os.path.join(d, "data"))
        self.data = os.path.join(d, "data")
        _write(os.path.join(self.data, "units-r.json"), repo_units[0][1])
        _write(os.path.join(self.data, "r4-chunks-baseline.json"), {"arm": "baseline", "units_sha256": fp, "chunks": []})
        _write(os.path.join(self.data, "r4-chunks-line-windows+name.json"),
               {"arm": "line-windows+name", "units_sha256": fp, "chunks": chunks or [chunk(i) for i in UPLOAD]})
        self.dev = _write(os.path.join(d, "dev.json"), {"queries": dev})
        self.held = _write(os.path.join(d, "held.json"), {"queries": held})
        self.git = _write(os.path.join(d, "git.json"), {"queries": git})
        model = _write(os.path.join(d, "model.onnx"), {"fake": "model"})
        r5 = os.path.join(d, "r5")
        for n in (1, 2):
            os.makedirs(os.path.join(r5, f"run-{n}"))
            _write(os.path.join(r5, f"run-{n}", "hybrid.json"), {"ranked": {}})
        R.R4_REPOS, R.R5_QUERIES, R.R6_HELDOUT, R.R5_ARMS_DIR = ("r",), self.dev, self.held, r5
        R.MODEL_FILE, R.MODEL_SHA256 = model, _sha(model)
        R.check_r5_queries = lambda path, r4, sums: R.check_queries(path, sums)  # no round-4 file here
        R.pinned_offsets = lambda: offsets
        R.app_head = lambda: "fixture"

    def run_dir(self, name):
        p = os.path.join(self.dir, name)
        os.makedirs(p)
        with open(os.path.join(p, "queries-r5.sha256"), "w") as fh:
            fh.write(_sha(self.dev) + "\n")
        with open(os.path.join(p, "queries-r6-heldout.sha256"), "w") as fh:
            fh.write(_sha(self.held) + "\n")
        return p

    def base(self, name="m1", run_no=1, embedder=None, **kw):
        import wrapper_r7
        return wrapper_r7.run_base(self.R, self.run_dir(name), run_no, embedder=embedder or fake_embedder(),
                                   embed_model=M, github_path=self.git, github_sha=_sha(self.git), data_dir=self.data, **kw)

    def plain(self, name="plain", run_no=1):
        """run_r6 as it is, only its embedder name patched by the test."""
        self.R.app_embedder = fake_embedder
        out = self.run_dir(name)
        self.R.run_r6("6-base", out, run_no, data_dir=self.data)
        return self.R.load_json(os.path.join(out, f"run-{run_no}", "6-base.json"))


class TestCutCounts(unittest.TestCase):
    # Break: a counter that checks one cap only, counts ">=" instead of ">", or counts the
    # texts under a cap gives another count at one of the three caps.
    def test_fake_lengths_give_counts_over_each_of_three_caps(self):
        import wrapper_r7
        self.assertEqual(wrapper_r7.cut_counts([400, 600, 3000, 9000]), {512: 3, 2048: 2, 8192: 1})
        self.assertEqual(wrapper_r7.cut_counts([512, 2048, 8192]), {512: 2, 2048: 1, 8192: 0})  # at a cap is not over it


LANGS = ("python", "javascript", "typescript", "tsx")
DEV = [{"id": f"D-{lang}-{i}", "language": lang} for lang in LANGS for i in range(4)]  # 16 dev questions


def flips(fix_ids, loss_ids, base_hits=()):
    """(m1 ranks, bge ranks): fixes are m1 rank 2 / bge miss; losses bge rank 1 / m1 rank 6 (a miss
    at hit@5); base_hits are rank 3 in both; every other question misses in both."""
    m1, bge = {}, {}
    for x in DEV:
        i = x["id"]
        m1[i], bge[i] = (2, None) if i in fix_ids else (6, 1) if i in loss_ids else (3, 3) if i in base_hits else (None, None)
    return m1, bge


def two_runs(run1, run2):
    return [run1[0], run2[0]], [run1[1], run2[1]]


SIX_IN_3 = ("D-python-0", "D-python-1", "D-javascript-0", "D-javascript-1", "D-typescript-0", "D-typescript-1")


class TestKeepRule(unittest.TestCase):
    # Break: a fix bar other than 6, losses allowed, fewer than 3 languages accepted, one run
    # enough, or held-out / GitHub let into the verdict, gives the other verdict on one case.
    def test_six_fixes_in_three_languages_no_loss_in_both_runs_keeps_m1(self):
        import wrapper_r7
        r = flips(SIX_IN_3, (), base_hits=("D-tsx-0",))
        got = wrapper_r7.keep_rule(DEV, *two_runs(r, r))
        self.assertEqual(got["verdict"], "keep m1")
        self.assertEqual([(len(x["fixes"]), len(x["losses"]), x["languages"]) for x in got["runs"]], [(6, 0, 3), (6, 0, 3)])

    def test_held_out_and_github_worse_for_m1_never_change_a_dev_keep(self):
        import wrapper_r7
        r = flips(SIX_IN_3, ())
        held = [{"id": "H-1", "language": "python"}, {"id": "H-2", "language": "tsx"}]
        worse = ([{"H-1": None, "H-2": None}] * 2, [{"H-1": 1, "H-2": 2}] * 2)  # m1 loses both, both runs
        got = wrapper_r7.keep_rule(DEV, *two_runs(r, r), side={"heldout": (held, *worse), "github": (held, *worse)})
        self.assertEqual(got["verdict"], "keep m1")
        self.assertEqual(got["side"]["heldout"], [{"fixes": [], "losses": ["H-1", "H-2"]}] * 2)

    def test_edges_below_the_bar_keep_bge_small(self):
        import wrapper_r7
        five_in_3 = SIX_IN_3[:5]
        six_in_2 = ("D-python-0", "D-python-1", "D-python-2", "D-javascript-0", "D-javascript-1", "D-javascript-2")
        nine = SIX_IN_3 + ("D-tsx-0", "D-tsx-1", "D-tsx-2")
        cases = {"5 fixes in 3 languages": (flips(five_in_3, ()),) * 2,
                 "6 fixes in 2 languages": (flips(six_in_2, ()),) * 2,
                 "9 fixes, 1 loss": (flips(nine, ("D-tsx-3",)),) * 2,
                 "run 1 passes, run 2 fails": (flips(SIX_IN_3, ()), flips(five_in_3, ()))}
        for name, (r1, r2) in cases.items():
            with self.subTest(name):
                self.assertEqual(wrapper_r7.keep_rule(DEV, *two_runs(r1, r2))["verdict"], "keep bge-small")


def piece(repo, file, start, read_end):
    return {"repo": repo, "file": file, "name": "u", "unit_start": start, "start_line": start, "end_line": read_end + 5,
            "read_end_line": read_end}


class TestSideScores(unittest.TestCase):
    # Break: a near window of +11 lines counted, the repo left out of near or alternates, the
    # end_line read instead of read_end_line, or alternates ignored gives another count.
    def test_three_hand_questions_give_near10_and_with_alternates_counts(self):
        import wrapper_r7
        qs = [{"id": "Q1", "repo": "r", "file": "f.py", "start_line": 20, "end_line": 25},
              {"id": "Q2", "repo": "r", "file": "f.py", "start_line": 20, "end_line": 25},
              {"id": "Q3", "repo": "r", "file": "g.py", "start_line": 100, "end_line": 101}]
        ranked = {"Q1": [piece("r", "f.py", 35, 40)],  # start 35 = 25 + 10: near, not a strict hit
                  "Q2": [piece("r", "f.py", 36, 40),  # +11: not near
                         piece("other", "f.py", 20, 25),  # gold lines, other repo: nothing
                         piece("r", "f.py", 1, 9)],  # read_end 9 < 20 - 10; its end_line 14 would be near
                  "Q3": [piece("r", "g.py", 112, 120), piece("r", "h.py", 1, 5)]}  # h.py 5..6 is Q3's alternate
        alts = {"Q3": [["h.py", 5, 6]], "Q2": [["f.py", 60, 61]]}  # Q2's alternate lies past its top 5
        ranked["Q2"] = ranked["Q2"] + [piece("r", "x.py", 1, 1)] * 2 + [piece("r", "f.py", 60, 61)]
        got = wrapper_r7.side_scores(qs, ranked, alts)
        self.assertEqual(got, {"strict5": 0, "alt5": 1, "near10": 1, "alt_ids": ["Q3"], "near_ids": ["Q1"]})


class TestUnreachableGold(unittest.TestCase):
    # Break: matching by file name alone (repo ignored), a reversed test, or "reachable" scores
    # that drop the wrong question hides a gold file the 50,000-byte skip left with no chunk.
    def test_gold_file_with_no_chunk_in_its_repo_is_listed_and_dropped_alone(self):
        import wrapper_r7
        chunks = [{"repo": "r1", "file": "a.py"}, {"repo": "r1", "file": "a.py"}]
        qs = [{"id": "G1", "repo": "r2", "file": "a.py"}, {"id": "G2", "repo": "r1", "file": "a.py"},
              {"id": "G3", "repo": "r1", "file": "a.py"}]
        self.assertEqual(wrapper_r7.unreachable_gold(qs, chunks), ["G1"])
        self.assertEqual([x["id"] for x in wrapper_r7.reachable(qs, chunks)], ["G2", "G3"])


class TestWrapperSwap(unittest.TestCase):
    # Break: the embedder patched on another module object, a wrapper that reorders or cuts the
    # lists, or a scorer that marks every query a hit gives other top 1s, depths or span ranks.
    def test_one_hot_swap_gives_hand_top1_depth_and_span_hits_equal_to_plain_run_r6(self):
        fx = Fixture()
        got = fx.base()
        names = {q: [e["name"] for e in es] for q, es in got["dev"]["ranked"].items()}
        self.assertEqual([names[q["id"]][0] for q in DEV_Q], [f"fn{i}" for i in range(10)])
        self.assertEqual((got["depth"], {len(v) for v in names.values()}), (50, {12}))  # 12 < 50: every chunk
        self.assertEqual(got["dev"]["span_ranks"], {**{f"R5-python-{i:02d}": 1 for i in range(8)},
                                                    "R5-python-08": None, "R5-python-09": None})
        plain = fx.plain()
        self.assertEqual(got["dev"]["span_ranks"], plain["dev"]["span_ranks"])
        self.assertEqual(got["dev"]["unit_ranks"], plain["dev"]["unit_ranks"])
        self.assertEqual(got["embed_model"], M)


class TestSwapReachesTheVectorLeg(unittest.TestCase):
    # Break: the embedder name left unpatched (run_r6 then embeds with the app's bge-small, whose
    # top 1 on this fixture can still be fn<i>): only the one-hot vectors give cosines of exactly 1 and 0.
    def test_vector_leg_scores_are_the_one_hot_cosines(self):
        fx = Fixture()
        fx.base("swap")
        legs = fx.R.load_json(os.path.join(fx.dir, "swap", "run-1", "legs.json"))
        vec = legs["R5-python-03"]["vector"]
        self.assertEqual(vec[0], [fx.R.fixed_chunk_id("r", chunk(3)), 1.0])
        self.assertEqual(sorted({s for _, s in vec[1:]}), [0.0])


def leg_chunk(j):
    return {"repo": "r", "file": "f.py", "name": f"f{j:02d}", "language": "python", "unit_start": 10 * j + 1,
            "start_line": 10 * j + 1, "end_line": 10 * j + 5, "text": f"def f{j:02d}():\n    return alpha"}


def angle_embedder():
    """Chunk f<j> -> (1, j / 100): cosine to the query (1, 0) falls with j, so the vector leg is
    f00, f01, .. f59 (rank j + 1). Every chunk holds "alpha" once at the same length, so the BM25
    leg ties and keeps upload order, the same 60."""
    def vec(text):
        m = re.search(r"f(\d\d)\(", text)
        return [1.0, int(m.group(1)) / 100] if m else [1.0, 0.0]
    return (lambda texts: [vec(t) for t in texts]), vec


class TestLegSaving(unittest.TestCase):
    # Break: saving the 50 ids of the RRF_PER_LEG search (no gold at rank 55), saving one leg,
    # or widening the fusion itself changes legs.json or the fused 50.
    def test_each_leg_saves_its_own_top_200_and_the_fused_50_stays_as_it_was(self):
        def q(qid, j):
            return dict(question(qid, j, (10 * j + 2, 10 * j + 3), "alpha"), unit=f"f{j:02d}", question="where alpha")
        chunks = [leg_chunk(j) for j in range(60)]
        fx = Fixture(chunks=chunks, dev=[q("R5-python-00", 54)], held=[q("R6-python-00", 0)], git=[q("R7-python-00", 1)])
        got = fx.base("legs", embedder=angle_embedder())
        flat = fx.base("flat", embedder=angle_embedder(), legs=False)
        gold = fx.R.fixed_chunk_id("r", chunks[54])
        legs = fx.R.load_json(os.path.join(fx.dir, "legs", "run-1", "legs.json"))
        self.assertEqual(sorted(legs), ["R5-python-00", "R6-python-00", "R7-python-00"])
        dev = legs["R5-python-00"]
        self.assertEqual((len(dev["vector"]), len(dev["bm25"])), (60, 60))
        self.assertEqual(dev["vector"][54][0], gold)
        self.assertEqual(dev["bm25"][54][0], gold)  # tie: upload order
        self.assertEqual(dev["vector"][0], [fx.R.fixed_chunk_id("r", chunks[0]), 1.0])
        fused = [e["id"] for e in got["dev"]["ranked"]["R5-python-00"]]
        self.assertEqual((len(fused), gold in fused), (50, False))
        self.assertEqual(got["dev"]["ranked"], flat["dev"]["ranked"])
        self.assertEqual(got["legs_file"], "legs.json")
        self.assertFalse(os.path.exists(os.path.join(fx.dir, "flat", "run-1", "legs.json")))


class ReverseScorer:
    """Stands in for rerank.CrossEncoderScorer: records every (query, texts) and scores text k as
    k, so the re-sort reverses each list."""
    calls = []

    def __init__(self, step, cache_dir, threads, **kw):
        self.model_name, self.limit = f"fake-{step}", 1024

    def counts(self):
        return {"inputs": sum(len(t) for _, t in self.calls)}

    def __call__(self, query, texts):
        self.calls.append((query, list(texts)))
        return [float(k) for k in range(len(texts))]


def rerank_fixture():
    fx = Fixture()  # puts shared/ on sys.path
    import rerank
    fx.base("m1")
    ReverseScorer.calls = []
    old = rerank.CrossEncoderScorer
    rerank.CrossEncoderScorer = ReverseScorer
    return fx, (lambda: setattr(rerank, "CrossEncoderScorer", old))


class TestRerankBase(unittest.TestCase):
    # Break: 6d left on R6_BASE_DIR (bge's lists), the GitHub 40 not re-sorted, or base_run
    # naming another folder makes the m1-6d number a re-sort of something else.
    def test_rerank_reads_the_base_folder_it_was_given(self):
        import wrapper_r7
        fx, undo = rerank_fixture()
        self.addCleanup(undo)
        base_dir = os.path.join(fx.dir, "m1")
        got = wrapper_r7.run_rerank(fx.R, base_dir, fx.run_dir("m1-6d"), 1, embed_model=M, github_path=fx.git,
                                    github_sha=_sha(fx.git), data_dir=fx.data)
        top1 = lambda part, q: got[part]["ranked"][q][0]["name"]  # noqa: E731
        # base q0: fn0, fn10, fn11, fn1 .. fn9 -> reversed: fn9 first; base q9: fn9, fn10, fn11, fn0 .. fn8 -> fn8
        self.assertEqual((top1("dev", "R5-python-00"), top1("dev", "R5-python-09")), ("fn9", "fn8"))
        self.assertEqual(top1("github", "R7-python-01"), "fn9")  # base fn7, fn10, fn11, fn0 .. fn6, fn8, fn9
        self.assertEqual(ReverseScorer.calls[0], (DEV_Q[0]["question"], [chunk(i)["text"] for i in [0, 10, 11] + list(range(1, 10))]))
        self.assertEqual(got["base_run"], os.path.join(base_dir, "run-1"))
        self.assertEqual(got["embed_model"], M)

    def test_rerank_left_on_the_bge_base_raises_base_mismatch_before_scoring(self):
        import wrapper_r7
        fx, undo = rerank_fixture()
        self.addCleanup(undo)
        out = fx.run_dir("no-repoint")
        with self.assertRaises(wrapper_r7.BaseMismatch):  # saved bge base: no embed_model key = bge-small
            wrapper_r7.run_rerank(fx.R, fx.R.R6_BASE_DIR, out, 1, embed_model=M, github_path=fx.git,
                                  github_sha=_sha(fx.git), data_dir=fx.data)
        self.assertEqual((ReverseScorer.calls, os.path.exists(os.path.join(out, "run-1"))), ([], False))


class TestCrossingCell(unittest.TestCase):
    # Break: recall_at counting only "all" (or only the query's own position) drops the GitHub
    # crossing question from its own cell or from the total.
    def test_a_crossing_question_is_counted_in_its_own_cell_and_in_all(self):
        import wrapper_r7
        R = wrapper_r7.load_retrieval(RETRIEVAL)
        qs = [dict(question("X1", 2, (22, 23), "word2", position="crossing"), language="tsx"),
              dict(question("X2", 3, (32, 33), "word3"), language="tsx")]
        hit = lambda q: dict(chunk(int(q["unit"][2:])), read_end_line=10 * int(q["unit"][2:]) + 5)  # noqa: E731
        ranked = {"X1": [hit(qs[1])] * 15 + [hit(qs[0])], "X2": [hit(qs[1])]}  # X1's gold at rank 16
        got = R.recall_at(qs, ranked, R.span_hit)["tsx"]
        self.assertEqual(got, {"crossing": {"10": 0, "20": 1, "50": 1}, "inside": {"10": 1, "20": 1, "50": 1},
                               "all": {"10": 1, "20": 2, "50": 2}})


class TestGithubSet(unittest.TestCase):
    # Break: GitHub scored with the dev (or held-out) list, left empty, or its queries mixed into
    # the dev ranking changes these literals or the dev numbers.
    def test_github_hit5_and_recall50_are_hand_counts_and_dev_is_unchanged(self):
        fx = Fixture()
        got = fx.base()
        gh = got["github"]
        self.assertEqual(gh["span_ranks"], {"R7-python-00": 8, "R7-python-01": 1})  # G-0: fn3, fn10, fn11, fn0, fn1, fn2, fn4, fn5
        self.assertEqual(gh["span"]["python"]["all"]["hit5"], 1)
        self.assertEqual(gh["recall"]["span"]["python"]["all"]["50"], 2)  # both golds sit in the top 50
        self.assertEqual(gh["recall"]["span"]["python"]["crossing"]["50"], 1)  # the crossing cell exists, G-0 in it
        self.assertEqual(sorted(gh["ranked"]), ["R7-python-00", "R7-python-01"])
        plain = fx.plain()
        for part in ("dev", "heldout"):
            self.assertEqual(got[part]["span"], plain[part]["span"])
            self.assertEqual(got[part]["ranked"], plain[part]["ranked"])
        self.assertNotIn("R7-python-00", got["dev"]["ranked"])

    def test_a_github_file_changed_by_one_byte_fails_the_gate_before_any_scoring(self):
        import wrapper_r7
        fx = Fixture()
        frozen = _sha(fx.git)
        with open(fx.git, "rb") as fh:
            raw = bytearray(fh.read())
        raw = raw.replace(b"word3", b"word4")  # one byte changed, still valid JSON
        with open(fx.git, "wb") as fh:
            fh.write(bytes(raw))
        out = fx.run_dir("gated")
        called = []
        fx.R.app_embedder = lambda: called.append("embedder") or fake_embedder()
        with self.assertRaises(fx.R.GateFail):
            wrapper_r7.run_base(fx.R, out, 1, embed_model=M, github_path=fx.git, github_sha=frozen, data_dir=fx.data)
        self.assertEqual(called, [])
        self.assertFalse(os.path.exists(os.path.join(out, "run-1")))


class KwScorer(ReverseScorer):
    made = []

    def __init__(self, step, cache_dir, threads, **kw):
        super().__init__(step, cache_dir, threads)
        KwScorer.made.append(dict(kw, threads=threads))


class TestRerankSettings(unittest.TestCase):
    # Break: the scorer left at rerank.py's batch 64 (killed above 4 GB) or with the memory pool
    # on, or a run JSON with no `settings`, so a resume cannot tell a batch-64 run from batch 4.
    def test_6d_scores_at_batch_4_with_the_pool_off_and_says_so_in_the_run_json(self):
        import wrapper_r7
        fx, undo = rerank_fixture()
        self.addCleanup(undo)
        import rerank
        rerank.CrossEncoderScorer, KwScorer.made = KwScorer, []
        os.environ["EMBED_THREADS"] = "8"
        got = wrapper_r7.run_rerank(fx.R, os.path.join(fx.dir, "m1"), fx.run_dir("m1-6d"), 1, embed_model=M,
                                    github_path=fx.git, github_sha=_sha(fx.git), data_dir=fx.data)
        (kw,) = KwScorer.made
        self.assertEqual((kw["batch_size"], kw["threads"], kw["encoder_cls"].keywords), (4, 8, {"enable_cpu_mem_arena": False}))
        s = got["settings"]
        self.assertEqual((s["batch_size"], s["mem_arena"], s["threads"], s["max_length"], s["fastembed"]),
                         (4, False, 8, 1024, "0.9.1"))
        self.assertEqual(s["reranker_onnx_sha256"], "0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012")


class TestResumeCheck(unittest.TestCase):
    # Break: a torn run JSON reused (parse not checked), another arm's settings reused (settings
    # not compared), or a good arm redone (everything renamed) wastes or fakes a run.
    def test_torn_and_other_settings_arms_go_to_crash_and_only_the_good_arm_is_reused(self):
        import wrapper_r7
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        want = {"batch_size": 4, "threads": 8}
        full = json.dumps({"step": "6d", "settings": want, "dev": {"ranked": {"q": [1, 2]}}})
        arms = {"torn": full[:len(full) // 2], "other": json.dumps({"step": "6d", "settings": {"batch_size": 64, "threads": 8}}),
                "good": full}
        paths = {}
        for name, body in arms.items():
            d = os.path.join(tmp.name, name)
            os.makedirs(os.path.join(d, "run-1"))
            os.makedirs(os.path.join(d, "logs"))
            paths[name] = (os.path.join(d, "run-1", "6d.json"), os.path.join(d, "logs", "6d-1"))
            for path, text in ((paths[name][0], body), (paths[name][1], "PROGRESS done=200 total=200 ts=1\n"),
                               (paths[name][1] + ".exit", "0\n")):
                with open(path, "w") as fh:
                    fh.write(text)
        got = {name: wrapper_r7.resume_check(j, log, want) for name, (j, log) in paths.items()}
        self.assertEqual(got, {"torn": "redo", "other": "redo", "good": "reuse"})
        for name in ("torn", "other"):
            j, log = paths[name]
            self.assertEqual((os.path.exists(j), os.path.exists(j + ".crash"), os.path.exists(log), os.path.exists(log + ".crash")),
                             (False, True, False, True), name)
        self.assertEqual((os.path.exists(paths["good"][0]), os.path.exists(paths["good"][0] + ".crash")), (True, False))


if __name__ == "__main__":
    unittest.main()
