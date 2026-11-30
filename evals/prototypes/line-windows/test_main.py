"""Tests for the line-window baseline against the 9 P4 rows (P4-impl.md:35-43).

Fake tokenizer: 1 word = 1 token, plus the model's 2 special tokens (ruling 3).
Case limit 18 = 4 lines x 4 words + 2. Expected windows are hand-derived
literals copied from the rows, never computed by the code.
"""
import unittest

from main import make_splitter
from scorer import case_source, count_words as words  # 1 word = 1 token, + 2 special

LIMIT = 18


def windows(case_id, overlap=0):
    source, (unit_start, unit_end) = case_source(case_id)
    chunks = make_splitter(words, overlap)(source, unit_start, unit_end, LIMIT)
    return source, chunks


class TestLineWindows(unittest.TestCase):
    def assertTextIsFileLines(self, source, chunks):
        lines = source.split("\n")
        for start, end, text in chunks:
            self.assertEqual(text, "\n".join(lines[start - 1:end]), f"window {start}-{end}")
            self.assertNotIn("[truncated]", text)

    def test_p4_m2_long_function_becomes_windows_covering_every_line(self):
        # Middle. Break: lines dropped between windows, or text sliced from
        # the wrong lines. Row: windows 1-4 and 5-8, text equals file lines.
        source, chunks = windows("P4-M2")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 4), (5, 8)])
        self.assertTextIsFileLines(source, chunks)

    def test_p4_e1_exactly_at_the_limit_stays_one_chunk(self):
        # Edge. Break: `<` where `<=` belongs, or 3 special tokens counted.
        # Row: 4 lines x 4 words + 2 = 18 = limit -> one chunk 1-4.
        source, chunks = windows("P4-E1")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 4)])
        self.assertTextIsFileLines(source, chunks)

    def test_p4_e2_file_with_no_functions_is_windowed_whole(self):
        # Edge. Break: fallback path left unwindowed (gap I18): one 12-line
        # chunk of 50 tokens. Row: windows 1-4, 5-8, 9-12.
        source, chunks = windows("P4-E2")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 4), (5, 8), (9, 12)])
        self.assertTextIsFileLines(source, chunks)

    def test_p4_e3_module_lines_between_functions_are_windowed_without_gap(self):
        # Edge. Break: unit bounds ignored (windows start at line 1 or run
        # past line 44 into the next function). Row: 10 windows 5-8 ... 41-44.
        source, chunks = windows("P4-E3")
        self.assertEqual([(s, e) for s, e, _ in chunks],
                         [(5, 8), (9, 12), (13, 16), (17, 20), (21, 24),
                          (25, 28), (29, 32), (33, 36), (37, 40), (41, 44)])
        self.assertTextIsFileLines(source, chunks)

    def test_p4_e4_overlap_of_two_lines(self):
        # Edge. Break: overlap off by one (1 or 3 lines repeated), or a last
        # window that only repeats lines already covered. Row: 1-4, 3-6, 5-8.
        source, chunks = windows("P4-E4", overlap=2)
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 4), (3, 6), (5, 8)])
        self.assertTextIsFileLines(source, chunks)

    def test_p4_e6_text_over_3000_characters_under_the_token_limit_stays_whole(self):
        # Edge. Break: the 3000-character cap kept beside the token rule
        # (chunker.py:260-264). Row: 12 long words, 3,500 characters, 14 tokens.
        source, chunks = windows("P4-E6")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 3)])
        self.assertEqual(len(chunks[0][2]), 3500)
        self.assertTextIsFileLines(source, chunks)

    def test_p4_e7_the_two_special_tokens_count_against_the_limit(self):
        # Edge (ruling 3). Break: windows sized without the 2 special tokens
        # (one chunk 1-5), or the 50-character minimum applied to windows so
        # line 5 ("w w") is lost. Row: windows 1-4 and 5-5.
        source, chunks = windows("P4-E7")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 4), (5, 5)])
        self.assertEqual(chunks[1][2], "w w")
        self.assertTextIsFileLines(source, chunks)

    def test_p4_b1_one_line_alone_over_the_limit_becomes_its_own_window(self):
        # Bad. Break: endless loop when line 3 (30 words + 2 = 32 > 18) cannot
        # fit, or the long line silently dropped. Row: windows 1-2, 3-3, 4-5.
        source, chunks = windows("P4-B1")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 2), (3, 3), (4, 5)])
        self.assertEqual(len(chunks[1][2].split()), 30)
        self.assertTextIsFileLines(source, chunks)

    def test_p4_b2_form_feed_is_not_a_line_break(self):
        # Bad. Break: splitting on every line-break kind (`splitlines()`, as in
        # chunker.py:389) counts 13 lines. Row: windows 1-4, 5-8, 9-12.
        source, chunks = windows("P4-B2")
        self.assertEqual([(s, e) for s, e, _ in chunks], [(1, 4), (5, 8), (9, 12)])
        self.assertIn("\f", chunks[0][2])
        self.assertTextIsFileLines(source, chunks)


# ---------------------------------------------------------------------------
# Round 3: the 36 real-code twins, real tokenizer, each twin at its own limit.
# ---------------------------------------------------------------------------
from scorer import LANGUAGES, R3_TOKENIZER, load_tokenizer, run_twins  # noqa: E402


