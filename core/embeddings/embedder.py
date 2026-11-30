"""
core/embeddings/embedder.py — Embeds code chunks and stores them in Qdrant.

Supports two indexing modes:
  1. Full index  — first-time ingestion. Deletes stale collection, creates fresh.
  2. Incremental — re-ingestion after a commit. Upserts changed chunks, then
                   deletes the old points not written again, by id (GAP-60).

Key design decision: deterministic point IDs.
  Old approach: sequential ints (0, 1, 2, ...) — different on every run.
  New approach: MD5 hash of (repo_name, file_path, chunk_name, start_line,
  end_line, sha256(text)[:16], commit_hash) — the QAD17 key.
  This means the same code chunk always gets the same ID, enabling upserts
  (Qdrant overwrites existing points with matching IDs) and targeted deletes.

Vectors come from Voyage (core/embeddings/voyage.py, ADR 0001): it owns the model,
the vector name and the HTTP calls. This file only stores them with upsert().
"""

import hashlib
import uuid
from collections.abc import Iterable
from itertools import chain, islice

from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.http.models import Distance, PayloadSchemaType, PointStruct, VectorParams

from config import QDRANT_URL, QDRANT_API_KEY, QDRANT_TIMEOUT
from core.embeddings import voyage
from core.retrieval import keyword

_qdrant: QdrantClient | None = None


def get_client() -> QdrantClient:
    """The Qdrant client, built on first use, never at import (GAP-38; the check.py pattern)."""
    global _qdrant
    if _qdrant is None:
        _qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=QDRANT_TIMEOUT)
    return _qdrant


UPLOAD_GROUP = 100  # points per Qdrant upsert request, and texts per Voyage embed call group (AD7 streaming)
UPSERT_ATTEMPTS = 3  # tries per upload group when Qdrant answers an error (F5); a blip must not fail the run


def _upload(coll: str, chunks: Iterable[dict], repo_name: str, commit_hash: str | None) -> list[str]:
    """Stream chunks: embed EMBED_BATCH texts per model call, upsert UPLOAD_GROUP points per
    request, create the collection on the first group. Returns the point ids written, in
    Qdrant's own form (a UUID string), one per chunk."""
    name, written, stream = voyage.vector_name(), [], iter(chunks)
    while group := list(islice(stream, UPLOAD_GROUP)):
        ids, texts, payloads = _build_ids_and_payloads(group, repo_name, commit_hash)
        vecs = voyage.embed_documents(texts)
        if not written and not get_client().collection_exists(coll):
            get_client().create_collection(coll, vectors_config={
                name: VectorParams(size=len(vecs[0]), distance=Distance.COSINE)})
        points = [PointStruct(id=i, vector={name: v}, payload=p) for i, v, p in zip(ids, vecs, payloads)]
        for attempt in range(1, UPSERT_ATTEMPTS + 1):  # the vectors are kept: a retry never re-embeds
            try:
                get_client().upsert(coll, points=points)
                break
            except UnexpectedResponse:
                if attempt == UPSERT_ATTEMPTS:
                    raise
        keyword.forget(coll)  # the BM25 corpus of this collection changed
        written += [str(uuid.UUID(i)) for i in ids]
    return written


def count_points(coll: str) -> int:
    """Points stored in a collection; 0 when it does not exist."""
    return get_client().count(coll).count if get_client().collection_exists(coll) else 0


def _chunk_id(
    repo_name: str,
    file_path: str,
    chunk_name: str,
    start_line: int,
    commit_hash: str | None = None,
    *,
    end_line: int | None = None,
    text: str = "",
) -> str:
    """
    Deterministic ID for a chunk — same input always produces the same ID (QAD17 key).

    Key: repo, file, name, start_line, end_line, sha256(text)[:16], commit.
    text is chunk["text"] as the chunker emits it, so two chunks on the same
    lines with different text (nested arrows) never share an ID.

    This is critical for incremental indexing: when a file is re-chunked,
    unchanged chunks get the same ID and are simply overwritten (no-op),
    while new/changed chunks get new IDs and are inserted.

    When commit_hash is provided, the same chunk at different commits
    gets different IDs — ensuring version isolation.

    Uses MD5 hex digest (32 chars) — Qdrant accepts string IDs.
    """
    text_hash = hashlib.sha256(text.encode()).hexdigest()[:16]
    raw = f"{repo_name}:{file_path}:{chunk_name}:{start_line}:{end_line}:{text_hash}:{commit_hash or 'HEAD'}"
    return hashlib.md5(raw.encode()).hexdigest()


