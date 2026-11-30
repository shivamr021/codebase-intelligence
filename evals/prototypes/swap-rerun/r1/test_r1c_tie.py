"""R1c tie-rule tests (.venv-app), all tagged `new` (LANE-R1C-TIE.md "What varies", D1): the merge-aware near-tie
rule (c1-m) on top of voyage_v1.top5_check, the r1c / r1b-copy gate, and the wrapper's arm and folder guards.
Each test names the break it catches. Expectations are hand-worked literals. Hand pieces carry real repo, file,
start_line and read_end_line, so the real fixplan/collapse.py `collapse_top` runs inside the real top5_check. No test
makes a real network call: sockets are refused for the whole file and `make_send` is a recording double."""
import hashlib
import json
import os
import sys

import pytest

sys.dont_write_bytecode = True
import r1c_tie as T  # noqa: E402

R1 = T.rerank_r1
V = R1.V
OLD_REAL = os.path.join(R1.RUNS, "20261126-200756-p4-r1")
HAND_KEY = "pa-HANDKEYxq7Rz0123456789abcdefghijklmnopqrstu"  # a hand key string, never the real one
RULE = "c1-m LANE-R1C-TIE.md"


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a rule that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except V.Blocked as err:
        return str(err)
    return "no refusal"


def _try(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except V.Blocked as err:
        return {"blocked": str(err)}


def _piece(pid, file, start, end, repo="flask"):
    return {"id": pid, "repo": repo, "file": file, "start_line": start, "end_line": end, "read_end_line": end}


# Hand pieces. blog-toc.tsx (the R4-tsx-14 shape): P 50-90 and Q 80-130 overlap; R 100-110, R2 120-125 overlap Q only;
# S1 52-56, S2 58-62 overlap P only; X1 82-88, X2 84-86 overlap both P and Q (always dropped under either). Every other
# piece sits alone in its own file; G (gold.py 20-30) holds the gold span 25-26.
TOC = {"P": (50, 90), "Q": (80, 130), "R": (100, 110), "R2": (120, 125), "S1": (52, 56), "S2": (58, 62),
       "X1": (82, 88), "X2": (84, 86)}
PIECES = {k: _piece(k, "blog-toc.tsx", a, b) for k, (a, b) in TOC.items()}
PIECES.update({x: _piece(x, f"{x.lower()}.py", 1, 9) for x in "BCDEFHK"})
PIECES["G"] = _piece("G", "gold.py", 20, 30)
GOLD = {"id": "D-1", "repo": "flask", "language": "python", "file": "gold.py", "start_line": 25, "end_line": 26,
        "question": "where is the gold?"}

# Base cascade (test 1). Run 1 ranked P Q G R B C D E F H -> collapsed P G R B C | D E F H (Q dropped under P).
# Run 2 Q 0.9002 and C 0.553 -> ranked Q P G R B C D ... -> collapsed Q G B C D | E F H (P and R dropped under Q).
# drift = 0.003 (C; P, Q, R are never in both collapsed lists). Collapsed swaps P/B 0.3001, R/C 0.25 ... >= drift.
# Pre-collapse: walk depth d = 1 + max(C at 5 in run 1, D at 6 in run 2) = 7; the only inversion in ranked[:7] is P/Q,
# run-1 gap 0.0001 < 0.003 -> one merge-cascade. hit5 True in both runs (G collapsed 2nd).
BASE = {"P": .9001, "Q": .9000, "G": .85, "R": .80, "B": .60, "C": .55, "D": .50, "E": .45, "F": .40, "H": .35}
BASE2 = dict(BASE, Q=.9002, C=.553)


def _put(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))


def _row(qid, scores, fused=None):
    """One result row as rerank_r1 writes it: `fused` = candidates as sent (alphabetical unless given), `scores`
    aligned to `fused`, `ranked` by score (ties by input position), hit5 from the real collapse and span rule."""
    cands = list(fused) if fused is not None else sorted(scores)
    s = [scores[c] for c in cands]
    return R1.rerank_row(dict(GOLD, id=qid), cands, s, R1.rank_positions(s), PIECES)


