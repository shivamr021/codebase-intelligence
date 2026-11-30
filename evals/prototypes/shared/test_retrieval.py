"""Tests for the round-4 retrieval check (style: prototypes-ai hitl/test_main.py).

Each test names the break it catches. Expected values are hand-worked literals,
never computed by retrieval.py. Runs in .venv-app (the app's pins + rich).
"""
import hashlib
import os
import tempfile
import unittest

from retrieval import (GateFail, RepoIndex, baseline_chunks, build_arm, check_queries, check_units, resolve_texts,
                       units_fingerprint, is_hit, pick_units, score_queries, span_position)


def words(text):
    """Fake tokenizer: 1 word = 1 token, plus the 2 special tokens (as scorer.count_words)."""
    return len(text.split()) + 2


class TestSpanPosition(unittest.TestCase):
    """Edge: where the app's 512-token truncation falls inside a unit."""

    LINES = ["a b", "c d", "e", "f g"]  # 2, 2, 1, 2 words

    def test_span_starting_at_the_first_dropped_token_is_past_one_line_earlier_is_crossing(self):
        # Break: off-by-one at the truncation line (< for <=, prefix taken through the
        # span's first line, or the unit start ignored).
        # Hand count, limit 6 = 4 words + 2 specials:
        #   lines 1-2 -> 4 words + 2 = 6 <= 6: inside.
        #   span 3-3: prefix lines 1-2 = 6 >= 6 fills the window: past.
        #   span 2-3: lines 1-3 = 7 > 6, prefix line 1 = 4 < 6: crossing.
        #   unit starting at line 2, span 3-3: lines 2-3 = 3 words + 2 = 5 <= 6: inside.
        cases = [((1, 1, 2), "inside"), ((1, 3, 3), "past"), ((1, 2, 3), "crossing"),
                 ((1, 3, 4), "past"), ((2, 3, 3), "inside")]
        got = [(args, span_position(self.LINES, *args, count_tokens=words, limit=6)) for args, _ in cases]
        self.assertEqual(got, cases)


def unit(repo, name, tokens, language="python"):
    return {"repo": repo, "file": f"{name}.py", "language": language, "name": name,
            "start_line": 1, "end_line": 9, "tokens": tokens}


class TestPickUnits(unittest.TestCase):
    """Middle: the 20 query units per language are long, spread over repos, seeded."""

    POOL = ([unit("a", f"a{i}", 600) for i in range(5)] + [unit("a", "short", 512)]
            + [unit("b", f"b{i}", 513) for i in range(2)] + [unit("c", "ts", 900, "typescript")])

    def test_picks_take_turns_over_repos_skip_units_at_the_limit_and_other_languages(self):
        # Break: picks drawn from the pooled list (repo a crowds out b), "> 512" written
        # as ">= 512" (short sneaks in), language filter lost (ts sneaks in), or the
        # seed ignored. Hand count: 5 picks over a (5 long) and b (2 long), turns
        # a, b, a, b, a -> {a: 3, b: 2}; b runs out after 2.
        picks = pick_units(self.POOL, "python", 5, seed=7)
        self.assertEqual(sorted(p["repo"] for p in picks), ["a", "a", "a", "b", "b"])
        self.assertNotIn("short", [p["name"] for p in picks])
        # Asked for 8: only 7 python units are over 512 (a 5 + b 2), so 7 come back.
        self.assertEqual(len(pick_units(self.POOL, "python", 8, seed=7)), 7)
        self.assertEqual(pick_units(self.POOL, "python", 5, seed=7), picks)
        self.assertNotEqual([p["name"] for p in pick_units(self.POOL, "python", 7, seed=8)],
                            [p["name"] for p in pick_units(self.POOL, "python", 7, seed=7)])


def chunk(start, end, file="src/a.py", repo="r1", name="f", text=None):
    return {"repo": repo, "file": file, "name": name, "start_line": start, "end_line": end,
            "text": text if text is not None else f"{file}:{start}-{end}"}


QUERY = {"id": "Q", "language": "python", "repo": "r1", "file": "src/a.py", "start_line": 9, "end_line": 12,
         "position": "past"}


class TestHitRule(unittest.TestCase):
    """Bad + edge: a hit is the answer's file and an overlapping line range, nothing else."""

    def test_same_lines_in_another_file_or_another_repo_are_not_hits(self):
        # Break: the hit rule compares lines only (or file only, or drops the repo).
        # Hand check: lines 9-12 everywhere; only r1/src/a.py is the answer.
        got = [is_hit(c, QUERY) for c in (chunk(9, 12), chunk(9, 12, file="src/b.py"),
                                           chunk(9, 12, repo="r2"), chunk(1, 30, file="src/a.pyx"))]
        self.assertEqual(got, [True, False, False, False])

    def test_span_crossing_a_window_boundary_is_hit_by_both_windows_and_not_by_a_neighbour(self):
        # Break: overlap written with < instead of <= (edge lines missed), or "contains the whole
        # span" instead of "overlaps" (a window holding half the answer would never count).
        # Hand check, span 9-12: 1-9 shares line 9, 10-11 inside, 12-20 shares line 12,
        # 1-8 ends before, 13-20 starts after.
        got = [is_hit(chunk(s, e), QUERY) for s, e in ((1, 9), (10, 11), (12, 20), (1, 8), (13, 20))]
        self.assertEqual(got, [True, True, True, False, False])


MISS = chunk(9, 12, file="src/other.py")


def q(qid, language="python", position="past"):
    return dict(QUERY, id=qid, language=language, position=position)


class TestScores(unittest.TestCase):
    """Bad + edge: hit@1, hit@5 and MRR@10 per language and position."""

    def test_scorer_that_marks_every_query_a_hit_fails_these_hand_counted_ranks(self):
        # Break: a scorer that calls everything a hit (4/4, 4/4, 1.0), ranks counted from 0,
        # MRR past rank 10 counted, or hit@5 taken as hit@10.
        # Hand count: first hits at ranks 1, 3, 7 and 11.
        #   hit@1 = 1 of 4; hit@5 = 2 of 4 (ranks 1, 3); MRR@10 = (1 + 1/3 + 1/7 + 0) / 4 = 31/84 = 0.36905.
        ranked = {"q1": [chunk(9, 12)], "q2": [MISS, MISS, chunk(9, 12)],
                  "q3": [MISS] * 6 + [chunk(9, 12)], "q4": [MISS] * 10 + [chunk(9, 12)]}
        got = score_queries([q("q1"), q("q2"), q("q3"), q("q4")], ranked)["python"]["past"]
        self.assertEqual((got["n"], got["hit1"], got["hit5"]), (4, 1, 2))
        self.assertAlmostEqual(got["mrr"], 0.36905, places=5)

    def test_overlapping_windows_that_both_hit_count_once_in_hit_at_5(self):
        # Break: hit@5 counts hit chunks instead of queries (3 here), or MRR sums every hit
        # (1/2 + 1/3 + 1/4) instead of taking the first. Hand count: 1 query, first hit at rank 2.
        ranked = {"q1": [MISS, chunk(1, 9), chunk(10, 11), chunk(12, 20)]}
        got = score_queries([q("q1")], ranked)["python"]["past"]
        self.assertEqual((got["n"], got["hit1"], got["hit5"], got["mrr"]), (1, 0, 1, 0.5))


def fake_embed(table):
    """Text -> hand-picked unit vector; records every call so the tests see what was embedded."""
    calls = []

    def embed(texts):
        calls.extend(texts)
        return [table[t] for t in texts]
    embed.calls = calls
    return embed


class TestIdCollisions(unittest.TestCase):
    """Edge: the app's point ID is repo:file:name:start_line (embedder.py:83); a repeat overwrites."""

    def test_a_chunk_overwritten_by_an_id_collision_cannot_be_returned(self):
        # Break: chunks kept in a list (no overwrite), first write wins instead of the last
        # (Qdrant upsert keeps the last), ID without start_line (gamma would collide too),
        # or the overwritten count off by one.
        # Hand check: alpha and beta share src/a.py:f:5 -> beta replaces alpha; gamma starts at 10.
        # Query [1, 0]: alpha would score 1.0, but it is gone; gamma 0.6, beta 0.0.
        chunks = [chunk(5, 9, text="alpha"), chunk(5, 12, text="beta"), chunk(10, 14, text="gamma")]
        embed = fake_embed({"alpha": [1.0, 0.0], "beta": [0.0, 1.0], "gamma": [0.6, 0.8]})
        index = RepoIndex("r1", chunks, embed)
        self.assertEqual((index.stored, index.overwritten), (2, 1))
        self.assertEqual([c["text"] for c in index.search([1.0, 0.0], k=10)], ["gamma", "beta"])


class TestGates(unittest.TestCase):
    """Bad: a run on changed inputs must refuse to score."""

    def test_a_changed_queries_file_fails_the_gate_and_the_frozen_one_passes(self):
        # Break: the gate hashes another file, compares only a prefix, or is never called.
        # Literal: sha256 of the 3 bytes "abc" (FIPS 180-2 test vector).
        abc = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        with tempfile.TemporaryDirectory() as d:
            path, sums = os.path.join(d, "queries.json"), os.path.join(d, "queries.sha256")
            with open(path, "w") as fh:
                fh.write("abc")
            with open(sums, "w") as fh:
                fh.write(f"{abc}  shared/queries.json\n")
            self.assertEqual(check_queries(path, sums), abc)
            with open(path, "w") as fh:
                fh.write("abd")
            with self.assertRaisesRegex(GateFail, "queries.json"):
                check_queries(path, sums)

    def test_an_arm_that_saw_different_units_fails_the_gate(self):
        # Break: the gate compares unit counts only (both lists hold 2 units), checks only
        # the first arm, or never runs. Hand fixture: arm-c's second unit ends at line 8, not 9.
        same = [("r1", {"units": [unit("r1", "f", 10), unit("r1", "g", 10)]})]
        other = [("r1", {"units": [unit("r1", "f", 10), dict(unit("r1", "g", 10), end_line=8)]})]
        read = lambda repo, file: "\n".join(f"line {i}" for i in range(1, 10))  # noqa: E731
        docs = [build_arm(name, units, read, factory=None, count_tokens=words)
                for name, units in (("arm-a", same), ("arm-b", same), ("arm-c", other))]
        check_units(docs[:2], units_fingerprint(same))
        with self.assertRaisesRegex(GateFail, "arm-c"):
            check_units(docs, units_fingerprint(same))


