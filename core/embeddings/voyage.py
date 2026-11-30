"""
core/embeddings/voyage.py — the Voyage HTTP client: document and query vectors, and rerank-3 scores.

Copied from the lab (ADR 0001): request bodies and the batch rule of swap-rerun/v1/voyage_v1.py
(`_body`, `batch_bodies`, `_check_reply`) and the rerank body and reply check of
swap-rerun/r1/rerank_r1.py (`rerank_body`, `check_reply`). Settings are read from config at
call time. The API key is only ever put in the request header; it is never printed.
"""

import json
import math
import threading
import time
import urllib.error
import urllib.request

import config
from core.ingestion.windows import count_tokens
from core.storage import repo_metadata

DIMS, DTYPE, TRUNCATION = 1024, "float", True  # lab voyage_v1.py:57, VOYAGE_PIN truncation
MAX_TEXTS, MAX_BATCH_TOKENS = 128, 60000  # lab voyage_v1.py:60: texts and bge tokens per embed request
TIMEOUT, RETRIES = 120, 6  # seconds per request and retries after the first send, lab voyage_v1.py:62
RETRY_ERRORS = (TimeoutError, urllib.error.URLError, ConnectionError)  # lab voyage_v1.py:276 (bad JSON: below)

_urlopen = urllib.request.urlopen  # the HTTP boundary (tests replace it)
_sleep = time.sleep  # the wait between retries (tests replace it)
_ledger_lock = threading.Lock()  # one gate-and-reserve or settle at a time in this process
_in_flight = 0  # estimates of requests sent and not yet settled


class VoyageError(RuntimeError):
    """A Voyage call failed; the message never holds the key."""


class TokenLimitError(VoyageError):
    """Voyage answered 400 about tokens: the request held too many for one batch."""


def vector_name() -> str:
    """The Qdrant vector name of the stored pieces: the embedding model's name."""
    return config.VOYAGE_EMBED_MODEL


def _body(texts: list[str], input_type: str) -> dict:
    return {"input": list(texts), "model": config.VOYAGE_EMBED_MODEL, "input_type": input_type,
            "output_dimension": DIMS, "output_dtype": DTYPE, "truncation": TRUNCATION}


def batch_bodies(texts: list[str], input_type: str) -> list[dict]:
    """Lab rule 2: bodies in text order, at most 128 texts and 60,000 bge tokens each (inclusive);
    a text over 60,000 tokens goes alone. Every text is sent exactly once."""
    out, cur, used = [], [], 0
    for text in texts:
        n = count_tokens(text)
        if n > MAX_BATCH_TOKENS:
            if cur:
                out.append(_body(cur, input_type))
                cur, used = [], 0
            out.append(_body([text], input_type))
            continue
        if cur and (len(cur) >= MAX_TEXTS or used + n > MAX_BATCH_TOKENS):
            out.append(_body(cur, input_type))
            cur, used = [], 0
        cur.append(text)
        used += n
    if cur:
        out.append(_body(cur, input_type))
    return out


