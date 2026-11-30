"""tests/test_api_gaps.py — voyage-api lane: GAP-51/54/56/66/77/85/87/88 through the public routes.
Fakes only at the outside: Groq via harness.groq (FakeGroq), Qdrant via harness.store (:memory:)."""
from fastapi.testclient import TestClient
from test_reindex import NAME, OLD, FakeGitHub, ingest, seed  # noqa: F401  (ingest is a fixture)

SHA = "abcdef0123456789abcdef0123456789abcdef01"  # 40 hex; its sha8 is "abcdef01"


def chunk(n, i):  # one stored chunk; file a{i}.py, lines i..i
    return {"file_path": f"a{i}.py", "name": n, "text": f"def {n}(): return {i}", "chunk_type": "function",
            "start_line": i, "end_line": i, "language": "python"}


FOUR = [chunk(n, i) for i, n in enumerate(["alpha", "beta", "gamma", "delta"], start=1)]


def client():
    from main import app
    return TestClient(app)


def ask(json):
    return client().post("/api/v1/ask", json={"repo_name": "demo", "question": "Where is alpha?", **json})


def test_ask_requests_default_top_k_chunks(harness, monkeypatch):
    # GAP-51 middle, new. Break: query.py passes a literal top_k=5, so patching DEFAULT_TOP_K to 3 still yields 4 chunks.
    from core.embeddings.embedder import embed_and_store
    import api.routes.query as query
    embed_and_store(FOUR, "demo")
    monkeypatch.setattr(query, "DEFAULT_TOP_K", 3, raising=False)
    r = ask({})
    assert (r.status_code, r.json().get("chunks_used")) == (200, 3)


def test_question_of_2001_chars_is_rejected_with_422_before_the_model(harness):
    # GAP-54 bad, new. Break: no max_length on AskRequest.question -> a huge question is searched and sent to Groq.
    from core.embeddings.embedder import embed_and_store
    embed_and_store(FOUR, "demo")
    r = client().post("/api/v1/ask", json={"repo_name": "demo", "question": "q" * 2001})
    assert (r.status_code, len(harness.groq.requests)) == (422, 0)


def test_question_of_exactly_2000_chars_is_answered(harness):
    # GAP-54 edge, new. Break: limit set off by one (max_length=1999) -> a 2000-char question gets 422.
    from core.embeddings.embedder import embed_and_store
    embed_and_store(FOUR, "demo")
    r = client().post("/api/v1/ask", json={"repo_name": "demo", "question": "q" * 2000})
    assert (r.status_code, len(harness.groq.requests)) == (200, 1)


def test_ask_with_commit_hash_searches_the_versioned_collection(harness):
    # GAP-56 middle, new. Break: /ask searches only `repo_name`, so a pinned ingest in "demo@abcdef01" answers 404.
    from core.embeddings.embedder import embed_and_store
    embed_and_store(FOUR, "demo", commit_hash=SHA, collection_name="demo@abcdef01")
    r = ask({"commit_hash": SHA})
    assert (r.status_code, r.json().get("chunks_used"), len(harness.groq.requests)) == (200, 4, 1)


def test_ask_with_commit_hash_and_no_versioned_collection_falls_back_to_the_filtered_repo(harness):
    # GAP-56 edge, new. Breaks: fallback dropped (always "demo@<sha8>" -> 404 for SHA),
    # or the commit filter dropped on fallback (another commit's hash would get demo's chunks, not 404).
    from core.embeddings.embedder import embed_and_store
    embed_and_store(FOUR, "demo", commit_hash=SHA)
    hit, other = ask({"commit_hash": SHA}), ask({"commit_hash": "0" * 40})
    assert (hit.status_code, hit.json().get("chunks_used"), other.status_code) == (200, 4, 404)


def test_21_graphs_drop_the_least_recently_used_and_both_graph_and_ingest_still_see_it(harness, ingest):
    # GAP-66 edge, new. Breaks: no cap (o--demo stays cached, 21 entries); FIFO not LRU (g1 dropped, read last);
    # graph_ready from `in graph_cache` (fast-path ingest of the dropped o--demo says False though its graph is stored).
    from api.routes.ingest import graph_cache
    from core.storage.repo_metadata import save_repo_metadata
    seed(harness)  # "o--demo": stored chunks + metadata with a 2-node graph, commit OLD
    for i in [1, *range(3, 22)]:
        save_repo_metadata(repo_name=f"g{i}", summary="", mermaid="", graph_stats={"nodes": 1},
                           graph_data={"nodes": [f"g{i}.py"], "edges": []})
    graph_cache.clear()
    c = client()
    for name in ["g1", NAME, *[f"g{i}" for i in range(3, 21)], "g1", "g21"]:  # g1 read again just before the 21st
        assert c.get("/api/v1/graph", params={"repo_name": name}).status_code == 200
    cached = (len(graph_cache), NAME in graph_cache, "g1" in graph_cache)
    fast = ingest(FakeGitHub(OLD)).json()
    again = c.get("/api/v1/graph", params={"repo_name": NAME})
    assert (cached, fast["graph_ready"], again.status_code, again.json()["stats"]) == ((20, False, True), True, 200, {"nodes": 2})


