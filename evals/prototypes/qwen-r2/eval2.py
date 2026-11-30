"""Lane qf-p4-lab2-qwen light steps (P4/.venv-app; round-1 rerankers/ and shared/ imported read only).
  eval2.py prep           gold-in-pool table, run order, canary + timing questions (before any model load)
  eval2.py gate2          saved pools + pairs + the replay's jina cache re-sorted == saved 6d ranks
  eval2.py canary CACHE_A CACHE_B ...   variant x (max abs diff vs A, rank-5 match); D vs A drift band
  eval2.py evaluate N CACHE [RUN2_CACHE] FACTS RUN_DIR    run JSON through rerankers/evaluate.py
Outputs go to qwen-r2/data/ (small JSON, temp + fsync + replace) and stdout."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RR = os.path.join(os.path.dirname(HERE), "rerankers")
sys.path.insert(0, HERE)
sys.path.insert(1, RR)
import evaluate as EV  # noqa: E402  round-1 run JSON writer (evallane, build_pairs, replay common)
from evallane import R, hits5, resort  # noqa: E402
import r2lib as L  # noqa: E402

DATA = os.path.join(HERE, "data")
SEED = 20261121


def save(name, obj):
    path = os.path.join(DATA, name)
    with open(path + ".tmp", "w") as fh:
        json.dump(obj, fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(path + ".tmp", path)


def pools():
    return R.load_json(os.path.join(RR, "data", "pools.json"))["pools"]


def qwen_lengths():
    with open(os.path.join(RR, "data", "lengths-qwen-6d.json")) as fh:
        return {tuple(k.split(" ", 1)): n for k, n in json.load(fh)["lengths"].items()}


def prep():
    sets, pl = EV.query_sets(), pools()
    d6 = R.load_json(os.path.join(EV.D6, "run-1", "6d.json"))["dev"]["ranked"]
    rows, rank6d = [], {}
    for x in sets["dev"]:
        base = R.first_hit_rank(x, pl[x["id"]], k=50, hit=R.span_hit)
        r6 = R.first_hit_rank(x, d6[x["id"]], k=50, hit=R.span_hit)
        rank6d[x["id"]] = r6
        rows.append({"q": x["id"], "language": x["language"], "rank_6base": base, "rank_6d": r6,
                     "margin_to_5": None if r6 is None else r6 - 5})
    miss = [r for r in rows if r["rank_6d"] is None or r["rank_6d"] > 5]
    cap = sum(r["rank_6d"] is not None for r in miss)
    allq = [x["id"] for p in ("dev", "heldout", "github") for x in sets[p]]
    order = L.score_order(allq, rank6d)
    tokens = {}
    for (q, _), n in qwen_lengths().items():
        tokens[q] = tokens.get(q, 0) + n
    can = L.canary(tokens, bands=6, seed=SEED)
    save("goldpool.json", {"rows": rows, "misses": len(miss), "fix_cap": cap})
    save("order.json", order)
    save("canary.json", {"canary": can, "timing": can[2:4], "seed": SEED, "tokens": {q: tokens[q] for q in can}})
    print("| q | lang | gold rank 6-base | gold rank 6d | margin to 5 |\n|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (r["rank_6d"] is None or r["rank_6d"] > 5, r["q"]), reverse=True):
        print(f"| {r['q']} | {r['language']} | {r['rank_6base']} | {r['rank_6d']} | {r['margin_to_5']} |")
    fragile = [r["q"] for r in rows if r["rank_6d"] in (4, 5)]
    print(f"dev misses {len(miss)}; gold in pool for {cap} (fix cap); fragile hits (6d rank 4-5) {len(fragile)}: "
          f"{', '.join(fragile)}\norder head {order[:3]} ... ({len(order)} questions)\ncanary {can} timing {can[2:4]}")


def gate2():
    sets, pl, texts = EV.query_sets(), pools(), EV.load_pairs()
    jina = {}
    with open(L_JINA) as fh:
        next(fh)
        for line in fh:
            r = json.loads(line)
            jina[(r["q"], r["h"])] = r["s"]
    qs = sets["dev"] + sets["heldout"]
    scores = {(x["id"], e["id"]): jina[(x["id"], hashlib.sha256(texts[e["id"]].encode()).hexdigest())] for x in qs for e in pl[x["id"]]}
    ranked = resort(qs, pl, texts, scores)
    bad = 0
    for n in (1, 2):
        d6 = R.load_json(os.path.join(EV.D6, f"run-{n}", "6d.json"))
        saved = {**d6["dev"]["ranked"], **d6["heldout"]["ranked"]}
        same = sum([e["id"] for e in ranked[x["id"]]] == [e["id"] for e in saved[x["id"]]] for x in qs)
        h = hits5(qs, ranked)
        dev, ho = sum(h[x["id"]] for x in sets["dev"]), sum(h[x["id"]] for x in sets["heldout"])
        print(f"gate2 run {n}: re-sorted == saved 6d (all 50) {same}/160; dev {dev}/120, held-out {ho}/40")
        bad += same != 160 or (dev, ho) != (99, 23)
    for f in (R.R5_QUERIES, R.R6_HELDOUT, os.path.join(RR, "data", "pools.json"), os.path.join(RR, "data", "pairs.jsonl"), L_JINA):
        print(f"sha256 {R.sha256_file(f)} {f}")
    print("GATE2 " + ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


L_JINA = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch/scores-70ee21e7ff95.jsonl"


def canary(paths):
    can = R.load_json(os.path.join(DATA, "canary.json"))["canary"]
    pl, lens = pools(), qwen_lengths()
    pool = {q: [e["id"] for e in pl[q]] for q in can}
    got = {}
    for p in paths:
        with open(p) as fh:
            st = json.loads(fh.readline())["settings"]
        c = L.Cache(p, st)
        v = st.get("variant", "A")
        got[v] = {q: {i: c.scores[(q, i)] for i in pool[q]} for q in can}  # KeyError: canary not complete
    rows = []
    for v, sc in sorted(got.items()):
        row = {"variant": v, "max_abs_diff_vs_A": max(abs(sc[q][i] - got["A"][q][i]) for q in can for i in pool[q]),
               "match": L.rank5_match(pool, got["A"], sc)}
        if v == "E" and "C" in got:
            row["vs_C"] = {"max_abs_diff": max(abs(sc[q][i] - got["C"][q][i]) for q in can for i in pool[q]),
                           "match": L.rank5_match(pool, got["C"], sc)}
        rows.append(row)
        print(f"{v}: max abs diff vs A {row['max_abs_diff_vs_A']:.3g}; rank-5 match vs A "
              f"{sum(row['match'].values())}/{len(can)}" + (f"; vs C {row['vs_C']}" if "vs_C" in row else ""))
    out = {"rows": rows}
    if "D" in got:
        from run2 import length_edges
        edges = length_edges()
        flat = lambda s: {(q, i): s[q][i] for q in can for i in pool[q]}  # noqa: E731
        bd = L.drift_bands(flat(got["A"]), flat(got["D"]), lens, edges)
        out["band"] = {str(k): v for k, v in sorted(bd.items())}
        print(f"drift band D vs A per length band: {out['band']}")
        save("band.json", {"band": out["band"], "edges": edges, "from": paths})
    save("canary-report.json", out)


LAYOUTS = (("t8", "8 threads `0-7`"), ("t2ht", "2 threads `0,16`"), ("t2c", "2 threads `0,1`"))


def speed(tdir):
    """Speed table from <tdir>/<V>-<layout>-<n>.json (+ .log.manifest.json) and canary-report.json; the pick."""
    rep = {r["variant"]: r for r in R.load_json(os.path.join(DATA, "canary-report.json"))["rows"]}
    rows, out = [], {}
    print("| variant | " + " | ".join(t for _, t in LAYOUTS) + " | AVX2 stand-in, 8 threads | peak RSS MB | max abs diff vs A | rank-5 match |")
    print("|---|---|---|---|---|---|---|---|")
    for v in sorted(rep):
        cells, peak = [], 0
        for lay, _ in LAYOUTS + (("avx2", ""),):
            ts = []
            for n in (1, 2):
                p = os.path.join(tdir, f"{v}-{lay}-{n}.json")
                if os.path.exists(p):
                    b, m = R.load_json(p), R.load_json(p[:-5] + ".log.manifest.json")
                    void = m["void_load_start"] or b["scope_cpu_pressure_some_avg10"] > 5
                    ts.append((b["s_per_query"], void))
                    peak = max(peak, b["peak_rss_mb"])
            out[(v, lay)] = ts
            if not ts:
                cells.append("-")
                continue
            txt = " / ".join(f"{s:.2f}" + (" VOID-LOAD" if vd else "") for s, vd in ts)
            if len(ts) == 2:
                ratio = max(t[0] for t in ts) / min(t[0] for t in ts)
                txt += f" (ratio {ratio:.2f}{' NOISY' if ratio > 1.15 else ''})"
            cells.append(txt)
        r = rep[v]
        pct = 100 * sum(r["match"].values()) / len(r["match"])
        print(f"| {v} | " + " | ".join(cells) + f" | {peak} | {r['max_abs_diff_vs_A']:.3g} | {pct:.0f}% |")
        if len(out[(v, "t8")]) == 2:
            rows.append({"variant": v, "s_per_q": sum(t[0] for t in out[(v, "t8")]) / 2, "match": r["match"]})
    chosen = L.pick(rows)
    print(f"\nPICK {chosen} (fastest mean 8-thread s/query with 100% canary rank-5 match vs A; candidates "
          f"{[(r['variant'], round(r['s_per_q'], 2), all(r['match'].values())) for r in rows]})")


def evaluate(n, cache, run2, facts, run_dir):
    res = EV.evaluate("qwen-6d", n, cache, run2, facts.split(","))
    EV.write_once(os.path.join(run_dir, f"run-{n}", "qwen-6d.json"), res)
    print(f"run {n}: written {run_dir}; network_calls {res['network_calls']}; run2 {res['run2_match']}; "
          f"dev {res['dev']['strict5']}/120")


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "prep":
        prep()
    elif cmd == "gate2":
        sys.exit(gate2())
    elif cmd == "canary":
        canary(args)
    elif cmd == "speed":
        speed(args[0])
    elif cmd == "evaluate":
        n = int(args[0])
        evaluate(n, args[1], args[2] if n == 2 else None, args[-2], args[-1])
