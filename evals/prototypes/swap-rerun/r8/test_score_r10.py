"""R8 r10 baseline tests (bell curve: 4 middle, 2 edges, 5 bad). Each test names the break it catches.
Expectations are hand-worked literals; the real saved run and question files are read only, never searched or scored."""
import hashlib
import json
import os
import shutil
import sys

import pytest

sys.dont_write_bytecode = True
import score_r10  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
QDIR = os.path.join(LAB, "swap-rerun/questions")
MANIFEST = os.path.join(QDIR, "MANIFEST-r10.json")
MANIFEST_R9 = os.path.join(QDIR, "MANIFEST-r9.json")
R10 = os.path.join(QDIR, "r10-unseen/queries-r10-unseen.json")
PIN = "f7666d5393b97721810d3b44ea831b7e0e382c6dc3d22d5346621c4976fb0b24"
REPOS = ["chartjs", "excalidraw", "flask", "requests", "zod"]


def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _refusal(fn, *args):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args)
    except score_r10.Blocked as err:
        return str(err)
    return "no refusal"


# --- middle -------------------------------------------------------------------------------------------------------

def test_sha_gate_loads_the_real_40_and_refuses_a_pin_or_manifest_mismatch(tmp_path):
    """Break (A2): sha mismatch accepted against the pin argument or against the manifest pin, the manifest pin
    skipped, or another `files` entry hashed or opened (the fixture manifest lists one that does not exist)."""
    ids = [r["id"] for r in score_r10.sha_gate(R10, MANIFEST, PIN)]
    assert (len(ids), ids[:1], ids[-1:]) == (40, ["R10-python-01"], ["R10-tsx-07"])
    q = tmp_path / "r10-unseen" / "queries-r10-unseen.json"
    sha = _write(q, {"queries": [{"id": "T1"}]})
    man = tmp_path / "MANIFEST-r10.json"
    _write(man, {"files": {"r10-unseen/queries-r10-unseen.json": sha, "r10-unseen/never-there.json": "0" * 64}})
    assert [r["id"] for r in score_r10.sha_gate(str(q), str(man), sha)] == ["T1"]
    assert _refusal(score_r10.sha_gate, str(q), str(man), "a" * 64).split(" ")[0] == "sha"
    _write(man, {"files": {"r10-unseen/queries-r10-unseen.json": "b" * 64}})
    assert _refusal(score_r10.sha_gate, str(q), str(man), sha).split(" ")[0] == "sha"


def _pc(pid, file, start, end, read_end=None):
    return {"id": pid, "repo": "zod", "file": file, "name": "f", "unit_start": start, "start_line": start,
            "end_line": end, "read_end_line": end if read_end is None else read_end, "tokens": 9}


def test_hit_rule_is_collapsed_strict_span_hit_at_5_with_1_based_first_rank():
    """Break (B): hit rule re-written (1-line overlap missed, or a gap counted), `end_line` used instead of
    `read_end_line`, collapse off, collapse depth 6, first-hit rank off by one or taken from the raw order.
    Gold zod src/a.py:10-12. Cases: (1) src/a.py:12-20 -> hit, rank 1. (2) src/a.py:13-20 -> miss. (3) src/a.py
    start 1, end 15, read end 9 -> miss. (4) raw order b1 b2 b3 c d GOLD e, b2 and b3 overlap b1 (src/b.py), so
    collapse keeps b1 c d GOLD e: hit at rank 4, raw top 5 a miss. (5) raw order b1 b2 c d e a13 GOLD: collapse
    keeps b1 c d e a13, GOLD is collapsed rank 6: miss."""
    gold = {"id": "G", "repo": "zod", "file": "src/a.py", "start_line": 10, "end_line": 12}
    g = _pc("gold", "src/a.py", 10, 12)
    b1, b2, b3 = _pc("b1", "src/b.py", 1, 10), _pc("b2", "src/b.py", 5, 8), _pc("b3", "src/b.py", 9, 12)
    c, d, e = _pc("c", "src/c.py", 1, 5), _pc("d", "src/d.py", 1, 5), _pc("e", "src/e.py", 1, 5)
    a13 = _pc("a13", "src/a.py", 13, 20)
    case4 = [b1, b2, b3, c, d, g, e]
    got = [score_r10.score_row([_pc("a12", "src/a.py", 12, 20)], gold),
           score_r10.score_row([a13], gold),
           score_r10.score_row([_pc("a1", "src/a.py", 1, 15, read_end=9)], gold),
           score_r10.score_row(case4, gold),
           score_r10.score_row([b1, b2, c, d, e, a13, g], gold)]
    assert got == [(True, 1), (False, None), (False, None), (True, 4), (False, None)]
    assert score_r10.raw_hit5(case4, gold) is False


