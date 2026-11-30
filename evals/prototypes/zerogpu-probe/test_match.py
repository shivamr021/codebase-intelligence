"""Score match against the lab fp32 cache: rank-5 set identical yes/no, max abs score diff."""
from match import compare

IDS = list("abcdefgh")
LAB = [0.9375, 0.0625, 0.8125, 0.1875, 0.6875, 0.3125, 0.5625, 0.4375]  # top 5 by score: a c e g h


def test_same_rank5_set_and_largest_difference_reported():
    """Catches: a diff reported signed or averaged instead of max-abs, or a rank-5 set read from the wrong end."""
    got = list(LAB)
    got[1] = 0.125   # b: +0.0625, stays out of the top 5
    got[4] = 0.5625  # e: -0.125 (largest in size, negative), ties g, still in the top 5
    res = compare(IDS, LAB, got)
    assert res.same_top5 is True
    assert res.max_abs_diff == 0.125


def test_tie_at_rank_5_and_6_follows_the_lab_pool_order():
    """Catches: ties broken by id or reverse pool order, so the wrong one of two equal scores enters the top 5."""
    ids = list("abcdef")
    lab = [0.875, 0.75, 0.625, 0.5, 0.25, 0.25]  # e and f tie at rank 5/6: lab keeps e (earlier in the pool)
    assert compare(ids, lab, lab).same_top5 is True
    nudged = [0.875, 0.75, 0.625, 0.5, 0.25, 0.25 + 2 ** -20]  # f now clearly above e
    res = compare(ids, lab, nudged)
    assert res.same_top5 is False
    assert res.max_abs_diff == 2 ** -20


def test_pool_with_fewer_than_six_pieces_compares_without_crashing():
    """Catches: an index past the end, or a match marked no because 5 slots were expected from 3 pieces."""
    res = compare(["a", "b", "c"], [0.5, 0.25, 0.75], [0.75, 0.25, 0.5])
    assert res.same_top5 is True   # all three pieces are in the top 5 either way
    assert res.max_abs_diff == 0.25


def test_different_rank5_set_is_not_a_match():
    """Catches: a match check that marks every question a match (the owner's named false-positive case)."""
    ids = list("abcdef")
    lab = [0.875, 0.75, 0.625, 0.5, 0.25, 0.125]   # top 5: a b c d e
    got = [0.125, 0.75, 0.625, 0.5, 0.25, 0.875]   # f jumps in, a drops out: top 5 = b c d e f
    res = compare(ids, lab, got)
    assert res.same_top5 is False
    assert res.max_abs_diff == 0.75
