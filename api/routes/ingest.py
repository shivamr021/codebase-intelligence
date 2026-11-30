"""
api/routes/ingest.py — POST /api/v1/ingest

This is the entry point for the entire system.
Supports two indexing modes:

  1. FULL INDEX (first time):
     resolve → check SHA → clone → walk → chunk → embed → graph → store

  2. INCREMENTAL UPDATE (repo already indexed, new commit detected):
     resolve → check SHA → clone → walk → diff → chunk changed files →
     delete stale chunks → upsert new chunks → rebuild graph → update metadata

  3. UP-TO-DATE (repo already indexed, same commit):
     resolve → check SHA → return immediately (NO clone, NO download)

Key optimization (addressing early-abort):
  resolve_repo() only does URL validation + a single GitHub API call (~100ms).
  We compare the returned commit_sha against stored metadata BEFORE calling
  clone_repo() (which downloads the full zip). This saves bandwidth on the
  common case where the repo hasn't changed.

Graph rebuild on incremental update:
  build_dependency_graph() takes the FULL file_list from walker.py and reads
  each file from disk to parse import statements. Since the full clone is
  still on disk during the incremental path, the graph builder has access
  to ALL files (changed + unchanged). The graph is always built from the
  complete file tree — only the Qdrant embedding step is incremental.
"""

import os
import shutil
import stat
import threading
import time
from itertools import chain
from pathlib import Path
from fastapi import APIRouter, HTTPException
from core.llm.context_selector import (
    select_architecture_chunks,
    track_largest,
)
from core.graph.builder import (
    build_dependency_graph,
    get_graph_stats,
    get_architecture_context,
)

def _force_remove_readonly(func, path, _):
    """Windows read-only file handler for shutil.rmtree — see cloner.py for explanation."""
    import os
    os.chmod(path, stat.S_IWRITE)
    func(path)


from api.models import IngestRequest, IngestResponse, ErrorResponse
from core.ingestion.cloner import resolve_repo, clone_repo
from core.ingestion.walker import walk_repo
from core.ingestion.chunker import INDEX_VERSION, chunk_files, read_index_version
from core.ingestion.diff import compute_file_diff
from core.ingestion.windows import headed_windows
from core.embeddings.embedder import (
    count_points,
    embed_and_store,
    upsert_chunks,
    point_ids_for_files,
    delete_points,
    retag_commit,
)
from core.graph.builder import (
    build_dependency_graph,
    get_graph_stats,
)

from core.graph.serializer import (
    deserialize_graph,
    serialize_graph,
)
from core.retrieval.retriever import retrieve_all_chunks

from core.llm.architecture import (
    ARCHITECTURE_FAILED,
    generate_architecture,
)

from core.storage.repo_metadata import (
    save_repo_metadata,
    get_repo_metadata,
    is_index_compatible,
)

router = APIRouter()

# -----------------------------------------------------------------------
# In-memory graph cache.
# Key:   collection_name (str) — may include branch/commit suffix
# Value: dict with "graph" (nx.DiGraph) and "html" (str) and "stats" (dict)
# GAP-66: at most GRAPH_CACHE_MAX graphs; the least recently used is
# dropped. /graph rebuilds a dropped graph from the stored metadata.
# -----------------------------------------------------------------------
from collections import OrderedDict  # noqa: E402  (kept beside the cache it serves)

GRAPH_CACHE_MAX = 20


class _GraphCache(OrderedDict):
    """A dict that keeps the GRAPH_CACHE_MAX most recently read or written graphs."""

    def __getitem__(self, key):
        value = super().__getitem__(key)
        self.move_to_end(key)
        return value

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        self.move_to_end(key)
        while len(self) > GRAPH_CACHE_MAX:
            self.popitem(last=False)


graph_cache: dict = _GraphCache()


def _build_collection_name(
    repo_name: str,
    branch: str | None = None,
    commit_hash: str | None = None,
) -> str:
    """
    Build a versioned Qdrant collection name.

    Examples:
      - repo_name="fastapi", branch=None, commit=None → "fastapi"
      - repo_name="fastapi", branch="develop"          → "fastapi@develop"
      - repo_name="fastapi", commit_hash="abc123..."   → "fastapi@abc123de"

    The "@" separator cannot appear in a GitHub owner or repo name, so a
    versioned name never collides with a plain one; commit wins over branch.
    """
    if commit_hash:
        return f"{repo_name}@{commit_hash[:8]}"
    elif branch:
        # Sanitize branch name for Qdrant (no slashes, spaces)
        safe_branch = branch.replace("/", "-").replace(" ", "-")
        return f"{repo_name}@{safe_branch}"
    return repo_name


