"""Data plumbing for the locale-tie lane: questions, saved legs, chunks, rebuilt pools. Read-only on everything outside
this folder. Run with `P4/.venv-app/bin/python -I -B` (no bytecode written into replay-scratch / shared)."""
import json
import os
import sys

LANE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("RR_SECONDS", os.path.join(LANE, "seconds.json"))   # replay cache.py would default to replay-scratch
REPLAY = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch"
sys.path.insert(0, REPLAY)
sys.path.insert(0, LANE)
import lt_core as C  # noqa: E402
from lt_core import R  # noqa: E402
import common as RC  # noqa: E402  replay-scratch/common.py, read only (Data, ALT, alt5, unit5, near10)

P4 = C.P4
RUNS = os.path.join(R.DATA, "runs")
BGE_GATE = "20261120-152608-p4-r7-bge-gate"
SAVED_6D = os.path.join(RUNS, "20261120-103916-p4-r6-6d-3")
OLD_CACHE = os.path.join(REPLAY, "scores-70ee21e7ff95.jsonl")
GITHUB = os.path.join(P4, "shared", "queries-r7-github.json")
PARTS = ("dev", "heldout", "github")


def questions():
    return {"dev": R.load_json(R.R5_QUERIES)["queries"], "heldout": R.load_json(R.R6_HELDOUT)["queries"],
            "github": R.load_json(GITHUB)["queries"]}


def legs(run=1):
    return R.load_json(os.path.join(RUNS, BGE_GATE, f"run-{run}", "legs.json"))


def saved_base(run=1):
    """Saved 6-base fused 50 per question (dev, held-out, GitHub): bge-gate run, entries keep their saved fields."""
    d = R.load_json(os.path.join(RUNS, BGE_GATE, f"run-{run}", "6-base.json"))
    return {q: es for p in PARTS for q, es in d[p]["ranked"].items()}


def saved_6d(run=1):
    """Saved 6d top 10 (dev, held-out from the r6 6d-3 run; GitHub from the bge-gate 6d run)."""
    out = {}
    d = R.load_json(os.path.join(SAVED_6D, f"run-{run}", "6d.json"))
    for p in ("dev", "heldout"):
        out.update({q: es for q, es in d[p]["ranked"].items()})
    g = R.load_json(os.path.join(RUNS, BGE_GATE, f"run-{run}", "6d.json"))
    out.update({q: es for q, es in g["github"]["ranked"].items()})
    return out


class World:
    """Chunks, per-repo BM25 (standard and L1), locale names, entries."""

    def __init__(self):
        self.S = questions()
        self.Q = {q["id"]: q for p in PARTS for q in self.S[p]}
        self.PART = {q["id"]: p for p in PARTS for q in self.S[p]}
        self.D = RC.Data(bm25=False)
        self.names, self.unmapped, self.folders = {}, {}, {}
        self.std, self.l1 = {}, {}
        for repo, chunks in self.D.index.items():
            files = sorted({c["file"] for c in chunks})
            self.names[repo], self.unmapped[repo] = C.locale_names(files)
            self.folders[repo] = sorted({f.rsplit("/", 1)[0] for f in self.names[repo]})
            self.std[repo] = C.build_bm25(chunks, {})
            self.l1[repo] = C.build_bm25(chunks, self.names[repo])

    def entry(self, cid, saved=None):
        if saved and cid in saved:
            return dict(saved[cid])
        c = self.D.by_id[cid]
        return R.compact(c, 0)

    def pool(self, qid, kind, lg):
        """Fused 50 ids for question qid: kind 'std' (6-base) or 'l1'."""
        q = self.Q[qid]
        vec = [i for i, _ in lg[qid]["vector"]][:R.RRF_PER_LEG]
        idx = (self.std if kind == "std" else self.l1)[q["repo"]]
        return C.fuse(vec, C.bm25_leg(idx, q["question"]))

    def text(self, cid):
        return self.D.by_id[cid]["text"]
