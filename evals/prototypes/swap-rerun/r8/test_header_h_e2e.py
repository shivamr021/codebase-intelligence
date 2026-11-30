"""R8 run H end-to-end test (seam E, middle): one real question on the real requests pieces, real query path, real
legs and fusion, real jina (cache in tmp). Run under `systemd-run --user --scope -p MemoryMax=16G -p MemorySwapMax=0`
with HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1. Expectations are hand literals: N's saved freeze/ files (read only) for
the header off; for the header on, the requests count of a RED scratchpad script that calls only index.finalize_n,
index._tools()[0] and E.line_windows() (cited in REPORT-R8-H-N-RED.md), never header_h."""
import copy
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
import header_h  # noqa: E402
import score_r10  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
QDIR = os.path.join(LAB, "swap-rerun/questions")
UNITS = os.path.join(LAB, "swap-rerun/fixplan/index-n")
REQUESTS = os.path.join(LAB, "shared/data/requests")
QID = "R4-python-12"  # dev, an N hit (result.json hits [true, true]) on a crossing unit; gold adapters.py:481-510
ADAPTERS, AUTH = "src/requests/adapters.py", "src/requests/auth.py"
HEAD_A = "src/requests/adapters.py :: get_connection_with_tls_context\n"
HEAD_B = "src/requests/auth.py :: handle_401\n"


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _source_lines(file):
    """The line rule (coverage.py:39-42), written out here: read with errors replaced, split on newline."""
    with open(os.path.join(REQUESTS, file), encoding="utf-8", errors="replace") as fh:
        return fh.read().split("\n")


def _covered(pieces):
    return {(p["file"], n) for p in pieces for n in range(p["start_line"], p["end_line"] + 1)}


def test_one_real_question_changes_only_through_the_piece_text(tmp_path):
    """Break (E): anything other than the piece text changed on the way from pieces to hit. Header off: the header
    applied anyway, a query prefix or another query path, other legs, fusion or cut (fused ids must equal N's 50/50),
    jina fed another text (scores within 1e-4 of N's saved scores), another collapse or hit rule (ranked ids equal
    N's; hit5 true). Header on: a requests piece list other than the hand count (479 -> 481: the 2 crossing units
    adapters.py 455-510 and auth.py 273-319 replaced by 455-506 + 507-510 and 273-317 + 318-319), a piece without its
    own header or with it twice, a fused entry not read to its end, jina fed a text without its header (the cache's
    text sha256 per slot), a window text other than its source lines under the header, `recut` missing, coverage
    changed (the 2 crossing units deleted), or the input list changed in place."""
    import numpy as np
    import retrieval as R
    R.no_network()
    ix = score_r10._load("index")
    E = ix.C.E
    count = ix._tools()[0]
    root = os.path.join(R.DATA, "requests")
    pieces = ix.finalize_n("requests", root, ix.load_units_n(UNITS, "requests", root), count)
    before = copy.deepcopy(pieces)
    record = [q for q in _json(os.path.join(QDIR, "queries-r9-dev.json"))["queries"] if q["id"] == QID][0]
    meta = {"settings": E.settings()}
    texts = _json(os.path.join(SOURCE, "freeze", "texts.json"))
    vectors = np.load(os.path.join(SOURCE, "freeze", "vectors.npy"))
    row = {t: i for i, t in enumerate(texts)}

    def n_lookup(batch):  # N's own vectors; an unknown text raises KeyError
        return [[float(x) for x in vectors[row[t]]] for t in batch]
    embed = R.app_embedder()[0]

    def h_lookup(batch):  # the real pinned app embedder, one text at a time (batch 1)
        return [[float(x) for x in embed([t])[0]] for t in batch]

    (tmp_path / "off").mkdir()
    (tmp_path / "on").mkdir()
    off = header_h.one_question(pieces, n_lookup, record, meta, str(tmp_path / "off"), False)
    fused_n = [e["id"] for e in _json(os.path.join(SOURCE, "freeze", "fused.json"))[QID]]
    scores_n = _json(os.path.join(SOURCE, "freeze", "scores.json"))[QID]
    ranked_n = [e["id"] for e in _json(os.path.join(SOURCE, "freeze", "ranked.json"))[QID]]
    same_fused = sum(a == b for a, b in zip([e["id"] for e in off["fused"]], fused_n))
    score_ok = len(off["scores"]) == 50 and max(abs(a - b) for a, b in zip(off["scores"], scores_n)) <= 1e-4
    assert (len(pieces), len(off["pieces"]), same_fused, score_ok, [e["id"] for e in off["ranked"]] == ranked_n,
            off["hit5"]) == (479, 479, 50, True, True, True)

    on = header_h.one_question(pieces, h_lookup, record, meta, str(tmp_path / "on"), True)
    got = on["pieces"]
    spans = sorted((p["file"], p["start_line"], p["end_line"], p.get("recut")) for p in got
                   if (p["file"], p["name"]) in ((ADAPTERS, "get_connection_with_tls_context"), (AUTH, "handle_401")))
    assert (len(got), spans) == (481, [(ADAPTERS, 455, 506, [455, 510]), (ADAPTERS, 507, 510, [455, 510]),
                                       (AUTH, 273, 317, [273, 319]), (AUTH, 318, 319, [273, 319])])
    bad = [(p["file"], p["start_line"]) for p in got if not p["text"].startswith(f"{p['file']} :: {p['name']}\n")
           or p["text"].startswith(f"{p['file']} :: {p['name']}\n" * 2)]
    a, b = _source_lines(ADAPTERS), _source_lines(AUTH)
    windows = {(p["file"], p["start_line"]): p["text"] for p in got if p.get("recut")}
    assert (bad, windows) == ([], {(ADAPTERS, 455): HEAD_A + "\n".join(a[454:506]),
                                   (ADAPTERS, 507): HEAD_A + "\n".join(a[506:510]),
                                   (AUTH, 273): HEAD_B + "\n".join(b[272:317]), (AUTH, 318): HEAD_B + "\n".join(b[317:319])})
    by_id = {R.fixed_chunk_id("requests", p): p for p in got}
    with open(tmp_path / "on" / "jina-cache.jsonl", encoding="utf-8") as fh:
        slots = {r["id"]: r["h"] for r in map(json.loads, fh.read().splitlines()[1:])}
    jina_ok = [by_id[e["id"]]["text"].startswith(f"{e['file']} :: {e['name']}\n")
               and slots.get(i) == hashlib.sha256(by_id[e["id"]]["text"].encode()).hexdigest()
               for i, e in enumerate(on["fused"])]
    assert (len(on["fused"]), jina_ok, [e["read_end_line"] == e["end_line"] for e in on["fused"]]) == (
        50, [True] * 50, [True] * 50)
    assert (_covered(got) == _covered(before), pieces == before) == (True, True)
