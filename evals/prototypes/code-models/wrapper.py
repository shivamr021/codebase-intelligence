"""P4 round 6 side lane: score the round 5 `hybrid` arm with stored vectors of another model.

Runs in .venv-app on the frozen snapshot (code-models/snapshot-r5, never edited). The wrapper adds
only: the embed swap (the snapshot's `app_embedder` name is patched), held-out scoring, the top 50
(`arm_rankings` rebound with k=50), recall@10/20/50 and the QAD19 decision. The snapshot's paths
are pointed at the real shared/ files.
"""
import functools
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "snapshot-r5")
SHARED = os.path.realpath(os.path.join(HERE, "..", "shared"))
DEPTH = 50


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_snapshot(depth=DEPTH):
    """The snapshot's retrieval.py with its paths on shared/ and arm_rankings keeping `depth`."""
    if SNAP not in sys.path:
        sys.path.insert(0, SNAP)
    sys.modules["bm25"] = _load("bm25", os.path.join(SNAP, "bm25.py"))  # arm_rankings: `from bm25 import`
    snap = _load("snapshot_retrieval", os.path.join(SNAP, "retrieval.py"))
    data = os.path.join(SHARED, "data")
    snap.HERE, snap.DATA = SHARED, data
    snap.R5_QUERIES = os.path.join(SHARED, "queries-r5.json")
    snap.R4_QUERIES = os.path.join(SHARED, "queries.json")
    snap.TOKENIZER = os.path.join(data, "tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55", "tokenizer.json")
    snap.MODEL_DIR = os.path.join(data, "models")
    snap.MODEL_FILE = os.path.join(snap.MODEL_DIR, "models--Qdrant--bge-small-en-v1.5-onnx-Q", "snapshots",
                                   snap.MODEL_REV, "model_optimized.onnx")
    snap.arm_rankings_r5 = snap.arm_rankings
    snap.arm_rankings = functools.partial(snap.arm_rankings_r5, k=depth)
    return snap


def install(snap, pair):
    """The embed swap: run_r5 calls `app_embedder()` with no argument (retrieval.py:997)."""
    snap.app_embedder = lambda: pair


def depth(snap, queries, ranked, hit=None, ks=(10, 20, DEPTH)):
    """hit@5 and recall@k (queries with a hit in the top k) of one arm-run; strict span-hit by default."""
    hit = hit or snap.span_hit
    ranks = {x["id"]: snap.first_hit_rank(x, ranked[x["id"]], k=max(ks), hit=hit) for x in queries}
    out = {"n": len(queries), "hit5": sum(snap.in_top5(r) for r in ranks.values())}
    for k in ks:
        out[f"recall@{k}"] = sum(r is not None and r <= k for r in ranks.values())
    return out


class DimensionMismatch(ValueError):
    """A query vector whose size is not the passage vectors' size."""


def stored_embedder(passages, queries, model_rev, query_prefix, passage_prefix):
    """(embed, query_vector) read from the vector stores; a missing key raises, nothing is embedded.
    A query vector of another size than the passage vectors raises before any search."""
    seen = set()

    def embed(texts):
        vecs = [passages.get(model_rev, "passage", passage_prefix, t).tolist() for t in texts]
        seen.update(len(v) for v in vecs)
        return vecs

    def query_vector(text):
        vec = queries.get(model_rev, "query", query_prefix, text).tolist()
        for size in seen:
            if size != len(vec):
                raise DimensionMismatch(f"query vector dimension {len(vec)} != {size} of the passage vectors")
        return vec
    return embed, query_vector


HELDOUT = os.path.join(SHARED, "queries-r6-heldout.json")
HELDOUT_SHA256 = "7a5aee2ba2132b673017fa9c3c593950878224b58cb30c5d354718800962b5eb"  # recorded at lane start


def check_heldout(snap, path=HELDOUT, sha=HELDOUT_SHA256):
    got = snap.sha256_file(path)
    if got != sha:
        raise snap.GateFail(f"{os.path.basename(path)} changed since this lane started: sha256 {got} != {sha}")
    return got


