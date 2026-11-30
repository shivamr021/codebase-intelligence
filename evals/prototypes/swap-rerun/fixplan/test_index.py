"""Lane RT-I: red tests for P3, the whole-line index and gate (seam S-IDX: `index.py` `build_row_n(root)`, row N's pieces;
`gate_n(root, pieces)`). Real files in a temp git repo, app chunker via mirror.py, no mocks; lines worked out by hand.
Contract read here: a piece is a dict as coverage.py's row h chunks (`file`, `name`, `kind`, `start_line`, `end_line`,
`text`); `gate_n` returns coverage.gate's keys. Free-line pieces (kind between, sweep) "off" = dropped before `gate_n`.
Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_index.py"""
import importlib.util
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "index.py")
_spec = importlib.util.spec_from_file_location("lane_coverage", os.path.join(HERE, "..", "coverage", "coverage.py"))
C = importlib.util.module_from_spec(_spec)
sys.modules["lane_coverage"] = C
_spec.loader.exec_module(C)
COUNT, OFFSETS = C.E.counter(), C.R.pinned_offsets()
FREE = ("between", "sweep")


class _Missing:  # the unbuilt module: each use fails the test (not errors) and names what is missing
    def __getattr__(self, name):
        pytest.fail(f"S-IDX not built: {INDEX} has no {name}", pytrace=False)


@pytest.fixture
def ix():
    if not os.path.isfile(INDEX):
        return _Missing()
    spec = importlib.util.spec_from_file_location("lane_index", INDEX)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lane_index"] = mod
    spec.loader.exec_module(mod)
    return mod


def _repo(tmp_path, files):
    for rel, source in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes(source.encode("utf-8") if isinstance(source, str) else source)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "--", *files], check=True)
    return str(tmp_path)


def _lost(report):
    return {cause: sorted(map(tuple, lines)) for cause, lines in report["lost_lines"].items() if lines}


def _rows(pieces, rel):
    """(line number, row) for every row of rel's pieces' final text, name header off."""
    out = []
    for p in (p for p in pieces if p["file"] == rel):
        text = p["text"].split("\n")
        text = text[text[0] == C.R.name_header(p["file"], p["name"]):]  # drop the name header row when present
        out += [(p["start_line"] + k, row) for k, row in enumerate(text)]
    return out


def _starts_whole(ix, tmp_path, rel, source, starts):
    """With free-line pieces off: 0 line-mismatch, and each start line is a whole row of a piece at that line."""
    root = _repo(tmp_path, {rel: source})
    pieces = [p for p in ix.build_row_n(root) if p["kind"] not in FREE]
    assert _lost(ix.gate_n(root, pieces)).get("line-mismatch", []) == []
    assert {n: (n, line) in _rows(pieces, rel) for n, line in starts.items()} == dict.fromkeys(starts, True)


# (file, source, {line number: the source line, by hand}); row h's app text starts these lines mid-line.
STARTS = {
    "export-class": ("src/box.ts", (
        "export class Box {\n"                                   # 1
        "  open(lid: string): string {\n"                        # 2
        '    return "opening the box by lifting its " + lid;\n'  # 3
        "  }\n"                                                  # 4
        '  label = "a plain cardboard box";\n'                   # 5
        "}\n"), {1: "export class Box {"}),                      # 6
    "export-default-class": ("src/view.js", (
        "export default class View {\n"                          # 1
        "  draw() {\n"                                           # 2
        '    return "draw the view with every one of its parts";\n'  # 3
        "  }\n}\n"), {1: "export default class View {"}),        # 4, 5
    "indented-def": ("compat.py", (
        "import sys\n\n"                                                # 1, 2
        "if sys.version_info >= (3, 8):\n"                              # 3
        "    def load_the_metadata_for_this_package(name):\n"           # 4
        "        return importlib.metadata.version(name)\n"             # 5
        "else:\n"                                                       # 6
        "    def load_the_metadata_for_this_package(name):\n"           # 7
        "        return pkg_resources.get_distribution(name).version\n"),  # 8
        dict.fromkeys((4, 7), "    def load_the_metadata_for_this_package(name):")),
}


@pytest.mark.parametrize("case", sorted(STARTS))
def test_lines_export_class_and_indented_def_starts_are_whole_lines(ix, tmp_path, case):
    """Row 22. Break: the piece text sliced from node.start_byte (chunker.py:253), which drops `export ` and the
    indent, so with free-line pieces off the start line is held by no piece (row h: line-mismatch at these lines)."""
    _starts_whole(ix, tmp_path, *STARTS[case])


DECORATED = {
    "function-under-if": ("compat.py", (
        "import sys\n\n"                                                # 1, 2
        'if sys.platform == "win32":\n'                                 # 3
        "    @staticmethod\n"                                           # 4
        "    def open_the_console_window_for_windows(name):\n"          # 5
        '        return windows_console.open(name, mode="text")\n'), {4: "    @staticmethod"}),  # 6
    "function-under-except": ("cache.py", (
        "try:\n"                                                        # 1
        "    from functools import cache\n"                             # 2
        "except ImportError:\n"                                         # 3
        "    @functools.lru_cache(maxsize=None)\n"                      # 4
        "    def cache(function_to_wrap_with_the_cache):\n"             # 5
        "        return function_to_wrap_with_the_cache\n"), {4: "    @functools.lru_cache(maxsize=None)"}),  # 6
    "class-under-if": ("point.py", (
        "import sys\n\n"                                                # 1, 2
        "if sys.version_info >= (3, 10):\n"                             # 3
        "    @dataclass(slots=True)\n"                                  # 4
        "    class Point:\n"                                            # 5
        "        x_coordinate_of_the_point: float = 0.0\n"              # 6
        "        y_coordinate_of_the_point: float = 0.0\n"), {4: "    @dataclass(slots=True)"}),  # 7
}


