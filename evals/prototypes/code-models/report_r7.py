"""Round 7 model 1: print every number of the report from the saved runs (.venv-app, read only).
--dev-only prints the dev 120 alone (the verdict is written before held-out and GitHub are read)."""
import json
import os
import subprocess
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

import wrapper_r7 as W

R = W.load_retrieval()
RUNS = os.path.join(W.SHARED, "data", "runs")
DIRS = {"bge-base": ("20261120-152608-p4-r7-bge-gate", "6-base"), "bge-6d": ("20261120-152608-p4-r7-bge-gate", "6d"),
        "m1-base": ("20261120-152608-p4-r7-m1-base", "6-base"), "m1-6d": ("20261120-152608-p4-r7-m1-6d", "6d")}
SAVED = {"bge-base": ("20261119-181439-p4-r6-base", "6-base"), "bge-6d": ("20261120-103916-p4-r6-6d-3", "6d")}
ALT = R.load_json("/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch/alternates.json")["alternates"]
Q = {"dev": R.load_json(R.R5_QUERIES)["queries"], "heldout": R.load_json(R.R6_HELDOUT)["queries"],
     "github": R.load_json(W.GITHUB)["queries"]}
con = Console(record=True, width=200)


def run(arm, n, root=DIRS):
    d, step = root[arm]
    return R.load_json(os.path.join(RUNS, d, f"run-{n}", f"{step}.json"))


def bar(n, of):
    p = n / of if of else 0
    style = "green" if p >= 0.8 else "yellow" if p >= 0.5 else "red"
    return f"[{style}]{'X' * round(10 * p)}{'.' * (10 - round(10 * p))}  {n}/{of}  ({p:.0%})[/{style}]"


def hits(res, part, qs, key="span_ranks"):
    return sum(R.in_top5(res[part][key][x["id"]]) for x in qs)


def recall50(res, part, qs):
    return sum(R.first_hit_rank(x, res[part]["ranked"][x["id"]], k=50, hit=R.span_hit) is not None for x in qs)


def chunk_map():
    doc, base = (R.load_json(os.path.join(R.DATA, f)) for f in ("r4-chunks-line-windows+name.json", "r4-chunks-baseline.json"))
    chunks, off, memo, out = R.resolve_texts(doc, base), R.pinned_offsets(), {}, {}
    for c in chunks:
        k = (c["file"], c["name"], c["text"])
        if k not in memo:
            memo[k] = R.read_end_line(c, off) - c["start_line"]
        out[R.fixed_chunk_id(c["repo"], c)] = dict(c, read_end_line=c["start_line"] + memo[k])
    return chunks, out