def three_windows(count_tokens, overlap, language):
    """Fake splitter: windows 1-3, 4-6, 7-9 of the file's own lines."""
    def split(source, unit_start, unit_end, limit):
        lines = source.split("\n")
        return [(s, s + 2, "\n".join(lines[s - 1:s + 2])) for s in (1, 4, 7)]
    return split


class TestNameHeader(unittest.TestCase):
    """Edge: arm 3 = arm 2's windows, each window after the first led by the unit's name."""

    def test_header_line_is_on_windows_2_and_3_only_and_only_in_the_header_arm(self):
        # Break: header on the first window too (the unit's own first line names it already),
        # header added in every arm, header line counted into the line range (lines shift),
        # or file and name swapped. Hand fixture: one 600-token unit `f` in src/a.py, lines "l1".."l9".
        units = [("r1", {"units": [dict(unit("r1", "f", 600), file="src/a.py")]})]
        read = lambda repo, file: "\n".join(f"l{i}" for i in range(1, 10))  # noqa: E731
        plain = build_arm("line-windows", units, read, three_windows, words)["chunks"]
        named = build_arm("line-windows+name", units, read, three_windows, words, header=True)["chunks"]
        self.assertEqual([(c["start_line"], c["end_line"], c["text"]) for c in plain],
                         [(1, 3, "l1\nl2\nl3"), (4, 6, "l4\nl5\nl6"), (7, 9, "l7\nl8\nl9")])
        self.assertEqual([(c["start_line"], c["end_line"], c["text"]) for c in named],
                         [(1, 3, "l1\nl2\nl3"), (4, 6, "src/a.py :: f\nl4\nl5\nl6"),
                          (7, 9, "src/a.py :: f\nl7\nl8\nl9")])


class TestBaselineIsTheApp(unittest.TestCase):
    """Middle + bad: arm 1 embeds exactly the text the app stores today."""

    BODY = "\n".join(f"        x_{i:03d} = 'abcdefghij'  # pad" for i in range(100))  # 100 x 35 chars
    SOURCE = ("class C:\n    def m(self):\n" + BODY + "\n\n\ndef g():\n"
              "    return 'a string long enough for the 50-character minimum'\n")

    def _repo(self, d):
        os.makedirs(os.path.join(d, "pkg"))
        with open(os.path.join(d, "pkg", "long.py"), "w") as fh:
            fh.write(self.SOURCE)

    def test_app_text_is_cut_at_3000_characters_and_starts_at_the_node(self):
        # Break: baseline rebuilt from whole lines (m would start with 4 spaces), the 3000-char
        # cut or its marker left out (3600+ chars), or units read in another order.
        # Hand count: lines 1 class C, 2 def m, 3-102 body, 105-106 g. C and m are over
        # 3000 chars -> 3000 + len("\n... [truncated]") = 3016; g = 8 + 1 + 12 + 49 + 1 = 71 chars.
        units = {"units": [{"file": "pkg/long.py", "name": "C", "start_line": 1, "end_line": 102},
                           {"file": "pkg/long.py", "name": "m", "start_line": 2, "end_line": 102},
                           {"file": "pkg/long.py", "name": "g", "start_line": 105, "end_line": 106}]}
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            got = baseline_chunks("r1", d, units)
        self.assertEqual([(c["name"], c["start_line"], c["end_line"], len(c["text"])) for c in got],
                         [("C", 1, 102, 3016), ("m", 2, 102, 3016), ("g", 105, 106, 71)])
        self.assertTrue(got[1]["text"].startswith("def m(self):\n        x_000"))
        self.assertTrue(got[1]["text"].endswith("\n... [truncated]"))

    def test_unit_list_that_differs_from_what_the_app_emits_now_is_refused(self):
        # Break: baseline trusts the stored list (an app change would go unseen).
        # Hand fixture: the list says g ends at line 107; the app says 106.
        units = {"units": [{"file": "pkg/long.py", "name": "C", "start_line": 1, "end_line": 102},
                           {"file": "pkg/long.py", "name": "m", "start_line": 2, "end_line": 102},
                           {"file": "pkg/long.py", "name": "g", "start_line": 105, "end_line": 107}]}
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            with self.assertRaisesRegex(GateFail, "r1"):
                baseline_chunks("r1", d, units)


class TestUnitsUnderTheLimit(unittest.TestCase):
    """Edge: a splitter arm stores units at or under 512 tokens exactly as the app does."""

    def test_a_unit_of_exactly_512_tokens_is_one_unsplit_chunk_and_513_is_windowed(self):
        # Break: "<= 512" written as "< 512" (a unit the model reads whole gets cut, and its
        # app text replaced by file lines). Hand fixture: units of 512 and 513 tokens, lines 1-9.
        units = [("r1", {"units": [dict(unit("r1", "at", 512), file="src/a.py"),
                                   dict(unit("r1", "over", 513), file="src/a.py")]})]
        read = lambda repo, file: "\n".join(f"l{i}" for i in range(1, 10))  # noqa: E731
        got = build_arm("line-windows", units, read, three_windows, words)["chunks"]
        self.assertEqual([(c["name"], c["start_line"], c["end_line"], c["text"]) for c in got],
                         [("at", 1, 9, None), ("over", 1, 3, "l1\nl2\nl3"),
                          ("over", 4, 6, "l4\nl5\nl6"), ("over", 7, 9, "l7\nl8\nl9")])

    def test_two_units_with_one_key_get_the_app_texts_in_order(self):
        # Break: the lookup keyed without a count (both rows get the first text), or the
        # splitter's own text kept. Hand fixture: two anonymous arrows on line 3 of one file
        # (round 3 #3) with app texts "(a) => a + 1" and "(b) => b * 2"; window text untouched.
        app = {"chunks": [chunk(3, 3, name="anonymous", text="(a) => a + 1"),
                          chunk(3, 3, name="anonymous", text="(b) => b * 2")]}
        under = dict(chunk(3, 3, name="anonymous"), text=None)
        arm = {"chunks": [under, dict(under),
                          chunk(5, 9, name="big", text="window 5-9")]}
        self.assertEqual([c["text"] for c in resolve_texts(arm, app)], ["(a) => a + 1", "(b) => b * 2", "window 5-9"])


PROBE = """
import json, socket, sys
sys.path.insert(0, "shared")
import retrieval
retrieval.no_network()
for probe in (lambda: socket.create_connection(("127.0.0.1", 9), timeout=1),
              lambda: socket.getaddrinfo("localhost", 9)):
    try:
        probe()
    except OSError:
        pass
guard = len(retrieval.NETWORK_CALLS)
del retrieval.NETWORK_CALLS[:]
ident = retrieval.chunk_id("r1", {"file": "src/a.py", "name": "f", "start_line": 9})
embed, query_vector = retrieval.app_embedder()
dims = (len(embed(["def f(): return 1"])[0]), len(query_vector("where is f")))
print(json.dumps({"guard": guard, "calls": retrieval.NETWORK_CALLS, "id": ident, "dims": dims}))
"""


class TestNoNetwork(unittest.TestCase):
    """Bad: a measured run makes no network call at all (brief: network only for installs and the model)."""

    def test_ids_and_vectors_come_from_the_app_with_zero_socket_calls(self):
        # Break: the app's embedder.py imported whole for _chunk_id, so its module-level
        # QdrantClient (embedder.py:30) asks the configured server for its version; or the
        # model fetched from the hub. Fresh interpreter, so no module is cached. The guard
        # half proves the counter sees a real connect and a real name lookup (2 calls). Literals: md5 of "r1:src/a.py:f:9:HEAD"
        # by hand with hashlib; bge-small has 384 dims.
        import json
        import subprocess
        import sys
        run = subprocess.run([sys.executable, "-c", PROBE], capture_output=True, text=True,
                             cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             env=dict(os.environ, EMBED_THREADS="1"))
        self.assertEqual(run.returncode, 0, run.stderr.strip().splitlines()[-1:])
        got = json.loads(run.stdout.strip().splitlines()[-1])
        self.assertEqual(got["guard"], 2)
        self.assertEqual(got["calls"], [])
        self.assertEqual(got["id"], "0c35985257d248244e4557c9a6e0e68b")
        self.assertEqual(got["dims"], [384, 384])


def word_offsets(text):
    """Fake tokenizer offsets: 1 word = 1 content token (the 2 special tokens are not content)."""
    import re
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]


# Lines 10-13: "a b", "c d", "e", "f g". Limit 6 = 2 specials + 4 content tokens a, b, c, d,
# so the model reads lines 10-11 and never sees e, f, g.
CUT = chunk(10, 13, text="a b\nc d\ne\nf g")


