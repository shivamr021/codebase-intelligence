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

_qdrant: QdrantClient | None = None


def get_client() -> QdrantClient:
    """The Qdrant client, built on first use, never at import (GAP-38; the check.py pattern)."""
    global _qdrant
    if _qdrant is None:
        _qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=QDRANT_TIMEOUT)
    return _qdrant


# Default number of chunks to retrieve per query.
# 5 chunks × ~750 tokens each = ~3750 tokens of context.
# Well within Groq's 6000 TPM limit per request.
DEFAULT_TOP_K = 5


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

    # Perform semantic search
    try:
        results = get_client().query_points(
            collection_name=coll,
            query=voyage.embed_query(query),
            using=voyage.vector_name(),
            query_filter=query_filter,
            limit=top_k,
            with_payload=True,
        ).points

        # Each point has: .id, .score, .payload (what we stored)
        chunks = []
        for result in results:
            # Drop "document": qdrant-client 1.9.1 also stored the text there
            chunk = {k: v for k, v in result.payload.items() if k != "document"}

            # Add the similarity score — useful for debugging and
            # for filtering low-quality results
            chunk["score"] = round(result.score, 4)
            chunks.append(chunk)

        print(
            f"[retriever.py] Query: '{query[:50]}...' → "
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