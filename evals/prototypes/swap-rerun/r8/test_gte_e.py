"""R8 run E' tests, app side (.venv-app): seams K, V (middle), V-artifacts, D, P (edges), O (bad). Each test names
the break it catches. Expectations are hand-worked literals; the real saved run and question files are read only."""
import hashlib
import json
import os
import re
import sys

sys.dont_write_bytecode = True
import gte_e  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
QDIR = os.path.join(LAB, "swap-rerun/questions")


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _refusal(fn, *args):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args)
    except gte_e.Blocked as err:
        return str(err)
    return "no refusal"


def _first(msg):
    return msg.split(" ")[0]


# --- middle -------------------------------------------------------------------------------------------------------

def test_one_real_question_is_reranked_by_its_scores_only_and_the_count_is_checked():
    """Break (K): something other than the reranker changed the order (N's saved jina scores must give N's saved
    ranked ids), the rerank depth cut below 50 (case 3 puts fused[49] first), ties re-ordered (case 2), or a score
    count other than 50 accepted (49 crashes rerank, 51 is silently cut). Real R4-typescript-12 (dev, an N hit):
    fused/scores/ranked from the fixed-index freeze/, record from queries-r9-dev.json; texts are hand strings.
    Gold zod packages/zod/src/v4/locales/sv.ts:6-12.
    (1) saved ranked.json starts no.ts 5-45, sv.ts 5-45: collapsed top 5 keeps both (other files) -> hit, rank 2.
    (2) equal scores -> fused order; fused[0] is sv.ts 5-45 -> hit, rank 1.
    (3) 1.0 at fused[49] (packages/bench/compile-endswith.ts 1-7, not gold), 0.0 elsewhere -> fused[49], fused[0],
    fused[1] ...; fused[0] sv.ts is collapsed rank 2 -> hit, rank 2."""
    qid = "R4-typescript-12"
    fused = _json(os.path.join(SOURCE, "freeze", "fused.json"))[qid]
    saved = _json(os.path.join(SOURCE, "freeze", "scores.json"))[qid]
    want_ranked = [e["id"] for e in _json(os.path.join(SOURCE, "freeze", "ranked.json"))[qid]]
    record = [r for r in _json(os.path.join(QDIR, "queries-r9-dev.json"))["queries"] if r["id"] == qid][0]
    texts = [f"t{i}" for i in range(50)]
    r1, h1, k1 = gte_e.rank_question(record, fused, texts, saved)
    r2, h2, k2 = gte_e.rank_question(record, fused, texts, [0.5] * 50)
    r3, h3, k3 = gte_e.rank_question(record, fused, texts, [0.0] * 49 + [1.0])
    counts = [_first(_refusal(gte_e.rank_question, record, fused, texts, [0.0] * n)) for n in (49, 51)]
    assert ([e["id"] for e in r1] == want_ranked, h1, k1) == (True, True, 2)
    assert ([e["id"] for e in r2] == [e["id"] for e in fused], h2, k2) == (True, True, 1)
    assert ([e["id"] for e in r3[:2]], len(r3), h3, k3) == (
        ["b8e76686e60a5b5877e7dce093151863", "bcea7369854b2c2afa11325cebe3dedd"], 50, True, 2)
    assert counts == ["count", "count"]


def _fx(lang, n, tag="F"):
    """n hand (id, language) pairs, ids never an answer-key artifact."""
    return [(f"{tag}-{lang}-{k}", lang) for k in range(n)]


def _rows(fixes=(), losses=()):
    """Hand dev rows: each fix N miss -> gte hit, each loss N hit -> gte miss, plus one unchanged hit and one
    unchanged miss that must count as neither."""
    rows = {"S-hit": {"language": "javascript", "n_hit5": True, "gte_hit5": True},
            "S-miss": {"language": "python", "n_hit5": False, "gte_hit5": False}}
    for qid, lang in fixes:
        rows[qid] = {"language": lang, "n_hit5": False, "gte_hit5": True}
    for qid, lang in losses:
        rows[qid] = {"language": lang, "n_hit5": True, "gte_hit5": False}
    return rows


BANNED = r"\b(keep|kept|drop|dropped|adopt|winner)\b"


def _parts(v):
    return re.findall(r"^part (\d): (holds|fails)\b", v["text"], re.M)


