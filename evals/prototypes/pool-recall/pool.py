"""P1 pool lab (qf-p4-lab-pool): fusion replays from saved legs, a third vector list, cached
reranker scores, the owner keep rule. Runs in .venv-app over the live shared/retrieval.py (import
only, never edited). POOL_RETRIEVAL=<path> loads a scratch copy instead (break proofs)."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.environ.get("POOL_P4", os.path.dirname(HERE))  # scratch copies (mutations) point it back
SHARED = os.path.join(P4, "shared")
POOL = 50  # pool size into the reranker never changes


def _load_retrieval():
    if SHARED not in sys.path:
        sys.path.insert(0, SHARED)
    path = os.environ.get("POOL_RETRIEVAL", os.path.join(SHARED, "retrieval.py"))
    spec = importlib.util.spec_from_file_location("retrieval_pool", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _load_retrieval()


def first_rank(query, ids, by_id):
    """1-based rank of the first strict span-hit (retrieval.span_hit) in a list of chunk ids, or None."""
    for rank, i in enumerate(ids, start=1):
        if R.span_hit(by_id[i], query):
            return rank
    return None


def leg_ranks(queries, legs, by_id):
    """{query id: {leg name: first strict span-hit rank in that leg, or None}}."""
    return {q["id"]: {name: first_rank(q, ids, by_id) for name, ids in legs[q["id"]].items()} for q in queries}


def recall_counts(ranks, ks=(50, 200)):
    """{leg: {k: questions whose first hit sits at rank <= k}}."""
    names = list(next(iter(ranks.values())))
    return {n: {k: sum(r[n] is not None and r[n] <= k for r in ranks.values()) for k in ks} for n in names}


def sha(text):
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()


def fingerprint(st):
    import hashlib
    import json
    return hashlib.sha256(json.dumps(st, sort_keys=True).encode()).hexdigest()


class StaleCache(RuntimeError):
    """A score cache written under other settings than the arm's: never reused."""


def read_cache(path, st, log=sys.stderr):
    """{(qid, text sha256): score} of one JSONL cache whose header settings equal `st`. A torn last
    line (no newline, or not JSON) is skipped and reported, never parsed; a bad middle line raises."""
    import json
    with open(path, "rb") as fh:
        data = fh.read()
    lines, tail = data.split(b"\n")[:-1], data.split(b"\n")[-1]
    out, good = {}, 0
    for n, raw in enumerate(lines, start=1):
        try:
            row = json.loads(raw)
            key = None if n == 1 else (row["q"], row["h"], float(row["s"]))
        except (ValueError, KeyError, TypeError):
            if n == len(lines) and not tail:
                print(f"cache: skipped torn last line {n} of {path}", file=log, flush=True)
                break
            raise StaleCache(f"bad line {n} in {path}")
        if n == 1:
            if row.get("header") != st:
                raise StaleCache(f"{path} was written under other settings: {row.get('header')} != {st}")
        else:
            out[key[:2]] = key[2]
        good += len(raw) + 1
    if tail:
        print(f"cache: skipped torn last line {len(lines) + 1} of {path}", file=log, flush=True)
    return out, good


