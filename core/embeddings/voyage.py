"""
core/embeddings/voyage.py — the Voyage HTTP client: document and query vectors, and rerank-3 scores.

Copied from the lab (ADR 0001): request bodies and the batch rule of swap-rerun/v1/voyage_v1.py
(`_body`, `batch_bodies`, `_check_reply`) and the rerank body and reply check of
swap-rerun/r1/rerank_r1.py (`rerank_body`, `check_reply`). Settings are read from config at
call time. The API key is only ever put in the request header; it is never printed.
"""

import json
import time
import urllib.error
import urllib.request

import config
from core.ingestion.windows import count_tokens

DIMS, DTYPE, TRUNCATION = 1024, "float", True  # lab voyage_v1.py:57, VOYAGE_PIN truncation
MAX_TEXTS, MAX_BATCH_TOKENS = 128, 60000  # lab voyage_v1.py:60: texts and bge tokens per embed request
TIMEOUT, RETRIES = 120, 6  # seconds per request and retries after the first send, lab voyage_v1.py:62
RETRY_ERRORS = (TimeoutError, urllib.error.URLError, ConnectionError)  # lab voyage_v1.py:276 (bad JSON: below)

_urlopen = urllib.request.urlopen  # the HTTP boundary (tests replace it)
_sleep = time.sleep  # the wait between retries (tests replace it)


class VoyageError(RuntimeError):
    """A Voyage call failed; the message never holds the key."""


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


def _post(path: str, body: dict) -> dict:
    """The reply as JSON, with the lab retry rule (request_all): 429 (not quota), 5xx, timeouts,
    URL and connection errors and bad JSON are retried RETRIES times with waits 2^k s (k = 1..6);
    401/403 auth, 402 or quota and any other status stop at once."""
    if not config.VOYAGE_API_KEY:
        raise VoyageError("VOYAGE_API_KEY is not set")
    k = 0
    while True:
        try:
            status, text = _send(path, body)
        except RETRY_ERRORS as err:
            label = type(err).__name__
        else:
            if status == 200:
                try:
                    return json.loads(text)
                except ValueError as err:
                    label = type(err).__name__
            else:
                detail = _detail(text)
                if status == 401 or (status == 403 and "quota" not in detail):
                    raise VoyageError(f"Voyage auth refused (status {status})")
                if status == 402 or (status in (403, 429) and "quota" in detail):
                    raise VoyageError(f"Voyage quota reached (status {status})")
                if not (status == 429 or 500 <= status <= 599):
                    raise VoyageError(f"Voyage status {status}")
                label = str(status)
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


def _embed(texts: list[str], input_type: str) -> list[list[float]]:
    out = []
    for body in batch_bodies(texts, input_type):
        out += _vectors(_post("/embeddings", body), len(body["input"]))
    return out


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Vectors for stored pieces (input_type document)."""
    return _embed(texts, "document")


def embed_query(text: str) -> list[float]:
    """Vector for one question (input_type query, the question text only)."""
    return _embed([text], "query")[0]
