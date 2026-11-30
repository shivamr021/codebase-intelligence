"""Lane RT-C: red tests for `collapse_top(ranked, k=5)` (QAD19 fix 3, PF A4): walk the top 50 reranked pieces, drop any
piece overlapping a higher kept piece in the same repo and file (two-way line overlap on start_line..read_end_line),
and score the first 5 kept. Literal ranked lists, hand-worked expectations, no mocks.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_collapse.py"""
import importlib.util
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lab_retrieval", os.path.join(HERE, "..", "..", "shared", "retrieval.py"))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)


@pytest.fixture
def collapse_top():
    """The NEW module, loaded by path inside the fixture so its absence fails each test, not collection."""
    path = os.path.join(HERE, "collapse.py")
    if not os.path.exists(path):
        def absent(*_a, **_kw):
            pytest.fail(f"NEW module absent: {path}")
        return absent
    spec = importlib.util.spec_from_file_location("fixplan_collapse", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fixplan_collapse"] = mod
    spec.loader.exec_module(mod)
    return mod.collapse_top


def _p(pid, file, start, read_end, repo="excalidraw", end=None):
    """One ranked entry in the saved shape (`retrieval.compact` keys); end_line defaults to read_end_line."""
    return {"id": pid, "repo": repo, "file": file, "name": pid, "unit_start": start, "start_line": start,
            "end_line": read_end if end is None else end, "read_end_line": read_end}


# One class in src/shape.py: whole-class piece 1-40, its head 1-6, its method `area` 10-20.
WHOLE = _p("whole", "src/shape.py", 1, 40)
HEAD = _p("head", "src/shape.py", 1, 6)
AREA = _p("area", "src/shape.py", 10, 20)
OTHER = _p("other", "src/other.py", 1, 9)


@pytest.mark.parametrize("ranked, want", [
    ([WHOLE, HEAD, AREA, OTHER], ["whole", "other"]),  # whole-class first swallows head and method
    ([AREA, WHOLE, OTHER], ["area", "other"]),          # method above its own whole-class: whole-class drops
    ([HEAD, WHOLE, OTHER], ["head", "other"]),          # head above its whole-class: whole-class drops
])
def test_collapse_one_class_keeps_only_first_ranked(collapse_top, ranked, want):
    """Row 29. Break: no collapse, or one-way containment (r2collapse.py:8) keeping a whole-class under its method."""
    assert [e["id"] for e in collapse_top(ranked)] == want


# Sibling methods of that class: `area` 10-20, `perimeter` 21-30 (touches area, no shared line), `scale` 32-38.
PERIM = _p("perimeter", "src/shape.py", 21, 30)
SCALE = _p("scale", "src/shape.py", 32, 38)


@pytest.mark.parametrize("ranked, want", [
    ([AREA, SCALE, WHOLE], ["area", "scale"]),                   # gap between siblings; whole-class under them drops
    ([PERIM, AREA, WHOLE, OTHER], ["perimeter", "area", "other"]),  # adjacent siblings (20 then 21) share no line
    ([SCALE, AREA, PERIM, HEAD, WHOLE], ["scale", "area", "perimeter", "head"]),
])
def test_collapse_sibling_methods_both_stay(collapse_top, ranked, want):
    """Row 30. Break: collapse keyed on file or class alone, or an off-by-one that treats 20|21 as overlapping."""
    assert [e["id"] for e in collapse_top(ranked)] == want


@pytest.mark.parametrize("ranked, want", [
    # same basename, different folders; a second src/a.py piece inside 1-10 drops
    ([_p("src-a", "src/a.py", 1, 10), _p("lib-a", "lib/a.py", 1, 10), _p("src-a-in", "src/a.py", 5, 8)],
     ["src-a", "lib-a"]),
    ([_p("x", "src/x.ts", 3, 12), _p("y", "src/y.ts", 3, 12), _p("y-in", "src/y.ts", 5, 9), _p("x-in", "src/x.ts", 4, 4)],
     ["x", "y"]),
])
def test_collapse_same_lines_in_different_files_both_stay(collapse_top, ranked, want):
    """Row 31. Break: overlap judged on lines without the file key, or on the basename instead of the full path."""
    assert [e["id"] for e in collapse_top(ranked)] == want


F, G = "src/f.py", "src/g.py"


@pytest.mark.parametrize("ranked, want", [
    ([_p("k", F, 10, 20), _p("tail", F, 20, 30), _p("g", G, 1, 5)], ["k", "g"]),   # later starts on kept's last line
    ([_p("k", F, 10, 20), _p("lead", F, 1, 10), _p("g", G, 1, 5)], ["k", "g"]),    # later ends on kept's first line
    ([_p("k", F, 7, 7), _p("same", F, 7, 7), _p("next", F, 8, 8)], ["k", "next"]),  # one-line pieces
    # the read lines decide: kept read 10-19 of a unit ending at 40; line 19 overlaps, line 20 does not
    ([_p("k", F, 10, 19, end=40), _p("on19", F, 19, 25), _p("from20", F, 20, 25)], ["k", "from20"]),
])
def test_collapse_one_line_overlap_counts(collapse_top, ranked, want):
    """Row 32. Break: strict `<` instead of `<=` at either end, or overlap read on end_line instead of read_end_line."""
    assert [e["id"] for e in collapse_top(ranked)] == want


IDX = "src/index.ts"


@pytest.mark.parametrize("ranked, want", [
    ([_p("ex", IDX, 1, 10), _p("zod", IDX, 1, 10, repo="zod"), _p("ex-in", IDX, 5, 8)], ["ex", "zod"]),
    ([_p("zod", IDX, 1, 30, repo="zod"), _p("ex", IDX, 10, 12), _p("zod-30", IDX, 30, 31, repo="zod"),
      _p("ex-12", IDX, 12, 14)], ["zod", "ex"]),
])
def test_collapse_same_path_in_two_repos_stays_twice(collapse_top, ranked, want):
    """Row 33. Break: the L7 rule as written (r2collapse.py:9) keys on file only, so another repo's piece drops."""
    assert [e["id"] for e in collapse_top(ranked)] == want


# 50 ranked: whole F 1-100, G 1-10, then 47 F windows inside 1-100 (ranks 3-49), and H 1-4 at rank 50.
FIFTY = ([_p("whole-f", F, 1, 100), _p("g", G, 1, 10)] + [_p(f"f{i}", F, i, i + 2) for i in range(3, 50)]
         + [_p("h", "src/h.py", 1, 4)])
SAME50 = [_p(f"dup{i}", F, 1, 10) for i in range(1, 51)]
SIX = [_p("a", "a.py", 1, 5), _p("a-in", "a.py", 2, 3)] + [_p(n, f"{n}.py", 1, 5) for n in "bcdef"]


@pytest.mark.parametrize("ranked, want", [
    (FIFTY, ["whole-f", "g", "h"]),       # 3 survivors; the last one sits at rank 50
    (SAME50, ["dup1"]),                   # 50 copies of one piece
    (SIX, ["a", "b", "c", "d", "e"]),     # 6 survivors: capped at 5, never more
])
def test_collapse_fewer_than_5_survivors_gives_shorter_list(collapse_top, ranked, want):
    """Row 34. Break: padding back to 5 with dropped pieces, a walk shorter than 50, or no cap at k=5."""
    assert len(ranked) in (50, 7)
    assert [e["id"] for e in collapse_top(ranked)] == want


GOLD = {"id": "q1", "repo": "excalidraw", "file": F, "start_line": 30, "end_line": 35}


@pytest.mark.parametrize("ranked, raw_rank, want", [
    # kept miss F 10-25 overlaps the gold piece F 20-40 on 20-25
    ([_p("miss", F, 10, 25), _p("gold", F, 20, 40), _p("g", G, 1, 5)], 2, ["miss", "g"]),
    # kept method miss F 40-60 sits above the whole-class F 1-60 that holds the gold span
    ([_p("method", F, 40, 60), _p("g", G, 1, 5), _p("whole", F, 1, 60), _p("h", "src/h.py", 1, 4)], 3,
     ["method", "g", "h"]),
])
def test_collapse_gold_under_kept_overlapping_miss_is_a_miss(collapse_top, ranked, raw_rank, want):
    """Row 35. Break: collapse that keeps or swaps in the wider/later piece (or containment), turning the miss into a hit."""
    assert R.first_hit_rank(GOLD, ranked, k=5, hit=R.span_hit) == raw_rank
    out = collapse_top(ranked)
    assert [e["id"] for e in out] == want
    assert R.first_hit_rank(GOLD, out, k=5, hit=R.span_hit) is None


def _no_read_end(pid, file, start, end):
    """A ranked entry with end_line but no read_end_line (a list never passed through attach_read_end)."""
    return {k: v for k, v in _p(pid, file, start, end).items() if k != "read_end_line"}


@pytest.mark.parametrize("ranked", [
    [_no_read_end("lone", F, 1, 10)],                                                  # nothing to compare it with
    [_p("ok", F, 1, 10), _no_read_end("bad", G, 1, 10), _p("ok2", "src/h.py", 1, 4)],  # other file: no overlap check
    [_p("ok", F, 1, 10), _no_read_end("bad", F, 5, 30)],                               # same file
])
def test_collapse_missing_read_end_line_raises(collapse_top, ranked):
    """Row 36. Break: falling back to end_line (or skipping the entry), which silently changes what is scored."""
    with pytest.raises((KeyError, ValueError), match="read_end_line"):
        collapse_top(ranked)
