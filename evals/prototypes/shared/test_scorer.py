"""Tests for the shared P4 scorer (style: prototypes-ai hitl/test_main.py).

Each test names the break it catches. Expected values are literals taken from
the P4 sources (sweep.txt, P4-impl.md rows), never computed by the scorer.
"""
import json
import os
import subprocess
import tempfile
import unittest

from scorer import (Scorer, WrongCommit, load_cases, load_tokenizer, load_units, make_char_cut, offsets_to_chunks,
                    load_corpus, run_twins, score_language)

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


class TestCharCutReproducesToday(unittest.TestCase):
    """Middle: the real repo run must match today's measured loss."""

    @classmethod
    def setUpClass(cls):
        cls.scorer = Scorer(load_tokenizer(os.path.join(DATA, "tokenizer.json")), limit=512)

    def test_char_cut_loses_152_function_lines_in_requests(self):
        # Break: partial last line counted as lost (157), classes counted as
        # functions, or the walker filter not copied (test files included).
        # Literal: evidence-v2/sweep.txt:1 'function': (5, 152).
        result = self.scorer.score_repo(make_char_cut(), os.path.join(DATA, "requests"))
        self.assertEqual(result["lines_lost"], 152)
        self.assertEqual(result["units_losing_lines"], 5)
        # Rule 1 with the real tokenizer. Break: tokenizer truncation left on,
        # which caps every count at 512. Hand estimate: each of the 5 cut chunks
        # holds 3000 characters at ~3.55 characters/token (sweep.txt:9) = ~845 > 512.
        self.assertGreaterEqual(result["over_limit"], 5)
        self.assertGreater(result["max_tokens"], 512)

    def test_char_cut_loses_229_function_lines_in_flask(self):
        # Literal: evidence-v2/sweep.txt:2 'function': (5, 229).
        result = self.scorer.score_repo(make_char_cut(), os.path.join(DATA, "flask"))
        self.assertEqual(result["lines_lost"], 229)
        self.assertEqual(result["units_losing_lines"], 5)


EIGHT_LINES = "\n".join(f"a{n} b{n} c{n} d{n}" for n in range(1, 9))


def fixed(chunks):
    """A fake splitter that returns the given chunks whatever it is asked."""
    return lambda source, unit_start, unit_end, limit: chunks


def words(text):
    return len(text.split()) + 2  # fake tokenizer: 1 word = 1 token, plus 2 special