def _build_file_hashes(file_list: list[dict]) -> dict[str, str]:
    """Build a {rel_path: content_hash} map from walker output."""
    return {f["rel_path"]: f["content_hash"] for f in file_list}


def _log_ingest_stats(collection_name: str, files: int, chunks: int, started: float) -> None:
    """AD7 measuring step: files, chunks, points, seconds and RSS after embedding, once per ingest."""
    try:
        rss_kb = int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE") // 1024
    except (OSError, ValueError, AttributeError):
        rss_kb = -1  # no /proc on this platform
    print(f"[ingest] stats files={files} chunks={chunks} points={count_points(collection_name)} "
          f"seconds={time.monotonic() - started:.2f} rss_kb={rss_kb}")


def _run_graph_and_architecture(
    file_list, all_chunks, repo_name, graph_cache,
    commit_sha, file_hashes, index_version,
):
    """
    Shared logic for graph building + architecture generation + metadata save.
    Used by both full and incremental paths.

    index_version is the version of the chunks stored in Qdrant: the full
    path passes INDEX_VERSION; the incremental path keeps the stored one,
    because it rebuilt only the changed files' chunks.

    IMPORTANT: build_dependency_graph() takes the FULL file_list and reads
    each file from disk to parse imports. It does NOT use chunks.
    This means it always builds the complete dependency graph, even during
    incremental updates — because the full clone is still on disk at this point.

    The chunks are only the architecture's code samples; it names every file in file_list (AD7).
    """
    # Build dependency graph from ALL files on disk
    graph = build_dependency_graph(file_list)
    stats = get_graph_stats(graph)

    architecture_context = get_architecture_context(graph)

    # Generate architecture summary
    print(f"[ingest] Generating architecture for '{repo_name}'")

    architecture_chunks = select_architecture_chunks(
        all_chunks,
        max_chunks=12,
    )

    print(f"[ingest] Architecture context: {len(architecture_chunks)} chunks")

    for c in architecture_chunks:
        print(f"[ARCH] {c['file_path']}")

    summary, mermaid = generate_architecture(
        architecture_chunks,
        architecture_context,
        file_paths=[f["rel_path"] for f in file_list],
    )

    architecture_ok = summary != ARCHITECTURE_FAILED
    print(f"[ingest] Architecture {'generated' if architecture_ok else 'failed'}")

    # AD13: the graph, hashes and SHA are saved even when the architecture
    # failed (architecture_ok: false), so /graph survives a restart and the
    # next ingest at the same SHA regenerates only the architecture.
    save_repo_metadata(
        repo_name=repo_name,
        summary=summary if architecture_ok else "",
        mermaid=mermaid if architecture_ok else "",
        graph_stats=stats,
        graph_data=serialize_graph(graph),
        architecture_context=architecture_context,
        commit_sha=commit_sha,
        file_hashes=file_hashes,
        extra={"index_version": index_version, "architecture_ok": architecture_ok},
    )
    print(f"[ingest] Metadata persisted (architecture_ok={architecture_ok})")

    # Store in cache for other routes to access
    graph_cache[repo_name] = {
        "graph": graph,
        "stats": stats,
    }

    print(f"[ingest] Graph built: {stats['nodes']} nodes, {stats['edges']} edges")

    return architecture_ok


def _with_architecture_note(message: str, architecture_ok: bool) -> str:
    """Tell the user when the architecture step failed, so they can re-ingest."""
    if architecture_ok:
        return message
    return f"{message} Architecture generation failed; ingest again to retry it."


def _architecture_ok(metadata: dict) -> bool:
    """A missing flag (metadata saved before AD13) counts as ok when an architecture is stored."""
    flag = metadata.get("architecture_ok")
    if flag is None:
        return bool(metadata.get("mermaid"))
    return bool(flag)


