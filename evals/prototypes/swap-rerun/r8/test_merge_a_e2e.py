"""R8 run A end-to-end test (seam E, middle): one real question on the real requests pieces, real query path, real
legs and fusion, real jina (cache in tmp). Run under `systemd-run --user --scope -p MemoryMax=16G -p MemorySwapMax=0`
with HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1. Expectations are hand literals: N's saved freeze/ files (read only) for
merge off; for merge on, the 9 requests merges hand-derived in RED by a scratchpad script that calls only
index.load_units_n, index.finalize_n and index._tools()[0] (cited in REPORT-R8-A-N-RED.md), never merge_a."""
import json
import os
import sys

sys.dont_write_bytecode = True
import merge_a  # noqa: E402
import score_r10  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SOURCE = os.path.join(LAB, "shared/data/runs/20261124-145210-p4-fixed-index")
QDIR = os.path.join(LAB, "swap-rerun/questions")
REQUESTS = os.path.join(LAB, "shared/data/requests")
QID = "R4-python-14"  # dev, an N miss (result.json hits [false, false]); gold src/requests/models.py:812-816


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _source_lines(file):
    """The line rule (coverage.py:39-42), written out here: read with errors replaced, split on newline."""
    with open(os.path.join(REQUESTS, file), encoding="utf-8", errors="replace") as fh:
        return fh.read().split("\n")


def _covered(pieces):
    out = set()
    for p in pieces:
        src = _source_lines(p["file"])
        out.update((p["file"], n) for n in range(p["start_line"], p["end_line"] + 1) if src[n - 1].strip())
    return out


def test_one_real_question_changes_only_through_the_piece_list(tmp_path):
    """Break (E): anything other than the piece list changed on the way from pieces to hit: the merge applied with the
    merge off (N's fused list holds the tiny sweep piece hooks.py 29-29 at index 26), a query prefix or another query
    path, other legs, fusion or cut (fused ids must equal N's 50/50), jina fed another text (scores within 1e-4 of
    N's saved scores), another collapse or hit rule (ranked ids equal N's; hit5 false, first rank None). With the merge
    on: a requests piece list other than the hand-derived one (479 pieces -> 470, the 9 merges below), the tiny piece
    still in the fused list, a merged piece not read to its end, or coverage changed."""
    import retrieval as R
    R.no_network()
    ix = score_r10._load("index")
    E = ix.C.E
    count = ix._tools()[0]
    root = os.path.join(R.DATA, "requests")
    pieces = ix.finalize_n("requests", root, ix.load_units_n(os.path.join(LAB, "swap-rerun/fixplan/index-n"),
                                                             "requests", root), count)
    record = [q for q in _json(os.path.join(QDIR, "queries-r9-dev.json"))["queries"] if q["id"] == QID][0]
    meta = {"settings": E.settings()}
    import numpy as np
    texts = _json(os.path.join(SOURCE, "freeze", "texts.json"))
    vectors = np.load(os.path.join(SOURCE, "freeze", "vectors.npy"))
    row = {t: i for i, t in enumerate(texts)}

    def n_lookup(batch):  # N's own vectors; an unknown text raises KeyError
        return [[float(x) for x in vectors[row[t]]] for t in batch]
    embed = R.app_embedder()[0]

    def a_lookup(batch):  # N's vectors where the text is N's, else the real pinned app embedder
        return [[float(x) for x in vectors[row[t]]] if t in row else [float(x) for x in embed([t])[0]] for t in batch]

    (tmp_path / "off").mkdir()
    (tmp_path / "on").mkdir()
    off = merge_a.one_question(pieces, n_lookup, record, meta, str(tmp_path / "off"), False)
    fused_n = [e["id"] for e in _json(os.path.join(SOURCE, "freeze", "fused.json"))[QID]]
    scores_n = _json(os.path.join(SOURCE, "freeze", "scores.json"))[QID]
    ranked_n = [e["id"] for e in _json(os.path.join(SOURCE, "freeze", "ranked.json"))[QID]]
    same_fused = sum(a == b for a, b in zip([e["id"] for e in off["fused"]], fused_n))
    score_ok = len(off["scores"]) == 50 and max(abs(a - b) for a, b in zip(off["scores"], scores_n)) <= 1e-4
    assert (len(pieces), same_fused, score_ok, [e["id"] for e in off["ranked"]] == ranked_n, off["hit5"],
            off["first_hit_rank"]) == (479, 50, True, True, False, None)

    on = merge_a.one_question(pieces, a_lookup, record, meta, str(tmp_path / "on"), True)
    merged = sorted((p["file"], p["start_line"], p["end_line"], p["name"], p["kind"], p["merged"])
                    for p in on["pieces"] if "merged" in p)
    assert (len(on["pieces"]), merged) == (470, [
        ("src/requests/exceptions.py", 150, 154, "RequestsWarning", "whole-class", [[150, 150]]),  # sweep 150 -> after (23 < 36)
        ("src/requests/help.py", 126, 132, "main", "unit", [[131, 132]]),  # sweep 131-132 -> before main 126-128 (only)
        ("src/requests/hooks.py", 25, 29, "default_hooks", "unit", [[29, 29]]),  # sweep 29 -> before (46 < 183)
        ("src/requests/models.py", 108, 130, "path_url", "method", [[108, 109]]),  # head 108-109 -> after (132 < 259)
        ("src/requests/status_codes.py", 109, 128, "_init", "unit", [[128, 128]]),  # sweep 128 -> before _init (only)
        ("src/requests/structures.py", 88, 90, "copy", "method", [[88, 88]]),  # between 88 -> after copy (39 < 112)
        ("src/requests/utils.py", 407, 439, "parse_list_header", "unit", [[407, 407], [439, 439]]),  # 407 -> after
        # parse_list_header (304 < 308); then 439 -> before, the merged 407-436 (recount 320 < 360)
        ("src/requests/utils.py", 474, 497, "unquote_header_value", "unit", [[474, 474]])])  # 474 -> after (333 < 360)
    line29 = [p for p in on["pieces"] if p["file"] == "src/requests/hooks.py" and p["start_line"] <= 29 <= p["end_line"]]
    hooks = _source_lines("src/requests/hooks.py")
    assert [(p["start_line"], p["end_line"], p["name"], p["kind"], p["text"]) for p in line29] == [
        (25, 29, "default_hooks", "unit", "\n".join(hooks[24:29]))]
    joined = [e for e in on["fused"] if e["id"] in {R.fixed_chunk_id("requests", p) for p in on["pieces"]
                                                    if "merged" in p}]
    assert ([(e["file"], e["start_line"], e["end_line"]) for e in on["fused"]
             if (e["file"], e["start_line"], e["end_line"]) == ("src/requests/hooks.py", 29, 29)],
            len(joined) >= 1, [e["read_end_line"] == e["end_line"] for e in joined]) == ([], True, [True] * len(joined))
    assert _covered(on["pieces"]) == _covered(pieces)
