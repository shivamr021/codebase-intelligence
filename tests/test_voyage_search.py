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


SHOP = {"shop.py": ("def apply_discount(price, rate):\n    return price * (1 - rate)\n\n\n"
                    "def send_receipt(email):\n    return mailer.send(email)\n\n\n"
                    "def cart_total(items):\n    return sum(item.price for item in items)\n")}


def ask(question, commit_hash=None):
    from main import app
    with TestClient(app) as client:
        return client.post("/api/v1/ask", json={"repo_name": NAME, "question": question,
                                                **({"commit_hash": commit_hash} if commit_hash else {})})


def test_ask_whose_answer_is_a_named_function_gets_that_function_first(harness, ingest):
    # Middle (Voyage vector leg). Break: pieces or the question not embedded by Voyage (document/query input types),
    # or the vector leg searching another vector name, so cart_total is not the first source.
    assert ingest(SHOP).status_code == 200
    response = ask("Where is the cart total computed?")
    kinds = [body["input_type"] for path, body in harness.voyage.requests if path == "embeddings"]
    assert (response.status_code, response.json()["sources"][0]["name"], kinds) == (200, "cart_total",
                                                                                     ["document", "query"])


def test_missing_voyage_key_fails_the_first_search_clearly_not_the_import(harness, ingest):
    # Bad. Break: the key is checked at import (the reload raises), or a request goes out with an empty bearer key
    # and the caller sees a bare 401 or 500 instead of the variable's name.
    assert ingest(SHOP).status_code == 200
    sent = len(harness.voyage.requests)
    harness.reload("core.embeddings.voyage", "core.retrieval.retriever", env={"VOYAGE_API_KEY": ""})
    response = ask("Where is the cart total computed?")
    assert (response.status_code, response.json()["detail"], len(harness.voyage.requests) - sent) == (
        503, "Voyage unavailable: VOYAGE_API_KEY is not set", 0)


def test_voyage_429_and_5xx_are_retried_six_times_then_the_search_fails(harness, ingest):
    # Bad (lab request_all: retry 429 not-quota and 5xx with waits 2^k s, k=1..6, then stop). Break: no retry (1 send),
    # endless retry, other waits, or the last failure reported as success or as a 500.
    assert ingest(SHOP).status_code == 200
    sent = len(harness.voyage.requests)
    harness.voyage.queue = [(429, '{"detail": "rate limit"}')] + [(503, "")] * 6
    response = ask("Where is the cart total computed?")
    assert (response.status_code, response.json()["detail"], len(harness.voyage.requests) - sent, harness.waits) == (
        503, "Voyage unavailable: Voyage 503 after 6 retries", 7, [2, 4, 8, 16, 32, 64])


FILLERS = "".join(f"def filler_{i:02d}(value):\n    # keeps the filler step number {i}\n    return value + {i}\n\n\n"
                  for i in range(55))  # 55 pieces: more than the 50 the vector leg returns
TARGET = "def receipt_window(order):\n    return RECEIPT_TTL_SECONDS\n"


def test_question_only_bm25_matches_still_reaches_the_answer(harness, ingest):
    # Edge (BM25 leg + RRF). The target's vector points away from every question, so it ranks last of 56 in the
    # vector leg and misses its top 50. Break: no BM25 leg, a BM25 leg without the split identifier parts, or RRF
    # that drops the keyword leg, so receipt_window never reaches the rerank.
    harness.voyage.vectors["shop.py :: receipt_window\n" + TARGET.rstrip("\n")] = [0.0] * 1023 + [-1.0]
    assert ingest({"shop.py": FILLERS + TARGET}).status_code == 200
    response = ask("What is RECEIPT_TTL_SECONDS?")
    assert (response.status_code, response.json()["sources"][0]["name"]) == (200, "receipt_window")


CART = ["class Cart:", "    def total(self, items):", "        # adds every cart item price",
        "        return sum(i.price for i in items)", "", "    def clear(self):", "        # empties the cart items list",
        "        self.items = []"]  # chunker units: Cart 1-8, total 2-4, clear 6-8


def test_piece_overlapping_a_higher_ranked_piece_is_dropped_from_the_sources(harness, ingest):
    # Middle (rerank order + collapse). rerank-3 ranks total 0.9 > Cart 0.8 > clear 0.7; Cart (1-8) holds total's
    # lines, clear (6-8) does not. Break: no collapse (Cart sent twice over), collapse that compares the wrong
    # line ends, or the fused order kept instead of the rerank order.
    harness.voyage.scores.update({"cart.py :: total\n" + "\n".join(CART[1:4]): 0.9,
                                  "cart.py :: Cart\n" + "\n".join(CART): 0.8,
                                  "cart.py :: clear\n" + "\n".join(CART[5:8]): 0.7})
    assert ingest({"cart.py": "\n".join(CART) + "\n"}).status_code == 200
    sources = ask("How does the cart total work?").json()["sources"]
    assert [(s["name"], s["lines"], s["score"]) for s in sources] == [("total", "2-4", 0.9), ("clear", "6-8", 0.7)]


QUESTION = "Where is the cart total computed?"  # word tokenizer: 6 words + [CLS] + [SEP] = 8 tokens


def ledger(harness):  # Voyage tokens recorded in the ledger point of repo_metadata
    points = harness.store.scroll("repo_metadata", limit=100)[0]
    return next(p.payload["voyage_tokens"] for p in points if p.payload["repo_name"] == ":voyage-token-ledger")


@pytest.fixture
def capped(harness):  # VOYAGE_TOKEN_CAP=100, and a ledger seeded by one billed call: seed(n) leaves the ledger at n
    harness.reload("core.embeddings.voyage", env={"VOYAGE_TOKEN_CAP": "100"})
    from core.embeddings import voyage

    def seed(tokens):
        harness.voyage.tokens = tokens
        voyage.embed_query("seed")  # estimate 3 (1 word + 2 specials); billed `tokens`
        harness.voyage.tokens = 5
    return voyage, seed


def test_call_that_lands_exactly_on_the_cap_is_sent_and_billed(harness, capped):
    # Edge (ledger == cap after the estimate). Break: the gate uses >= (refuses at the cap), or the reply's
    # usage.total_tokens is not added, or the ledger is kept outside Qdrant.
    voyage, seed = capped
    seed(92)
    voyage.embed_query(QUESTION)  # 92 + 8 == 100
    assert (len(harness.voyage.requests), ledger(harness)) == (2, 97)


def test_call_that_would_pass_the_cap_is_refused_before_it_is_sent(harness, capped):
    # Bad. Break: the gate runs after the send (2 requests), ignores the estimate, or bills the refused call.
    voyage, seed = capped
    seed(93)
    with pytest.raises(voyage.VoyageError, match=r"^Voyage token cap: ledger 93 \+ in-flight 0 \+ estimate 8 > cap 100$"):
        voyage.embed_query(QUESTION)  # 93 + 8 == 101
    assert (len(harness.voyage.requests), ledger(harness)) == (1, 93)


def test_file_shorter_than_one_window_is_stored_as_one_headed_piece(harness, ingest):
    # Edge (windows + headers). Break: no `file :: name` header on the piece, a cut inside a short unit, or the app's
    # node text instead of the unit's whole lines.
    app = "def total(items):\n    count = sum(len(str(item)) for item in items)\n    return count\n"
    assert ingest({"app.py": app}).status_code == 200
    assert stored(harness) == [("app.py", 1, 3, "app.py :: total\ndef total(items):\n"
                                                 "    count = sum(len(str(item)) for item in items)\n    return count")]
