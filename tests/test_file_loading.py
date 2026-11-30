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
