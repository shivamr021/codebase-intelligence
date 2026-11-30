"""R8 run A tests (bell curve, with test_merge_a_e2e.py: 3 middle, 3 edges, 4 bad). Each test names the break it
catches. Expectations are hand-worked literals; hand pieces, hand source lines and hand token counts (keyed by the exact
text) stand in for the corpus and the tokenizer; real saved run files are read only."""
import hashlib
import json
import os
import re
import shutil
import sys

import pytest

sys.dont_write_bytecode = True
import merge_a  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(LAB, "shared/data/runs/20261125-022948-p4-r8-r10-base")
QDIR = os.path.join(LAB, "swap-rerun/questions")
MANIFEST = os.path.join(QDIR, "MANIFEST-r10.json")
MANIFEST_R9 = os.path.join(QDIR, "MANIFEST-r9.json")


def _refusal(fn, *args):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args)
    except merge_a.Blocked as err:
        return str(err)
    return "no refusal"


def _first(msg):
    return msg.split(" ")[0]


def _piece(file, start, end, text, name, kind, unit, repo="zod"):
    return {"repo": repo, "file": file, "name": name, "language": "python", "unit_start": start, "kind": kind,
            "part": None, "unit": unit, "start_line": start, "end_line": end, "text": text}


def _lines(table):
    """lines_of(repo, file) over a hand {(repo, file): [line 1, line 2, ...]} table."""
    return lambda repo, file: table[(repo, file)]


def _counter(table):
    """The tokenizer boundary: a hand count per exact text; any other text raises KeyError (it was never derived)."""
    return lambda text: table[text]


def _spans(pieces):
    return [(p["file"], p["start_line"], p["end_line"], p["name"], p["kind"], p["unit"], p.get("merged"))
            for p in pieces]


# --- middle -------------------------------------------------------------------------------------------------------

# src/m.py, hand lines. A = 1-2 (body exactly 50 characters: 24 + 1 + 25), t = 4 (body 30 characters, kind unit, not
# a free-line kind), B = 6-7; lines 3 and 5 are blank gap lines.
M1 = "def alpha(value, other):"
M2 = "    return value + 100000"
M4 = "LIMIT_VALUE = 10  # tiny line."
M6 = "def beta(value, other):"
M7 = "    return value * other * 2000000"
M_LINES = {("zod", "src/m.py"): [M1, M2, "", M4, "", M6, M7]}
HEAD_A = "src/m.py :: alpha\n"
TEXT_A, TEXT_T, TEXT_B = M1 + "\n" + M2, M4, M6 + "\n" + M7
BEFORE_1_4 = "\n".join([M1, M2, "", M4])
AFTER_4_7 = "\n".join([M4, "", M6, M7])


def _m_pieces(head=""):
    return [_piece("src/m.py", 1, 2, head + TEXT_A, "alpha", "unit", 0),
            _piece("src/m.py", 4, 4, TEXT_T, "LIMIT_VALUE", "unit", 1),
            _piece("src/m.py", 6, 7, TEXT_B, "beta", "method", 2)]


# Case 4: src/w.py, a = 1 (sweep) and b = 2 (between) both tiny, c = 3-4; a + b is still under 50 characters.
W1, W2 = "x = 1  # first tiny piece", "y = 2  # second tiny"
W3, W4 = "def gamma(value, other):", "    return value - other - 3000000"
W_LINES = {("zod", "src/w.py"): [W1, W2, W3, W4]}