def test_verdict_parts_follow_p_spread_and_n_bars_and_name_no_decision():
    """Break (V): part 1 judged by a fix-count table instead of the exact p, or without fixes > losses (0 fixes, 6
    losses has p 0.03125); part 2 passing 1 language, or a language with more losses than counted fixes, or the
    R4-tsx-14 fix counted for spread; part 3 with `>` (a tie must pass), or the bar 22 from baselines-r9.json instead
    of N's 20/23/20; the text out of step with the values, missing `decision: owner`, or carrying a decision word.
    Hand p (two-sided exact sign test): 8-1 -> 2*(1+9)/2^9 = 0.0390625; 7-1 -> 2*(1+8)/2^8 = 0.0703125;
    0-6 -> 2/2^6 = 0.03125; 13-4 -> 2*(1+17+136+680+2380)/2^17 = 0.049041748046875, a pass that the reference table
    (0 losses 6 fixes, 1 -> 8, 2 -> 10, 3 -> 12) extended by 2 per loss (4 -> 14) would fail."""
    a = gte_e.verdict(_rows(_fx("python", 5) + _fx("tsx", 3), _fx("tsx", 1, "L")), [])
    b = gte_e.verdict(_rows(_fx("python", 5) + _fx("tsx", 2), _fx("tsx", 1, "L")), [])
    c = gte_e.verdict(_rows(_fx("tsx", 8), _fx("tsx", 1, "L")), [])
    d = gte_e.verdict(_rows(_fx("python", 5) + _fx("tsx", 3), _fx("typescript", 2, "L")), [])
    e = gte_e.verdict(_rows(_fx("python", 5) + [("R4-tsx-14", "tsx")]), [])
    f = gte_e.verdict(_rows((), _fx("python", 3, "L") + _fx("tsx", 3, "L")), [])
    g = gte_e.verdict(_rows(_fx("python", 7) + _fx("tsx", 6), _fx("python", 2, "L") + _fx("tsx", 2, "L")), [])
    assert [(v["part1"]["holds"], v["part1"]["p"], v["part2"]["holds"], v["part4"]["holds"]) for v in (a, b, c)] == [
        (True, 0.0390625, True, True), (False, 0.0703125, True, True), (True, 0.0390625, False, True)]
    assert (d["part2"]["holds"], e["part2"]["holds"], f["part1"]["holds"], f["part1"]["p"]) == (
        False, False, False, 0.03125)
    assert (g["part1"]["holds"], g["part1"]["p"]) == (True, 0.049041748046875)
    assert (_parts(a), _parts(b)) == ([("1", "holds"), ("2", "holds"), ("4", "holds"), ("5", "holds")],
                                      [("1", "fails"), ("2", "holds"), ("4", "holds"), ("5", "holds")])
    assert ("decision: owner" in a["text"].splitlines(), re.findall(BANNED, a["text"] + b["text"], re.I)) == (
        True, [])
    tie = gte_e.part3({"heldout": [20, 32], "github": [23, 33], "r10": [20, 40]})
    held = gte_e.part3({"heldout": [19, 32], "github": [23, 33], "r10": [20, 40]})
    r10 = gte_e.part3({"heldout": [20, 32], "github": [23, 33], "r10": [19, 40]})
    assert (tie["holds"], held["holds"], r10["holds"], re.findall(r"^part 3: (holds|fails)\b", held["text"], re.M)) == (
        True, False, False, ["fails"])


# --- edges --------------------------------------------------------------------------------------------------------

def test_answer_key_artifact_fixes_count_0_but_their_losses_count_and_the_label_needs_3_counted_fixes():
    """Break (V, artifacts): fixes on R4-tsx-14 or R5-python-02 counted (case 1 would be 7-0, p 0.015625, a pass),
    a loss on R5-python-02 discounted (case 2 would be 6-0, p 0.03125, a pass), or the `promising` label taken from
    raw fixes (case 4) or given with a loss (case 5). Hand p: 5-0 -> 2/2^5 = 0.0625; 6-1 -> 2*(1+7)/2^7 = 0.125."""
    one = gte_e.verdict(_rows(_fx("python", 3) + _fx("typescript", 2) + [("R4-tsx-14", "tsx"),
                                                                         ("R5-python-02", "python")]), [])
    two = gte_e.verdict(_rows(_fx("python", 3) + _fx("tsx", 3), [("R5-python-02", "python")]), [])
    three = gte_e.verdict(_rows(_fx("python", 2) + _fx("tsx", 1)), [])
    four = gte_e.verdict(_rows(_fx("python", 2) + [("R4-tsx-14", "tsx")]), [])
    five = gte_e.verdict(_rows(_fx("python", 2) + _fx("tsx", 1), _fx("javascript", 1, "L")), [])
    assert [(v["part1"]["fixes"], v["part1"]["losses"], v["part1"]["p"], v["part1"]["holds"]) for v in (one, two)] == [
        (5, 0, 0.0625, False), (6, 1, 0.125, False)]
    assert [v["label"] for v in (three, four, five)] == ["promising", None, None]