class TestScorerJudgesSplitters(unittest.TestCase):
    def setUp(self):
        self.scorer = Scorer(words, limit=18)

    def test_windows_touching_end_to_start_lose_nothing(self):
        # Edge. Break: coverage treats a window's end line as exclusive, so
        # lines 4 and 8 count as lost. Literal: 0 lost, 0 wrong.
        splitter = fixed([(1, 4, "a1 b1 c1 d1\na2 b2 c2 d2\na3 b3 c3 d3\na4 b4 c4 d4"),
                          (5, 8, "a5 b5 c5 d5\na6 b6 c6 d6\na7 b7 c7 d7\na8 b8 c8 d8")])
        fact = self.scorer.score_unit(splitter, EIGHT_LINES, 1, 8)
        self.assertEqual(fact["lost"], 0)
        self.assertEqual(fact["wrong_lines"], 0)
        # Each window is 16 words + 2 = 18 = limit: at the limit is not over.
        self.assertEqual(fact["over_limit"], 0)

    def test_splitter_that_drops_a_line_is_flagged(self):
        # Bad. Break: coverage read from the reported range (1-4) instead of
        # the chunk text, so the missing line 4 looks covered.
        # Literal: 1 line lost, 1 chunk with wrong lines.
        splitter = fixed([(1, 4, "a1 b1 c1 d1\na2 b2 c2 d2\na3 b3 c3 d3"),
                          (5, 8, "a5 b5 c5 d5\na6 b6 c6 d6\na7 b7 c7 d7\na8 b8 c8 d8")])
        fact = self.scorer.score_unit(splitter, EIGHT_LINES, 1, 8)
        self.assertEqual(fact["lost"], 1)
        self.assertEqual(fact["wrong_lines"], 1)

    def test_splitter_that_reports_wrong_line_numbers_is_flagged(self):
        # Bad. Break: rule 2 compares text rebuilt from the reported numbers
        # with itself (always equal). Text is right, numbers are one too high.
        # Literal: both chunks wrong; no file line matches its slot, so all 8 lost.
        splitter = fixed([(2, 5, "a1 b1 c1 d1\na2 b2 c2 d2\na3 b3 c3 d3\na4 b4 c4 d4"),
                          (6, 9, "a5 b5 c5 d5\na6 b6 c6 d6\na7 b7 c7 d7\na8 b8 c8 d8")])
        fact = self.scorer.score_unit(splitter, EIGHT_LINES, 1, 8)
        self.assertEqual(fact["wrong_lines"], 2)
        self.assertEqual(fact["lost"], 8)

    def test_splitter_that_returns_an_over_limit_chunk_is_flagged(self):
        # Bad. Break: rule 1 skipped, `<` for `<=` against the limit, or the
        # 2 special tokens not counted. Line 3 holds 30 words (P4-B1 shape).
        # Literal: lines 1-3 = 4+4+30 words + 2 special = 40 > 18 -> 1 over, max 40.
        long_line = " ".join(f"z{n}" for n in range(30))
        source = "\n".join(["a1 b1 c1 d1", "a2 b2 c2 d2", long_line, "a4 b4 c4 d4", "a5 b5 c5 d5"])
        lying = fixed([(1, 3, "\n".join(source.split("\n")[0:3])),
                       (4, 5, "a4 b4 c4 d4\na5 b5 c5 d5")])
        fact = self.scorer.score_unit(lying, source, 1, 5)
        self.assertEqual(fact["over_limit"], 1)
        self.assertEqual(fact["unsplittable_lines"], 0)
        self.assertEqual(fact["max_tokens"], 40)
        # Same input split honestly (P4-B1 ruling): line 3 alone = 30 + 2 = 32
        # tokens is "unsplittable", not a rule-1 failure. Break: a lone line
        # over the limit counted as over.
        honest = fixed([(1, 2, "a1 b1 c1 d1\na2 b2 c2 d2"), (3, 3, long_line),
                        (4, 5, "a4 b4 c4 d4\na5 b5 c5 d5")])
        fact = self.scorer.score_unit(honest, source, 1, 5)
        self.assertEqual(fact["over_limit"], 0)
        self.assertEqual(fact["unsplittable_lines"], 1)
        self.assertEqual(fact["max_tokens"], 32)


class TestCaseRunner(unittest.TestCase):
    def test_case_runner_fails_the_char_cut_on_8_of_9_rows(self):
        # Bad (added after the Mutation Check: S15, S16 survived). Break: the
        # case runner marks every row passed, or checks only the line numbers
        # and not the window text. Hand-derived: the char cut gives one chunk
        # per unit, so only rows that expect one window can pass: P4-E1 (1-4,
        # 31 chars) and P4-E6 (1-3). P4-E6 text is 3,500 chars > 3000, so its
        # text is cut: right numbers, wrong text. Literal: only P4-E1 passes.
        results = Scorer(words, limit=18).run_cases(lambda count_tokens, overlap: make_char_cut())
        self.assertEqual([(r["id"], r["passed"]) for r in results],
                         [("P4-M2", False), ("P4-E1", True), ("P4-E2", False), ("P4-E3", False),
                          ("P4-E4", False), ("P4-E6", False), ("P4-E7", False), ("P4-B1", False),
                          ("P4-B2", False)])
        e6 = results[5]
        self.assertEqual(e6["actual"], [[1, 3]])
        self.assertEqual(e6["reason"], "window text is not the file's lines: 1-3")


