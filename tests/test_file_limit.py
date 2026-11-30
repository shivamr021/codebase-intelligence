"""tests/test_file_limit.py — default MAX_FILES is 2000 (viva scorefull: 500 cut excalidraw 561 files, chartjs 740)."""
import pytest


@pytest.mark.parametrize("count, kept", [(600, 600), (2001, 2000)])
def test_default_file_limit_is_2000(harness, monkeypatch, tmp_path, count, kept):
    # Middle, new. Break: config.py:78 default 500 cuts excalidraw (561 files) and chartjs (740), losing 6 dev gold files.
    monkeypatch.delenv("MAX_FILES", raising=False)
    harness.reload("core.ingestion.walker")
    from core.ingestion import walker
    for i in range(count):
        (tmp_path / f"m{i}.py").write_text("x = 1\n")
    assert len(walker.walk_repo(str(tmp_path))) == kept
