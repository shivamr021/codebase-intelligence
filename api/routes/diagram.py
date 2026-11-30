"""
api/routes/diagram.py — GET /api/v1/diagram?repo_name=fastapi

Returns the architecture summary and Mermaid diagram stored at ingest.

Flow:
  1. Read the repo's stored metadata
  2. Stored mermaid present -> return summary + mermaid
  3. Otherwise -> one 404 asking to re-ingest (no Qdrant search, no LLM call)

Mermaid parsing:
  The LLM returns a response like:
    "This codebase is a FastAPI application...

    ```mermaid
    graph TD
        A[main.py] --> B[auth.py]
    ```"

  We split on the ```mermaid fence to extract just the diagram syntax.
  The frontend passes this string to mermaid.js which renders it as SVG.
"""

from fastapi import APIRouter, HTTPException

from api.models import DiagramResponse
from core.llm.architecture import rename_reserved_ids

from core.storage.repo_metadata import get_repo_metadata

router = APIRouter()


@router.get(
    "/diagram",
    response_model=DiagramResponse,
    summary="Generate architecture diagram",
    description="Generate a Mermaid architecture diagram and summary for the indexed repo.",
)
def get_diagram(repo_name: str):
    """
    Returns architecture summary + Mermaid syntax.
    Frontend renders Mermaid string using mermaid.js — no image generation needed.
    """

    cached = get_repo_metadata(repo_name)

    # A failed architecture (AD13) stores the graph with an empty mermaid
    if cached and cached.get("mermaid"):
        print(
            f"[diagram.py] Using cached architecture "
            f"for '{repo_name}'"
        )

        return DiagramResponse(
            status="success",
            repo_name=repo_name,
            summary=cached["summary"],
            mermaid=rename_reserved_ids(cached["mermaid"]),
        )

    # GAP-85: the architecture is built only at ingest, so any cache miss
    # is the same one 404, with no Qdrant call.
    raise HTTPException(
        status_code=404,
        detail=(
            f"No cached architecture found for "
            f"'{repo_name}'. Re-ingest the repository."
        ),
    )