class TestOffsetsToChunks(unittest.TestCase):
    def test_character_offsets_become_line_triples(self):
        # Edge (round-2 adapter). Break: end offset treated as inclusive, the
        # trailing "\n" counted as the start of the next line, or 0-based lines.
        # Source "ab\ncd\nef\ngh": line starts at offsets 0, 3, 6, 9.
        # (0, 6) = "ab\ncd\n" -> lines 1-2; (6, 11) = "ef\ngh" -> lines 3-4;
        # (4, 8) = "d\nef" starts mid-line 2, so its text is not line 2 -> kept as is.
        source = "ab\ncd\nef\ngh"
        self.assertEqual(offsets_to_chunks(source, [(0, 6), (6, 11), (4, 8)]),
                         [(1, 2, "ab\ncd"), (3, 4, "ef\ngh"), (2, 3, "d\nef")])


# ---------------------------------------------------------------------------
# Round 3: units.py runs in .venv-app (the app's pins), so it is run here as
# the real script on small fixture repos, and its JSON is checked.
# ---------------------------------------------------------------------------
P4 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_PY = os.path.join(P4, ".venv-app", "bin", "python")
UNITS_PY = os.path.join(P4, "shared", "units.py")


def write_repo(root, files):
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)


def run_units(repo_dir, *extra):
    out = os.path.join(repo_dir, "..", "units.json")
    proc = subprocess.run([APP_PY, UNITS_PY, "--repo-dir", repo_dir, "--name", "fixture", "--out", out, *extra],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError(f"units.py exit {proc.returncode}: {proc.stderr[-800:]}")
    with open(out) as fh:
        return json.load(fh)


def unit_rows(data):
    return [(u["file"], u["language"], u["node_type"], u["name"], u["start_line"], u["end_line"])
            for u in data["units"]]


GREETER = ('class Greeter:\n'
           '    def hello(self, name):\n'
           '        return "hello " + name + " from the greeter class"\n'
           '\n'
           '    def bye(self):\n'
           '        return "see you later, my good friend"\n'
           '\n'
           '\n'
           'def f():\n'
           '    return 1\n')


TEN_LINES = "\n".join(["Greeter a b c"] + [f"a{n} b{n} c{n} d{n}" for n in range(2, 11)])


def unit(file, name, start, end, tokens, language="python"):
    return {"file": file, "language": language, "node_type": "x", "name": name,
            "start_line": start, "end_line": end, "tokens": tokens}


def windows_of_4(source, unit_start, unit_end, limit):
    """Fake splitter: fixed 4-line windows of the file's own lines."""
    lines = source.split("\n")
    return [(s, min(s + 3, unit_end), "\n".join(lines[s - 1:min(s + 3, unit_end)]))
            for s in range(unit_start, unit_end + 1, 4)]


class TestLanguageNumbers(unittest.TestCase):
    def test_class_and_method_windows_repeat_the_method_lines(self):
        # Edge (repeated lines, missing name). Break: repeats counted per unit
        # instead of across units of one file, the under-limit method left out of
        # the final chunks, or each unit's first window counted as "lacks name".
        # Class 1-10 (40 tokens > 18) -> windows 1-4, 5-8, 9-10; method 3-6
        # (10 tokens <= 18) stays one chunk 3-6. Lines 3-6 sit in both units: 4.
        # "Greeter" is only on line 1: windows 5-8 and 9-10 lack it: 2.
        # Chunks: 3 + 1 = 4. Keys Greeter:1, Greeter:5, Greeter:9, hello:3 -> 0 collisions.
        units = [unit("g.py", "Greeter", 1, 10, 40), unit("g.py", "hello", 3, 6, 10)]
        got = score_language(windows_of_4, units, {"g.py": TEN_LINES}, words, 18)
        self.assertEqual((got["repeated_lines"], got["windows_without_name"], got["chunks"],
                          got["id_collisions"], got["units_over"], got["lines_lost"], got["wrong_lines"]),
                         (4, 2, 4, 0, 1, 0, 0))

    def test_unit_exactly_at_the_limit_is_stored_whole_not_windowed(self):
        # Edge (P4-E1 at corpus level; added after the Mutation Check: S11 survived).
        # Break: `>=` where `>` belongs, so a unit of exactly 18 tokens is windowed.
        # Class 1-10 at 18 tokens stays one chunk 1-10: 1 chunk, 0 units over.
        got = score_language(windows_of_4, [unit("g.py", "Greeter", 1, 10, 18)], {"g.py": TEN_LINES}, words, 18)
        self.assertEqual((got["chunks"], got["units_over"]), (1, 0))

    def test_two_anonymous_arrows_on_one_line_collide(self):
        # Edge (ID collision). Break: the key built without start_line or name, or
        # collisions counted across files. Two "anonymous" units on line 1 of
        # a.js plus one on line 1 of b.js -> keys a.js:anonymous:1 twice -> 2 chunks share it.
        source = "const pair = [() => 1, () => 2];"
        units = [unit("a.js", "anonymous", 1, 1, 9, "javascript"), unit("a.js", "anonymous", 1, 1, 9, "javascript"),
                 unit("b.js", "anonymous", 1, 1, 9, "javascript")]
        got = score_language(windows_of_4, units, {"a.js": source, "b.js": source}, words, 18)
        self.assertEqual((got["id_collisions"], got["chunks"]), (2, 3))

    def test_splitter_that_drops_the_name_from_every_window_is_flagged(self):
        # Bad (splitter that lies). Break: the name check reads the unit text,
        # not each window's own text. Every line holds "Greeter", so honest
        # windows all hold it -> 0. The fake gives the right ranges but blanks
        # "Greeter" out of each window: rule 2 flags all 3 windows; windows 2-3
        # lack the name (the first window is never counted) -> 2.
        # (First try used TEN_LINES, where only line 1 holds the name: my literal
        # was wrong there, not the code.)
        named = "\n".join(f"Greeter a{n} b{n} c{n}" for n in range(1, 11))

        def nameless(source, s, e, limit):
            return [(a, b, t.replace("Greeter", "")) for a, b, t in windows_of_4(source, s, e, limit)]
        honest = score_language(windows_of_4, [unit("g.py", "Greeter", 1, 10, 40)], {"g.py": named}, words, 18)
        lying = score_language(nameless, [unit("g.py", "Greeter", 1, 10, 40)], {"g.py": named}, words, 18)
        self.assertEqual((honest["wrong_lines"], honest["windows_without_name"]), (0, 0))
        self.assertEqual((lying["wrong_lines"], lying["windows_without_name"]), (3, 2))

    def test_unit_list_from_another_app_commit_is_refused(self):
        # Bad. Break: units built at one app commit scored as if from another.
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "units-x.json")
            with open(path, "w") as fh:
                json.dump({"app_commit": "aaaaaaaaaaaa", "units": []}, fh)
            with self.assertRaises(WrongCommit):
                load_units(path, "5667733bbbbb")
            self.assertEqual(load_units(path, "aaaaaaaaaaaa")["units"], [])