class TestStrictHit(unittest.TestCase):
    """Edge (round 5 Part 1): a hit counts only lines the model actually read."""

    def test_span_ending_exactly_at_read_end_line_is_a_strict_hit(self):
        # Break: read_end_line counted from line 0 of the text instead of the chunk's start
        # line (gives 1, not 11), or the strict overlap written with > instead of >=.
        # Hand count: 4 content tokens a b c d end on text line 2 = file line 11.
        from retrieval import read_end_line, strict_hit
        c = dict(CUT, read_end_line=read_end_line(CUT, word_offsets, limit=6))
        self.assertEqual(c["read_end_line"], 11)
        self.assertTrue(strict_hit(c, dict(QUERY, start_line=11, end_line=11)))

    def test_span_starting_one_line_after_read_end_line_is_a_strict_miss_but_a_lenient_hit(self):
        # Break: the embedder's limit taken as content tokens (limit, not limit - 2: e and f
        # would count, read_end 13), or strict_hit falling back to the chunk's end line.
        # Hand count: read_end 11; span 12-13 lies inside the chunk's lines 10-13.
        from retrieval import read_end_line, strict_hit
        c = dict(CUT, read_end_line=read_end_line(CUT, word_offsets, limit=6))
        span = dict(QUERY, start_line=12, end_line=13)
        self.assertEqual((is_hit(c, span), strict_hit(c, span)), (True, False))

    def test_a_chunk_cut_at_3000_characters_before_the_token_limit_ends_on_the_cut_line(self):
        # Break: the app's char cut ignored (a chunk under the token limit treated as read
        # whole: 500), or the "\n... [truncated]" marker line counted as a file line (252).
        # Hand count: line 1 "def f():" is 9 chars with its newline; lines 2-500 are 12 chars
        # ("abcdefghijk\n"). 9 + 249 x 12 = 2997, so char 3000 is the 3rd char of line 251.
        # Tokens: 1 + 249 + 1 ("abc") + 2 marker words = 253, under 598 content tokens.
        from retrieval import read_end_line
        source = "def f():\n" + "abcdefghijk\n" * 499
        app_text = source[:3000] + "\n... [truncated]"  # chunker.py:267
        c = chunk(1, 500, text=app_text)
        self.assertEqual(read_end_line(c, word_offsets, limit=600), 251)

    def test_a_name_header_line_is_not_a_file_line(self):
        # Break: the header line of the +name arm counted as the window's first file line
        # (every read_end one line too far: 21), or a cut inside the header taken as reading
        # the first file line. Hand count, window lines 20-22 after the header "src/a.py :: f":
        #   limit 6 -> 4 tokens: src/a.py, ::, f, x -> file line 20.
        #   limit 4 -> 2 tokens: src/a.py, :: -> no file line read -> 19 (start - 1), never a hit.
        from retrieval import read_end_line, strict_hit
        c = chunk(20, 22, text="src/a.py :: f\nx y\nz w\nq r")
        self.assertEqual((read_end_line(c, word_offsets, limit=6), read_end_line(c, word_offsets, limit=4)), (20, 19))
        self.assertFalse(strict_hit(dict(c, read_end_line=19), dict(QUERY, start_line=20, end_line=20)))

    def test_the_pinned_tokenizer_keeps_510_content_tokens_as_the_embedder_does(self):
        # Break: the special tokens [CLS]/[SEP] counted as content (509 lines), the limit
        # taken as content tokens (512), or offsets taken from another tokenizer.
        # Hand count: 600 lines of "a", 1 token each; 512 - 2 specials = 510 -> line 510.
        # Assumption named: fastembed truncates right at 512 ids, specials included
        # (fastembed/common/preprocessor_utils.py:101); the same file's own truncation must agree.
        from tokenizers import Tokenizer
        from retrieval import TOKENIZER, pinned_offsets, read_end_line
        c = chunk(1, 600, text="\n".join(["a"] * 600))
        self.assertEqual(read_end_line(c, pinned_offsets()), 510)
        tok = Tokenizer.from_file(TOKENIZER)
        tok.enable_truncation(512)
        enc = tok.encode(c["text"])
        self.assertEqual((len(enc.ids), sum(enc.special_tokens_mask)), (512, 2))


READ_CUT = dict(chunk(5, 20), read_end_line=8)  # holds span 9-12 in its lines, but the model read only 5-8
READ_HIT = dict(chunk(9, 12), read_end_line=12)
READ_MISS = dict(MISS, read_end_line=12)


class TestStrictScores(unittest.TestCase):
    """Bad (round 5 Part 1): strict scores and truncation-class misses from hand-counted ranks."""

    def test_strict_scorer_that_marks_every_query_a_hit_fails_and_truncation_misses_are_counted(self):
        # Break: a scorer passing every query (4/4/1.0), strict scores read with the lenient
        # rule (= lenient numbers), or truncation-class taken as every strict miss (q3 only here).
        # Hand count, span 9-12:
        #   q1 [cut, miss, hit]: lenient 1, strict 3.  q2 [hit]: 1, 1.
        #   q3 [miss, cut]: lenient 2, strict none -> truncation-class.  q4 [miss x 6, hit]: 7, 7.
        #   strict: hit@1 1, hit@5 2, MRR (1/3 + 1 + 0 + 1/7) / 4 = 31/84 = 0.36905.
        #   lenient: hit@1 2, hit@5 3, MRR (1 + 1 + 1/2 + 1/7) / 4 = 37/56 = 0.66071.
        from retrieval import strict_hit, truncation_class
        ranked = {"q1": [READ_CUT, READ_MISS, READ_HIT], "q2": [READ_HIT], "q3": [READ_MISS, READ_CUT],
                  "q4": [READ_MISS] * 6 + [READ_HIT]}
        queries = [q("q1"), q("q2"), q("q3"), q("q4")]
        strict = score_queries(queries, ranked, hit=strict_hit)["python"]["past"]
        lenient = score_queries(queries, ranked)["python"]["past"]
        self.assertEqual((strict["hit1"], strict["hit5"], strict["mrr"]), (1, 2, 0.36905))
        self.assertEqual((lenient["hit1"], lenient["hit5"], lenient["mrr"]), (2, 3, 0.66071))
        self.assertEqual(truncation_class(queries, ranked), ["q3"])

    def test_a_saved_ranked_entry_reads_the_text_of_the_chunk_the_app_id_kept(self):
        # Break: the re-score looks up the first chunk with that app ID (alpha), not the last
        # (beta, as Qdrant's upsert keeps), or reads a chunk of another repo with the same key.
        # Hand count, limit 6 -> 4 tokens: beta "p q r / s t u ..." read through line 6;
        # alpha would give 8; gamma (2 tokens) is read whole -> its end line 14.
        from retrieval import attach_read_end
        chunks = [chunk(5, 9, text="a\nb\nc\nd\ne"), chunk(5, 12, text="p q r\ns t u\nv\nw\nx\ny\nz\nzz"),
                  chunk(10, 14, text="g h"), chunk(5, 12, repo="r2", text="one\ntwo\nthree\nfour\nfive")]
        saved = {"Q": [{k: c[k] for k in ("repo", "file", "name", "start_line", "end_line")}
                       for c in (chunks[1], chunks[2])]}
        got = attach_read_end(saved, chunks, word_offsets, limit=6)
        self.assertEqual([c["read_end_line"] for c in got["Q"]], [6, 14])


# Round 5 Part 2. The real zod case (round 4 baseline chunks): two nested arrows on
# packages/bench/validate-vs-safeparse.ts lines 141-145, with the same name and lines.
ZOD_FILE = "packages/bench/validate-vs-safeparse.ts"
ZOD_BODY = "() => {\n    const r = s.safeParse(pool[idx++ & 63]);\n    sink += r.success ? 1 : 0;\n    escaped = r;\n  }"
ZOD_OUTER = chunk(141, 145, file=ZOD_FILE, repo="zod", name="anonymous", text="(s: z.ZodType) => " + ZOD_BODY)
ZOD_INNER = chunk(141, 145, file=ZOD_FILE, repo="zod", name="anonymous", text=ZOD_BODY)


class TestFixedId(unittest.TestCase):
    """Edge + bad (round 5): the QAD17 collision-free ID; only text-identical chunks may merge."""

    def test_two_nested_arrows_with_one_name_and_one_line_range_both_survive_the_fixed_id(self):
        # Break: the fixed ID built without the text hash (the two arrows collide as under the
        # app ID), the text hash taken over another field, the end line left out, or the
        # stored/overwritten counts swapped. Literals by hand with hashlib, QAD17 formula:
        #   md5("zod:packages/bench/validate-vs-safeparse.ts:anonymous:141:145:<sha256(text)[:16]>:HEAD")
        #   outer sha256[:16] 2a965828a993b887 -> d2f8a8561a886f142be1a15f5fb3ec00
        #   inner sha256[:16] 59d69725ea6d08f4 -> c63e1b9d33cf3f6288268b9f9fbe6b96
        #   app ID md5("zod:packages/bench/validate-vs-safeparse.ts:anonymous:141:HEAD") is one key for both.
        from retrieval import chunk_id, fixed_chunk_id
        self.assertEqual([fixed_chunk_id("zod", c) for c in (ZOD_OUTER, ZOD_INNER)],
                         ["d2f8a8561a886f142be1a15f5fb3ec00", "c63e1b9d33cf3f6288268b9f9fbe6b96"])
        self.assertEqual({chunk_id("zod", c) for c in (ZOD_OUTER, ZOD_INNER)}, {"bf79cef18ae6d5ae15856dd9bb8f2d69"})
        embed = fake_embed({ZOD_OUTER["text"]: [1.0, 0.0], ZOD_INNER["text"]: [0.0, 1.0]})
        fixed = RepoIndex("zod", [ZOD_OUTER, ZOD_INNER], embed, key=fixed_chunk_id)
        app = RepoIndex("zod", [ZOD_OUTER, ZOD_INNER], embed)
        self.assertEqual((fixed.stored, fixed.overwritten, app.stored, app.overwritten), (2, 0, 1, 1))
        self.assertEqual([c["text"] for c in fixed.search([1.0, 0.0], k=10)], [ZOD_OUTER["text"], ZOD_INNER["text"]])

    def test_two_chunks_with_the_same_lines_and_text_merge_and_count_as_a_duplicate_not_a_loss(self):
        # Break: every fixed-ID repeat counted as lost (the gate would fail a harmless dedupe),
        # merged duplicates never counted, or the app-ID count mixed into the fixed-ID counts.
        # Hand fixture: d1 and d2 are the same lines 3-4 and the same text "x = 1"; e is 5-6.
        # Fixed ID: d1 = d2 -> 1 merged, 0 lost, 2 stored. App ID (start line only) also 1 overwritten.
        from retrieval import fixed_chunk_id
        d1, d2, e = chunk(3, 4, text="x = 1"), chunk(3, 4, text="x = 1"), chunk(5, 6, text="y = 2")
        embed = fake_embed({"x = 1": [1.0, 0.0], "y = 2": [0.0, 1.0]})
        fixed = RepoIndex("r1", [d1, d2, e], embed, key=fixed_chunk_id)
        app = RepoIndex("r1", [d1, d2, e], embed)
        self.assertEqual((fixed.stored, fixed.merged, fixed.lost), (2, 1, 0))
        self.assertEqual((app.overwritten, app.merged, app.lost), (1, 1, 0))

    def test_an_arm_that_loses_a_chunk_with_different_text_under_its_id_fails_the_gate(self):
        # Break: the gate never called, the gate counting merged duplicates as fine but also
        # letting a different-text loss through, or the gate built with the app ID (which loses
        # the zod pair and would fail every real run). Hand fixture: a key that ignores the
        # text (end line only) collides the zod pair -> 1 lost -> GateFail naming the arm;
        # the QAD17 key keeps both and passes with 2 stored.
        from retrieval import fixed_index
        embed = fake_embed({ZOD_OUTER["text"]: [1.0, 0.0], ZOD_INNER["text"]: [0.0, 1.0]})
        no_text = lambda repo, c: f"{repo}:{c['file']}:{c['name']}:{c['start_line']}:{c['end_line']}"  # noqa: E731
        with self.assertRaisesRegex(GateFail, "arm-x"):
            fixed_index("arm-x", "zod", [ZOD_OUTER, ZOD_INNER], embed, key=no_text)
        self.assertEqual(fixed_index("arm-x", "zod", [ZOD_OUTER, ZOD_INNER], embed).stored, 2)


