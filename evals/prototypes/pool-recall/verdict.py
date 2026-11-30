"""Keep rule and side tables (.venv-app). Baseline 6d = the gate's re-sort, proven equal to the saved 6d order
(160/160 + GitHub 40/40). Usage: verdict.py <gate-dir> <arm-run-dir> <arm> [dev|all]; dev prints dev only."""
import json
import os
import sys

import arms

R, pool = arms.R, arms.pool


def main(gate, run_dir, arm, show="dev"):
    S = arms.query_sets()
    base = [R.load_json(os.path.join(gate, f"run-{n}", "gate.json"))["scores"] for n in (1, 2)]
    new = [R.load_json(os.path.join(run_dir, f"run-{n}", f"{arm}.json")) for n in (1, 2)]
    out = {"arm": arm, "network_calls": [r["network_calls"] for r in new], "rescore": [r.get("rescore") for r in new], "sets": {}}
    out["verdict"] = pool.keep_rule(S["dev"], [r["scores"]["dev"]["span_ranks"] for r in new],
                                    [b["dev"]["span_ranks"] for b in base], arm)
    for part in (["dev"] if show == "dev" else list(S)):
        lang = {q["id"]: q["language"] for q in S[part]}
        rows = []
        for n in (0, 1):
            sc, b = new[n]["scores"][part], base[n][part]
            fixes, losses = pool.flips(S[part], sc["span_ranks"], b["span_ranks"])
            rows.append({"run": n + 1, "strict5": sc["strict5"], "alt5": sc["alt5"], "near10": sc["near10"], "unit5": sc["unit5"],
                         "base_strict5": b["strict5"], "base_alt5": b["alt5"], "base_near10": b["near10"], "base_unit5": b["unit5"],
                         "fixes": [(i, lang[i]) for i in fixes], "losses": [(i, lang[i]) for i in losses]})
        out["sets"][part] = rows
    if show == "all":
        out["p1"] = {i: {"run1_rank": new[0]["scores"]["dev"]["span_ranks"][i], "run2_rank": new[1]["scores"]["dev"]["span_ranks"][i],
                         "in_pool_run1": any(R.span_hit(c, q) for c in new[0]["scores"]["dev"]["ranked"][i])}
                     for i in arms.P1 for q in S["dev"] if q["id"] == i}
    arms.save(os.path.join(run_dir, f"verdict-{show}.json"), out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