def _build_ids_and_payloads(
    chunks: list[dict],
    repo_name: str,
    commit_hash: str | None = None,
) -> tuple[list[str], list[str], list[dict]]:
    """
    Build deterministic IDs and payloads for a list of chunks.
    Shared by both full-index and incremental paths.

    When commit_hash is provided, it is:
      1. Included in the chunk ID hash (version isolation)
      2. Stored in every payload (queryable via filter)
    """
    ids: list[str] = []
    payloads: list[dict] = []
    texts: list[str] = []

    for chunk in chunks:
        chunk_id = _chunk_id(
            repo_name,
            chunk["file_path"],
            chunk["name"],
            chunk["start_line"],
            commit_hash,
            end_line=chunk["end_line"],
            text=chunk["text"],
        )
        ids.append(chunk_id)
        texts.append(chunk["text"])
        payload = {
            "text":        chunk["text"],
            "file_path":   chunk["file_path"],
            "chunk_type":  chunk["chunk_type"],
            "name":        chunk["name"],
            "start_line":  chunk["start_line"],
            "end_line":    chunk["end_line"],
            "language":    chunk["language"],
            "repo_name":   repo_name,
        }
        if commit_hash:
            payload["commit_hash"] = commit_hash
        payloads.append(payload)

    return ids, texts, payloads


def _ensure_payload_index(collection_name: str) -> None:
    """
    Create keyword indexes on file_path and commit_hash.
    - file_path index: enables fast filter-based deletes by file
    - commit_hash index: enables fast query filtering by version
    Idempotent — safe to call multiple times.
    """
    for field in ("file_path", "commit_hash"):
        try:
            get_client().create_payload_index(
                collection_name=collection_name,
                field_name=field,
                field_schema=PayloadSchemaType.KEYWORD,
            )
        except Exception:
            # Index might already exist — that's fine
            pass


def _delete_if_exists(collection_name: str) -> None:
    """
    Delete a collection if it exists — clean slate for full re-indexing.
    If it doesn't exist, do nothing.

    We DON'T recreate it here — _upload() creates it with the vector name
    and size of the configured model.

    A failed check or delete raises (AD11): new points must never be mixed
    into the old collection, so the caller stops the run.
    """
    existing = [c.name for c in get_client().get_collections().collections]
    if collection_name in existing:
        get_client().delete_collection(collection_name)
        keyword.forget(collection_name)
        print(f"[embedder.py] Deleted existing collection '{collection_name}'")


def embed_and_store(
    chunks: Iterable[dict],
    repo_name: str,
    commit_hash: str | None = None,
    collection_name: str | None = None,
) -> dict:
    """
    Full index path — embed ALL chunks and store in a fresh Qdrant collection.

    Used for first-time ingestion of a repo. Deletes any existing collection
    and rebuilds from scratch with deterministic IDs. chunks may be a stream (AD7).

    collection_name defaults to repo_name for backwards compatibility.
    When indexing a branch/commit, the caller passes a versioned name.
    """
    coll = collection_name or repo_name
    stream = iter(chunks)
    first = next(stream, None)

    if first is None:
        return {
            "status": "error",
            "message": "No chunks provided — nothing to embed.",
            "chunks_stored": 0,
        }

    # Delete stale collection — _upload() recreates it with correct params.
    # Raises on failure (AD11); nothing has been written yet.
    _delete_if_exists(coll)

    try:
        print(f"[embedder.py] Embedding chunks into '{coll}'...")

        stored = len(_upload(coll, chain([first], stream), repo_name, commit_hash))

        # Create payload indexes for efficient filtering and deletes
        _ensure_payload_index(coll)

        print(f"[embedder.py] Stored {stored} chunks in '{coll}'")
        return {
            "status":        "success",
            "repo_name":     repo_name,
            "chunks_stored": stored,
        }

    except UnexpectedResponse as e:
        return {
            "status":  "error",
            "message": f"Qdrant rejected the upload: {str(e)}",
            "chunks_stored": 0,
        }
    except Exception as e:
        return {
            "status":  "error",
            "message": f"Embedding/storage failed: {str(e)}",
            "chunks_stored": 0,
        }


