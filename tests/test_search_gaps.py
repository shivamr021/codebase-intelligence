"""tests/test_search_gaps.py — lane voyage-search: GAP-36, 37, 38, 55, 60, 68 (GAPS-57-SORT.md)."""
import pytest


@pytest.mark.xfail(strict=True, reason=(
    "GAP-36 not done: making end_line/text required breaks sealed tests "
    "tests/test_branch_commit.py:96-115 and tests/test_chunker.py:82, which call _chunk_id without them"))
def test_chunk_id_without_end_line_and_text_raises_type_error(harness):
    # GAP-36. Break: end_line/text keep defaults (None, "") -> a caller that forgets them gets a silent wrong ID.
    from core.embeddings.embedder import _chunk_id
    with pytest.raises(TypeError):
        _chunk_id("demo", "src/a.py", "alpha", 1, "sha1")


def test_index_stored_at_version_3_is_not_compatible(harness):
    # GAP-37 + linefix. Break: INDEX_VERSION stays 3 after the last-whole-line cut, so a version-3 index is reused;
    # or the check is inverted/too strict, so the current version 4 is rebuilt.
    from core.embeddings.embedder import embed_and_store
    from core.storage.repo_metadata import is_index_compatible
    embed_and_store(harness.chunks, "demo")
    assert tuple(is_index_compatible("demo", {"index_version": v}) for v in (2, 3, 4)) == (False, False, True)


LAZY = ("core.embeddings.embedder", "core.retrieval.retriever", "core.storage.repo_metadata")


def recording_qdrant(monkeypatch):  # the Qdrant boundary: records each client built, never connects
    import qdrant_client
    built = []

    class Recorder:
        def __init__(self, *args, **kwargs):
            built.append(kwargs)
    monkeypatch.setattr(qdrant_client, "QdrantClient", Recorder)
    return built


def test_importing_search_modules_builds_no_qdrant_client(harness, monkeypatch):
    # GAP-38. Break: a module builds QdrantClient at import (embedder.py:31, retriever.py:37, repo_metadata.py:15),
    # so server start depends on Qdrant. Control: get_client() then builds exactly one, so "never builds" fails too.
    import importlib
    built = recording_qdrant(monkeypatch)
    harness.reload(*LAZY)
    at_import = len(built)
    for name in LAZY:
        module = importlib.import_module(name)
        monkeypatch.setattr(module, harness_attr(name), None)
        module.get_client()
        module.get_client()  # read on every call: the second call reuses the first client
    assert (at_import, len(built)) == (0, 3)


def test_every_qdrant_client_is_built_with_the_configured_timeout(harness, monkeypatch):
    # GAP-68. Break: repo_metadata.py and check.py set no timeout and embedder/retriever hard-code 60, so a slow
    # Qdrant Cloud hangs /check, /diagram and ingest metadata calls. 7 is not any default, so a literal fails.
    import importlib
    built = recording_qdrant(monkeypatch)
    names = (*LAZY, "api.routes.check")
    harness.reload(*names, env={"QDRANT_TIMEOUT": "7"})
    for name in names:
        module = importlib.import_module(name)
        monkeypatch.setattr(module, harness_attr(name), None)
        module.get_client()
    assert [kwargs.get("timeout") for kwargs in built] == [7, 7, 7, 7]


@pytest.fixture
def two_commits(harness, monkeypatch, tmp_path):  # full ingest at OLD (app.py, util.py), then a runner for NEW
    import requests
    from fastapi.testclient import TestClient
    from test_reindex import FILES, NAME, NEW, OLD, BODY, FakeGitHub, arch_reply
    monkeypatch.setattr(__import__("core.ingestion.cloner", fromlist=["x"]), "TMP_DIR", str(tmp_path))
    harness.groq.chat.completions.create = arch_reply
    from main import app

    def run(sha, files):
        monkeypatch.setattr(requests, "get", FakeGitHub(sha, files=files).get)
        with TestClient(app) as client:
            return client.post("/api/v1/ingest", json={"github_url": "https://github.com/o/demo"})
    assert run(OLD, FILES).status_code == 200
    changed = {**FILES, "util.py": BODY.format("beta", 3)}
    return lambda: run(NEW, changed), NAME, NEW


def ids_by_file(store, name):
    out = {}
    for point in store.scroll(name, limit=1000, with_payload=True)[0]:
        out.setdefault(point.payload["file_path"], set()).add(point.id)
    return out


def test_failed_upsert_keeps_old_points_and_success_keeps_only_new_ids(harness, monkeypatch, two_commits):
    # GAP-60. Break: ingest.py deletes util.py's old points before the upsert, so a failed upsert leaves util.py with
    # no points; or deletes after the upsert by file_path, wiping the new points too.
    run_new, name, _ = two_commits
    before = ids_by_file(harness.store, name)
    real_upsert = harness.store.upsert

    def refusing(collection_name, *args, **kwargs):  # Qdrant refuses every write to the repo collection
        if collection_name == name:
            raise RuntimeError("qdrant refused upsert")
        return real_upsert(collection_name, *args, **kwargs)
    monkeypatch.setattr(harness.store, "upsert", refusing)
    failed = run_new().status_code
    after_failure = ids_by_file(harness.store, name)
    monkeypatch.setattr(harness.store, "upsert", real_upsert)
    assert run_new().status_code == 200
    after = ids_by_file(harness.store, name)
    assert (failed, after_failure) == (500, before)
    assert (after["app.py"] == before["app.py"], len(after["util.py"]), after["util.py"] & before["util.py"]) == (
        True, 1, set())


def test_unchanged_file_is_found_by_a_commit_filtered_ask_after_incremental_ingest(harness, two_commits):
    # GAP-55. Break: the incremental upsert tags only changed files with the new commit (ingest.py:551-555), so /ask's
    # commit filter (retriever.py:97-106) never finds the unchanged app.py; or the filter is dropped instead.
    from core.retrieval.retriever import retrieve_chunks
    run_new, name, new = two_commits
    assert run_new().status_code == 200
    found = retrieve_chunks(query="alpha beta", repo_name=name, top_k=5, commit_hash=new)
    stale = retrieve_chunks(query="alpha beta", repo_name=name, top_k=5, commit_hash="c" * 40)
    assert (sorted(c["file_path"] for c in found), stale) == (["app.py", "util.py"], [])


def harness_attr(name):
    from tests.conftest import QDRANT_ATTRS
    return QDRANT_ATTRS[name]
