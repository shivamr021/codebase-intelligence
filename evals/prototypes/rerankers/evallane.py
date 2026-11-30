"""Lane qf-p4-lab-swap evaluation (runs in P4/.venv-app; shared/ imported read only): the saved
6-base pools re-sorted by one arm's cached scores through shared/rerank.py `rerank_saved` (the 6d
code path: best score first, ties keep the pool order), then scored by shared/retrieval.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(P4, "shared"))
import rerank as RR  # noqa: E402
import retrieval as R  # noqa: E402


def resort(queries, pools, texts, scores):
    """{qid: pool re-sorted}; `scores` {(qid, chunk id): score}; a missing score raises KeyError."""
    out = {}
    for x in queries:
        by_text = {}
        for e in pools[x["id"]]:
            by_text.setdefault(texts[e["id"]], scores[(x["id"], e["id"])])
        out.update(RR.rerank_saved([x], {x["id"]: pools[x["id"]]}, texts,
                                   lambda q, ts: [by_text[t] for t in ts]))
    return out


def hits5(queries, ranked):
    """{qid: strict span-hit@5}, the round-4 rule over the lines each piece's model read."""
    return {x["id"]: R.in_top5(R.first_hit_rank(x, ranked[x["id"]], k=5, hit=R.span_hit)) for x in queries}