def _runs(arm_dir, name, questions):
    """questions: {qid: (run-1 scores, run-2 scores[, fused order])} -> run-1 and run-2 <name>/result.json."""
    for n in (1, 2):
        rows = {q: _row(q, v[n - 1], v[2] if len(v) > 2 else None) for q, v in questions.items()}
        _put(arm_dir / f"run-{n}" / name / "result.json", {"set": name, "questions": rows})
    return arm_dir


def _lines(capsys, *heads):
    return [ln for ln in capsys.readouterr().out.splitlines() if ln.startswith(heads)]


def _r2(x):
    return round(x, 10)


# --- middle -----------------------------------------------------------------------------------------------------------

def test_the_r4_tsx_14_cascade_stops_top5_check_but_passes_c1m_as_one_merge_cascade(tmp_path, capsys):
    """Break (middle 1): c1-m skipped (V1 rule only: the cascade stays `api-noise`), the pass written through
    V.repeat_pass (no `rule`, no `merge_cascades`), the cascade not listed, the walk depth or drift wrong, or the
    REPEAT / merge-cascade / DRIFT-FROM lines missing. Hand: BASE -> BASE2 above; top5_check itself must stop it."""
    arm = _runs(tmp_path / "a-p4-r1c-tie" / "r1c", "dev", {"D-1": (BASE, BASE2)})
    one, two = (json.loads((arm / f"run-{n}/dev/result.json").read_text())["questions"] for n in (1, 2))
    v1 = _refusal(V.top5_check, "dev", one, two, PIECES)
    capsys.readouterr()
    got = _try(T.merge_aware_repeat, str(arm), "dev", PIECES)
    lines = _lines(capsys, "REPEAT", "merge-cascade", "DRIFT-FROM")
    doc = json.loads((arm / "run-2/dev/repeat-pass.json").read_text()) if (
        arm / "run-2/dev/repeat-pass.json").exists() else {}
    casc = [(c["question"], c["depth"], [(tuple(i["ids"]), _r2(i["gap"])) for i in c["inversions"]])
            for c in got.get("merge_cascades", [])]
    assert (v1.split(" ")[:4], "D-1 order P/B gap 0.3001 drift 0.003" in v1, "D-1 order R/C gap 0.25 drift 0.003" in v1,
            got.get("level"), _r2(got.get("drift", -1)), casc, lines,
            (doc.get("rule"), doc.get("repeat_pass"), len(doc.get("merge_cascades", [])))) == (
        ["api-noise", "dev", "1", "questions"], True, True,
        "same-hits", 0.003, [("D-1", 7, [(("P", "Q"), 0.0001)])],
        ["merge-cascade dev D-1 depth 7 inversions P/Q gap 0.0001 drift 0.003",
         "DRIFT-FROM D-1 C merge-cascade",
         "REPEAT r1c dev rule c1-m level same-hits drift 0.003 near-tie-swaps 1 near-tie-flips 0 merge-cascades 1"],
        (RULE, True, 1))


# N1: a collapsed near-tie swap with no overlap (B 0.60 / C 0.5999 -> B 0.5998), D 0.50 -> 0.502 sets drift 0.002.
# N2: two dropped pieces X1 0.8 / X2 0.6 under P swap (X2 -> 0.85) inside the walk depth, collapsed list unchanged.
N1 = ({"G": .9, "B": .60, "C": .5999, "D": .50, "E": .45, "F": .40, "H": .35},)
N1 = (N1[0], dict(N1[0], B=.5998, D=.502))
N2 = ({"P": .9, "X1": .8, "X2": .6, "G": .55, "B": .5, "C": .45, "D": .4, "E": .35},)
N2 = (N2[0], dict(N2[0], X2=.85))
KEYS = ("level", "drift", "near_tie_swaps", "near_tie_flips")


