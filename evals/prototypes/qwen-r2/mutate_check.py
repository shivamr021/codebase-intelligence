"""Test tooling (not product code): Mutation Check. Each realistic mutation is applied in place, the suite
runs, then the file is restored and its sha256 checked. A mutation the suite does not catch is listed.
Run: ../rerankers/.venv/bin/python -B mutate_check.py   (exit 0 = every mutation caught)"""
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M = [
    ("r2lib.py", "if n < len(lines):", "if True:", "torn last line made fatal"),
    ("r2lib.py", "fh.truncate(good)", "fh.flush()", "torn tail not cut off"),
    ("r2lib.py", 'if row.get("fp") != self.fp:', "if False:", "foreign settings line reused"),
    ("r2lib.py", 'if json.loads(lines[0]).get("fp") != self.fp:', "if False:", "file header check off"),
    ("r2lib.py", "key=lambda i: -scores[pool[i]])]", "key=lambda i: (-scores[pool[i]], -i))]", "ties break against pool order"),
    ("r2lib.py", "return set(ranked(pool, scores)[:5])", "return set(ranked(pool, scores)[:6])", "rank-6 set"),
    ("r2lib.py", "rank5(pools[q], var[q]) == rank5", "rank5(pools[q], ref[q]) == rank5", "match always true"),
    ("r2lib.py", 'return min(ok, key=lambda r: r["s_per_q"])', 'return max(ok, key=lambda r: r["s_per_q"])', "pick the slowest"),
    ("r2lib.py", 'if r["match"] and all(r["match"].values())]', 'if sum(r["match"].values()) >= 0.99 * len(r["match"])]', "pick bar 99%"),
    ("r2lib.py", 'ok = [r for r in rows if', 'ok = [r for r in rows if True or', "pick ignores the canary"),
    ("r2lib.py", "out[b] = max(out.get(b, 0.0), abs(var[k] - s))", "out[b] = min(out.get(b, 1.0), abs(var[k] - s))", "drift band = smallest gap"),
    ("r2lib.py", "return sum(n >= e for e in edges)", "return sum(n > e for e in edges)", "band edge off by one"),
    ("r2lib.py", "s16[p] - drift[p] <= hi", "s16[p] - drift[p] < hi", "band edge excluded"),
    ("r2lib.py", "r5, r6 = order[4], order[5]", "r5, r6 = order[3], order[4]", "line at ranks 4-5"),
    ("r2lib.py", "if s16[p] - drift[p] <= hi and s16[p] + drift[p] >= lo]", "if s16[p] <= hi and s16[p] >= lo]", "piece's own drift ignored"),
    ("r2lib.py", "order = sorted(tokens, key=lambda q: (tokens[q], q))", "order = sorted(tokens)", "canary bands by name, not tokens"),
    ("r2lib.py", "return miss + fragile + [", "return fragile + miss + [", "fragile hits before misses"),
    ("r2lib.py", "rank6d[q] in (4, 5)]", "rank6d[q] in (3, 4, 5)]", "fragile = ranks 3-5"),
    ("r2model.py", "log_softmax(pair, dim=1)[:, 1]", "log_softmax(pair, dim=1)[:, 0]", "yes and no swapped"),
    ("r2model.py", "return h[torch.arange(h.shape[0]), idx]", "return h[:, -1]", "last position, not last real token"),
    ("r2model.py", "if self.sort else list(range(n))", "if False else list(range(n))", "length sort off"),
    ("r2model.py", "for i, s in zip(chunk, yes_prob", "for i, s in zip(sorted(chunk), yes_prob", "scores put back in the wrong order"),
    ("r2model.py", "torch.ones(len(chunk), p, dtype=mask.dtype)", "torch.zeros(len(chunk), p, dtype=mask.dtype)", "prefix masked out"),
    ("r2model.py", "common_prefix_len(ids) if self.share else 0", "0", "prefix never shared"),
    ("r2model.py", "cap = 0, min(map(len, ids)) - 1", "cap = 0, min(map(len, ids))", "prefix may swallow a whole piece"),
    ("r2model.py", '"right" if p else "left"', '"left"', "left pad after the prefix cache"),
    ("run2.py", '    if v == "A":\n        return st\n', '    if v == "A":\n        return dict(st, variant="A")\n', "A loses the round-1 fingerprint"),
    ("run2.py", 'fp32_net=band if s["net"] else None', "fp32_net=None", "F cache key ignores the band"),
    ("run2.py", 'dtype="bfloat16" if s["bf16"] else "float32"', 'dtype="float32"', "bf16 not in the settings"),
]


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    py = os.path.join(os.path.dirname(HERE), "rerankers", ".venv", "bin", "python")
    missed = []
    for f, old, new, label in M:
        path = os.path.join(HERE, f)
        src, before = open(path).read(), sha(path)
        if src.count(old) != 1:
            print(f"SKIPPED (pattern count {src.count(old)}) {label}")
            missed.append(label)
            continue
        try:
            open(path, "w").write(src.replace(old, new))
            r = subprocess.run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_r2.py"], cwd=HERE, env=env,
                               capture_output=True, text=True)
        finally:
            open(path, "w").write(src)
        assert sha(path) == before, f"{f} not restored"
        failed = [ln.split("::")[1].split(" ")[0] for ln in r.stdout.splitlines() if ln.startswith("FAILED")]
        print(f"{'CAUGHT ' if r.returncode else 'SURVIVED'} {f}: {label} -> {', '.join(failed) or '-'}")
        if not r.returncode:
            missed.append(label)
    print(f"mutations {len(M)}; survived or skipped: {len(missed)}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
