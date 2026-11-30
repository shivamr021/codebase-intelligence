"""R8 run H tests (.venv-app): seams H1, V (middle), H2, H3, V2 (edges), B, P, O, C (bad). Each test names the
break it catches. Expectations are hand-worked literals; the real saved run files are read only, never written."""
import copy
import hashlib
import json
import os
import re
import sys

import pytest

sys.dont_write_bytecode = True
import header_h  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(LAB, "shared/data/runs/20261125-022948-p4-r8-r10-base")
QDIR = os.path.join(LAB, "swap-rerun/questions")
MANIFEST = os.path.join(QDIR, "MANIFEST-r10.json")
MANIFEST_R9 = os.path.join(QDIR, "MANIFEST-r9.json")
PROTO = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes"
BRIEF = os.path.join(PROTO, "split-p4", "LANE-R8-H-N.md")
RULING = os.path.join(PROTO, "reports", "RULING-R8-H-N.md")


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except header_h.Blocked as err:
        return str(err)
    return "no refusal"


def _first(msg, n=1):
    return msg.split(" ")[:n] if n > 1 else msg.split(" ")[0]


def _counter(table):
    """A count at the tokenizer boundary, keyed by the exact text; an unlisted text fails the test loudly."""
    def count(text):
        if text not in table:
            raise AssertionError(f"count asked for an unlisted text {text!r}")
        return table[text]
    return count


def _no_split(*args, **kwargs):
    raise AssertionError(f"the splitter was called with {args!r}")


def _piece(file, name, start, end, text, unit, unit_start=None, kind="unit", **extra):
    return dict({"repo": "zod", "file": file, "name": name, "language": "python",
                 "unit_start": start if unit_start is None else unit_start, "kind": kind, "part": None, "unit": unit,
                 "start_line": start, "end_line": end, "text": text}, **extra)


def _log(log):
    return tuple(log.get(k) for k in ("pieces", "already", "headed", "crossing", "after"))


# --- middle -------------------------------------------------------------------------------------------------------

B_LINES = ["import os", "", "def f():", "    return 1", "", "def g():", "    a = 1", "    b = 2", "    c = 3",
           "    d = 4", "    e = 5", "    return a", "", "def h2():", "    pass"]


def test_every_piece_gets_its_own_name_header_once_and_window_2_stays_byte_equal():
    """Break (H1): window 1 or a whole unit left bare, the header added a second time to an already headed window 2,
    the header built from `app_name` (h2 would read `a/b.py :: anonymous`) or from another piece's name, no "\\n"
    after the header, `start_line`/`end_line` moved by the header, another field changed, the input list changed in
    place, or `mode="off"` not returning the input unchanged. File a/b.py, hand lines 1-15."""
    f = _piece("a/b.py", "f", 3, 4, "def f():\n    return 1", 0)
    g1 = _piece("a/b.py", "g", 6, 9, "def g():\n    a = 1\n    b = 2\n    c = 3", 1, kind="method")
    g2 = _piece("a/b.py", "g", 10, 12, "a/b.py :: g\n    d = 4\n    e = 5\n    return a", 1, unit_start=6,
                kind="method")
    h2 = _piece("a/b.py", "h2", 14, 15, "def h2():\n    pass", 2, app_name="anonymous")
    count = _counter({"def f():\n    return 1": 9, "a/b.py :: f\ndef f():\n    return 1": 15,
                      "def g():\n    a = 1\n    b = 2\n    c = 3": 20,
                      "a/b.py :: g\ndef g():\n    a = 1\n    b = 2\n    c = 3": 26,
                      "a/b.py :: g\n    d = 4\n    e = 5\n    return a": 22,
                      "def h2():\n    pass": 8, "a/b.py :: h2\ndef h2():\n    pass": 14})
    pieces = [f, g1, g2, h2]
    before = copy.deepcopy(pieces)
    out, log = header_h.header(pieces, {"a/b.py": B_LINES}.__getitem__, count, _no_split)
    assert out == [dict(f, text="a/b.py :: f\ndef f():\n    return 1"),
                   dict(g1, text="a/b.py :: g\ndef g():\n    a = 1\n    b = 2\n    c = 3"),
                   dict(g2, text="a/b.py :: g\n    d = 4\n    e = 5\n    return a"),
                   dict(h2, text="a/b.py :: h2\ndef h2():\n    pass")]
    assert (_log(log), pieces == before) == ((4, 1, 3, 0, 4), True)
    off, _ = header_h.header(pieces, {"a/b.py": B_LINES}.__getitem__, count, _no_split, mode="off")
    assert off == before


