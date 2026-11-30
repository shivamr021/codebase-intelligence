"""
core/retrieval/retriever.py — Semantic search over indexed code chunks.

What this file does:
  When a user asks a question ("where is authentication handled?"),
  this file:
    1. Embeds the question using the SAME model used during indexing
    2. Searches Qdrant for the top-k most semantically similar chunks
    3. Returns those chunks as context for the LLM prompt

Why must we use the SAME embedding model for queries and storage?
  Cosine similarity compares two vectors in the same mathematical space.
  If you embed chunks with model A and queries with model B, the vectors
  live in different spaces — similarity scores are meaningless garbage.
  Same model = same space = meaningful similarity scores.

  This is one of the most common RAG bugs in student projects —
  knowing this makes you look sharp in interviews.

What is top-k retrieval?
  We don't give the LLM ALL chunks (that would overflow the context window
  and cost too many tokens). We retrieve only the top-k most relevant ones.
  k=5 is our default — enough context without overwhelming the LLM.

  The tradeoff: higher k = more context = potentially better answers,
  but also more tokens used per request = faster quota exhaustion on Groq.
"""

from fastapi import HTTPException
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

from config import QDRANT_URL, QDRANT_API_KEY, QDRANT_TIMEOUT
# Same model and vector name as embedder.py — see module docstring above
from core.embeddings import voyage
from core.retrieval import keyword

_qdrant: QdrantClient | None = None


def get_client() -> QdrantClient:
    """The Qdrant client, built on first use, never at import (GAP-38; the check.py pattern)."""
    global _qdrant
    if _qdrant is None:
        _qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=QDRANT_TIMEOUT)
    return _qdrant


# Default number of chunks to retrieve per query: the lab R1c top_k (collapse k=5).
# 5 pieces of at most 512 bge tokens each is about 2,600 tokens of context. Groq's per-minute
# token limit for the model is unverified here (the old comment said 6000 TPM; never checked, GAP-51).
DEFAULT_TOP_K = 5

# R1c numbers, all lab values (ADR 0001)
RRF_K, RRF_PER_LEG = 60, 50  # lab shared/retrieval.py:861
RERANK_DEPTH = 50  # fused ids sent to rerank-3 (lab rerank_r1.py TOP_K, arm r1c "V1's fused 50")
COLLAPSE_WALK = 50  # ranked pieces the collapse looks through (lab fixplan/collapse.py:8)


def rrf(legs: list[list[str]], k: int = RRF_K, n: int = RRF_PER_LEG) -> list[str]:
    """Reciprocal rank fusion (lab retrieval.rrf): sum of 1 / (k + rank) over the top n of each
    leg; ties keep first-appearance order, the vector leg read first."""
    score: dict[str, float] = {}
    for leg in legs:
        for rank, ident in enumerate(leg[:n], start=1):
            score[ident] = score.get(ident, 0.0) + 1 / (k + rank)
    return sorted(score, key=lambda i: -score[i])


def rank_positions(scores: list[float]) -> list[int]:
    """Positions sorted by score, best first, ties by input position (lab rerank_r1.rank_positions)."""
    return sorted(range(len(scores)), key=lambda k: (-scores[k], k))


def _overlaps(a: dict, b: dict) -> bool:
    """Same file and shared lines (lab collapse._overlaps; one collection is one repo, and a
    piece is whole lines, so its read end is its end_line)."""
    return a["file_path"] == b["file_path"] and a["start_line"] <= b["end_line"] and a["end_line"] >= b["start_line"]


def collapse_top(ranked: list[tuple[dict, float]], k: int) -> list[tuple[dict, float]]:
    """The first k of the top COLLAPSE_WALK pieces that overlap no higher kept piece (lab collapse_top)."""
    kept: list[tuple[dict, float]] = []
    for piece, score in ranked[:COLLAPSE_WALK]:
        if len(kept) < k and not any(_overlaps(piece, higher) for higher, _ in kept):
            kept.append((piece, score))
    return kept