class TestCorpusLoader(unittest.TestCase):
    def test_units_are_grouped_by_language_and_kept_apart_per_repo(self):
        # Edge. Break: .tsx units filed under typescript, or two repos' files of the
        # same path (src/a.ts) merged into one source, so one repo's units are
        # scored against the other repo's text. Literal: typescript gets 2 units
        # with files r1/src/a.ts and r2/src/a.ts holding different text; tsx gets 1.
        with tempfile.TemporaryDirectory() as tmp:
            for repo, text in (("r1", "let a = 1;"), ("r2", "let b = 2;")):
                write_repo(os.path.join(tmp, repo), {"src/a.ts": text, "src/b.tsx": text})
                units = [unit("src/a.ts", "a", 1, 1, 5, "typescript")]
                if repo == "r1":
                    units.append(unit("src/b.tsx", "b", 1, 1, 5, "tsx"))
                with open(os.path.join(tmp, f"units-{repo}.json"), "w") as fh:
                    json.dump({"app_commit": "c" * 12, "repo": repo, "units": units}, fh)
            corpus = load_corpus(tmp, ("r1", "r2"), "c" * 12)
        ts_units, ts_sources = corpus["typescript"]
        self.assertEqual([u["file"] for u in ts_units], ["r1/src/a.ts", "r2/src/a.ts"])
        self.assertEqual(ts_sources, {"r1/src/a.ts": "let a = 1;", "r2/src/a.ts": "let b = 2;"})
        self.assertEqual([u["file"] for u in corpus["tsx"][0]], ["r1/src/b.tsx"])
        self.assertEqual(corpus["python"], ([], {}))


