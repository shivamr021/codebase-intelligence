"""Tests for the Chonkie CodeChunker wrapper (style: prototypes-ai hitl/test_main.py).

The tests check OUR wrapper: byte-offset mapping, the size hook, snapping and
the run. They never assert how good the library is; a library that breaks a
rule is a finding for output-1.md. Fake tokenizer: count_words (1 word = 1
token, + 2 special tokens). Every expected value is a hand-worked literal.
"""
import os
import tempfile
import unittest

from chonkie.types import Chunk

from main import make_splitter, run_repos, to_file_offsets
from scorer import Scorer, count_words, offsets_to_chunks

LIMIT = 18


class TestMiddle(unittest.TestCase):
    def test_offsets_inside_the_unit_map_to_full_file_lines(self):
        # Middle. Break: the unit's start offset not added, so the chunk maps
        # to lines 1-3 of the file (the header) and not to the function.
        # Hand count: "def f():" 2 + "a = 1" 3 + "return a" 2 = 7 words + 2 = 9 <= 18,
        # so the library gives one chunk; the function is lines 4-6.
        source = "import os\n\nX = 1\ndef f():\n    a = 1\n    return a\nY = 2"
        chunks = make_splitter(count_words, 0)(source, 4, 6, LIMIT)
        self.assertEqual(chunks, [(4, 6, "def f():\n    a = 1\n    return a")])

    def test_the_repo_run_gives_one_row_per_repo_and_mode_with_every_rule_column(self):
        # Middle. Break: one mode or one repo left out of the run, a rule column
        # missing from a row.
        # Repo "one": 1 file, 1 function (3 lines, 13 words + 2 = 15 tokens <= 512).
        # Repo "two": 1 file, 2 functions. Each function fits, so 1 chunk each.
        fn = "def add(first, second):\n    total = first + second\n    return total\n"
        with tempfile.TemporaryDirectory() as root:
            for name, text in (("one", fn), ("two", fn + "\n\n" + fn.replace("add", "plus"))):
                os.makedirs(os.path.join(root, name))
                with open(os.path.join(root, name, "mod.py"), "w") as fh:
                    fh.write(text)
            run = run_repos(count_words, {n: os.path.join(root, n) for n in ("one", "two")}, 512)
        cols = ("files", "units", "chunks", "over_limit", "unsplittable_lines", "wrong_lines", "lines_lost")
        got = {mode: {repo: tuple(f[c] for c in cols) for repo, f in rows.items()} for mode, rows in run.items()}
        self.assertEqual(got, {"raw": {"one": (1, 1, 1, 0, 0, 0, 0), "two": (1, 2, 2, 0, 0, 0, 0)},
                               "snapped": {"one": (1, 1, 1, 0, 0, 0, 0), "two": (1, 2, 2, 0, 0, 0, 0)}})


# Line 1 "x = 1" (6 chars with its break), unit = lines 2-4. Line 3 holds two
# 2-byte characters, so after it the unit's byte offsets run 2 ahead of its
# character offsets. Unit bytes: "def f():\n" 0-9, "    s = 'éé'\n" 9-24,
# "    return s" 24-36.
NON_ASCII = "x = 1\ndef f():\n    s = 'éé'\n    return s\nY = 2"