def test_a_c1_pass_returns_top5_checks_own_result_with_no_merge_cascade_and_writes_the_rule(tmp_path, capsys):
    """Break (middle 2): c1-m applied to every question (N1's near tie listed as a merge-cascade, or N2's dropped-piece
    swap blocked although its collapsed list is unchanged), the pass written through V.repeat_pass (no `rule`), a
    level / drift / swap list that differs from top5_check's, or a reimplemented drift or swap list (collapsed_check)
    that drifts from top5_check on non-identical input. Hand: identical runs -> exact-order, drift 0, nothing listed;
    N1 + N2 -> same-set, drift 0.002, 1 near-tie swap B/C, 0 flips, 0 merge-cascades."""
    same = _runs(tmp_path / "s-p4-r1c-tie" / "r1c", "dev", {"D-1": (BASE, BASE)})
    moved = _runs(tmp_path / "m-p4-r1c-tie" / "r1c", "dev", {"N1": N1, "N2": N2})
    out = []
    for arm in (same, moved):
        one, two = (json.loads((arm / f"run-{n}/dev/result.json").read_text())["questions"] for n in (1, 2))
        v1 = V.top5_check("dev", one, two, PIECES)
        mine = _try(T.collapsed_check, "dev", one, two, PIECES)
        capsys.readouterr()
        got = _try(T.merge_aware_repeat, str(arm), "dev", PIECES)
        doc = json.loads((arm / "run-2/dev/repeat-pass.json").read_text())
        out.append(({k: got.get(k) for k in KEYS} == {k: v1[k] for k in KEYS},
                    {k: mine.get(k) for k in KEYS} == {k: v1[k] for k in KEYS},
                    got.get("level"), _r2(got.get("drift", -1)), len(got.get("near_tie_swaps", [-1])),
                    got.get("merge_cascades"), doc.get("rule"), doc.get("merge_cascades"),
                    _lines(capsys, "REPEAT", "merge-cascade", "DRIFT-FROM")))
    assert out == [
        (True, True, "exact-order", 0.0, 0, [], RULE, [],
         ["DRIFT-FROM none", "REPEAT r1c dev rule c1-m level exact-order drift 0 near-tie-swaps 0 near-tie-flips 0 "
                             "merge-cascades 0"]),
        (True, True, "same-set", 0.002, 1, [], RULE, [],
         ["DRIFT-FROM N1 D", "REPEAT r1c dev rule c1-m level same-set drift 0.002 near-tie-swaps 1 near-tie-flips 0 "
                             "merge-cascades 0"])]


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verdict(arm_dir):
    """A dev-verdict.json that the unchanged rerank_r1._verdict_ok accepts: this rerank_r1.py and LANE-R1.md sha256,
    result files named with their live sha256, part 4 holding."""
    rels = ["run-1/dev/result.json", "run-2/dev/result.json"]
    _put(arm_dir / "dev-verdict.json", {"arm": arm_dir.name, "rerank_r1_sha256": R1._me(),
                                        "brief_sha256": R1._sha_file(R1.BRIEF), "part4": {"holds": True},
                                        "result_sha256": {r: _sha(arm_dir / r) for r in rels}})


def _old_r1b(root):
    """A hand old folder shaped like 20261126-200756-p4-r1/r1b: dev runs with the OLD-rule repeat-pass.json (written by
    V.repeat_pass, so no `rule` key), a valid dev verdict, owner-open.json, unseen run-1/run-2 results, and the two
    old-rule unseen pass files that step 6 must not copy."""
    arm = _runs(root / "r1b", "dev", {"N1": N1})
    V.repeat_pass(str(arm), "dev", PIECES)
    _verdict(arm)
    _put(arm / "owner-open.json", {"ruling": "owner 2026-11-26 \"ok, go\""})
    (arm / "owner-open-log.jsonl").write_text('{"step": "rerank", "time": "t"}\n')
    for s in ("heldout", "github", "r10"):
        _runs(arm, s, {"N1": N1})
    for s in ("heldout", "github"):
        _put(arm / "run-2" / s / "repeat-pass.json", {"set": s, "repeat_pass": True, "result_sha256": {}})
    return root


