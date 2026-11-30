"""tests/test_file_loading.py — voyage-ingest round 2: file loading (GAP-04, 12, 13, 31, 64); real walker, chunker and cloner on tmp_path.

tests/test_walker_files.py (GAP-03) is sealed, so later gaps live here.
"""
import pytest

from core.ingestion.chunker import chunk_file
from core.ingestion.walker import walk_repo
from test_download_stream import dirs  # noqa: F401  (fixture: empty TMP_DIR + system temp, cloner reloaded)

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


def test_unreadable_file_is_logged_and_walk_keeps_other_files(tmp_path, capsys):
    # Bad, new (GAP-12). Break: walker.py swallows the OSError from open() with a bare continue,
    # so a permission problem silently drops code; or it raises and the whole walk fails.
    (tmp_path / "ok.js").write_text(JS)
    locked = tmp_path / "locked.js"
    locked.write_text(JS)
    locked.chmod(0)
    try:
        files = [f["rel_path"] for f in walk_repo(str(tmp_path))]
    finally:
        locked.chmod(0o644)
    assert files == ["ok.js"]
    log = [line for line in capsys.readouterr().out.splitlines() if "locked.js" in line]
    assert len(log) == 1 and "permission denied" in log[0].lower()


def test_clone_folder_cleanup_failure_is_logged_and_ingest_still_succeeds(harness, monkeypatch, tmp_path, capsys):
    # Bad, new (GAP-12). Break: ingest.py's final cleanup swallows the rmtree error with `pass`, so a
    # leaking TMP_DIR (disk fills on Railway) leaves no trace; or the error escapes and fails a good ingest.
    import requests
    import shutil
    from test_temp_folder import FILES_A, FakeGitHub, call_ingest, zip_of
    harness.reload(env={"TMP_DIR": str(tmp_path)})
    monkeypatch.setattr("core.ingestion.cloner.TMP_DIR", str(tmp_path))
    monkeypatch.setattr(requests, "get", FakeGitHub({None: zip_of("x-a", FILES_A)}).get)
    tried = []
    def busy_rmtree(path, *args, **kwargs):  # the OS refuses the delete (open handle, NFS lock, ...)
        tried.append(path)
        raise OSError(16, "Device or resource busy", path)
    monkeypatch.setattr(shutil, "rmtree", busy_rmtree)
    r = call_ingest("fastapi")
    assert getattr(r, "files_indexed", r) == 2
    assert len(tried) == 1
    log = [line for line in capsys.readouterr().out.splitlines() if tried[0] in line and "busy" in line]
    assert len(log) == 1


# GAP-64: two 6-byte files -> summed ZipInfo.file_size 12, 2 entries (writestr adds no folder entries).
SMALL_ZIP_FILES = {"a.py": "x = 1\n", "b.py": "y = 2\n"}


def clone_with_caps(monkeypatch, dirs, max_bytes, max_entries):
    from test_download_stream import Streamed, clone, files_in, serve, zip_of
    serve(monkeypatch, Streamed(200, [zip_of("repo-abc", SMALL_ZIP_FILES)]))
    monkeypatch.setattr("core.ingestion.cloner.MAX_ZIP_BYTES", max_bytes)
    monkeypatch.setattr("core.ingestion.cloner.MAX_ZIP_ENTRIES", max_entries)
    result = clone()
    return result["status"], files_in(dirs[0]), files_in(dirs[1])


def test_zip_over_size_cap_is_refused_before_extracting(monkeypatch, dirs):
    # Bad, new (GAP-64). Break: cloner.py calls extractall with no size check, so a zip bomb fills
    # TMP_DIR; or the check runs after extractall and the files are already on disk.
    assert clone_with_caps(monkeypatch, dirs, max_bytes=11, max_entries=50) == ("error", [], [])


def test_zip_over_size_cap_never_calls_extractall(monkeypatch, dirs):
    # Bad, new (GAP-64 order). Break: the cap check moves after extractall; the error path's cleanup
    # then deletes the files, so an empty-folder check passes while a zip bomb already hit the disk.
    import zipfile
    calls = []
    monkeypatch.setattr(zipfile.ZipFile, "extractall", lambda self, *a, **k: calls.append(a))
    status, _, _ = clone_with_caps(monkeypatch, dirs, max_bytes=11, max_entries=50)
    assert (status, calls) == ("error", [])


@pytest.mark.parametrize("max_bytes, max_entries, want", [
    (12, 2, ("cloned", ["repo-abc/a.py", "repo-abc/b.py"], [])),  # exactly at both caps: allowed
    (50, 1, ("error", [], [])),                                    # one entry over the entry cap: refused
])
def test_zip_at_caps_extracts_and_one_entry_over_entry_cap_is_refused(monkeypatch, dirs, max_bytes, max_entries, want):
    # Edge, new (GAP-64). Break: the cap compares with >= (a repo exactly at the limit is refused),
    # or only the byte cap is checked, so 50,001 tiny files still extract.
    status, tmp_files, sys_files = clone_with_caps(monkeypatch, dirs, max_bytes, max_entries)
    assert (status, [f.split("/", 1)[1] for f in tmp_files], sys_files) == want