class TestEdge(unittest.TestCase):
    def test_byte_offsets_after_a_non_ascii_line_give_the_right_line(self):
        # Edge. Break: byte offsets used as character offsets, so the span
        # lands 2 characters late ("turn s\nY") and runs into line 5.
        # Hand count: unit base 6; bytes 24-36 = characters 22-34; + 6 = 28-40.
        offsets = to_file_offsets(NON_ASCII, 2, 4, [(24, 36)])
        self.assertEqual(offsets, [(28, 40)])
        self.assertEqual(offsets_to_chunks(NON_ASCII, offsets), [(4, 4, "    return s")])

    def test_the_chunker_sizes_with_the_scorers_own_counter(self):
        # Edge. Break: the chunker built with a default tokenizer ("character"
        # or a downloaded "gpt2"), so the cases are sized by a different counter
        # than the one that scores them. Spy = count_words that records its input.
        seen = []

        def spy(text):
            seen.append(text)
            return count_words(text)

        source = "import os\n\nX = 1\ndef f():\n    a = 1\n    return a\nY = 2"
        make_splitter(spy, 0)(source, 4, 6, LIMIT)
        self.assertIn("def f():\n    a = 1\n    return a", seen)

    def test_a_chunk_over_the_limit_counts_as_a_rule_1_failure(self):
        # Edge. Break: the wrapper drops, re-cuts or clamps chunks the size
        # estimate let through, so rule 1 reads 0. Unit: "def g():" + 6 dense
        # lines of 13 words ("a = b + c + d + e + f + g") + 6 lines of one long
        # word. Chonkie sizes by bytes per token over the whole unit, so the
        # dense part gets chunks of 43 (2 + 3x13 + 2) and 41 (3x13 + 2) tokens > 18.
        dense = "    a = b + c + d + e + f + g"
        long_line = "    " + "x" * 73 + " = 1"
        source = "\n".join(["def g():"] + [dense] * 6 + [long_line] * 6)
        fact = Scorer(count_words, LIMIT).score_unit(make_splitter(count_words, 0), source, 1, 13)
        self.assertEqual(fact["tokens"][:2], [43, 41])
        self.assertEqual(fact["over_limit"], 2)

    def test_snapped_mode_moves_a_start_inside_a_line_back_to_its_line_start(self):
        # Edge. Break: snap not applied, applied only to the end, or the end
        # moved to the next line's end. Fake library at the outside boundary:
        # one span, bytes 3-8 = "cd\nef", which starts inside line 1 ("ab cd")
        # and ends inside line 2 ("ef gh"). Snapped: characters 0-11 = lines 1-2.
        source = "ab cd\nef gh\nij"

        class MidLineChunker:
            def __init__(self, tokenizer, chunk_size, language):
                pass

            def chunk(self, text):
                return [Chunk(text=text[3:8], start_index=3, end_index=8, token_count=4)]

        raw = make_splitter(count_words, 0, build=MidLineChunker)(source, 1, 3, LIMIT)
        snapped = make_splitter(count_words, 0, snap=True, build=MidLineChunker)(source, 1, 3, LIMIT)
        self.assertEqual(raw, [(1, 2, "cd\nef")])
        self.assertEqual(snapped, [(1, 2, "ab cd\nef gh")])


class TestBad(unittest.TestCase):
    def test_byte_offset_inside_a_multi_byte_character_stops_with_a_clear_error(self):
        # Bad. Break: a split character decoded with errors="ignore" or
        # "replace", which gives a plausible but wrong offset and line.
        # Hand count: "def f():\n" 9 bytes + "    s = '" 9 bytes = byte 18 starts
        # the first "é"; byte 19 is its second byte.
        with self.assertRaisesRegex(ValueError, "byte offset 19 falls inside a multi-byte character"):
            to_file_offsets(NON_ASCII, 2, 4, [(19, 36)])


    def test_a_gap_between_two_chunks_shows_as_lost_lines(self):
        # Bad. Break: the wrapper fills a gap (stretches a chunk to its
        # neighbour, or rebuilds text from line numbers), so line 2 looks covered.
        # Fake library at the outside boundary: real Chunk objects, bytes 0-5
        # ("aaaa\n") and 10-14 ("cccc"); bytes 5-10 ("bbbb\n") are in no chunk.
        source = "aaaa\nbbbb\ncccc"

        class GapChunker:
            def __init__(self, tokenizer, chunk_size, language):
                pass

            def chunk(self, text):
                return [Chunk(text=text[0:5], start_index=0, end_index=5, token_count=3),
                        Chunk(text=text[10:14], start_index=10, end_index=14, token_count=3)]

        splitter = make_splitter(count_words, 0, build=GapChunker)
        fact = Scorer(count_words, LIMIT).score_unit(splitter, source, 1, 3)
        self.assertEqual([(s, e) for s, e, _ in fact["chunks"]], [(1, 1), (3, 3)])
        self.assertEqual(fact["lost"], 1)


    def test_a_whitespace_only_unit_gives_no_chunk_and_its_lines_count_as_lost(self):
        # Bad. Break: the wrapper crashes on an empty chunk list (max() of
        # nothing, index [0]), or invents a chunk so the blank lines look covered.
        # Unit = lines 2-3, both blank-ish ("    ", "  "): 2 lines lost, 0 chunks.
        source = "def f():\n    \n  \nY = 2"
        fact = Scorer(count_words, LIMIT).score_unit(make_splitter(count_words, 0), source, 2, 3)
        self.assertEqual(fact["chunks"], [])
        self.assertEqual(fact["lost"], 2)