def _fx(lang, n, tag="F"):
    """n hand (id, language) pairs, ids never an answer-key artifact."""
    return [(f"{tag}-{lang}-{k}", lang) for k in range(n)]


SCORES = [float(i) for i in range(50)]


def _dev(fixes=(), losses=()):
    """(rows, run-1 rows, run-2 rows): each fix N miss -> H hit, each loss N hit -> H miss, plus one unchanged hit and
    one unchanged miss that must count as neither. Run 1 and run 2 hold H's hit5 and 50 equal scores."""
    rows = {"S-hit": {"language": "javascript", "n_hit5": True, "h_hit5": True},
            "S-miss": {"language": "python", "n_hit5": False, "h_hit5": False}}
    for qid, lang in fixes:
        rows[qid] = {"language": lang, "n_hit5": False, "h_hit5": True}
    for qid, lang in losses:
        rows[qid] = {"language": lang, "n_hit5": True, "h_hit5": False}
    one = {q: {"hit5": r["h_hit5"], "scores": list(SCORES)} for q, r in rows.items()}
    return rows, one, copy.deepcopy(one)


BANNED = r"\b(keep|kept|drop|dropped|adopt|winner)\b"


def _parts(v):
    return re.findall(r"^part (\d): (holds|fails)\b", v["text"], re.M)


def test_dev_verdict_follows_p_spread_and_run_2_and_part_3_uses_ns_bars():
    """Break (V): N and H hit5 swapped (8-1 becomes 1-8, part 1 fails), the run-2 rows not turned into flips (a
    score moved 0.00011 must fail part 4; 0.00009 holds), part 1 without fixes > losses (0-6 has p 0.03125), part 2
    with 1 language or a language with more losses than fixes, a language taken from anywhere but the row's own
    `language` (the javascript loss), part 3 with `>` (a tie passes) or bar 22 from baselines-r9.json instead of N's
    20/23/20, text out of step with the values, missing `decision: owner` or holding a decision word.
    Hand p (two-sided exact sign test): 8-1 -> 2*(1+9)/2^9 = 0.0390625; 7-1 -> 2*(1+8)/2^8 = 0.0703125;
    0-6 -> 2/2^6 = 0.03125."""
    eight = _fx("python", 5) + _fx("tsx", 3)
    a = header_h.verdict_dev(*_dev(eight, _fx("tsx", 1, "L")))
    b = header_h.verdict_dev(*_dev(_fx("python", 5) + _fx("tsx", 2), _fx("tsx", 1, "L")))
    c = header_h.verdict_dev(*_dev(_fx("tsx", 8), _fx("tsx", 1, "L")))
    d = header_h.verdict_dev(*_dev(eight, _fx("javascript", 1, "L")))
    moved = []
    for by in (0.00011, 0.00009):
        rows, one, two = _dev(eight, _fx("tsx", 1, "L"))
        two["F-python-0"]["scores"][37] += by
        moved.append(header_h.verdict_dev(rows, one, two))
    f = header_h.verdict_dev(*_dev((), _fx("python", 3, "L") + _fx("tsx", 3, "L")))
    assert [(v["part1"]["holds"], v["part1"]["p"], v["part2"]["holds"], v["part4"]["holds"]) for v in (a, b, c)] == [
        (True, 0.0390625, True, True), (False, 0.0703125, True, True), (True, 0.0390625, False, True)]
    assert (d["part1"]["holds"], d["part2"]["holds"], f["part1"]["holds"], f["part1"]["p"]) == (True, False, False,
                                                                                                0.03125)
    assert [v["part4"]["holds"] for v in moved] == [False, True]
    assert (_parts(a), _parts(b), _parts(moved[0])) == (
        [("1", "holds"), ("2", "holds"), ("4", "holds"), ("5", "holds")],
        [("1", "fails"), ("2", "holds"), ("4", "holds"), ("5", "holds")],
        [("1", "holds"), ("2", "holds"), ("4", "fails"), ("5", "holds")])
    assert ("decision: owner" in a["text"].splitlines(), re.findall(BANNED, a["text"] + b["text"], re.I)) == (True, [])
    tie = header_h.part3({"heldout": [20, 32], "github": [23, 33], "r10": [20, 40]})
    held = header_h.part3({"heldout": [19, 32], "github": [23, 33], "r10": [20, 40]})
    r10 = header_h.part3({"heldout": [20, 32], "github": [23, 33], "r10": [19, 40]})
    assert (tie["holds"], held["holds"], r10["holds"], re.findall(r"^part 3: (holds|fails)\b", held["text"], re.M)) == (
        True, False, False, ["fails"])


