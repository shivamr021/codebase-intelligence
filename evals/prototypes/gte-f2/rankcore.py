"""Ranking, hit and comparison logic of the gte-F2 lane. Pure: no model, no shared/ import."""
import hashlib


def rerank_ids(qid, pool_ids, texts, scores):
    """The pool's chunk ids, best score first; equal scores keep pool order. `scores`: {(qid, sha256(text)): score}."""
    def score(cid):
        return scores[(qid, hashlib.sha256(texts[cid].encode()).hexdigest())]
    return sorted(pool_ids, key=lambda cid: -score(cid))  # sorted is stable


def first_hit_ranks(ranked, is_hit):
    """{qid: 1-based rank of the first chunk id with is_hit(qid, id), or None}."""
    out = {}
    for q, ids in ranked.items():
        out[q] = next((r for r, cid in enumerate(ids, start=1) if is_hit(q, cid)), None)
    return out


def hits_at_5(ranks):
    return {q: r is not None and r <= 5 for q, r in ranks.items()}


def verdict(dev, arm_hits_runs, base_hits_runs, arm):
    """Owner keep rule over two runs, dev strict span-hit@5 (rerankers/keeprule.py, read only)."""
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rerankers"))
    from keeprule import keep_rule
    return keep_rule(dev, arm_hits_runs, base_hits_runs, arm)


def overlap(f2, gte, combined):
    """Fix-set overlap (sets of question ids 6d missed): which fixes the pool gives, the reranker gives, or only both together."""
    return {"f2_only": sorted(f2 - gte), "gte_only": sorted(gte - f2), "both_alone": sorted(f2 & gte),
            "needs_both": sorted(combined - f2 - gte), "combined": sorted(combined),
            "lost_by_combining": sorted((f2 | gte) - combined)}