def _retry_architecture(collection_name, metadata, commit_sha, file_hashes) -> bool:
    """
    AD13: regenerate only the architecture for an index whose chunks and
    graph are already stored. No download and no embedding: the chunks
    come from Qdrant and the graph from the saved graph_data.
    """
    print(f"[ingest] Retrying only the architecture for '{collection_name}'")
    context = metadata.get("architecture_context") or get_architecture_context(
        deserialize_graph(metadata.get("graph_data") or {})
    )
    chunks = select_architecture_chunks(retrieve_all_chunks(collection_name, limit=100), max_chunks=12)
    # AD7: the same input as an ingest — every file of the stored index by name.
    summary, mermaid = generate_architecture(chunks, context, file_paths=list(file_hashes) or None)
    architecture_ok = summary != ARCHITECTURE_FAILED

    save_repo_metadata(
        repo_name=collection_name,
        summary=summary if architecture_ok else "",
        mermaid=mermaid if architecture_ok else "",
        graph_stats=metadata.get("graph_stats", {}),
        graph_data=metadata.get("graph_data", {}),
        architecture_context=context,
        commit_sha=commit_sha,
        file_hashes=file_hashes,
        extra={"index_version": read_index_version(metadata), "architecture_ok": architecture_ok},
    )
    print(f"[ingest] Architecture retry {'succeeded' if architecture_ok else 'failed again'}")
    return architecture_ok


# -----------------------------------------------------------------------
# One ingest per collection at a time (AD6). Different collections run
# side by side; a second ingest of a busy collection gets 409 at once.
# Routes are plain `def`, so FastAPI runs each one in its thread pool.
# -----------------------------------------------------------------------
_busy_collections: set[str] = set()
_busy_lock = threading.Lock()
# The busy collections under a full re-index (AD11, ruling 1): /ask answers
# 503 for them. An incremental update keeps answering from the old index.
_rebuilding: set[str] = set()


def is_rebuilding(collection_name: str) -> bool:
    """True while a full re-index of this collection runs; read by /ask."""
    with _busy_lock:
        return collection_name in _rebuilding


def _save_rebuild_marker(collection_name: str, metadata: dict) -> None:
    """
    AD11: before a full re-index deletes the collection, store the repo's
    metadata with index_version 0 and every other field unchanged. Until the
    build finishes and writes INDEX_VERSION, no fast path reuses the partial
    index and /check reports compatible: false. A failed write stops the run.
    """
    named = ("repo_name", "summary", "mermaid", "graph_stats", "graph_data",
             "architecture_context", "commit_sha", "file_hashes")
    try:
        save_repo_metadata(
            repo_name=collection_name,
            summary=metadata.get("summary", ""),
            mermaid=metadata.get("mermaid", ""),
            graph_stats=metadata.get("graph_stats", {}),
            graph_data=metadata.get("graph_data", {}),
            architecture_context=metadata.get("architecture_context"),
            commit_sha=metadata.get("commit_sha"),
            file_hashes=metadata.get("file_hashes", {}),
            extra={**{k: v for k, v in metadata.items() if k not in named}, "index_version": 0},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Re-index marker write failed: {e}")


@router.post(
    "/ingest",
    response_model=IngestResponse,
    summary="Ingest a GitHub repository",
    description=(
        "Clone, parse, embed, and index a public GitHub repository for analysis. "
        "If the repo was previously indexed, performs an incremental update — "
        "only re-processing changed files. Optionally specify a branch or commit_hash "
        "to index a specific version."
    ),
)
def ingest_repo(request: IngestRequest):
    """
    Full ingestion pipeline for a GitHub repository.

    Three modes:
      1. First time   → full index (clone → walk → chunk → embed → graph)
      2. Same commit  → return "already up to date" (NO download)
      3. New commit   → incremental (diff → chunk changed → upsert/delete)

    Optional: pass branch or commit_hash to index a specific version.
    """

    # ══════════════════════════════════════════════════════════════════
    # PHASE 1: RESOLVE (cheap — no download)
    # Validate URL, parse owner/repo, resolve commit SHA via GitHub API.
    # If commit_hash is provided, validates it exists (hard 400 on invalid).
    # ══════════════════════════════════════════════════════════════════
    print(f"\n[ingest] Starting ingestion for: {request.github_url}")
    if request.branch:
        print(f"[ingest] Targeting branch: {request.branch}")
    if request.commit_hash:
        print(f"[ingest] Targeting commit: {request.commit_hash[:12]}...")

    try:
        resolve_result = resolve_repo(
            request.github_url,
            branch=request.branch,
            commit_hash=request.commit_hash,
        )
    except ValueError as e:
        # validate_commit_hash or fetch_branch_head raised — hard 400
        raise HTTPException(status_code=400, detail=str(e))

    if resolve_result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=resolve_result["message"],
        )

    repo_name  = resolve_result["repo_name"]
    commit_sha = resolve_result["commit_sha"]
    owner      = resolve_result["owner"]
    repo       = resolve_result["repo"]
    branch     = resolve_result.get("branch")

    # Build versioned collection name
    collection_name = _build_collection_name(repo_name, branch, request.commit_hash)

    print(f"[ingest] Resolved '{owner}/{repo}'")
    print(f"[ingest] Commit: {commit_sha[:12] + '...' if commit_sha else 'unknown'}")
    print(f"[ingest] Collection: '{collection_name}'")

    with _busy_lock:
        if collection_name in _busy_collections:
            raise HTTPException(
                status_code=409,
                detail=f"'{collection_name}' is already being indexed. Try again when it finishes.",
            )
        _busy_collections.add(collection_name)
    try:
        return _ingest_collection(request, repo_name, commit_sha, owner, repo, collection_name)
    finally:
        with _busy_lock:
            _busy_collections.discard(collection_name)
            _rebuilding.discard(collection_name)


