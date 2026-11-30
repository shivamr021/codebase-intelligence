"""S1 = best L arm then best T arm. With L2 as the L arm: boost the logits first, T1 then reads the boosted logits."""
from lt_core import s1_order

IDS = list("abcdefg")


def test_new_middle_s1_boosts_first_then_penalises_on_the_boosted_logits():
    scores = [1.0, 0.9, 0.8, 0.75, 0.74, 0.7, 0.6]
    shared = [3, 0, 0, 0, 0, 0, 0]
    names = {"c": "Khmer"}
    q = "what does the Khmer file say"
    # L2 delta .3: c = 1.1 -> order c a b d e f g, boosted logits [1.1, 1.0, 0.9, .75, .74, .7, .6]
    # T1 beta .3 on that order: shared aligned [0, 3, 0, 0, 0, 0, 0]; gate off.
    # z = (s - .6)/.5 = [1, .8, .6, .3, .28, .2, 0]; zw = [0, 1, 0, ...]
    # keys c 1.0, a .8-.3 = .5, b .6, d .3 ... -> c b a d e f g
    got = s1_order(IDS, scores, shared, names, q, delta=0.3, beta=0.3, gated=False)
    assert got == list("cbadefg")
    # no L stage (delta 0): T1 alone on the 6d order: z=[1,.75,.5,.375,.35,.25,0]; a .7 < b .75 -> b a c d e f g
    assert s1_order(IDS, scores, shared, names, "no locale word", delta=0.0, beta=0.3, gated=False) == list("bacdefg")