def retrieve_chunks(
    query: str,
    repo_name: str,
    top_k: int = DEFAULT_TOP_K,
    commit_hash: str | None = None,
    collection_name: str | None = None,
) -> list[dict]:
    """
    Embed a query and return the top-k most relevant chunks from Qdrant.

    Args:
        query           : Natural language question or search term
        repo_name       : Qdrant collection to search in (= repo name from cloner)
        top_k           : Number of chunks to return
        commit_hash     : If provided, filter results to only this commit's chunks
        collection_name : Override collection name (for versioned collections)

    Returns:
        List of chunk dicts, each containing:
        {
            "text":       "def authenticate(user, pwd): ...",
            "file_path":  "src/auth.py",
            "chunk_type": "function",
            "name":       "authenticate",
            "start_line": 14,
            "end_line":   38,
            "language":   "python",
            "score":      0.87,   ← cosine similarity (0.0 to 1.0)
        }
        Returns an empty list only when the collection does not exist.
        Any other Qdrant error raises HTTP 503 (chained to the client error),
        so a broken store never poses as "not indexed" (404).
    """
    coll = collection_name or repo_name

    # First check the collection exists
    try:
        if not get_client().collection_exists(coll):
            print(
                f"[retriever.py] Collection '{coll}' not found. "
                f"Has this repo been ingested yet?"
            )
            return []
    except (ResponseHandlingException, UnexpectedResponse) as e:
        raise _store_down(e) from e

    # Build optional filter for commit_hash
    query_filter = None
    if commit_hash:
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="commit_hash",
                    match=MatchValue(value=commit_hash),
                )
            ]
        )

    # R1c search (lab order): vector leg 50 + BM25 leg 50 -> RRF -> rerank-3 over the fused 50
    # -> collapse -> top_k
    try:
        vector_leg = [(str(p.id), p.payload) for p in get_client().query_points(
            collection_name=coll,
            query=voyage.embed_query(query),
            using=voyage.vector_name(),
            query_filter=query_filter,
            limit=RRF_PER_LEG,
            with_payload=True,
        ).points]
        keyword_leg = keyword.search(get_client(), coll, commit_hash, query, RRF_PER_LEG)

        payloads = dict(vector_leg + keyword_leg)
        fused = rrf([[i for i, _ in vector_leg], [i for i, _ in keyword_leg]])[:RERANK_DEPTH]
        if not fused:
            return []
        scores = voyage.rerank(query, [payloads[i]["text"] for i in fused])
        ranked = [(payloads[fused[k]], scores[k]) for k in rank_positions(scores)]

        chunks = []
        for payload, score in collapse_top(ranked, top_k):
            # Drop "document": qdrant-client 1.9.1 also stored the text there
            chunk = {k: v for k, v in payload.items() if k != "document"}
            chunk["score"] = round(score, 4)  # the rerank-3 relevance score
            chunks.append(chunk)

        print(
            f"[retriever.py] Query: {query!r} → "
            f"{len(chunks)} chunks retrieved from '{repo_name}'"
        )
        return chunks

    except (ResponseHandlingException, UnexpectedResponse) as e:
        raise _store_down(e) from e
    except voyage.VoyageError as e:
        raise _voyage_down(e) from e


def _voyage_down(e: voyage.VoyageError) -> HTTPException:
    """Voyage refused, failed or is not configured: HTTP 503 naming the reason (never the key)."""
    print(f"[retriever.py] Voyage error: {e}")
    return HTTPException(status_code=503, detail=f"Voyage unavailable: {e}")


def _store_down(e: Exception) -> HTTPException:
    """Qdrant unreachable or refusing: HTTP 503, never "not indexed" (404). main.py is sealed, so no handler there."""
    print(f"[retriever.py] Qdrant error: {e}")
    return HTTPException(status_code=503, detail=f"Vector store unavailable: {type(e).__name__}")


def retrieve_all_chunks(repo_name: str, limit: int = 50) -> list[dict]:
    """
    Retrieve up to `limit` chunks from a collection without a query.
    Used for architecture analysis and bug detection — where we want
    a broad sample of the codebase rather than query-specific results.

    Qdrant's scroll() method pages through all points in a collection.
    We use it here to get a representative sample of the codebase.
    """
    try:
        # scroll() returns (list_of_records, next_page_offset)
        # We only need the first page for our use case
        records, _ = get_client().scroll(
            collection_name=repo_name,
            limit=limit,
            with_payload=True,
            with_vectors=False,  # Don't return vectors — saves bandwidth
        )

        chunks = []
        for record in records:
            chunk = dict(record.payload)
            chunk["score"] = 1.0  # No relevance score for scroll — set to 1.0
            chunks.append(chunk)

        print(
            f"[retriever.py] Scrolled {len(chunks)} chunks from '{repo_name}'"
        )
        return chunks

    except Exception as e:
        print(f"[retriever.py] Scroll error for '{repo_name}': {e}")
        return []