def _drive(argv, capsys):
    """(rc, BLOCKED lines) of one r1c_tie.run call; an argparse exit is returned as ('exit', code)."""
    try:
        rc = T.run(argv)
    except SystemExit as err:
        rc = ("exit", err.code)
    return rc, _lines(capsys, "BLOCKED")


UNSEEN = "heldout,github,r10"


def test_the_gate_opens_for_r1c_alone_on_a_c1m_pass_file_and_for_a_byte_copy_of_r1b_with_its_old_dev_pass(
        tmp_path, monkeypatch, capsys):
    """Break (middle 3): the unseen gate still demanding all 3 dev verdicts (rerank_r1.unseen_gate), r1c's gate
    accepting a repeat-pass.json with no `rule` (V.repeat_pass), the r1b copy gate demanding `rule` on the copied
    old-rule dev pass, the copy taking the two skipped old unseen pass files, or the originals not restored after run.
    Hand: r1c alone + merge_aware_repeat's (c1) pass + valid verdict -> the gate opens and judge stops at its own next
    check (`replay heldout - no readable ...`); the same with V.repeat_pass's file -> `read-once r1c: ...`."""
    originals = (R1.repeat_check, R1.unseen_gate)
    calls = []
    monkeypatch.setattr(R1, "make_send", lambda *a, **k: (lambda body: calls.append(body)))
    c_new = tmp_path / "c-p4-r1c-tie"
    _runs(c_new / "r1c", "dev", {"N1": N1})
    _try(T.merge_aware_repeat, str(c_new / "r1c"), "dev", PIECES)
    _verdict(c_new / "r1c")
    c_old = tmp_path / "o-p4-r1c-tie"
    _runs(c_old / "r1c", "dev", {"N1": N1})
    V.repeat_pass(str(c_old / "r1c"), "dev", PIECES)
    _verdict(c_old / "r1c")
    old = _old_r1b(tmp_path / "old")
    monkeypatch.setattr(T, "OLD_RUN", str(old))
    b_new = tmp_path / "b-p4-r1c-tie"
    b_new.mkdir()
    T.copy_r1b(str(b_new))
    capsys.readouterr()
    got = [_drive(["judge", "--run", str(run), "--arm", arm, "--sets", UNSEEN], capsys)
           for run, arm in ((c_new, "r1c"), (c_old, "r1c"), (b_new, "r1b"))]
    copied = [(b_new / "r1b" / f"run-2/{s}/repeat-pass.json").exists() for s in ("dev", "heldout", "github")]
    assert (got, copied, "rule" in json.loads((b_new / "r1b/run-2/dev/repeat-pass.json").read_text()), calls,
            (R1.repeat_check, R1.unseen_gate) == originals) == (
        [(1, [f"BLOCKED replay heldout - no readable {c_new}/r1c/replay-1/heldout/replay-pass.json (FileNotFoundError)"]),
         (1, [f"BLOCKED read-once r1c: run-2/dev/repeat-pass.json does not say rule: {RULE}"]),
         (1, [f"BLOCKED replay heldout - no readable {b_new}/r1b/replay-1/heldout/replay-pass.json (FileNotFoundError)"])],
        [True, False, False], False, [], True)


# --- edges ------------------------------------------------------------------------------------------------------------

# Real-gap cascade with a hand fused order: run 1 ranked P G Q R B C D E F H (P 0.9, G 0.85, Q 0.7); run 2 Q 0.91,
# C 0.453 -> ranked Q P G R B C D ...; drift 0.003; d = 1 + max(C at 5, D at 6) = 7; inversions in ranked[:7]: P/Q
# (gap 0.2) and G/Q (gap 0.15). fused = D E F P G Q R B C H, so `scores` at RANKED positions 0, 1, 2 are D 0.4,
# E 0.399, F 0.398: a by-position lookup reads gaps 0.002 and 0.001 (< drift) and would pass it.
FAR = {"P": .9, "G": .85, "Q": .7, "R": .6, "B": .5, "C": .45, "D": .4, "E": .399, "F": .398, "H": .25}
FAR_FUSED = ["D", "E", "F", "P", "G", "Q", "R", "B", "C", "H"]