def test_a_tiny_piece_merges_into_its_smaller_neighbour_with_the_gap_and_the_neighbours_fields():
    """Break (M): the before neighbour always chosen (case 1 must go after), a tie sent after (case 2 must go before),
    the merged count taken as the sum of the two counts instead of a recount (sums: before 50 + 30 = 80 against after
    30 + 180 = 210, so a sum picks before in case 1), gap lines dropped from the text, fields taken from the tiny piece,
    the tiny piece kept beside its merge, the neighbour's name header lost (case 3), a tiny test of `<= 50` (piece A,
    body exactly 50, would itself merge), a merge skipped for a non-free kind (t is kind unit), or a merged piece that
    is still tiny never merged again (case 4), or `merged` listing only the last absorbed range."""
    base = {TEXT_A: 50, TEXT_T: 30, TEXT_B: 180}
    one, _ = merge_a.merge(_m_pieces(), _lines(M_LINES), _counter(dict(base, **{BEFORE_1_4: 300, AFTER_4_7: 200})))
    two, _ = merge_a.merge(_m_pieces(), _lines(M_LINES), _counter(dict(base, **{BEFORE_1_4: 250, AFTER_4_7: 250})))
    head = dict(base, **{HEAD_A + TEXT_A: 60, HEAD_A + BEFORE_1_4: 100, AFTER_4_7: 200})
    three, _ = merge_a.merge(_m_pieces(HEAD_A), _lines(M_LINES), _counter(head))
    w = [_piece("src/w.py", 1, 1, W1, "w.py", "sweep", 0), _piece("src/w.py", 2, 2, W2, "Thing", "between", 1),
         _piece("src/w.py", 3, 4, W3 + "\n" + W4, "gamma", "unit", 2)]
    four, _ = merge_a.merge(w, _lines(W_LINES), _counter({W1: 9, W2: 8, W3 + "\n" + W4: 20, W1 + "\n" + W2: 15,
                                                         "\n".join([W1, W2, W3, W4]): 33}))
    assert _spans(one) == [("src/m.py", 1, 2, "alpha", "unit", 0, None),
                           ("src/m.py", 4, 7, "beta", "method", 2, [[4, 4]])]
    assert one[1]["text"] == "LIMIT_VALUE = 10  # tiny line.\n\ndef beta(value, other):\n    return value * other * 2000000"
    assert _spans(two) == [("src/m.py", 1, 4, "alpha", "unit", 0, [[4, 4]]),
                           ("src/m.py", 6, 7, "beta", "method", 2, None)]
    assert two[0]["text"] == "def alpha(value, other):\n    return value + 100000\n\nLIMIT_VALUE = 10  # tiny line."
    assert (_spans(three)[0], three[0]["text"]) == (
        ("src/m.py", 1, 4, "alpha", "unit", 0, [[4, 4]]),
        "src/m.py :: alpha\ndef alpha(value, other):\n    return value + 100000\n\nLIMIT_VALUE = 10  # tiny line.")
    assert (_spans(four), four[0]["text"]) == (
        [("src/w.py", 1, 4, "gamma", "unit", 2, [[1, 1], [2, 2]])],
        "x = 1  # first tiny piece\ny = 2  # second tiny\ndef gamma(value, other):\n    return value - other - 3000000")


def _fx(lang, n, tag="F"):
    """n hand (id, language) pairs, ids never an answer-key artifact."""
    return [(f"{tag}-{lang}-{k}", lang) for k in range(n)]


def _dev(fixes=(), losses=()):
    """(dev rows, run-1 rows, run-2 rows): each fix N miss -> A hit, each loss N hit -> A miss, plus one unchanged hit
    and one unchanged miss that count as neither; run rows carry A's hit5 and 50 hand scores 0.0 .. 49.0."""
    rows = {"S-hit": {"language": "javascript", "n_hit5": True, "a_hit5": True},
            "S-miss": {"language": "python", "n_hit5": False, "a_hit5": False}}
    for qid, lang in fixes:
        rows[qid] = {"language": lang, "n_hit5": False, "a_hit5": True}
    for qid, lang in losses:
        rows[qid] = {"language": lang, "n_hit5": True, "a_hit5": False}
    run = {q: {"hit5": r["a_hit5"], "scores": [float(i) for i in range(50)]} for q, r in rows.items()}
    return rows, run, json.loads(json.dumps(run))


BANNED = r"\b(keep|kept|drop|dropped|adopt|winner)\b"


def _parts(v):
    return re.findall(r"^part (\d): (holds|fails)\b", v["text"], re.M)


