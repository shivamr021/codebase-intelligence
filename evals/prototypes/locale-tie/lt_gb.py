"""Secondary row (no verdict): S1 on top of G-B (6r2 siblings of the top-10 windows + I9 T=3 + I12 centred slice h=0 +
containment collapse), using the replay's own functions read-only (replay-scratch/ideas.py, lib.py), with the replay
environment rebuilt here so no file in replay-scratch is opened for writing.
Usage: lt_gb.py plan | run <n>"""
import json
import os
import sys
import time
from collections import ChainMap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_world as W  # noqa: E402
import lt_core as C  # noqa: E402
import lt_run as RUN  # noqa: E402
import lt_eval as E0  # noqa: E402
from lt_cache import sha, write_once  # noqa: E402
from lt_world import R  # noqa: E402
import lib  # noqa: E402  replay-scratch/lib.py
import ideas as I  # noqa: E402  replay-scratch/ideas.py

T_SIB, H_SLICE = 3, 0     # G-B picks in replay-scratch/picks.json (I9 "T=3", I12 "h=0")


class Adapter:
    """What lib.Env.scores reads: cache.s with .get((qid, sha))"""
    def __init__(self, st):
        self.s = ChainMap(st.new, st.old)


def build_env(A, run):
    E = lib.Env.__new__(lib.Env)
    E.D = A.w.D
    E.base = {"dev": {"ranked": {}}, "heldout": {"ranked": {}}, "github": {"ranked": {}}}
    for qid, es in A.sb.items():
        E.base[A.w.PART[qid]]["ranked"][qid] = es
    E.d6, E.r2 = {}, {}
    E.cache = Adapter(A.st)
    E.need = {}
    E.offsets = E.D.offsets
    E.units_app = {}
    for i, c in E.D.texts.items():
        e = E.D.by_id[i]
        E.units_app.setdefault((c["repo"], c["file"], c["name"], c["unit_start"]), []).append(e)
    E.src = {}
    E.log = None
    for qid, q in A.w.Q.items():
        lib.QBY[qid] = q
        lib.PART[qid] = A.w.PART[qid]
    I.ENV = E
    return E


def gb_expand():
    return [I.x_siblings(10, "6r2"), I.x_siblings(T_SIB), I.x_slices("centred", H_SLICE)]


def s1_stage(A, E, params):
    """post stage: S1 on the merged pool (L1 pool already chosen via pool=); delta 0 = no L2 part."""
    def fn(qid, order, sc):
        q = A.w.Q[qid]
        ids = [e["id"] for e in order]
        by = {e["id"]: e for e in order}
        shared = [len(A.qw[qid] & set(C.code_tokens(E.text(e)))) for e in order]
        got = C.s1_order(ids, sc, shared, {}, q["question"], 0.0, params["beta"], params["gated"])
        return [by[i] for i in got]
    return fn


def l1_pool_fn(A):
    return lambda qid: [dict(e) for e in RUN.pool_entries(A.w, qid, "l1", A.lg, A.sb)]


def rows(A, E, S1):
    """-> {row: {qid: ordered entries}} ; S1 = picked S1 params (L must be L1 here)."""
    out = {"G-B": {}, "S1+G-B": {}}
    for qid in A.w.Q:
        out["G-B"][qid] = I.pipe(qid, expand=gb_expand(), coll=I.contained)
        out["S1+G-B"][qid] = I.pipe(qid, pool=l1_pool_fn(A), expand=gb_expand(), post=[s1_stage(A, E, S1)], coll=I.contained)
    return out


def picked_s1(run_no=1):
    ts = open(os.path.join(W.LANE, "run-ts.txt")).read().strip()
    d = R.load_json(os.path.join(R.DATA, "runs", f"{ts}-p4-lab-s1", "run-1", "s1.json"))
    p = d["result"]["variants"][d["result"]["pick"]]["params"]
    return p


def cmd_plan():
    A = E0.Arms(1)
    E = build_env(A, 1)
    S1 = picked_s1()
    if S1["L"] != "L1":
        raise SystemExit("S1 best L is not L1: the G-B stack for L2 is not built (brief: best L arm only)")
    rows(A, E, S1)
    n = sum(len(v) for v in E.need.values())
    path = os.path.join(W.LANE, "need-gb.jsonl")
    with open(path, "w") as fh:
        for qid, ts in E.need.items():
            for t in ts:
                fh.write(json.dumps({"q": qid, "question": A.w.Q[qid]["question"], "text": t}) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(f"plan gb: {n} pairs over {len(E.need)} questions -> {path}")
    return 0


def cmd_run(run_no):
    A = E0.Arms(run_no)
    E = build_env(A, run_no)
    S1 = picked_s1()
    t0 = time.time()
    rk = rows(A, E, S1)
    if E.need:
        print(f"MISSING {sum(len(v) for v in E.need.values())} pairs; run plan + score first")
        return 2
    base = A.variant("6d", {})
    # gate: G-B alone must equal the saved replay G-B last row (top 10), 160/160
    gbres = R.load_json(os.path.join(W.REPLAY, "results", "G-B.json"))
    saved = gbres["ranked"][gbres["rows"][-1]]
    bad = [q for p in ("dev", "heldout") for q in saved[p]
           if [e["id"] for e in saved[p][q][:10]] != [e["id"] for e in rk["G-B"][q][:10]]]
    gate = {"gb_vs_saved_replay_top10_match": 160 - len(bad), "of": 160}
    out = {"run": run_no, "network_calls": len(R.NETWORK_CALLS), "settings": RUN.settings(), "S1_params": S1,
           "gate": gate, "seconds": round(time.time() - t0, 1), "rows": {}}
    for name, ranked in rk.items():
        m = A.metrics(ranked, base)
        out["rows"][name] = {"metrics": m, "top10": A.top10(ranked)}
        # recall@50 for expanded pools is over the whole merged pool; same field name as the main arms
    ts = os.environ.get("LT_RUN_TS") or open(os.path.join(W.LANE, "run-ts.txt")).read().strip()
    d = os.path.join(R.DATA, "runs", f"{ts}-p4-lab-s1-gb", f"run-{run_no}")
    write_once(os.path.join(d, "s1-gb.json"), out)
    E0.write_exit(os.path.join(d, "s1-gb.exit"), 0)
    print(json.dumps(gate))
    for name, row in out["rows"].items():
        m = row["metrics"]["dev"]
        print(f"{name:10s} dev strict {m['strict5']} alt {m['alt5']} fixes {len(m['fixes'])} losses {len(m['losses'])} changed {len(m['changed'])}")
    return 0 if not bad else 1


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        sys.exit(cmd_plan())
    if sys.argv[1] == "run":
        sys.exit(cmd_run(int(sys.argv[2])))
    raise SystemExit("usage: lt_gb.py plan | run <n>")
