"""Lane qf-p4-coverage: row builders (e, g, h) and the coverage gate, on real files in a temp git repo, parsed by the
app's own chunker at 85d985a through mirror.py. No mocks. Line numbers are worked out by hand from each fixture.

Row h's pieces have a kind: unit, whole-class, head, method, tail, between, sweep. A line is covered only where a
piece's final text (what BM25 and the embedder read) holds it byte for byte.

Run: cd swap-rerun/coverage && PYTHONDONTWRITEBYTECODE=1 ../../.venv-app/bin/python -m pytest -q -p no:cacheprovider coverage_test.py"""
import importlib.util
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lane_coverage", os.path.join(HERE, "coverage.py"))
C = importlib.util.module_from_spec(_spec)
sys.modules["lane_coverage"] = C
_spec.loader.exec_module(C)
COUNT = C.E.counter()
OFFSETS = C.R.pinned_offsets()


def _repo(tmp_path, files, untracked=None):
    """A git checkout: `files` tracked (added to the index), `untracked` written only."""
    for group in (files, untracked or {}):
        for rel, source in group.items():
            path = tmp_path / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source.encode("utf-8") if isinstance(source, str) else source)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "--", *files], check=True)
    return str(tmp_path)


def _rows(root):
    return C.build_rows(root, "t", COUNT)


def _pieces(row, file):
    return sorted((u["kind"], u["start_line"], u["end_line"]) for u in row["units"] if u["file"] == file)


def _lost(root, row):
    """{cause: sorted [(file, line)]} for every non-blank line no final text holds."""
    lost = C.gate(root, row, OFFSETS)["lost_lines"]
    return {cause: sorted(map(tuple, lines)) for cause, lines in lost.items() if lines}


SHAPE = (
    "class Shape:\n"                                                  # 1
    '    """A shape with a name and an area that subclasses fill in."""\n'  # 2
    "\n"                                                              # 3
    "    def area(self):\n"                                           # 4
    "        return self.width * self.height * self.scale_factor\n"   # 5
    "\n"                                                              # 6
    '    kind = "flat"\n'                                             # 7
    "\n"                                                              # 8
    "    def describe(self):\n"                                       # 9
    '        return f"{self.kind} shape with area {self.area()}"\n'   # 10
)


def test_middle_python_attribute_between_methods_gets_its_own_piece(tmp_path):
    """Break: part 2 missing. class_head cuts Shape to a head (1-2); `kind = "flat"` (7) is 17 characters, under the
    app's 50-character floor, and the method texts start at `def`, so lines 4 and 9 are not held whole either.
    Without between pieces, row h without part 3 loses 4, 7 and 9."""
    root = _repo(tmp_path, {"shapes.py": SHAPE})
    rows = _rows(root)
    assert _lost(root, rows["h-no3"]) == {}
    assert _pieces(rows["h"], "shapes.py") == [
        ("between", 4, 4), ("between", 7, 7), ("between", 9, 9), ("head", 1, 2),
        ("method", 4, 5), ("method", 9, 10), ("whole-class", 1, 10)]
    assert _lost(root, rows["h"]) == {}


BOX = (
    "export class Box {\n"                                   # 1
    "  open(lid: string): string {\n"                        # 2
    '    return "opening the box by lifting its " + lid;\n'  # 3
    "  }\n"                                                  # 4
    '  label = "a plain cardboard box";\n'                   # 5
    "}\n"                                                    # 6
)


def test_middle_ts_field_after_last_method_is_a_tail_and_export_line_a_between(tmp_path):
    """Break: tail pieces or part 2 dropped. The head is `class Box {` (no `export `), so line 1 is not held whole;
    open's text starts at `open(`, so line 2 is not either: one between run 1-2. The field (5) and the closing
    brace (6) are one tail run after the last method (mirror._tails)."""
    root = _repo(tmp_path, {"src/box.ts": BOX})
    rows = _rows(root)
    assert _pieces(rows["h"], "src/box.ts") == [
        ("between", 1, 2), ("head", 1, 1), ("method", 2, 4), ("tail", 5, 6), ("whole-class", 1, 6)]
    assert _lost(root, rows["h-no3"]) == {}


def test_middle_test_file_is_lost_in_row_e_and_kept_in_row_g(tmp_path):
    """Break: is_test_file still on in row g, or the gate counting only walked files. Row e never walks
    tests/test_math.py, so both its lines are lost as not-walked; row g walks it and the function holds 1-2."""
    root = _repo(tmp_path, {"tests/test_math.py": (
        "def test_adds_two_numbers_and_returns_their_exact_sum():\n"  # 1
        "    assert 1 + 1 == 2\n")})                                  # 2
    rows = _rows(root)
    assert _lost(root, rows["e"]) == {"not-walked": [("tests/test_math.py", 1), ("tests/test_math.py", 2)]}
    assert rows["g"]["walked"] == ["tests/test_math.py"]
    assert _lost(root, rows["g"]) == {}