def test_dev_verdict_follows_p_spread_and_run_2_and_part_3_uses_ns_bars():
    """Break (V): N and A columns swapped (8 fixes / 1 loss read as 1 / 8), part 1 without fixes > losses (0 fixes,
    6 losses has p 0.03125) or judged by a count table, part 2 passing fixes in 1 language, run-2 flips not passed in
    (a score moved 0.00011 must fail part 4; 0.00009 must not), part 3 with `>` (a tie must pass) or the bar 22 from
    baselines-r9.json instead of N's 20 / 23 / 20, the text out of step with the values, missing `decision: owner`, or
    carrying a decision word. Hand p (two-sided exact sign test): 8-1 -> 2*(1+9)/2^9 = 0.0390625; 7-1 -> 2*(1+8)/2^8 =
    0.0703125; 0-6 -> 2/2^6 = 0.03125."""
    a = merge_a.verdict_dev(*_dev(_fx("python", 5) + _fx("tsx", 3), _fx("tsx", 1, "L")))
    b = merge_a.verdict_dev(*_dev(_fx("python", 5) + _fx("tsx", 2), _fx("tsx", 1, "L")))
    c = merge_a.verdict_dev(*_dev(_fx("tsx", 8), _fx("tsx", 1, "L")))
    rows, one, two = _dev(_fx("python", 5) + _fx("tsx", 3), _fx("tsx", 1, "L"))
    two["F-python-2"]["scores"][37] = 37.00011
    moved = merge_a.verdict_dev(rows, one, two)
    two["F-python-2"]["scores"][37] = 37.00009
    still = merge_a.verdict_dev(rows, one, two)
    f = merge_a.verdict_dev(*_dev((), _fx("python", 3, "L") + _fx("tsx", 3, "L")))
    assert [(v["part1"]["holds"], v["part1"]["p"], v["part2"]["holds"], v["part4"]["holds"]) for v in (a, b, c)] == [
        (True, 0.0390625, True, True), (False, 0.0703125, True, True), (True, 0.0390625, False, True)]
    assert (moved["part4"]["holds"], still["part4"]["holds"], f["part1"]["holds"], f["part1"]["p"]) == (
        False, True, False, 0.03125)
    assert (_parts(a), _parts(moved)) == ([("1", "holds"), ("2", "holds"), ("4", "holds"), ("5", "holds")],
                                          [("1", "holds"), ("2", "holds"), ("4", "fails"), ("5", "holds")])
    assert ("decision: owner" in a["text"].splitlines(), re.findall(BANNED, a["text"] + b["text"], re.I)) == (True, [])
    tie = merge_a.part3({"heldout": [20, 32], "github": [23, 33], "r10": [20, 40]})
    held = merge_a.part3({"heldout": [19, 32], "github": [23, 33], "r10": [20, 40]})
    r10 = merge_a.part3({"heldout": [20, 32], "github": [23, 33], "r10": [19, 40]})
    assert (tie["holds"], held["holds"], r10["holds"], re.findall(r"^part 3: (holds|fails)\b", held["text"], re.M)) == (
        True, False, False, ["fails"])


# --- edges --------------------------------------------------------------------------------------------------------

# The R4-tsx-04 shape (two halves whose merge counts 540, ADHD-P4-r8-plan.md:20): src/pill.tsx, p = 1-2, tiny t = 3
# (the last line, so p is its only neighbour). Alone they count 480 and 30; the sum 510 would fit.
P1, P2, P3 = "export function GitHubMark(props) {", "  return <svg {...props} viewBox='0 0 16 16' />", "}"
P_LINES = {("zod", "src/pill.tsx"): [P1, P2, P3]}
P_TEXT, P_ALL = P1 + "\n" + P2, "\n".join([P1, P2, P3])


def test_the_cap_is_512_inclusive_and_the_merged_text_is_recounted_not_summed():
    """Break (M, cap): `<` for `<=` (512 must merge), cap 510 (512 must merge), cap 1024 (540 must not), 513 accepted,
    or the merged count taken as 480 + 30 = 510 (fits) instead of the recount 540; a refused merge not logged
    `no-fit`, or the tiny piece dropped when no neighbour fits."""
    def run(merged_count):
        pieces = [_piece("src/pill.tsx", 1, 2, P_TEXT, "GitHubMark", "unit", 0),
                  _piece("src/pill.tsx", 3, 3, P3, "GitHubMark", "tail", 1)]
        out, log = merge_a.merge(pieces, _lines(P_LINES), _counter({P_TEXT: 480, P3: 30, P_ALL: merged_count}))
        return ([(p["start_line"], p["end_line"], p.get("merged")) for p in out],
                [(u["lines"], u["target"]) for u in log["unmerged"]])
    assert run(540) == ([(1, 2, None), (3, 3, None)], [([3, 3], "no-fit")])
    assert run(513) == ([(1, 2, None), (3, 3, None)], [([3, 3], "no-fit")])
    assert run(512) == ([(1, 3, [[3, 3]])], [])