# --- edges --------------------------------------------------------------------------------------------------------

CAP_LINES = ["def big():", "    x = 1", "    y = 2", "    z = 3", "    w = 4", "    return x", "",
             "def edge():", "    q = 1", "    return q", "", "def total():", "    s = 1", "    return s", "",
             "LONG = 'aaaa'"]
BIG = "def big():\n    x = 1\n    y = 2\n    z = 3\n    w = 4\n    return x"
EDGE, TOTAL, LONG = "def edge():\n    q = 1\n    return q", "def total():\n    s = 1\n    return s", "LONG = 'aaaa'"
W1, W2 = "def big():\n    x = 1\n    y = 2", "    z = 3\n    w = 4\n    return x"
CAP_COUNT = {BIG: 500, "a/b.py :: big\n": 14, "a/b.py :: big\n" + BIG: 513,
             EDGE: 498, "a/b.py :: edge\n": 14, "a/b.py :: edge\n" + EDGE: 512,
             TOTAL: 500, "a/b.py :: total\n": 14, "a/b.py :: total\n" + TOTAL: 511,
             LONG: 600, "a/b.py :: LONG\n": 14, "a/b.py :: LONG\n" + LONG: 614,
             W2: 70, "a/b.py :: big\n" + W2: 77}


def _split_double(windows, calls, sizers):
    """The splitter boundary (`E.line_windows()`): records the factory call (sizer, overlap, language) and the cut
    call (source, start, end, limit), and returns the hand windows."""
    def factory(size, overlap, language):
        sizers.append(size)
        calls.append(("make", overlap, language))

        def cut(source, start, end, limit):
            calls.append(("cut", source, start, end, limit))
            return list(windows)
        return cut
    return factory