class TestRrf(unittest.TestCase):
    """Edge (round 5): reciprocal rank fusion, K=60, at most n per leg."""

    def test_a_chunk_in_only_one_leg_keeps_its_one_leg_score_and_the_leg_is_cut_at_n(self):
        # Break: a chunk missing from a leg dropped (intersection, not union), a missing leg
        # scored as rank 0 (1/60), K taken as 0, or the per-leg cut applied after fusion.
        # Hand count, vector [a, b, c], keyword [b, d]: b 1/62 + 1/61 = 0.03252, a 1/61 = 0.01639,
        # d 1/62 = 0.01613, c 1/63 = 0.01587 -> b a d c. With n = 2 the vector leg is [a, b]: b a d.
        from retrieval import rrf
        self.assertEqual(rrf([["a", "b", "c"], ["b", "d"]], k=60, n=50), ["b", "a", "d", "c"])
        self.assertEqual(rrf([["a", "b", "c"], ["b", "d"]], k=60, n=2), ["b", "a", "d"])
        # K matters: vector [a, b, c], keyword [c, d, b]. K 60: c 1/63 + 1/61 = 0.032266, b 1/62 + 1/63
        # = 0.032002, a 1/61 = 0.016393, d 1/62 = 0.016129 -> c b a d. K 0 would give a 1 > b 0.833 -> c a b d.
        self.assertEqual(rrf([["a", "b", "c"], ["c", "d", "b"]], k=60, n=50), ["c", "b", "a", "d"])

    def test_tied_scores_keep_first_appearance_order_vector_leg_first(self):
        # Break: ties broken by ID text ("alpha" < "zeta"), by the keyword leg first, or an
        # unstable sort. Hand count: zeta 1/61 + 1/62 and alpha 1/62 + 1/61 are equal sums;
        # zeta appears first (vector rank 1). One-leg tie: p and q both 1/61; p is in leg 1.
        from retrieval import rrf
        self.assertEqual(rrf([["zeta", "alpha"], ["alpha", "zeta"]], k=60, n=50), ["zeta", "alpha"])
        self.assertEqual(rrf([["p"], ["q"]], k=60, n=50), ["p", "q"])


def window(start, end, name="f", unit_start=10, read_end=None):
    return dict(chunk(start, end, name=name), unit_start=unit_start,
                read_end_line=end if read_end is None else read_end)


class TestSmallToBig(unittest.TestCase):
    """Edge (round 5): rank windows, return each window's whole parent unit once."""

    def test_three_windows_of_one_unit_give_one_entry_matched_by_the_best_window(self):
        # Break: no dedupe (f returned 3 times, crowding g out of the top 5), the matched
        # window taken as the last or the first by line instead of the best ranked, or the
        # unit's lines not restored. Hand fixture: unit f lines 10-40 in windows 10-20, 21-30,
        # 31-40; unit g lines 50-55 is one chunk. Ranked [w 21-30, g, w 10-20, w 31-40]
        # -> f (10-40, matched 21-30), g (50-55, matched 50-55).
        from retrieval import small_to_big
        ranked = [window(21, 30), window(50, 55, name="g", unit_start=50), window(10, 20), window(31, 40)]
        unit_end = {("r1", "src/a.py", "f", 10): 40, ("r1", "src/a.py", "g", 50): 55}
        got = small_to_big(ranked, unit_end)
        self.assertEqual([(e["name"], e["start_line"], e["end_line"], e["matched"]["start_line"]) for e in got],
                         [("f", 10, 40, 21), ("g", 50, 55, 50)])


class TestRound5HitRules(unittest.TestCase):
    """Edge (round 5): span-hit reads only what the model read, of the window that matched;
    unit-hit asks only whether the piece comes from the answer's unit."""

    def test_span_hit_reads_the_matched_window_and_unit_hit_the_parent_unit(self):
        # Break: span-hit on a small-to-big entry read over the whole unit (10-40 holds 12-14),
        # span-hit falling back to the chunk's end line (read 10-15 of 10-20 holds no 18), unit-hit
        # by file only (method m sits in the answer's file), or unit-hit by lines only.
        # Hand fixture: answer unit f starts at line 10; spans 12-14 and 18-18.
        from retrieval import small_to_big, span_hit, unit_hit
        ask = lambda s, e: dict(QUERY, unit="f", unit_start=10, start_line=s, end_line=e)  # noqa: E731
        entry = small_to_big([window(31, 40)], {("r1", "src/a.py", "f", 10): 40})[0]
        cut = window(10, 20, read_end=15)
        method = window(11, 14, name="m", unit_start=11)
        got = [(span_hit(c, ask(s, e)), unit_hit(c, ask(s, e))) for c, s, e in
               ((entry, 12, 14), (cut, 18, 18), (cut, 12, 14), (method, 12, 14))]
        self.assertEqual(got, [(False, True), (False, True), (True, True), (True, False)])


def lang_queries(*languages):
    return [q(f"q{i}", language=lang) for i, lang in enumerate(languages, start=1)]


class TestDecision(unittest.TestCase):
    """Bad (round 5): the QAD18 rule must never call a small gap a win."""

    def test_a_one_query_gap_or_four_clean_flips_is_no_win_and_six_flips_over_3_languages_are(self):
        # Break: "beats baseline" read as any higher count (a 1-query gap would be proposed),
        # the sign test one-sided (4-0 gives p 0.0625) or skipped, ties counted as flips,
        # languages not checked, or only run 1 read. Hand counts (rank 1 = hit@5, None = miss):
        #   A: 4 queries, 1 per language; base hits q1-q3, arm q1-q4: flips 1-0, p = 2 x 1/2 = 1.0.
        #   B: 2 python, 2 javascript, 2 typescript; base misses all, arm hits all: flips 6-0,
        #      p = 2 x (1/2)^6 = 0.03125, 3 of 4 languages won -> propose.
        #   C: 1 query per language, arm hits all 4, base none: flips 4-0, p = 2 x (1/2)^4 = 0.125.
        #   D: B in run 1, but in run 2 the arm equals the base -> not both runs.
        from retrieval import qad18
        a = lang_queries("python", "javascript", "typescript", "tsx")
        b = lang_queries("python", "python", "javascript", "javascript", "typescript", "typescript")
        hits = lambda qs, ids: {x["id"]: 1 if x["id"] in ids else None for x in qs}  # noqa: E731
        none_b, all_b = hits(b, set()), hits(b, {x["id"] for x in b})
        cases = {
            "A": qad18(a, [hits(a, {"q1", "q2", "q3", "q4"})] * 2, [hits(a, {"q1", "q2", "q3"})] * 2),
            "B": qad18(b, [all_b, all_b], [none_b, none_b]),
            "C": qad18(a, [hits(a, {"q1", "q2", "q3", "q4"})] * 2, [hits(a, set())] * 2),
            "D": qad18(b, [all_b, none_b], [none_b, none_b]),
        }
        self.assertEqual({k: (v["propose"], v["p"]) for k, v in cases.items()},
                         {"A": (False, 1.0), "B": (True, 0.03125), "C": (False, 0.125), "D": (False, 0.03125)})
        self.assertEqual((cases["B"]["flips"], cases["B"]["languages_won"]), ((6, 0), 3))

    def test_six_flips_in_one_language_or_significant_flips_against_the_arm_are_no_win(self):
        # Break: languages not checked (E would be proposed), or "beats baseline" dropped so a
        # significant sign test in the wrong direction passes (F would be proposed).
        # Hand counts: E: 6 python queries, base none, arm all: flips 6-0, p 0.03125, 1 language won.
        #   F: 12 python queries base hits, arm misses; 1 query each in javascript, typescript, tsx
        #      base misses, arm hits: flips 3-12, p = 2 x (1 + 15 + 105 + 455) / 2^15 = 0.03515625,
        #      3 languages won, arm total 3 < base 12.
        from retrieval import qad18
        hits = lambda qs, ids: {x["id"]: 1 if x["id"] in ids else None for x in qs}  # noqa: E731
        e = lang_queries(*["python"] * 6)
        f = lang_queries(*["python"] * 12, "javascript", "typescript", "tsx")
        py = {x["id"] for x in f if x["language"] == "python"}
        cases = {"E": qad18(e, [hits(e, {x["id"] for x in e})] * 2, [hits(e, set())] * 2),
                 "F": qad18(f, [hits(f, {x["id"] for x in f} - py)] * 2, [hits(f, py)] * 2)}
        self.assertEqual({k: (v["propose"], v["flips"], v["p"], v["languages_won"]) for k, v in cases.items()},
                         {"E": (False, (6, 0), 0.03125, 1), "F": (False, (3, 12), 0.03515625, 3)})

    def test_six_clean_flips_over_exactly_two_languages_are_no_win_in_both_runs(self):
        # Break: the language bar lowered to 2 of 4 (`won >= 2`), or languages counted from the
        # flips' languages instead of per-language totals. Hand count: 3 python + 3 javascript
        # queries, base misses all, arm hits all, both runs: flips 6-0, p = 2 x (1/2)^6 = 0.03125
        # (< 0.05), languages won 2 (python 3 > 0, javascript 3 > 0; typescript and tsx have none).
        from retrieval import qad18
        g = lang_queries(*["python"] * 3, *["javascript"] * 3)
        all_g, none_g = {x["id"]: 1 for x in g}, {x["id"]: None for x in g}
        got = qad18(g, [all_g, all_g], [none_g, none_g])
        self.assertEqual((got["propose"], got["flips"], got["p"], got["languages_won"]), (False, (6, 0), 0.03125, 2))


