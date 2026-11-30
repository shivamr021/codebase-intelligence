from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from qdrant_client.models import FieldCondition, Filter, MatchValue, PointStruct
import hashlib

from config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_METADATA_COLLECTION,
    QDRANT_TIMEOUT,
    VOYAGE_EMBED_MODEL,
)
from core.ingestion.chunker import INDEX_VERSION, read_index_version

# Separate client so this module is self-contained; built on first use (GAP-38)
_client: QdrantClient | None = None


def get_client() -> QdrantClient:
    """The Qdrant client, built on first use, never at import (GAP-38; the check.py pattern)."""
    global _client
    if _client is None:
        _client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=QDRANT_TIMEOUT)
    return _client


def ensure_metadata_collection():
    """
    Creates repo_metadata collection if it does not exist.

    We store metadata only, but Qdrant still requires a vector schema.
    We'll use a tiny dummy vector.
    """

    collections = get_client().get_collections().collections

    existing = {c.name for c in collections}

    if QDRANT_METADATA_COLLECTION in existing:
        return

    from qdrant_client.http.models import PayloadSchemaType

    get_client().create_collection(
        collection_name=QDRANT_METADATA_COLLECTION,
        vectors_config=VectorParams(
            size=1,
            distance=Distance.COSINE,
        ),
    )

    get_client().create_payload_index(
        collection_name=QDRANT_METADATA_COLLECTION,
        field_name="repo_name",
        field_schema=PayloadSchemaType.KEYWORD,
    )

    print(
        f"[repo_metadata.py] Created collection "
        f"'{QDRANT_METADATA_COLLECTION}'"
    )


def save_repo_metadata(
    repo_name,
    summary,
    mermaid,
    graph_stats,
    graph_data,
    architecture_context=None,
    commit_sha=None,
    file_hashes=None,
    extra=None,
):
    """
    Store architecture + graph artifacts for a repository.
    Existing repo metadata is overwritten.

    commit_sha:  The HEAD commit SHA at index time (for incremental indexing).
    file_hashes: Dict of {rel_path: sha256_hex} for every indexed file.
    extra:       More payload fields, e.g. {"index_version": 2}.
    """

    ensure_metadata_collection()

    # Remove old record if it exists
    metadata_id = hashlib.md5(
        repo_name.encode()
    ).hexdigest()

    point = PointStruct(
        id=metadata_id,
        vector=[0.0],
        payload={
            "repo_name": repo_name,
            "summary": summary,
            "mermaid": mermaid,
            "graph_stats": graph_stats,
            "graph_data": graph_data,
            "architecture_context": architecture_context,
            "commit_sha": commit_sha,
            "file_hashes": file_hashes or {},
            **(extra or {}),
        },
    )

    get_client().upsert(
        collection_name=QDRANT_METADATA_COLLECTION,
        wait=True,
        points=[point],
    )

    print(
        f"[repo_metadata.py] Stored metadata for '{repo_name}'"
        f" (commit: {commit_sha[:8] + '...' if commit_sha else 'N/A'})"
    )


def get_repo_metadata(repo_name: str):
    """
    Retrieve persisted metadata for a repository.
    Returns None when nothing is stored yet, including on a fresh Qdrant
    where the metadata collection does not exist.
    """

    if not get_client().collection_exists(QDRANT_METADATA_COLLECTION):
        return None

    results, _ = get_client().scroll(
        collection_name=QDRANT_METADATA_COLLECTION,
        scroll_filter=Filter(
            must=[
                FieldCondition(
                    key="repo_name",
                    match=MatchValue(value=repo_name),
                )
            ]
        ),
        limit=1,
    )

    if not results:
        return None

    return results[0].payload


# The Voyage token ledger: one fixed point in this collection (ADR 0001). Its repo_name holds
# a colon, which no GitHub owner or repo name can, so it never matches a real repo.
VOYAGE_LEDGER = ":voyage-token-ledger"
_LEDGER_ID = hashlib.md5(VOYAGE_LEDGER.encode()).hexdigest()


def read_voyage_tokens() -> int:
    """Voyage tokens billed so far (embed + rerank); 0 before the first billed call."""
    if not get_client().collection_exists(QDRANT_METADATA_COLLECTION):
        return 0
    found = get_client().retrieve(QDRANT_METADATA_COLLECTION, ids=[_LEDGER_ID], with_payload=True)
    return int(found[0].payload.get("voyage_tokens", 0)) if found else 0


def write_voyage_tokens(total: int) -> None:
    """Store the new ledger total; raises when Qdrant refuses."""
    ensure_metadata_collection()
    get_client().upsert(QDRANT_METADATA_COLLECTION, wait=True, points=[PointStruct(
        id=_LEDGER_ID, vector=[0.0], payload={"repo_name": VOYAGE_LEDGER, "voyage_tokens": total})])


def is_index_compatible(collection_name: str, metadata: dict | None) -> bool:
    """
    True when the stored index can be reused by the current code (AD4, AD12):
    the collection's vector name matches the configured Voyage embedding model
    (e.g. voyage-code-4, ADR 0001), and the stored index_version is not older
    than INDEX_VERSION. Missing metadata, a missing collection or any lookup
    error count as not compatible, so the caller re-indexes instead of trusting stale data.
    """
    if read_index_version(metadata) < INDEX_VERSION:
        return False

    expected = VOYAGE_EMBED_MODEL
    try:
        vectors = get_client().get_collection(collection_name).config.params.vectors
    except Exception:
        return False

    return isinstance(vectors, dict) and expected in vectors