def score_heldout(snap, run_dir, run_no, heldout_path=HELDOUT, heldout_sha=HELDOUT_SHA256):
    """hybrid over the 40 held-out queries, as run_r5 ranks and scores it; written once to
    run_dir/run-<n>/hybrid-heldout.json. The sha256 gate runs before anything is loaded."""
    import statistics
    import time
    snap.no_network()
    sha = check_heldout(snap, heldout_path, heldout_sha)
    data_dir = snap.DATA
    repo_units = snap.load_repo_units(data_dir)
    expected = snap.units_fingerprint(repo_units)
    baseline = snap.load_json(os.path.join(data_dir, "r4-chunks-baseline.json"))
    doc = snap.load_json(os.path.join(data_dir, "r4-chunks-line-windows+name.json"))
    snap.check_units([baseline, doc], expected)
    queries = snap.load_json(heldout_path)["queries"]
    offsets = snap.pinned_offsets()
    unit_end = {(repo, u["file"], u["name"], u["start_line"]): u["end_line"] for repo, d in repo_units for u in d["units"]}
    embed, query_vector = snap.app_embedder()
    chunks = snap.resolve_texts(doc, baseline)
    t0, facts = time.time(), {"chunks": len(chunks)}
    ranked = snap.arm_rankings("hybrid", chunks, queries, embed, query_vector, offsets, unit_end, facts=facts)
    seconds = round(time.time() - t0, 1)
    saved = {qid: [snap.compact(e, len(offsets(e["text"]))) for e in es] for qid, es in ranked.items()}
    top5 = {qid: sum(e["tokens"] for e in es[:5]) for qid, es in saved.items()}
    if snap.NETWORK_CALLS:
        raise snap.GateFail(f"network calls in a measured run: {snap.NETWORK_CALLS}")
    result = {"arm": "hybrid", "set": "heldout", "run": run_no, "network_calls": len(snap.NETWORK_CALLS),
              "heldout_sha256": sha, "units_sha256": expected, "app_head": snap.app_head(), "facts": facts,
              **snap.r5_scores(queries, saved), "top5_tokens": top5,
              "top5_tokens_median": statistics.median(top5.values()), "ranked": saved, "seconds": {"rank": seconds}}
    out = os.path.join(run_dir, f"run-{run_no}", "hybrid-heldout.json")
    if os.path.exists(out):
        raise snap.GateFail(f"{out} exists; raw run data is write-once")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1)
    return result


ALPHA = 0.05 / 3  # 0.0167: 0.05 split over three models


def qad19_120(rank_maps_model, rank_maps_bge_hybrid, queries, snap=None):
    """The 120-set half of QAD19: on strict span-hit@5 the model's hybrid beats bge hybrid in both
    runs and in at least 3 of 4 languages, and the flip table passes a two-sided sign test at p < ALPHA."""
    snap = snap or _snapshot()
    per_run = []
    for model, bge in zip(rank_maps_model, rank_maps_bge_hybrid):
        a = {x["id"]: snap.in_top5(model[x["id"]]) for x in queries}
        b = {x["id"]: snap.in_top5(bge[x["id"]]) for x in queries}
        flips = (sum(a[i] and not b[i] for i in a), sum(b[i] and not a[i] for i in a))
        won = sum(sum(a[x["id"]] for x in queries if x["language"] == lang) >
                  sum(b[x["id"]] for x in queries if x["language"] == lang) for lang in snap.LANGUAGES)
        p = snap.sign_test(*flips)
        per_run.append({"flips": flips, "p": p, "languages_won": won, "hits": sum(a.values()), "bge_hits": sum(b.values()),
                        "ok": sum(a.values()) > sum(b.values()) and won >= 3 and p < ALPHA})
    return dict(per_run[0], passed=len(per_run) == 2 and all(r["ok"] for r in per_run), runs=per_run)


def qad19(rank_maps_model, rank_maps_bge_hybrid, heldout_model, heldout_bge, queries, snap=None):
    """QAD19: "propose" only if the 120-set half passes and, on the held-out queries, the model has
    at least as many strict span-hits@5 as bge hybrid; else "keep bge-small"."""
    snap = snap or _snapshot()
    held = sum(snap.in_top5(r) for r in heldout_model.values()) >= sum(snap.in_top5(r) for r in heldout_bge.values())
    return "propose" if qad19_120(rank_maps_model, rank_maps_bge_hybrid, queries, snap)["passed"] and held else "keep bge-small"


_SNAP = []


def _snapshot():
    if not _SNAP:
        _SNAP.append(load_snapshot())
    return _SNAP[0]


def rank_hybrid(snap, chunks, queries, offsets, unit_end):
    """hybrid as run_r5 ranks it (retrieval.py:997,1003), through the patched names."""
    embed, query_vector = snap.app_embedder()
    return snap.arm_rankings("hybrid", chunks, queries, embed, query_vector, offsets, unit_end)


# ---------------------------------------------------------------------------
# Measured runs (.venv-app). Vectors come from shared/data/code-models/<key>/{query,passage}.
# ---------------------------------------------------------------------------
VECTORS = os.path.join(SHARED, "data", "code-models")


def model_embedder(model_id):
    from models import MODELS
    from store import VectorStore
    cfg = MODELS[model_id]
    root = os.path.join(VECTORS, cfg["key"])
    return stored_embedder(VectorStore(os.path.join(root, "passage")), VectorStore(os.path.join(root, "query")),
                           cfg["revision"], cfg["query_prefix"], cfg["passage_prefix"])


def run(model_id, run_dir, run_no, heldout=False):
    """One measured run: "bge" keeps the app's own embedder (the gate); a model id swaps in its
    stored vectors. 120 set: run_r5's line-windows+name group (hybrid.json is the arm read)."""
    snap = load_snapshot()
    check_heldout(snap)  # re-checked before every measured run
    if model_id != "bge":
        install(snap, model_embedder(model_id))
    if heldout:
        return score_heldout(snap, run_dir, run_no)
    return snap.run_r5("line-windows+name", run_dir, run_no, data_dir=snap.DATA)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--n", type=int, choices=(1, 2), required=True)
    ap.add_argument("--heldout", action="store_true")
    a = ap.parse_args()
    run(a.model, a.run_dir, a.n, a.heldout)