def hits_of(qs, ids):
    return {x["id"]: 1 if x["id"] in ids else None for x in qs}


DEV6 = lang_queries(*["python"] * 2, *["javascript"] * 2, *["typescript"] * 2)  # 6-0 over 3 languages
HELD10 = [dict(x, id=f"h{x['id']}") for x in lang_queries(*["tsx"] * 10)]


RENAMED = dict(window(30, 45, name="fetchUserProfile", unit_start=20), app_name="anonymous", id="x", tokens=9)
ANON_QUERY = dict(QUERY, unit="anonymous", unit_start=20, start_line=31, end_line=33)


class TestRenamedUnits(unittest.TestCase):
    """Edge (round 6, step 6a): a renamed unit is still found by everything that keys on the app's name."""

    def test_a_renamed_window_still_unit_hits_its_frozen_anonymous_query_after_it_is_saved(self):
        # Break: unit_hit keyed on the new name (the frozen query says "anonymous"), or the saved
        # entry dropping app_name. Hand fixture: window 30-45 of the unit at line 20, app name
        # anonymous, new name fetchUserProfile; frozen query unit "anonymous", unit_start 20.
        # Another anonymous unit at line 50 must still miss.
        from retrieval import compact, unit_hit
        other = dict(window(50, 60, name="load.map callback", unit_start=50), app_name="anonymous", id="y")
        self.assertEqual([unit_hit(RENAMED, ANON_QUERY), unit_hit(compact(RENAMED, 9), ANON_QUERY), unit_hit(other, ANON_QUERY)],
                         [True, True, False])

    def test_a_renamed_arm_passes_the_units_gate_and_its_headers_carry_the_new_name(self):
        # Break: the fingerprint hashing the new names (the gate refuses the arm), the header
        # written with the app's name ("src/a.py :: anonymous"), or chunks losing app_name.
        # Hand fixture: one 600-token unit at lines 1-9, app name anonymous, new name
        # fetchUserProfile; three_windows cuts 1-3, 4-6, 7-9; headers on windows 2 and 3 only.
        app_units = [("r1", {"units": [dict(unit("r1", "anonymous", 600), file="src/a.py")]})]
        renamed = [("r1", {"units": [dict(app_units[0][1]["units"][0], name="fetchUserProfile", app_name="anonymous")]})]
        read = lambda repo, file: "\n".join(f"l{i}" for i in range(1, 10))  # noqa: E731
        doc = build_arm("hybrid+names", renamed, read, three_windows, words, header=True)
        check_units([doc], units_fingerprint(app_units))
        self.assertEqual([(c["name"], c["app_name"], c["text"].split("\n")[0]) for c in doc["chunks"]],
                         [("fetchUserProfile", "anonymous", "l1"), ("fetchUserProfile", "anonymous", "src/a.py :: fetchUserProfile"),
                          ("fetchUserProfile", "anonymous", "src/a.py :: fetchUserProfile")])

    def test_resolve_texts_and_small_to_big_find_a_renamed_unit_by_its_app_name(self):
        # Break: resolve_texts keyed on the new name (KeyError: the app's chunk says anonymous), or
        # small-to-big's unit_end lookup keyed on it (KeyError, or the window's own lines kept).
        # Hand fixture: a unit under the limit, lines 3-3, app text "(a) => a + 1", new name
        # "inc"; a renamed window 30-45 of the unit at 20 that ends at line 60 (unit_end).
        from retrieval import small_to_big
        app = {"chunks": [chunk(3, 3, name="anonymous", text="(a) => a + 1")]}
        arm = {"chunks": [dict(chunk(3, 3, name="inc"), app_name="anonymous", text=None)]}
        self.assertEqual([(c["name"], c["text"]) for c in resolve_texts(arm, app)], [("inc", "(a) => a + 1")])
        got = small_to_big([RENAMED], {("r1", "src/a.py", "anonymous", 20): 60})[0]
        self.assertEqual((got["name"], got["start_line"], got["end_line"], got["matched"]["start_line"]),
                         ("fetchUserProfile", 20, 60, 30))


API_LINES = ["const fetchUserProfile =", "  async () => {", "    const url = base + '/settings';", "    let response = null;",
             "    for (let attempt = 0; attempt < 3; attempt++) {", "      response = await request(url);",
             "      if (response.ok) break;", "    }", "    return response.json();", "  };"]


def two_windows(count_tokens, overlap, language):
    """Fake splitter: windows 2-4 and 5-10 of the file's own lines."""
    def split(source, unit_start, unit_end, limit):
        lines = source.split("\n")
        return [(s, e, "\n".join(lines[s - 1:e])) for s, e in ((2, 4), (5, 10))]
    return split


class TestNamesEverywhere(unittest.TestCase):
    """Edge (round 6, step 6a-all): every chunk of a renamed unit carries its name header."""

    def test_a_renamed_unit_heads_every_window_and_its_small_twin_heads_the_app_text_others_keep_round_5(self):
        # Break: window 1 or a unit of 512 tokens or fewer left without the header (6a's rule), the
        # header added to a unit the app named (`load`) or to one still anonymous, the app's text
        # replaced instead of prefixed, or the header written with the app's name. Hand fixture
        # (src/a.py, lines l1..l9, three_windows cuts 1-3, 4-6, 7-9):
        #   fetchUserProfile (app: anonymous), 600 tokens -> 3 windows, all headed;
        #   load (app: load), 600 tokens -> window 1 plain, windows 2-3 headed (round 5);
        #   anonymous (still anonymous), 600 tokens -> window 1 plain;
        #   inc (app: anonymous), 100 tokens, lines 3-3 -> "src/a.py :: inc" + "\n" + the app's text.
        big = lambda name, app: dict(unit("r1", name, 600), file="src/a.py", app_name=app)  # noqa: E731
        units = [("r1", {"units": [big("fetchUserProfile", "anonymous"), big("load", "load"), big("anonymous", "anonymous"),
                                   dict(unit("r1", "inc", 100), file="src/a.py", start_line=3, end_line=3, app_name="anonymous")]})]
        read = lambda repo, file: "\n".join(f"l{i}" for i in range(1, 10))  # noqa: E731
        doc = build_arm("names-everywhere", units, read, three_windows, words, header=True, header_all=True)
        app = {"chunks": [chunk(3, 3, name="anonymous", text="(a) => a + 1")]}
        got = [(c["name"], c["text"].split("\n")[0]) for c in resolve_texts(doc, app)]
        hdr = "src/a.py :: "
        self.assertEqual(got, [("fetchUserProfile", hdr + "fetchUserProfile")] * 3 + [("load", "l1"), ("load", hdr + "load"),
                               ("load", hdr + "load"), ("anonymous", "l1"), ("anonymous", hdr + "anonymous"),
                               ("anonymous", hdr + "anonymous"), ("inc", hdr + "inc")])
        self.assertEqual(resolve_texts(doc, app)[-1]["text"], "src/a.py :: inc\n(a) => a + 1")

    def test_a_query_naming_a_small_renamed_arrow_finds_it_first_only_when_its_text_carries_the_header(self):
        # Break: the small unit's header never reaching the indexed text (6a's rule), or the header
        # put on the chunk but not on the text BM25 indexes. Hand fixture: src/api.js; the arrow
        # bound to fetchUserProfile is lines 2-4, 100 tokens, its app text never says the name.
        # Vectors: its text (headed or plain) [0.6, 0.8]; 3 others [1, 0]; query [1, 0] -> vector
        # leg others first, it 4th.
        # Question "how often does fetchUserProfile try again": with the header only it shares words
        # -> keyword leg [it]; RRF it 1/64 + 1/61 = 0.0320 > other0 1/61 -> it first, read to line 4.
        # Without the header the keyword leg is empty -> other0 first.
        from retrieval import arm_rankings
        app_text = "\n".join(API_LINES[1:4])
        u = dict(unit("r1", "fetchUserProfile", 100, language="javascript"), file="src/api.js", start_line=2, end_line=4,
                 app_name="anonymous")
        app = {"chunks": [chunk(2, 4, file="src/api.js", name="anonymous", text=app_text)]}
        others = [dict(c, app_name=c["name"]) for c in OTHERS]
        tops = []
        for every in (True, False):
            doc = build_arm("names-everywhere", [("r1", {"units": [u]})], None, three_windows, words, header=True,
                            header_all=every)
            chunks = [dict(c, unit_start=2) for c in resolve_texts(doc, app)] + others
            vectors = {chunks[0]["text"]: [0.6, 0.8], **{c["text"]: [1.0, 0.0] for c in others}}
            query = dict(QUERY, id="N", file="src/api.js", unit="anonymous", unit_start=2, start_line=4, end_line=4,
                         question="how often does fetchUserProfile try again")
            top = arm_rankings("hybrid", chunks, [query], fake_embed(vectors), lambda text: [1.0, 0.0], word_offsets,
                               MID_UNIT_END)["N"][0]
            tops.append((top["file"], top["start_line"], top["read_end_line"]))
        self.assertEqual(tops, [("src/api.js", 2, 4), ("src/b.py", 20, 20)])