def _first_r9(s):
    with open(os.path.join(QDIR, f"queries-r9-{s}.json"), encoding="utf-8") as fh:
        return json.load(fh)["queries"][0]


def test_question_vectors_are_the_pinned_query_path_on_the_question_only():
    """Break (C): a query prefix added (stack_d.PREFIX), the passage path used, or a field other than `question`
    (such as `why`) embedded. Oracle: the fixed-index run's `freeze/query-vectors.json`, read only. Records: the
    first record of each r9 set (R4-python-02, R6-python-01, R7-python-01), then R4-python-02 again with `why`
    changed, which must give the same vector."""
    recs = [_first_r9(s) for s in ("dev", "heldout", "github")]
    recs.append(dict(recs[0], why="A different reason that must never be embedded."))
    with open(os.path.join(SOURCE, "freeze", "query-vectors.json"), encoding="utf-8") as fh:
        saved = json.load(fh)
    got = score_r10.question_vectors(recs)
    want = [saved[r["question"]] for r in recs]
    diffs = [max(abs(x - y) for x, y in zip(v, w)) if len(v) == len(w) == 384 else "length" for v, w in
             zip(got, want)]
    assert (len(got), [d if d == "length" or d > 1e-5 else "ok" for d in diffs]) == (4, ["ok", "ok", "ok", "ok"])


def test_flip_is_a_changed_hit_or_any_of_50_scores_moving_past_1e_4():
    """Break (D): tolerance wrong (1e-3 misses Q2; 1e-5 flags Q1), only `scores[0]` compared (misses Q2, whose
    move is at index 37), or a hit change with equal scores missed (Q3). Scores 0.0 .. 49.0; Q1 index 37 +0.00009,
    Q2 index 37 +0.00011, Q3 hit True -> False with equal scores, Q4 unchanged. Want ["Q2", "Q3"]."""
    base = [float(i) for i in range(50)]

    def moved(by):
        return base[:37] + [37.0 + by] + base[38:]
    one = {"questions": {q: {"hit5": True, "scores": list(base)} for q in ("Q1", "Q2", "Q3", "Q4")}}
    two = {"questions": {"Q1": {"hit5": True, "scores": moved(0.00009)}, "Q2": {"hit5": True, "scores": moved(0.00011)},
                         "Q3": {"hit5": False, "scores": list(base)}, "Q4": {"hit5": True, "scores": list(base)}}}
    assert score_r10.flips(one, two) == ["Q2", "Q3"]


# --- edges --------------------------------------------------------------------------------------------------------

def _recs(per_repo):
    """Hand records with every field run.py:224 needs; gold paths carry a folder (library.py:43-44)."""
    return [{"id": f"{r}-{n}", "repo": r, "language": "python", "question": f"Where is thing {n} of {r}?",
             "file": f"src/m{n}.py", "start_line": 1, "end_line": 3} for r in per_repo for n in range(per_repo[r])]


def test_record_count_must_be_40_with_8_per_repo(tmp_path):
    """Break (A3): a 39-record set accepted (total check gone), or a 40-record set with 9 flask and 7 zod accepted
    (per-repo check gone, or only the total checked)."""
    even = dict.fromkeys(REPOS, 8)
    short = _recs(even)[:39]
    skew = _recs(dict(even, flask=9, zod=7))
    got = [_refusal(score_r10.check_records, short, REPOS, str(tmp_path)).split(" ")[0],
           _refusal(score_r10.check_records, skew, REPOS, str(tmp_path)).split(" ")[0]]
    assert got == ["count", "per-repo"]


def test_unscorable_records_are_listed_by_id_and_test_golds_still_scored(tmp_path):
    """Break (A3): a record with an unknown repo or no `end_line` (run.py:227) dropped silently or scored, or a
    record whose gold is a test file (tests/test_m0.py, run.py:229) dropped instead of listed and still scored.
    40 records, 8 per repo; flask-0 becomes U-repo (repo django), requests-0 becomes U-end (no end_line), zod-0
    becomes T-gold (gold tests/test_m0.py). Want unscorable [U-repo, U-end], test_golds [T-gold], 38 scorable."""
    recs = _recs(dict.fromkeys(REPOS, 8))
    for r in recs:
        if r["id"] == "flask-0":
            r.update(id="U-repo", repo="django")
        elif r["id"] == "requests-0":
            r["id"] = "U-end"
            del r["end_line"]
        elif r["id"] == "zod-0":
            r.update(id="T-gold", file="tests/test_m0.py")
    scorable, unscorable, test_golds = score_r10.check_records(recs, REPOS, str(tmp_path))
    ids = [r["id"] for r in scorable]
    assert (unscorable, test_golds, len(ids), "T-gold" in ids, "U-repo" in ids or "U-end" in ids) == (
        ["U-repo", "U-end"], ["T-gold"], 38, True, False)