def test_inversion_gaps_are_read_by_piece_id_from_fused_aligned_scores_never_by_ranked_position(tmp_path):
    """Break (edge 10): `scores` indexed by ranked position (scores is aligned to `fused`, voyage_v1.py:658).
    Near case: BASE -> BASE2 with alphabetical fused (B C D E F G H P Q R); P/Q at ranked 0, 1 have the true gap
    0.0001 < drift 0.003, but scores[0], scores[1] are B 0.60, C 0.55 (0.05 >= drift) -> must pass, 1 merge-cascade.
    Far case: FAR above -> true gaps 0.2 and 0.15 >= drift -> must stop with both inversions listed."""
    near = _runs(tmp_path / "n-p4-r1c-tie" / "r1c", "dev", {"D-1": (BASE, BASE2)})
    far = _runs(tmp_path / "f-p4-r1c-tie" / "r1c", "dev", {"D-1": (FAR, dict(FAR, Q=.91, C=.453), FAR_FUSED)})
    got = _try(T.merge_aware_repeat, str(near), "dev", PIECES)
    assert (len(got.get("merge_cascades", [])), _refusal(T.merge_aware_repeat, str(far), "dev", PIECES),
            (far / "run-2/dev/repeat-pass.json").exists()) == (
        1, "api-noise dev 1 questions D-1 c1-m P/Q gap 0.2 drift 0.003; D-1 c1-m G/Q gap 0.15 drift 0.003", False)


G4 = 2 ** -9 + 2 ** -20  # 0.0019540786743164062: exact in binary, so P - Q and C's move are the same float
B4 = {"P": .5 + G4, "Q": .5, "G": .45, "R": .40, "B": .30, "C": .25, "D": .20, "E": .15, "F": .10, "H": .05}


def test_a_pre_collapse_inversion_whose_gap_equals_drift_exactly_stops(tmp_path):
    """Break (edge 4): `<=` instead of `<`, or drift parsed from top5_check's message (`.6g` prints 0.00195408, which
    is above the true 0.0019540786743164062, so a parsed drift would pass the tie). Hand: the BASE cascade shape with
    P - Q = C's run-2 move = G4 exactly -> the only inversion P/Q has gap == drift -> `api-noise dev 1 questions`."""
    arm = _runs(tmp_path / "e-p4-r1c-tie" / "r1c", "dev", {"D-1": (B4, dict(B4, Q=.5 + 2 * G4, C=.25 + G4))})
    assert (float("0.00195408") > G4, _refusal(T.merge_aware_repeat, str(arm), "dev", PIECES),
            (arm / "run-2/dev/repeat-pass.json").exists()) == (
        True, "api-noise dev 1 questions D-1 c1-m P/Q gap 0.00195408 drift 0.00195408", False)


def test_the_walk_depth_is_one_past_the_deeper_fifth_kept_piece_of_either_run_in_0_based_ranked_positions(tmp_path):
    """Break (edge 5): walk depth ignored (full 50), too short (5), one too deep (1-based), or taken from run 1 only.
    X1 and X2 overlap both P and Q, so they are dropped in both runs and never reach a collapsed list or drift.
    Below: run 1 X1 0.49, X2 0.46 at ranked 7, 8; run 2 X2 0.495 -> X2, X1 at 7, 8. d = 1 + max(C at 5, D at 6) = 7, so
    ranked[:7] holds only P/Q -> pass, depth 7 (a d of 8 would see X1/X2, gap 0.03, and stop).
    Above, with run 2 deeper: run 1 X1 0.48 at 7, X2 0.30 at 11; run 2 X2 0.52 at 6 pushes D to 7 -> d = 1 + max(5, 7)
    = 8 (run 1 alone gives 6) -> D/X2 (gap 0.2) and X1/X2 (gap 0.18) inside -> stop."""
    below = _runs(tmp_path / "w-p4-r1c-tie" / "r1c", "dev", {"D-1": (dict(BASE, X1=.49, X2=.46),
                                                                      dict(BASE2, X1=.49, X2=.495))})
    above = _runs(tmp_path / "v-p4-r1c-tie" / "r1c", "dev", {"D-1": (dict(BASE, X1=.48, X2=.30),
                                                                      dict(BASE2, X1=.29, X2=.52))})
    got = _try(T.merge_aware_repeat, str(below), "dev", PIECES)
    casc = [(c["depth"], [tuple(i["ids"]) for i in c["inversions"]]) for c in got.get("merge_cascades", [])]
    assert (casc, _refusal(T.merge_aware_repeat, str(above), "dev", PIECES)) == (
        [(7, [("P", "Q")])],
        "api-noise dev 1 questions D-1 c1-m D/X2 gap 0.2 drift 0.003; D-1 c1-m X1/X2 gap 0.18 drift 0.003")


