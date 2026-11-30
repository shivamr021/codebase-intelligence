"""Lane qf-p4-lab2-qwen pure helpers (no torch): score cache, rank-5 sets, pick rule, drift band,
F rescore set, canary and timing samples. Imported by the lane .venv and P4/.venv-app scripts."""
import hashlib
import json
import os
import sys


def fingerprint(settings):
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()


class SettingsMismatch(RuntimeError):
    """The cache file header holds other settings."""


class Cache:
    """JSONL: line 1 {"settings", "fp"} (round-1 readers use it), then {"fp", "q", "id", "h", "s"} per
    scored piece, one whole line per append, flushed and fsynced."""

    def __init__(self, path, settings):
        self.path, self.settings, self.fp = path, settings, fingerprint(settings)
        self.scores, self.by_hash, self.foreign = {}, {}, 0
        if not os.path.exists(path):
            self._append({"settings": settings, "fp": self.fp})
            return
        with open(path, "rb") as fh:
            lines = fh.readlines()
        if json.loads(lines[0]).get("fp") != self.fp:
            raise SettingsMismatch(f"{path} holds other settings: {lines[0][:200]!r}")
        good = len(lines[0])  # byte offset after the last whole line
        for n, raw in enumerate(lines[1:], start=2):
            try:
                if not raw.endswith(b"\n"):
                    raise ValueError("no newline")
                row = json.loads(raw)
            except ValueError:
                if n < len(lines):
                    raise RuntimeError(f"cache torn at line {n}: {path}")
                print(f"cache: skipped torn last line {n} of {path}", file=sys.stderr)
                with open(path, "r+b") as fh:
                    fh.truncate(good)  # the next append starts on a clean line
                break
            good += len(raw)
            if row.get("fp") != self.fp:  # a line written under other settings is never reused
                self.foreign += 1
                continue
            self._keep(row)

    def _append(self, row):
        with open(self.path, "a") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    def _keep(self, row):
        self.scores[(row["q"], row["id"])] = row["s"]
        self.by_hash[(row["q"], row["h"])] = row["s"]

    def add(self, q, cid, h, s):
        row = {"fp": self.fp, "q": q, "id": cid, "h": h, "s": float(s)}
        self._append(row)
        self._keep(row)


def ranked(pool, scores):
    """Pool ids best score first; equal scores keep the pool order (shared/rerank.py:15)."""
    return [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[pool[i]])]


def rank5(pool, scores):
    return set(ranked(pool, scores)[:5])


def rank5_match(pools, ref, var):
    """{qid: True when the variant's rank-5 set equals the reference's} over the questions in `var`."""
    return {q: rank5(pools[q], var[q]) == rank5(pools[q], ref[q]) for q in var}


def pick(rows):
    """Pick rule (fixed before timing): the fastest variant (lowest s/query at 8 threads) whose rank-5
    sets match A on 100% of canary questions; none match -> A."""
    ok = [r for r in rows if r["match"] and all(r["match"].values())]
    return min(ok, key=lambda r: r["s_per_q"])["variant"] if ok else "A"


def band(n, edges):
    """Length band of an input of n tokens: the number of band edges at or below n."""
    return sum(n >= e for e in edges)


def drift_bands(ref, var, length, edges):
    """{band: max |var - ref|} over the canary pairs in that band."""
    out = {}
    for k, s in ref.items():
        b = band(length[k], edges)
        out[b] = max(out.get(b, 0.0), abs(var[k] - s))
    return out


def rescore_set(pool, s16, drift):
    """Variant F: pool ids (pool order) to redo in fp32. With bf16 rank 5 at s5 and rank 6 at s6, a
    piece is redone when [s - d, s + d] touches [s6 - d6, s5 + d5] (edges included); d = its band's drift."""
    if len(pool) <= 5:  # no rank 6: every piece is in the top 5 whatever its score, so none can cross
        return []
    order = ranked(pool, s16)
    r5, r6 = order[4], order[5]
    lo, hi = s16[r6] - drift[r6], s16[r5] + drift[r5]
    return [p for p in pool if s16[p] - drift[p] <= hi and s16[p] + drift[p] >= lo]


def canary(tokens, bands, seed):
    """One whole question per band of total input tokens ({qid: tokens}), seeded; shortest band first."""
    import random
    rng = random.Random(seed)
    order = sorted(tokens, key=lambda q: (tokens[q], q))
    size = len(order) / bands
    return [rng.choice(order[round(b * size):round((b + 1) * size)]) for b in range(bands)]


def score_order(qids, rank6d):
    """Run order (ADHD shortlist 1): dev misses under 6d (rank None or over 5), then fragile dev hits
    (6d rank 4-5), then every other question in file order. `rank6d` holds dev questions only."""
    miss = [q for q in qids if q in rank6d and (rank6d[q] is None or rank6d[q] > 5)]
    fragile = [q for q in qids if q in rank6d and rank6d[q] in (4, 5)]
    return miss + fragile + [q for q in qids if q not in miss and q not in fragile]
