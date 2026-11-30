"""Mutation Check for lt_core.py / lt_cache.py (the lane's new scoring, cache and keep-rule code).
Each mutant is written in place, the tests run, the file is restored from a backup (always, in `finally`).
KILLED = a test went red. Run only while no other lane process imports these files.
Usage: P4/.venv-app/bin/python -I -B mutate_lt.py > mutation.json"""
import json
import os
import re
import shutil
import subprocess
import sys

LANE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(LANE)
PY = os.path.join(P4, ".venv-app", "bin", "python")

M = [  # (file, old, new, what it breaks)
    ("lt_core.py", "return lang.display_name() if lang.is_valid() else None", "return lang.display_name()", "name for an invalid code (kh -> 'Unknown language [kh]')"),
    ("lt_core.py", "GATE_MIN_SHARE = 0.8", "GATE_MIN_SHARE = 0.0", "locale-folder gate off"),
    ("lt_core.py", "GATE_MIN_FILES = 10", "GATE_MIN_FILES = 1", "locale-folder size gate off"),
    ("lt_core.py", "return toks + code_tokens(name) if name else toks", "return toks", "L1 name tokens never added"),
    ("lt_core.py", "return [ids[i] for i in order if scores[i] > 0]", "return [ids[i] for i in order]", "BM25 leg keeps zero-score chunks"),
    ("lt_core.py", "keys = [s + (delta if _words(name_of[i]) & qw else 0.0) if i in name_of else s for i, s in zip(order, scores)]",
     "keys = [s - (delta if _words(name_of[i]) & qw else 0.0) if i in name_of else s for i, s in zip(order, scores)]", "L2 boost sign flipped"),
    ("lt_core.py", "keys = [s + (delta if _words(name_of[i]) & qw else 0.0) if i in name_of else s for i, s in zip(order, scores)]",
     "keys = [s + (delta if i in name_of else 0.0) for i, s in zip(order, scores)]", "L2 boosts without a question-word match"),
    ("lt_core.py", "keys = [a - beta * b for a, b in zip(z, zw)]", "keys = [a + beta * b for a, b in zip(z, zw)]", "T1 rewards shared words"),
    ("lt_core.py", "if gated and not (len(scores) > 6 and scores[3] - scores[6] < GATE_GAP):", "if gated and not (len(scores) > 6 and scores[3] - scores[6] > GATE_GAP):", "T1 gate inverted"),
    ("lt_core.py", "GATE_GAP = 0.2", "GATE_GAP = 0.3", "T1 gate threshold moved"),
    ("lt_core.py", "return ([q for q in ids if arm_hits[q] and not base_hits[q]],\n            [q for q in ids if base_hits[q] and not arm_hits[q]])",
     "return ([q for q in ids if base_hits[q] and not arm_hits[q]],\n            [q for q in ids if arm_hits[q] and not base_hits[q]])", "fixes and losses swapped"),
    ("lt_core.py", "MIN_FIXES, MIN_LANGS = 6, 3", "MIN_FIXES, MIN_LANGS = 5, 3", "keep bar 5 fixes"),
    ("lt_core.py", "MIN_FIXES, MIN_LANGS = 6, 3", "MIN_FIXES, MIN_LANGS = 6, 2", "keep bar 2 languages"),
    ("lt_core.py", "len(fixes) >= MIN_FIXES and not losses and", "len(fixes) >= MIN_FIXES and", "keep rule ignores losses"),
    ("lt_core.py", 'return "KEEP" if runs and all(run_passes(r, lang_of) for r in runs) else "keep 6d"',
     'return "KEEP" if runs and any(run_passes(r, lang_of) for r in runs) else "keep 6d"', "one passing run is enough"),
    ("lt_core.py", "return {q[\"id\"]: R.in_top5(R.first_hit_rank(q, ranked[q[\"id\"]], k=5, hit=R.span_hit)) for q in queries}",
     "return {q[\"id\"]: True for q in queries}", "scorer marks every query a hit"),
    ("lt_core.py", "R.in_top5(R.first_hit_rank(q, ranked[q[\"id\"]], k=5, hit=R.span_hit))", "R.first_hit_rank(q, ranked[q[\"id\"]], k=10, hit=R.span_hit) is not None", "strict hit@5 counts hits down to rank 10"),
    ("lt_core.py", "idx = sorted(range(len(ids)), key=lambda i: -scores[i])", "idx = sorted(range(len(ids)), key=lambda i: scores[i])", "re-sort ascending"),
    ("lt_core.py", "def changed_questions(arm, base, depth=10):", "def changed_questions(arm, base, depth=5):", "changed counts only the top 5"),
    ("lt_core.py", "boosted = [s + (delta if i in name_of and _words(name_of[i]) & qw else 0.0) for i, s in zip(order, scores)]",
     "boosted = list(scores)", "S1 skips the L2 stage"),
    ("lt_core.py", "key = lambda r: (-r[1], r[3])          # noqa: E731\n        pool = zero", "key = lambda r: (-r[1], r[3])          # noqa: E731\n        pool = rows", "pick ignores the zero-loss rule"),
    ("lt_cache.py", "if row.get(\"fp\") != fp:", "if False:", "cache with other settings reused"),
    ("lt_cache.py", "            if last:\n                torn = n\n                break\n            raise TornCache", "            if True:\n                torn = n\n                break\n            raise TornCache", "torn middle line skipped"),
    ("lt_cache.py", "        if last and tail_open and n > 1:\n            torn = n", "        if False:\n            torn = n", "torn tail line parsed"),
    ("lt_cache.py", "if not self.has(qid, t) and h not in seen:", "if not self.has(qid, t):", "missing() repeats a text"),
    ("lt_cache.py", "os.link(tmp, path)", "os.replace(tmp, path)", "run JSON overwritten"),
]


def run_tests():
    p = subprocess.run([PY, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", os.path.join(LANE, "tests")],
                       cwd=P4, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    failed = re.findall(r"^FAILED (\S+)", p.stdout, re.M)
    return p.returncode, failed


def main():
    rc, _ = run_tests()
    if rc != 0:
        raise SystemExit("baseline tests are not green; no mutation run")
    rows = []
    for fn, old, new, what in M:
        path = os.path.join(LANE, fn)
        src = open(path).read()
        n = src.count(old)
        if n != 1:
            rows.append({"file": fn, "mutation": what, "status": f"BAD-MUTANT ({n} matches)"})
            continue
        shutil.copy(path, path + ".orig")
        try:
            open(path, "w").write(src.replace(old, new))
            rc, failed = run_tests()
        finally:
            shutil.move(path + ".orig", path)
        rows.append({"file": fn, "mutation": what, "status": "KILLED" if rc != 0 else "SURVIVED", "tests": failed})
    rc, _ = run_tests()
    print(json.dumps({"mutants": rows, "tests_green_after_restore": rc == 0}, indent=1))
    return 0 if all(r["status"] == "KILLED" for r in rows) and rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