FLIP = {"P": .9001, "Q": .9, "S1": .8, "S2": .75, "B": .6, "C": .55, "G": .5, "D": .45, "E": .40, "F": .35}


def test_a_cascade_that_flips_hit5_across_a_real_5th_6th_gap_stops_on_c2_although_c1m_holds(tmp_path):
    """Break (edge 6): c2 skipped for cascades (a hit5 change passed because the pre-collapse order moved only by a
    near tie). Hand: run 1 P Q S1 S2 B C G D E F -> collapsed P B C G D | E F (S1, S2 under P): G 4th, hit5 True.
    Run 2 Q 0.9002, D 0.453 -> collapsed Q S1 S2 B C | G D E F (S1, S2 no longer dropped): hit5 False. drift 0.003 (D);
    c1-m holds (d = 1 + max(D at 7, C at 5) = 8, only P/Q gap 0.0001), but run 1's 5th/6th collapsed D 0.45 / E 0.40
    differ by 0.05 >= drift -> `api-noise dev 1 questions D-1 hit5 D/E gap 0.05 drift 0.003`."""
    arm = _runs(tmp_path / "h-p4-r1c-tie" / "r1c", "dev", {"D-1": (FLIP, dict(FLIP, Q=.9002, D=.453))})
    one, two = (json.loads((arm / f"run-{n}/dev/result.json").read_text())["questions"]["D-1"]["hit5"] for n in (1, 2))
    assert (one, two, _refusal(T.merge_aware_repeat, str(arm), "dev", PIECES),
            (arm / "run-2/dev/repeat-pass.json").exists()) == (
        True, False, "api-noise dev 1 questions D-1 hit5 D/E gap 0.05 drift 0.003", False)


# --- bad --------------------------------------------------------------------------------------------------------------

def test_unaligned_fused_and_scores_re_raise_top5_checks_exact_literal_and_never_reach_c1m(tmp_path, monkeypatch):
    """Break (bad 11): a catch-all `except Blocked` that sends broken data (not the set-level `api-noise <set> <k>
    questions` stop) into c1-m or a recomputation. Hand: the BASE cascade, with run 1's D-1 row holding 9 scores for
    10 fused ids -> exactly `api-noise dev D-1: fused and scores are not aligned lists`, no c1-m or collapsed_check
    call, no repeat-pass.json."""
    arm = _runs(tmp_path / "u-p4-r1c-tie" / "r1c", "dev", {"D-1": (BASE, BASE2)})
    path = arm / "run-1/dev/result.json"
    doc = json.loads(path.read_text())
    doc["questions"]["D-1"]["scores"] = doc["questions"]["D-1"]["scores"][:9]
    path.write_text(json.dumps(doc))
    calls = []

    def spy(name):
        def fn(*a, **k):
            calls.append(name)
            raise V.Blocked(f"{name} was called")
        return fn
    monkeypatch.setattr(T, "c1m_question", spy("c1m_question"))
    monkeypatch.setattr(T, "collapsed_check", spy("collapsed_check"))
    assert (_refusal(T.merge_aware_repeat, str(arm), "dev", PIECES), calls,
            (arm / "run-2/dev/repeat-pass.json").exists()) == (
        "api-noise dev D-1: fused and scores are not aligned lists", [], False)


