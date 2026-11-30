"""One measured run of an arm (P4/.venv-app): the 200 saved pools re-sorted by the arm's cached scores
(run 2: run-1 cache with the re-scored sample laid over it), scored by shared/retrieval.py and the
replay's metric helpers (imported read only), written once to <run-dir>/run-<n>/<arm>.json.
Run: ../.venv-app/bin/python -B evaluate.py --arm A --n 1|2 --cache C [--run2 C2] --facts F[,F2] --run-dir D"""
import argparse
import json
import os
import sys

from evallane import HERE, R, hits5, resort
from scorecache import ScoreCache

sys.path.append("/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch")
import common  # noqa: E402  replay metric helpers (span5, alt5, unit5, near10), read only
from build_pairs import D6, GH_BASE, query_sets  # noqa: E402
from keeprule import runs_match  # noqa: E402


def header(path):
    with open(path) as fh:
        return json.loads(fh.readline())["settings"]


def load_pairs():
    texts = {}
    with open(os.path.join(HERE, "data", "pairs.jsonl")) as fh:
        for line in fh:
            p = json.loads(line)
            texts[p["id"]] = p["text"]
    return texts


def base_hits(sets, n):
    """6d strict span-hit@5 per question, saved runs: 6d-3 (dev, held-out), bge-gate 6d (GitHub)."""
    d6 = R.load_json(os.path.join(D6, f"run-{n}", "6d.json"))
    gh = R.load_json(os.path.join(GH_BASE, f"run-{n}", "6d.json"))
    ranked = {**d6["dev"]["ranked"], **d6["heldout"]["ranked"], **gh["github"]["ranked"]}
    return {p: hits5(qs, ranked) for p, qs in sets.items()}


def evaluate(arm, n, cache_path, run2_path, facts_paths):
    R.no_network()
    sets = query_sets()
    pools = R.load_json(os.path.join(HERE, "data", "pools.json"))["pools"]
    texts = load_pairs()
    st = header(cache_path)
    scores = dict(ScoreCache(cache_path, st).scores)
    match = None
    if n == 2:
        st2 = header(run2_path)
        if {k: v for k, v in st2.items() if k != "run"} != st:
            raise SystemExit(f"run-2 cache {run2_path} has other settings than run 1")
        again = ScoreCache(run2_path, st2).scores
        diff, ok, count = runs_match(scores, again)
        match = {"max_abs_diff": diff, "match": ok, "pairs": count, "tol": 1e-4, "file": run2_path}
        scores.update(again)
    allq = [x for qs in sets.values() for x in qs]
    ranked = resort(allq, pools, texts, scores)
    facts = [json.load(open(f)) for f in facts_paths]
    out = {"arm": arm, "run": n, "settings": st, "cache": cache_path, "cache_sha256": R.sha256_file(cache_path),
           "run2_match": match, "facts": facts,
           "network_calls": sum(f["network_calls"] for f in facts) + len(R.NETWORK_CALLS)}
    m = common.metrics({p: {x["id"]: ranked[x["id"]] for x in qs} for p, qs in sets.items()}, sets)
    base = base_hits(sets, n)
    for p, qs in sets.items():
        part = {x["id"]: ranked[x["id"]] for x in qs}
        out[p] = dict(R.r6_scores(qs, part), strict5=m[p]["span"], alt5=m[p]["alt"], unit5=m[p]["unit"],
                      near10=m[p]["near"], hits=m[p]["hits"], base_hits=base[p], ranked=part)
    return out


def write_once(path, obj):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    tmp = os.path.join(folder, f".{os.path.basename(path)}.{os.getpid()}.tmp")
    with open(tmp, "w") as fh:
        json.dump(obj, fh)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.link(tmp, path)  # write-once: an existing run JSON raises FileExistsError
    finally:
        os.unlink(tmp)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--n", type=int, required=True, choices=(1, 2))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--run2")
    ap.add_argument("--facts", required=True)
    ap.add_argument("--run-dir", required=True)
    a = ap.parse_args()
    res = evaluate(a.arm, a.n, a.cache, a.run2, a.facts.split(","))
    write_once(os.path.join(a.run_dir, f"run-{a.n}", f"{a.arm}.json"), res)
    print(f"{a.arm} run {a.n}: written; network_calls {res['network_calls']}; run2 {res['run2_match']}")
