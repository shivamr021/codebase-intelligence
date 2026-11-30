"""Mutation Check: each mutant is applied to a scratch copy of code-models/ (never to the files the
runs read), both test files run there, and the mutant is KILLED when a test goes red.
Usage: mutate.py <scratch-dir>"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MUTANTS = [
    ("S1", "store.py", 'store_key(model_rev, role, prefix, text):\n    return _sha("\\0".join((model_rev, role, prefix, text)))',
     'store_key(model_rev, role, prefix, text):\n    return _sha("\\0".join((model_rev, prefix, text)))', "key drops role"),
    ("S2", "store.py", '"\\0".join((model_rev, role, prefix, text))', '"\\0".join((model_rev, role, text))', "key drops prefix"),
    ("S3", "store.py", '"\\0".join((model_rev, role, prefix, text))', '"\\0".join((role, prefix, text))', "key drops model revision"),
    ("S4", "store.py", "        if bad:\n", "        if False:\n", "stored text hash not re-checked"),
    ("S5", "store.py", '            raise MissingVector(f"no stored', '            return np.zeros(2, np.float32)\n            raise MissingVector(f"no stored', "miss returns a zero vector"),
    ("E1", "embed.py", "v = h[np.arange(h.shape[0]), last]", "v = h[:, -1]", "last-token reads the padding row"),
    ("E2", "embed.py", 'elif mode == "cls":\n        v = h[:, 0]', 'elif mode == "cls":\n        v = h.mean(1)', "cls pooled as mean"),
    ("E3", "embed.py", "m = mask.astype(np.float64)[:, :, None]", "m = np.ones_like(mask, dtype=np.float64)[:, :, None]", "mean over padding"),
    ("E4", "embed.py", 'prefix = cfg[f"{role}_prefix"]', 'prefix = cfg["query_prefix"]', "query prefix on every role"),
    ("E5", "embed.py", "unique = list(dict.fromkeys(texts))", "unique = list(texts)", "no dedupe"),
    ("E6", "embed.py", "todo = [t for t in unique if store_key(cfg[\"revision\"], role, prefix, t) not in store]", "todo = list(unique)", "stored texts embedded again"),
    ("E7", "embed.py", 'cut = sum(enc.count(prefix + t) > cfg["limit"] for t in unique)', "cut = 0", "cut never counted"),
    ("E8", "embed.py", 'h, m = enc.hidden([prefix + t for t in batch], cfg["limit"])', "h, m = enc.hidden([prefix + t for t in batch], 10 ** 9)", "limit not passed"),
    ("E9", "embed.py", 'enc = (loader or load)(model_id, cfg["revision"])', 'enc = (loader or load)(model_id, "main")', "unpinned revision"),
    ("E10", "embed.py", "    return v / np.linalg.norm(v, axis=1, keepdims=True)", "    return v", "no L2 normalization"),
    ("W1", "wrapper.py", '"hit5": sum(snap.in_top5(r) for r in ranks.values())', '"hit5": sum(r is not None and r <= 10 for r in ranks.values())', "hit@5 read at depth 10"),
    ("W2", "wrapper.py", "k=max(ks), hit=hit)", "k=max(ks) + 1, hit=hit)", "rank search one deeper (equivalent: recall still needs r <= k)"),
    ("W2b", "wrapper.py", "sum(r is not None and r <= k for r in ranks.values())", "sum(r is not None for r in ranks.values())", "recall ignores its depth"),
    ("W3", "wrapper.py", "snap.arm_rankings = functools.partial(snap.arm_rankings_r5, k=depth)", "snap.arm_rankings = snap.arm_rankings_r5", "top 10 kept, not 50"),
    ("W4", "wrapper.py", 'vec = queries.get(model_rev, "query", query_prefix, text).tolist()', 'vec = queries.get(model_rev, "query", "", text).tolist()', "query read without its prefix"),
    ("W5", "wrapper.py", "            if size != len(vec):\n", "            if False:\n", "no dimension check"),
    ("W6", "wrapper.py", "    if got != sha:\n        raise snap.GateFail", "    if False:\n        raise snap.GateFail", "held-out gate off"),
    ("W7", "wrapper.py", "ALPHA = 0.05 / 3", "ALPHA = 0.05", "alpha not split"),
    ("W8", "wrapper.py", 'passed=len(per_run) == 2 and all(r["ok"] for r in per_run)', 'passed=per_run[0]["ok"]', "run 1 only"),
    ("W9", "wrapper.py", "    held = sum(", "    held = True or sum(", "held-out clause dropped"),
    ("W10", "wrapper.py", ") >= sum(snap.in_top5(r) for r in heldout_bge.values())", ") > sum(snap.in_top5(r) for r in heldout_bge.values())", "held-out needs more, not as many"),
    ("W11", "wrapper.py", "and won >= 3 and p < ALPHA", "and p < ALPHA", "languages not checked"),
    ("W12", "wrapper.py", 'snap.R5_QUERIES = os.path.join(SHARED, "queries-r5.json")', "pass", "R5_QUERIES left on the snapshot folder"),
    ("W13", "wrapper.py", "sum(a.values()) > sum(b.values()) and won", "won", "total-beats-bge check dropped"),
]
TESTS = [(".venv/bin/python", ["test_store.py", "test_embed.py"]), ("../.venv-app/bin/python", ["test_wrapper.py"])]


def run_tests(cwd):
    red = []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for py, files in TESTS:
        r = subprocess.run([os.path.join(HERE, py), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", *files],
                           cwd=cwd, capture_output=True, text=True, env=env)
        if r.returncode:
            red.append(next((ln for ln in r.stdout.splitlines() if ln.startswith("FAILED") or ln.startswith("ERROR")), r.stdout[-200:]))
    return red


def main(scratch):
    os.makedirs(scratch, exist_ok=True)
    code = os.path.join(scratch, "code-models")
    if not os.path.lexists(os.path.join(scratch, "shared")):
        os.symlink(os.path.join(HERE, "..", "shared"), os.path.join(scratch, "shared"))
    for mid, f, old, new, what in MUTANTS:
        if os.path.exists(code):
            shutil.rmtree(code)
        shutil.copytree(HERE, code, ignore=shutil.ignore_patterns(".venv", "logs", "cards", "__pycache__"))
        path = os.path.join(code, f)
        src = open(path).read()
        if src.count(old) != 1:
            print(f"{mid} NOT APPLIED ({src.count(old)} matches): {what}")
            continue
        with open(path, "w") as fh:
            fh.write(src.replace(old, new))
        red = run_tests(code)
        print(f"{mid} {'KILLED' if red else 'SURVIVED'}: {what}" + (f" | {red[0]}" if red else ""))
    shutil.rmtree(code)
    print("clean copy:", "green" if not run_tests_clean(scratch) else "RED")


def run_tests_clean(scratch):
    code = os.path.join(scratch, "code-models")
    shutil.copytree(HERE, code, ignore=shutil.ignore_patterns(".venv", "logs", "cards", "__pycache__"))
    red = run_tests(code)
    shutil.rmtree(code)
    return red


if __name__ == "__main__":
    main(sys.argv[1])