def _send(path: str, body: dict) -> tuple[int, str]:
    """One request: (HTTP status, reply text). Network errors raise."""
    request = urllib.request.Request(
        config.VOYAGE_BASE_URL.rstrip("/") + path, data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {config.VOYAGE_API_KEY}", "Content-Type": "application/json"})
    try:
        with _urlopen(request, timeout=TIMEOUT) as reply:
            return reply.status, reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def _detail(text: str) -> str:
    """The reply's `detail` text, lower case; "" when there is none."""
    try:
        doc = json.loads(text)
    except ValueError:
        return ""
    got = doc.get("detail") if isinstance(doc, dict) else None
    return (got if isinstance(got, str) else json.dumps(got) if got is not None else "").lower()


def _gate(estimate: int) -> None:
    """Lab ledger_gate: refuse before the send when ledger + in-flight + estimate > VOYAGE_TOKEN_CAP;
    else reserve the estimate until the reply is billed."""
    global _in_flight
    with _ledger_lock:
        spent = repo_metadata.read_voyage_tokens()
        if spent + _in_flight + estimate > config.VOYAGE_TOKEN_CAP:
            raise VoyageError(f"Voyage token cap: ledger {spent} + in-flight {_in_flight} + estimate {estimate} "
                              f"> cap {config.VOYAGE_TOKEN_CAP}")
        _in_flight += estimate


def _settle(estimate: int, tokens: int | None) -> None:
    """Release the reservation; add `tokens` to the ledger unless None (lab: a reply adds its
    usage.total_tokens, a retried failure its estimate, a stop nothing)."""
    global _in_flight
    with _ledger_lock:
        _in_flight -= estimate
        if tokens:
            repo_metadata.write_voyage_tokens(repo_metadata.read_voyage_tokens() + tokens)


def _usage(doc) -> int:
    tokens = (doc.get("usage") or {}).get("total_tokens") if isinstance(doc, dict) else None
    if not isinstance(tokens, int) or tokens < 0:
        raise VoyageError(f"Voyage reply usage {tokens}")
    return tokens


def _attempt(path: str, body: dict, estimate: int) -> tuple[dict | None, str]:
    """One gated send: (reply, "") on success, (None, reason) for a failure the lab retries;
    raises VoyageError for one it stops on."""
    _gate(estimate)
    billed = None
    try:
        try:
            status, text = _send(path, body)
        except RETRY_ERRORS as err:
            billed = estimate
            return None, type(err).__name__
        if status == 200:
            try:
                doc = json.loads(text)
            except ValueError as err:
                billed = estimate
                return None, type(err).__name__
            billed = _usage(doc)
            return doc, ""
        detail = _detail(text)
        if status == 401 or (status == 403 and "quota" not in detail):
            raise VoyageError(f"Voyage auth refused (status {status})")
        if status == 402 or (status in (403, 429) and "quota" in detail):
            raise VoyageError(f"Voyage quota reached (status {status})")
        if status == 400 and "token" in detail:  # lab voyage_v1.py:385: the caller splits the group
            raise TokenLimitError(f"Voyage status {status} (token limit)")
        if not (status == 429 or 500 <= status <= 599):
            raise VoyageError(f"Voyage status {status}")
        billed = estimate
        return None, str(status)
    finally:
        _settle(estimate, billed)


def _post(path: str, body: dict, estimate: int) -> dict:
    """The reply as JSON, with the lab rules (request_all): the ledger gate before every send; 429
    (not quota), 5xx, timeouts, URL and connection errors and bad JSON are retried RETRIES times
    with waits 2^k s (k = 1..6); 401/403 auth, 402 or quota and any other status stop at once."""
    if not config.VOYAGE_API_KEY:
        raise VoyageError("VOYAGE_API_KEY is not set")
    k = 0
    while True:
        doc, label = _attempt(path, body, estimate)
        if doc is not None:
            return doc
        if k >= RETRIES:
            raise VoyageError(f"Voyage {label} after {k} retries")
        k += 1
        _sleep(2 ** k)


def _vectors(doc: dict, n: int) -> list[list[float]]:
    """Lab `_check_reply`: n vectors by index, each DIMS long."""
    data = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(data, list) or len(data) != n:
        raise VoyageError(f"Voyage reply holds {len(data) if isinstance(data, list) else None} vectors for {n} texts")
    out = [None] * n
    for row in data:
        i, vec = row.get("index"), row.get("embedding")
        if not isinstance(i, int) or not 0 <= i < n or out[i] is not None:
            raise VoyageError(f"Voyage reply index {i}")
        if not isinstance(vec, list) or len(vec) != DIMS:
            raise VoyageError(f"Voyage reply vector length {len(vec) if isinstance(vec, list) else None}")
        out[i] = vec
    return out


def _embed_body(body: dict) -> list[list[float]]:
    """Vectors of one request body. On a token-limit 400 the group is split in half (len // 2),
    first half first, as lab voyage_v1.py:385-394 does; a lone text that still gets it raises."""
    texts = body["input"]
    estimate = sum(count_tokens(t) for t in texts)  # lab: the bge count of the request's texts
    try:
        return _vectors(_post("/embeddings", body, estimate), len(texts))
    except TokenLimitError:
        if len(texts) == 1:
            raise
    half = len(texts) // 2
    return _embed_body(dict(body, input=texts[:half])) + _embed_body(dict(body, input=texts[half:]))


def _embed(texts: list[str], input_type: str) -> list[list[float]]:
    out = []
    for body in batch_bodies(texts, input_type):
        out += _embed_body(body)
    return out


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Vectors for stored pieces (input_type document)."""
    return _embed(texts, "document")


def embed_query(text: str) -> list[float]:
    """Vector for one question (input_type query, the question text only)."""
    return _embed([text], "query")[0]


RERANK_TOP_K, DOC_CAP = 50, 32000  # lab rerank_r1.py:53-54: scores asked for, bge tokens counted per document


def rerank(query: str, documents: list[str]) -> list[float]:
    """rerank-3 relevance scores by input position (lab rerank_body and check_reply)."""
    body = {"query": query, "documents": list(documents), "model": config.VOYAGE_RERANK_MODEL,
            "top_k": RERANK_TOP_K, "truncation": TRUNCATION}
    q = count_tokens(query)
    estimate = sum(min(count_tokens(d), DOC_CAP) + q for d in documents)  # lab request_estimate
    doc = _post("/rerank", body, estimate)
    rows, n = doc.get("data", doc.get("results")), len(documents)
    if not isinstance(rows, list) or len(rows) != n:
        raise VoyageError(f"Voyage rerank reply holds {len(rows) if isinstance(rows, list) else None} "
                          f"scores for {n} documents")
    scores = [None] * n
    for row in rows:
        i, s = row.get("index"), row.get("relevance_score")
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < n or scores[i] is not None:
            raise VoyageError(f"Voyage rerank reply index {i}")
        if not isinstance(s, (int, float)) or isinstance(s, bool) or not math.isfinite(s):
            raise VoyageError(f"Voyage rerank reply score {s} at index {i}")
        scores[i] = float(s)
    return scores
