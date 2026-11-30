"""Printer for output-r6-code.md (.venv-app). Part 1 is the snapshot's own print_r5 over the four
hybrid runs (bge-small first), read through symlinks; part 2 adds recall@10/20/50, QAD19, the embed
facts and, with --heldout, the 40 held-out queries. Reads saved run files only."""
import json
import os
import sys

import wrapper
from models import MODELS

RUNS = os.path.join(wrapper.SHARED, "data", "runs")
STAMP = "20261119-182448-p4-r6-code"
KEYS = [c["key"] for c in MODELS.values()]
ARMS = ["bge-hybrid", *KEYS]


def run_dir(arm):
    return os.path.join(RUNS, f"{STAMP}-{'bge' if arm == 'bge-hybrid' else arm.replace('.', '-')}")


def link_dir():
    """print_r5 reads <dir>/run-<n>/<arm>.json: one symlink per arm and run to that arm's hybrid.json."""
    d = os.path.join(RUNS, f"{STAMP}-proposal", "print-120")
    for n in (1, 2):
        os.makedirs(os.path.join(d, f"run-{n}"), exist_ok=True)
        for arm in ARMS:
            dst = os.path.join(d, f"run-{n}", f"{arm}.json")
            if not os.path.lexists(dst):
                os.symlink(os.path.join(run_dir(arm), f"run-{n}", "hybrid.json"), dst)
    return d


def load(arm, n, name="hybrid.json"):
    with open(os.path.join(run_dir(arm), f"run-{n}", name)) as fh:
        return json.load(fh)


def facts(key, role, sub="", name="facts.json"):
    with open(os.path.join(wrapper.VECTORS, key, role + sub, name)) as fh:
        return json.load(fh)


def main(heldout=False):
    from rich.console import Console
    from rich.rule import Rule
    from rich.table import Table
    snap = wrapper.load_snapshot()
    snap.print_r5(ARMS, link_dir())
    c = Console(width=220)
    queries = snap.load_json(snap.R5_QUERIES)["queries"]
    runs = {a: [load(a, n) for n in (1, 2)] for a in ARMS}
    c.print(Rule("[bold yellow]Round 6 code models: depth, QAD19 (120 set), embed facts[/bold yellow]", style="yellow"))
    c.print("  The QAD18 table above is the snapshot's own printer (p < 0.05 against bge-hybrid); the decision here is QAD19 below.")
    t = Table(title="recall@10 / @20 / @50 over the saved top 50 (120 queries)", show_lines=True)
    for col in ("Arm", "span run 1", "span run 2", "unit run 1", "unit run 2"):
        t.add_column(col)
    for a in ARMS:
        cell = lambda r, h: "/".join(str(wrapper.depth(snap, queries, r["ranked"], hit=h)[f"recall@{k}"]) for k in (10, 20, 50))  # noqa: E731
        t.add_row(a, *(cell(r, snap.span_hit) for r in runs[a]), *(cell(r, snap.unit_hit) for r in runs[a]))
    c.print(t)
    strip = lambda r: {k: v for k, v in r.items() if k not in ("run", "seconds")}  # noqa: E731
    for a in ARMS:
        c.print(f"  Repeat runs {a}: " + ("stable (run 1 = run 2, seconds excluded)" if strip(runs[a][0]) == strip(runs[a][1]) else "DIFFER"))
    t = Table(title=f"QAD19, 120 set: strict span-hit@5 against bge-hybrid, sign test p < {wrapper.ALPHA:.4f}", show_lines=True)
    for col in ("Model", "flips run 1 (model hit, bge miss / reverse)", "flips run 2", "sign test p", "languages won",
                "span-hit@5 run 1 / run 2 (bge)", "120-set half"):
        t.add_column(col)
    half = {}
    for k in KEYS:
        d = wrapper.qad19_120([r["span_ranks"] for r in runs[k]], [r["span_ranks"] for r in runs["bge-hybrid"]], queries, snap)
        half[k] = d
        t.add_row(k, " / ".join(map(str, d["runs"][0]["flips"])), " / ".join(map(str, d["runs"][1]["flips"])), f"{d['p']:.6f}",
                  str(d["languages_won"]), f"{d['runs'][0]['hits']} / {d['runs'][1]['hits']} ({d['bge_hits']})",
                  "passes" if d["passed"] else "fails")
    c.print(t)
    t = Table(title="Embed facts (CPU, under contention: the round 6 lane shares the cores)", show_lines=True)
    for col in ("Model", "dim", "threads", "peak RSS MB passage / query", "index build s (passage embed)", "query embed s (160)",
                "s per query (embed + hybrid rank)", "cut passage / query", "vector bytes (stored chunks)", "run 2 sample max abs diff",
                "network_calls embed"):
        t.add_column(col)
    for mid, cfg in MODELS.items():
        k = cfg["key"]
        p, q, p2, q2 = facts(k, "passage"), facts(k, "query"), facts(k, "passage", "-run2"), facts(k, "query", "-run2")
        d2 = {role: facts(k, role, "-run2", "compare.json") for role in ("passage", "query")}
        dim = len(wrapper.model_embedder(mid)[1](queries[0]["question"]))
        stored = runs[k][0]["facts"]["stored"]
        rank_s = runs[k][0]["seconds"]["rank"]
        t.add_row(k, str(dim), str(p["threads"]), f"{p['peak_rss_mb']} / {q['peak_rss_mb']}", str(p["wall_seconds"]), str(q["wall_seconds"]),
                  f"{q['wall_seconds'] / 160 + rank_s / 120:.3f}", f"{p['cut']} / {q['cut']}", str(dim * 4 * stored),
                  f"{d2['passage']['max_abs_diff']:.2e} ({d2['passage']['compared']}) / {d2['query']['max_abs_diff']:.2e} ({d2['query']['compared']})",
                  str(sum(x["network_calls"] for x in (p, q, p2, q2))))
    c.print(t)
    c.print(f"  bge-small: dim 384, vector bytes {384 * 4 * runs['bge-hybrid'][0]['facts']['stored']}; scoring network_calls "
            f"{sum(r['network_calls'] for rs in runs.values() for r in rs)} over {2 * len(ARMS)} arm-runs")
    if heldout:
        print_heldout(snap, c, half)