PINNED_TOKENIZER = os.path.join(DATA, "tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55", "tokenizer.json")


class TestRealCodeTwins(unittest.TestCase):
    def test_twin_literals_still_match_their_text_and_the_pinned_tokenizer(self):
        # Edge (guard on the hand literals). Break: a twin's text edited without
        # its line_tokens, a different tokenizer file, or a form feed lost from
        # a P4-B2 twin. Literal per twin: its stored sha256 and line_tokens.
        import hashlib
        count = load_tokenizer(PINNED_TOKENIZER)
        twins = load_cases()["twins"]
        self.assertEqual(len(twins), 36)
        for twin in twins:
            text = "\n".join(twin["lines"])
            self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), twin["sha256"], twin["id"])
            self.assertEqual([count(line) - 2 for line in twin["lines"]], twin["line_tokens"], twin["id"])
        self.assertEqual(sorted({t["language"] for t in twins}), ["javascript", "python", "tsx", "typescript"])
        self.assertTrue(all("\f" in t["lines"][2] for t in twins if t["base"] == "P4-B2"))

    def test_twin_runner_passes_the_char_cut_only_on_the_e1_twins(self):
        # Bad (a runner that passes everything). Break: every twin marked passed,
        # only line numbers checked (E6 text over 3,000 chars is cut), twins of
        # another language run, or the twin's own limit not used. Hand-derived:
        # the char cut gives one chunk per unit; one-window rows are E1 (short)
        # and E6 (3,249+ chars, cut). Literal: only P4-E1-<language> passes.
        count = load_tokenizer(PINNED_TOKENIZER)
        results = run_twins(lambda count_tokens, overlap, language: make_char_cut(), "typescript", count)
        self.assertEqual([(r["id"], r["passed"]) for r in results],
                         [("P4-M2-typescript", False), ("P4-E1-typescript", True), ("P4-E2-typescript", False),
                          ("P4-E3-typescript", False), ("P4-E4-typescript", False), ("P4-E6-typescript", False),
                          ("P4-E7-typescript", False), ("P4-B1-typescript", False), ("P4-B2-typescript", False)])
        self.assertEqual(results[5]["reason"], "window text is not the file's lines: 1-3")


PANEL_TSX = '''export function Panel({ open, label }: PanelProps) {
  if (!open) {
    return <span className="closed">closed: {label}</span>;
  }
  const header = <header>Panel {label} is open</header>;
  return (
    <section>
      {header}
      <button onClick={() => alert(label)}>Say {label}</button>
    </section>
  );
}

export class Box extends React.Component<BoxProps> {
  render() {
    return <div className="box">{this.props.children} inside a box</div>;
  }
}
'''