def test_a_unit_crossing_512_only_with_its_header_is_recut_with_the_header_and_the_cap_is_inclusive():
    """Break (H2): a crossing unit (count(text) 500, headed 513) kept whole; the cap `<` for `<=` (EDGE, headed 512,
    would be cut), 510 (EDGE and TOTAL cut) or 1024 (BIG kept); the headed count taken as count(head) + count(text)
    (TOTAL: 14 + 500 = 514 would be cut, its recount is 511); the splitter sized without the header (its sizer on W2
    must give 77, not 70), called with other lines, another limit, overlap or source; a re-cut window without the
    header, without `recut`, or with fields of another piece; a piece already over 512 in N (LONG, 600) re-cut
    instead of headed; a crossing unit that gives 1 window accepted (rule 6: `recut`)."""
    big = _piece("a/b.py", "big", 1, 6, BIG, 0)
    edge = _piece("a/b.py", "edge", 8, 10, EDGE, 1)
    total = _piece("a/b.py", "total", 12, 14, TOTAL, 2, kind="method")
    long = _piece("a/b.py", "LONG", 16, 16, LONG, 3, kind="sweep")
    calls, sizers = [], []
    split = _split_double([(1, 3, W1), (4, 6, W2)], calls, sizers)
    out, log = header_h.header([big, edge, total, long], {"a/b.py": CAP_LINES}.__getitem__, _counter(CAP_COUNT), split)
    assert out == [dict(big, start_line=1, end_line=3, text="a/b.py :: big\n" + W1, recut=[1, 6]),
                   dict(big, start_line=4, end_line=6, text="a/b.py :: big\n" + W2, recut=[1, 6]),
                   dict(edge, text="a/b.py :: edge\n" + EDGE), dict(total, text="a/b.py :: total\n" + TOTAL),
                   dict(long, text="a/b.py :: LONG\n" + LONG)]
    assert (calls, [s(W2) for s in sizers], _log(log)) == (
        [("make", 0, "python"), ("cut", "\n".join(CAP_LINES), 1, 6, 512)], [77], (4, 0, 4, 1, 5))
    one = _split_double([(1, 6, BIG)], [], [])
    assert _first(_refusal(header_h.header, [big], {"a/b.py": CAP_LINES}.__getitem__, _counter(CAP_COUNT),
                           one)) == "recut"


def test_an_already_headed_window_is_unchanged_and_each_piece_gets_its_own_files_header():
    """Break (H3): the "already headed" test made loose (a text starting with another piece's header, unit k's
    `a/b.py :: g`, taken as headed and left bare), a second header on an already headed window 2+, `start_line` or
    `end_line` moved, or a neighbour's file or name used (a/c.py :: m sits between two a/b.py pieces)."""
    w2 = _piece("a/b.py", "g", 10, 12, "a/b.py :: g\n    d = 4\n    e = 5\n    return a", 1, unit_start=6)
    k = _piece("a/b.py", "k", 20, 20, "a/b.py :: g\n    pass", 4)
    m = _piece("a/c.py", "m", 1, 2, "def m():\n    pass", 0)
    n = _piece("a/b.py", "n", 30, 31, "def n():\n    pass", 5)
    count = _counter({w2["text"]: 22, k["text"]: 9, "a/b.py :: k\n" + k["text"]: 15,
                      m["text"]: 6, "a/c.py :: m\n" + m["text"]: 12, n["text"]: 6, "a/b.py :: n\n" + n["text"]: 12})
    out, log = header_h.header([w2, k, m, n], lambda _file: [""] * 40, count, _no_split)
    assert out == [w2, dict(k, text="a/b.py :: k\na/b.py :: g\n    pass"), dict(m, text="a/c.py :: m\ndef m():\n    pass"),
                   dict(n, text="a/b.py :: n\ndef n():\n    pass")]
    assert (out[0]["text"].count("a/b.py :: g\n"), [(p["start_line"], p["end_line"]) for p in out], _log(log)) == (
        1, [(10, 12), (20, 20), (1, 2), (30, 31)], (4, 1, 3, 0, 4))


