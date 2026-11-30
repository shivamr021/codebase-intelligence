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


def test_index_stored_at_version_2_is_not_compatible(harness):
    # GAP-37. Break: INDEX_VERSION stays 2 after the 85d985a id-key change and the R1c port, so an old index is reused.
    from core.embeddings.embedder import embed_and_store
    from core.storage.repo_metadata import is_index_compatible
    embed_and_store(harness.chunks, "demo")
    assert (is_index_compatible("demo", {"index_version": 2}), is_index_compatible("demo", {"index_version": 3})) == (
        False, True)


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


def harness_attr(name):
    from tests.conftest import QDRANT_ATTRS
    return QDRANT_ATTRS[name]