def test_middle_tracked_conftest_is_kept_in_row_g_and_its_short_import_swept_in_h(tmp_path):
    """Break: SKIP_FILENAMES still on in row g, or the sweep missing. Row e skips conftest.py by name (all four
    lines not-walked). In row g the decorated function holds 4-6 whole; `import pytest` (13 characters) is a
    module piece under the 50-character floor, so line 1 is lost as min-chars until the row h sweep."""
    root = _repo(tmp_path, {"conftest.py": (
        "import pytest\n"                                        # 1
        "\n"                                                     # 2
        "\n"                                                     # 3
        "@pytest.fixture\n"                                      # 4
        "def sample_payload_for_every_test_in_this_folder():\n"  # 5
        '    return {"name": "sample", "size": 3}\n')})          # 6
    rows = _rows(root)
    assert _lost(root, rows["e"]) == {"not-walked": [("conftest.py", n) for n in (1, 4, 5, 6)]}
    assert (rows["g"]["walked"], rows["g"]["added"]) == (["conftest.py"], [])  # the walk yields it, not the backstop
    assert _lost(root, rows["g"]) == {"min-chars": [("conftest.py", 1)]}
    assert _pieces(rows["h"], "conftest.py") == [("sweep", 1, 1), ("unit", 4, 6)]
    assert _lost(root, rows["h"]) == {}


def test_middle_plain_module_two_functions_fully_covered_to_the_last_line(tmp_path):
    """Break: the sweep stopping before a file's last line. Both functions sit at column 0 and hold 1-2 and 5-6
    whole; `VERSION = 2` (9, no newline after it) is under the floor, so only the sweep holds it."""
    root = _repo(tmp_path, {"plain.py": (
        "def first_function_with_a_long_enough_name(a):\n"   # 1
        "    return a + 1\n"                                 # 2
        "\n\n"                                               # 3, 4
        "def second_function_with_a_long_enough_name(b):\n"  # 5
        "    return b * 2\n"                                 # 6
        "\n\n"                                               # 7, 8
        "VERSION = 2")})                                     # 9
    rows = _rows(root)
    assert _lost(root, rows["g"]) == {"min-chars": [("plain.py", 9)]}
    assert _pieces(rows["h"], "plain.py") == [("sweep", 9, 9), ("unit", 1, 2), ("unit", 5, 6)]
    assert _lost(root, rows["h"]) == {}


def test_edge_class_with_no_methods_stays_whole_and_survives_dropping_part_3(tmp_path):
    """Break: row h without part 3 dropping every whole class instead of only the copies of cut classes. Settings
    has no method, so class_head leaves it whole (1-3); it must stay in h without part 3."""
    root = _repo(tmp_path, {"settings.py": (
        "class Settings:\n"                       # 1
        '    name = "default-settings-name"\n'    # 2
        "    size = 10\n")})                      # 3
    rows = _rows(root)
    assert _pieces(rows["h"], "settings.py") == [("whole-class", 1, 3)]
    assert _lost(root, rows["h-no3"]) == {}


def test_edge_nested_class_is_split_inner_first(tmp_path):
    """Break: nested classes not cut, the inner tail mislabelled, or between runs named after the outer class.
    Outer's only method is run (2-3); Inner (5-9) is cut too, its tail is `size = 3` (9). Texts start at the node,
    so 2, 5 and 6 are not held whole: between 5-6 belongs to Inner, between 2 to Outer."""
    root = _repo(tmp_path, {"nest.py": (
        "class Outer:\n"                                                   # 1
        "    def run(self):\n"                                             # 2
        '        return "outer run returns this fixed long string"\n'      # 3
        "\n"                                                               # 4
        "    class Inner:\n"                                               # 5
        "        def go(self):\n"                                          # 6
        '            return "inner go returns this fixed long string"\n'   # 7
        "\n"                                                               # 8
        "        size = 3\n")})                                            # 9
    rows = _rows(root)
    assert _pieces(rows["h"], "nest.py") == [
        ("between", 2, 2), ("between", 5, 6), ("head", 1, 1), ("head", 5, 5), ("method", 2, 3), ("method", 6, 7),
        ("tail", 9, 9), ("whole-class", 1, 9), ("whole-class", 5, 9)]
    names = {(u["start_line"], u["end_line"]): u["name"] for u in rows["h"]["units"] if u["kind"] == "between"}
    assert names == {(2, 2): "Outer", (5, 6): "Inner"}
    assert _lost(root, rows["h-no3"]) == {}