def test_answer_key_artifact_fixes_count_0_but_their_losses_count_and_the_label_needs_3_counted_fixes():
    """Break (V2): fixes on R4-tsx-14 or R5-python-02 counted (case 1 would be 7-0, p 0.015625, a pass), a loss on
    R5-python-02 discounted (case 2 would be 6-0, p 0.03125, a pass), or the `promising` label taken from raw fixes
    (case 4: 2 real + R4-tsx-14). Hand p: 5-0 -> 2/2^5 = 0.0625; 6-1 -> 2*(1+7)/2^7 = 0.125."""
    one = header_h.verdict_dev(*_dev(_fx("python", 3) + _fx("typescript", 2) + [("R4-tsx-14", "tsx"),
                                                                                ("R5-python-02", "python")]))
    two = header_h.verdict_dev(*_dev(_fx("python", 3) + _fx("tsx", 3), [("R5-python-02", "python")]))
    three = header_h.verdict_dev(*_dev(_fx("python", 2) + _fx("tsx", 1)))
    four = header_h.verdict_dev(*_dev(_fx("python", 2) + [("R4-tsx-14", "tsx")]))
    assert [(v["part1"]["fixes"], v["part1"]["losses"], v["part1"]["p"], v["part1"]["holds"]) for v in (one, two)] == [
        (5, 0, 0.0625, False), (6, 1, 0.125, False)]
    assert [v["label"] for v in (three, four)] == ["promising", None]


# --- bad ----------------------------------------------------------------------------------------------------------

def _tree(root):
    out = []
    for folder, dirs, files in os.walk(root):
        out += [os.path.relpath(os.path.join(folder, n), root) for n in dirs + files]
    return sorted(out)


class TripwireHit(Exception):
    """Raised by a tripwire: `engine.start`, `engine.scorecache.ScoreCache` or `score_r10._setup` was reached."""


@pytest.fixture
def tripwires(monkeypatch):
    """`engine.start` (engine.py:102), `engine.scorecache.ScoreCache` (engine.py:198) and `score_r10._setup`
    (score_r10.py:209) replaced by tripwires that record their name and raise TripwireHit. `engine` is the module
    coverage.py:17 imports by name and `score_r10` the one beside this file, so every route of header_h to them
    reaches these. Returns the list of names hit."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine
    import score_r10
    hits = []

    def trip(name):
        def wire(*args, **kwargs):
            hits.append(name)
            raise TripwireHit(name)
        return wire
    monkeypatch.setattr(engine, "start", trip("E.start"))
    monkeypatch.setattr(engine.scorecache, "ScoreCache", trip("ScoreCache"))
    monkeypatch.setattr(score_r10, "_setup", trip("_setup"))
    return hits


def _main(argv):
    """(rc, tripwire name or None): main's return code, or the tripwire that stopped it."""
    try:
        return header_h.main(argv), None
    except TripwireHit as err:
        return None, str(err)


