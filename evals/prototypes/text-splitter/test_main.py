"""Tests for our text-splitter wrapper (make_splitter, offset mapping, snapping, run).

They test OUR code, never the library's quality. Fake tokenizer: 1 word = 1
token, plus the model's 2 special tokens. Expected values are hand-derived
literals: the library's cut inside the unit text, mapped to full-file lines by
hand. Library cuts were seen once in a probe and are written here as literals.
"""
import os
import tempfile
import unittest

from main import make_splitter, repo_counter, run_all
from scorer import Scorer, count_words as words  # 1 word = 1 token, + 2 special

# 9-line file; the unit under test is the function at lines 4-7.
FILE = "\n".join([
    "import os",            # 1
    "",                     # 2
    "x = 1",                # 3
    "def f(a):",            # 4
    "    b = a + 1",        # 5
    "    c = b + 2",        # 6
    "    return c",         # 7
    "",                     # 8
    "y = 2",                # 9
])


class TestMiddle(unittest.TestCase):
    def test_offsets_inside_the_unit_map_to_full_file_lines(self):
        # Middle. Break: the unit's start offset not added (chunks 1-2, 2-3,
        # 3-4), or added off by one (text shifted by one character).
        # Unit 4-7 has 14 words; limit 10 makes the library cut 3 pieces.
        chunks = make_splitter(words, 0)(FILE, 4, 7, 10)
        self.assertEqual(chunks, [
            (4, 5, "def f(a):\n    "),
            (5, 6, "b = a + 1\n    "),
            (6, 7, "c = b + 2\n    return c"),
        ])

    def test_repo_run_gives_one_row_per_repo_for_baseline_raw_and_snapped(self):
        # Middle. Break: raw and snapped swapped, snap never applied, the
        # baseline not loaded from line-windows/main.py, or a repo row
        # missing. One-file repo = FILE, function 4-7, limit 10, by hand:
        #  baseline 4-5, 6-7: all 0.
        #  raw: 3 chunks start or end inside a line -> 3 wrong; lines 5, 6
        #       kept only as "    " -> 2 cut short; 0 lost.
        #  snapped: 5-6 = 10 words + 2 = 12 > 10 -> 1 over; 0 wrong.
        with tempfile.TemporaryDirectory() as repo:
            with open(os.path.join(repo, "mod.py"), "w") as fh:
                fh.write(FILE)
            run = run_all(words, {"tiny": repo}, limit=10)
        cols = ("files", "units", "over_limit", "wrong_lines", "lines_lost", "lines_cut_short")
        got = {name: tuple(res["repos"]["tiny"][c] for c in cols) for name, res in run.items()}
        self.assertEqual(got, {
            "Line windows": (1, 1, 0, 0, 0, 0),
            "text-splitter raw": (1, 1, 0, 3, 0, 2),
            "text-splitter snapped": (1, 1, 1, 0, 0, 0),
        })


# 4-line function with a blank line 3 and indented lines 2 and 4.
BLANK = "def g():\n    a = 1\n\n    return a"


class TestEdge(unittest.TestCase):
    def test_trim_off_keeps_the_blank_line_and_the_indentation(self):
        # Edge. Break: the library built with its default trim=True, which
        # gives (1,1,"def g():"), (2,2,"a = 1"), (4,4,"return a"): blank
        # line 3 and both 4-space indents gone. Limit 5 cuts 3 pieces.
        chunks = make_splitter(words, 0)(BLANK, 1, 4, 5)
        self.assertEqual(chunks, [
            (1, 2, "def g():\n    "),
            (2, 4, "a = 1\n\n    "),
            (4, 4, "return a"),
        ])

    def test_size_hook_counts_the_two_special_tokens(self):
        # Edge (P4-E7). Break: the library sized by a counter without the 2
        # special tokens (6 words <= 7: one chunk 1-4), or by characters.
        # With them the unit is 6 + 2 = 8 > 7, so it must cut in two.
        chunks = make_splitter(words, 0)(BLANK, 1, 4, 7)
        self.assertEqual(chunks, [
            (1, 2, "def g():\n    "),
            (2, 4, "a = 1\n\n    return a"),
        ])

    def test_non_ascii_line_before_the_unit_still_maps_to_the_right_line(self):
        # Edge. Break: the unit offset counted in UTF-8 bytes, not characters.
        # Line 1 has 3 non-ASCII characters (4 extra bytes), so a byte offset
        # slices every chunk 4 characters late. Same cut as the middle test.
        source = "s = 'héllo wörld ✓'\n" + "\n".join(FILE.split("\n")[3:7])
        chunks = make_splitter(words, 0)(source, 2, 5, 10)
        self.assertEqual(chunks, [
            (2, 3, "def f(a):\n    "),
            (3, 4, "b = a + 1\n    "),
            (4, 5, "c = b + 2\n    return c"),
        ])

    def test_snapped_mode_moves_a_start_inside_a_line_back_to_its_line_start(self):
        # Edge. Break: start left inside the line (raw text "b = a + 1..."),
        # moved on to the next line instead of back, or the end left inside
        # line 5 ("    "). Raw cuts as in the middle test; snapped, every
        # chunk is whole lines, so neighbours share a line.
        chunks = make_splitter(words, 0, snap=True)(FILE, 4, 7, 10)
        self.assertEqual(chunks, [
            (4, 5, "def f(a):\n    b = a + 1"),
            (5, 6, "    b = a + 1\n    c = b + 2"),
            (6, 7, "    c = b + 2\n    return c"),
        ])


