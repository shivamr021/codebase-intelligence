"""P4 round 7, model 1: the kept stack `6d` with another first-stage vector model.

Runs in .venv-app over the live shared/retrieval.py (never edited; its sha256 is gated by hand).
The wrapper patches module names only, for the length of one call: `app_embedder` (the vector
swap), `arm_rankings` and `fixed_index` (the GitHub 40 ranked beside dev + held-out, each leg's
own top 200 saved), `R6_BASE_DIR` and `rerank.rerank_saved` (6d reads the base it is given), and
the module's `json` (the run JSON gets `embed_model` and `github` before its one write).
"""
import contextlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "shared"))
CAPS = (512, 2048, 8192)
BGE = {"id": "Qdrant/bge-small-en-v1.5-onnx-Q", "revision": "aa8f8b060edb00e03bfdd08813a2949946c8ba55"}  # the app's
M1 = {"id": "jinaai/jina-embeddings-v2-base-code", "revision": "516f4baf13dec4ddddda8631e019b5737c8bc250"}
GITHUB = os.path.join(SHARED, "queries-r7-github.json")
GITHUB_SHA256 = "b85237298afcc0f82c23081699ea86240a63b03df7ac5b742d33321291d095e4"  # brief gate 1


def load_retrieval(path=None):
    """A fresh module object of shared/retrieval.py (or a scratch copy), shared/ on sys.path."""
    if SHARED not in sys.path:
        sys.path.insert(0, SHARED)
    spec = importlib.util.spec_from_file_location("retrieval_r7", path or os.path.join(SHARED, "retrieval.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@contextlib.contextmanager
def patched(obj, **names):
    old = {k: getattr(obj, k) for k in names}
    for k, v in names.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(obj, k, v)


class _Json:
    """The run module's `json` for one call: its one dump of a run result gets the extra keys."""

    def __init__(self, extra):
        self.extra = extra

    def __getattr__(self, name):
        return getattr(json, name)

    def dump(self, obj, fh, **kw):
        if isinstance(obj, dict) and "step" in obj:
            obj.update(self.extra(os.path.dirname(fh.name)))
            # retrieval.py opened the empty placeholder; the whole file replaces it in one step
            return write_safe(fh.name, json.dumps(obj, **kw), replace=True)
        return json.dump(obj, fh, **kw)


RERANK_BATCH, RERANK_MAX_LENGTH = 4, 1024  # memory audit: batch 4 peaks 2.77 GB; the model's own input limit


def versions():
    from importlib.metadata import version
    return {"fastembed": version("fastembed"), "onnxruntime": version("onnxruntime")}


def threads():
    return int(os.environ.get("EMBED_THREADS", "8"))


def rerank_settings(R, step="6d"):
    """What a resume compares: a run JSON scored under other settings is never reused."""
    return {"reranker_onnx_sha256": R.RERANK_MODELS[step][2], "batch_size": RERANK_BATCH, "mem_arena": False,
            "threads": threads(), "max_length": RERANK_MAX_LENGTH, **versions()}


def scorer_cls(base_cls):
    """rerank.CrossEncoderScorer at batch 4 with ONNX's memory pool off (memory goes back after
    each batch; fastembed 0.9.1 common/onnx_model.py:30,192)."""
    import functools
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    return functools.partial(base_cls, batch_size=RERANK_BATCH,
                             encoder_cls=functools.partial(TextCrossEncoder, enable_cpu_mem_arena=False))


LAST = {"phase": "load"}  # the latest PROGRESS state; the heartbeat repeats it


def progress(**kw):
    import time
    LAST.clear()
    LAST.update(kw)
    print("PROGRESS " + " ".join(f"{k}={v}" for k, v in kw.items()) + f" ts={int(time.time())}", flush=True)


def _fsync_dir(folder):
    fd = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_safe(path, text, replace=False):
    """Temp file in the same folder, flush + fsync, then os.link (write-once: an existing name
    raises FileExistsError) or os.replace (small state files, or the empty placeholder retrieval.py
    opens before its dump). A cut at any point leaves the old name absent, empty or whole."""
    folder = os.path.dirname(os.path.abspath(path))
    tmp = os.path.join(folder, f".{os.path.basename(path)}.{os.getpid()}.tmp")
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        if replace:
            os.replace(tmp, path)
        else:
            os.link(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    _fsync_dir(folder)


def _to_crash(path):
    if os.path.exists(path):
        os.replace(path, path + ".crash")


def resume_check(json_path, log, settings=None):
    """"reuse" (run JSON parses, <log>.exit holds 0, its `settings` equal the arm's), "todo" (never
    started) or "redo": the run JSON and the log files are renamed .crash first."""
    if not os.path.exists(json_path) and not os.path.exists(log):
        return "todo"
    try:
        with open(json_path) as fh:
            doc = json.load(fh)
        with open(log + ".exit") as fh:
            ok = fh.read().strip() == "0"
        ok = ok and (settings is None or doc.get("settings") == settings)
    except (OSError, ValueError):
        ok = False
    if ok:
        return "reuse"
    for p in (json_path, log, log + ".exit", log + ".pid", log + ".mem"):
        _to_crash(p)
    return "redo"


def check_github(R, path, sha):
    got = R.sha256_file(path)
    if got != sha:
        raise R.GateFail(f"{os.path.basename(path)} changed since it was frozen: sha256 {got} != {sha}")
    return got


def _scored(R, queries, part):
    import statistics
    top5 = [sum(e["tokens"] for e in part[x["id"]][:5]) for x in queries]
    return dict(R.r6_scores(queries, part), top5_tokens_median=statistics.median(top5), ranked=part)


class BaseMismatch(RuntimeError):
    """The base run a rerank would read was ranked by another first-stage model than the arm's."""


def run_rerank(R, base_dir, run_dir, run_no, embed_model, step="6d", github_path=GITHUB, github_sha=GITHUB_SHA256,
               data_dir=None):
    """Step 6d through the live run_r6, re-sorting the base run in `base_dir` (R6_BASE_DIR is
    repointed for the call); its GitHub 40 are re-sorted by the same scorer."""
    gh_sha = check_github(R, github_path, github_sha)
    github = R.load_json(github_path)["queries"]
    base = R.load_json(os.path.join(base_dir, f"run-{run_no}", "6-base.json"))
    if base.get("embed_model", BGE) != embed_model:  # a saved base with no key is the app's bge-small
        raise BaseMismatch(f"base {base_dir} was ranked by {base.get('embed_model', BGE)}, not {embed_model}")
    import rerank as RR
    cap, sort, settings = {}, RR.rerank_saved, rerank_settings(R, step)
    made = scorer_cls(RR.CrossEncoderScorer)

    def scorer(*a, **kw):
        cap["scorer"] = made(*a, **kw)
        if cap["scorer"].limit != RERANK_MAX_LENGTH:
            raise R.GateFail(f"reranker input limit {cap['scorer'].limit} != {RERANK_MAX_LENGTH}")
        return cap["scorer"]

    def rerank_saved(queries, saved, texts, score, **kw):
        everyone = queries + github
        done = []

        def counted(query, pieces):
            out = score(query, pieces)
            done.append(query)
            progress(done=len(done), total=len(everyone))
            return out
        out = sort(everyone, dict(saved, **base["github"]["ranked"]), texts, counted, **kw)
        cap["github"] = {x["id"]: out.pop(x["id"]) for x in github}
        return out

    def extra(folder):
        return {"embed_model": embed_model, "settings": settings, "github_sha256": gh_sha,
                "github": _scored(R, github, cap["github"])}
    with patched(R, R6_BASE_DIR=base_dir, json=_Json(extra)), patched(RR, rerank_saved=rerank_saved, CrossEncoderScorer=scorer):
        R.run_r6(step, run_dir, run_no, data_dir=data_dir or R.DATA)
    return R.load_json(os.path.join(run_dir, f"run-{run_no}", f"{step}.json"))


LEG_DEPTH = 200


def leg_tops(indexes, queries, query_vector, depth=LEG_DEPTH):
    """{query id: {"vector" | "bm25": [[chunk id, score], ...]}}: each leg's own top `depth`, from
    its own search beside the RRF_PER_LEG one (retrieval.py:974-975), before any fusion."""
    import numpy as np
    from bm25 import BM25Index, code_tokens
    keyword, where, out = {}, {}, {}
    for x in queries:
        idx = indexes[x["repo"]]
        if x["repo"] not in keyword:
            keyword[x["repo"]] = BM25Index(idx.chunks)
            where[x["repo"]] = {c["id"]: i for i, c in enumerate(idx.chunks)}
        kw, pos = keyword[x["repo"]], where[x["repo"]]
        q = np.asarray(query_vector(x["question"]), dtype=np.float64)
        vs, bs = idx.vecs @ (q / np.linalg.norm(q)), kw.bm25.get_scores(code_tokens(x["question"]))
        out[x["id"]] = {"vector": [[c["id"], float(vs[pos[c["id"]]])] for c in idx.search(q, depth)],
                        "bm25": [[c["id"], float(bs[pos[c["id"]]])] for c in kw.search(x["question"], depth)]}
    return out


def run_base(R, run_dir, run_no, embedder=None, embed_model=BGE, github_path=GITHUB, github_sha=GITHUB_SHA256,
             legs=True, data_dir=None):
    """Step 6-base through the live run_r6; `embedder` (embed, query_vector) replaces the app's.
    The GitHub 40 are ranked in the same call (same indexes) and scored apart from dev + held-out."""
    gh_sha = check_github(R, github_path, github_sha)
    github = R.load_json(github_path)["queries"]
    cap, rank, index = {"index": {}}, R.arm_rankings, R.fixed_index

    def fixed_index(arm, repo, chunks, embed, **kw):
        cap["index"][repo] = index(arm, repo, chunks, embed, **kw)
        return cap["index"][repo]

    def arm_rankings(arm, chunks, queries, embed, query_vector, offsets, unit_end, **kw):
        ranked = rank(arm, chunks, queries + github, embed, query_vector, offsets, unit_end, **kw)
        cap.update(github={x["id"]: ranked.pop(x["id"]) for x in github}, offsets=offsets)
        if legs:
            cap["legs"] = leg_tops(cap["index"], queries + github, query_vector)
        return ranked

    def extra(folder):
        part = {q: [R.compact(e, len(cap["offsets"](e["text"]))) for e in es] for q, es in cap["github"].items()}
        out = {"embed_model": embed_model, "settings": {"threads": threads(), **versions()}, "github_sha256": gh_sha,
               "github": _scored(R, github, part)}
        if legs:
            path = os.path.join(folder, "legs.json")
            if os.path.exists(path):
                raise R.GateFail(f"{path} exists; raw run data is write-once")
            write_safe(path, json.dumps(cap["legs"]))
            out.update(legs_file="legs.json", leg_depth=LEG_DEPTH)
        return out
    names = {"json": _Json(extra), "arm_rankings": arm_rankings, "fixed_index": fixed_index}
    if embedder is not None:
        names["app_embedder"] = lambda: embedder  # run_r6 calls app_embedder() with no argument
    with patched(R, **names):
        R.run_r6("6-base", run_dir, run_no, data_dir=data_dir or R.DATA)
    return R.load_json(os.path.join(run_dir, f"run-{run_no}", "6-base.json"))


def cut_counts(lengths, caps=CAPS):
    """{cap: texts longer than cap tokens}."""
    return {cap: sum(n > cap for n in lengths) for cap in caps}


def _top5(rank):
    return rank is not None and rank <= 5


def flip_table(queries, new, old):
    """(fixes, losses) at strict span-hit@5: ids old missed and new hit, ids old hit and new missed."""
    return ([x["id"] for x in queries if _top5(new[x["id"]]) and not _top5(old[x["id"]])],
            [x["id"] for x in queries if _top5(old[x["id"]]) and not _top5(new[x["id"]])])


def _read(c):
    return c.get("matched", c)  # a small-to-big entry is judged by its window, as span_hit does


def _over(m, repo, file, start, end, slack=0):
    return (m["repo"] == repo and m["file"] == file and m["start_line"] <= end + slack
            and m["read_end_line"] >= start - slack)


def side_scores(queries, ranked, alternates, top=5):
    """Top-5 counts: strict span-hit, with accepted alternates (gold or any alternate span read),
    and near@10 (same repo and file, the read lines within 10 lines of the gold)."""
    out = {"strict5": 0, "alt5": 0, "near10": 0, "alt_ids": [], "near_ids": []}
    for q in queries:
        head = [_read(c) for c in ranked[q["id"]][:top]]
        strict = any(_over(m, q["repo"], q["file"], q["start_line"], q["end_line"]) for m in head)
        alt = strict or any(_over(m, q["repo"], f, s, e) for f, s, e in alternates.get(q["id"], []) for m in head)
        near = any(_over(m, q["repo"], q["file"], q["start_line"], q["end_line"], 10) for m in head)
        out["strict5"] += strict
        out["alt5"] += alt
        out["near10"] += near
        if alt and not strict:
            out["alt_ids"].append(q["id"])
        if near and not strict:
            out["near_ids"].append(q["id"])
    return out


def unreachable_gold(queries, chunks):
    """Ids whose gold (repo, file) has no chunk at all (GAP-01: the walker's 50,000-byte skip)."""
    have = {(c["repo"], c["file"]) for c in chunks}
    return [q["id"] for q in queries if (q["repo"], q["file"]) not in have]


def reachable(queries, chunks):
    gone = set(unreachable_gold(queries, chunks))
    return [q for q in queries if q["id"] not in gone]


KEEP_FIXES, KEEP_LANGUAGES = 6, 3


def keep_rule(queries, m1_runs, bge_runs, side=None):
    """Owner keep rule, dev only: in both runs at least 6 fixes, 0 losses, fixes in at least 3
    languages. `side` ({name: (queries, m1_runs, bge_runs)}) is flipped and printed, never decides."""
    lang = {x["id"]: x["language"] for x in queries}
    runs = []
    for new, old in zip(m1_runs, bge_runs):
        fixes, losses = flip_table(queries, new, old)
        runs.append({"fixes": fixes, "losses": losses, "languages": len({lang[i] for i in fixes}),
                     "ok": len(fixes) >= KEEP_FIXES and not losses and len({lang[i] for i in fixes}) >= KEEP_LANGUAGES})
    keep = len(runs) == 2 and all(r["ok"] for r in runs)
    out = {"verdict": "keep m1" if keep else "keep bge-small", "runs": runs, "side": {}}
    for name, (qs, new_runs, old_runs) in (side or {}).items():
        out["side"][name] = [dict(zip(("fixes", "losses"), flip_table(qs, n, o))) for n, o in zip(new_runs, old_runs)]
    return out


def stored_embedder(roots, model=M1):
    """(embed, query_vector) read from vector stores, first root first; a text no store holds
    raises MissingVector, nothing is embedded at read time."""
    from models import MODELS
    from store import MissingVector, VectorStore
    cfg = MODELS[model["id"]]
    stores = {role: [VectorStore(os.path.join(r, role)) for r in roots] for role in ("passage", "query")}

    def get(role, text):
        for s in stores[role]:
            try:
                return s.get(model["revision"], role, cfg[f"{role}_prefix"], text)
            except MissingVector:
                continue
        raise MissingVector(f"no {role} vector of {model['id']} in {roots}")
    return (lambda texts: [get("passage", t) for t in texts]), (lambda text: get("query", text))


def lane_start(log):
    """<log>.pid (`<pid> <starttime>`), a phase=load line, and a heartbeat repeating the latest
    PROGRESS state every 30 s (a repeated done never reads as RUNNING to lane_probe)."""
    import threading
    import time
    if log:
        from lane_probe import proc_start
        write_safe(log + ".pid", f"{os.getpid()} {proc_start(os.getpid())}\n", replace=True)

    def heartbeat():
        while True:
            time.sleep(30)
            progress(**dict(LAST))
    progress(phase="load")
    threading.Thread(target=heartbeat, daemon=True).start()


VECTORS = os.path.join(SHARED, "data", "code-models", "r7-jina-v2")

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("base", "rerank", "resume"))
    ap.add_argument("--arm", required=True, choices=("bge", "m1"))
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--n", type=int, required=True, choices=(1, 2))
    ap.add_argument("--base-dir")
    ap.add_argument("--vectors", default="", help="comma-separated store roots, first wins (m1)")
    ap.add_argument("--log", help="resume: the arm's log; base/rerank: write <log>.pid")
    a = ap.parse_args()
    R = load_retrieval()
    if a.what == "resume":  # prints reuse | todo | redo (after renaming the torn arm .crash)
        print(resume_check(os.path.join(a.run_dir, f"run-{a.n}", "6d.json"), a.log, rerank_settings(R)))
        raise SystemExit(0)
    lane_start(a.log or os.environ.get("R7_LOG"))
    model = M1 if a.arm == "m1" else BGE
    if a.what == "base":
        emb = stored_embedder(a.vectors.split(",")) if a.arm == "m1" else None
        res = run_base(R, a.run_dir, a.n, embedder=emb, embed_model=model)
    else:
        res = run_rerank(R, a.base_dir, a.run_dir, a.n, embed_model=model)
    hits = lambda part: sum(R.in_top5(r) for r in res[part]["span_ranks"].values())  # noqa: E731
    print(f"{a.what} {a.arm} run {a.n}: dev {hits('dev')}/120, heldout {hits('heldout')}/40, network_calls {res['network_calls']}")
