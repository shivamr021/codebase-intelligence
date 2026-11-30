"""T1: key = z - beta * zw (both min-max 0..1 inside the pool); optional gate on the logit gap rank4 - rank7."""
from lt_core import t1_order

IDS = list("abcdefg")


def test_new_middle_penalty_moves_the_answer_with_fewer_shared_words_above_the_word_heavy_neighbour():
    scores = [2.0, 1.5, 1.0, 0.9, 0.8, 0.0, -1.0]
    shared = [3, 1, 1, 1, 3, 0, 0]
    # z = (s + 1) / 3 = [1, .8333, .6667, .6333, .6, .3333, 0]; zw = [1, 1/3, 1/3, 1/3, 1, 0, 0]
    # beta .4: a .6, b .7, c .5333, d .5, e .2, f .3333, g 0  -> b a c d f e g
    assert t1_order(IDS, scores, shared, 0.4, gated=False) == list("bacdfeg")
    # beta .05: a .95, b .8167 -> a stays first, nothing crosses
    assert t1_order(IDS, scores, shared, 0.05, gated=False) == IDS


def test_new_middle_gate_applies_the_penalty_only_when_rank4_and_rank7_are_within_0_2_logits():
    shared = [3, 0, 0, 0, 0, 0, 0]
    tight = [1.0, 0.9, 0.8, 0.75, 0.74, 0.7, 0.6]   # 0.75 - 0.6 = 0.15 < 0.2: apply -> b .75 > a .7 (beta .3)
    loose = [1.0, 0.9, 0.8, 0.75, 0.74, 0.7, 0.5]   # 0.75 - 0.5 = 0.25 >= 0.2: leave the 6d order (ungated: z=[1,.8,.6,..], a .7 < b .8)
    assert t1_order(IDS, tight, shared, 0.3, gated=True) == list("bacdefg")
    assert t1_order(IDS, loose, shared, 0.3, gated=True) == IDS
    assert t1_order(IDS, loose, shared, 0.3, gated=False) == list("bacdefg")