@pytest.mark.parametrize("case", sorted(DECORATED))
def test_lines_decorator_start_is_a_whole_line(ix, tmp_path, case):
    """Row 23. Break: a decorated piece's text starting at the decorator's first byte, not its line's (row h's
    text begins `@...` without the indent), so with free-line pieces off line 4 is held by none (line-mismatch)."""
    _starts_whole(ix, tmp_path, *DECORATED[case])


ODD = ('first = "one"  # a form\x0cfeed sits inside this line\n'
       'second = "two"  # a plain line between the odd ones\n'
       'third = "three"\rfourth = "four"\n').encode("utf-8")
# By hand, read-then-split("\n") with universal newlines: \x0c stays inside line 1, the lone \r ends line 3.
ODD_LINES = ['first = "one"  # a form\x0cfeed sits inside this line', 'second = "two"  # a plain line between the odd ones',
             'third = "three"', 'fourth = "four"', ""]


def test_lines_form_feed_stays_inside_a_line_and_lone_cr_ends_one(ix, tmp_path):
    """Row 24. Break: a splitter other than read-then-split("\\n") (splitlines() cuts line 1 at \\x0c, as the app's
    fallback does), or the lone \\r kept inside line 3: some piece row then differs from its source line (B6)."""
    root = _repo(tmp_path, {"odd.py": ODD})
    pieces = ix.build_row_n(root)
    rows = _rows(pieces, "odd.py")
    assert [(n, row) for n, row in rows if n > len(ODD_LINES) or row != ODD_LINES[n - 1]] == []
    assert sorted({n for n, _ in rows if n <= 4}) == [1, 2, 3, 4]
    assert _lost(ix.gate_n(root, pieces)) == {}


LONG_REL = "pkg/settings/loaders/environment_variable_loader.py"  # with the name below: a 37-token name header


@pytest.mark.parametrize("body_lines, last", [(260, 262), (380, 382)])
def test_lines_unit_over_512_tokens_is_windowed_and_every_line_is_read(ix, tmp_path, body_lines, last):
    """Row 25. Break: the name header put on window 2+ after the splitter filled it to 512 tokens
    (retrieval.py:426-429), so the window's last lines sit past the model's read: row h has gap18 > 0 here."""
    root = _repo(tmp_path, {LONG_REL: "def load_every_environment_variable_into_the_settings_table(env):\n"
                            + "".join(f"    a{i} = {i}\n" for i in range(body_lines)) + "    return env\n"})
    pieces = [p for p in ix.build_row_n(root) if p["file"] == LONG_REL]
    unread = [(p["start_line"], p["end_line"]) for p in pieces if C.R.read_end_line(p, OFFSETS) < p["end_line"]]
    assert unread == []
    assert sorted({n for p in pieces for n in range(p["start_line"], p["end_line"] + 1)}) == list(range(1, last + 1))
    report = ix.gate_n(root, ix.build_row_n(root))
    assert (report["gap18"], _lost(report)) == (0, {})


def test_gate_flags_app_mid_line_text_as_line_mismatch_with_free_line_pieces_off(ix, tmp_path):
    """Row 26. Break: a gate that passes while wrong (no line-mismatch cause, held read from the unit's whole-line
    `text` field, a constant clean report). Row h's app texts start at the node, so each start line is held by none."""
    files = {rel: source for rel, source, _ in STARTS.values()}
    files.update({rel: source for rel, source, _ in (DECORATED["function-under-except"], DECORATED["class-under-if"])})
    root = _repo(tmp_path, files)
    app = [c for c in C.build_rows(root, "t", COUNT)["h"]["chunks"] if c["kind"] not in FREE]
    assert _lost(ix.gate_n(root, app)).get("line-mismatch") == [
        ("cache.py", 4), ("compat.py", 4), ("compat.py", 7), ("point.py", 4), ("src/box.ts", 1), ("src/view.js", 1)]


SHAPE = ("shapes.py", (
    "class Shape:\n"                                                  # 1
    '    """A shape with a name and an area that subclasses fill in."""\n\n'  # 2, 3
    "    def area(self):\n"                                           # 4
    "        return self.width * self.height * self.scale_factor\n\n"  # 5, 6
    '    kind = "flat"\n\n'                                           # 7, 8
    "    def describe(self):\n"                                       # 9
    '        return f"{self.kind} shape with area {self.area()}"\n'),  # 10
    [("head", 1, 2), ("method", 4, 5), ("method", 9, 10), ("whole-class", 1, 10)])
BOX = (STARTS["export-class"][0], STARTS["export-class"][1], [("head", 1, 1), ("method", 2, 4), ("whole-class", 1, 6)])


@pytest.mark.parametrize("rel, source, want", [SHAPE, BOX], ids=["python-class", "ts-export-class"])
def test_lines_row_n_keeps_head_method_whole_class_pieces(ix, tmp_path, rel, source, want):
    """Row 57 (declared guard). Break: row N dropping row h's part-3 whole-class piece (coverage.py:271), or its
    class_head cut, so a class is searchable only as a whole or only in parts (QAD19 rejects no whole-class piece)."""
    root = _repo(tmp_path, {rel: source})
    got = sorted((p["kind"], p["start_line"], p["end_line"]) for p in ix.build_row_n(root)
                 if p["file"] == rel and p["kind"] in ("head", "method", "whole-class"))
    assert got == want
