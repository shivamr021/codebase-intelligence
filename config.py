"""
config.py — Single source of truth for all environment variables.

Every other file imports from here.
API keys are NEVER hardcoded anywhere else in the project.

How it works:
- python-dotenv reads your .env file and loads each line into os.environ
- We then read from os.environ into typed Python constants
- If a required key is missing, we fail loudly at startup (not silently mid-request)
"""

import os
from dotenv import load_dotenv

# -----------------------------------------------------------------------
# load_dotenv() reads the .env file in your project root and injects
# each KEY=VALUE pair into the process environment (os.environ).
#
# On Railway, .env doesn't exist — variables are injected by Railway
# directly into os.environ. load_dotenv() does nothing in that case,
# which is exactly correct behaviour. Same code works locally and in prod.
# -----------------------------------------------------------------------
load_dotenv()


# -----------------------------------------------------------------------
# GEMINI_API_KEY
# Used by: core/embeddings/embedder.py, core/llm/client.py
# Get it free at: aistudio.google.com → Get API Key
# -----------------------------------------------------------------------
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

# -----------------------------------------------------------------------
# GITHUB_TOKEN (optional)
# Authenticates GitHub API requests to raise rate limit from 60 to 5,000/hr.
# Get one at: github.com → Settings → Developer settings → Personal access tokens
# Only needed if you re-index repos frequently.
# -----------------------------------------------------------------------
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")

# -----------------------------------------------------------------------
# QDRANT_URL
# The URL of your Qdrant Cloud cluster.
# Format: https://xxxx-xxxx.aws.cloud.qdrant.io
# Found in: Qdrant Cloud dashboard → your cluster → Connection details
# -----------------------------------------------------------------------
QDRANT_URL: str = os.getenv("QDRANT_URL", "")

# -----------------------------------------------------------------------
# QDRANT_API_KEY
# The API key for your Qdrant Cloud cluster.
# Found in: Qdrant Cloud dashboard → your cluster → API Keys
# -----------------------------------------------------------------------
QDRANT_API_KEY: str = os.getenv("QDRANT_API_KEY", "")

# -----------------------------------------------------------------------
# QDRANT_METADATA_COLLECTION
# The collection name for storing repositories metadata
# -----------------------------------------------------------------------
QDRANT_METADATA_COLLECTION = "repo_metadata"

# -----------------------------------------------------------------------
# TMP_DIR (optional)
# Where cloned repos are stored temporarily during processing.
# Set it to a writable folder when the app folder is read-only; the
# cloner creates it on first ingest if it does not exist yet.
# Default: /your-project/tmp/ regardless of where you run the server from.
# -----------------------------------------------------------------------
TMP_DIR: str = os.getenv("TMP_DIR", "").strip() or os.path.join(os.path.dirname(__file__), "tmp")

# -----------------------------------------------------------------------
# MAX_FILES
# Safety limit — prevents enormous repos from taking 10 minutes to index.
# 2000 files covers every test repo (largest, chartjs, has 740 files);
# the old 500 default cut excalidraw (561) and chartjs and lost dev gold files.
# -----------------------------------------------------------------------
MAX_FILES: int = int(os.getenv("MAX_FILES", "2000"))

# Zip safety caps, checked before extracting a downloaded repo archive:
# total uncompressed size (500 MB) and number of entries (50,000).
MAX_ZIP_BYTES: int = int(os.getenv("MAX_ZIP_BYTES", str(500 * 1024 * 1024)))
MAX_ZIP_ENTRIES: int = int(os.getenv("MAX_ZIP_ENTRIES", "50000"))

# Cap on the compressed archive while it streams to disk (F2). 200 MB fits
# the Space's disk and the 300 s deadline; never above the unzipped cap.
MAX_DOWNLOAD_BYTES: int = int(
    os.getenv("MAX_DOWNLOAD_BYTES", str(min(200 * 1024 * 1024, MAX_ZIP_BYTES)))
)

# Total time allowed for downloading one repo archive (seconds). The per-read
# timeout alone never fires on a slow but steady stream (F2).
DOWNLOAD_DEADLINE_SECONDS: int = int(os.getenv("DOWNLOAD_DEADLINE_SECONDS", "300"))

