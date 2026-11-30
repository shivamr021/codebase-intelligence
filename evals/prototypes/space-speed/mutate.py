"""Mutation Check (writing-good-tests.md): each realistic mutation of the lane's new scoring, cache, keep-rule
(gate, fixes/losses, re-sort) and timing code, applied to a temp copy; the test suite must go red for each.
Run: .venv/bin/python -B mutate.py  -> logs/mutate.out (originals are never changed)."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
M = [
    ("marks.py", "ratio > NOISY_RATIO", "ratio >= NOISY_RATIO", "NOISY at exactly 1.15"),
    ("marks.py", "NOISY_RATIO = 1.15", "NOISY_RATIO = 1.2", "wrong NOISY constant"),
    ('marks.py', 'line.startswith("some ")', 'line.startswith("full ")', "reads the `full` pressure line"),
    ("marks.py", "avg10 > VOID_PRESSURE", "avg10 >= VOID_PRESSURE", "VOID-LOAD at exactly 5"),
    ("marks.py", "and int(f[4]) in ancestors", "", "lock held by any process counts"),
    ("marks.py", "and f[5] == want", "and f[5].endswith(':' + str(inode))", "lock device ignored"),
    ("marks.py", "v[3] + v[4]", "v[3]", "iowait counted as busy"),
    ("marks.py", "max(m1[\"peak_rss_mb\"], m2[\"peak_rss_mb\"])", "min(m1[\"peak_rss_mb\"], m2[\"peak_rss_mb\"])", "lower peak RSS kept"),
    ("marks.py", "/ m[\"pairs\"] * pieces", "/ m[\"pairs\"]", "s/pair reported as s/query"),
    ("marks.py", "if cpu_set(allowed) != cpu_set(asked):", "if not cpu_set(asked) <= cpu_set(allowed):", "wider CPU set accepted"),
    ("marks.py", "len(point) > len(best[0])", "False", "first mount wins, not the longest"),
    ("marks.py", 'path.startswith(point.rstrip("/") + "/")', "path.startswith(point)", "mount prefix not on a folder boundary"),
    ("variants.py", "head = sorted(pool[:k]", "head = sorted(pool", "V5 re-sorts all 50"),
    ("variants.py", "(list(pool[k:]) if keep_tail else [])", "list(pool[k:])", "V6 keeps 31-50"),
    ("variants.py", "key=lambda c: -scores[c])", "key=lambda c: (-scores[c], -pool.index(c)))", "ties broken against fusion order"),
    ("variants.py", "        if got != settings:\n            raise SettingsMismatch", "        if False:\n            raise SettingsMismatch", "cache settings never checked"),
    ("variants.py", "diff <= tol and not flat", "diff <= tol", "constant scorer passes the gate"),
    ("variants.py", "diff = max(abs(new[k] - ref[k]) for k in ref)", "diff = sum(abs(new[k] - ref[k]) for k in ref) / len(ref)", "gate uses the mean diff"),
    ("variants.py", "            out[i] = s\n        return out", "            out[i] = s\n        return got", "V1 scores left in sorted order"),
    ("variants.py", "key=lambda i: self.length(query, texts[i]))", "key=lambda i: -self.length(query, texts[i]))", "V1 sorts longest first"),
    ("variants.py", "if lengths[p] > cap]", "if lengths[p] >= cap]", "V4 re-scores pieces of exactly the cap"),
    ("variants.py", "if arm[q] and not base[q])", "if base[q] and not arm[q])", "fixes counted as losses"),
    ("variants.py", "if k in self.inputs}", "}", "ONNX fed inputs the graph lacks"),
    ("variants.py", "return_tensors=\"np\", max_length=self.max_length)", "return_tensors=\"np\", max_length=8192)", "V4 cap ignored on the ONNX path"),
    ("variants.py", "model.to(getattr(torch, dtype))", "model", "V3 runs fp32"),
    ("sample.py", "return [p for q in chosen for p in pairs if p[0] == q and p in pick]", "return sorted(pick, key=lambda p: band[p])", "sample not grouped by question"),
    ("sample.py", "pick |= set(rng.sample([p for p in pairs if p[0] in keep and band[p] == b], per_band))", "pick |= {p for p in pairs if p[0] in keep and band[p] == b}", "whole questions, not equal per band"),
]


def run(tmp):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf", "test_speed.py"], cwd=tmp,
                       capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, sorted(set(re.findall(r"FAILED test_speed\.py::(\w+)", r.stdout)))


def main():
    lines, caught = [], 0
    for f, old, new, what in M:
        with tempfile.TemporaryDirectory() as tmp:
            for g in ("marks.py", "variants.py", "sample.py", "test_speed.py", "pytest.ini"):
                shutil.copy(os.path.join(HERE, g), tmp)
            src = open(os.path.join(tmp, f)).read()
            if src.count(old) != 1:
                lines.append(f"BAD-MUTATION {f}: {old!r} found {src.count(old)} times")
                continue
            open(os.path.join(tmp, f), "w").write(src.replace(old, new))
            rc, failed = run(tmp)
        caught += rc != 0
        lines.append(f"{'CAUGHT' if rc else 'MISSED'} | {f} | {what} | {', '.join(failed) or '-'}")
    lines.append(f"mutations {len(M)} caught {caught}")
    with open(os.path.join(HERE, "logs", "mutate.out"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if caught == len(M) else 1


if __name__ == "__main__":
    sys.exit(main())
