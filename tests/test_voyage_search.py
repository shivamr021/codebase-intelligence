"""tests/test_voyage_search.py — lane voyage-search: the R1c port (line windows + `file :: name` headers, Voyage vectors,
BM25, RRF, rerank-3, collapse, top_k) and the Voyage token ledger. Voyage, Groq and GitHub are faked at their HTTP edge;
Qdrant is the harness in-memory store."""
import pytest
import requests
from fastapi.testclient import TestClient

NAME = "o--demo"  # AD8 collection name for https://github.com/o/demo
SHA = "7fd1a60b01f91b314f59955a4e4d4e80d8edf11d"


@pytest.fixture
def ingest(harness, monkeypatch, tmp_path):  # POST /api/v1/ingest of a fake GitHub repo holding `files`
    from test_reindex import FakeGitHub, arch_reply
    monkeypatch.setattr(__import__("core.ingestion.cloner", fromlist=["x"]), "TMP_DIR", str(tmp_path))
    harness.groq.chat.completions.create = arch_reply
    from main import app

    def run(files, sha=SHA):
        monkeypatch.setattr(requests, "get", FakeGitHub(sha, files=files).get)
        with TestClient(app) as client:
            return client.post("/api/v1/ingest", json={"github_url": "https://github.com/o/demo"})
    return run


def stored(harness, name=NAME):  # (file, start, end, text) of every stored point, sorted
    points = harness.store.scroll(name, limit=1000, with_payload=True)[0]
    return sorted((p.payload["file_path"], p.payload["start_line"], p.payload["end_line"], p.payload["text"])
                  for p in points)


def test_file_shorter_than_one_window_is_stored_as_one_headed_piece(harness, ingest):
    # Edge (windows + headers). Break: no `file :: name` header on the piece, a cut inside a short unit, or the app's
    # node text instead of the unit's whole lines.
    app = "def total(items):\n    count = sum(len(str(item)) for item in items)\n    return count\n"
    assert ingest({"app.py": app}).status_code == 200
    assert stored(harness) == [("app.py", 1, 3, "app.py :: total\ndef total(items):\n"
                                                 "    count = sum(len(str(item)) for item in items)\n    return count")]
