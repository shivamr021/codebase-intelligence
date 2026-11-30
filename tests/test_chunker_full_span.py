"""tests/test_chunker_full_span.py — linefix-span tests, seam A: chunk_file on a temp file -> headed_windows.
Law (BRIEF-LINEFIX-SPAN.md, verifier B1): every line of a function/class node lands in some stored piece, even when
chunk_file cut the chunk text at 3000 chars. The chunk itself keeps fix 1: cut text + end_line = last kept line.
Oracle: the real temp-file lines; a piece's text is `src/<file> :: <name>` + "\n" + file lines start..end."""
from core.embeddings.embedder import _build_ids_and_payloads
from core.ingestion.chunker import chunk_file
from core.ingestion.windows import headed_windows


def write(tmp_path, name, text):  # one temp source file as the ingest file list describes it
    path = tmp_path / name
    path.write_text(text)
    return {"path": str(path), "rel_path": f"src/{name}", "language": "python", "size": 1}


def pieces(*files):  # the real ingest path: chunker units -> headed windows (api/routes/ingest.py:642)
    return list(headed_windows((c for f in files for c in chunk_file(f)), list(files)))


def lines_of(ps):  # every file line some piece stores
    return {n for p in ps for n in range(p["start_line"], p["end_line"] + 1)}


# def at line 1 (15 chars), step k at line 1+k (59 chars), return at line 81; chunk_file keeps 1..50 (2955 <= 3000)
BIG = "def big(a_000):\n" + "".join(f"    a_{k:03d} = a_{k - 1:03d} + {k:03d}  # {'x' * 32}\n" for k in range(1, 80)) + "    return a_079\n"


def test_cut_function_every_line_stored(tmp_path):
    # Break: windows built from the cut end_line 50 (windows.py:69), so file lines 51-81 are never stored (B1).
    big = [p for p in pieces(write(tmp_path, "big.py", BIG)) if p["name"] == "big"]
    assert lines_of(big) == set(range(1, 82))
    assert big[-1]["end_line"] == 81
    assert big[-1]["text"].split("\n")[-1] == "    return a_079"


def test_cut_function_tail_line_in_piece_text(tmp_path):
    # Break: a piece claims line 81 in its range but its text stops early (text rebuilt from a shorter span).
    big = [p for p in pieces(write(tmp_path, "big.py", BIG)) if p["name"] == "big"]
    holders = [p for p in big if p["start_line"] <= 81 <= p["end_line"]]
    assert len(holders) == 1
    body = holders[0]["text"].split("\n")
    assert body[0] == "src/big.py :: big"
    assert body[81 - holders[0]["start_line"] + 1] == "    return a_079"
    assert "    a_060 = a_059 + 060  # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" in "\n".join(p["text"] for p in big)


def test_first_line_over_3000_rest_stored(tmp_path):
    # Break: chunk end_line = start (3) when the def line alone is over 3000, so body lines 4-6 are never stored.
    def_line = "def wide(" + ", ".join(f"arg_{i:03d}" for i in range(400)) + "):"  # 9 + 9*400 = 3609 chars
    src = f"import os\n\n{def_line}\n    first = arg_000 + arg_001\n    second = first * arg_002\n    return second\n"
    [c] = [c for c in chunk_file(write(tmp_path, "wide.py", src)) if c["name"] == "wide"]
    assert (c["start_line"], c["end_line"]) == (3, 3)  # fix 1 kept: the chunk names only the kept def line
    wide = [p for p in pieces(write(tmp_path, "wide.py", src)) if p["name"] == "wide"]
    assert lines_of(wide) == {3, 4, 5, 6}
    stored = "\n".join(p["text"] for p in wide)
    assert "    second = first * arg_002\n    return second" in stored


def method(i):  # def 17 chars + 20 steps of 55 chars + return 19 chars: 17 + 20*56 + 20 = 1157 chars, 22 lines
    return f"    def m{i}(self):\n" + "".join(f"        v_{k:02d} = {k:02d} + {i}  # {'y' * 30}\n" for k in range(20)) + "        return v_19\n"