def _argv(step, run, source, base):
    common = ["--source", source, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--base", base]
    return {"parity": ["parity"] + common + ["--run", run],
            "build": ["build", "--source", source, "--manifest-r9", MANIFEST_R9, "--run", run, "--n", "1"],
            "score": ["score"] + common + ["--run", run, "--n", "1", "--sets", "dev"],
            "judge": ["judge", "--run", run, "--sets", "dev"],
            "report": ["report", "--run", run]}[step]


STEPS = ("parity", "build", "score", "judge", "report")


def test_every_step_refuses_a_run_inside_ns_folder_or_the_r10_base_before_setup(tmp_path, capsys, monkeypatch,
                                                                                tripwires):
    """Break (B): a --run inside N's source run or the r10-base run (a new subfolder, the folder itself, its run-1/)
    accepted by any step, or refused only after `_setup` / E.start / a ScoreCache open (tripwires; E.start would also
    write <LANE_LOG>.pid), or anything created under either folder; a --source other than SOURCE_RUN accepted.
    SOURCE_RUN and R10_BASE are monkeypatched to tmp copies, so a broken build can write only into tmp."""
    src, base = tmp_path / "source", tmp_path / "r10-base"
    (src / "freeze").mkdir(parents=True)
    (src / "result.json").write_text("{}\n")
    (src / "jina-cache.jsonl").write_text('{"settings": {}}\n')
    (base / "run-1").mkdir(parents=True)
    (base / "run-1" / "result.json").write_text("{}\n")
    monkeypatch.setattr(header_h, "SOURCE_RUN", str(src))
    monkeypatch.setattr(header_h, "R10_BASE", str(base))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    before = _tree(tmp_path)
    got = []
    for step in STEPS:
        for run in (src / "x", src, base / "x", base / "run-1"):
            rc, trip = _main(_argv(step, str(run), str(src), str(base)))
            got.append((step, rc, trip, _first(capsys.readouterr().out, 2)))
    assert got == [(step, 2, None, ["BLOCKED", "out-inside"]) for step in STEPS for _ in range(4)]
    other = _main(_argv("build", str(tmp_path / "run"), str(tmp_path / "other"), str(base)))
    assert (other, _first(capsys.readouterr().out, 2)) == ((1, None), ["BLOCKED", "source"])
    assert (_tree(tmp_path), (src / "jina-cache.jsonl").read_text(), tripwires) == (before, '{"settings": {}}\n', [])


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def test_pin_gate_refuses_a_changed_embedder_tokenizer_keyword_or_cap_setting(monkeypatch):
    """Break (P): a changed embedder (weights_sha256 one character off), tokenizer (sha256 changed), keyword or
    fusion setting (RRF_PER_LEG 49, a changed bm25.py sha256) or cap (1024) accepted, or each refused with another
    gate's text. Live pins come from the real modules (engine's R, RR and W, the bge tokenizer.json and bm25.py
    bytes) and the source run's saved embed settings, never from header_h; the test also holds them to hand
    literals (60, 50, 50, 200, 512 and the two sha256 values)."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine
    R, RR, W = engine.R, engine.RR, engine.W
    live = {"embed": _json(os.path.join(SOURCE, "result.json"))["settings"]["embed"],
            "tokenizer_sha256": _sha_file(R.TOKENIZER), "RRF_K": R.RRF_K, "RRF_PER_LEG": R.RRF_PER_LEG,
            "DEPTH": RR.DEPTH, "LEG_DEPTH": W.LEG_DEPTH, "LIMIT": R.LIMIT, "cap": 512,
            "bm25_sha256": _sha_file(os.path.join(LAB, "shared", "bm25.py"))}
    assert [live[k] for k in ("RRF_K", "RRF_PER_LEG", "DEPTH", "LEG_DEPTH", "LIMIT", "tokenizer_sha256",
                              "bm25_sha256")] == [
        60, 50, 50, 200, 512, "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66",
        "c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7827"]
    weights = live["embed"]["weights_sha256"]
    bad = {"embed": dict(live, embed=dict(live["embed"], weights_sha256=weights[:-1] + ("0" if weights[-1] != "0"
                                                                                         else "1"))),
           "tokenizer": dict(live, tokenizer_sha256="0" * 64), "per-leg": dict(live, RRF_PER_LEG=49),
           "bm25": dict(live, bm25_sha256="1" * 64), "cap": dict(live, cap=1024)}
    got = {k: _first(_refusal(header_h.pin_gate, v), 2) for k, v in bad.items()}
    assert (header_h.pin_gate(copy.deepcopy(live)), got) == ("ok", {
        "embed": ["pin", "embed"], "tokenizer": ["pin", "tokenizer"], "per-leg": ["pin", "keyword"],
        "bm25": ["pin", "keyword"], "cap": ["pin", "cap"]})


def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_read_once_refuses_unseen_sets_before_a_matching_dev_verdict_and_before_any_open(tmp_path, capsys):
    """Break (O): held-out, GitHub or r10 allowed before `dev-verdict.json` exists (or the gate decided only after an
    open: the run folder does not exist, so a late gate raises FileNotFoundError instead of the read-once refusal);
    dev refused; a verdict accepted whose run-2 dev result sha256 is wrong, whose `part4.holds` is false, whose
    `brief_sha256` is not the live brief's, or whose `header_h_sha256` is not this header_h.py's; `judge --sets
    dev,heldout` accepted (dev and the unseen sets judged in one call)."""
    missing = tmp_path / "never-made"
    early = []
    for name in ("heldout", "github", "r10"):
        try:
            early.append(_first(_refusal(header_h.read_once, str(missing), name)))
        except FileNotFoundError:
            early.append("FileNotFoundError")
    dev = header_h.read_once(str(missing), "dev")
    run = tmp_path / "run"
    s1 = _write(run / "run-1" / "dev" / "result.json", {"questions": {"D1": {"hit5": True}}})
    s2 = _write(run / "run-2" / "dev" / "result.json", {"questions": {"D1": {"hit5": False}}})
    good = {"header_h_sha256": _sha_file(header_h.__file__), "brief_sha256": _sha_file(BRIEF),
            "ruling_sha256": _sha_file(RULING),
            "result_sha256": {"run-1/dev/result.json": s1, "run-2/dev/result.json": s2}, "part4": {"holds": True}}
    _write(run / "dev-verdict.json", good)
    after = header_h.read_once(str(run), "heldout")
    wrong = []
    for doc in (dict(good, result_sha256={"run-1/dev/result.json": s1, "run-2/dev/result.json": "0" * 64}),
                dict(good, part4={"holds": False}), dict(good, brief_sha256="0" * 64),
                dict(good, header_h_sha256="0" * 64)):
        (run / "dev-verdict.json").unlink()
        _write(run / "dev-verdict.json", doc)
        wrong.append(_first(_refusal(header_h.read_once, str(run), "heldout")))
    capsys.readouterr()
    rc = header_h.main(["judge", "--run", str(run), "--sets", "dev,heldout"])
    mixed = [ln.split(" ")[:2] for ln in capsys.readouterr().out.splitlines() if ln.startswith("BLOCKED")]
    assert (early, dev, after, wrong) == (["read-once"] * 3, "dev", "heldout", ["read-once"] * 4)
    assert (rc, mixed) == (1, [["BLOCKED", "sets-mixed"]])


def test_score_refuses_an_existing_cache_and_build_an_existing_index_before_setup_or_any_store(tmp_path, capsys,
                                                                                              monkeypatch, tripwires):
    """Break (C): `score` accepts a run-1/dev/ whose jina-cache.jsonl already exists (ScoreCache, engine.py:198, would
    reuse or truncate it, so "every pair re-scored" is false), or `build` accepts a run-1/index/ that exists (an old
    vector store reused, so "re-embedded" is false); or either refuses only after `_setup`, E.start or a ScoreCache
    open (tripwires), or changes the file; or the guard also refuses when there is no such file or folder (those
    calls may stop at a later gate, never with the cache or store text)."""
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    run = tmp_path / "run"
    cache = run / "run-1" / "dev" / "jina-cache.jsonl"
    cache.parent.mkdir(parents=True)
    cache.write_text('{"settings": {"model": "hand"}}\n')
    score = _argv("score", str(run), SOURCE, R10_BASE)
    first = _main(score) + (_first(capsys.readouterr().out, 2), cache.read_text(), list(tripwires))
    cache.unlink()
    second = _main(score)
    out2 = capsys.readouterr().out
    index = run / "run-1" / "index"
    index.mkdir()
    build = _argv("build", str(run), SOURCE, R10_BASE)
    third = _main(build) + (_first(capsys.readouterr().out, 2), _tree(index), list(tripwires))
    index.rmdir()
    fourth = _main(build)
    out4 = capsys.readouterr().out
    assert first == (1, None, ["BLOCKED", "cache-exists"], '{"settings": {"model": "hand"}}\n', [])
    assert third == (1, None, ["BLOCKED", "store-exists"], [], [])
    assert ("cache-exists" in out2, "store-exists" in out4, second[0] == 0, fourth[0] == 0) == (False, False, False,
                                                                                                False)
