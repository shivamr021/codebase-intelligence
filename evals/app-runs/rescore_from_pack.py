"""Free re-score from this pack only: no app, no Voyage calls, no network.

Runs the copied scorer rescore2_score.py on the saved ranked.json of the rescore2 run (app c0ddafa),
pointing it at the copied lab code (evals/prototypes) and the copied question records
(evals/questions/app-scoring/records-by-set.json) instead of the owner's machine paths.
Then compares the fresh totals and per-question hits with the saved result.json.

Usage: python evals/app-runs/rescore_from_pack.py OUT_DIR   (OUT_DIR must not exist)
Needs: the `tokenizers` package. Prints MISMATCHES=<n>; exit code 0 only when n == 0."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVALS = os.path.dirname(HERE)
RUN = os.path.join(HERE, "rescore2-run-1-c0ddafa")

sys.path.insert(0, HERE)
import rescore2_score as M  # noqa: E402

M.LAB = os.path.join(EVALS, "prototypes")
M.BY_SET = os.path.join(EVALS, "questions", "app-scoring", "records-by-set.json")


def main(out_dir):
    os.makedirs(out_dir)
    shutil.copy2(os.path.join(RUN, "ranked.json"), os.path.join(out_dir, "ranked.json"))
    M.main(out_dir)
    saved = json.load(open(os.path.join(RUN, "result.json")))
    fresh = json.load(open(os.path.join(out_dir, "result.json")))
    bad = [k for k in ("totals", "per_repo", "missing", "read_end_differs", "questions") if saved[k] != fresh[k]]
    print("SAVED  " + " ".join(f"{s} {a}/{b}" for s, (a, b) in saved["totals"].items()))
    print("FRESH  " + " ".join(f"{s} {a}/{b}" for s, (a, b) in fresh["totals"].items()))
    print(f"MISMATCHES={len(bad)} {bad}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