def upsert_chunks(
    chunks: Iterable[dict],
    repo_name: str,
    commit_hash: str | None = None,
    collection_name: str | None = None,
    *,
    written: list[str] | None = None,
) -> dict:
    """
    Incremental path — embed and upsert only the given chunks.

    Used when re-indexing a repo that has changed. Only the added/modified
    files are chunked and passed here. Qdrant treats matching IDs as
    overwrites (upserts). When `written` is given, every point id written
    is appended to it (GAP-60: the caller deletes only old ids not in it).
    """
    coll = collection_name or repo_name

    try:
        ids = _upload(coll, chunks, repo_name, commit_hash)
        if written is not None:
            written += ids

        print(f"[embedder.py] Upserted {len(ids)} chunks in '{coll}'")
        return {
            "status":        "success",
            "repo_name":     repo_name,
            "chunks_stored": len(ids),
        }

    except UnexpectedResponse as e:
        return {
            "status":  "error",
            "message": f"Qdrant rejected the upsert: {str(e)}",
            "chunks_stored": 0,
        }
    except Exception as e:
        return {
            "status":  "error",
            "message": f"Upsert failed: {str(e)}",
            "chunks_stored": 0,
        }


SCROLL_PAGE = 1000  # points per scroll page when listing ids


def point_ids_for_files(collection_name: str, file_paths: list[str]) -> set[str]:
    """
    Ids of every point whose file_path is one of file_paths, over all scroll pages.

    The incremental path lists these before it upserts (GAP-60), so it can later
    delete exactly the old points that were not written again. Raises on failure.
    """
    if not file_paths:
        return set()
    from qdrant_client.models import FieldCondition, Filter, MatchAny

    flt = Filter(must=[FieldCondition(key="file_path", match=MatchAny(any=file_paths))])
    ids, offset = set(), None
    while True:
        points, offset = get_client().scroll(collection_name, scroll_filter=flt, limit=SCROLL_PAGE, offset=offset,
                                             with_payload=False, with_vectors=False)
        ids |= {str(p.id) for p in points}
        if offset is None:
            return ids


def delete_points(collection_name: str, ids: set[str]) -> int:
    """
    Delete points by id, never by a file_path filter: after an upsert a filter
    would also hit the new points (GAP-60).

    A failed delete raises (AD7): stale chunks left behind would be
    answered as current code, so the caller must stop the run.
    """
    if not ids:
        return 0
    from qdrant_client.models import PointIdsList

    get_client().delete(collection_name=collection_name, points_selector=PointIdsList(points=sorted(ids)))
    keyword.forget(collection_name)
    print(f"[embedder.py] Deleted {len(ids)} stale points from '{collection_name}'")
    return len(ids)


def retag_commit(collection_name: str, commit_hash: str) -> None:
    """
    Set commit_hash on every point of the collection (GAP-55), so a commit-filtered
    /ask also finds the unchanged files an incremental ingest did not rewrite.
    Point ids keep the commit they were first written at; only the payload tag moves.
    """
    from qdrant_client.models import Filter

    get_client().set_payload(collection_name, payload={"commit_hash": commit_hash}, points=Filter(must=[]))
    keyword.forget(collection_name)