class TestApplyNames(unittest.TestCase):
    """Edge (round 6, step 6a): the saved names go onto the units list before chunking, row by row."""

    def test_saved_names_go_on_in_list_order_and_a_names_file_for_other_units_is_refused(self):
        # Break: names zipped onto the wrong units (no row check), the app's name lost, or a names
        # file from another unit list accepted. Hand fixture: r1 has `load` 1-9 and an anonymous
        # unit 10-20; the names file says load / fetchUserProfile. A file whose second row starts
        # at line 11 must raise GateFail.
        from retrieval import GateFail, apply_names
        units = [("r1", {"units": [dict(unit("r1", "load", 100), file="src/a.py", start_line=1, end_line=9),
                                   dict(unit("r1", "anonymous", 600), file="src/a.py", start_line=10, end_line=20)]})]
        rows = [["src/a.py", 1, 9, "load", "load", "app"], ["src/a.py", 10, 20, "anonymous", "fetchUserProfile", "const"]]
        got = apply_names(units, {"repos": {"r1": {"units": rows}}})
        self.assertEqual([(u["name"], u["app_name"]) for u in got[0][1]["units"]],
                         [("load", "load"), ("fetchUserProfile", "anonymous")])
        self.assertEqual(units[0][1]["units"][1]["name"], "anonymous")  # the input list is not changed
        rows[1][1] = 11
        with self.assertRaises(GateFail):
            apply_names(units, {"repos": {"r1": {"units": rows}}})


class TestNamesMiddle(unittest.TestCase):
    """Middle (round 6, step 6a): a query that names an arrow's variable finds the window whose header names it."""

    def test_a_query_naming_the_arrows_variable_returns_window_2_first_and_the_app_name_does_not(self):
        # Break: the new name never reaching the header (BM25 sees "anonymous"), or applied after
        # chunking (the header is written from the units list). Hand fixture: src/api.js, the arrow
        # bound to fetchUserProfile starts on line 2 (its own lines never say the name), 600 tokens,
        # windows 2-4 (W1) and 5-10 (W2, header). Vectors: W1 [1, 0], W2 [0.8, 0.6], 3 others [0, 1];
        # query [1, 0] -> vector leg W1, W2, others. Question "how often does fetchUserProfile try
        # again": with the new name only W2 shares words (fetchuserprofile, fetch, user, profile in
        # its header) -> keyword leg [W2]; RRF W2 1/62 + 1/61 = 0.0325 > W1 1/61 -> W2 first.
        # With the app's name the header says "anonymous", the keyword leg is empty -> W1 first.
        from retrieval import arm_rankings
        read = lambda repo, file: "\n".join(API_LINES)  # noqa: E731
        app_unit = dict(unit("r1", "anonymous", 600, language="javascript"), file="src/api.js", start_line=2, end_line=10)
        tops = []
        for u in (dict(app_unit, name="fetchUserProfile", app_name="anonymous"), app_unit):
            chunks = build_arm("hybrid", [("r1", {"units": [u]})], read, two_windows, words, header=True)["chunks"] + OTHERS
            vectors = {chunks[0]["text"]: [1.0, 0.0], chunks[1]["text"]: [0.8, 0.6], **{c["text"]: [0.0, 1.0] for c in OTHERS}}
            query = dict(QUERY, id="N", file="src/api.js", unit="anonymous", unit_start=2, start_line=6, end_line=6,
                         question="how often does fetchUserProfile try again")
            top = arm_rankings("hybrid", chunks, [query], fake_embed(vectors), lambda text: [1.0, 0.0], word_offsets,
                               {("r1", "src/api.js", "anonymous", 2): 10, **MID_UNIT_END})["N"][0]
            tops.append((top["start_line"], top["end_line"], top["text"].split("\n")[0]))
        self.assertEqual(tops, [(5, 10, "src/api.js :: fetchUserProfile"), (2, 4, "  async () => {")])


class TestKeepRule(unittest.TestCase):
    """Middle + edge + bad (round 6): QAD19 keeps a step only if it also holds on the held-out set."""

    def test_a_step_winning_six_to_zero_over_3_languages_but_9_vs_10_held_out_hits_is_dropped(self):
        # Break: the held-out leg skipped, read as "more than 0", or compared on the dev set.
        # Hand count: dev 6 queries (2 python, 2 javascript, 2 typescript), step hits all, stack none,
        # both runs: flips 6-0, p 0.03125 < 0.05, 3 languages won -> the dev leg passes.
        # Held-out 10 tsx queries: step hits h1..h9 = 9, stack hits all 10 -> 9 < 10 -> dropped.
        from retrieval import qad19
        dev_all, dev_none = hits_of(DEV6, {x["id"] for x in DEV6}), hits_of(DEV6, set())
        held_step, held_stack = hits_of(HELD10, {f"hq{i}" for i in range(1, 10)}), hits_of(HELD10, {x["id"] for x in HELD10})
        got = qad19(DEV6, [dev_all] * 2, [dev_none] * 2, HELD10, [held_step] * 2, [held_stack] * 2)
        self.assertEqual((got["kept"], got["dev_ok"], got["flips"], got["p"], got["languages_won"], got["held_hits"]),
                         (False, True, (6, 0), 0.03125, 3, (9, 10)))

    def test_a_keep_check_that_ignores_the_held_out_set_or_its_second_run_fails(self):
        # Break: the held-out leg left out (case B kept), read from run 1 only (case C kept), or
        # held-out hits read from the dev runs (step 6 >= stack 0, so B would be kept).
        # Same dev leg as above (passes). Held-out 10 tsx queries:
        #   A: step 10, stack 10, both runs -> 10 >= 10 -> kept.
        #   B: step 0, stack 10, both runs -> dropped.
        #   C: run 1 step 10 / stack 10, run 2 step 9 / stack 10 -> dropped.
        from retrieval import qad19
        dev_all, dev_none = hits_of(DEV6, {x["id"] for x in DEV6}), hits_of(DEV6, set())
        all_h, none_h = hits_of(HELD10, {x["id"] for x in HELD10}), hits_of(HELD10, set())
        nine = hits_of(HELD10, {f"hq{i}" for i in range(1, 10)})
        keep = lambda step, stack: qad19(DEV6, [dev_all] * 2, [dev_none] * 2, HELD10, step, stack)["kept"]  # noqa: E731
        self.assertEqual([keep([all_h] * 2, [all_h] * 2), keep([none_h] * 2, [all_h] * 2), keep([all_h, nine], [all_h] * 2)],
                         [True, False, False])

    def test_the_bar_for_three_rerankers_on_one_base_drops_p_0_03_and_keeps_p_0_016(self):
        # Break: the 6b-6d bar left at 0.05 (6-0 kept), or alpha ignored. The sign test is exact, so
        # the brief's p 0.03 / 0.01 are the nearest exact values: 6-0 gives 2 x (1/2)^6 = 0.03125,
        # 7-0 gives 2 x (1/2)^7 = 0.015625 (< 0.0167). Dev: 2 python + 2 javascript + 2 typescript
        # (+ 1 tsx for 7-0), step hits all, stack none; held-out equal (10 vs 10).
        from retrieval import qad19
        all_h = hits_of(HELD10, {x["id"] for x in HELD10})
        dev7 = DEV6 + [q("q7", language="tsx")]
        got = [qad19(d, [hits_of(d, {x["id"] for x in d})] * 2, [hits_of(d, set())] * 2, HELD10, [all_h] * 2, [all_h] * 2,
                     alpha=0.0167) for d in (DEV6, dev7)]
        self.assertEqual([(g["p"], g["kept"]) for g in got], [(0.03125, False), (0.015625, True)])


class TestShuffledProbe(unittest.TestCase):
    """Bad (round 5): a shuffled ranking must score near chance (books' shuffled probe)."""

    def test_a_shuffled_ranking_scores_near_chance_and_a_pass_all_scorer_does_not(self):
        # Break: the probe not shuffled (upload order puts the answer chunk at rank 1: 200/200),
        # the probe drawn from the answer's file lines only, or a hit rule that credits any chunk
        # of the file (200/200). Hand count: 100 chunks of 10 lines, only chunk 1-10 holds span
        # 5-5; 200 queries, hit@5 chance 5/100 -> mean 10, sd sqrt(200 x 0.05 x 0.95) = 3.08,
        # so hit@5 must sit in 1..19 (mean +- 3 sd). A pass-all hit rule scores 200.
        from retrieval import score_queries, shuffled_ranking, span_hit
        chunks = {"r1": [dict(chunk(10 * i + 1, 10 * i + 10), read_end_line=10 * i + 10) for i in range(100)]}
        queries = [dict(q(f"s{i}"), start_line=5, end_line=5) for i in range(200)]
        ranked = shuffled_ranking(queries, chunks, seed=20261119)
        got = score_queries(queries, ranked, hit=span_hit)["python"]["past"]["hit5"]
        self.assertTrue(1 <= got <= 19, got)
        self.assertEqual(score_queries(queries, ranked, hit=lambda c, x: True)["python"]["past"]["hit5"], 200)