F_BODY = "def body_of_a_real_function(first, second, third):\n    return first + second + third"


def test_file_ends_files_repos_and_containing_pieces_bound_the_neighbours_and_list_order_is_kept():
    """Break (M, file ends): a tiny piece on line 1 merged before (it has no before), one on the last line merged after,
    a merge across files of one repo (src/lonely.py line 5 beside src/other.py 1-4) or across repos (flask's
    src/lonely.py 6-9), a containing whole-class piece (src/cls.py 1-9 holds the tiny line 5) taken as a neighbour,
    an unmerged tiny piece logged with the wrong reason, or the groups written back in another order (the walk run per
    file in reverse file order). Hand lines; every derived merged text has a count, any other text raises KeyError."""
    lines = {("zod", "src/first.py"): ["import os", "def body_of_a_real_function(first, second, third):",
                                       "    return first + second + third"],
             ("zod", "src/last.py"): ["def body_of_a_real_function(first, second, third):",
                                      "    return first + second + third", "", "__all__ = []"],
             ("zod", "src/other.py"): ["def body_of_a_real_function(first, second, third):",
                                       "    return first + second + third", "", "# filler line"],
             ("zod", "src/lonely.py"): ["", "", "", "", "X = 1"],
             ("zod", "src/cls.py"): ["class Box:", "    def body_of_a_real_function(first, second, third):",
                                     "        return first + second + third", "", "    size = 1", "", "",
                                     "    # end of the class body, long enough to count", "    pass"],
             ("flask", "src/lonely.py"): ["", "", "", "", "", "def body_of_a_real_function(first, second, third):",
                                          "    return first + second + third", "", "# end"]}
    first_all = "import os\n" + F_BODY
    last_all = F_BODY + "\n\n__all__ = []"
    cls_text = "\n".join(lines[("zod", "src/cls.py")])
    pieces = [_piece("src/first.py", 1, 1, "import os", "first.py", "sweep", 0),
              _piece("src/first.py", 2, 3, F_BODY, "body_of_a_real_function", "unit", 1),
              _piece("src/last.py", 1, 2, F_BODY, "body_of_a_real_function", "unit", 2),
              _piece("src/last.py", 4, 4, "__all__ = []", "last.py", "sweep", 3),
              _piece("src/other.py", 1, 4, F_BODY + "\n\n# filler line", "body_of_a_real_function", "unit", 4),
              _piece("src/lonely.py", 5, 5, "X = 1", "lonely.py", "sweep", 5),
              _piece("src/cls.py", 1, 9, cls_text, "Box", "whole-class", 6),
              _piece("src/cls.py", 5, 5, "    size = 1", "Box", "between", 7),
              _piece("src/lonely.py", 6, 9, F_BODY + "\n\n# end", "body_of_a_real_function", "unit", 8, repo="flask")]
    count = _counter({first_all: 30, last_all: 31, F_BODY: 25, "import os": 4, "__all__ = []": 6})
    out, log = merge_a.merge(pieces, _lines(lines), count)
    assert [(p["repo"], p["file"], p["start_line"], p["end_line"], p["kind"], p.get("merged")) for p in out] == [
        ("zod", "src/first.py", 1, 3, "unit", [[1, 1]]),
        ("zod", "src/last.py", 1, 4, "unit", [[4, 4]]),
        ("zod", "src/other.py", 1, 4, "unit", None),
        ("zod", "src/lonely.py", 5, 5, "sweep", None),
        ("zod", "src/cls.py", 1, 9, "whole-class", None),
        ("zod", "src/cls.py", 5, 5, "between", None),
        ("flask", "src/lonely.py", 6, 9, "unit", None)]
    assert (out[0]["text"], out[1]["text"]) == (first_all, last_all)
    assert sorted((u["file"], u["lines"], u["target"]) for u in log["unmerged"]) == [
        ("src/cls.py", [5, 5], "no-neighbour"), ("src/lonely.py", [5, 5], "no-neighbour")]


