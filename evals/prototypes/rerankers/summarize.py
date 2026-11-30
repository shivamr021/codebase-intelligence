"""Report tables (P4/.venv-app) from the written run JSONs. --dev-only prints the dev keep rule only
(written into report section 0 before held-out and GitHub are read).
Run: ../.venv-app/bin/python -B summarize.py <run-dir-gte> <run-dir-qwen> [--dev-only]"""
import json
import os
import sys

from evallane import R
from keeprule import keep_rule

ARMS = ("gte-6d", "qwen-6d")
SHORT = {"py": "python", "js": "javascript", "ts": "typescript", "tsx": "tsx"}
# ADHD-p4-rank-bias.md section 4 (:133, :137)
P3 = ["R4-tsx-09", "R5-js-04", "R6-py-02", "R6-tsx-02", "R6-ts-03"]
P7 = ["R4-py-15", "R5-ts-07", "R6-js-06", "R6-ts-03"]


def full(i):
    r, lang, n = i.split("-")
    return f"{r}-{SHORT[lang]}-{n}"


def load(d, arm, n):
    with open(os.path.join(d, f"run-{n}", f"{arm}.json")) as fh:
        return json.load(fh)


def langs(ids, lang):
    out = {}
    for i in ids:
        out.setdefault(lang[i], []).append(i)
    return "; ".join(f"{k}: {', '.join(v)}" for k, v in out.items()) or "-"


def dev_rule(runs, arm):
    dev = [{"id": q, "language": q.split("-")[1]} for q in runs[0]["dev"]["hits"]]
    return dev, keep_rule(dev, [r["dev"]["hits"] for r in runs], [r["dev"]["base_hits"] for r in runs], arm=arm)


def main(dirs, dev_only):
    for d, arm in zip(dirs, ARMS):
        if not d or not os.path.exists(os.path.join(d, "run-2", f"{arm}.json")):
            print(f"\n### {arm}: no 2 runs; no verdict")
            continue
        runs = [load(d, arm, n) for n in (1, 2)]
        dev, kr = dev_rule(runs, arm)
        lang = {x["id"]: x["language"] for x in dev}
        print(f"\n### {arm}\n\nVerdict: **{kr['verdict']}** (`{d}`)\n")
        print("| run | dev strict@5 | 6d | fixes | losses | fix languages | rule ok | network_calls | run-2 match |")
        print("|---|---|---|---|---|---|---|---|---|")
        for r, k in zip(runs, kr["runs"]):
            m = r["run2_match"]
            mt = "-" if m is None else f"max abs diff {m['max_abs_diff']:.3g} over {m['pairs']} pairs: {m['match']}"
            print(f"| {r['run']} | {r['dev']['strict5']}/120 | {sum(r['dev']['base_hits'].values())}/120 | "
                  f"{len(k['fixes'])}: {langs(k['fixes'], lang)} | {len(k['losses'])}: {langs(k['losses'], lang)} | "
                  f"{k['languages']} | {k['ok']} | {r['network_calls']} | {mt} |")
        same = all([e["id"] for e in runs[0][p]["ranked"][q]] == [e["id"] for e in runs[1][p]["ranked"][q]]
                   for p in ("dev", "heldout", "github") for q in runs[0][p]["ranked"])
        print(f"\nRun 1 order == run 2 order for all 200 questions (all 50): {same}")
        if dev_only:
            continue
        print("\n| set | arm strict@5 | 6d strict@5 | with-alternates | unit-hit@5 | near@10 | span recall@50 | per language hit@5 (py/js/ts/tsx) |")
        print("|---|---|---|---|---|---|---|---|")
        for p, n in (("dev", 120), ("heldout", 40), ("github", 40)):
            for r in runs:
                x = r[p]
                rec = sum(v["all"]["50"] for v in x["recall"]["span"].values())
                pl = "/".join(str(x["span"][g]["all"]["hit5"]) for g in R.LANGUAGES)
                print(f"| {p} run {r['run']} | {x['strict5']}/{n} | {sum(x['base_hits'].values())}/{n} | {x['alt5']} | "
                      f"{x['unit5']} | {x['near10']} | {rec} | {pl} |")
        print("\nFlip table (run 1; run 2 equal unless noted):\n")
        for p in ("dev", "heldout", "github"):
            for r in runs:
                h, b = r[p]["hits"], r[p]["base_hits"]
                fx = sorted(q for q in h if h[q] and not b[q])
                ls = sorted(q for q in h if b[q] and not h[q])
                print(f"- {p} run {r['run']}: FIXED {len(fx)} {', '.join(fx) or '-'}; REGRESSED {len(ls)} {', '.join(ls) or '-'}")
        print("\nP3 / P7 ids (strict span rank in the top 10, 6d -> arm, run 1):\n")
        r = runs[0]
        d6 = {}
        for p in ("dev", "heldout"):
            d6.update(R.load_json(os.path.join(R.DATA, "runs", "20261120-103916-p4-r6-6d-3", "run-1", "6d.json"))[p]["span_ranks"])
        for tag, ids in (("P3", P3), ("P7", P7)):
            for i in ids:
                q = full(i)
                p = "dev" if q in r["dev"]["span_ranks"] else "heldout"
                print(f"- {tag} {q} ({p}): rank {d6[q]} -> {r[p]['span_ranks'][q]}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args + [None] * (2 - len(args)), "--dev-only" in sys.argv)
