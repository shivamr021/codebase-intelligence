"""Result tables (P4/.venv-app). tables.py <run-dir> dev|all -> markdown on stdout (dev: held-out and GitHub stay unread).
Baselines: 6d = the gate re-sort (proven == saved 6d), F2 = pool-recall run, gte-6d = swap run; same metric code for all."""
import json
import os
import sys

import lab
from lab import GATE6D, GTE_RUN, F2_DIR, PARTS, R, arms, pool
from rankcore import hits_at_5, overlap, verdict

S = arms.query_sets()
LANG = {x["id"]: x["language"] for p in PARTS for x in S[p]}
ARMS = ["6d", "F2", "gte-6d", "gte-F2"]


def load(run_dir, n):
    mine = R.load_json(os.path.join(run_dir, f"run-{n}", "gte-F2.json"))
    return mine, {"6d": R.load_json(GATE6D.format(n=n))["scores"], "F2": R.load_json(F2_DIR.format(n=n))["scores"],
                  "gte-6d": {p: R.load_json(GTE_RUN.format(n=n))[p] for p in PARTS}, "gte-F2": mine["scores"]}


def hits(sc, part):
    return hits_at_5(sc[part]["span_ranks"])


def recall50(sc, part):
    return sum(v["all"]["50"] for v in sc[part]["recall"]["span"].values())


def fl(new, old, part):
    h1, h0 = hits(new, part), hits(old, part)
    return sorted(q for q in h1 if h1[q] and not h0[q]), sorted(q for q in h1 if h0[q] and not h1[q])


def tag(ids):
    return ", ".join(f"{i} ({LANG[i]})" for i in ids) or "-"


def main(run_dir, show):
    parts = ["dev"] if show == "dev" else list(PARTS)
    runs = {n: load(run_dir, n) for n in (1, 2)}
    out = []
    dev = S["dev"]
    v = verdict(dev, [hits(runs[n][1]["gte-F2"], "dev") for n in (1, 2)], [hits(runs[n][1]["6d"], "dev") for n in (1, 2)], "gte-F2")
    pk = pool.keep_rule(dev, [runs[n][1]["gte-F2"]["dev"]["span_ranks"] for n in (1, 2)], [runs[n][1]["6d"]["dev"]["span_ranks"] for n in (1, 2)], "gte-F2")
    out.append(f"KEEP RULE gte-F2 vs 6d (dev, both runs): **{v['verdict']}**; cross-check with pool-recall/pool.py keep_rule: {'same' if pk == v else 'DIFFERENT ' + str(pk)}")
    for n in (1, 2):
        out.append(f"- run {n}: fixes {len(v['runs'][n-1]['fixes'])} ({tag(v['runs'][n-1]['fixes'])}); losses {len(v['runs'][n-1]['losses'])} ({tag(v['runs'][n-1]['losses'])}); languages {v['runs'][n-1]['languages']}")
    for part in parts:
        size = len(S[part])
        out.append(f"\n### {part} ({size}) strict span-hit@5, with-alternates, near@10, unit-hit@5, recall@50")
        out.append("| arm | run | strict@5 | with-alt | near@10 | unit@5 | recall@50 |\n|---|---|---|---|---|---|---|")
        for a in ARMS:
            for n in (1, 2):
                sc = runs[n][1][a][part]
                out.append(f"| {a} | {n} | {sc['strict5']} | {sc['alt5']} | {sc['near10']} | {sc['unit5']} | {recall50(runs[n][1][a], part)} |")
        langs = sorted({x["language"] for x in S[part]})
        out.append("\nper-language hit@5 (run 1): " + "; ".join(
            f"{a}: " + ", ".join(f"{l} {sum(h for q, h in hits(runs[1][1][a], part).items() if LANG[q] == l)}/{sum(LANG[q] == l for q in hits(runs[1][1][a], part))}" for l in langs)
            for a in ARMS))
        for old in ("6d", "F2", "gte-6d"):
            for n in (1, 2):
                f, l = fl(runs[n][1]["gte-F2"], runs[n][1][old], part)
                out.append(f"- flips {part} gte-F2 vs {old}, run {n}: {len(f)} fixes [{tag(f)}]; {len(l)} losses [{tag(l)}]")
    out.append("\n### 4b fix-set overlap (dev; fixes vs 6d, run 1 / run 2)")
    for n in (1, 2):
        r = runs[n][1]
        fx = {a: set(fl(r[a], r["6d"], "dev")[0]) for a in ("F2", "gte-6d", "gte-F2")}
        o = overlap(fx["F2"], fx["gte-6d"], fx["gte-F2"])
        out.append(f"- run {n}: F2 only {len(o['f2_only'])} [{tag(o['f2_only'])}]; gte only {len(o['gte_only'])} [{tag(o['gte_only'])}]; both alone {len(o['both_alone'])} [{tag(o['both_alone'])}]; "
                   f"combination only (neither alone) {len(o['needs_both'])} [{tag(o['needs_both'])}]; combined {len(o['combined'])}; lost by combining {len(o['lost_by_combining'])} [{tag(o['lost_by_combining'])}]")
    out.append(f"\nnetwork_calls: run 1 {runs[1][0]['network_calls']}, run 2 {runs[2][0]['network_calls']}; run-2 match: {runs[2][0]['run2_match']}")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:3])
