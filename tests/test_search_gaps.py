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