def main(dev_only):
    parts = ("dev",) if dev_only else ("dev", "heldout", "github")
    con.print(Panel("P4 round 7, model 1: jina-embeddings-v2-base-code under the kept 6d stack",
                    subtitle="2 runs x 4 arms x (120 dev + 40 held-out + 40 GitHub)" + (" -- DEV ONLY" if dev_only else "")))
    t = Table(title="Gate: wrapper rerun vs saved round-6 ranks (dev + held-out, all 50 per query)")
    for c in ("arm", "run", "queries differing", "dev span@5", "held-out span@5"):
        t.add_column(c)
    for arm in SAVED:
        for n in (1, 2):
            a, b = run(arm, n), run(arm, n, SAVED)
            diff = sum(a[p]["ranked"][q] != b[p]["ranked"][q] for p in ("dev", "heldout") for q in b[p]["ranked"])
            t.add_row(arm, str(n), str(diff), str(hits(a, "dev", Q["dev"])), str(hits(a, "heldout", Q["heldout"])) if not dev_only else "-")
    con.print(t)
    chunks, by_id = chunk_map()
    for part in parts:
        qs = Q[part]
        sets = {"all": qs, "reachable": W.reachable(qs, chunks)} if part == "github" else {"all": qs}
        for label, sub in sets.items():
            t = Table(title=f"{part} ({label}, n={len(sub)}): strict span-hit@5, with alternates, unit-hit@5, near@10, recall@50")
            for c in ("arm", "run", "span@5", "alt@5", "unit@5", "near@10", "span recall@10/20/50", "unit recall@50"):
                t.add_column(c)
            for arm in DIRS:
                for n in (1, 2):
                    res = run(arm, n)
                    s = W.side_scores(sub, res[part]["ranked"], ALT if part == "dev" else {})
                    rk = [sum(R.first_hit_rank(x, res[part]["ranked"][x["id"]], k=k, hit=R.span_hit) is not None for x in sub) for k in (10, 20, 50)]
                    u50 = sum(R.first_hit_rank(x, res[part]["ranked"][x["id"]], k=50, hit=R.unit_hit) is not None for x in sub)
                    t.add_row(arm, str(n), bar(s["strict5"], len(sub)), str(s["alt5"]) if part == "dev" else "-",
                              str(hits(res, part, sub, "unit_ranks")), str(s["near10"]), "/".join(map(str, rk)), str(u50))
            con.print(t)
        t = Table(title=f"{part} per language (run 1): span hit@1/hit@5/MRR@10 | unit hit@5 | positions span@5 | span recall@10/20/50")
        t.add_column("arm")
        for lang in R.LANGUAGES:
            t.add_column(lang)
        for arm in DIRS:
            res = run(arm, 1)[part]
            cells = []
            for lang in R.LANGUAGES:
                s, u, rc = res["span"][lang], res["unit"][lang], res["recall"]["span"][lang]["all"]
                pos = " ".join(f"{p}:{v['hit5']}/{v['n']}" for p, v in s.items() if p != "all")
                cells.append(f"{s['all']['hit1']}/{s['all']['hit5']}/{s['all']['mrr']:.3f} | {u['all']['hit5']} | {pos} | {rc['10']}/{rc['20']}/{rc['50']}")
            t.add_row(arm, *cells)
        con.print(t)
        t = Table(title=f"{part}: m1-6d vs bge-6d per question, strict span-hit@5 (run 1; run 2 checked below)")
        for c in ("id", "bge-6d", "m1-6d", "delta", "m1-base", "bge-base"):
            t.add_column(c)
        new, old, nb, ob = (run(a, 1)[part]["span_ranks"] for a in ("m1-6d", "bge-6d", "m1-base", "bge-base"))
        fails = []
        for x in qs:
            i, a, b = x["id"], R.in_top5(new[x["id"]]), R.in_top5(old[x["id"]])
            t.add_row(i, "PASS" if b else "FAIL", "PASS" if a else "FAIL", "FIXED" if a and not b else "REGRESSED" if b and not a else "same",
                      "PASS" if R.in_top5(nb[i]) else "FAIL", "PASS" if R.in_top5(ob[i]) else "FAIL")
            if not a:
                fails.append(x)
        con.print(t)
        fx, ls = W.flip_table(qs, new, old)
        con.print(f"{part} totals: m1-6d {sum(R.in_top5(new[x['id']]) for x in qs)} passes, bge-6d {sum(R.in_top5(old[x['id']]) for x in qs)}; "
                  f"fixes {len(fx)} {fx}; regressions {len(ls)} {ls}")
        fb, lb = W.flip_table(qs, nb, ob)
        con.print(f"{part} secondary (no verdict) m1-base vs bge-base: fixes {len(fb)}, losses {len(lb)}")
        con.print(f"[bold]{part} failure details (m1-6d misses):[/bold]")
        for x in fails:
            top = run("m1-6d", 1)[part]["ranked"][x["id"]][0]
            why = ("gold file not chunked (GAP-01)" if x["id"] in W.unreachable_gold([x], chunks) else
                   f"first strict hit at rank {new[x['id']]}" if new[x["id"]] else "no strict hit in the top 10")
            con.print(f"  {x['id']}: expected {x['repo']}/{x['file']}:{x['start_line']}-{x['end_line']}; got top1 "
                      f"{top['file']}:{top['start_line']}-{top['read_end_line']}; {why}")
        legs_table(part, qs, by_id)
    repeat_and_verdict(parts)
    if not dev_only:
        extras(chunks, by_id)


def legs_table(part, qs, by_id):
    t = Table(title=f"{part}: gold (span) in a leg's own top 200 but not in the fused 50, run 1")
    for c in ("arm", "vector leg", "bm25 leg", "either leg", "ids (either)"):
        t.add_column(c)
    for arm in ("bge-base", "m1-base"):
        d = DIRS[arm][0]
        legs, res = R.load_json(os.path.join(RUNS, d, "run-1", "legs.json")), run(arm, 1)
        lost = {"vector": [], "bm25": []}
        for x in qs:
            if R.first_hit_rank(x, res[part]["ranked"][x["id"]], k=50, hit=R.span_hit) is None:
                for leg in lost:
                    if any(R.span_hit(by_id[i], x) for i, _ in legs[x["id"]][leg]):
                        lost[leg].append(x["id"])
        either = sorted(set(lost["vector"]) | set(lost["bm25"]))
        t.add_row(arm, str(len(lost["vector"])), str(len(lost["bm25"])), str(len(either)), " ".join(either))
    con.print(t)