def test_answer_key_artifact_fixes_count_0_their_losses_count_and_the_label_needs_3_counted_fixes_and_0_losses():
    """Break (V, artifacts): fixes on R4-tsx-14 or R5-python-02 counted (case 1 would be 7-0, p 0.015625, a pass), a
    loss on R5-python-02 discounted (case 2 would be 6-0, p 0.03125, a pass), or the `promising` label taken from raw
    fixes (case 4) or given with a loss (case 5). Hand p: 5-0 -> 2/2^5 = 0.0625; 6-1 -> 2*(1+7)/2^7 = 0.125."""
    one = merge_a.verdict_dev(*_dev(_fx("python", 3) + _fx("typescript", 2) + [("R4-tsx-14", "tsx"),
                                                                              ("R5-python-02", "python")]))
    two = merge_a.verdict_dev(*_dev(_fx("python", 3) + _fx("tsx", 3), [("R5-python-02", "python")]))
    three = merge_a.verdict_dev(*_dev(_fx("python", 2) + _fx("tsx", 1)))
    four = merge_a.verdict_dev(*_dev(_fx("python", 2) + [("R4-tsx-14", "tsx")]))
    five = merge_a.verdict_dev(*_dev(_fx("python", 2) + _fx("tsx", 1), _fx("javascript", 1, "L")))
    assert [(v["part1"]["fixes"], v["part1"]["losses"], v["part1"]["p"], v["part1"]["holds"]) for v in (one, two)] == [
        (5, 0, 0.0625, False), (6, 1, 0.125, False)]
    assert [v["label"] for v in (three, four, five)] == ["promising", None, None]


# --- bad ----------------------------------------------------------------------------------------------------------

class TripwireHit(Exception):
    """Raised by a tripwire: E.start, ScoreCache, score_r10._setup or W.write_safe (fresh_store's store header) was
    reached."""


@pytest.fixture
def tripwires(monkeypatch):
    """`engine.start` (engine.py:102), `engine.scorecache.ScoreCache` (engine.py:198), `score_r10._setup`
    (score_r10.py:209) and `engine.W.write_safe` (the first write of run.fresh_store, run.py:179) replaced by tripwires
    that record their name and raise TripwireHit. `engine` is the module coverage.py:17 imports by name and
    `score_r10` the module merge_a imports by name, so every route of merge_a to them reaches these."""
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
    monkeypatch.setattr(engine.W, "write_safe", trip("write_safe"))
    monkeypatch.setattr(score_r10, "_setup", trip("_setup"))
    return hits


def _main(argv):
    """(rc, tripwire name or None): main's return code, or the tripwire that stopped it."""
    try:
        return merge_a.main(argv), None
    except TripwireHit as err:
        return None, str(err)


