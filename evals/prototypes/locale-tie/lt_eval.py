"""Arm evaluation for the locale-tie lane: L1, L2, T1, S1 (+ S1 on top of G-B), run JSON writing.
Usage: lt_eval.py run <n> [--dev-only]   writes shared/data/runs/<ts>-p4-lab-<arm>/run-<n>/<arm>.json (+ .exit)
Scores come only from the caches (old replay cache read only + this lane's new cache)."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_world as W  # noqa: E402
import lt_core as C  # noqa: E402
import lt_run as RUN  # noqa: E402
from lt_world import R, RC  # noqa: E402
from lt_core import pick  # noqa: E402
from lt_cache import write_once  # noqa: E402
from lib import STOP  # noqa: E402  replay-scratch/lib.py, read only

LANGS = R.LANGUAGES
DELTAS = (0.1, 0.3, 0.7)                      # L2, RESEARCH-p4-p5-locale.md:70
BETAS = (0.05, 0.1, 0.2, 0.4)                 # T1, RESEARCH-p4-p3-word-overlap.md:67
T1_VARIANTS = [(b, g) for g in (False, True) for b in BETAS]   # ungated first, then gated
P3_IDS = ["R4-tsx-09", "R5-javascript-04", "R6-python-02", "R6-tsx-02", "R6-typescript-03"]
P5_IDS = ["R4-typescript-18", "R5-typescript-01", "R5-typescript-07", "R5-typescript-10",
          "R6-typescript-05", "R6-typescript-07", "R6-typescript-09"]


def write_exit(path, code=0):
    tmp = path + f".tmp{os.getpid()}"
    with open(tmp, "w") as fh:
        fh.write(f"{code}\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def span_rank(q, entries):
    for i, e in enumerate(entries, 1):
        if R.span_hit(e, q):
            return i
    return None


class Arms:
    def __init__(self, run=1):
        self.w = W.World()
        self.lg, self.sb = W.legs(run), W.saved_base(run)
        self.st = RUN.store()
        self.s6 = W.saved_6d(run)
        self.cache = {}
        self.qw = {}
        for qid, q in self.w.Q.items():
            self.qw[qid] = {t for t in C.code_tokens(q["question"]) if t not in STOP}

    # ---- orders: (entries, scores) best first
    def order(self, qid, kind):
        k = (qid, kind)
        if k not in self.cache:
            es = RUN.pool_entries(self.w, qid, kind, self.lg, self.sb)
            sc = [self.st.get(qid, self.w.text(e["id"])) for e in es]
            ids, scs = C.resort([e["id"] for e in es], sc)
            by = {e["id"]: e for e in es}
            self.cache[k] = ([by[i] for i in ids], scs)
        return self.cache[k]

    def name_of(self, qid, entries):
        names = self.w.names[self.w.Q[qid]["repo"]]
        return {e["id"]: names[e["file"]] for e in entries if e["file"] in names}

    def shared(self, qid, entries):
        return [len(self.qw[qid] & set(C.code_tokens(self.w.text(e["id"])))) for e in entries]

    def reorder(self, entries, ids):
        by = {e["id"]: e for e in entries}
        return [by[i] for i in ids]

    # ---- arm rankings
    def rank(self, qid, arm, p):
        """-> ordered entries (the whole pool, re-ordered) for one question under one variant."""
        q = self.w.Q[qid]
        if arm == "6d":
            return self.order(qid, "std")[0]
        if arm == "L1":
            return self.order(qid, "l1")[0]
        es, sc = self.order(qid, "std")
        ids = [e["id"] for e in es]
        if arm == "L2":
            return self.reorder(es, C.l2_order(ids, sc, self.name_of(qid, es), q["question"], p["delta"]))
        if arm == "T1":
            return self.reorder(es, C.t1_order(ids, sc, self.shared(qid, es), p["beta"], p["gated"]))
        if arm == "S1":
            if p["L"] == "L1":
                es, sc = self.order(qid, "l1")
                ids = [e["id"] for e in es]
                return self.reorder(es, C.t1_order(ids, sc, self.shared(qid, es), p["beta"], p["gated"]))
            return self.reorder(es, C.s1_order(ids, sc, self.shared(qid, es), self.name_of(qid, es), q["question"],
                                               p["delta"], p["beta"], p["gated"]))
        raise KeyError(arm)

    def variant(self, arm, p):
        """rankings for all 200 questions under one variant: {qid: ordered entries}"""
        return {qid: self.rank(qid, arm, p) for qid in self.w.Q}

    def metrics(self, ranked, base_ranked):
        out = {}
        for part in W.PARTS:
            qs = self.w.S[part]
            top = {q["id"]: ranked[q["id"]][:10] for q in qs}
            hits = C.strict_hits(qs, top)
            bhits = C.strict_hits(qs, {q["id"]: base_ranked[q["id"]][:10] for q in qs})
            fixes, losses = C.flips(hits, bhits)
            by_lang = {l: sum(hits[q["id"]] for q in qs if q["language"] == l) for l in LANGS}
            out[part] = {
                "n": len(qs), "strict5": sum(hits.values()),
                "alt5": sum(RC.alt5(q, top[q["id"]]) for q in qs) if part != "github" else sum(hits.values()),
                "unit5": sum(RC.unit5(q, top[q["id"]]) for q in qs), "near10": sum(RC.near10(q, top[q["id"]]) for q in qs),
                "recall50": sum(any(R.span_hit(e, q) for e in ranked[q["id"]]) for q in qs),
                "by_language": by_lang, "fixes": fixes, "losses": losses,
                "fix_languages": sorted({q["language"] for q in qs if q["id"] in fixes}),
                "changed": C.changed_questions({q["id"]: [e["id"] for e in top[q["id"]]] for q in qs},
                                               {q["id"]: [e["id"] for e in base_ranked[q["id"]][:10]] for q in qs}),
                "hits": hits}
        return out

    def top10(self, ranked):
        return {qid: [e["id"] for e in es[:10]] for qid, es in ranked.items()}


def label(arm, p):
    if arm == "L2":
        return f"L2 delta={p['delta']}"
    if arm == "T1":
        return f"T1 beta={p['beta']} {'gated' if p['gated'] else 'ungated'}"
    if arm == "S1":
        return f"S1 {p['L']} " + (f"delta={p['delta']} " if p["L"] == "L2" else "") + f"beta={p['beta']} {'gated' if p['gated'] else 'ungated'}"
    return arm


def dev_row(label_, m):
    d = m["dev"]
    return (label_, len(d["fixes"]), len(d["losses"]), len(d["changed"]))


def run_all(run_no, dev_only_print=True):
    A = Arms(run_no)
    base = A.variant("6d", {})
    bm = A.metrics(base, base)
    results = {"6d": {"variants": {"6d": {"params": {}, "metrics": bm, "top10": A.top10(base)}}, "pick": "6d"}}
    # L1
    l1 = A.variant("L1", {})
    results["L1"] = {"variants": {"L1": {"params": {}, "metrics": A.metrics(l1, base), "top10": A.top10(l1)}}, "pick": "L1"}
    # L2
    v, rows = {}, []
    for d in DELTAS:
        p = {"delta": d}
        r = A.variant("L2", p)
        v[label("L2", p)] = {"params": p, "metrics": A.metrics(r, base), "top10": A.top10(r)}
        rows.append(dev_row(label("L2", p), v[label("L2", p)]["metrics"]))
    results["L2"] = {"variants": v, "pick": pick(rows)}
    # T1
    v, rows = {}, []
    for b, g in T1_VARIANTS:
        p = {"beta": b, "gated": g}
        r = A.variant("T1", p)
        v[label("T1", p)] = {"params": p, "metrics": A.metrics(r, base), "top10": A.top10(r)}
        rows.append(dev_row(label("T1", p), v[label("T1", p)]["metrics"]))
    results["T1"] = {"variants": v, "pick": pick(rows)}
    # S1: best L arm (L1 vs best L2 variant) + best T variant, dev only
    lrows = [dev_row("L1", results["L1"]["variants"]["L1"]["metrics"]),
             dev_row(results["L2"]["pick"], results["L2"]["variants"][results["L2"]["pick"]]["metrics"])]
    bestL = pick(lrows)
    bestT = results["T1"]["variants"][results["T1"]["pick"]]["params"]
    pS = {"L": "L1" if bestL == "L1" else "L2", "beta": bestT["beta"], "gated": bestT["gated"]}
    if pS["L"] == "L2":
        pS["delta"] = results["L2"]["variants"][bestL]["params"]["delta"]
    r = A.variant("S1", pS)
    results["S1"] = {"variants": {label("S1", pS): {"params": pS, "metrics": A.metrics(r, base), "top10": A.top10(r)}},
                     "pick": label("S1", pS), "best_L": bestL, "best_T": results["T1"]["pick"]}
    # per-id table for P3 / P5 ids: span rank in the whole ordered pool, 6d vs each picked variant
    per_id = {}
    picked = {"6d": base, "L1": l1}
    for arm in ("L2", "T1", "S1"):
        pk = results[arm]["pick"]
        picked[arm] = A.variant(arm, results[arm]["variants"][pk]["params"])
    for qid in P3_IDS + P5_IDS:
        q = A.w.Q[qid]
        per_id[qid] = {arm: span_rank(q, rk[qid]) for arm, rk in picked.items()}
    results["_per_id"] = per_id
    results["_locale"] = {"names": {r_: len(n) for r_, n in A.w.names.items()}, "unmapped": A.w.unmapped,
                          "folders": A.w.folders}
    return results, A


def main():
    run_no = int(sys.argv[2])
    ts = time.strftime("%Y%m%d-%H%M%S")
    t0 = time.time()
    res, A = run_all(run_no)
    st = RUN.settings()
    meta = {"run": run_no, "network_calls": len(R.NETWORK_CALLS), "settings": st, "fp": RUN.fingerprint(st),
            "seconds": round(time.time() - t0, 1), "old_cache_torn": A.st.torn, "new_cache_torn": A.st.new_torn}
    base_dir = os.path.join(R.DATA, "runs")
    folder = os.environ.get("LT_RUN_TS", ts)
    for arm in ("L1", "L2", "T1", "S1"):
        d = os.path.join(base_dir, f"{folder}-p4-lab-{arm.lower()}", f"run-{run_no}")
        out = dict(meta, arm=arm, result=res[arm], per_id=res["_per_id"], locale=res["_locale"])
        for vname, v in out["result"]["variants"].items():
            v["metrics"] = {p: {k: x for k, x in m.items()} for p, m in v["metrics"].items()}
        write_once(os.path.join(d, f"{arm.lower()}.json"), out)
        write_exit(os.path.join(d, f"{arm.lower()}.exit"), 0)
    base_out = dict(meta, arm="6d", result=res["6d"])
    d = os.path.join(base_dir, f"{folder}-p4-lab-6d", f"run-{run_no}")
    write_once(os.path.join(d, "6d.json"), base_out)
    write_exit(os.path.join(d, "6d.exit"), 0)
    # DEV-ONLY print: held-out and GitHub stay in the JSON until the dev verdict is written
    print(f"folder {folder} run {run_no} network_calls {meta['network_calls']}")
    for arm in ("6d", "L1", "L2", "T1", "S1"):
        for vname, v in res[arm]["variants"].items():
            m = v["metrics"]["dev"]
            print(f"{vname:34s} dev strict {m['strict5']:3d} alt {m['alt5']:3d} fixes {len(m['fixes'])} losses {len(m['losses'])} "
                  f"changed {len(m['changed'])} langs {m['fix_languages']}")
        print(f"  pick({arm}) = {res[arm]['pick']}")
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.exit(main())
    raise SystemExit("usage: lt_eval.py run <n>")
