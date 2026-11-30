"""Tests for our LlamaIndex CodeSplitter wrapper (offset mapping, size hook,
snapping, the repo run). They never judge the library's chunk quality: a rule
the library breaks is a finding for output-1.md, not a test to turn green.

Fake tokenizer: 1 word = 1 token, plus the model's 2 special tokens.
Every expected value is a hand-derived literal.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))

from scorer import Scorer, count_words as words  # noqa: E402

from main import make_splitter, map_offsets, score_repos, size_hook  # noqa: E402

BIG = 100  # a limit no test unit reaches
FOUR_LINE_FUNCTION = "def f():\n    a = 1 1 1 1\n    b = 2 2 2 2\n    c = 3 3 3 3\n    d = 4 4 4 4"


class TestOffsetMapping(unittest.TestCase):
    def test_middle_chunk_inside_a_unit_maps_to_the_full_files_lines(self):
        # Middle. Break: the unit's own offset not added, so the function at
        # lines 3-4 is reported at lines 1-2. Library gets "def f():\n    return 1"
        # (3 words + 2 = 5 tokens < 100) and returns it as one chunk.
        source = "import os\n\ndef f():\n    return 1\n"
        chunks = make_splitter(words, 0)(source, 3, 4, BIG)
        self.assertEqual(chunks, [(3, 4, "def f():\n    return 1")])

    def test_edge_two_chunks_with_the_same_text_map_to_two_places(self):
        # Edge. Break: each chunk searched from the text's start (as the
        # library's own find(), interface.py:110), so both land on offset 0.
        # "x = 1\nx = 1": first copy at 0-5, second at 6-11.
        self.assertEqual(map_offsets("x = 1\nx = 1", ["x = 1", "x = 1"]), [(0, 5), (6, 11)])

    def test_edge_stripped_chunk_maps_where_its_text_starts_so_rule_2_reports_it(self):
        # Edge. Break: the wrapper re-pads or rebuilds the text from whole
        # lines, hiding the library's .strip() (code.py:306) from rule 2.
        # Hand run at limit 18: "def f():" (2+2), then 2 lines of 6 words
        # (12+2 = 14) twice; chunks 2 and 3 lose their 4-space indent.
        source = FOUR_LINE_FUNCTION
        split = make_splitter(words, 0)
        self.assertEqual(split(source, 1, 5, 18), [
            (1, 1, "def f():"),
            (2, 3, "a = 1 1 1 1\n    b = 2 2 2 2"),
            (4, 5, "c = 3 3 3 3\n    d = 4 4 4 4")])
        self.assertEqual(Scorer(words, 18).score_unit(split, source, 1, 5)["wrong_lines"], 2)

    def test_bad_chunk_not_found_after_the_previous_end_stops_with_an_error(self):
        # Bad. Break: str.find's -1 used as an offset (a silent chunk at -1..0),
        # or a fallback search from 0 that finds "b" at 0 behind "a" (ends at 3).
        # It must be a LookupError, not a ValueError the parse-error catch eats.
        with self.assertRaisesRegex(LookupError, "chunk 2 .*'b'.*offset 3"):
            map_offsets("b a", ["a", "b"])


class TestSnappedMode(unittest.TestCase):
    def test_edge_snapped_mode_moves_a_stripped_start_back_to_its_lines_start(self):
        # Edge. Break: start not moved (indent still lost), moved to the unit
        # start instead of the line start, or the end not moved to its line end.
        # Same split as the raw test; snapping restores the 4-space indent.
        split = make_splitter(words, 0, snap=True)
        self.assertEqual(split(FOUR_LINE_FUNCTION, 1, 5, 18), [
            (1, 1, "def f():"),
            (2, 3, "    a = 1 1 1 1\n    b = 2 2 2 2"),
            (4, 5, "    c = 3 3 3 3\n    d = 4 4 4 4")])
        # Line 1 "a = 1; b = 2" (8 tokens) is over 7, so the library cuts it at
        # ";" into "a = 1;" and "b = 2"; both snap out to the whole line 1.
        self.assertEqual(split("a = 1; b = 2\nc = 3", 1, 2, 7), [
            (1, 1, "a = 1; b = 2"), (1, 1, "a = 1; b = 2"), (2, 2, "c = 3")])


class TestLibraryFaults(unittest.TestCase):
    def test_bad_unit_whose_parse_raises_is_counted_lost_and_the_run_goes_on(self):
        # Bad. Break: the ValueError (code.py:301-315) kills the run, or is
        # caught with a line-window fallback that hides it, or not counted.
        # Unit 1-2 ")))\nx = 1" starts with an ERROR node: 0 chunks, 2 lines
        # lost, raised = 1. Unit 4-5 still splits after it.
        source = ")))\nx = 1\n\ndef f():\n    return 1"
        split = make_splitter(words, 0)
        fact = Scorer(words, BIG).score_unit(split, source, 1, 2)
        self.assertEqual((fact["chunks"], fact["lost"], split.raised), ([], 2, 1))
        self.assertEqual(split(source, 4, 5, BIG), [(4, 5, "def f():\n    return 1")])
        self.assertEqual(split.raised, 1)

    def test_bad_empty_unit_gives_no_chunk_and_no_crash(self):
        # Bad. Break: an empty "" chunk mapped at offset 0 (a phantom chunk at
        # line 1), a crash on max() of no chunks, or empty counted as raised.
        # Unit 2-3 of "x = 1\n\n" is two empty lines: 0 chunks, raised 0.
        split = make_splitter(words, 0)
        self.assertEqual(split("x = 1\n\n", 2, 3, BIG), [])
        self.assertEqual(split("", 1, 1, BIG), [])
        self.assertEqual(split.raised, 0)


class TestRepoRun(unittest.TestCase):
    def test_middle_repo_run_writes_a_row_per_repo_and_mode_with_every_rule_column(self):
        # Middle. Break: one mode scored twice (snap flag dropped), a repo
        # skipped, the raised count missing, or a rule column left out.
        # Hand run: one method, lines 5-6, "def m(self):" + 4-word return
        # = 6 words + 2 = 8 tokens, one chunk. Raw loses the 4-space indent of
        # line 5: 1 wrong chunk, line 5 not covered (lost 1). Snapped: clean.
        with tempfile.TemporaryDirectory() as data:
            os.mkdir(os.path.join(data, "tiny"))
            with open(os.path.join(data, "tiny", "mod.py"), "w") as fh:
                fh.write('import os\n\n\nclass C:\n    def m(self):\n'
                         '        return os.path.join("alpha", "beta", "gamma")\n')
            rows = score_repos(words, data, ("tiny",), BIG)
        same = {"files": 1, "units": 1, "oversized_units": 0, "chunks": 1, "over_limit": 0,
                "unsplittable_lines": 0, "max_tokens": 8, "median_tokens": 8, "lines_cut_short": 0,
                "raised": 0}
        want = {"raw": dict(same, wrong_lines=1, lines_lost=1, units_losing_lines=1),
                "snapped": dict(same, wrong_lines=0, lines_lost=0, units_losing_lines=0)}
        self.assertEqual(sorted(rows), ["raw", "snapped"])
        for mode in want:
            self.assertIn("seconds", rows[mode]["tiny"])
            got = {k: v for k, v in rows[mode]["tiny"].items() if k != "seconds"}
            self.assertEqual(got, want[mode], mode)


class TestSizeHook(unittest.TestCase):
    def test_edge_size_hook_length_is_the_scorers_count_with_2_special_tokens(self):
        # Edge (P4-E7). Break: the hook counts words only (3) or strips the
        # 2 special tokens, so the library packs chunks 2 tokens past the
        # limit. CodeSplitter sizes by len(tokenizer(text)) (code.py:188-192).
        # "a b c": 3 words + 2 special = 5.
        self.assertEqual(len(size_hook(words)("a b c")), 5)


# ---------------------------------------------------------------------------
# Round 3: the wrapper takes the unit's language and passes LlamaIndex its name.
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

    def test_tsx_unit_is_split_with_the_tsx_grammar_not_python(self):
        # Edge. Break: the TSX parse path raises (code.py:301-315), so a valid TSX
        # unit is counted as raised and returns no chunks. Literal: raised 0 and
        # chunks reach from line 1 to line 12. (Mutation Check L1: this test does
        # NOT catch a "python" grammar; the Python parse did not raise here. The
        # spy test below catches that.)
        split = make_splitter(words, 0, snap=True, language="tsx")
        chunks = split(PANEL_TSX, 1, 12, 18)
        self.assertEqual(split.raised, 0)
        self.assertEqual((chunks[0][0], chunks[-1][1]), (1, 12))

    def test_every_library_strategy_passes_the_language_on(self):
        # Edge (added after the Mutation Check: L4 survived). Break: a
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

    def test_codesplitter_is_built_with_the_units_language(self):
        # Edge (added after the Mutation Check: L1 survived; the Python grammar
        # did not raise on PANEL_TSX as I had assumed). Break: CodeSplitter built
        # with "python" whatever the unit's language. Spy at the library
        # boundary; the real class still runs. Literal: built once with "tsx".
        import main
        seen, real = [], main.CodeSplitter

        def spy(**kwargs):
            seen.append(kwargs["language"])
            return real(**kwargs)
        main.CodeSplitter = spy
        try:
            make_splitter(words, 0, language="tsx")(PANEL_TSX, 1, 12, 18)
        finally:
            main.CodeSplitter = real
        self.assertEqual(seen, ["tsx"])


if __name__ == "__main__":
    unittest.main()