def _argv(step, run, source=SOURCE, base=R10_BASE):
    common = {"parity": ["--source", source, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--base", base],
              "build": ["--source", source, "--manifest-r9", MANIFEST_R9, "--n", "1"],
              "score": ["--source", source, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--base", base,
                        "--n", "1", "--sets", "dev"],
              "judge": ["--sets", "dev"], "report": []}[step]
    return [step] + common + ["--run", str(run)]


def _tree(root):
    out = []
    for folder, dirs, files in os.walk(root):
        out += [os.path.relpath(os.path.join(folder, n), root) for n in dirs + files]
    return sorted(out)


def test_no_step_writes_into_ns_run_or_the_r10_base_and_another_source_is_refused(tmp_path, capsys, monkeypatch,
                                                                                tripwires):
    """Break (B): a --run inside N's fixed-index run or the r10-base run (a new subfolder, or the folder itself)
    accepted by any of the 5 steps, or refused only after _setup / E.start / a ScoreCache / a store write (tripwires),
    or with another refusal than out-inside (rc 2); a --source other than the fixed-index run accepted. SOURCE_RUN and
    R10_BASE point at tmp copies of their layouts, so a broken guard can write only into tmp."""
    src, base = tmp_path / "src", tmp_path / "base"
    (src / "freeze").mkdir(parents=True)
    (src / "result.json").write_text("{}\n")
    (src / "freeze" / "manifest.json").write_text('{"files": {}}\n')
    for rel in ("run-1/result.json", "parity/parity.json", "parity/jina-cache.jsonl"):
        (base / rel).parent.mkdir(parents=True, exist_ok=True)
        (base / rel).write_text("{}\n")
    monkeypatch.setattr(merge_a, "SOURCE_RUN", str(src))
    monkeypatch.setattr(merge_a, "R10_BASE", str(base))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    before = (_tree(src), _tree(base))
    got = []
    for step in ("parity", "build", "score", "judge", "report"):
        for run in (src / "x", src, base / "x", base / "run-1"):
            rc, trip = _main(_argv(step, run, str(src), str(base)))
            got.append((step, rc, trip, capsys.readouterr().out.split(" ")[0:2]))
    assert got == [(step, 2, None, ["BLOCKED", "out-inside"]) for step in ("parity", "build", "score", "judge", "report")
                   for _ in range(4)]
    assert ((_tree(src), _tree(base)), tripwires) == (before, [])
    other = tmp_path / "other"
    shutil.copytree(src, other)
    rc, trip = _main(_argv("build", tmp_path / "run-a", str(other), str(base)))
    assert (rc, trip, capsys.readouterr().out.split(" ")[0:2], tripwires) == (
        1, None, ["BLOCKED", "source-not-fixed-index"], [])


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_pin_gate_refuses_a_changed_embedder_tokenizer_keyword_or_fusion_setting_or_cap(monkeypatch):
    """Break (P): a changed embedder (weights sha256 one character off), tokenizer (sha256 changed), keyword or
    fusion setting (RRF_PER_LEG 49, or a changed bm25.py sha256) or cap (1024, jina's limit) accepted, or refused
    with another part's text. Live values come from the real modules (engine.settings, retrieval, rerank, wrapper_r7)
    and the real files, never from merge_a; the hand literals below pin them: 60, 50, 50, 200, 512 and two sha256."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine as E
    import rerank as RR
    import retrieval as R
    live = {"embed": E.settings()["embed"], "tokenizer_sha256": _sha(R.TOKENIZER), "rrf_k": R.RRF_K,
            "rrf_per_leg": R.RRF_PER_LEG, "depth": RR.DEPTH, "leg_depth": E.W.LEG_DEPTH, "limit": R.LIMIT, "cap": 512,
            "bm25_sha256": _sha(os.path.join(LAB, "shared", "bm25.py"))}
    assert (live["rrf_k"], live["rrf_per_leg"], live["depth"], live["leg_depth"], live["limit"],
            live["tokenizer_sha256"], live["bm25_sha256"]) == (
        60, 50, 50, 200, 512, "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66",
        "c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7827")
    sha = live["embed"]["weights_sha256"]
    bad = [dict(live, embed=dict(live["embed"], weights_sha256=sha[:-1] + ("0" if sha[-1] != "0" else "1"))),
           dict(live, tokenizer_sha256="d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c67"),
           dict(live, rrf_per_leg=49),
           dict(live, bm25_sha256="c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7828"),
           dict(live, cap=1024)]
    assert (_refusal(merge_a.pin_gate, live), [_first(_refusal(merge_a.pin_gate, x)) for x in bad]) == (
        "no refusal", ["pin-embed", "pin-tokenizer", "pin-keyword", "pin-keyword", "pin-cap"])


def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_unseen_sets_stay_locked_until_a_matching_dev_verdict_with_part_4_holding(tmp_path, capsys):
    """Break (O): held-out, GitHub or r10 allowed before `dev-verdict.json` exists (their files do not exist either,
    so a gate that opens them first raises FileNotFoundError instead of the read-once refusal), dev refused, a verdict
    for other dev result files accepted (its run-2 sha256 is wrong), a verdict whose part 4 fails (a dev flip)
    accepted, or `judge --sets dev,heldout` accepted (dev and an unseen set judged in one call)."""
    run = tmp_path / "run"
    run.mkdir()
    early = []
    for name in ("heldout", "github", "r10"):
        try:
            early.append(_first(_refusal(merge_a.read_once, str(run), name)))
        except FileNotFoundError:
            early.append("FileNotFoundError")
    dev = _refusal(merge_a.read_once, str(run), "dev")
    s1 = _write(run / "run-1" / "dev" / "result.json", {"questions": {"D1": {"hit5": True, "scores": [0.5] * 50}}})
    s2 = _write(run / "run-2" / "dev" / "result.json", {"questions": {"D1": {"hit5": True, "scores": [0.5] * 50}}})
    me = _sha(merge_a.__file__)

    def verdict(two, holds):
        _write(run / "dev-verdict.json", {"merge_a_sha256": me, "part4": {"holds": holds}, "dev_results_sha256": {
            "run-1/dev/result.json": s1, "run-2/dev/result.json": two}})
    verdict(s2, True)
    after = _refusal(merge_a.read_once, str(run), "heldout")
    verdict("0" * 64, True)
    wrong = _first(_refusal(merge_a.read_once, str(run), "heldout"))
    verdict(s2, False)
    flipped = _first(_refusal(merge_a.read_once, str(run), "github"))
    capsys.readouterr()
    rc = merge_a.main(["judge", "--run", str(run), "--sets", "dev,heldout"])
    mixed = [ln.split(" ")[:2] for ln in capsys.readouterr().out.splitlines() if ln.startswith("BLOCKED")]
    assert (early, dev, after) == (["read-once", "read-once", "read-once"], "no refusal", "no refusal")
    assert (wrong, flipped, rc, mixed) == ("read-once", "read-once", 1, [["BLOCKED", "sets-mixed"]])


def test_score_refuses_an_old_cache_and_build_an_old_index_folder_before_any_start_cache_or_store(tmp_path, capsys,
                                                                                                  monkeypatch,
                                                                                                  tripwires):
    """Break (C): `score` accepts a run whose run-1/dev/jina-cache.jsonl exists (ScoreCache would reuse or truncate it,
    so `every pair re-scored` is false), or `build` a run whose run-1/index/ exists (an old store reused); or either
    refuses only after _setup, E.start, a ScoreCache or the fresh store's first write (tripwires), or changes the
    cache's bytes. Then the same calls with no such file or folder get past this guard: they stop at a later gate
    (here the missing parity-a.json), never with the cache or store text."""
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    run = tmp_path / "run"
    cache = run / "run-1" / "dev" / "jina-cache.jsonl"
    cache.parent.mkdir(parents=True)
    cache.write_text('{"settings": {"model": "hand"}}\n')
    (run / "run-1" / "index").mkdir()
    first = [_main(_argv(step, run)) + (capsys.readouterr().out.split(" ")[0:2],) for step in ("score", "build")]
    kept = (cache.read_text(), list(tripwires))
    cache.unlink()
    (run / "run-1" / "index").rmdir()
    second = [_main(_argv(step, run)) + (capsys.readouterr().out,) for step in ("score", "build")]
    _write(run / "parity" / "parity-a.json", {"parity_ok": True})
    third = [_main(_argv(step, run)) + (capsys.readouterr().out,) for step in ("score", "build")]
    assert first == [(1, None, ["BLOCKED", "cache-exists"]), (1, None, ["BLOCKED", "store-exists"])]
    assert kept == ('{"settings": {"model": "hand"}}\n', [])
    assert [(rc, trip, "cache-exists" in out or "store-exists" in out, [ln.split(" ")[1] for ln in out.splitlines()
                                                                         if ln.startswith("BLOCKED")])
            for rc, trip, out in second + third] == [(1, None, False, ["parity"]), (1, None, False, ["parity"]),
                                                     (None, "_setup", False, []), (None, "_setup", False, [])]
    assert (tripwires, os.path.lexists(cache), os.path.lexists(run / "run-1" / "index")) == (
        ["_setup", "_setup"], False, False)
