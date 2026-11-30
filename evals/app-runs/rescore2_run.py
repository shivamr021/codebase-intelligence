"""Rescore2 (BRIEF-RESCORE2.md): copy of full_run.py; changed only: app path -> app-c0ddafa (default MAX_FILES 2000),
repos -> chartjs + excalidraw, VOYAGE_TOKEN_CAP=3500000, question counts per repo per set logged at start.
Runs the app's own code from `git archive c0ddafa` (viva-check/app-c0ddafa) as the API routes call it:
  ingest (api/routes/ingest.py full-index path): walk_repo -> chunk_files -> track_largest -> headed_windows
      -> embed_and_store(stream, collection, commit_hash=None, collection_name=collection)
  ask (api/routes/query.py:74-81, no commit -> _ask_target gives (None, None)):
      retrieve_chunks(query, repo_name, top_k=DEFAULT_TOP_K, commit_hash=None, collection_name=None)
Every app Qdrant client (embedder._qdrant, retriever._qdrant, repo_metadata._client, check._qdrant not imported)
is one in-process QdrantClient(":memory:"), so one app Voyage token ledger covers all 5 repos and starts at 0.
Network: an audit hook allows only the host of config.VOYAGE_BASE_URL (and the IPs it resolved to);
every other socket event is refused and counted. VOYAGE_TOKEN_CAP=7500000 is set before config is imported.
The key is read from the key file into the process env only; it is never printed, logged or written.
"Files found" is a free uncapped walk (walker.MAX_FILES raised for that one call only, then restored to the
deployed value); the indexed walk uses the deployed MAX_FILES.
Usage: full_run.py OUTDIR   (OUTDIR must not exist)"""
import json
import os
import socket
import sys
import time
import traceback

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app-c0ddafa")
DATA = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data"
MODEL_CACHE = os.path.join(DATA, "models")  # lab pinned bge cache; windows.count_tokens reads its tokenizer.json
BY_SET = os.path.join(HERE, "..", "base", "records-by-set.json")
KEY_PATH = "/home/anshu0312/.config/voyage/api_key"
REPOS = ("chartjs", "excalidraw")
SETS = ("dev", "heldout", "github", "r10")
CAP = 3_500_000
NET = {"allowed_host": None, "allowed_ips": set(), "allowed": 0, "refused": 0, "resolved": 0, "refused_log": []}
_real_getaddrinfo = socket.getaddrinfo


def _getaddrinfo(host, *args, **kwargs):
    res = _real_getaddrinfo(host, *args, **kwargs)  # the audit hook below refuses any other host first
    if host == NET["allowed_host"]:
        NET["allowed_ips"].update(r[4][0] for r in res)
    return res


def _refuse(what):
    NET["refused"] += 1
    NET["refused_log"].append(what[:200])
    raise OSError(f"network refused: {what[:120]}")


def _hook(event, args):
    if event == "socket.getaddrinfo":
        if args[0] == NET["allowed_host"]:
            NET["resolved"] += 1
            return
        _refuse(f"{event} {args[0]!r}")
    elif event == "socket.gethostbyname" or event == "socket.gethostbyaddr":
        _refuse(f"{event} {args!r}")
    elif event == "socket.connect":
        addr = args[1]
        if isinstance(addr, tuple) and addr and addr[0] in NET["allowed_ips"]:
            NET["allowed"] += 1
            return
        _refuse(f"{event} {addr!r}")


