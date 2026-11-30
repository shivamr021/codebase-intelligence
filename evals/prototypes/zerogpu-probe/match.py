"""Score match against the lab fp32 cache."""
from collections import namedtuple

Match = namedtuple("Match", "same_top5 max_abs_diff")
TOP = 5


def top5(ids, scores):
    """Lab order (shared/rerank.py:15): best score first, equal scores keep pool order."""
    order = sorted(range(len(ids)), key=lambda i: -scores[i])
    return {ids[i] for i in order[:TOP]}


def compare(ids, lab, got):
    return Match(top5(ids, lab) == top5(ids, got), max(abs(a - b) for a, b in zip(lab, got)))
