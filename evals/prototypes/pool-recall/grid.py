"""F1 grid (.venv-app): span recall@50 of the fused 50 for the 8 cells, per set; pick by dev (pool.pick_cell).
Usage: grid.py <F1-run-dir> <n>  (reads <dir>/run-<n>/legs.json, writes <dir>/run-<n>/grid.json; prints dev only)"""
import json
import os
import sys

import arms

R, pool = arms.R, arms.pool


def main(run_dir, n):
    S, corpus = arms.query_sets(), arms.Corpus()
    legs = R.load_json(os.path.join(run_dir, f"run-{n}", "legs.json"))["legs"]
    out = {"run": n, "cells": {}}
    dev50 = {}
    for k, d, p in arms.CELLS:
        vec = "vector_on" if p else "vector"
        row = {}
        for part, qs in S.items():
            fused = {q["id"]: {"fused50": pool.fuse([legs[q["id"]][vec], legs[q["id"]]["bm25"]], k, d)} for q in qs}
            ranks = pool.leg_ranks(qs, fused, corpus.by_id)
            row[part] = {"recall50": pool.recall_counts(ranks, ks=(50,))["fused50"][50],
                         "p1": {i: ranks[i]["fused50"] for i in arms.P1 if i in ranks}}
        out["cells"][f"{k},{d},{int(p)}"] = row
        dev50[(k, d, p)] = row["dev"]["recall50"]
    pick = pool.pick_cell(dev50)
    out["pick"] = f"{pick[0]},{pick[1]},{int(pick[2])}"
    out["network_calls"] = len(R.NETWORK_CALLS)
    arms.save(os.path.join(run_dir, f"run-{n}", "grid.json"), out)
    for c, row in out["cells"].items():
        print(c, "dev recall@50", row["dev"]["recall50"], json.dumps(row["dev"]["p1"]))
    print("pick", out["pick"])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
