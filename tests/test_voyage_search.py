"""tests/test_voyage_search.py — lane voyage-search: the R1c port (line windows + `file :: name` headers, Voyage vectors,
BM25, RRF, rerank-3, collapse, top_k) and the Voyage token ledger. Voyage, Groq and GitHub are faked at their HTTP edge;
Qdrant is the harness in-memory store."""
import ast
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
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
    # vector leg and misses its top 50. The question names only the parts "receipt" and "ttl" of RECEIPT_TTL_SECONDS.
    # Break: no BM25 leg, a BM25 leg without the split identifier parts, or RRF that drops the keyword leg, so
    # receipt_window never reaches the rerank.
    harness.voyage.vectors["shop.py :: receipt_window\n" + TARGET.rstrip("\n")] = [0.0] * 1023 + [-1.0]
    assert ingest({"shop.py": FILLERS + TARGET}).status_code == 200
    response = ask("Where is the receipt TTL set?")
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


RESTARTED = """
import sys
from qdrant_client import QdrantClient
from core.retrieval import keyword
client = QdrantClient(path=sys.argv[1])
print([payload["name"] for _, payload in keyword.search(client, "o--demo", None, "cart_total", 50)])
"""


def test_bm25_index_survives_a_restart_after_an_unchanged_reingest(harness, ingest, tmp_path):
    # Edge (BM25 storage). A Qdrant kept on disk stands in for Qdrant Cloud (the one exception to ":memory:": a new
    # process must open the same store). Break: the BM25 index lives only in the ingesting process, or the
    # unchanged re-ingest drops it.
    import subprocess, sys  # noqa: E401
    from qdrant_client import QdrantClient
    from conftest import QDRANT_ATTRS
    disk = QdrantClient(path=str(tmp_path / "qdrant"))
    for name in QDRANT_ATTRS:
        harness.patch(name, disk)
    assert [ingest(SHOP).status_code, ingest(SHOP).status_code] == [200, 200]
    disk.close()
    run = subprocess.run([sys.executable, "-c", RESTARTED, str(tmp_path / "qdrant")], capture_output=True, text=True,
                         cwd=str(__import__("pathlib").Path(__file__).parents[1]), timeout=60)
    assert (run.returncode, run.stdout.strip()) == (0, "['cart_total']"), run.stderr[-2000:]


LAB = Path("/home/anshu0312/personal/ai-feature-lab/p4-chunking")  # the source of truth, read only (ADR 0001)
PARITY = {"cart.py": "\n".join(CART) + "\n\n\ndef cart_discount(cart, rate):\n    # the discount on the cart total\n"
                     "    return cart.total() * rate\n",
          "steps.py": "def count_steps(n):\n" + "    n += 1\n" * 180 + "    return n\n\n\n"
                      "def tally_total(rows):\n    # the total of every tally row\n    return sum(rows)\n"}
# The app chunker's units of PARITY (the lab cuts the app's units too): (file, name, start, end)
UNITS = [("cart.py", "Cart", 1, 8), ("cart.py", "total", 2, 4), ("cart.py", "clear", 6, 8),
         ("cart.py", "cart_discount", 11, 13), ("steps.py", "count_steps", 1, 182), ("steps.py", "tally_total", 185, 187)]


@pytest.fixture
def lab(monkeypatch):  # the lab's pure modules, loaded by path; sys.path, bytecode flag and sys.modules restored after
    if not LAB.is_dir():
        pytest.skip(f"lab not found at {LAB}: the parity test needs the lab's own code")
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", sys.dont_write_bytecode)
    before = set(sys.modules)

    def load(rel):
        spec = importlib.util.spec_from_file_location("lab_" + Path(rel).stem, LAB / rel)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    # line-windows/main.py imports tree-sitter 0.22 at module level (scorer.py:50), which this app pins at 0.21;
    # so only its make_splitter function is compiled from the file, unchanged.
    source = (LAB / "line-windows/main.py").read_text()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "make_splitter")
    space = {}
    exec(compile(ast.Module([node], []), str(LAB / "line-windows/main.py"), "exec"), space)
    yield SimpleNamespace(bm25=load("shared/bm25.py"), R=load("shared/retrieval.py"), H=load("swap-rerun/r8/header_h.py"),
                          collapse=load("swap-rerun/fixplan/collapse.py"), rerank=load("swap-rerun/r1/rerank_r1.py"),
                          make_splitter=space["make_splitter"])
    for name in set(sys.modules) - before:
        del sys.modules[name]


