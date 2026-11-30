"""R8 Stack D' tests (bell curve: 3 middle, 3 edges, 2 bad, plus RED-fix extras F1-F9). Each test names the break
it catches. Expectations are hand-worked literals; the real saved run files are read only."""
import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
import stack_d  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
MANIFEST = os.path.join(LAB, "swap-rerun/questions/MANIFEST-r9.json")
BASELINES = os.path.join(LAB, "swap-rerun/fixplan/baselines-r9.json")


def _p(pid, unit):
    return {"id": pid, "repo": "zod", "unit": unit}


# --- middle -------------------------------------------------------------------------------------------------------

def test_prefix_goes_on_the_question_only_never_on_a_piece():
    """Break: the bge query prefix is missing or misspelt on the question, or a piece is embedded (with or without
    the prefix) instead of keeping its saved vector."""
    calls = []

    def query_fn(text):
        calls.append(text)
        return [3.0, 4.0]

    piece_embed, qvec = stack_d.embedders(["How does captureUpdate work?"], query_fn,
                                          ["x = 1", "def f(): pass"], np.array([[1.0, 0.0], [0.0, 1.0]]))
    assert qvec == {"How does captureUpdate work?": [3.0, 4.0]}
    assert piece_embed(["def f(): pass", "x = 1"]) == [[0.0, 1.0], [1.0, 0.0]]
    assert calls == ["Represent this sentence for searching relevant passages: How does captureUpdate work?"]


def test_siblings_of_top_units_are_appended_after_the_50_in_index_order():
    """Break: siblings put before the 50, the 50 re-sorted, siblings ordered by unit rank instead of index order, or
    a sibling of a top unit left out. Index: a0 c1 a1 c0 a2 b0; a* unit 0, b* unit 1, c* unit 2."""
    a0, c1, a1, c0, a2, b0 = _p("a0", 0), _p("c1", 2), _p("a1", 0), _p("c0", 2), _p("a2", 0), _p("b0", 1)
    pool = stack_d.sibling_pool([a1, c0, b0], [c0, a1, b0], [a0, c1, a1, c0, a2, b0])
    assert [e["id"] for e in pool] == ["a1", "c0", "b0", "a0", "c1", "a2"]


def test_split_identifiers_case_kept_and_question_never_split():
    """Break: case dropped (`capture update`), only camelCase or only snake_case split, a one-part word such as
    `__init__` rewritten, or the question split too."""
    question, texts = stack_d.reranker_inputs("Where is captureUpdate set?",
                                              [{"id": "p", "text": "def captureUpdate(foo_bar): HTTPServer.__init__(x1)"},
                                               {"id": "q", "text": "x = getHTTPResponse_code"}])
    assert question == "Where is captureUpdate set?"
    assert texts == ["def capture Update(foo bar): HTTP Server.__init__(x1)", "x = get HTTP Response code"]


# --- edges --------------------------------------------------------------------------------------------------------

def test_sibling_already_in_the_50_is_not_added_twice():
    """Break: a piece of a top unit that is already in the 50 appended again, or a unit seen at two top ranks adding
    its siblings twice. Index: a0 a1 a2 (unit 0), b0 (unit 1); a0 and a2 are in the 50."""
    a0, a1, a2, b0 = _p("a0", 0), _p("a1", 0), _p("a2", 0), _p("b0", 1)
    pool = stack_d.sibling_pool([a0, a2, b0], [a2, b0, a0], [a0, a1, a2, b0])
    assert [e["id"] for e in pool] == ["a0", "a2", "b0", "a1"]


