"""Keep rule (fixed before any run): vs 6d on dev strict span-hit@5, in BOTH runs: >= 6 fixes, 0 losses,
fixes in >= 3 languages. Otherwise 'keep 6d'. Hits are {qid: bool}; language comes from the question set."""
from lt_core import flips, keep_decision

LANG = {}
for i in range(1, 13):
    LANG[f"q{i:02d}"] = ["python", "javascript", "typescript", "tsx"][(i - 1) % 4]
BASE_MISS = {q: False for q in LANG}


def arm_hits(fixed, lost=()):
    """6d hits everything except `fixed`; arm hits everything except `lost`."""
    base = {q: q not in fixed for q in LANG}
    for q in lost:
        base[q] = True
    arm = {q: q not in lost for q in LANG}
    return arm, base


def test_new_middle_flips_count_fixes_and_losses_per_language_from_hand_listed_questions():
    base = {"q01": False, "q02": False, "q03": True, "q04": True, "q05": False}
    arm = {"q01": True, "q02": False, "q03": False, "q04": True, "q05": True}
    fixes, losses = flips(arm, base)
    assert fixes == ["q01", "q05"]   # q01 python, q05 python
    assert losses == ["q03"]


def test_new_middle_six_fixes_in_three_languages_with_no_loss_in_both_runs_is_kept():
    fixed = ["q01", "q02", "q03", "q05", "q06", "q09"]   # python q01,q05,q09; javascript q02,q06; typescript q03
    run = flips(*arm_hits(fixed))
    assert keep_decision([run, run], LANG) == "KEEP"


def test_new_edge_five_fixes_is_keep_6d():
    run = flips(*arm_hits(["q01", "q02", "q03", "q04", "q05"]))
    assert keep_decision([run, run], LANG) == "keep 6d"


def test_new_edge_six_fixes_in_only_two_languages_is_keep_6d():
    fixed = ["q01", "q05", "q09", "q02", "q06", "q10"]   # python x3 + javascript x3 only
    run = flips(*arm_hits(fixed))
    assert keep_decision([run, run], LANG) == "keep 6d"


def test_new_edge_nine_fixes_with_one_loss_is_keep_6d():
    fixed = ["q01", "q02", "q03", "q04", "q05", "q06", "q07", "q08", "q09"]
    run = flips(*arm_hits(fixed, lost=["q10"]))
    assert len(run[0]) == 9 and run[1] == ["q10"]
    assert keep_decision([run, run], LANG) == "keep 6d"


def test_new_edge_run_one_passes_and_run_two_fails_is_keep_6d():
    good = flips(*arm_hits(["q01", "q02", "q03", "q04", "q05", "q06"]))
    bad = flips(*arm_hits(["q01", "q02", "q03", "q04", "q05"]))
    assert keep_decision([good, good], LANG) == "KEEP"
    assert keep_decision([good, bad], LANG) == "keep 6d"