class TestRound5QueriesGate(unittest.TestCase):
    """Bad (round 5): queries-r5.json is frozen and holds round 4's queries unchanged."""

    def test_a_changed_queries_r5_file_or_an_edited_round_4_query_fails_the_gate(self):
        # Break: the r5 gate hashes queries.json instead of queries-r5.json, never compares the
        # first queries with round 4's, or trusts round 4's file without its own sum.
        # Fixtures: r4 = 1 query "a"; r5 = "a" + "b". Sums by hand with hashlib on the bytes written.
        import json
        from retrieval import check_r5_queries
        r4_text = json.dumps({"queries": [{"id": "a", "question": "x?"}]})
        good = json.dumps({"queries": [{"id": "a", "question": "x?"}, {"id": "b", "question": "y?"}]})
        edited = json.dumps({"queries": [{"id": "a", "question": "z?"}, {"id": "b", "question": "y?"}]})
        sha = lambda s: hashlib.sha256(s.encode()).hexdigest()  # noqa: E731
        with tempfile.TemporaryDirectory() as d:
            r4, r5, sums = (os.path.join(d, n) for n in ("queries.json", "queries-r5.json", "queries-r5.sha256"))
            for path, text in ((r4, r4_text), (r5, good), (sums, f"{sha(good)}  shared/queries-r5.json\n")):
                with open(path, "w") as fh:
                    fh.write(text)
            self.assertEqual(check_r5_queries(r5, r4, sums, sha(r4_text)), sha(good))
            with self.assertRaisesRegex(GateFail, "queries.json"):
                check_r5_queries(r5, r4, sums, sha("other"))
            with open(r5, "w") as fh:
                fh.write(good + " ")
            with self.assertRaisesRegex(GateFail, "queries-r5.json"):
                check_r5_queries(r5, r4, sums, sha(r4_text))
            for path, text in ((r5, edited), (sums, f"{sha(edited)}  shared/queries-r5.json\n")):
                with open(path, "w") as fh:
                    fh.write(text)
            with self.assertRaisesRegex(GateFail, "round 4"):
                check_r5_queries(r5, r4, sums, sha(r4_text))


# Middle fixture (round 5): unit parse_header, src/a.py lines 1-6, words per line 2, 3, 3, 3, 3, 2.
# Limit 10 = 8 content tokens: the app's single chunk is read through line 3, so span 5-5 is past.
U_LINES = ["def parse_header(raw):", "    a = 1", "    b = 2", "    c = 3", "    token = raw.split(':')",
           "    return token"]
U_TEXT = "\n".join(U_LINES)
W2_TEXT = "src/a.py :: parse_header\n" + "\n".join(U_LINES[3:])  # header 3 + 3 + 3 (+2 unread) -> read to line 5


def mid(start, end, text, name="parse_header", unit_start=1, file="src/a.py"):
    return dict(chunk(start, end, file=file, name=name, text=text), language="python", unit_start=unit_start)


G_CHUNK = mid(10, 11, "def render():\n    return html", name="render", unit_start=10)
OTHERS = [mid(20 + i, 20 + i, f"def other{i}(): pass", name=f"other{i}", unit_start=20 + i, file="src/b.py")
          for i in range(3)]
LW_CHUNKS = [mid(1, 3, "\n".join(U_LINES[:3])), mid(4, 6, W2_TEXT), G_CHUNK] + OTHERS
MID_QUERY = dict(QUERY, id="M", file="src/a.py", unit="parse_header", unit_start=1, start_line=5, end_line=5,
                 question="where is the raw header split into tokens")
MID_VECTORS = {U_TEXT: [0.6, 0.8, 0.0], LW_CHUNKS[0]["text"]: [0.1, 0.9, 0.0], W2_TEXT: [0.9, 0.1, 0.0],
               G_CHUNK["text"]: [0.0, 1.0, 0.0], "\n".join(U_LINES[:4]): [0.0, 0.0, 1.0],
               "\n".join(U_LINES[4:]): [1.0, 0.0, 0.0], **{c["text"]: [0.0, 0.0, 1.0] for c in OTHERS}}
MID_UNIT_END = {("r1", "src/a.py", "parse_header", 1): 6, ("r1", "src/a.py", "render", 10): 11,
                **{("r1", "src/b.py", f"other{i}", 20 + i): 20 + i for i in range(3)}}


class TestArmsMiddle(unittest.TestCase):
    """Middle (round 5): each arm returns the right piece for a plain past-512 query."""

    def top(self, arm, chunks):
        from retrieval import arm_rankings, span_hit, unit_hit
        ranked = arm_rankings(arm, chunks, [MID_QUERY], fake_embed(MID_VECTORS), lambda text: [1.0, 0.0, 0.0],
                              word_offsets, MID_UNIT_END, limit=10)["M"]
        return ranked[0]["start_line"], ranked[0]["end_line"], span_hit(ranked[0], MID_QUERY), unit_hit(ranked[0], MID_QUERY)

    def test_baseline_returns_the_answer_unit_whose_read_lines_stop_before_the_span(self):
        # Break: the baseline chunk scored on its whole lines (span-hit True although the model
        # read lines 1-3 only), or read_end_line never attached. Hand: U cosine 0.6 > G 0.0 ->
        # top 1 = U lines 1-6; read through line 3, span 5 -> span miss, unit hit.
        self.assertEqual(self.top("baseline", [mid(1, 6, U_TEXT), G_CHUNK] + OTHERS), (1, 6, False, True))

    def test_line_windows_with_name_return_the_window_that_holds_the_span(self):
        # Break: the arm ranking ascending (an OTHERS chunk first), or the window's read line
        # left at the line before its start (a window never span-hits).
        # Hand: W2 cosine 0.9939 > W1 0.1104 -> top 1 = W2 lines 4-6, read 3 header + 3 (line 4)
        # + 2 (token, =) = 8 tokens -> through line 5 -> span hit, unit hit.
        self.assertEqual(self.top("line-windows+name", LW_CHUNKS), (4, 6, True, True))

    def test_text_splitter_snapped_returns_its_window_that_holds_the_span(self):
        # Break: snapped windows that share a start line merged by an ID without end line or
        # text (T2 5-6 and T2b 5-5 would collide and the last one, a miss, would win).
        # Hand: T1 1-4 vector [0, 0, 1] (0.0), T2 5-6 [1, 0, 0] (1.0), T2b 5-5 same start, text
        # "    token = raw.split(':')" [0, 0, 1] -> T2 5-6 first, then T1 1-4 (the 0.0 ties keep
        # upload order). Under the app ID T2b replaces T2 and T1 comes first.
        t2b = mid(5, 5, U_LINES[4])
        vectors = dict(MID_VECTORS, **{U_LINES[4]: [0.0, 0.0, 1.0]})
        from retrieval import arm_rankings
        ranked = arm_rankings("text-splitter-snapped", [mid(1, 4, "\n".join(U_LINES[:4])), mid(5, 6, "\n".join(U_LINES[4:])),
                                                        t2b, G_CHUNK] + OTHERS, [MID_QUERY], fake_embed(vectors),
                              lambda text: [1.0, 0.0, 0.0], word_offsets, MID_UNIT_END, limit=10)["M"]
        self.assertEqual([(c["start_line"], c["end_line"]) for c in ranked[:2]], [(5, 6), (1, 4)])

    def test_bm25_returns_the_window_that_shares_the_most_rare_words_without_any_vector(self):
        # Break: the keyword arm embedding (it must embed nothing), searching another chunk
        # set, or ranking by vectors. Hand count over 6 chunks: question words raw, header, split.
        # header, raw in W1 and W2 (n 2, idf ln(4.5/2.5) = 0.588); split only in W2 (idf 1.299).
        # W2 = (0.588 + 0.588 + 1.299) x f(13) beats W1 = (0.588 + 0.588) x f(9); f ratio < 1.3.
        # -> top 1 = W2 lines 4-6, span hit, unit hit; no text embedded.
        from retrieval import arm_rankings
        embed = fake_embed(MID_VECTORS)
        ranked = arm_rankings("bm25", LW_CHUNKS, [MID_QUERY], embed, lambda text: [1.0, 0.0, 0.0], word_offsets,
                              MID_UNIT_END, limit=10)["M"]
        self.assertEqual([(c["start_line"], c["end_line"]) for c in ranked], [(4, 6), (1, 3)])
        self.assertEqual(embed.calls, [])

    def test_hybrid_puts_the_window_first_in_both_legs_on_top(self):
        # Break: hybrid returning one leg only (the keyword leg has no G and no OTHERS, so a
        # keyword-only hybrid stops at 2 pieces), legs fused by IDs of another index, or the
        # fused list cut below k. Hand: vector W2, W1, G, others (G 0.0 before the 0.0 others by
        # upload order); keyword W2, W1. RRF: W2 2/61, W1 2/62, G 1/63, others 1/64..1/66 -> 6 pieces.
        from retrieval import arm_rankings
        ranked = arm_rankings("hybrid", LW_CHUNKS, [MID_QUERY], fake_embed(MID_VECTORS), lambda text: [1.0, 0.0, 0.0],
                              word_offsets, MID_UNIT_END, limit=10)["M"]
        self.assertEqual([(c["start_line"], c["end_line"]) for c in ranked], [(4, 6), (1, 3), (10, 11), (20, 20),
                                                                              (21, 21), (22, 22)])
        # Break: hybrid returning the vector leg only. Query vector [0, 1, 0]: vector leg G (1.0),
        # W1 (0.9939), W2 (0.1104), others; keyword leg W2, W1. RRF: W2 1/63 + 1/61 = 0.0322664 >
        # W1 2/62 = 0.0322581 > G 1/61 -> W2, W1, G; the vector leg alone puts G first.
        ranked = arm_rankings("hybrid", LW_CHUNKS, [MID_QUERY], fake_embed(MID_VECTORS), lambda text: [0.0, 1.0, 0.0],
                              word_offsets, MID_UNIT_END, limit=10)["M"]
        self.assertEqual([(c["start_line"], c["end_line"]) for c in ranked[:3]], [(4, 6), (1, 3), (10, 11)])

    def test_small_to_big_returns_the_whole_answer_unit_once_matched_by_its_best_window(self):
        # Break: both windows of parse_header returned (no dedupe), the unit's own lines not
        # restored (4-6), or the matched window taken as W1 (span-hit would be lost).
        # Hand: hybrid W2, W1, G, others -> parse_header 1-6 (matched W2 4-6), render 10-11, 3 others.
        from retrieval import arm_rankings, span_hit, unit_hit
        ranked = arm_rankings("small-to-big", LW_CHUNKS, [MID_QUERY], fake_embed(MID_VECTORS),
                              lambda text: [1.0, 0.0, 0.0], word_offsets, MID_UNIT_END, limit=10)["M"]
        self.assertEqual([(c["start_line"], c["end_line"]) for c in ranked], [(1, 6), (10, 11), (20, 20), (21, 21),
                                                                              (22, 22)])
        self.assertEqual((ranked[0]["matched"]["start_line"], span_hit(ranked[0], MID_QUERY),
                          unit_hit(ranked[0], MID_QUERY)), (4, True, True))


