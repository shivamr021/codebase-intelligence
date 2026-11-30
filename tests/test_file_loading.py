"""tests/test_file_loading.py — voyage-ingest round 2: file loading (GAP-04, 12, 13, 31, 64); real walker, chunker and cloner on tmp_path.

tests/test_walker_files.py (GAP-03) is sealed, so later gaps live here.
"""
from core.ingestion.chunker import chunk_file
from core.ingestion.walker import walk_repo

TSX_BODY = (  # same shape as tests/test_chunker.py TSX, which plain TS grammar cuts or loses
    "export function Badge({ items }: { items: string[] }) {\n"
    "  return (\n    <div className=\"list\">\n"
    "      {items.map((i) => <Item key={i} />)}\n    </div>\n  );\n}\n"
)


def test_upper_case_extensions_walk_and_tsx_uses_tsx_grammar(tmp_path):
    # Edge, new (GAP-04). Break: walker.py compares ext case-sensitively, so X.PY / Y.TSX are dropped;
    # or chunker._get_parser checks ".tsx" case-sensitively, so Y.TSX parses with the plain TS grammar,
    # whose JSX ERROR nodes hide the function -> no "function" chunk named "Badge" on lines 1-4.
    (tmp_path / "X.PY").write_text("def total(items):\n    count = len(items)\n    return count * 2\n")
    (tmp_path / "Y.TSX").write_text(TSX_BODY)
    files = walk_repo(str(tmp_path))
    assert {f["rel_path"]: f["language"] for f in files} == {"X.PY": "python", "Y.TSX": "typescript"}
    tsx = next(f for f in files if f["rel_path"] == "Y.TSX")
    funcs = [(c["name"], c["start_line"], c["end_line"]) for c in chunk_file(tsx) if c["chunk_type"] == "function"]
    assert funcs == [("Badge", 1, 7)]


PY_CLASS = (
    "class Cart:\n"
    "    def total(self, items):\n"
    "        count = len(items)\n"
    "        return count * 2\n"
)


def test_ast_chunks_carry_their_tree_sitter_node_type(tmp_path):
    # Edge, new (GAP-31). Break: chunker._chunk_by_ast leaves "node_type" out of the chunk dict,
    # or stores the coarse chunk_type ("function"/"class") instead of the grammar's node.type.
    (tmp_path / "cart.py").write_text(PY_CLASS)
    chunks = chunk_file({"path": str(tmp_path / "cart.py"), "rel_path": "cart.py", "language": "python", "size": 1})
    assert sorted((c["name"], c.get("node_type")) for c in chunks if c["chunk_type"] in ("function", "class")) == [
        ("Cart", "class_definition"), ("total", "function_definition"),
    ]


JS = "export function total(items) {\n  return items.length;\n}\n"


def test_binary_js_file_is_skipped_and_logged(tmp_path, capsys):
    # Bad, new (GAP-13). Break: walker.py never checks the first 8 KB for NUL, so a binary blob
    # named .js reaches the chunker and becomes garbage chunks; or it is skipped silently.
    (tmp_path / "app.js").write_text(JS)
    (tmp_path / "blob.js").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + b"\x01" * 200)
    assert [f["rel_path"] for f in walk_repo(str(tmp_path))] == ["app.js"]
    log = [line for line in capsys.readouterr().out.splitlines() if "blob.js" in line]
    assert len(log) == 1 and "binary" in log[0].lower()


def test_nul_only_past_first_8_kb_is_kept_and_nul_at_last_byte_of_window_is_skipped(tmp_path):
    # Edge, new (GAP-13). Break: the sniff window is the whole file, or off by one (8191 / 8193 bytes),
    # so a text file with a stray NUL deep inside is dropped, or a NUL at byte 8191 slips through.
    head = b"x = 1\n" * 1365 + b"#"            # 6 * 1365 + 1 = 8191 bytes, no NUL
    (tmp_path / "late.py").write_bytes(head + b"\n" + b"\x00")    # NUL at offset 8192: outside window
    (tmp_path / "edge.py").write_bytes(head + b"\x00")            # NUL at offset 8191: last byte of window
    assert [f["rel_path"] for f in walk_repo(str(tmp_path))] == ["late.py"]