class ScoreCache:
    """Reranker scores keyed by (question id, sha256 of the reranker input). Read-only caches are
    looked up first and never written; misses are scored in one call per question and appended to
    `path`, one full line each, flushed and fsynced."""

    def __init__(self, path, st, readonly=(), log=sys.stderr):
        import json
        self.path, self.st, self.s = path, st, {}
        for p in readonly:
            self.s.update(read_cache(p, st, log)[0])
        if os.path.exists(path) and os.path.getsize(path):
            own, good = read_cache(path, st, log)
            self.s.update(own)
            if good != os.path.getsize(path):  # cut the torn tail so the next append starts a clean line
                with open(path, "r+b") as fh:
                    fh.truncate(good)
                    os.fsync(fh.fileno())
        else:
            with open(path, "w") as fh:
                fh.write(json.dumps({"header": st, "fp": fingerprint(st)}) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

    def scores(self, q, texts, scorer, label):
        import json
        need = list(dict.fromkeys(t for t in texts if (q["id"], sha(t)) not in self.s))
        if need:
            got = scorer(q["question"], need)
            with open(self.path, "a") as fh:
                for t, s in zip(need, got):
                    self.s[(q["id"], sha(t))] = float(s)
                    fh.write(json.dumps({"q": q["id"], "h": sha(t), "s": float(s), "label": label}) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
        return [self.s[(q["id"], sha(t))] for t in texts]


def fuse(legs, k, depth, pool=POOL):
    """The reranker's pool: retrieval.rrf over each leg's top `depth`, cut to `pool`."""
    return R.rrf(legs, k=k, n=depth)[:pool]


KEEP_FIXES, KEEP_LANGUAGES = 6, 3


def top5(rank):
    return rank is not None and rank <= 5


def flips(queries, new, old):
    """(fixes, losses) at strict span-hit@5: old missed and new hit; old hit and new missed."""
    return ([q["id"] for q in queries if top5(new[q["id"]]) and not top5(old[q["id"]])],
            [q["id"] for q in queries if top5(old[q["id"]]) and not top5(new[q["id"]])])


def keep_rule(dev, arm_runs, base_runs, name):
    """Owner keep rule, dev only: in both runs at least 6 fixes, 0 losses, fixes in at least 3 languages."""
    lang = {q["id"]: q["language"] for q in dev}
    runs = []
    for new, old in zip(arm_runs, base_runs):
        fixes, losses = flips(dev, new, old)
        n_lang = len({lang[i] for i in fixes})
        runs.append({"fixes": fixes, "losses": losses, "languages": n_lang,
                     "ok": len(fixes) >= KEEP_FIXES and not losses and n_lang >= KEEP_LANGUAGES})
    keep = len(runs) == 2 and all(r["ok"] for r in runs)
    return {"verdict": f"keep {name}" if keep else "keep 6d", "runs": runs}


def pick_cell(recall):
    """{(K, depth, prefix on): dev recall@50} -> the cell to rerank: best recall; ties go to K=60,
    then depth 50, then no prefix (brief F1)."""
    return min(recall, key=lambda c: (-recall[c], c[0] != 60, c[1] != 50, c[2]))


def rerank_pool(q, entries, texts, cache, scorer, label, override=None):
    """The live rerank.rerank over the pool (stable: equal scores keep the fused order); each score comes
    from `override` (run 2's re-scored pairs), else the cache, else the scorer (then cached)."""
    import rerank as RR
    override = override or {}

    def score(question, batch):
        got = cache.scores(q, batch, scorer, label)
        return [override.get((q["id"], sha(t)), s) for t, s in zip(batch, got)]
    ranked = RR.rerank(q["question"], [dict(e, text=texts[e["id"]]) for e in entries], score, depth=POOL)
    return [{k: v for k, v in e.items() if k != "text"} for e in ranked]


def trial_sample(lengths, seed, frac=0.01, longest=64, strata=10):
    """Trial inputs (sorted indices): the `longest` longest always, plus round(frac x n) picks spread
    evenly over `strata` length strata of the rest (seeded), so long inputs are in the sample."""
    import random
    rng = random.Random(seed)
    order = sorted(range(len(lengths)), key=lambda i: -lengths[i])  # longest first, ties in input order
    keep, rest = order[:longest], order[longest:]
    n = round(frac * len(lengths))
    size, extra = divmod(len(rest), strata)
    start, picks = 0, []
    for s in range(strata):
        part = rest[start:start + size + (s < extra)]
        start += len(part)
        picks += rng.sample(part, n // strata + (s < n % strata)) if part else []
    return sorted(set(keep) | set(picks))


def run_match(run1, run2, tol):
    """Run 2's re-scored values against run 1 on the same keys: max abs diff, match when <= tol."""
    import numpy as np
    worst = max((float(np.max(np.abs(np.asarray(v, np.float64) - np.asarray(run1[k], np.float64)))) for k, v in run2.items()),
                default=0.0)
    return {"compared": len(run2), "max_abs_diff": worst, "tol": tol, "match": worst <= tol}
