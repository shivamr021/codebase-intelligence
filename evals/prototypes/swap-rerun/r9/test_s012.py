"""R9 S01 tests (.venv-app): seams T, V (middle); T (edge); B (bad). Each test names the break it catches.
Expectations are hand-worked literals; the real saved run files are read only, never written. jina is reached
only through engine's `start` and `scorecache.ScoreCache`, both tripwired where a test says so."""
import importlib.util
import os
import re
import sys

import pytest

sys.dont_write_bytecode = True
import s012  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
BANNED = r"\b(keep|keeps|kept|drop|dropped|adopt|winner)\b"


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except s012.Blocked as err:
        return str(err)
    return "no refusal"


@pytest.fixture(autouse=True)
def no_real_claude(tmp_path_factory, monkeypatch):
    """Safety net, asserts nothing: every test runs with a `claude` first on PATH that exits 1, so no bug or mutant
    can reach the owner's real CLI and subscription (tests that need a marker put their own script before it)."""
    folder = tmp_path_factory.mktemp("fake-claude-bin")
    (folder / "claude").write_text("#!/bin/sh\nexit 1\n")
    (folder / "claude").chmod(0o755)
    monkeypatch.setenv("PATH", f"{folder}:{os.environ['PATH']}")


def _collapse_top():
    spec = importlib.util.spec_from_file_location("s012_test_collapse", os.path.join(LAB, "swap-rerun/fixplan/collapse.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.collapse_top


def _e(pid, start, end, read_end=None, file="a/b.py"):
    return {"id": pid, "repo": "r", "file": file, "name": pid, "unit_start": start, "start_line": start,
            "end_line": end, "read_end_line": end if read_end is None else read_end}


def _ids(kept):
    return [e.get("id") for e in kept] if isinstance(kept, list) else kept


def _const(value):
    return lambda scores: value


# --- middle -----------------------------------------------------------------------------------------------------------

def test_near_tie_puts_the_longer_overlapping_piece_in_the_higher_ones_slot_and_rule_off_equals_collapse_top():
    """Break (T): today's rule changed for a non-tie (B at 0.0 swapped in), the shorter piece kept (B 12-15, or B whose
    read_end_line 18 makes it 9 lines read), the swap appended instead of taking A's slot (X between), A still checked
    after B replaced it (the chain would stop at B), or the rule-off path differing from collapse.collapse_top. Hand
    lists in one file a/b.py; scores binary-exact."""
    A, B, C = _e("A", 10, 20), _e("B", 10, 40), _e("C", 50, 60)
    X = _e("X", 1, 5, file="a/x.py")
    s = {"A": 0.5, "B": 0.375, "C": 0.25}
    lists = {"tie": ([A, B, C], s, 0.125), "shorter": ([A, _e("B", 12, 15), C], s, 0.125),
             "read-shorter": ([A, _e("B", 10, 40, read_end=18), C], s, 0.125),
             "far": ([A, C, B], dict(s, B=0.0), 0.125),
             "slot": ([A, X, B], {"A": 0.5, "X": 0.4375, "B": 0.375}, 0.125),
             "chain": ([A, _e("B", 10, 40), _e("D", 10, 60)], {"A": 0.5, "B": 0.4375, "D": 0.375}, 0.0625),
             "chain-cut": ([A, _e("B", 10, 40), _e("D", 10, 60)], {"A": 0.5, "B": 0.4375, "D": 0.3125}, 0.0625)}
    on = {name: _ids(s012.collapse_near(r, sc, _const(b))) for name, (r, sc, b) in lists.items()}
    off = {name: _ids(s012.collapse_near(r, sc, _const(b), on=False)) for name, (r, sc, b) in lists.items()}
    top = {name: _ids(_collapse_top()(r)) for name, (r, _, _) in lists.items()}
    assert on == {"tie": ["B", "C"], "shorter": ["A", "C"], "read-shorter": ["A", "C"], "far": ["A", "C"],
                  "slot": ["B", "X"], "chain": ["D"], "chain-cut": ["B"]}
    assert (off, top["tie"]) == (top, ["A", "C"])


def _row(hit, rank=None, scores=(0.5, 0.25)):
    return {"hit5": hit, "first_hit_rank": rank, "scores": list(scores)}


BASE = {"m1": _row(False), "m2": _row(False), "m3": _row(False), "n1": _row(True, 2), "n2": _row(True, 3),
        "n3": _row(True, 4)}
NEAR = ["n1", "n2", "n3"]


def _stage(hits):
    return {q: _row(True, 1) if q in hits else _row(False) for q in BASE}


def _verdict(v):
    return tuple(v.get(k) for k in ("fixes", "losses", "near_lost", "clause1", "clause2", "screen", "decision"))


def test_screen_counts_fixes_and_losses_against_the_base_and_the_near_miss_bar_1():
    """Break (V): fix and loss swapped, `>=` for `fixes > losses` (2 vs 2 and 0 vs 0 would hold), the near-miss bar 2
    (3 > 2 with 2 near-misses lost would carry), a base hit that H missed (m4, a carried stage 1) counted as a
    near-miss loss, run 2's hit5 ignored (flips not passed: a run-2 hit5 change must refuse with the
    `(nondeterminism)` text), or judgement words in the text. Hand rows: base misses m1-m3, near-miss hits n1-n3
    (the brief's worked example)."""
    cases = {"carry": _stage({"m1", "m2", "n2", "n3"}), "tie": _stage({"m1", "m2", "n3"}),
             "two-near": _stage({"m1", "m2", "m3", "n3"}), "none": _stage({"n1", "n2", "n3"})}
    got = {name: _verdict(s012.screen(BASE, rows, dict(rows), NEAR)) for name, rows in cases.items()}
    assert got == {
        "carry": (["m1", "m2"], ["n1"], ["n1"], "holds", "holds", "carry-forward", "owner"),
        "tie": (["m1", "m2"], ["n1", "n2"], ["n1", "n2"], "fails", "fails", "not-carried", "owner"),
        "two-near": (["m1", "m2", "m3"], ["n1", "n2"], ["n1", "n2"], "holds", "fails", "not-carried", "owner"),
        "none": ([], [], [], "fails", "holds", "not-carried", "owner")}
    base4 = dict(BASE, m4=_row(True, 1))
    stage4 = dict(_stage({"m1", "m2", "n1", "n2", "n3"}), m4=_row(False))
    v4 = s012.screen(base4, stage4, dict(stage4), NEAR)
    assert _verdict(v4) == (["m1", "m2"], ["m4"], [], "holds", "holds", "carry-forward", "owner")
    one = cases["carry"]
    two = dict(one, m1=_row(False))
    flipped = _refusal(s012.screen, BASE, one, two, NEAR)
    text = "\n".join(str(s012.screen(BASE, rows, dict(rows), NEAR).get("text")) for rows in cases.values())
    assert (flipped.split(" ")[0], "decision: owner" in text, "screen: carry-forward" in text,
            re.findall(BANNED, text, re.IGNORECASE)) == ("(nondeterminism)", True, True, [])


# --- edges ------------------------------------------------------------------------------------------------------------

def test_the_near_tie_bound_is_inclusive_comes_from_all_50_scores_and_never_swaps_two_overlaps_or_after_5_kept():
    """Break (T edge): `<` for `<=` at d == bound (0.125 vs 0.125 must swap), a d past the bound swapped (0.1875), the
    bound taken from the kept top 5 or the ranked top only (the min -2.0 sits at fused position 49), `(max-min)/k` or
    another fraction, a swap when p overlaps 2 kept pieces (both near-tied, p longer: still dropped), or a swap after 5
    kept (the 6th piece is never looked at)."""
    A, B, C = _e("A", 10, 20), _e("B", 10, 40), _e("C", 30, 40)
    at = _ids(s012.collapse_near([A, B], {"A": 0.5, "B": 0.375}, _const(0.125)))
    past = _ids(s012.collapse_near([A, B], {"A": 0.5, "B": 0.3125}, _const(0.125)))
    two = _ids(s012.collapse_near([A, C, _e("P", 10, 40)], {"A": 0.5, "C": 0.4375, "P": 0.375}, _const(0.125)))
    five = [_e(f"F{i}", 10, 20, file=f"a/f{i}.py") for i in range(1, 6)] + [_e("G", 10, 40, file="a/f5.py")]
    sc5 = {"F1": 0.5, "F2": 0.4375, "F3": 0.375, "F4": 0.3125, "F5": 0.25, "G": 0.25}
    full = _ids(s012.collapse_near(five, sc5, _const(0.125)))
    fifty = [0.5] + [0.0] * 48 + [-2.0]
    fifty_b = [0.5] + [0.0] * 48 + [-1.5]
    bounds = (s012.bound_of(fifty), s012.bound_of(fifty_b), s012.bound_of(list(reversed(fifty))))
    tail = [_e(f"Z{i}", 1, 2, file=f"z/{i}.py") for i in range(48)]
    ranked = [A, B] + tail[1:] + tail[:1]  # sorted: A, B, Z1-Z47 at 0.0, Z0 last
    by_score = dict({"A": 0.5, "B": 0.375, "Z0": -2.0}, **{f"Z{i}": 0.0 for i in range(1, 48)})
    from_range = _ids(s012.collapse_near(ranked, by_score, s012.bound_of))
    narrow = _ids(s012.collapse_near(ranked, dict(by_score, Z0=-1.5), s012.bound_of))
    assert (at, past, two, full) == (["B"], ["A"], ["A", "C"], ["F1", "F2", "F3", "F4", "F5"])
    assert (bounds, from_range, narrow) == (
        (0.125, 0.1, 0.125), ["B", "Z1", "Z2", "Z3", "Z4"], ["A", "Z1", "Z2", "Z3", "Z4"])


def _tree(root):
    out = []
    for folder, dirs, files in os.walk(root):
        out += [os.path.relpath(os.path.join(folder, n), root) for n in dirs + files]
    return sorted(out)


class TripwireHit(Exception):
    """Raised by a tripwire: `engine.start` or `engine.scorecache.ScoreCache` was reached."""


@pytest.fixture
def tripwires(monkeypatch):
    """`engine.start` (engine.py:102) and `engine.scorecache.ScoreCache` (engine.py:198) replaced by tripwires that
    record their name and raise TripwireHit; `engine` is the module coverage.py:17 imports by name, so every route of
    s012 to E.start or ScoreCache reaches these. Returns the list of names hit."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine
    hits = []

    def trip(name):
        def wire(*args, **kwargs):
            hits.append(name)
            raise TripwireHit(name)
        return wire
    monkeypatch.setattr(engine, "start", trip("E.start"))
    monkeypatch.setattr(engine.scorecache, "ScoreCache", trip("ScoreCache"))
    return hits


def _main(argv):
    """(rc, tripwire name or None): main's return code, or the tripwire that stopped it."""
    try:
        return s012.main(argv), None
    except TripwireHit as err:
        return None, str(err)


# --- bad --------------------------------------------------------------------------------------------------------------

STEP_ARGS = {"freeze": [], "parity": [], "stage1": ["--n", "1"], "screen": ["--stage", "1"], "report": []}


def test_every_step_refuses_a_run_or_cache_inside_h_n_or_the_r10_base_before_any_open(tmp_path, capsys, monkeypatch,
                                                                                       tripwires):
    """Break (B): a --run inside H, the fixed-index run (N) or the r10-base run (a new subfolder, the folder itself,
    its run-1/) accepted by any step, or refused only after an open (a folder or file made under tmp), E.start, a
    ScoreCache open (tripwires). H_RUN, SOURCE_RUN and R10_BASE are
    monkeypatched to tmp copies, so a broken build can write only into tmp."""
    roots = {name: tmp_path / name for name in ("h", "n", "r10")}
    for root in roots.values():
        (root / "run-1").mkdir(parents=True)
        (root / "run-1" / "result.json").write_text("{}\n")
        (root / "run-1" / "jina-cache.jsonl").write_text('{"settings": {}}\n')
    monkeypatch.setattr(s012, "H_RUN", str(roots["h"]))
    monkeypatch.setattr(s012, "SOURCE_RUN", str(roots["n"]))
    monkeypatch.setattr(s012, "R10_BASE", str(roots["r10"]))
    monkeypatch.setattr(s012, "RUNS", str(tmp_path))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    before = _tree(tmp_path)
    got = []
    for step, extra in STEP_ARGS.items():
        for root in roots.values():
            for run in (root / "x", root, root / "run-1"):
                rc, trip = _main([step, "--run", str(run)] + extra)
                got.append((step, rc, trip, capsys.readouterr().out.split(" ")[0:2]))
    assert got == [(step, 2, None, ["BLOCKED", "out-inside"]) for step in STEP_ARGS for _ in range(9)]
    assert (_tree(tmp_path), tripwires) == (before, [])
