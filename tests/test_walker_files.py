"""tests/test_walker_files.py — voyage-ingest: file loading (GAP-03, 04, 12, 13, 31); real walker and chunker on tmp_path."""
from core.ingestion.walker import walk_repo

BODY = "export function total(items) {\n  return items.length;\n}\n"


def langs(root):
    return {f["rel_path"]: f["language"] for f in walk_repo(str(root))}


def test_newer_code_extensions_walk_with_their_language(tmp_path):
    # Middle, new (GAP-03). Break: SUPPORTED_EXTENSIONS (walker.py:37-43) lacks .mjs/.cjs/.mts/.cts/.pyi,
    # so an ESM or stub-file repo walks to fewer files (or none -> 400), or a suffix maps to the wrong grammar.
    for name in ("a.js", "b.ts", "c.mjs", "d.cjs", "e.mts", "f.cts"):
        (tmp_path / name).write_text(BODY)
    (tmp_path / "g.pyi").write_text("def total(items: list) -> int: ...\n")
    assert langs(tmp_path) == {
        "a.js": "javascript", "b.ts": "typescript", "c.mjs": "javascript", "d.cjs": "javascript",
        "e.mts": "typescript", "f.cts": "typescript", "g.pyi": "python",
    }