def log(fh, msg):
    print(msg, flush=True)
    fh.write(msg + "\n")
    fh.flush()


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"BLOCKED out exists {out}")
    os.makedirs(out)
    fh = open(os.path.join(out, "run.log"), "w")
    for k in ("MAX_FILES", "VOYAGE_BASE_URL", "VOYAGE_EMBED_MODEL", "VOYAGE_RERANK_MODEL", "HTTPS_PROXY", "https_proxy",
              "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        os.environ.pop(k, None)
    os.environ.update(QDRANT_URL="", QDRANT_API_KEY="", HF_HUB_OFFLINE="1", VOYAGE_TOKEN_CAP=str(CAP),
                      EMBED_CACHE_DIR=MODEL_CACHE, TMP_DIR=os.path.join(out, "tmp"))
    with open(KEY_PATH) as kf:
        os.environ["VOYAGE_API_KEY"] = kf.read().strip()  # never printed
    sys.path.insert(0, APP)
    import config
    from urllib.parse import urlparse
    NET["allowed_host"] = urlparse(config.VOYAGE_BASE_URL).hostname
    socket.getaddrinfo = _getaddrinfo
    sys.addaudithook(_hook)
    from qdrant_client import QdrantClient
    from core.ingestion import walker
    from core.ingestion.walker import walk_repo
    from core.ingestion.chunker import chunk_files
    from core.ingestion.windows import headed_windows
    from core.llm.context_selector import track_largest
    from core.embeddings import embedder, voyage
    from core.retrieval import retriever
    from core.storage import repo_metadata
    for mod in (config, walker, embedder, retriever, repo_metadata, voyage):
        assert os.path.realpath(mod.__file__).startswith(os.path.realpath(APP)), mod.__file__
    assert config.VOYAGE_TOKEN_CAP == CAP, config.VOYAGE_TOKEN_CAP
    assert config.QDRANT_URL == "" and config.VOYAGE_API_KEY, "env not as set"
    deployed_max = walker.MAX_FILES
    assert deployed_max == config.MAX_FILES == 2000, (deployed_max, config.MAX_FILES)
    client = QdrantClient(":memory:")
    embedder._qdrant = retriever._qdrant = repo_metadata._client = client
    assert embedder.get_client() is retriever.get_client() is repo_metadata.get_client() is client
    start_tokens = repo_metadata.read_voyage_tokens()
    log(fh, f"app c0ddafa base_url_host={NET['allowed_host']} cap={config.VOYAGE_TOKEN_CAP} "
            f"embed={config.VOYAGE_EMBED_MODEL} rerank={config.VOYAGE_RERANK_MODEL} MAX_FILES={config.MAX_FILES} "
            f"app_ledger_start={start_tokens}")
    by_set = json.load(open(BY_SET))
    all_records = [dict(r, set=s) for s in SETS for r in by_set[s] if r["repo"] in REPOS]
    facts = {"app_commit": "c0ddafa", "repos": {}, "cap": config.VOYAGE_TOKEN_CAP,
             "embed_model": config.VOYAGE_EMBED_MODEL, "rerank_model": config.VOYAGE_RERANK_MODEL,
             "max_files": config.MAX_FILES, "app_ledger_start": start_tokens,
             "questions": {s: sum(r["set"] == s for r in all_records) for s in SETS}}
    for repo in REPOS:
        log(fh, f"QUESTIONS {repo} " + " ".join(
            f"{s}={sum(r['repo'] == repo and r['set'] == s for r in all_records)}" for s in SETS))
    ranked, status, err = {}, "ok", None
    try:
        for repo in REPOS:
            rf = facts["repos"][repo] = {"status": "started", "ledger_before": repo_metadata.read_voyage_tokens()}
            records = [r for r in all_records if r["repo"] == repo]
            t0 = time.time()
            walker.MAX_FILES = 10 ** 9  # free uncapped walk, only to count files found
            try:
                found = len(walk_repo(os.path.join(DATA, repo)))
            finally:
                walker.MAX_FILES = deployed_max
            files = walk_repo(os.path.join(DATA, repo))
            largest, pieces = {}, []

            def counted(stream):
                for p in stream:
                    pieces.append(p["file_path"])
                    yield p
            stream = counted(headed_windows(track_largest(chunk_files(files), largest), files))
            res = embedder.embed_and_store(stream, repo, commit_hash=None, collection_name=repo)
            after_ingest = repo_metadata.read_voyage_tokens()
            stored = embedder.count_points(repo)
            rf.update(files_found=found, files_walked=len(files), files_with_pieces=len(set(pieces)),
                      pieces=len(pieces), stored_points=stored, embed_status=res["status"],
                      embed_message=res.get("message"), ingest_tokens=after_ingest - rf["ledger_before"],
                      ingest_seconds=round(time.time() - t0, 1), questions=len(records))
            log(fh, f"[{repo}] files found {found} walked(indexed) {len(files)} with_pieces {len(set(pieces))} "
                    f"pieces {len(pieces)} stored {stored} status {res['status']} ingest_tokens "
                    f"{rf['ingest_tokens']} {res.get('message') or ''}")
            if res["status"] != "success":
                raise RuntimeError(f"embed_and_store {repo}: {res.get('message')}")
            t1 = time.time()
            for r in records:
                got = retriever.retrieve_chunks(query=r["question"], repo_name=repo, top_k=retriever.DEFAULT_TOP_K,
                                                commit_hash=None, collection_name=None)
                ranked[r["id"]] = [{"repo": repo, "file": c["file_path"], "name": c["name"],
                                    "start_line": c["start_line"], "end_line": c["end_line"],
                                    "chunk_type": c["chunk_type"], "score": c["score"], "text": c["text"]}
                                   for c in got]
                rf["answered"] = rf.get("answered", 0) + 1
            rf["query_seconds"] = round(time.time() - t1, 1)
            rf["ledger_after"] = repo_metadata.read_voyage_tokens()
            rf["tokens"] = rf["ledger_after"] - rf["ledger_before"]
            rf["status"] = "ok"
            log(fh, f"[{repo}] done answered {rf.get('answered', 0)}/{len(records)} repo_tokens {rf['tokens']} "
                    f"APP_LEDGER running_total={rf['ledger_after']}")
    except BaseException as e:  # partial run: record and stop, never retry
        status, err = "failed", f"{type(e).__name__}: {getattr(e, 'detail', e)}"
        log(fh, "FAILED " + err)
        fh.write(traceback.format_exc())
        for repo, rf in facts["repos"].items():  # tokens spent so far by the repo that failed
            if rf["status"] != "ok":
                rf["ledger_after"] = repo_metadata.read_voyage_tokens()
                rf["tokens"] = rf["ledger_after"] - rf["ledger_before"]
                rf["status"] = "failed"
                log(fh, f"[{repo}] FAILED partial repo_tokens {rf['tokens']} answered {rf.get('answered', 0)}")
    total = repo_metadata.read_voyage_tokens()
    facts.update(status=status, error=err, app_ledger_tokens=total, answered=len(ranked),
                 network={"allowed": NET["allowed"], "refused": NET["refused"], "resolved": NET["resolved"],
                          "refused_log": NET["refused_log"]})
    with open(os.path.join(out, "ranked.json"), "x") as f:
        json.dump({"facts": facts, "records": {r["id"]: r["set"] for r in all_records}, "ranked": ranked}, f)
    with open(os.path.join(out, "app-ledger.json"), "x") as f:
        json.dump({"app_ledger_tokens": total,
                   "per_repo": {k: v.get("tokens") for k, v in facts["repos"].items()}}, f)
    code = 0 if status == "ok" and NET["refused"] == 0 else 1
    log(fh, f"APP_LEDGER tokens={total} answered={len(ranked)}/{len(all_records)}")
    log(fh, f"exit={code}")
    log(fh, f"NETWORK allowed={NET['allowed']} refused={NET['refused']}")
    fh.close()
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