NOISE = {"P": .9, "X1": .89, "Q": .7, "G": .65, "R": .6, "B": .5, "C": .45, "D": .4, "E": .35, "F": .3}


def test_a_pre_collapse_swap_across_a_real_gap_of_0_2_stops_as_api_noise(tmp_path):
    """Break (bad 7): a real reply change passed as a cascade: no gap check, or drift taken over the raw `ranked`
    lists instead of both runs' collapsed top 10 (dropped X1 moves 0.89 -> 0.64, which would lift drift to 0.25 and
    hide every gap). Hand: run 1 P X1 Q G R B C D E F; run 2 Q 0.91, X1 0.64, C 0.453 -> Q P G X1 R B C D E F.
    Collapsed: P G R B C | D E F vs Q G B C D | E F; drift 0.003 (C). d = 1 + max(C at 6, D at 7) = 8; inversions
    P/Q 0.2, X1/Q 0.19, X1/G 0.24, all >= drift -> stop, all three listed."""
    arm = _runs(tmp_path / "r-p4-r1c-tie" / "r1c", "dev", {"D-1": (NOISE, dict(NOISE, Q=.91, X1=.64, C=.453))})
    assert (_refusal(T.merge_aware_repeat, str(arm), "dev", PIECES), (arm / "run-2/dev/repeat-pass.json").exists()) == (
        "api-noise dev 1 questions D-1 c1-m P/Q gap 0.2 drift 0.003; D-1 c1-m X1/Q gap 0.19 drift 0.003; "
        "D-1 c1-m X1/G gap 0.24 drift 0.003", False)


def _tree(root):
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*"))


def test_r1a_any_step_r1b_paid_steps_and_r1b_on_a_changed_copy_are_refused_before_any_send(
        tmp_path, monkeypatch, capsys):
    """Break (bad 8): the wrapper paying for r1b (rerank or smoke), touching r1a at all, or judging an r1b copy whose
    one file no longer matches copy-manifest.json; or a refusal that comes after a send or a write, or that leaves
    the originals patched. Hand: 5 r1a steps and 2 r1b paid steps -> `BLOCKED r1c_tie.py pays for r1c only`; a byte
    copy of a hand old r1b with run-1/heldout/result.json changed after the copy -> `BLOCKED r1b copy differs from
    20261126-200756-p4-r1`. 0 sends, both folders unchanged."""
    originals = (R1.repeat_check, R1.unseen_gate)
    calls = []
    monkeypatch.setattr(R1, "make_send", lambda *a, **k: (lambda body: calls.append(body)))
    run = tmp_path / "p-p4-r1c-tie"
    run.mkdir()
    old = _old_r1b(tmp_path / "old")
    monkeypatch.setattr(T, "OLD_RUN", str(old))
    copy = tmp_path / "k-p4-r1c-tie"
    copy.mkdir()
    T.copy_r1b(str(copy))
    changed = copy / "r1b/run-1/heldout/result.json"
    changed.write_text(changed.read_text() + " ")
    before = (_tree(run), _tree(copy))
    capsys.readouterr()
    argvs = [["score", "--arm", "r1a", "--sets", "dev"], ["replay", "--arm", "r1a", "--sets", "dev"],
             ["judge", "--arm", "r1a", "--sets", "dev"], ["repeat-check", "--arm", "r1a", "--sets", "dev"],
             ["rerank", "--arm", "r1a", "--n", "1", "--sets", "dev"],
             ["rerank", "--arm", "r1b", "--n", "1", "--sets", "dev"], ["smoke", "--arm", "r1b"]]
    got = [_drive(a[:1] + ["--run", str(run)] + a[1:], capsys) for a in argvs]
    got.append(_drive(["judge", "--run", str(copy), "--arm", "r1b", "--sets", UNSEEN], capsys))
    assert (got, calls, (_tree(run), _tree(copy)) == before, (R1.repeat_check, R1.unseen_gate) == originals) == (
        [(1, ["BLOCKED r1c_tie.py pays for r1c only"])] * 7
        + [(1, ["BLOCKED r1b copy differs from 20261126-200756-p4-r1"])], [], True, True)