def _ingest_collection(request, repo_name, commit_sha, owner, repo, collection_name):
    """Phases 1b-5 of ingest_repo, run while this collection's lock is held."""
    started = time.monotonic()
    # Check if this version has been indexed before
    existing_metadata = get_repo_metadata(collection_name)
    stored_sha = existing_metadata.get("commit_sha") if existing_metadata else None
    stored_hashes = existing_metadata.get("file_hashes", {}) if existing_metadata else {}

    # ══════════════════════════════════════════════════════════════════
    # FULL RE-INDEX: asked for with force, or the stored index was built
    # with another embedding model (old vector name) or an older chunker
    # (index_version). Neither early path may reuse such an index (AD4).
    # Nothing is deleted here: embed_and_store() replaces the collection
    # only after the download succeeded, and only after the version-0
    # marker is stored (AD11). /ask answers 503 from here on.
    # ══════════════════════════════════════════════════════════════════
    full_reindex = bool(existing_metadata) and (
        request.force or not is_index_compatible(collection_name, existing_metadata)
    )
    if full_reindex:
        reason = "force requested" if request.force else "stored index is not compatible"
        print(f"[ingest] Full re-index of '{collection_name}': {reason}")
        with _busy_lock:
            _rebuilding.add(collection_name)

    # ══════════════════════════════════════════════════════════════════
    # FAST PATH: Already up to date — NO download needed
    # We compare SHAs BEFORE calling clone_repo() to save bandwidth.
    # ══════════════════════════════════════════════════════════════════
    if (
        not full_reindex
        and commit_sha
        and stored_sha
        and commit_sha == stored_sha
    ):
        print(f"[ingest] '{collection_name}' is already up to date (commit {commit_sha[:12]})")
        print(f"[ingest] Skipping download — no bandwidth used")

        message = f"'{collection_name}' is already up to date (commit {commit_sha[:12]}...)."
        if not _architecture_ok(existing_metadata):
            architecture_ok = _retry_architecture(
                collection_name, existing_metadata, commit_sha, stored_hashes,
            )
            message = _with_architecture_note(message, architecture_ok)

        return IngestResponse(
            status="success",
            repo_name=collection_name,
            files_indexed=0,
            chunks_stored=0,
            graph_ready=bool((existing_metadata or {}).get("graph_data")),  # the cache may have dropped it
            message=message,
            incremental=False,
            commit_sha=commit_sha,
        )

    # ══════════════════════════════════════════════════════════════════
    # PHASE 2: CLONE (expensive — zip download)
    # Only reached if: first-time index OR commit SHA differs.
    # ══════════════════════════════════════════════════════════════════
    clone_result = clone_repo(
        request.github_url, owner, repo,
        branch=request.branch,
        commit_hash=request.commit_hash,
        resolved_sha=commit_sha,
    )

    if clone_result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=clone_result["message"],
        )

    local_path = clone_result["local_path"]
    work_dir = clone_result["work_dir"]  # this run's own folder (AD11)
    print(f"[ingest] Cloned '{repo_name}' to {local_path}")

    try:
        # ── Step 2: Walk ───────────────────────────────────────────────
        file_list = walk_repo(local_path)

        if not file_list:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"No supported source files found in '{repo_name}'. "
                    f"Supported: .py, .pyi, .js, .mjs, .cjs, .ts, .mts, .cts, .jsx, .tsx"
                ),
            )

        print(f"[ingest] Found {len(file_list)} source files")

        # Build current file hash map
        current_hashes = _build_file_hashes(file_list)

        # ── Decide: full index or incremental ──────────────────────────
        if existing_metadata and stored_hashes and not full_reindex:
            # ══════════════════════════════════════════════════════════
            # INCREMENTAL PATH
            # ══════════════════════════════════════════════════════════
            print(f"[ingest] Previous index found (commit {stored_sha[:12] if stored_sha else 'unknown'}...)")
            print(f"[ingest] Running incremental diff...")

            diff = compute_file_diff(file_list, stored_hashes)

            n_added = len(diff["added"])
            n_modified = len(diff["modified"])
            n_deleted = len(diff["deleted"])
            n_unchanged = len(diff["unchanged"])

            print(
                f"[ingest] Diff result: "
                f"{n_added} added, {n_modified} modified, "
                f"{n_deleted} deleted, {n_unchanged} unchanged"
            )

            # If nothing changed (commit SHA differed but file content is identical)
            if n_added == 0 and n_modified == 0 and n_deleted == 0:
                print(f"[ingest] No file content changes detected — skipping re-index")
                # Still update the commit SHA so next check is faster
                message = f"'{collection_name}' content unchanged — metadata updated."
                if not _architecture_ok(existing_metadata):
                    architecture_ok = _retry_architecture(
                        collection_name, existing_metadata, commit_sha, current_hashes,
                    )
                    message = _with_architecture_note(message, architecture_ok)
                elif commit_sha:
                    save_repo_metadata(
                        repo_name=collection_name,
                        summary=existing_metadata.get("summary", ""),
                        mermaid=existing_metadata.get("mermaid", ""),
                        graph_stats=existing_metadata.get("graph_stats", {}),
                        graph_data=existing_metadata.get("graph_data", {}),
                        architecture_context=existing_metadata.get("architecture_context"),
                        commit_sha=commit_sha,
                        file_hashes=current_hashes,
                        extra={"index_version": read_index_version(existing_metadata), "architecture_ok": True},
                    )
                return IngestResponse(
                    status="success",
                    repo_name=collection_name,
                    files_indexed=len(file_list),
                    chunks_stored=0,
                    graph_ready=bool((existing_metadata or {}).get("graph_data")),  # the cache may have dropped it
                    message=message,
                    incremental=True,
                    files_added=0,
                    files_modified=0,
                    files_deleted=0,
                    commit_sha=commit_sha,
                )

            # ── Upsert first, then delete stale points by id (GAP-60) ──
            # (a) list the old point ids of deleted and modified files;
            # (b) upsert the new chunks — an error stops the run and deletes nothing;
            # (c) delete only the old ids not written again, by id (ids hash the commit);
            # (d) last, tag every remaining point with this commit (GAP-55), so the
            #     commit filter of /ask also finds the unchanged files.
            # A failed lookup, delete or re-tag stops the run before any metadata is saved (AD7).
            files_to_delete = diff["deleted"] + [f["rel_path"] for f in diff["modified"]]
            try:
                old_ids = point_ids_for_files(collection_name, files_to_delete)
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Stale-chunk lookup failed: {e}")

            # ── Chunk and upsert ONLY changed files, streamed ──────────
            files_to_chunk = diff["added"] + diff["modified"]
            largest = {}  # each changed file's largest chunk, for the architecture
            new_chunks = headed_windows(track_largest(chunk_files(files_to_chunk), largest), files_to_chunk)

            chunks_stored, new_ids = 0, []
            if files_to_chunk:
                upsert_result = upsert_chunks(
                    new_chunks, collection_name,
                    commit_hash=commit_sha,
                    collection_name=collection_name,
                    written=new_ids,
                )
                if upsert_result["status"] == "error":
                    raise HTTPException(
                        status_code=500,
                        detail=f"Upsert failed: {upsert_result['message']}",
                    )
                chunks_stored = upsert_result["chunks_stored"]

            try:
                deleted = delete_points(collection_name, old_ids - set(new_ids))
                if commit_sha:
                    retag_commit(collection_name, commit_sha)
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Stale-chunk delete failed: {e}")
            print(f"[ingest] Deleted {deleted} stale points of {len(files_to_delete)} files")

            print(f"[ingest] Incremental update: {chunks_stored} chunks upserted")
            _log_ingest_stats(collection_name, len(file_list), chunks_stored, started)

            # ── Rebuild graph + architecture ───────────────────────────
            # Graph: build_dependency_graph() takes the FULL file_list and
            # reads ALL files from disk to parse import statements. Since
            # the full clone is still on disk, this always produces the
            # complete, correct global dependency graph.
            #
            # Architecture LLM (ruling 2): names every walked file, code
            # only from the changed files; unchanged files are not re-chunked.
            architecture_ok = _run_graph_and_architecture(
                file_list, list(largest.values()), collection_name, graph_cache,
                commit_sha, current_hashes, read_index_version(existing_metadata),
            )

            return IngestResponse(
                status="success",
                repo_name=collection_name,
                files_indexed=len(file_list),
                chunks_stored=chunks_stored,
                graph_ready=True,
                message=_with_architecture_note(
                    f"'{collection_name}' incrementally updated: "
                    f"{n_added} added, {n_modified} modified, {n_deleted} deleted.",
                    architecture_ok,
                ),
                incremental=True,
                files_added=n_added,
                files_modified=n_modified,
                files_deleted=n_deleted,
                commit_sha=commit_sha,
            )

        else:
            # ══════════════════════════════════════════════════════════
            # FULL INDEX PATH (first time or no stored hashes)
            # ══════════════════════════════════════════════════════════
            print(f"[ingest] No previous index — running full ingestion")

            # ── Step 3: Chunk (streamed, AD7) ──────────────────────────
            # The first chunk is read before embed_and_store() replaces
            # the old collection, so an empty stream never touches it.
            largest = {}  # each file's largest chunk, for the architecture
            # R1c units: headed line windows (core/ingestion/windows.py); the architecture keeps the units
            stream = headed_windows(track_largest(chunk_files(file_list), largest), file_list)
            first = next(stream, None)

            if first is None:
                raise HTTPException(
                    status_code=500,
                    detail="Chunking produced no output. This is unexpected — check logs.",
                )

            # ── Step 4: Marker, then Embed + Store ─────────────────────
            # The marker goes first, so a build that dies after the delete
            # is never served as current (AD11).
            if full_reindex:
                _save_rebuild_marker(collection_name, existing_metadata)
            try:
                embed_result = embed_and_store(
                    chain([first], stream), collection_name,
                    commit_hash=commit_sha,
                    collection_name=collection_name,
                )
            except Exception as e:  # only the collection delete raises (AD11)
                raise HTTPException(status_code=500, detail=f"Collection delete failed: {e}")

            if embed_result["status"] == "error":
                raise HTTPException(
                    status_code=500,
                    detail=f"Embedding failed: {embed_result['message']}",
                )

            print(f"[ingest] Stored {embed_result['chunks_stored']} chunks in Qdrant")
            _log_ingest_stats(collection_name, len(file_list), embed_result["chunks_stored"], started)

            # ── Step 5: Graph + Architecture + Metadata ────────────────
            architecture_ok = _run_graph_and_architecture(
                file_list, list(largest.values()), collection_name, graph_cache,
                commit_sha, current_hashes, INDEX_VERSION,
            )

            return IngestResponse(
                status="success",
                repo_name=collection_name,
                files_indexed=len(file_list),
                chunks_stored=embed_result["chunks_stored"],
                graph_ready=True,
                message=_with_architecture_note(
                    f"'{collection_name}' indexed successfully. Ready for analysis.",
                    architecture_ok,
                ),
                incremental=False,
                commit_sha=commit_sha,
            )

    finally:
        # ── Cleanup: remove cloned repo from disk ──────────────────────
        # Always runs — even if an exception was raised above.
        # This prevents disk accumulation on Railway even after errors.
        # Deletes only this run's folder, never another run's (AD11).
        try:
            shutil.rmtree(work_dir, onerror=_force_remove_readonly)
            print(f"[ingest] Cleaned up {work_dir}")
        except Exception as e:
            # Non-critical for this request, but a leaking folder fills the disk
            print(f"[ingest] Could not clean up {work_dir}: {e}")