def test_unit_ranked_11th_adds_no_siblings():
    """Break: the sibling seed taken from the top 11 (or the whole 50) instead of the top 10, or (F2) from the fused
    order instead of the rerank order. Units 0..10, one piece p<n> of each in the 50 (fused order p0..p10), one
    sibling s<n> each; index order p0 s0 p1 s1 ... p10 s10. Rerank order p10 p1 p2 .. p9 p0: p0 is 11th, so unit 0
    adds nothing and unit 10 adds s10 (a fused-order seed would add s0 and not s10)."""
    top = [_p(f"p{n}", n) for n in range(11)]
    index = [e for n in range(11) for e in (top[n], _p(f"s{n}", n))]
    ranked = [top[10]] + top[1:10] + [top[0]]
    pool = stack_d.sibling_pool(top, ranked, index)
    assert [e["id"] for e in pool] == ["p0", "p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8", "p9", "p10",
                                       "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]


def test_reranker_tie_keeps_pool_order():
    """Break: an unstable or reverse tie-break (later pool pieces winning ties, so siblings jump the 50), or an
    ascending sort. Scores a=0.1 b=0.7 c=0.1 d=0.9 e=0.1; then x=0.2 y=0.2 z=0.3."""
    pool = [{"id": x} for x in "abcde"]
    ranked = stack_d.rank_pool(pool, [0.1, 0.7, 0.1, 0.9, 0.1])
    assert [e["id"] for e in ranked] == ["d", "b", "a", "c", "e"]
    ranked = stack_d.rank_pool([{"id": x} for x in "xyz"], [0.2, 0.2, 0.3])
    assert [e["id"] for e in ranked] == ["z", "x", "y"]


# --- bad ----------------------------------------------------------------------------------------------------------

def _tree(root):
    out = []
    for folder, dirs, files in os.walk(root):
        out += [os.path.relpath(os.path.join(folder, n), root) for n in dirs + files]
    return sorted(out)


def test_refuses_to_write_inside_the_source_run_folder(tmp_path, capsys):
    """Break: an --out inside the source run (direct, the source itself, a `..` path or a symlink into it) is
    accepted, or something is written before the refusal. (The `run-new` case, beside the source, is test_f8.)"""
    src = tmp_path / "run"
    src.mkdir()
    (src / "result.json").write_text("{}\n")
    (tmp_path / "other").mkdir()
    (tmp_path / "ln").symlink_to(src)
    for out in (src / "new", src, tmp_path / "other" / ".." / "run" / "x", tmp_path / "ln" / "new"):
        rc = stack_d.main(["--source", str(src), "--manifest", MANIFEST, "--out", str(out), "--sets", "dev"])
        assert (rc, capsys.readouterr().out.split(" ")[0:2]) == (2, ["BLOCKED", "out-inside-source"])
        assert _tree(tmp_path) == ["ln", "other", "run", "run/result.json"]


def _piece(pid, file, start, end):
    return {"id": pid, "repo": "zod", "file": file, "name": "f", "unit_start": start, "start_line": start,
            "end_line": end, "read_end_line": end, "tokens": 9}


def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))


def test_saved_order_rescored_unchanged_reproduces_dev80_heldout20_github23(tmp_path):
    """Break: collapse off (raw gives dev 81, held-out 19, GitHub 21), new `-r9` questions counted, wrong gold set,
    the source run folder touched. Oracle: REPORT-CK-RUN.md (N=80, 20, 23 common), real files read only. (The
    hand-worked fixture case that defeats a hardcoded answer is test_f4.)"""
    def stat(root):
        return [(p, os.stat(os.path.join(root, p)).st_mtime_ns) for p in _tree(root)]
    before = stat(SOURCE)
    assert stack_d.saved_hits(SOURCE, MANIFEST, BASELINES) == {"dev": 80, "heldout": 20, "github": 23}
    assert stat(SOURCE) == before