def test_groq_timeout_is_bounded_by_config_and_gives_llm_error_502(harness, monkeypatch):
    # GAP-77 bad, new. Breaks: OpenAI(...) built without timeout/max_retries (SDK defaults 600 s and 2 retries,
    # so a stuck Groq freezes /ask for minutes); or a timeout escapes as a 500 / a 200 answer instead of [LLM Error] 502.
    import importlib, time  # noqa: E401
    import httpx
    from openai import APITimeoutError
    harness.reload(env={"GROQ_TIMEOUT": "7", "GROQ_MAX_RETRIES": "1"})  # config only
    llm = importlib.reload(importlib.import_module("core.llm.client"))
    built = (llm._client.timeout, llm._client.max_retries)  # the real SDK client the module built
    harness.reload("core.llm.client")  # from here the Groq server is the harness fake; teardown reloads it

    def timed_out(**kwargs):
        harness.groq.requests.append(kwargs)
        raise APITimeoutError(request=httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions"))

    monkeypatch.setattr(harness.groq.chat.completions, "create", timed_out)
    monkeypatch.setattr(time, "sleep", lambda s: None)  # client.py's 429 wait must never stall the test
    from core.embeddings.embedder import embed_and_store
    embed_and_store(FOUR, "demo")
    r = ask({})
    assert (built, r.status_code, r.json()["detail"][:11], len(harness.groq.requests)) == ((7.0, 1), 502, "[LLM Error]", 1)


def test_diagram_cache_miss_gives_the_one_reingest_404(harness):
    # GAP-85 bad, new. Break: the existence scroll stays -> a repo with no chunks gets a second, different 404
    # ("No indexed data ... Run /ingest first.") instead of the one "Re-ingest" 404.
    r = client().get("/api/v1/diagram", params={"repo_name": "ghost"})
    assert (r.status_code, r.json()["detail"]) == (404, "No cached architecture found for 'ghost'. Re-ingest the repository.")


def test_diagram_cache_hit_returns_the_stored_diagram_without_the_model(harness):
    # GAP-85 middle, new. Break: removing the dead code also drops the cache-hit return (404),
    # or the hit regenerates via Groq instead of returning what ingest stored.
    from core.storage.repo_metadata import save_repo_metadata
    save_repo_metadata(repo_name="demo", summary="Stored summary.", mermaid="flowchart TD\nA-->B",
                       graph_stats={"nodes": 2}, graph_data={"nodes": ["a.py", "b.py"], "edges": []})
    r = client().get("/api/v1/diagram", params={"repo_name": "demo"})
    body = r.json()
    assert (r.status_code, body.get("summary"), body.get("mermaid"), len(harness.groq.requests)) == \
        (200, "Stored summary.", "flowchart TD\nA-->B", 0)


def test_architecture_keywords_match_whole_path_words_not_substrings():
    # GAP-87 edge, new. Breaks: substring match ("db" inside "feedback" -> 20, not 0); a word match that drops
    # real folders ("db" in app/db -> 0) or plural folders ("routes" -> api only, 20 not 40).
    from core.llm.context_selector import score_file
    got = (score_file("ui/feedback.py"), score_file("app/db/models.py"), score_file("api/routes/query.py"))
    assert got == (0, 20, 40)


def test_long_failure_text_is_logged_whole_by_bugs_and_architecture(harness, monkeypatch, capsys):
    # GAP-88 bad, new. Breaks: bugs.py logs the raw reply cut at [:500], architecture.py the LLM error cut at [:300],
    # so the tail that names the real cause (here "TAIL-BUGS" / "TAIL-ARCH", past char 600) never reaches the log.
    import httpx
    from openai import APIStatusError
    from openai.types.chat import ChatCompletion, ChatCompletionMessage
    from openai.types.chat.chat_completion import Choice
    from core.embeddings.embedder import embed_and_store
    from core.llm.architecture import ARCHITECTURE_FAILED, generate_architecture
    bad_json = "[{oops " + "z" * 600 + " TAIL-BUGS}]"

    def broken_json_reply(**kwargs):
        harness.groq.requests.append(kwargs)
        msg = ChatCompletionMessage(role="assistant", content=bad_json)
        return ChatCompletion(id="c1", object="chat.completion", created=0, model=kwargs["model"],
                              choices=[Choice(index=0, finish_reason="stop", message=msg)])

    monkeypatch.setattr(harness.groq.chat.completions, "create", broken_json_reply)
    embed_and_store(FOUR, "demo")
    bugs = client().get("/api/v1/bugs", params={"repo_name": "demo"})

    def server_error(**kwargs):
        harness.groq.requests.append(kwargs)
        req = httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")
        raise APIStatusError("upstream " + "y" * 600 + " TAIL-ARCH", response=httpx.Response(500, request=req), body=None)

    monkeypatch.setattr(harness.groq.chat.completions, "create", server_error)
    ctx = {"node_count": 1, "edge_count": 0, "entry_points": [], "most_depended_on": [], "largest_modules": [],
           "dependencies": []}
    arch = generate_architecture(FOUR, ctx, file_paths=["a1.py"])
    out = capsys.readouterr().out
    assert (bugs.status_code, arch[0] == ARCHITECTURE_FAILED, bad_json in out, "TAIL-ARCH" in out,
            len(harness.groq.requests)) == (502, True, True, True, 2)
