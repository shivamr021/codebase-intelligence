"""P4 lab lane locale-tie: pure scoring / keep-rule code for arms L1, L2, T1, S1 (no model, no network)."""
import os
import re
import sys

LANE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(LANE)
SHARED = os.path.join(P4, "shared")
if SHARED not in sys.path:
    sys.path.insert(0, SHARED)
from bm25 import code_tokens  # noqa: E402  shared/bm25.py, read only
import retrieval as R  # noqa: E402  shared/retrieval.py, read only (rrf, RRF_K, RRF_PER_LEG)
GATE_MIN_FILES = 10      # pre-registered locale-folder gate: at least 10 files in the folder ...
GATE_MIN_SHARE = 0.8     # ... and at least 80% of their stems map to a valid BCP 47 language tag
TAG = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$")


def _language():
    vendor = os.path.join(LANE, "vendor")
    if vendor not in sys.path:
        sys.path.insert(0, vendor)
    from langcodes import Language
    return Language


def stem_name(file):
    """English name of the language code in a file's stem, or None when langcodes cannot map it."""
    stem = file.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    if not TAG.match(stem):
        return None
    lang = _language().get(stem)
    return lang.display_name() if lang.is_valid() else None


def locale_names(files):
    """-> ({file: English name}, [files in a locale folder whose code langcodes cannot map]).
    A folder is a locale folder when >= GATE_MIN_FILES files sit in it and >= GATE_MIN_SHARE of their stems map."""
    folders = {}
    for f in sorted(set(files)):
        folders.setdefault(f.rsplit("/", 1)[0] if "/" in f else "", []).append(f)
    names, unmapped = {}, []
    for fs in folders.values():
        got = {f: stem_name(f) for f in fs}
        ok = sum(v is not None for v in got.values())
        if len(fs) >= GATE_MIN_FILES and ok >= GATE_MIN_SHARE * len(fs):
            names.update({f: v for f, v in got.items() if v})
            unmapped += [f for f, v in got.items() if v is None]
    return names, sorted(unmapped)


def doc_tokens(chunk, names):
    """BM25 text of a chunk: its own tokens, plus its file's locale name tokens (L1) when the file has one."""
    toks = code_tokens(chunk["text"])
    name = names.get(chunk["file"])
    return toks + code_tokens(name) if name else toks


def build_bm25(chunks, names):
    """One repo's BM25 index over the chunks with L1 name tokens (names={} gives the standard index)."""
    from rank_bm25 import BM25Okapi
    return [c["id"] for c in chunks], BM25Okapi([doc_tokens(c, names) for c in chunks])


def bm25_leg(index, question, depth=R.RRF_PER_LEG):
    """Ids of the BM25 top `depth` (score > 0, best first, ties in upload order), as shared/bm25.py BM25Index.search."""
    import numpy as np
    ids, bm = index
    scores = bm.get_scores(code_tokens(question))
    order = np.argsort(-scores, kind="stable")[:depth]
    return [ids[i] for i in order if scores[i] > 0]


def fuse(vec_ids, bm_ids, depth=R.RRF_PER_LEG):
    """RRF (K=60, 50 per leg), vector leg first, top `depth` of the fused list."""
    return R.rrf([vec_ids[:depth], bm_ids[:depth]])[:depth]


def l1_pool(chunks, vec_ids, question, names, depth=R.RRF_PER_LEG):
    """Arm L1 pool: RRF of the saved vector leg and the re-run BM25 leg; vectors unchanged."""
    return fuse(vec_ids, bm25_leg(build_bm25(chunks, names), question, depth), depth)


def _words(text):
    return set(re.findall(r"[a-z]+", text.lower()))


def l2_order(order, scores, name_of, question, delta):
    """Arm L2: key = logit + delta when a word of the chunk's locale name is a word of the question; stable
    over the incoming (6d) order. `name_of` maps chunk id -> locale name. Returns the new id order."""
    qw = _words(question)
    keys = [s + (delta if _words(name_of[i]) & qw else 0.0) if i in name_of else s for i, s in zip(order, scores)]
    idx = sorted(range(len(order)), key=lambda i: -keys[i])
    return [order[i] for i in idx]