class TestBad(unittest.TestCase):
    def test_a_trim_on_wrapper_is_caught_by_rule_2_through_our_code_path(self):
        # Bad. Break: `trim` not passed on to the library (the lie stays
        # hidden), or our mapping rebuilds text from line numbers so rule 2
        # cannot fail. Trimmed chunks "a = 1" and "return a" lack their
        # 4-space indent: 2 wrong chunks; lines 2, 3, 4 not covered: 3 lost.
        splitter = make_splitter(words, 0, trim=True)
        fact = Scorer(words, limit=5).score_unit(splitter, BLANK, 1, 4)
        self.assertEqual((fact["wrong_lines"], fact["lost"]), (2, 3))

    def test_the_repo_counter_has_truncation_off(self):
        # Bad. Break: the repo run's counter caps at the model window (512),
        # so no chunk can ever show as over the limit. "hello " x 600 is 600
        # word tokens + 2 special tokens = 602 with the real tokenizer.json.
        self.assertEqual(repo_counter()("hello " * 600), 602)

    def test_an_empty_unit_gives_no_chunk_and_its_line_counts_as_lost(self):
        # Bad. Break: the wrapper crashes on an empty unit, or invents a
        # chunk the library never gave (hiding the loss). Unit 2-2 is the
        # empty line 2 of "x = 1\n\ny = 2": no chunk, 1 line lost.
        source = "x = 1\n\ny = 2"
        splitter = make_splitter(words, 0)
        self.assertEqual(splitter(source, 2, 2, 18), [])
        fact = Scorer(words, limit=18).score_unit(splitter, source, 2, 2)
        self.assertEqual((fact["lost"], fact["max_tokens"]), (1, 0))


# ---------------------------------------------------------------------------
# Round 3: the wrapper takes the unit's language and hands the library its grammar.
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


def has_error(capsule, text):
    from tree_sitter import Language, Parser
    return Parser(Language(capsule)).parse(text.encode()).root_node.has_error


class TestRound3Language(unittest.TestCase):
    def test_each_language_gets_a_grammar_that_parses_its_code(self):
        # Edge (parse path). Break: .tsx handed the TypeScript grammar (the app's
        # bug, walker.py:42), every language handed Python, or an unknown name
        # silently falling back to Python. Literals: no ERROR node for each
        # language's own snippet; the TypeScript grammar has one on PANEL_TSX.
        from main import grammar
        for lang, text in SNIPPETS.items():
            self.assertFalse(has_error(grammar(lang), text), lang)
        self.assertTrue(has_error(grammar("typescript"), PANEL_TSX))
        with self.assertRaises(KeyError):
            grammar("ruby")

    def test_make_splitter_hands_the_library_the_units_grammar(self):
        # Edge. Break: make_splitter ignores its language and builds the library
        # with Python. Spy at the library boundary (the real class still runs):
        # the grammar it receives must parse PANEL_TSX without an ERROR node.
        import main
        seen = []
        real = main.CodeSplitter

        class Spy:
            @staticmethod
            def from_callback(language, *args):
                seen.append(language)
                return real.from_callback(language, *args)
        main.CodeSplitter = Spy
        try:
            chunks = make_splitter(words, 0, language="tsx")(PANEL_TSX, 1, 12, 18)
        finally:
            main.CodeSplitter = real
        self.assertEqual(len(seen), 1)
        self.assertFalse(has_error(seen[0], PANEL_TSX))
        self.assertGreater(len(chunks), 1)

    def test_every_library_strategy_passes_the_language_on(self):
        # Edge (added after the Mutation Check: T4 survived). Break: a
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
                strategy.factory(words, 0, "tsx")
        finally:
            main.make_splitter = real
        self.assertEqual(seen, ["tsx", "tsx"])


# ---------------------------------------------------------------------------
# Round 4: the chunk file the retrieval check embeds (main.py --r4-chunks).
# ---------------------------------------------------------------------------
import json  # noqa: E402


class TestRound4Chunks(unittest.TestCase):
    def test_snapped_chunks_are_whole_file_lines_lose_no_unit_line_and_carry_no_header(self):
        # Edge. Break: the raw (unsnapped) mode written instead (text starts inside a line),
        # units at the limit cut, a cut unit losing lines, or a name header added outside
        # arm 3. Literals: requests has 29 units over 512 tokens and snapped mode loses 0
        # lines (reports/P4-r3b-languages.md:31, :69).
        from main import r4_chunks
        with tempfile.TemporaryDirectory() as out:
            r4_chunks(out_dir=out, repos=("requests",))
            with open(os.path.join(out, "r4-chunks-text-splitter-snapped.json")) as fh:
                doc = json.load(fh)
        self.assertEqual(doc["arm"], "text-splitter-snapped")
        import retrieval
        cut, lost = {}, 0
        for c in doc["chunks"]:
            if c["text"] is None:
                continue
            lines = retrieval.read_source(retrieval.DATA, c["repo"], c["file"]).split("\n")
            self.assertEqual(c["text"], "\n".join(lines[c["start_line"] - 1:c["end_line"]]))
            self.assertFalse(c["text"].startswith(f"{c['file']} :: "))
            cut.setdefault((c["file"], c["unit_start"]), set()).update(range(c["start_line"], c["end_line"] + 1))
        self.assertEqual(len(cut), 29)
        units = {(u["file"], u["start_line"]): u for u in dict(retrieval.load_repo_units(retrieval.DATA))["requests"]["units"]}
        for key, covered in cut.items():
            lost += len(set(range(key[1], units[key]["end_line"] + 1)) - covered)
        self.assertEqual(lost, 0)


if __name__ == "__main__":
    unittest.main()