# --- bad ----------------------------------------------------------------------------------------------------------

def test_name_rule_refuses_the_candidates_file_before_any_open(tmp_path):
    """Break (A1): the pre-freeze candidates file (or another r10 file) accepted, or the name checked only after an
    open (a missing path then raises FileNotFoundError instead of the name refusal); the real r10 path refused."""
    man = str(tmp_path / "MANIFEST-r10.json")
    cand = str(tmp_path / "r10-unseen" / "queries-r10-unseen-candidates.json")
    other = str(tmp_path / "r10-unseen" / "queries-r10-docstring.json")
    got = []
    for path in (cand, other):
        try:
            got.append(_refusal(score_r10.name_rule, man, path).split(" ")[0])
        except FileNotFoundError:
            got.append("FileNotFoundError")
    assert (got, score_r10.name_rule(MANIFEST, R10)) == (["name", "name"], R10)


def test_one_changed_byte_in_the_r10_file_is_refused_by_the_sha_gate(tmp_path):
    """Break (A2): the parsed records checked instead of the file bytes, or the copy's own sha trusted. A tmp copy of
    the real r10 file with `R10-python-01` -> `R10-python-0X` (1 byte, still valid JSON) beside a tmp copy of the
    real MANIFEST-r10.json, gated with the literal pin."""
    (tmp_path / "r10-unseen").mkdir()
    shutil.copyfile(MANIFEST, tmp_path / "MANIFEST-r10.json")
    raw = open(R10, "rb").read()
    changed = raw.replace(b"R10-python-01", b"R10-python-0X", 1)
    (tmp_path / "r10-unseen" / "queries-r10-unseen.json").write_bytes(changed)
    assert (len(raw) == len(changed), sum(a != b for a, b in zip(raw, changed))) == (True, 1)
    assert _refusal(score_r10.sha_gate, str(tmp_path / "r10-unseen" / "queries-r10-unseen.json"),
                    str(tmp_path / "MANIFEST-r10.json"), PIN).split(" ")[0] == "sha"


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
    record their name and raise TripwireHit. `engine` is the module coverage.py:17 imports by name, so every route of
    score_r10 to E.start or ScoreCache reaches these. Returns the list of names hit."""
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
        return score_r10.main(argv), None
    except TripwireHit as err:
        return None, str(err)


def test_main_refuses_an_out_inside_the_source_run_before_start_or_any_cache(tmp_path, capsys, monkeypatch,
                                                                             tripwires):
    """Break (E): an --out inside the source run (a new subfolder, the source itself, its run-2/, a parity out)
    accepted, or refused only after E.start (tripwire; it would also write <LANE_LOG>.pid) or after a ScoreCache
    opened the copy's jina-cache.jsonl (tripwire; bytes would change). Source: a tmp copy of the fixed-index run
    layout."""
    src = tmp_path / "run"
    (src / "freeze").mkdir(parents=True)
    (src / "run-2").mkdir()
    (src / "result.json").write_text("{}\n")
    (src / "jina-cache.jsonl").write_text('{"settings": {}}\n')
    (src / "freeze" / "manifest.json").write_text('{"files": {}}\n')
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    before = _tree(tmp_path)
    got = []
    for extra in ([], ["--parity"]):
        for out in (src / "new", src, src / "run-2", src / "parity"):
            rc, trip = _main(extra + ["--source", str(src), "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9,
                                      "--out", str(out)])
            got.append((rc, trip, capsys.readouterr().out.split(" ")[0:2]))
    assert got == [(2, None, ["BLOCKED", "out-inside-source"])] * 8
    assert (_tree(tmp_path), (src / "jina-cache.jsonl").read_text(), tripwires) == (before, '{"settings": {}}\n', [])


def test_source_check_rehashes_every_freeze_file(tmp_path):
    """Break (F): a changed freeze file accepted (manifest read but files not re-hashed, or only the first file
    hashed). Unchanged: both names come back checked; then the 2nd file, b.npy, gets 1 byte changed."""
    freeze = tmp_path / "src" / "freeze"
    freeze.mkdir(parents=True)
    (freeze / "a.json").write_bytes(b'["x"]')
    (freeze / "b.npy").write_bytes(b"\x00\x01\x02")
    pins = {n: hashlib.sha256((freeze / n).read_bytes()).hexdigest() for n in ("a.json", "b.npy")}
    (freeze / "manifest.json").write_text(json.dumps({"files": pins}))
    ok = score_r10.check_source(str(tmp_path / "src"))
    (freeze / "b.npy").write_bytes(b"\x00\x01\x03")
    assert (ok, _refusal(score_r10.check_source, str(tmp_path / "src")).split(" ")[0]) == (
        ["a.json", "b.npy"], "freeze")


def test_parity_gate_needs_parity_json_saying_parity_ok_true(tmp_path):
    """Break (G): the r10 run starts with no parity/parity.json, or with one that says `parity_ok: false` (only
    existence checked), or a truthy non-bool such as the string "true" accepted."""
    got = [_refusal(score_r10.parity_gate, str(tmp_path)).split(" ")[0]]
    for value in (False, "true"):
        _write(tmp_path / "parity" / "parity.json", {"parity_ok": value})
        got.append(_refusal(score_r10.parity_gate, str(tmp_path)).split(" ")[0])
    _write(tmp_path / "parity" / "parity.json", {"parity_ok": True})
    got.append(_refusal(score_r10.parity_gate, str(tmp_path)))
    assert got == ["parity", "parity", "parity", "no refusal"]


def test_table_writer_gives_header_and_sorted_rows_and_no_verdict_word():
    """Break (H): a keep/drop verdict line added to the baseline table, rows not sorted by id, a null first-hit rank
    written as `None` or `0` instead of `miss`, or an empty output (the header and row asserts stop it passing).
    Hand result: R10-b zod typescript hit rank 3, R10-a flask python hit rank 1, R10-c zod tsx miss (insertion order
    b, a, c). Banned whole words, any case: keep keeps keeping kept drop dropped adopt winner win best better worse
    verdict."""
    def q(repo, language, hit5, rank):
        return {"repo": repo, "language": language, "hit5": hit5, "hit5_raw": hit5, "first_hit_rank": rank,
                "fused": ["p1", "p2"], "ranked": ["p2", "p1"], "scores": [0.5, 0.25]}
    result = {"meta": {}, "manifest_r10_sha256": "c" * 64, "queries_sha256": "f" * 64, "flips": None,
              "questions": {"R10-b": q("zod", "typescript", True, 3), "R10-a": q("flask", "python", True, 1),
                            "R10-c": q("zod", "tsx", False, None)},
              "totals": {"all": [2, 3], "repo": {"flask": [1, 1], "zod": [1, 2]},
                         "language": {"python": [1, 1], "tsx": [0, 1], "typescript": [1, 1]}}}
    lines = score_r10.table(result).splitlines()
    import re
    banned = re.findall(r"\b(keep|keeps|keeping|kept|drop|dropped|adopt|winner|win|best|better|worse|verdict)\b",
                        "\n".join(lines), re.IGNORECASE)
    assert ("id | repo | language | hit5 | first_hit_rank" in lines,
            [ln for ln in lines if ln.startswith("R10-")], banned) == (
        True, ["R10-a | flask | python | yes | 1", "R10-b | zod | typescript | yes | 3", "R10-c | zod | tsx | no | miss"],
        [])


def test_run2_refuses_an_existing_jina_cache_before_start_or_any_cache(tmp_path, capsys, monkeypatch, tripwires):
    """Break (E2): run 2 accepts an --out whose jina-cache.jsonl already exists (ScoreCache, engine.py:198, would
    reuse or truncate it, so `reused 0` and the flips are false), or refuses only after E.start or a ScoreCache open
    (tripwires), or changes the file's bytes. Then the same call with no cache file must get past this guard: with a
    hand run-1 result.json and a parity.json saying true, it next reaches E.start (the tripwire, which also proves the
    tripwires are live) and never prints the cache text."""
    run = tmp_path / "run"
    _write(run / "run-1" / "result.json", {"questions": {}, "totals": {}, "flips": None})
    _write(run / "parity" / "parity.json", {"parity_ok": True})
    cache = run / "run-2" / "jina-cache.jsonl"
    cache.parent.mkdir()
    cache.write_text('{"settings": {"model": "hand"}}\n')
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    argv = ["--source", SOURCE, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--run1", str(run / "run-1"),
            "--out", str(run / "run-2")]
    first = _main(argv) + (capsys.readouterr().out.split(" ")[0:2], cache.read_text(), list(tripwires))
    cache.unlink()
    second = _main(argv)
    out2 = capsys.readouterr().out
    assert first == (1, None, ["BLOCKED", "cache-exists"], '{"settings": {"model": "hand"}}\n', [])
    assert (second, "cache-exists" in out2, tripwires) == ((None, "E.start"), False, ["E.start"])
