"""Mutation Check: copy the lane's pure modules + tests to a scratch dir, apply one realistic bug at a time, run the
suite, print which tests turn red. A mutation nothing catches is reported as SURVIVED (exit 1).
Run: ../rerankers/.venv/bin/python -B mutate.py <scratch-dir>"""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MUTANTS = [  # (name, file, old, new)
    ("read_scores ignores settings", "cachelib.py", 'if header.get("settings") != settings:', "if False:"),
    ("read_scores parses the torn last line", "cachelib.py", 'if n == len(lines) + 1 and not raw.endswith(b"\\n"):', "if False:"),
    ("read_scores rewrites the cache it reads", "cachelib.py", "        row = json.loads(raw)\n        out[", "        open(path, 'ab').write(b'')\n        open(path, 'r+b').truncate(os.path.getsize(path) - len(raw))\n        row = json.loads(raw)\n        out["),
    ("plan_pairs reuses by text hash alone", "cachelib.py", 'key = (x["id"], hashlib', 'key = ("*", hashlib'),
    ("plan_pairs scores a pair once per pool set", "cachelib.py", "elif key not in seen:", "else:"),
    ("plan_pairs reuses nothing", "cachelib.py", "if key in cache:", "if False:"),
    ("rerank_ids sorts worst first", "rankcore.py", "key=lambda cid: -score(cid)", "key=lambda cid: score(cid)"),
    ("rerank_ids breaks ties by id", "rankcore.py", "key=lambda cid: -score(cid))", "key=lambda cid: (-score(cid), cid))"),
    ("rerank_ids defaults a missing score to 0", "rankcore.py", "scores[(qid, hashlib.sha256(texts[cid].encode()).hexdigest())]", "scores.get((qid, hashlib.sha256(texts[cid].encode()).hexdigest()), 0.0)"),
    ("hits_at_5 marks every query a hit", "rankcore.py", "r is not None and r <= 5", "True"),
    ("hits_at_5 cut at 6", "rankcore.py", "r <= 5", "r <= 6"),
    ("first_hit_ranks reports the last hit", "rankcore.py", "next((r for r, cid in enumerate(ids, start=1) if is_hit(q, cid)), None)", "next((r for r, cid in reversed(list(enumerate(ids, start=1))) if is_hit(q, cid)), None)"),
    ("verdict judges run 1 only", "rankcore.py", "return keep_rule(dev, arm_hits_runs, base_hits_runs, arm)", "return keep_rule(dev, arm_hits_runs[:1] * 2, base_hits_runs[:1] * 2, arm)"),
    ("verdict swaps arm and base", "rankcore.py", "return keep_rule(dev, arm_hits_runs, base_hits_runs, arm)", "return keep_rule(dev, base_hits_runs, arm_hits_runs, arm)"),
    ("overlap lists a both-fixed question under F2 only", "rankcore.py", "sorted(f2 - gte)", "sorted(f2)"),
    ("overlap forgets the F2 fixes in needs_both", "rankcore.py", "sorted(combined - f2 - gte)", "sorted(combined - gte)"),
    ("overlap drops fixes lost by combining", "rankcore.py", "sorted((f2 | gte) - combined)", "[]"),
]


def main(scratch):
    rows, survived = [], 0
    os.makedirs(scratch, exist_ok=True)
    link = os.path.join(scratch, "rerankers")  # rankcore.verdict finds keeprule.py two levels up from its own folder
    if not os.path.exists(link):
        os.symlink(os.path.join(os.path.dirname(HERE), "rerankers"), link)
    for name, fname, old, new in [("CONTROL (no mutation)", "cachelib.py", "import json", "import json")] + MUTANTS:
        d = os.path.join(scratch, re.sub(r"\W+", "-", name))
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        for f in ("cachelib.py", "rankcore.py", "test_gtef2.py"):
            shutil.copy(os.path.join(HERE, f), d)
        src = open(os.path.join(d, fname)).read()
        if old not in src:
            sys.exit(f"mutant '{name}': text not found in {fname}")
        open(os.path.join(d, fname), "w").write(("import os\n" if "os." in new else "") + src.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", "--tb=no", "-rf", d], capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        fails = re.findall(r"^FAILED \S+::(\S+)", r.stdout, re.M)
        if name.startswith("CONTROL"):
            if r.returncode != 0:
                sys.exit("control run fails: " + r.stdout[-800:])
            rows.append("| CONTROL (no mutation): suite passes | - | - |")
            continue
        survived += r.returncode == 0
        rows.append(f"| {name} | {fname} | {', '.join(fails) or 'SURVIVED'} |")
    print("| mutation | file | test that fails |\n|---|---|---|\n" + "\n".join(rows))
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