# ---------------------------------------------------------------------------
# Round 3: the wrapper takes the unit's language and passes Chonkie its name.
# ---------------------------------------------------------------------------
PANEL_TSX = """export function Panel({ open, label }: PanelProps) {
  if (!open) {
    return <span className="closed">closed: {label}</span>;
  }
  return <section><button onClick={() => alert(label)}>Say {label}</button></section>;
}

export class Box extends React.Component<BoxProps> {
  render() {
    return <div className="box">{this.props.children} inside a box</div>;
  }
}
"""
SNIPPETS = {"python": "def f(a):\n    return [x for x in a if x]\n",
            "javascript": "export function f(a) {\n  return a.map((x) => x * 2);\n}\n",
            "typescript": "export function f(a: number[]): number[] {\n  return a.map((x) => x * 2);\n}\n",
            "tsx": PANEL_TSX}


def has_error(name, text):
    from tree_sitter_language_pack import get_parser
    return get_parser(name).parse(text.encode()).root_node.has_error


class TestRound3Language(unittest.TestCase):
    def test_each_language_maps_to_a_grammar_name_that_parses_its_code(self):
        # Edge (parse path). Break: .tsx mapped to "typescript" (the app's bug,
        # walker.py:42), every language mapped to "python", or an unknown name
        # passed through. Literals: no ERROR node for each language's snippet;
        # "typescript" has one on PANEL_TSX.
        from main import language_name
        for lang, text in SNIPPETS.items():
            self.assertFalse(has_error(language_name(lang), text), lang)
        self.assertTrue(has_error(language_name("typescript"), PANEL_TSX))
        with self.assertRaises(KeyError):
            language_name("ruby")

    def test_make_splitter_builds_chonkie_with_the_units_language(self):
        # Edge. Break: make_splitter ignores its language and builds Chonkie with
        # "python" (round 2, main.py:75). Spy at the library boundary; the real
        # CodeChunker still runs. Literal: built once, with language "tsx".
        from chonkie import CodeChunker
        seen = []

        def spy(**kwargs):
            seen.append(kwargs["language"])
            return CodeChunker(**kwargs)
        chunks = make_splitter(count_words, 0, build=spy, language="tsx")(PANEL_TSX, 1, 12, LIMIT)
        self.assertEqual(seen, ["tsx"])
        self.assertGreater(len(chunks), 1)

    def test_every_library_strategy_passes_the_language_on(self):
        # Edge (added after the Mutation Check: C4 survived). Break: a
        # strategy factory drops its language, so that mode runs as Python.
        # Spy on make_splitter (the real one still runs). Literal: "tsx" for each mode.
        import main
        seen, real = [], main.make_splitter

        def spy(*args, **kwargs):
            seen.append(kwargs.get("language"))
            return real(*args, **kwargs)
        main.make_splitter = spy
        try:
            for strategy in main.STRATEGIES[1:]:
                strategy.factory(count_words, 0, "tsx")
        finally:
            main.make_splitter = real
        self.assertEqual(seen, ["tsx", "tsx"])


if __name__ == "__main__":
    unittest.main()