def test_the_old_r1_folder_a_wrongly_named_folder_or_a_used_folder_is_refused_and_nothing_is_written(
        tmp_path, monkeypatch, capsys):
    """Break (bad 9): the wrapper running in the old 20261126-200756-p4-r1 folder (re-judging its R1c data under the
    new rule), in a folder not named `*-p4-r1c-tie`, or starting `parity` in a folder that already holds files not
    stamped by r1c_tie.py; or a refusal that writes first. The step body is a recording double (no real parity runs).
    Hand: 4 folders -> `BLOCKED r1c_tie.py needs its own new folder`, 0 step calls, trees unchanged; control: a new
    folder holding only this step's own run.sh log (LANE_LOG) -> the step runs once."""
    import pathlib
    originals = (R1.repeat_check, R1.unseen_gate)
    steps = []
    monkeypatch.setattr(R1, "_parity", lambda a: steps.append(a.run) or 0)
    old_real = pathlib.Path(OLD_REAL)
    used = tmp_path / "z-p4-r1c-tie"
    used.mkdir()
    (used / "note.txt").write_text("not stamped by r1c_tie.py")
    fresh = tmp_path / "l-p4-r1c-tie"
    (fresh / "logs").mkdir(parents=True)
    (fresh / "logs/0-parity.log").write_text("MEM avail_mb=1 ts=1\n")
    monkeypatch.setenv("LANE_LOG", str(fresh / "logs/0-parity.log"))
    before = (_tree(old_real), _tree(tmp_path / "guard"), _tree(used))
    capsys.readouterr()
    got = [_drive(a, capsys) for a in (
        ["parity", "--run", OLD_REAL], ["parity", "--run", str(tmp_path / "x-p4-r1")],
        ["repeat-check", "--run", str(tmp_path / "y-p4-r1c"), "--arm", "r1c", "--sets", "dev"],
        ["parity", "--run", str(used)])]
    refused_steps = list(steps)
    got.append(_drive(["parity", "--run", str(fresh)], capsys))
    assert (got, refused_steps, steps, (_tree(old_real), _tree(tmp_path / "guard"), _tree(used)) == before,
            (tmp_path / "x-p4-r1").exists(), (R1.repeat_check, R1.unseen_gate) == originals) == (
        [(1, ["BLOCKED r1c_tie.py needs its own new folder"])] * 4 + [(0, [])], [], [str(fresh)], True, False, True)


# --- guard for every test in this file (copied from test_rerank_r1.py:502-524) ------------------------------------------

_HOOK = []


@pytest.fixture(autouse=True)
def _no_network_and_tmp_paths(tmp_path, monkeypatch):
    """Break it stops: a GREEN draft reaching ai.mongodb.com from a unit test, reading the real key, or appending to
    the real ledger or cache. (1) `retrieval.no_network()` is installed once (an audit hook that refuses every socket
    connect and name lookup); a refused attempt the code swallows still fails the test here at teardown. (2)
    `V.KEY_PATH`, `V.LEDGER`, `V.CACHE` and `R1.CACHE` point under tmp_path; the key file holds HAND_KEY only."""
    import retrieval as R
    if not _HOOK:
        R.no_network()
        _HOOK.append(True)
    seen = len(R.NETWORK_CALLS)
    guard = tmp_path / "guard"
    guard.mkdir()
    key = guard / "api_key"
    key.write_text(HAND_KEY)
    os.chmod(key, 0o600)
    monkeypatch.setattr(V, "KEY_PATH", str(key))
    monkeypatch.setattr(V, "LEDGER", str(guard / "voyage-ledger.jsonl"))
    monkeypatch.setattr(V, "CACHE", str(guard / "voyage-cache" / "voyage-code-4.jsonl"))
    monkeypatch.setattr(R1, "CACHE", str(guard / "voyage-cache" / "rerank-3.jsonl"))
    yield
    tried = R.NETWORK_CALLS[seen:]
    if tried:
        pytest.fail(f"network refused in a unit test: {len(tried)} attempt(s), first {tried[0]}")