# class line 1 (10 chars); method i at lines 2+22i..23+22i; class 1..67 = 10 + 3*1158 = 3484 chars > 3000.
# Cut: through line 46 = 2344 chars, + 11 steps of 56 = 2960 <= 3000 < 3016, so the class chunk keeps 1..57.
BOX = "class Box:\n" + "".join(method(i) for i in range(3))


def test_cut_class_every_line_stored(tmp_path):
    # Break: class windows built from its cut end_line 57, so lines 58-67 live only in m2's pieces, not the class's.
    chunks = chunk_file(write(tmp_path, "box.py", BOX))
    assert {c["name"]: (c["start_line"], c["end_line"]) for c in chunks} == {
        "Box": (1, 57), "m0": (2, 23), "m1": (24, 45), "m2": (46, 67)}
    got = pieces(write(tmp_path, "box.py", BOX))
    assert lines_of([p for p in got if p["name"] == "Box"]) == set(range(1, 68))
    for name, span in (("m0", range(2, 24)), ("m1", range(24, 46)), ("m2", range(46, 68))):
        assert lines_of([p for p in got if p["name"] == name]) == set(span), name
    [last] = [p for p in got if p["name"] == "Box" and p["end_line"] == 67]
    assert last["text"].split("\n")[-2:] == ["        v_19 = 19 + 2  # " + "y" * 30, "        return v_19"]


def test_short_function_pieces_unchanged(tmp_path):
    # GUARD (green today): bites if the fix widens an uncut unit (e.g. to the file end) or changes piece text or lines.
    src = ("import os\n\n\ndef small(seed):\n    alpha = seed + 1\n    return alpha * 2\n\n\n"
           "LIMIT_NAME = 'a module constant long enough for the floor'\n")
    got = [(p["name"], p["start_line"], p["end_line"], p["text"]) for p in pieces(write(tmp_path, "s.py", src))]
    assert got == [
        ("small", 4, 6, "src/s.py :: small\ndef small(seed):\n    alpha = seed + 1\n    return alpha * 2"),
        ("module_9_9", 9, 9, "src/s.py :: module_9_9\nLIMIT_NAME = 'a module constant long enough for the floor'")]


STORED_KEYS = {"text", "file_path", "chunk_type", "name", "start_line", "end_line", "language", "repo_name", "commit_hash"}

def test_full_span_field_not_in_payload_or_id(tmp_path):
    # GUARD: bites if the full node end leaks into the stored payload or the chunk id (_build_ids_and_payloads,
    # core/embeddings/embedder.py:108, used by embed_and_store and upsert_chunks).
    got = pieces(write(tmp_path, "big.py", BIG))
    ids, _, payloads = _build_ids_and_payloads(got, "demo", "c0ffee")
    assert all(set(p) == STORED_KEYS for p in payloads)
    documented = [{k: p[k] for k in ("text", "file_path", "chunk_type", "name", "start_line", "end_line", "language")}
                  for p in got]  # only the fields a piece is documented to carry
    assert ids == _build_ids_and_payloads(documented, "demo", "c0ffee")[0]


def test_cut_chunk_end_line_still_last_kept(tmp_path):
    # GUARD: bites if the fix reverts fix 1 by setting the chunk's end_line back to the node end (81) or its full text.
    lines = BIG.split("\n")
    assert len("\n".join(lines[:50])) == 2955  # 15 + 49*60, so line 51 (+60) would pass 3000
    [c] = [c for c in chunk_file(write(tmp_path, "big.py", BIG)) if c["name"] == "big"]
    assert (c["start_line"], c["end_line"]) == (1, 50)
    assert c["text"] == "\n".join(lines[:50]) + "\n... [truncated]"
    assert c["text"].split("\n")[-2] == "    a_049 = a_048 + 049  # xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