def repeat_and_verdict(parts):
    for arm in DIRS:
        a, b = run(arm, 1), run(arm, 2)
        diff = {p: sum(a[p]["ranked"][q] != b[p]["ranked"][q] for q in a[p]["ranked"]) for p in parts}
        con.print(f"repeat {arm}: run 1 vs run 2 ranked lists differing per set {diff} "
                  f"({'stable' if not any(diff.values()) else 'NOT stable'}; seconds excluded); network_calls "
                  f"{a['network_calls']}, {b['network_calls']}; seconds {a['seconds']} / {b['seconds']}")
    side = {} if parts == ("dev",) else {p: (Q[p], [run("m1-6d", n)[p]["span_ranks"] for n in (1, 2)],
                                             [run("bge-6d", n)[p]["span_ranks"] for n in (1, 2)]) for p in parts[1:]}
    k = W.keep_rule(Q["dev"], [run("m1-6d", n)["dev"]["span_ranks"] for n in (1, 2)],
                    [run("bge-6d", n)["dev"]["span_ranks"] for n in (1, 2)], side=side)
    rows = "; ".join(f"run {i + 1}: fixes {len(r['fixes'])}, losses {len(r['losses'])} {r['losses']}, languages {r['languages']}"
                     for i, r in enumerate(k["runs"]))
    con.print(Panel(f"[bold]{k['verdict']}[/bold] (owner keep rule, dev only: >= 6 fixes, 0 losses, >= 3 languages, both runs). {rows}. "
                    f"Side flips (no verdict): {json.dumps({p: [(len(r['fixes']), len(r['losses'])) for r in v] for p, v in k['side'].items()})}",
                    title="Verdict"))


def extras(chunks, by_id):
    gone = {p: W.unreachable_gold(Q[p], chunks) for p in Q}
    pins = R.load_json(W.GITHUB)["pins"]
    size = lambda x: subprocess.run(["git", "-C", os.path.join(R.DATA, x["repo"]), "cat-file", "-s", f"{pins[x['repo']]}:{x['file']}"],  # noqa: E731
                                    capture_output=True, text=True).stdout.strip()
    con.print(f"GAP-01 unreachable gold: dev {len(gone['dev'])}, held-out {len(gone['heldout'])}, GitHub {len(gone['github'])}: "
              + ", ".join(f"{i} ({x['repo']}/{x['file']}, {size(x)} bytes at pin)" for x in Q["github"] for i in [x["id"]] if i in gone["github"]))
    from embed import compare, snapshot_dir
    from tokenizers import Tokenizer
    for role in ("passage", "query"):
        con.print(f"vectors run 2 vs run 1 ({role}): {compare(*(os.path.join(W.VECTORS, f'run-{n}', role) for n in (1, 2)))}")
    tok = Tokenizer.from_file(os.path.join(snapshot_dir(W.M1["id"], W.M1["revision"]), "tokenizer.json"))
    tok.no_truncation()
    tok.no_padding()
    a_off = lambda text: [o for o, s in zip(*(lambda e: (e.offsets, e.special_tokens_mask))(tok.encode(text))) if not s]  # noqa: E731
    cut = [c for c in by_id.values() if len(tok.encode(c["text"]).ids) > 2048]
    for c in cut:
        a_end = R.read_end_line(c, a_off, 2048)
        gold = [x["id"] for qs in Q.values() for x in qs if R.is_hit(c, x) and not R.is_hit(dict(c, end_line=a_end), x)]
        con.print(f"cut at 2048 by model 1: {c['repo']}/{c['file']}:{c['start_line']}-{c['end_line']} ({len(tok.encode(c['text']).ids)} tokens); "
                  f"model 1 reads to line {a_end}, bge to {c['read_end_line']}; gold lines only past model 1's read: {gold}")
    con.print(f"vector bytes: {len(chunks)} chunks ({len(by_id)} stored) x 768 x 4 = {len(chunks) * 768 * 4} (bge x 384 x 4 = {len(chunks) * 384 * 4})")
    for n in (1, 2):
        f = os.path.join(W.VECTORS, f"run-{n}")
        for role in ("passage", "query"):
            fa = R.load_json(os.path.join(f, role, "facts.json"))
            con.print(f"embed run {n} {role}: {fa['embedded']} embedded of {fa['unique']} unique, lengths {fa['all_lengths']}, cut at cap "
                      f"{fa['limit']}: {fa['cut']}, embed {fa['embed_seconds']} s, peak RSS {fa['peak_rss_mb']} MB, threads {fa['threads']}, "
                      f"network_calls {fa['network_calls']}")


if __name__ == "__main__":
    main("--dev-only" in sys.argv)
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    if out:
        with open(out, "x") as fh:
            fh.write("```\n" + con.export_text() + "```\n")
