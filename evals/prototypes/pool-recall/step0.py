"""Step 0 (.venv-app): span recall@50 and @200 per leg from the saved legs (and the fused 6-base 50),
per set and for the 7 P1 ids. No model loads. Usage: step0.py <run-dir> <n> [--sets dev|all]"""
import json
import os
import sys

import arms

R, pool = arms.R, arms.pool


def main(run_dir, n, show):
    S, corpus = arms.query_sets(), arms.Corpus()
    legs = arms.saved_legs(n)
    base = R.load_json(os.path.join(arms.GATE_RUN.format(n=n), "6-base.json"))
    out = {"run": n, "legs_file": os.path.join(arms.GATE_RUN.format(n=n), "legs.json"), "sets": {}, "p1": {}}
    for p, qs in S.items():
        ids = {q["id"]: {"vector": [i for i, _ in legs[q["id"]]["vector"]], "bm25": [i for i, _ in legs[q["id"]]["bm25"]],
                         "fused50": [e["id"] for e in base[p]["ranked"][q["id"]]]} for q in qs}
        ranks = pool.leg_ranks(qs, ids, corpus.by_id)
        counts = pool.recall_counts(ranks, ks=(50, 200))
        either = {k: sum(any(r[x] is not None and r[x] <= k for x in ("vector", "bm25")) for r in ranks.values()) for k in (50, 200)}
        out["sets"][p] = {"n": len(qs), "recall": counts, "either_leg": either, "ranks": ranks}
        out["p1"].update({i: ranks[i] for i in arms.P1 if i in ranks})
    arms.save(os.path.join(run_dir, f"run-{n}", "step0.json"), out)
    for p in (["dev"] if show == "dev" else list(S)):
        s = out["sets"][p]
        print(p, s["n"], json.dumps(s["recall"]), "either", json.dumps(s["either_leg"]))
    for i, r in out["p1"].items():
        print(i, json.dumps(r))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "dev")