class TestUnitsFromTheApp(unittest.TestCase):
    def test_python_units_are_what_the_app_emits(self):
        # Middle. Break: units found by our own walk instead of the app's walker
        # (test_greeter.py kept), classes skipped (round-2 scorer.py:59), the
        # 50-char minimum not applied (f kept), or the 2 special tokens left out.
        # Literals by hand: Greeter class 1-6; hello 2-3; bye 5-6; f is 21 chars < 50.
        # bye tokens: def bye ( self ) : = 6, return = 1, " = 1,
        # see you later , my good friend = 7, " = 1 -> 16 + 2 special = 18.
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            write_repo(repo, {"pkg/greeter.py": GREETER,
                              "pkg/test_greeter.py": "def test_one():\n    assert 'a long enough test body' == 'x' * 30\n"})
            data = run_units(repo)
        self.assertEqual(unit_rows(data), [
            ("pkg/greeter.py", "python", "class_definition", "Greeter", 1, 6),
            ("pkg/greeter.py", "python", "function_definition", "hello", 2, 3),
            ("pkg/greeter.py", "python", "function_definition", "bye", 5, 6)])
        self.assertEqual(data["units"][2]["tokens"], 18)
        self.assertEqual(data["files"], 1)
        self.assertEqual(len(data["app_commit"]), 12)
        self.assertTrue(data["app_commit"].startswith("85d985a"))  # app HEAD after the TSX fix (owner go 2026-11-19)

    def test_tsx_unit_is_cut_by_the_tsx_grammar_not_the_typescript_one(self):
        # Edge (parse path). Break: .tsx parsed with the app's TypeScript grammar
        # (walker.py:42), which ends class Box at line 17 instead of 18, ends
        # render at 16 instead of 17, and invents an arrow unit at 9-10.
        # Literals: probe run of the app chunker on this text, both grammars
        # (TS: Box 14-17, render 15-16, anonymous 9-10; TSX: Box 14-18, render 15-17),
        # checked by hand: line 18 is Box's closing brace.
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            write_repo(repo, {"ui/panel.tsx": PANEL_TSX})
            data = run_units(repo)
        self.assertEqual(unit_rows(data), [
            ("ui/panel.tsx", "tsx", "function_declaration", "Panel", 1, 12),
            ("ui/panel.tsx", "tsx", "class_declaration", "Box", 14, 18),
            ("ui/panel.tsx", "tsx", "method_definition", "render", 15, 17)])
        self.assertEqual(data["tsx_error_files"], {"tsx_files": 1, "typescript": 1, "tsx": 0})

    def test_two_anonymous_arrows_on_one_jsx_line_stay_two_units(self):
        # Edge (ID collision input). Break: units keyed by file:name:start_line
        # (embedder.py:83), so the second arrow overwrites the first, or .jsx not
        # counted as javascript (walker.py:41). Each arrow is 55 / 56 chars >= 50
        # (measured with len(); a first try at 46 chars gave 0 units, as it should).
        line = ('export const pair = [() => { return "the first anonymous arrow body text"; }, '
                '() => { return "the second anonymous arrow body text"; }];\n')
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            write_repo(repo, {"src/pair.jsx": line})
            data = run_units(repo)
        self.assertEqual(unit_rows(data), [
            ("src/pair.jsx", "javascript", "arrow_function", "anonymous", 1, 1),
            ("src/pair.jsx", "javascript", "arrow_function", "anonymous", 1, 1)])

    def test_max_files_override_reaches_the_app_walker_and_is_recorded(self):
        # Edge (owner ruling 1). Break: the override set after config is imported,
        # so the walker keeps its own cap; or the value not recorded in the file.
        # 3 files, cap 2 -> literal 2 files walked, max_files 2.
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            write_repo(repo, {f"m{n}.py": GREETER for n in range(3)})
            data = run_units(repo, "--max-files", "2")
        self.assertEqual(data["files"], 2)
        self.assertEqual(data["max_files"], 2)

    def test_tokenizer_compare_flags_a_unit_whose_count_differs_from_fastembed(self):
        # Bad. Break: the comparison counts with the lab's own counter on both
        # sides (always 0 differ), or reads tokens from the file it checks.
        # Fixture: the 3 Greeter units; bye's stored count is set 18 -> 19 by hand.
        # Literal: 3 sampled, 1 differs, and it is bye.
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            write_repo(repo, {"greeter.py": GREETER})
            data = run_units(repo)
            data["units"][2]["tokens"] = 19
            units_file = os.path.join(tmp, "units.json")
            with open(units_file, "w") as fh:
                json.dump(data, fh)
            proc = subprocess.run([APP_PY, UNITS_PY, "--compare", units_file, "--repo-dir", repo, "--name", "x"],
                                  capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
        result = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual((result["sampled"], result["differ"], result["differing"]), (3, 1, ["greeter.py:bye:5"]))


if __name__ == "__main__":
    unittest.main()
