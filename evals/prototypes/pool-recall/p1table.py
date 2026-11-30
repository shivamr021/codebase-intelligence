"""Per-id table for the 7 P1 ids (.venv-app): first strict hit rank in each leg (top 200), in the arm's fused 50
and after rerank (of 50), run 1 and run 2. Usage: p1table.py <F1-dir> <F2-dir> <out.json>"""
import json
import os
import sys

import arms

R, pool = arms.R, arms.pool


def main(f1, f2, out):
    S, corpus = arms.query_sets(), arms.Corpus()
    qs = [q for q in S["dev"] if q["id"] in arms.P1]
    res = {}
    for n in (1, 2):
        legs = {d: R.load_json(os.path.join(d, f"run-{n}", "legs.json"))["legs"] for d in (f1, f2)}
        arm = {"F1": R.load_json(os.path.join(f1, f"run-{n}", "F1.json")), "F2": R.load_json(os.path.join(f2, f"run-{n}", "F2.json"))}
        ids = {q["id"]: {"vector": legs[f1][q["id"]]["vector"], "vector_on": legs[f1][q["id"]]["vector_on"],
                         "bm25": legs[f1][q["id"]]["bm25"], "cre": legs[f2][q["id"]]["cre"],
                         "F1_fused50": arm["F1"]["pools"][q["id"]], "F2_fused50": arm["F2"]["pools"][q["id"]],
                         "F1_reranked": [e["id"] for e in arm["F1"]["scores"]["dev"]["ranked"][q["id"]]],
                         "F2_reranked": [e["id"] for e in arm["F2"]["scores"]["dev"]["ranked"][q["id"]]]} for q in qs}
        res[f"run-{n}"] = pool.leg_ranks(qs, ids, corpus.by_id)
    res["runs_equal"] = res["run-1"] == res["run-2"]
    arms.save(out, res)
    cols = list(next(iter(res["run-1"].values())))
    print("id | " + " | ".join(cols))
    for i in arms.P1:
        print(i + " | " + " | ".join(str(res["run-1"][i][c] if res["run-1"][i][c] is not None else "-") for c in cols))
    print("runs_equal", res["runs_equal"])


if __name__ == "__main__":
    main(*sys.argv[1:])