class TestLineWindowsOnRealCode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.count = staticmethod(load_tokenizer(R3_TOKENIZER))

    def test_all_9_twins_pass_in_each_of_the_4_languages(self):
        # Middle (P4-M2 twins), edge (E1-E7 twins), bad (B1, B2 twins).
        # Break: special tokens left out (E7 twins become one window), overlap
        # off by one (E4 twins), `<` for `<=` (E1 twins split), the long line
        # dropped (B1), or splitlines() (B2 makes 13 lines). Expected windows
        # are the hand-derived literals in cases.json "twins".
        for lang in LANGUAGES:
            rows = run_twins(make_splitter, lang, self.count)
            self.assertEqual([(r["id"], r["passed"], r["reason"]) for r in rows if not r["passed"]], [], lang)
            self.assertEqual(len(rows), 9, lang)

    def test_windows_do_not_depend_on_the_language(self):
        # Edge. Break: the splitter branches on the language it is given.
        # The same TSX twin source (P4-M2-tsx) under every language name gives
        # the same literal windows 1-4 and 5-8 at its limit 57.
        from scorer import load_cases
        twin = next(t for t in load_cases()["twins"] if t["id"] == "P4-M2-tsx")
        source = "\n".join(twin["lines"])
        for lang in LANGUAGES:
            got = make_splitter(self.count, 0, lang)(source, 1, 8, 57)
            self.assertEqual([(s, e) for s, e, _ in got], [(1, 4), (5, 8)], lang)


# ---------------------------------------------------------------------------
# Round 4: the chunk files the retrieval check embeds (main.py --r4-chunks).
# ---------------------------------------------------------------------------
import json  # noqa: E402
import os  # noqa: E402
import tempfile  # noqa: E402

from main import LineWindowStrategy, r4_chunks  # noqa: E402


class TestRound4Chunks(unittest.TestCase):
    def test_both_line_window_arms_share_windows_and_only_the_name_arm_has_headers(self):
        # Edge. Break: the name arm re-splits (header counted into the windows, so lines move),
        # a header on the first window, the arms built from different unit lists, or units
        # at the limit windowed. Literal: requests has 29 units over 512 tokens
        # (reports/P4-r3b-languages.md:31); each name header is "<file> :: <unit>".
        with tempfile.TemporaryDirectory() as out:
            r4_chunks(out_dir=out, repos=("requests",))
            with open(os.path.join(out, "r4-chunks-line-windows.json")) as fh:
                plain = json.load(fh)
            with open(os.path.join(out, "r4-chunks-line-windows+name.json")) as fh:
                named = json.load(fh)
        self.assertEqual((plain["arm"], named["arm"]), ("line-windows", "line-windows+name"))
        self.assertEqual(plain["units_sha256"], named["units_sha256"])
        lines = lambda doc: [(c["file"], c["name"], c["start_line"], c["end_line"]) for c in doc["chunks"]]  # noqa: E731
        self.assertEqual(lines(plain), lines(named))
        cut = {(c["file"], c["name"]) for c in plain["chunks"] if c["text"] is not None}
        self.assertEqual(len(cut), 29)
        headers = 0
        for p, n in zip(plain["chunks"], named["chunks"]):
            first = p["text"] is None or p["start_line"] == p["unit_start"]
            want = p["text"] if first else f"{p['file']} :: {p['name']}\n{p['text']}"
            self.assertEqual(n["text"], want, (p["file"], p["name"], p["start_line"]))
            headers += not first
        self.assertGreater(headers, 29)  # every cut unit has 2+ windows

    def test_asking_for_one_repo_that_is_not_first_writes_only_that_repo(self):
        # Edge. Break: the repo filter dropped or replaced by "the first repo" (requests).
        # Literal: flask has 33 units over 512 tokens (reports/P4-r3b-languages.md).
        with tempfile.TemporaryDirectory() as out:
            r4_chunks(out_dir=out, repos=("flask",))
            with open(os.path.join(out, "r4-chunks-line-windows.json")) as fh:
                doc = json.load(fh)
        self.assertEqual({c["repo"] for c in doc["chunks"]}, {"flask"})
        self.assertEqual(len({(c["file"], c["unit_start"]) for c in doc["chunks"] if c["text"] is not None}), 33)

    def test_a_past_512_answer_lands_whole_in_windows_that_fit_the_model_per_language(self):
        # Middle, one past-512 query per language (shared/queries.json, the first "past" one).
        # Break: windows stop at the truncation line (the answer is never stored), a window over
        # 512 tokens (the embedder would cut the answer off again), or window text that is not
        # the file's lines. Answer spans are literals from queries.json; tokens are counted
        # with the pinned tokenizer, independent of the splitter.
        import retrieval
        count = load_tokenizer(R3_TOKENIZER)
        cases = [("python", "requests", "docs/_themes/flask_theme_support.py", 7, 65, 65),
                 ("javascript", "chartjs", "src/scales/scale.time.js", 199, 273, 277),
                 ("typescript", "chartjs", "src/helpers/helpers.config.ts", 27, 98, 106),
                 ("tsx", "excalidraw", "packages/excalidraw/tests/pixelSnap.test.tsx", 196, 248, 254)]
        units = dict(retrieval.load_repo_units(retrieval.DATA))
        for lang, repo, file, unit_start, a, b in cases:
            with self.subTest(lang):
                u = next(x for x in units[repo]["units"] if x["file"] == file and x["start_line"] == unit_start)
                lines = retrieval.read_source(retrieval.DATA, repo, file).split("\n")
                doc = retrieval.build_arm("lw", [(repo, {"units": [u]})],
                                          lambda r, f: "\n".join(lines), LineWindowStrategy.factory, count)
                hits = [c for c in doc["chunks"] if c["start_line"] <= b and c["end_line"] >= a]
                self.assertTrue(hits)
                covered = {n for c in hits for n in range(c["start_line"], c["end_line"] + 1)}
                self.assertTrue(set(range(a, b + 1)) <= covered)
                for c in hits:
                    self.assertLessEqual(count(c["text"]), 512)
                    self.assertEqual(c["text"], "\n".join(lines[c["start_line"] - 1:c["end_line"]]))


if __name__ == "__main__":
    unittest.main()
