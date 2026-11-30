"""V1 end-to-end tests (seam E): one real question, `R4-python-12` (dev), on H's real requests pieces (481, from
H's run-1/index/pieces.json, read only), real legs, fusion and cut. Run under `systemd-run --user --scope -p
MemoryMax=16G -p MemorySwapMax=0` with HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1. Expectations: H's own saved files
(read only) for the change off; hand vectors from a fake `send` at the HTTP boundary for the change on. The first
call is `R.no_network()`: this file has no network double, so every socket is refused for the whole process."""
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
import voyage_v1 as V  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
sys.path.append(os.path.join(LAB, "swap-rerun", "r8"))
import score_r10  # noqa: E402

H_RUN = os.path.join(LAB, "shared/data/runs/20261125-184640-p4-r8-h-n")
QDIR = os.path.join(LAB, "swap-rerun/questions")
QID = "R4-python-12"  # dev; H hit5 true, first_hit_rank 1 (H run-1/dev/result.json)


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _setup():
    import numpy as np
    import retrieval as R
    R.no_network()
    ix = score_r10._load("index")
    E = ix.C.E
    pieces = [p for p in _json(os.path.join(H_RUN, "run-1", "index", "pieces.json")) if p["repo"] == "requests"]
    texts = _json(os.path.join(H_RUN, "run-1", "index", "texts.json"))
    vectors = np.load(os.path.join(H_RUN, "run-1", "index", "vectors.npy"))
    record = [q for q in _json(os.path.join(QDIR, "queries-r9-dev.json"))["queries"] if q["id"] == QID][0]
    saved = _json(os.path.join(H_RUN, "run-1", "dev", "result.json"))["questions"][QID]
    return R, E, pieces, texts, vectors, record, saved, {"settings": E.settings()}


def test_change_off_reproduces_hs_fused_ranked_and_hit_for_one_real_question():
    """Break (E, middle 5): with the change off (H's bge vectors, bge question vector), anything on the path differs
    from H: the vector or keyword leg, `R.rrf` fusion, the cut to 50, the piece list, collapse or the span-hit rule
    (fused ids must equal H's saved 50, ranked ids H's saved ranking under H's saved jina scores, hit5 true at
    rank 1), or the vectors pre-normalised or looked up by the wrong row."""
    R, E, pieces, texts, vectors, record, saved, meta = _setup()
    lookup = V.vector_lookup(texts, vectors)
    off = V.one_question(pieces, lookup, record, meta, saved_scores=saved["scores"])
    assert (len(pieces), [e["id"] for e in off["fused"]] == saved["fused"],
            [e["id"] for e in off["ranked"]] == saved["ranked"], off["hit5"], off["first_hit_rank"]) == (
        481, True, True, True, 1)


def _unit(i):
    return [1.0 if j == i else 0.0 for j in range(1024)]


def test_change_on_moves_only_the_vector_leg_and_searches_with_the_voyage_question_vector(tmp_path, monkeypatch):
    """Break (E, edge 11): with the change on, the bge question vector used (a spy on `R.app_embedder` raises, with
    score_r10's query memo emptied), the hand question vector not the one searched with, the patch of
    `score_r10.question_vectors` still active after the call (a later change-off call would use Voyage vectors and
    still look like H), the keyword leg changed (it must be byte-equal to the change-off run), the piece vectors not
    the ones the fake `send` returned (one known piece, absent from H's vector top 50, gets the question's own
    direction, so it must lead the vector leg at score 1.0 and every other piece scores 0.0), or jina fed another
    text than H's piece text (each cache slot's text sha256)."""
    import numpy as np
    R, E, pieces, texts, vectors, record, saved, meta = _setup()
    off = V.one_question(pieces, V.vector_lookup(texts, vectors), record, meta, saved_scores=saved["scores"])
    once = [p["text"] for p in pieces]
    qb = np.asarray(score_r10.question_vectors([record])[0], dtype=np.float64)
    row = {t: i for i, t in enumerate(texts)}
    cos = {}
    for p in pieces:  # H's own cosine: the known piece is H's last (lowest) vector-leg piece, a unique text
        if once.count(p["text"]) == 1:
            v = vectors[row[p["text"]]].astype(np.float64)
            cos[p["id"]] = float(v @ qb / (np.linalg.norm(v) * np.linalg.norm(qb)))
    known = [p for p in pieces if p["id"] == min(cos, key=cos.get)][0]
    req = list(dict.fromkeys(once))

    def send(body):
        data = [{"object": "embedding", "embedding": _unit(1) if t == known["text"] else _unit(0), "index": i}
                for i, t in enumerate(body["input"])]
        return 200, json.dumps({"object": "list", "data": data, "model": "voyage-code-4",
                                "usage": {"total_tokens": len(body["input"])}})
    bodies = V.batch_bodies(req, "document", lambda t: 1)
    vecs, _usage = V.request_all(send, bodies, lambda t: 1, ledger=str(tmp_path / "ledger.jsonl"), build="e2e/run-1",
                                 voyage_estimate=len(req), sleep=lambda s: None)
    qdoc = {QID: {"question_sha256": hashlib.sha256(record["question"].encode()).hexdigest(), "vector": _unit(1)}}
    original = score_r10.question_vectors

    def no_bge(*args, **kwargs):
        raise AssertionError("bge loaded with the change on")
    monkeypatch.setattr(score_r10, "_QUERY", [])
    monkeypatch.setattr(R, "app_embedder", no_bge)
    (tmp_path / "on").mkdir()
    on = V.one_question(pieces, V.vector_lookup(req, np.asarray(vecs, dtype=np.float32)), record, meta,
                        cache_dir=str(tmp_path / "on"), query_lookup=V.query_lookup(qdoc))
    off_vec = [i for i, _ in off["legs"]["vector"]]
    on_vec = on["legs"]["vector"]
    assert (len(off_vec), known["id"] in off_vec, [i for i, _ in on_vec][:1], [s for _, s in on_vec]) == (
        50, False, [known["id"]], [1.0] + [0.0] * 49)
    assert (json.dumps(on["legs"]["bm25"]) == json.dumps(off["legs"]["bm25"]), on["qvec"] == _unit(1),
            score_r10.question_vectors is original) == (True, True, True)
    text_of = {p["id"]: p["text"] for p in pieces}
    with open(tmp_path / "on" / "jina-cache.jsonl", encoding="utf-8") as fh:
        slots = {r["id"]: r["h"] for r in map(json.loads, fh.read().splitlines()[1:])}
    assert [slots.get(i) == hashlib.sha256(text_of[e["id"]].encode()).hexdigest()
            for i, e in enumerate(on["fused"])] == [True] * 50
