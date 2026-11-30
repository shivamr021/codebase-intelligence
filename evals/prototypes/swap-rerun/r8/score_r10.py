"""R8 r10 baseline: row N (the fixed-index run's setup, unchanged) scored on the 40 frozen r10 unseen questions.
For each question exactly what fixplan/run.py did for an r9 question: pinned embedder query path (no prefix), the same
keyword list, fusion and cut to 50 (`engine.search`), the pinned reranker on plain text (`engine.jina`, whole-list
cache, new file), collapse and strict span-hit@5 (`rescore.hit(ranked, q, True)`). Piece records are rebuilt from
units-n without re-indexing; piece vectors come only from the source `freeze/vectors.npy`. Nothing is tuned.
CLI (under fixplan/run.sh):
  --parity --source RUN --manifest-r9 MANIFEST-r9.json --out RUNDIR/parity   the 175 r9 records against freeze/
  --source RUN --manifest MANIFEST-r10.json --manifest-r9 MANIFEST-r9.json --out RUNDIR/run-1 [--run1 RUNDIR/run-1]
Refuses (before E.start and before any ScoreCache) an --out inside the source run (rc 2), another source, an --out
holding result.json / parity.json / jina-cache.jsonl, and an r10 run with no `parity/parity.json` saying parity_ok."""
import argparse
import collections
import hashlib
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.realpath(os.path.join(HERE, "..", ".."))
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
SHARED = os.path.join(LAB, "shared")
if SHARED not in sys.path:
    sys.path.append(SHARED)