def test_flips_on_gte_scale_rows_use_1e_4_on_all_50_scores_and_a_changed_hit():
    """Break (D): tolerance wrong (1e-3 misses Q2; 1e-5 flags Q1), only `scores[0]` compared (misses Q2, whose move is
    at index 37), or a hit change with equal scores missed (Q3). Rows of 50 raw-logit-scale scores
    1.6010172367095947 - 0.125*i (i = 0..49, so -4.52 .. 1.60); Q1 index 37 +0.00009, Q2 index 37 +0.00011, Q3 hit
    True -> False with equal scores, Q4 unchanged. Want ["Q2", "Q3"]."""
    base = [1.6010172367095947 - 0.125 * i for i in range(50)]

    def moved(by):
        return base[:37] + [base[37] + by] + base[38:]
    one = {q: {"hit5": True, "scores": list(base)} for q in ("Q1", "Q2", "Q3", "Q4")}
    two = {"Q1": {"hit5": True, "scores": moved(0.00009)}, "Q2": {"hit5": True, "scores": moved(0.00011)},
           "Q3": {"hit5": False, "scores": list(base)}, "Q4": {"hit5": True, "scores": list(base)}}
    assert gte_e.flip_ids(one, two) == ["Q2", "Q3"]


def test_pair_plan_counts_each_fused_list_and_its_gate_refuses_a_short_one():
    """Break (P): a hardcoded 50 per question (the 37-entry list would count 50, plan 100), or a short list scored
    silently (the gate against len(ids) x 50 must refuse 87), or a gate that refuses a full plan."""
    def entries(n):
        return [{"id": f"p{i}"} for i in range(n)]
    ids = {"dev": ["D1", "D2"]}
    short = gte_e.pair_plan({"dev": {"D1": entries(50), "D2": entries(37)}}, ids)
    full = gte_e.pair_plan({"dev": {"D1": entries(50), "D2": entries(50)}}, ids)
    refused = _refusal(gte_e.plan_gate, short, ids)
    assert (short, _first(refused), "87 != 100" in refused, full, _refusal(gte_e.plan_gate, full, ids)) == (
        {"dev": 87, "total": 87}, "plan", True, {"dev": 100, "total": 100}, "no refusal")


# --- bad ----------------------------------------------------------------------------------------------------------

def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_read_once_refuses_unseen_sets_before_the_dev_verdict_and_before_any_open(tmp_path, capsys):
    """Break (O): held-out, GitHub or r10 opened before `dev-verdict.json` exists (or the gate decided only after an
    open: the paths do not exist, so a late gate raises FileNotFoundError instead of the read-once refusal); dev
    refused; a verdict written by another gte_e.py or for other dev scores files accepted (its run-2 sha256 is wrong);
    `judge --sets dev,heldout` accepted (dev and the unseen sets judged in one call)."""
    run = tmp_path / "run"
    run.mkdir()
    early = []
    for name in ("heldout", "github", "r10"):
        try:
            early.append(_first(_refusal(gte_e.read_once, str(run), name)))
        except FileNotFoundError:
            early.append("FileNotFoundError")
    dev = gte_e.read_once(str(run), "dev")
    s1 = _write(run / "run-1" / "scores-dev.json", {"D1": [0.5] * 50})
    s2 = _write(run / "run-2" / "scores-dev.json", {"D1": [0.25] * 50})
    with open(gte_e.__file__, "rb") as fh:
        me = hashlib.sha256(fh.read()).hexdigest()
    _write(run / "dev-verdict.json", {"gte_e_sha256": me, "scores_sha256": {"run-1/scores-dev.json": s1,
                                                                            "run-2/scores-dev.json": s2}})
    after = gte_e.read_once(str(run), "heldout")
    _write(run / "dev-verdict.json", {"gte_e_sha256": me, "scores_sha256": {"run-1/scores-dev.json": s1,
                                                                            "run-2/scores-dev.json": "0" * 64}})
    wrong = _first(_refusal(gte_e.read_once, str(run), "heldout"))
    capsys.readouterr()
    rc = gte_e.main(["judge", "--run", str(run), "--sets", "dev,heldout"])
    mixed = [ln.split(" ")[:2] for ln in capsys.readouterr().out.splitlines() if ln.startswith("BLOCKED")]
    assert early == ["read-once", "read-once", "read-once"]
    assert (dev, after, wrong) == (str(run / "pairs" / "pairs-dev.json"), str(run / "pairs" / "pairs-heldout.json"),
                                   "read-once")
    assert (rc, mixed) == (1, [["BLOCKED", "sets-mixed"]])
