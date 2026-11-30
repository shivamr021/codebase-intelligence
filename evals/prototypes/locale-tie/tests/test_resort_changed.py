"""6d re-sort (the Gate path) and the 'questions changed' count."""
from lt_core import resort, changed_questions


def test_new_middle_resort_is_descending_by_score_and_stable_on_equal_scores():
    ids = ["p", "q", "r", "s"]
    assert resort(ids, [0.5, 2.0, 0.5, 2.0]) == (["q", "s", "p", "r"], [2.0, 2.0, 0.5, 0.5])


def test_new_middle_changed_counts_a_question_when_any_rank_inside_the_top_10_moves():
    base = {"a": list("0123456789zz"), "b": list("0123456789"), "c": list("0123456789")}
    arm = {"a": list("0123456789yy"),    # only ranks 11-12 differ: not changed
           "b": list("1023456789"),      # ranks 1,2 swapped: changed
           "c": list("012345678a")}      # rank 10 differs: changed
    assert changed_questions(arm, base) == ["b", "c"]