SOURCE_RUN = os.path.join(SHARED, "data", "runs", "20261124-145210-p4-fixed-index")
MANIFEST_NAME, QUESTIONS_KEY = "MANIFEST-r10.json", "r10-unseen/queries-r10-unseen.json"
PIN = "f7666d5393b97721810d3b44ea831b7e0e382c6dc3d22d5346621c4976fb0b24"
N_QUESTIONS, PER_REPO, DEPTH, PIECES, R9_RECORDS = 40, 8, 50, 21190, 175
NEED = ("repo", "question", "file", "start_line", "end_line")  # run.py:224
SETS = ("dev", "heldout", "github")
PARITY_TOTALS = {"dev": [80, 100], "heldout": [20, 32], "github": [23, 33]}  # REPORT-CK-RUN.md:31-33
VEC_TOL, SCORE_TOL = 1e-5, 1e-4  # run.py:36
_MODS, _QUERY = {}, []


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`; the message starts with the gate's word."""


def _load(name):
    """A fixplan module (index, rescore, library) loaded read only by path, once."""
    if name not in _MODS:
        spec = importlib.util.spec_from_file_location(f"r10_{name}", os.path.join(FIXPLAN, f"{name}.py"))
        _MODS[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_MODS[name])
    return _MODS[name]


def _sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _sha_file(path):
    with open(path, "rb") as fh:
        return _sha_bytes(fh.read())


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _rel(manifest, questions):
    man, q = os.path.realpath(manifest), os.path.realpath(questions)
    return os.path.relpath(q, os.path.dirname(man)).replace(os.sep, "/")


# --- seams (tested) ------------------------------------------------------------------------------------------------

def name_rule(manifest, questions):
    """A1: the question path as given when it is `r10-unseen/queries-r10-unseen.json` beside `MANIFEST-r10.json`;
    decided by the paths alone, before anything is opened."""
    if os.path.basename(os.path.realpath(manifest)) != MANIFEST_NAME or _rel(manifest, questions) != QUESTIONS_KEY:
        raise Blocked(f"name {questions}: only {QUESTIONS_KEY} beside {MANIFEST_NAME} is scored")
    return questions


def sha_gate(questions, manifest, pin):
    """A2: the parsed records of the question file when the sha256 of its bytes equals both `pin` and the manifest's
    pin for its own key; no other `files` entry is hashed or opened."""
    name_rule(manifest, questions)
    key = _rel(manifest, questions)
    want = _json(manifest).get("files", {}).get(key)
    with open(questions, "rb") as fh:
        raw = fh.read()
    got = _sha_bytes(raw)
    if want is None:
        raise Blocked(f"sha {key} has no pin in {manifest}")
    if got != pin or got != want:
        raise Blocked(f"sha {key} is {got}; pin argument {pin}, manifest pin {want}")
    return json.loads(raw)["queries"]


def check_records(records, repos, data_root):
    """A3: (scorable records, unscorable ids, test-gold ids). 40 records; a record missing a field run.py:224 needs or
    outside `repos` is listed UNSCORABLE (never dropped silently); a gold that is no library file is listed under
    test_golds and still scored (run.py:229). With every record scorable, each repo holds 8."""
    L = _load("library")
    ids = [r.get("id") for r in records]
    if len(records) != N_QUESTIONS or len(set(ids)) != len(ids):
        raise Blocked(f"count {len(records)} records ({len(set(ids))} distinct ids), want {N_QUESTIONS}")
    alternates = [r.get("id") for r in records if "alternates" in r]
    if alternates:
        raise Blocked(f"alternates {alternates}: run.py never scores them (rescore.py:2)")
    ok = [all(k in r for k in NEED) and r["repo"] in repos for r in records]
    scorable = [r for r, y in zip(records, ok) if y]
    unscorable = [r.get("id") for r, y in zip(records, ok) if not y]
    test_golds = [r["id"] for r in scorable if not L.is_library_file(r["file"], os.path.join(data_root, r["repo"]))]
    if not unscorable:
        per = collections.Counter(r["repo"] for r in scorable)
        if per != {r: PER_REPO for r in repos}:
            raise Blocked(f"per-repo {dict(sorted(per.items()))}, want {PER_REPO} for each of {sorted(repos)}")
    return scorable, unscorable, test_golds


def check_source(source):
    """F: the sorted names of `freeze/manifest.json` when every listed file re-hashes to its pin."""
    folder = os.path.join(source, "freeze")
    try:
        files = _json(os.path.join(folder, "manifest.json"))["files"]
    except (OSError, ValueError, KeyError, TypeError) as err:
        raise Blocked(f"freeze manifest unreadable in {source}: {err!r}")
    if not isinstance(files, dict) or not files:
        raise Blocked(f"freeze manifest lists no files in {source}")
    for name, want in sorted(files.items()):
        path = os.path.join(folder, name)
        if not os.path.isfile(path) or _sha_file(path) != want:
            raise Blocked(f"freeze {name} is missing or its sha256 differs from freeze/manifest.json")
    return sorted(files)


def parity_gate(run_dir):
    """G: the parity document of `run_dir/parity/parity.json` when it says `parity_ok: true` (the bool)."""
    path = os.path.join(run_dir, "parity", "parity.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {path} missing or unreadable: {err!r}")
    if not isinstance(doc, dict) or doc.get("parity_ok") is not True:
        raise Blocked(f"parity {path} parity_ok={doc.get('parity_ok') if isinstance(doc, dict) else doc!r}")
    return doc


def score_row(ranked, record):
    """B: (hit5, first_hit_rank): `rescore.hit(ranked, q, True)` and the 1-based position of the first strict span hit
    in `collapse_top(ranked, 5)` (None for a miss)."""
    RS = _load("rescore")
    top = RS.collapse_top(ranked, RS.K)
    rank = next((n for n, piece in enumerate(top, start=1) if RS.span_hit(piece, record)), None)
    hit5 = RS.hit(ranked, record, True)
    if hit5 != (rank is not None):
        raise Blocked(f"hit rank {rank} disagrees with rescore.hit {hit5} for {record.get('id')}")
    return hit5, rank


def raw_hit5(ranked, record):
    """Strict span-hit@5 over the raw top 5 (collapse off), information only (run.py hits[1])."""
    return _load("rescore").hit(ranked, record, False)


def question_vectors(records):
    """C: one vector per record, in order: the pinned app query path (`R.app_embedder()[1]`) on `question` only."""
    if not _QUERY:
        import retrieval as R
        _QUERY.append(R.app_embedder()[1])
    return [[float(x) for x in _QUERY[0](r["question"])] for r in records]


def flips(run1, run2):
    """D: sorted ids whose hit5 changed or whose 50 scores moved more than 1e-4 anywhere (run.py:274-275)."""
    one, two = run1["questions"], run2["questions"]
    if sorted(one) != sorted(two):
        raise Blocked("flips: run 1 and run 2 hold different question ids")
    out = []
    for q in sorted(two):
        a, b = one[q]["scores"], two[q]["scores"]
        if one[q]["hit5"] != two[q]["hit5"] or len(a) != len(b) or max(
                (abs(x - y) for x, y in zip(a, b)), default=0.0) > SCORE_TOL:
            out.append(q)
    return out


def table(result):
    """H: report text for a result dict: the per-question table sorted by id (`miss` when no hit is in the collapsed
    top 5), then the totals lines. A measurement only: it carries no judgement words."""
    lines = ["id | repo | language | hit5 | first_hit_rank", "---|---|---|---|---"]
    for qid in sorted(result["questions"]):
        v = result["questions"][qid]
        rank = "miss" if v["first_hit_rank"] is None else str(v["first_hit_rank"])
        lines.append(f"{qid} | {v['repo']} | {v['language']} | {'yes' if v['hit5'] else 'no'} | {rank}")
    t = result["totals"]
    lines += ["", f"Total hit@5: {t['all'][0]}/{t['all'][1]}",
              "By repo: " + ", ".join(f"{r} {h}/{n}" for r, (h, n) in sorted(t["repo"].items())),
              "By language: " + ", ".join(f"{k} {h}/{n}" for k, (h, n) in sorted(t["language"].items()))]
    if result.get("flips") is not None:
        lines.append(f"Run-2 flips: {len(result['flips'])} {result['flips']}")
    return "\n".join(lines) + "\n"


def inside(path, root):
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or p.startswith(r + os.sep)


# --- the run -------------------------------------------------------------------------------------------------------

def _setup(a):
    """E.start, settings equal to the source run's, MANIFEST-r9 pins re-hashed, pieces rebuilt from units-n."""
    import numpy as np
    ix = _load("index")
    E = ix.C.E
    R = E.R
    print(f"SCORE_R10 sha256 {_sha_file(os.path.abspath(__file__))}", flush=True)
    if not os.environ.get("LANE_LOG"):
        raise Blocked("no-lane-log: run under swap-rerun/fixplan/run.sh")
    meta = E.start()
    meta["lane_code"] = dict(meta.get("lane_code", {}), r8={f: _sha_file(os.path.join(HERE, f))
                                                             for f in ("score_r10.py", "test_score_r10.py")})
    src = os.path.realpath(a.source)
    saved = _json(os.path.join(src, "result.json"))
    for part in ("embed", "jina"):
        if saved["settings"][part] != meta["settings"][part]:
            raise Blocked(f"settings {part} differ from the source run's")
    doc9 = _json(a.manifest_r9)
    folder9 = os.path.dirname(os.path.abspath(a.manifest_r9))
    for name, want in sorted(doc9["files"].items()):
        if _sha_file(os.path.join(folder9, name)) != want:
            raise Blocked(f"manifest-r9 {name} sha256 differs")
    repos, units_dir, pieces = sorted(doc9["units"]), os.path.join(FIXPLAN, "index-n"), []
    count, offsets = ix._tools()
    for repo in repos:
        path = os.path.join(units_dir, f"units-n-{repo}.json")
        if _sha_file(path) != doc9["units"][repo]:
            raise Blocked(f"units-n-{repo}.json sha256 differs from the MANIFEST-r9 pin")
        root = os.path.join(R.DATA, repo)
        pieces += ix.finalize_n(repo, root, ix.load_units_n(units_dir, repo, root), count)
    texts = _json(os.path.join(src, "freeze", "texts.json"))
    if list(dict.fromkeys(p["text"] for p in pieces)) != texts:
        raise Blocked("pieces: rebuilt piece texts differ from freeze/texts.json")
    if len(pieces) != PIECES:
        raise Blocked(f"pieces {len(pieces)} != {PIECES}")
    print(f"PIECES {len(pieces)} texts {len(texts)} = freeze/texts.json; units from units-n ({len(repos)} repos)",
          flush=True)
    vectors, row = np.load(os.path.join(src, "freeze", "vectors.npy")), {t: i for i, t in enumerate(texts)}

    def piece_embed(batch):  # a text not in freeze/texts.json raises KeyError, never embeds
        return [[float(x) for x in vectors[row[t]]] for t in batch]
    return dict(E=E, R=R, RS=_load("rescore"), meta=meta, saved=saved, repos=repos, pieces=pieces, offsets=offsets,
                piece_embed=piece_embed, src=src)


def _score(ctx, every, out, want_pairs):
    """Question vectors, E.search (fusion, cut to 50), PLAN, E.jina with a new cache in `out`: run.py:236-240."""
    E = ctx["E"]
    qv = question_vectors(every)
    qvec = {r["question"]: v for r, v in zip(every, qv)}
    found = E.search(ctx["pieces"], every, ctx["piece_embed"], qvec.__getitem__, ctx["offsets"])
    cache = os.path.join(out, "jina-cache.jsonl")
    if os.path.lexists(cache):
        raise Blocked(f"cache-exists {cache}")
    plan = sum(len(found["fused"][r["id"]]) for r in every)  # no cache yet: every pair is new
    print(f"PLAN new reranker pairs {plan}", flush=True)
    if plan != want_pairs:
        raise Blocked(f"plan {plan} new reranker pairs != {want_pairs}")
    scores, ranked, facts = E.jina(every, found["fused"], found["texts"], cache, ctx["meta"])
    print(f"JINA {json.dumps(facts, sort_keys=True)}", flush=True)
    if facts.get("pairs") != want_pairs or facts.get("reused") != 0:
        raise Blocked(f"jina facts pairs {facts.get('pairs')} reused {facts.get('reused')} != {want_pairs}, 0")
    return qvec, found, scores, ranked, facts


def _diff(a, b):
    return max((abs(float(x) - float(y)) for x, y in zip(a, b)), default=0.0) if len(a) == len(b) else float("inf")


def _parity(a):
    ctx = _setup(a)
    RS, src = ctx["RS"], ctx["src"]
    folder = os.path.dirname(os.path.abspath(a.manifest_r9))
    every, by_set = [], {}
    for s in SETS:
        recs = _json(os.path.join(folder, f"queries-r9-{s}.json"))["queries"]
        by_set[s] = [q for q in recs if all(k in q for k in NEED) and q["repo"] in ctx["repos"]]
        every += by_set[s]
    if len(every) != R9_RECORDS:
        raise Blocked(f"parity r9 records {len(every)} != {R9_RECORDS}")
    qvec, found, scores, ranked, facts = _score(ctx, every, a.out, R9_RECORDS * DEPTH)
    fz = {n: _json(os.path.join(src, "freeze", f"{n}.json")) for n in ("query-vectors", "fused", "scores", "ranked")}
    ids = [q["id"] for q in every]
    va = [_diff(qvec[q["question"]], fz["query-vectors"][q["question"]]) for q in every]
    pa = sum(d <= VEC_TOL for d in va)
    pb = sum(found["fused"][i] == fz["fused"][i] for i in ids)
    sc = [_diff(scores[i], fz["scores"][i]) for i in ids]
    pc = sum(d <= SCORE_TOL and [e["id"] for e in ranked[i]] == [e["id"] for e in fz["ranked"][i]]
             for i, d in zip(ids, sc))
    hits = {q["id"]: RS.hit(ranked[q["id"]], q, True) for q in every}
    pd = sum(hits[i] == ctx["saved"]["hits"][i][0] for i in ids)
    base = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    totals = {}
    for s in SETS:
        common = [q["id"] for q in by_set[s] if isinstance(base["sets"][s]["main"].get(q["id"]), bool)]
        totals[s] = [sum(hits[i] for i in common), len(common)]
    n = len(ids)
    ok = pa == pb == pc == pd == n and totals == PARITY_TOTALS
    print(f"PARITY (a) query vectors {pa}/{n} max-diff {max(va):.3g}", flush=True)
    print(f"PARITY (b) fused {pb}/{n}", flush=True)
    print(f"PARITY (c) scores within 1e-4 and ranked ids equal {pc}/{n} max-score-diff {max(sc):.3g}", flush=True)
    print(f"PARITY (d) hit5 = result.json hits[0] {pd}/{n}; totals dev {totals['dev'][0]}/{totals['dev'][1]}"
          f" heldout {totals['heldout'][0]}/{totals['heldout'][1]} github {totals['github'][0]}/{totals['github'][1]}",
          flush=True)
    doc = {"parity_ok": ok, "a_query_vectors": [pa, n], "b_fused": [pb, n], "c_scores_ranked": [pc, n],
           "d_hits": [pd, n], "totals": totals, "max_vector_diff": max(va), "max_score_diff": max(sc), "jina": facts,
           "meta": ctx["E"].finish(ctx["meta"])}
    print(f"PARITY parity_ok {ok} sha256 {ctx['E'].publish(os.path.join(a.out, 'parity.json'), doc)}", flush=True)
    if not ok:
        raise Blocked("parity-miss: see the PARITY lines; nothing is adjusted")
    return 0


def _r10(a):
    import retrieval as R
    qpath = os.path.join(os.path.dirname(os.path.abspath(a.manifest)), QUESTIONS_KEY)
    name_rule(a.manifest, qpath)
    records = sha_gate(qpath, a.manifest, PIN)
    doc10, doc9 = _json(a.manifest), _json(a.manifest_r9)
    repos = sorted(doc9["units"])
    if doc10.get("counts", {}).get("per_repo") != {r: PER_REPO for r in repos}:
        raise Blocked(f"per-repo MANIFEST-r10 counts {doc10.get('counts')} != {PER_REPO} for each of {repos}")
    scorable, unscorable, test_golds = check_records(records, repos, R.DATA)
    if unscorable or test_golds:
        print(f"UNSCORABLE {len(unscorable)} {unscorable}\nTEST-GOLDS {len(test_golds)} {test_golds}", flush=True)
        raise Blocked(f"unscorable {unscorable} test_golds {test_golds}: BLOCKER, never a smaller baseline")
    parity_gate(os.path.dirname(os.path.realpath(a.out)))
    one = _json(os.path.join(a.run1, "result.json")) if a.run1 else None
    ctx = _setup(a)
    RS = ctx["RS"]
    qvec, found, scores, ranked, facts = _score(ctx, scorable, a.out, N_QUESTIONS * DEPTH)
    rows = {}
    for q in scorable:
        hit5, rank = score_row(ranked[q["id"]], q)
        rows[q["id"]] = {"repo": q["repo"], "language": q["language"], "hit5": hit5,
                         "hit5_raw": raw_hit5(ranked[q["id"]], q), "first_hit_rank": rank,
                         "fused": [e["id"] for e in found["fused"][q["id"]]],
                         "ranked": [e["id"] for e in ranked[q["id"]]], "scores": [float(s) for s in scores[q["id"]]]}
    totals = {"all": [sum(v["hit5"] for v in rows.values()), N_QUESTIONS], "repo": {}, "language": {}}
    for v in rows.values():
        for part, key in (("repo", v["repo"]), ("language", v["language"])):
            got = totals[part].setdefault(key, [0, 0])
            got[0], got[1] = got[0] + v["hit5"], got[1] + 1
    if any(n != PER_REPO for _, n in totals["repo"].values()):
        raise Blocked(f"per-repo totals {totals['repo']}")
    vecs = {q["question"]: qvec[q["question"]] for q in scorable}
    flipped = None
    if one is not None:
        old_vecs = _json(os.path.join(a.run1, "query-vectors.json"))
        fused_diff = [i for i in rows if rows[i]["fused"] != one["questions"][i]["fused"]]
        vec_diff = max(_diff(vecs[q], old_vecs[q]) for q in vecs)
        if fused_diff or vec_diff > VEC_TOL:
            print(f"BLOCKED nondeterminism fused differs {fused_diff} query max-diff {vec_diff:.3g}", flush=True)
            raise SystemExit(4)
        flipped = flips(one, {"questions": rows})
        print(f"RUN 2 flips {len(flipped)} {flipped} query max-diff {vec_diff:.3g} fused differs 0", flush=True)
    print(f"QUERY-VECTORS sha256 {ctx['E'].publish(os.path.join(a.out, 'query-vectors.json'), vecs)}", flush=True)
    print(f"RESULT all {totals['all'][0]}/{totals['all'][1]} repo {json.dumps(totals['repo'], sort_keys=True)}"
          f" language {json.dumps(totals['language'], sort_keys=True)}", flush=True)
    doc = {"meta": ctx["E"].finish(ctx["meta"]), "manifest_r10_sha256": _sha_file(a.manifest),
           "queries_sha256": _sha_file(qpath), "run1": a.run1, "jina": facts, "questions": rows, "totals": totals,
           "flips": flipped}
    print(f"WROTE result.json sha256 {ctx['E'].publish(os.path.join(a.out, 'result.json'), doc)}", flush=True)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for flag in ("--source", "--manifest-r9", "--out"):
        ap.add_argument(flag, required=True)
    ap.add_argument("--manifest", help="MANIFEST-r10.json (r10 runs only)")
    ap.add_argument("--run1", help="run 1's folder: this is run 2 (new cache, flips counted)")
    ap.add_argument("--parity", action="store_true", help="the 175 r9 records against the source freeze/")
    a = ap.parse_args(argv)
    if inside(a.out, a.source):
        print(f"BLOCKED out-inside-source {a.out}")
        return 2
    if os.path.realpath(a.source) != os.path.realpath(SOURCE_RUN):
        print(f"BLOCKED source-not-fixed-index {a.source}")
        return 1
    if a.parity == bool(a.manifest) or (a.parity and a.run1):
        print("BLOCKED flags: --parity takes no --manifest or --run1; an r10 run needs --manifest")
        return 1
    done = "parity.json" if a.parity else "result.json"
    if os.path.lexists(os.path.join(a.out, done)):
        print(f"BLOCKED out-exists {done} in {a.out}")
        return 1
    if os.path.lexists(os.path.join(a.out, "jina-cache.jsonl")):  # E2: run 2 (every run) reranks with a new cache
        print(f"BLOCKED cache-exists {os.path.join(a.out, 'jina-cache.jsonl')}: every run needs a new empty cache")
        return 1
    if a.run1 and not os.path.isfile(os.path.join(a.run1, "result.json")):
        print(f"BLOCKED run1-missing result.json in {a.run1}")
        return 1
    try:
        check_source(a.source)
        os.makedirs(a.out, exist_ok=True)
        return _parity(a) if a.parity else _r10(a)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