def test_edge_decorated_method_starts_at_its_decorator(tmp_path):
    """Break: the decorators fix lost for methods in row h (label would start at 6 and read as a plain unit), or
    the decorator line left in no piece. label's text starts at `@property` without its indent, so 5 is a between
    run; `    def label(self):` (6) is held whole by the method piece."""
    root = _repo(tmp_path, {"account.py": (
        "class Account:\n"                                          # 1
        "    def __init__(self, owner):\n"                          # 2
        '        self.owner = owner or "an unnamed account owner"\n'  # 3
        "\n"                                                        # 4
        "    @property\n"                                           # 5
        "    def label(self):\n"                                    # 6
        '        return f"account of {self.owner} kept here"\n')})  # 7
    rows = _rows(root)
    assert _pieces(rows["h"], "account.py") == [
        ("between", 2, 2), ("between", 5, 5), ("head", 1, 1), ("method", 2, 3), ("method", 5, 7),
        ("whole-class", 1, 7)]
    assert _lost(root, rows["h-no3"]) == {}


def test_edge_bracket_only_runs_get_their_own_pieces(tmp_path):
    """Break: bracket-only runs skipped (as mirror._tails skips them) or merged into a neighbour. In panel.js the
    lone `;` (5) and the class's closing brace (10) are their own between pieces; in first.ts the empty block at
    lines 1-2 is a sweep piece named after the file, apart from the `export function` line (4)."""
    root = _repo(tmp_path, {
        "panel.js": (
            "class Panel {\n"                                                # 1
            "  show() {\n"                                                   # 2
            '    return "show the panel with its full content now";\n'      # 3
            "  }\n"                                                          # 4
            "  ;\n"                                                          # 5
            "\n"                                                             # 6
            "  hide() {\n"                                                   # 7
            '    return "hide the panel and keep its content as is";\n'     # 8
            "  }\n"                                                          # 9
            "}\n"),                                                          # 10
        "first.ts": (
            "{\n"                                                                          # 1
            "}\n"                                                                          # 2
            "\n"                                                                           # 3
            "export function describeTheWidgetInDetail(w: string): string { return w; }\n")})  # 4
    rows = _rows(root)
    assert _pieces(rows["h"], "panel.js") == [
        ("between", 2, 2), ("between", 5, 5), ("between", 7, 7), ("between", 10, 10), ("head", 1, 1),
        ("method", 2, 4), ("method", 7, 9), ("whole-class", 1, 10)]
    assert _pieces(rows["h"], "first.ts") == [("sweep", 1, 2), ("sweep", 4, 4), ("unit", 4, 4)]
    sweep = {u["start_line"]: u["name"] for u in rows["h"]["units"] if u["kind"] == "sweep"}
    assert sweep == {1: "first.ts", 4: "describeTheWidgetInDetail"}
    assert _lost(root, rows["h-no3"]) == {}


def test_edge_one_line_constant_under_the_floor_is_kept(tmp_path):
    """Break: the app's 50-character floor applied to sweep pieces. `export const LIMIT = 5;` is 23 characters, so
    row g drops it (min-chars); the function's text starts at `function`, so its line 3 is a line-mismatch."""
    root = _repo(tmp_path, {"limits.ts": (
        "export const LIMIT = 5;\n"                                         # 1
        "\n"                                                                # 2
        "export function clampTheValueToTheLimit(v: number): number {\n"    # 3
        "  return Math.min(v, LIMIT);\n"                                    # 4
        "}\n")})                                                            # 5
    rows = _rows(root)
    assert _lost(root, rows["g"]) == {"line-mismatch": [("limits.ts", 3)], "min-chars": [("limits.ts", 1)]}
    assert _pieces(rows["h"], "limits.ts") == [("sweep", 1, 1), ("sweep", 3, 3), ("unit", 3, 5)]
    assert _lost(root, rows["h"]) == {}


def test_edge_file_over_50000_bytes_is_walked_and_windowed(tmp_path):
    """Break: the 50,000-byte skip back on, or the gate not taking the name header off a second window. Line 2 is
    17,000 words, far past 512 tokens, so the line windows are (1, 1) and (2, 2), the second led by its header."""
    source = 'def big():\n    return "' + "ab " * 17000 + '"\n'
    assert len(source.encode()) > 50_000
    root = _repo(tmp_path, {"big.py": source})
    rows = _rows(root)
    assert rows["g"]["walked"] == ["big.py"]
    assert sorted((c["start_line"], c["end_line"]) for c in rows["g"]["chunks"]) == [(1, 1), (2, 2)]
    assert _lost(root, rows["g"]) == {}