# -----------------------------------------------------------------------
# Model settings (optional, typed by a person into a dashboard)
# An empty value falls back to the default. A value that is not a whole
# number is remembered here and reported by validate_config() at startup,
# so the server fails with the variable's name instead of a bare int() error.
# -----------------------------------------------------------------------
_INVALID_SETTINGS: dict[str, str] = {}


def _str_env(name: str, default: str) -> str:
    return os.getenv(name, "").strip() or default


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        value = 0
    if value <= 0:
        _INVALID_SETTINGS[name] = raw
        return default
    return value


# Groq chat model; llama-3.3-70b-versatile was shut down.
GROQ_MODEL: str = _str_env("GROQ_MODEL", "openai/gpt-oss-120b")

# gpt-oss-120b is a reasoning model: 2048 tokens left architecture replies empty.
GROQ_MAX_TOKENS: int = _int_env("GROQ_MAX_TOKENS", 8192)
# GAP-77: bound each Groq call; the SDK defaults are 600 s and 2 retries.
GROQ_TIMEOUT: int = _int_env("GROQ_TIMEOUT", 60)          # seconds per request
GROQ_MAX_RETRIES: int = _int_env("GROQ_MAX_RETRIES", 1)   # SDK retries on timeout/5xx/429

# FastEmbed model shared by the embedder and the retriever.
EMBEDDING_MODEL: str = _str_env("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")

# Model cache baked into the image at build time; the app never downloads a model (ruling 4).
EMBED_CACHE_DIR: str = _str_env("EMBED_CACHE_DIR", os.path.join(os.path.dirname(__file__), "models"))

# ONNX threads for the embedding model; 2 fits the 2-vCPU Space (AD7).
EMBED_THREADS: int = _int_env("EMBED_THREADS", 2)

# --- Voyage search (lane voyage-search) ---
# Seconds each Qdrant request may take, for all 4 clients (GAP-68); 60 was the hard-coded value.
QDRANT_TIMEOUT: int = _int_env("QDRANT_TIMEOUT", 60)

# Voyage vectors and rerank (ADR 0001). The key is read at first use, so a missing key
# fails the first search or ingest with a clear message, never the import.
VOYAGE_API_KEY: str = os.getenv("VOYAGE_API_KEY", "").strip()
VOYAGE_EMBED_MODEL: str = _str_env("VOYAGE_EMBED_MODEL", "voyage-code-4")
VOYAGE_RERANK_MODEL: str = _str_env("VOYAGE_RERANK_MODEL", "rerank-3")  # lab rerank_r1.py:53
VOYAGE_BASE_URL: str = _str_env("VOYAGE_BASE_URL", "https://ai.mongodb.com/v1")  # lab voyage_v1.py:55
# Voyage tokens this app may spend in all (embed + rerank), kept in Qdrant so a restart keeps the count.
VOYAGE_TOKEN_CAP: int = _int_env("VOYAGE_TOKEN_CAP", 100_000_000)


# -----------------------------------------------------------------------
# STARTUP VALIDATION
# This runs once when the module is first imported (at server startup).
# If any required key is missing, the server refuses to start and prints
# exactly which key is missing. Much better than a confusing error
# 3 requests later when the key is actually needed.
# -----------------------------------------------------------------------
def validate_config() -> None:
    """
    Call this in main.py on startup.
    Raises ValueError immediately if any required env var is missing.
    """
    required = {
        # "GEMINI_API_KEY": GEMINI_API_KEY,
        "GROQ_API_KEY": GROQ_API_KEY,
        "QDRANT_URL": QDRANT_URL,
        "QDRANT_API_KEY": QDRANT_API_KEY,
    }

    missing = [key for key, value in required.items() if not value]

    if missing:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing)}\n"
            f"Add them to your .env file (local) or Railway Variables tab (production)."
        )

    if _INVALID_SETTINGS:
        bad = ", ".join(f"{key}={value!r}" for key, value in _INVALID_SETTINGS.items())
        raise ValueError(f"Invalid environment variables (must be a positive whole number): {bad}")

    # Imported here: both modules read this one, so a top-level import would be circular.
    from core.embeddings.vectors import require_model_cache
    from core.storage import repo_metadata

    require_model_cache()  # a missing baked model fails startup, never downloads (ruling 4)
    try:
        print(f"Qdrant server version {repo_metadata.get_client().info().version}")
    except Exception as e:
        print(f"Qdrant server version unknown: {type(e).__name__}: {e}")