"""Mutation Check: each realistic mutation is applied in place (backup first, restored after, sha256
checked), then the suite that covers it runs; a mutation must turn it red. Usage: .venv/bin/python -B mutate.py"""
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = [os.path.join(HERE, "..", ".venv-app", "bin", "python"), "test_lane.py"]
LANE = [os.path.join(HERE, ".venv", "bin", "python"), "test_scoring.py"]
M = [  # (name, file, old, new, suite)
    ("torn last line fatal", "scorecache.py", "if n < len(lines):", "if True:", APP),
    ("torn tail not cut off", "scorecache.py", "fh.truncate(good)", "pass", APP),
    ("settings check off", "scorecache.py", 'if row.get("settings") != settings:', "if False:", APP),
    ("resume re-scores all", "scorecache.py", "if (p[\"q\"], p[\"id\"]) not in cache.scores]", "]", APP),
    ("fixes bar 5", "keeprule.py", "KEEP_FIXES, KEEP_LANGUAGES = 6, 3", "KEEP_FIXES, KEEP_LANGUAGES = 5, 3", APP),
    ("languages bar 2", "keeprule.py", "KEEP_FIXES, KEEP_LANGUAGES = 6, 3", "KEEP_FIXES, KEEP_LANGUAGES = 6, 2", APP),
    ("losses ignored", "keeprule.py", "and not losses and", "and", APP),
    ("run 1 only", "keeprule.py", 'all(r["ok"] for r in runs)', 'runs[0]["ok"]', APP),
    ("fixes and losses swapped", "keeprule.py", "if new[x[\"id\"]] and not old[x[\"id\"]]]", "if old[x[\"id\"]] and not new[x[\"id\"]]]", APP),
    ("match tol 1e-3", "keeprule.py", "MATCH_TOL = 1e-4", "MATCH_TOL = 1e-3", APP),
    ("match uses min diff", "keeprule.py", "diff = max(", "diff = min(", APP),
    ("re-sort worst first", "evallane.py", "lambda q, ts: [by_text[t] for t in ts]", "lambda q, ts: [-by_text[t] for t in ts]", APP),
    # "k=10 inside in_top5" is an equivalent mutation (in_top5 drops ranks over 5), so the cut moves past the guard:
    ("hit cut at 6", "evallane.py", "R.in_top5(R.first_hit_rank(x, ranked[x[\"id\"]], k=5, hit=R.span_hit))",
     "R.first_hit_rank(x, ranked[x[\"id\"]], k=6, hit=R.span_hit) is not None", APP),
    ("every query a hit", "evallane.py", "return {x[\"id\"]: R.in_top5(", "return {x[\"id\"]: True or R.in_top5(", APP),
    ("yes and no swapped", "scoring.py", "[last[:, no_id], last[:, yes_id]]", "[last[:, yes_id], last[:, no_id]]", LANE),
    ("first position read", "scoring.py", "last = logits[:, -1, :]", "last = logits[:, 0, :]", LANE),
    ("prompt lines joined", "scoring.py", '"<Instruct>: {instruction}\\n<Query>', '"<Instruct>: {instruction} <Query>', LANE),
    ("gte cut at 512", "scoring.py", "MAX_LENGTH = 8192", "MAX_LENGTH = 512", LANE),
    ("gte pair reversed", "scoring.py", "pairs = [[query, t] for t", "pairs = [[t, query] for t", LANE),
    ("gte sigmoid", "scoring.py", ".logits.view(-1).float().tolist()", ".logits.view(-1).float().sigmoid().tolist()", LANE),
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


rows, bad = [], 0
for name, f, old, new, suite in M:
    path = os.path.join(HERE, f)
    src = open(path).read()
    if src.count(old) != 1:
        print(f"SKIP {name}: pattern found {src.count(old)} times")
        bad += 1
        continue
    before, bak = sha(path), path + ".mutbak"
    shutil.copyfile(path, bak)
    try:
        open(path, "w").write(src.replace(old, new))
        r = subprocess.run(suite[:1] + ["-m", "pytest", "-q", "-p", "no:cacheprovider", suite[1]], cwd=HERE,
                           capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        failed = [ln.split(" - ")[0].replace("FAILED ", "") for ln in r.stdout.splitlines() if ln.startswith("FAILED")]
    finally:
        shutil.move(bak, path)
    assert sha(path) == before, f"restore failed for {f}"
    killed = r.returncode != 0
    bad += not killed
    rows.append(f"| {name} | `{f}` | {'killed' if killed else 'SURVIVED'} | {', '.join(t.split('::')[-1] for t in failed) or '-'} |")
print("| mutation | file | result | tests that turned red |\n|---|---|---|---|")
print("\n".join(rows))
print(f"survived or skipped: {bad}")
sys.exit(1 if bad else 0)