def test_f4_saved_hits_fixture_collapse_on_new_questions_out(tmp_path):
    """Break: collapse off (fixture gives 1/1/0 raw), new `-r9` questions counted (dev 2), or a hardcoded answer.
    F4: records carry every field `run.py:224-228` needs (repo, question, file, lines) and the manifest and baselines
    carry real `files`, `units` and `gold` pins, so a faithful port passes. Fixture (gold zod a.ts 10-12): D1 hit;
    D2 miss; D3-r9 hit but new; H1 raw hit at rank 2 dropped by collapse (overlaps a.ts 5-9); G1 raw miss, collapse
    lifts a.ts 10-10 to rank 2; G2 miss. Want dev 1, held-out 0, GitHub 1."""
    import hashlib
    gold = {"repo": "zod", "file": "a.ts", "start_line": 10, "end_line": 12, "language": "typescript"}
    sets = {"dev": ["D1", "D2", "D3-r9"], "heldout": ["H1"], "github": ["G1", "G2"]}
    pins = {}
    for s, ids in sets.items():
        path = tmp_path / "q" / f"queries-r9-{s}.json"
        _write(path, {"queries": [dict(gold, id=i, question=f"Where is the answer of {i}?") for i in ids]})
        pins[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    _write(tmp_path / "q" / "MANIFEST-r9.json", {"files": pins, "units": {"zod": "0" * 64}})
    _write(tmp_path / "base.json", {
        "gold": {s: {"path": str(tmp_path / "q" / f"queries-r9-{s}.json"), "sha256": pins[f"queries-r9-{s}.json"]}
                 for s in sets},
        "sets": {"dev": {"hits": 0, "main": {"D1": False, "D2": False, "D3-r9": "n/a"}, "widened": {}},
                 "heldout": {"hits": 0, "main": {"H1": False}, "widened": {}},
                 "github": {"hits": 0, "main": {"G1": False, "G2": False}, "widened": {}}}})
    x = [_piece("x1", "x.ts", 1, 2), _piece("x2", "x.ts", 2, 2), _piece("x3", "x.ts", 1, 1),
         _piece("x4", "x.ts", 1, 3), _piece("x5", "x.ts", 2, 5)]
    _write(tmp_path / "src" / "freeze" / "ranked.json", {
        "D1": [_piece("d1", "a.ts", 10, 12)], "D2": [_piece("d2", "a.ts", 1, 5), _piece("d3", "b.ts", 10, 12)],
        "D3-r9": [_piece("d4", "a.ts", 11, 11)], "H1": [_piece("h1", "a.ts", 5, 9), _piece("h2", "a.ts", 9, 11)],
        "G1": x + [_piece("g1", "a.ts", 10, 10)], "G2": [_piece("g2", "b.ts", 10, 12)]})
    assert stack_d.saved_hits(str(tmp_path / "src"), str(tmp_path / "q" / "MANIFEST-r9.json"),
                              str(tmp_path / "base.json")) == {"dev": 1, "heldout": 0, "github": 1}


# --- RED-fix extras (owner go 2026-11-24, F1-F9) -------------------------------------------------------------------

def test_f1_tie_keeps_pool_order_in_a_64_item_pool():
    """Break (F1): numpy's default `np.argsort(-scores)` (introsort, unstable past 16 items) or any other unstable
    sort. 64 pieces t0..t63; t<i> scores 0.9 when i%3==2, 0.5 when i%3==0, 0.2 when i%3==1. Want each tied group
    in pool order, groups best first."""
    pool = [{"id": i} for i in range(64)]
    scores = [(0.5, 0.2, 0.9)[i % 3] for i in range(64)]
    ranked = stack_d.rank_pool(pool, scores)
    assert [e["id"] for e in ranked] == [
        2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38, 41, 44, 47, 50, 53, 56, 59, 62,
        0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63,
        1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49, 52, 55, 58, 61]


def test_f3_same_unit_number_in_another_repo_is_not_a_sibling():
    """Break (F3): the unit key taken as the unit number alone, without the repo; unit numbers restart in each
    repo's units-n file. Index: zod a0 (unit 0), flask f0 (unit 0), zod a1 (unit 0); zod a0 is in the 50."""
    a0, a1 = _p("a0", 0), _p("a1", 0)
    f0 = {"id": "f0", "repo": "flask", "unit": 0}
    pool = stack_d.sibling_pool([a0], [a0], [a0, f0, a1])
    assert [e["id"] for e in pool] == ["a0", "a1"]


def test_f5_piece_text_never_saved_raises_keyerror_and_is_never_embedded():
    """Break (F5): a piece text missing from `freeze/texts.json` embedded on the fly (through `query_fn` or any
    model) or given a zero/default vector, instead of raising KeyError ("never re-embed pieces")."""
    calls = []

    def query_fn(text):
        calls.append(text)
        return [3.0, 4.0]

    piece_embed, _ = stack_d.embedders([], query_fn, ["x = 1"], np.array([[1.0, 0.0]]))
    try:
        got = piece_embed(["def never_saved(): pass"])
        raised = None
    except KeyError:
        got, raised = None, "KeyError"
    assert (raised, got, calls) == ("KeyError", None, [])


def test_f6_seed_is_top_10_pieces_not_top_10_units():
    """Break (F6): the seed taken as the first 10 distinct units instead of the units of the top 10 pieces. Unit 0
    holds 2 of the top 10 (q0, r0), so the 11th piece q9 (unit 9) seeds nothing. Units 0..9 each have one sibling
    s<n>; index order q0 r0 s0 q1 s1 ... q9 s9."""
    top = [_p("q0", 0), _p("r0", 0)] + [_p(f"q{n}", n) for n in range(1, 10)]
    index = [top[0], top[1], _p("s0", 0)] + [e for n in range(1, 10) for e in (top[n + 1], _p(f"s{n}", n))]
    pool = stack_d.sibling_pool(top, top, index)
    assert [e["id"] for e in pool] == ["q0", "r0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
                                       "s0", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"]


def test_f7_full_50_pool_keeps_every_sibling_no_cap():
    """Break (F7): the pool cut back to 50 (the old `rerank.DEPTH` cap) after siblings are added. 50 pieces p0..p49,
    units 0..49; units 0..9 (the top 10) each have one sibling s<n>; index order p0..p49 then s0..s9."""
    top = [_p(f"p{n}", n) for n in range(50)]
    pool = stack_d.sibling_pool(top, top, top + [_p(f"s{n}", n) for n in range(10)])
    ids = [e["id"] for e in pool]
    assert (len(ids), ids[:2], ids[49:]) == (60, ["p0", "p1"],
                                             ["p49", "s0", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9"])


def test_f8_source_without_freeze_is_refused_early_before_any_model_load(tmp_path, capsys):
    """Break (F8): a source run with no `freeze/` accepted, or refused only after a model library is loaded or the
    out folder written; or `run-new` (beside the source, only sharing the name start) refused as inside it."""
    src = tmp_path / "run"
    src.mkdir()
    (src / "result.json").write_text("{}\n")
    rc = stack_d.main(["--source", str(src), "--manifest", MANIFEST, "--out", str(tmp_path / "run-new"), "--sets", "dev"])
    assert (rc, capsys.readouterr().out.split(" ")[0:2]) == (1, ["BLOCKED", "source-no-freeze"])
    assert _tree(tmp_path) == ["run", "run/result.json"]
    # a fresh process, so a model library loaded by an earlier test cannot hide one loaded by this call
    import subprocess
    probe = ("import json, sys; sys.path.insert(0, sys.argv[1]); import stack_d; rc = stack_d.main(sys.argv[2:]); "
             "print(json.dumps([rc, [m for m in ('fastembed', 'onnxruntime', 'tokenizers') if m in sys.modules]]))")
    got = subprocess.run([sys.executable, "-I", "-B", "-c", probe, os.path.dirname(stack_d.__file__), "--source",
                          str(src), "--manifest", MANIFEST, "--out", str(tmp_path / "run-new"), "--sets", "dev"],
                         capture_output=True, text=True, timeout=120)
    assert json.loads(got.stdout.strip().splitlines()[-1]) == [1, []]


def test_f9_pipeline_wires_prefix_rerank_seed_top10_and_split_text():
    """Break (F9, wiring): main's pipeline searches without the prefix, seeds siblings from the fused order or the
    top 11, sends plain text (or a split question) to the final rerank, or ranks the pool by plain scores. No model.
    Fused 50 = p0..p11 (unit n each); siblings s0, s1, s2, s11; index p0 s0 p1 s1 p2 s2 p3 .. p11 s11. Plain scores
    pN -> N, so the rerank order is p11..p0 and the top 10 pieces are p11..p2: siblings s2, s11 (never s0, s1).
    Split-text scores: s* 1.0, p* 0.0, so the final order is s2 s11 p0..p11."""
    q = "Where is fooBar set?"
    p = [{"id": f"p{n}", "repo": "zod", "unit": n} for n in range(12)]
    s = {n: {"id": f"s{n}", "repo": "zod", "unit": n} for n in (0, 1, 2, 11)}
    index = [e for n in range(12) for e in ([p[n], s[n]] if n in s else [p[n]])]
    texts = {e["id"]: f"{e['id']} = fooBar" for e in index}
    queried, searched, reranked = [], [], []

    def query_fn(text):
        queried.append(text)
        return [1.0, 2.0]

    def search_fn(qvec):
        searched.append(qvec)
        return {"Q1": [{"id": e["id"], "repo": "zod"} for e in p]}

    def rerank_fn(question, inputs):
        reranked.append((question, list(inputs)))
        return [float(t.split(" ")[0][1:]) if t.endswith("fooBar") else float(t.startswith("s")) for t in inputs]

    out = stack_d.pipeline([{"id": "Q1", "repo": "zod", "question": q}], query_fn, search_fn, texts, {"zod": index},
                           rerank_fn)
    assert queried == ["Represent this sentence for searching relevant passages: Where is fooBar set?"]
    assert searched == [{"Where is fooBar set?": [1.0, 2.0]}]
    assert reranked == [
        (q, ["p0 = fooBar", "p1 = fooBar", "p2 = fooBar", "p3 = fooBar", "p4 = fooBar", "p5 = fooBar", "p6 = fooBar",
             "p7 = fooBar", "p8 = fooBar", "p9 = fooBar", "p10 = fooBar", "p11 = fooBar"]),
        (q, ["p0 = foo Bar", "p1 = foo Bar", "p2 = foo Bar", "p3 = foo Bar", "p4 = foo Bar", "p5 = foo Bar",
             "p6 = foo Bar", "p7 = foo Bar", "p8 = foo Bar", "p9 = foo Bar", "p10 = foo Bar", "p11 = foo Bar",
             "s2 = foo Bar", "s11 = foo Bar"])]
    assert [e["id"] for e in out["Q1"]["final"]] == ["s2", "s11", "p0", "p1", "p2", "p3", "p4", "p5", "p6", "p7",
                                                     "p8", "p9", "p10", "p11"]