GATE_GAP = 0.2   # T1 gate: apply only when score(rank 4) - score(rank 7) is below this (RESEARCH-p4-p3-word-overlap.md:67)


def minmax(xs):
    lo, hi = min(xs), max(xs)
    return [(x - lo) / (hi - lo) if hi > lo else 0.0 for x in xs]


def t1_order(order, scores, shared, beta, gated):
    """Arm T1: key = z - beta * zw, z = min-max of the logits and zw = min-max of the shared question word counts,
    both inside the pool; stable over the incoming (6d) order. gated: only when scores[3] - scores[6] < GATE_GAP."""
    if gated and not (len(scores) > 6 and scores[3] - scores[6] < GATE_GAP):
        return list(order)
    z, zw = minmax(scores), minmax(shared)
    keys = [a - beta * b for a, b in zip(z, zw)]
    idx = sorted(range(len(order)), key=lambda i: -keys[i])
    return [order[i] for i in idx]


MIN_FIXES, MIN_LANGS = 6, 3   # keep rule, fixed before the first measured run


def flips(arm_hits, base_hits):
    """-> (fixes, losses): question ids sorted; fix = 6d miss -> arm hit, loss = 6d hit -> arm miss."""
    ids = sorted(arm_hits)
    return ([q for q in ids if arm_hits[q] and not base_hits[q]],
            [q for q in ids if base_hits[q] and not arm_hits[q]])


def run_passes(run, lang_of):
    fixes, losses = run
    return len(fixes) >= MIN_FIXES and not losses and len({lang_of[q] for q in fixes}) >= MIN_LANGS


def keep_decision(runs, lang_of):
    """'KEEP' only when EVERY run passes the keep rule, else 'keep 6d'."""
    return "KEEP" if runs and all(run_passes(r, lang_of) for r in runs) else "keep 6d"


def strict_hits(queries, ranked):
    """Strict span-hit@5 per question: the first hit of shared/retrieval.py span_hit (lines the model read) in the top 5."""
    return {q["id"]: R.in_top5(R.first_hit_rank(q, ranked[q["id"]], k=5, hit=R.span_hit)) for q in queries}


def resort(ids, scores):
    """The 6d order: pool sorted by reranker score, best first, stable over the pool order (shared/rerank.py:15)."""
    idx = sorted(range(len(ids)), key=lambda i: -scores[i])
    return [ids[i] for i in idx], [scores[i] for i in idx]


def changed_questions(arm, base, depth=10):
    """Question ids whose top-`depth` id list differs from the baseline's (any rank move inside the top 10)."""
    return sorted(q for q in arm if list(arm[q][:depth]) != list(base[q][:depth]))


def s1_order(order, scores, shared, name_of, question, delta, beta, gated):
    """Arm S1 with L2 as the L stage: L2 boost first, T1 on the boosted logits in the boosted order.
    `shared` is aligned with `order`. delta 0 = no L stage (T1 alone)."""
    qw = _words(question)
    boosted = [s + (delta if i in name_of and _words(name_of[i]) & qw else 0.0) for i, s in zip(order, scores)]
    idx = sorted(range(len(order)), key=lambda i: -boosted[i])
    o2 = [order[i] for i in idx]
    return t1_order(o2, [boosted[i] for i in idx], [shared[i] for i in idx], beta, gated)


def pick(rows):
    """rows: [(name, n_fixes, n_losses, n_changed)] in pre-registered order -> name.
    Most dev fixes among variants with 0 losses; none with 0 losses: best fixes - losses; ties: fewer changed
    questions, then the earlier-listed variant."""
    zero = [r for r in rows if r[2] == 0]
    if zero:
        key = lambda r: (-r[1], r[3])          # noqa: E731
        pool = zero
    else:
        key = lambda r: (-(r[1] - r[2]), r[3])  # noqa: E731
        pool = rows
    best = min(range(len(pool)), key=lambda i: (key(pool[i]), i))
    return pool[best][0]