def lab_ranked(lab, harness, question, k=5):  # the lab's R1c answer on PARITY, fed the same fake vectors and scores
    from core.ingestion.windows import count_tokens  # the app's bge counter over the harness tokenizer.json
    lines_of = {f: text.split("\n") for f, text in PARITY.items()}
    pieces = []
    for file, name, start, end in UNITS:  # fixplan/index.py finalize_n: whole unit, or windows sized with the header
        base = {"repo": "demo", "file": file, "name": name, "language": "python", "unit_start": start, "kind": None,
                "part": None, "unit": len(pieces)}
        whole = "\n".join(lines_of[file][start - 1:end])
        if count_tokens(whole) <= lab.R.LIMIT:
            pieces.append(dict(base, start_line=start, end_line=end, text=whole))
            continue
        head = lab.R.name_header(file, name) + "\n"
        windows = lab.make_splitter(lambda t: count_tokens(head + t), 0)(PARITY[file], start, end, lab.R.LIMIT)
        pieces += [dict(base, start_line=s, end_line=e, text=head + t if i else t) for i, (s, e, t) in enumerate(windows)]
    pieces, _ = lab.H.header(pieces, lines_of.get, count_tokens, lab.make_splitter)  # every piece headed
    pieces.sort(key=lambda p: (p["file"], p["start_line"], p["end_line"], p["name"]))  # the app's corpus order
    for n, p in enumerate(pieces):
        p["id"], p["read_end_line"] = n, p["end_line"]
    q = np.array(harness.voyage.vector(question))
    cos = [float(np.dot(q, v) / (np.linalg.norm(q) * np.linalg.norm(v)))
           for v in (np.array(harness.voyage.vector(p["text"])) for p in pieces)]
    vector_leg = [pieces[i]["id"] for i in np.argsort(-np.array(cos), kind="stable")[:lab.R.RRF_PER_LEG]]
    keyword_leg = [p["id"] for p in lab.bm25.BM25Index(pieces).search(question, lab.R.RRF_PER_LEG)]
    fused = lab.R.rrf([vector_leg, keyword_leg])[:lab.rerank.TOP_K]
    scores = [harness.voyage.score(question, pieces[i]["text"]) for i in fused]
    ranked = [pieces[fused[j]] for j in lab.rerank.rank_positions(scores)]
    return [(p["file"], p["start_line"], p["end_line"]) for p in lab.collapse.collapse_top(ranked, k)]


@pytest.mark.parametrize("question", ["How does the cart total work?", "Where are the steps counted?"])
def test_app_returns_the_same_ranked_pieces_as_the_lab(harness, ingest, lab, question):
    # Middle (lab vs app). Only the lab's pure functions run (make_splitter, name_header, header, BM25Index, rrf,
    # rank_positions, collapse_top); no lab HTTP, ledger or cache. Break: any app stage that differs from the lab:
    # window cut or header, BM25 tokens, RRF k or depth, rerank order or collapse.
    from core.retrieval.retriever import retrieve_chunks
    assert ingest(PARITY).status_code == 200
    app = [(c["file_path"], c["start_line"], c["end_line"]) for c in retrieve_chunks(query=question, repo_name=NAME)]
    assert app == lab_ranked(lab, harness, question)


def test_app_fusion_orders_two_disagreeing_legs_as_the_lab_rrf(lab):
    # Middle (RRF alone; the parity corpus above is small enough that every piece reaches the rerank, so it cannot
    # see k or the per-leg cut). 60 ids per leg, the keyword leg reversed. Break: RRF k other than 60, a per-leg cut
    # other than 50, or ties not kept in first-appearance order.
    from core.retrieval.retriever import rrf
    vector_leg = [f"v{i}" for i in range(40)] + [f"s{i}" for i in range(20)]
    keyword_leg = [f"s{i}" for i in reversed(range(20))] + [f"k{i}" for i in range(40)]
    assert rrf([vector_leg, keyword_leg]) == lab.R.rrf([vector_leg, keyword_leg])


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