def print_heldout(snap, c, half):
    from rich.table import Table
    hq = snap.load_json(wrapper.HELDOUT)["queries"]
    held = {a: [load(a, n, "hybrid-heldout.json") for n in (1, 2)] for a in ARMS}
    fmt = lambda x: f"{x['hit1']} / {x['hit5']} / {x['mrr']:.3f}"  # noqa: E731
    t = Table(title="Held-out, 40 queries (run 1): hit@1 / hit@5 / MRR@10", show_lines=True)
    t.add_column("Arm")
    for lang in snap.LANGUAGES:
        for kind in ("span", "unit"):
            t.add_column(f"{lang} {kind} inside / past / all")
    t.add_column("span-hit@5 / unit-hit@5 (of 40)")
    t.add_column("span recall@10/20/50")
    for a in ARMS:
        r = held[a][0]
        t.add_row(a, *(" | ".join(fmt(r[k][lang][p]) for p in ("inside", "past", "all")) for lang in snap.LANGUAGES for k in ("span", "unit")),
                  f"{sum(snap.in_top5(v) for v in r['span_ranks'].values())} / {sum(snap.in_top5(v) for v in r['unit_ranks'].values())}",
                  "/".join(str(wrapper.depth(snap, hq, r["ranked"])[f"recall@{k}"]) for k in (10, 20, 50)))
    c.print(t)
    strip = lambda r: {k: v for k, v in r.items() if k not in ("run", "seconds")}  # noqa: E731
    c.print("  Held-out repeat runs: " + "; ".join(f"{a} {'stable' if strip(held[a][0]) == strip(held[a][1]) else 'DIFFER'}" for a in ARMS)
            + f"; network_calls {sum(r['network_calls'] for rs in held.values() for r in rs)}")
    runs120 = {a: [load(a, n) for n in (1, 2)] for a in ARMS}
    queries = snap.load_json(snap.R5_QUERIES)["queries"]
    for k in KEYS:
        v = wrapper.qad19([r["span_ranks"] for r in runs120[k]], [r["span_ranks"] for r in runs120["bge-hybrid"]],
                          held[k][0]["span_ranks"], held["bge-hybrid"][0]["span_ranks"], queries, snap)
        c.print(f"  QAD19 {k}: 120-set half {'passes' if half[k]['passed'] else 'fails'}; held-out span-hit@5 "
                f"{sum(snap.in_top5(x) for x in held[k][0]['span_ranks'].values())} vs bge "
                f"{sum(snap.in_top5(x) for x in held['bge-hybrid'][0]['span_ranks'].values())} -> verdict: {v}")


if __name__ == "__main__":
    main("--heldout" in sys.argv)