class TestEqualBudget(unittest.TestCase):
    """Edge (round 5): small-to-big cut to the hybrid arm's token budget."""

    def test_the_budget_keeps_whole_entries_then_cuts_the_next_and_drops_the_rest(self):
        # Break: the cut applied per entry instead of over the top 5 (e3 would survive), the
        # matched window not clipped to the kept lines (span 11 would still hit), or a cut entry
        # keeping its full line range. Hand count, 1 word = 1 token, budget 8:
        #   e1 lines 1-3 "a b / c d / e f" = 6 -> kept whole; e2 lines 10-11 "g h / i j": 2 left ->
        #   g h -> kept to line 10, matched window 11-11 clipped to read 10; e3 dropped.
        from retrieval import budget_cut, span_hit
        e1 = dict(window(1, 3, name="u1", unit_start=1), text="a b\nc d\ne f", matched=window(1, 3, name="u1", unit_start=1))
        e2 = dict(window(10, 11, name="u2", unit_start=10), text="g h\ni j", matched=window(11, 11, name="u2", unit_start=10))
        e3 = dict(window(20, 20, name="u3", unit_start=20), text="k", matched=window(20, 20, name="u3", unit_start=20))
        got = budget_cut([e1, e2, e3], 8, word_offsets)
        self.assertEqual([(e["start_line"], e["end_line"], e["matched"]["read_end_line"], e["kept_tokens"]) for e in got],
                         [(1, 3, 3, 6), (10, 10, 10, 2)])
        self.assertFalse(span_hit(got[1], dict(QUERY, start_line=11, end_line=11)))


def gold_at(rank, gold=None):
    """A ranked list of 60 pieces with the answer piece only at `rank` (None: no answer piece)."""
    hit = dict(chunk(9, 12), read_end_line=12) if gold is None else gold
    return [hit if i == rank else dict(MISS, read_end_line=12) for i in range(1, 61)]


class TestRecallDepth(unittest.TestCase):
    """Middle + edge (round 6, step 6-base): the top 50 is saved and recall@10/20/50 read it."""

    def test_gold_at_ranks_3_15_20_30_51_gives_hit5_1_recall_1_3_4_and_mrr_0_06667(self):
        # Break: recall read from the top 10 only (recall@20 and @50 would stay 1), recall counting
        # rank 51 (recall@50 would be 5), recall@k cut at k - 1 (rank 20 lost from @20), or MRR
        # crediting ranks past 10 (1/15 + ... would join). Hand count over 5 queries:
        #   hit@5: rank 3 only -> 1. recall@10: rank 3 -> 1. recall@20: 3, 15, 20 -> 3.
        #   recall@50: 3, 15, 20, 30 -> 4. MRR@10 = (1/3) / 5 = 0.06667.
        from retrieval import recall_at, span_hit
        queries = [q(f"q{r}") for r in (3, 15, 20, 30, 51)]
        ranked = {x["id"]: gold_at(int(x["id"][1:])) for x in queries}
        cell = score_queries(queries, ranked, hit=span_hit)["python"]["past"]
        self.assertEqual((cell["hit5"], cell["mrr"]), (1, 0.06667))
        self.assertEqual(recall_at(queries, ranked, hit=span_hit)["python"]["past"], {"10": 1, "20": 3, "50": 4})

    def test_gold_at_rank_50_counts_for_recall_at_50_and_rank_51_does_not(self):
        # Break: the depth cut off by one (top 49: rank 50 lost; top 51: rank 51 counted), or
        # recall read past the saved depth. Hand count: one query each, recall@50 = 1 and 0;
        # both are past 20, so recall@10 and @20 are 0.
        from retrieval import recall_at, span_hit
        got = [recall_at([q("a")], {"a": gold_at(r)}, hit=span_hit)["python"]["all"] for r in (50, 51)]
        self.assertEqual(got, [{"10": 0, "20": 0, "50": 1}, {"10": 0, "20": 0, "50": 0}])

    def test_the_top_50_starts_with_round_5s_saved_top_10_and_a_changed_top_10_is_flagged(self):
        # Break: the depth applied to the legs before fusion (legs cut at 10 would drop c12 from
        # the vector leg: c12 and c1 then tie at 1/61 and c1 comes first), the depth taken as 10,
        # or the top-10 check reading only the first piece. Hand fixture: 12 pieces c1..c12
        # (lines 10i..10i+5), vector [1, 0.1 i] (cosine falls with i), query vector [1, 0].
        # "alpha" is only in c12, "beta" only in c5, "zzz" in none (keyword leg empty).
        #   q1 alpha: c12 1/72 + 1/61 = 0.0303 > c1 1/61 > c2 1/62 ... -> c12, c1..c11 (12 pieces).
        #   q2 beta: c5 1/65 + 1/61 = 0.0318 first -> c5, c1, c2, c3, c4, c6..c12.
        #   q3 zzz: vector leg only -> c1..c12.
        from retrieval import arm_rankings, top10_diff
        pieces = [mid(10 * i, 10 * i + 5, f"piece{i}" + {12: " alpha", 5: " beta"}.get(i, ""), name=f"u{i}",
                      unit_start=10 * i) for i in range(1, 13)]
        vectors = {c["text"]: [1.0, 0.1 * i] for i, c in enumerate(pieces, start=1)}
        unit_end = {("r1", "src/a.py", f"u{i}", 10 * i): 10 * i + 5 for i in range(1, 13)}
        queries = [dict(MID_QUERY, id=f"q{n}", question=w) for n, w in ((1, "alpha"), (2, "beta"), (3, "zzz"))]
        ranked = arm_rankings("hybrid", pieces, queries, fake_embed(vectors), lambda text: [1.0, 0.0], word_offsets,
                              unit_end, limit=10, k=50)
        order = {qid: [c["start_line"] // 10 for c in es] for qid, es in ranked.items()}
        self.assertEqual(order, {"q1": [12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
                                 "q2": [5, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12],
                                 "q3": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]})
        saved_r5 = {"q1": [pieces[i - 1] for i in (12, 1, 2, 3, 4, 5, 6, 7, 8, 9)],
                    "q2": [pieces[i - 1] for i in (5, 1, 2, 3, 4, 6, 7, 8, 9, 10)],
                    "q3": [pieces[i - 1] for i in range(1, 11)]}
        self.assertEqual(top10_diff(ranked, saved_r5), [])
        swapped = dict(saved_r5, q2=saved_r5["q2"][:9] + [pieces[11]])  # rank 10 of q2: c12, not c10
        self.assertEqual(top10_diff(ranked, swapped), ["q2"])


class TestRerankHeader(unittest.TestCase):
    """Step 6r1 (miss repair): every reranker input carries its file path and unit name."""

    def test_a_window_without_a_header_gets_file_and_name_and_a_headed_one_is_left_alone(self):
        # Break: the header added twice to a window that has one, the app name lost, the header
        # put after the text, or no newline between them. Hand values: window 1 of `Page` in
        # app/blog/page.tsx has no header -> "app/blog/page.tsx :: Page\nconst x = 1"; window 2
        # already starts "app/blog/page.tsx :: Page\n" and stays as it is.
        from retrieval import rerank_text
        plain = {"repo": "r1", "file": "app/blog/page.tsx", "name": "Page", "text": "const x = 1"}
        headed = dict(plain, text="app/blog/page.tsx :: Page\nconst y = 2")
        self.assertEqual([rerank_text(plain), rerank_text(headed)],
                         ["app/blog/page.tsx :: Page\nconst x = 1", "app/blog/page.tsx :: Page\nconst y = 2"])

    def test_a_question_naming_only_the_file_lifts_the_headerless_window_to_rank_1(self):
        # Break: the reranker still fed the bare BM25 text in 6r1. Hand fixture: a fake reranker
        # scores each text by how many of the words "flip" and "tests" it holds. c1 (src/a.ts,
        # "x = 1") and c2 (tests/flip.test.tsx, "y = 2") hold neither as bare text, so the tie
        # keeps c1 first. With headers, c2's text starts "tests/flip.test.tsx :: anonymous", which
        # holds both words: c2 scores 2, c1 ("src/a.ts :: a") scores 0 -> c2 first.
        from rerank import rerank_saved
        from retrieval import rerank_text
        chunks = {"c1": {"repo": "r1", "file": "src/a.ts", "name": "a", "text": "x = 1"},
                  "c2": {"repo": "r1", "file": "tests/flip.test.tsx", "name": "anonymous", "text": "y = 2"}}
        saved = {"q1": [{"id": "c1"}, {"id": "c2"}]}
        score = lambda q, ts: [float(sum(w in t for w in ("flip", "tests"))) for t in ts]  # noqa: E731
        query = [{"id": "q1", "question": "how do the flip tests start"}]
        bare = rerank_saved(query, saved, {i: c["text"] for i, c in chunks.items()}, score)
        headed = rerank_saved(query, saved, {i: rerank_text(c) for i, c in chunks.items()}, score)
        self.assertEqual(([e["id"] for e in bare["q1"]], [e["id"] for e in headed["q1"]]), (["c1", "c2"], ["c2", "c1"]))


if __name__ == "__main__":
    unittest.main()