def test_bad_line_held_only_by_the_unit_text_field_counts_as_lost(tmp_path):
    """Break: the gate reading the unit's whole-line `text` field instead of the final text. The arrow's final
    text runs from `(total) =>` to `}`, so line 1 and line 3 (`};`) are not held, though the unit's text holds both."""
    root = _repo(tmp_path, {"price.js": (
        "export const formatTheTotalPrice = (total) => {\n"       # 1
        '  return "the total price is " + total.toFixed(2);\n'   # 2
        "};\n")})                                                 # 3
    rows = _rows(root)
    unit = [u for u in rows["g"]["units"] if u["file"] == "price.js"]
    assert [(u["start_line"], u["end_line"]) for u in unit] == [(1, 3)]
    assert _lost(root, rows["g"]) == {"line-mismatch": [("price.js", 1), ("price.js", 3)]}
    assert _pieces(rows["h"], "price.js") == [("sweep", 1, 1), ("sweep", 3, 3), ("unit", 1, 3)]
    assert _lost(root, rows["h"]) == {}


def test_bad_form_feed_line_separator_and_lone_cr_keep_piece_lines_equal_to_source_lines(tmp_path):
    """Break: a line splitter other than read-then-split("\\n") in the gate or sweep. The file has no definition, so
    the app's fallback cuts it with splitlines(), which also breaks at \\x0c and \\u2028: its one piece (1-6) holds
    no line whole. The lone \\r is a line break once read (universal newlines), giving four source lines."""
    raw = ('first = "one"  # a form\x0cfeed sits inside this line\n'
           'second = "two"  # a line separator sits inside this line\n'
           'third = "three"\rfourth = "four"\n').encode("utf-8")
    root = _repo(tmp_path, {"odd.py": raw})
    rows = _rows(root)
    assert _pieces(rows["g"], "odd.py") == [("unit", 1, 6)]
    assert _lost(root, rows["g"]) == {"line-mismatch": [("odd.py", n) for n in (1, 2, 3, 4)]}
    assert _pieces(rows["h"], "odd.py") == [("sweep", 1, 4), ("unit", 1, 6)]
    sweep = [c["text"] for c in rows["h"]["chunks"] if c["kind"] == "sweep"]
    assert sweep == ['first = "one"  # a form\x0cfeed sits inside this line\n'
                     'second = "two"  # a line separator sits inside this line\n'
                     'third = "three"\n'
                     'fourth = "four"']
    assert _lost(root, rows["h"]) == {}


def test_bad_syntax_error_file_is_covered_by_the_sweep(tmp_path):
    """Break: the sweep skipping files the app chunked to nothing. The file is 23 characters, under the floor
    whatever tree-sitter recovers, so row g holds neither line (min-chars); row h sweeps 1-2, named after the file."""
    root = _repo(tmp_path, {"broken.py": "def broken(:\n    pass\n"})
    rows = _rows(root)
    assert _lost(root, rows["g"]) == {"min-chars": [("broken.py", 1), ("broken.py", 2)]}
    assert [(u["kind"], u["start_line"], u["end_line"], u["name"]) for u in rows["h"]["units"]] == [
        ("sweep", 1, 2, "broken.py")]
    assert _lost(root, rows["h"]) == {}


def test_bad_untracked_file_never_enters_and_empty_file_counts_zero(tmp_path):
    """Break: the file list taken from the walk or the disk instead of git ls-files, or an empty file counted.
    scratch.py is untracked; empty.py has 0 lines; .tools/run.py sits under a dot folder the walker prunes inline
    (walker.py:152), so it is added outside the walker. Denominator: app.py 2 + run.py 2 = 4 lines."""
    root = _repo(tmp_path, {
        "app.py": "def serve_the_application_forever(port):\n    return port + 8000\n",
        "empty.py": "",
        ".tools/run.py": "def run_the_release_tool_once(version):\n    return version + 1\n"},
        untracked={"scratch.py": "def scratch_work_that_is_not_tracked():\n    return 0\n"})
    assert C.code_files(root) == [".tools/run.py", "app.py", "empty.py"]
    rows = _rows(root)
    assert (rows["g"]["walked"], rows["g"]["added"]) == (["app.py"], [".tools/run.py"])
    report = C.gate(root, rows["g"], OFFSETS)
    assert {k: report[k] for k in ("code_files", "walked", "added", "nonblank", "covered")} == {
        "code_files": 3, "walked": 1, "added": 1, "nonblank": 4, "covered": 4}
    assert sorted({u["file"] for u in rows["h"]["units"]}) == [".tools/run.py", "app.py"]
