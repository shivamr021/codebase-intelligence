"""tests/test_harden_limits.py — red tests for harden findings F1 F2 F4 F5 F6 F7 (BRIEF-HARDENTESTS). Fakes only at the
outside edge: GitHub (requests.get), Groq, Qdrant, Voyage (harness). New limits are read with getattr inside each test."""
import io, json, multiprocessing, random, re, zipfile  # noqa: E401
from types import SimpleNamespace
import pytest
from test_download_stream import ZIP, Streamed, clone, dirs, files_in, serve, zip_of  # noqa: F401 (dirs: fixture)
from test_stream_ingest import NAME, SHA1, api, documents_sent, repo, stored  # noqa: F401 (api: fixture)
from core.graph import builder
from core.graph.builder import build_dependency_graph, get_graph_stats
from core.graph.renderer import render_graph_html


# --- F1: cycle listing (seam A) ---
def py_repo(tmp_path, imports):  # {"a": ["b"]} -> pkg/a.py holding "import b", as walker.py lists it
    files = []
    for name, targets in imports.items():
        (tmp_path / f"{name}.py").write_text("".join(f"import {t}\n" for t in targets) or "x = 1\n")
        files.append({"path": str(tmp_path / f"{name}.py"), "rel_path": f"pkg/{name}.py", "language": "python", "size": 1})
    return files

def red_nodes(html):  # ids of nodes drawn in the cycle colour #E24B4A (renderer.py:52), sorted
    nodes = json.loads(re.search(r"nodes = new vis\.DataSet\((\[.*?\])\);", html, re.S).group(1))
    return sorted(n["id"] for n in nodes if n["color"] == "#E24B4A")

def test_f1_small_cycles_counted_exactly_and_coloured(tmp_path):
    # F1 middle. a<->b and b<->c: 2 simple cycles, nodes a b c; d only imports a. Break: count = SCC groups (1), or
    # colour set missing c (only one cycle used) or holding d (any node touching a cycle).
    G = build_dependency_graph(py_repo(tmp_path, {"a": ["b"], "b": ["a", "c"], "c": ["b"], "d": ["a"]}))
    assert (get_graph_stats(G)["cycles"], red_nodes(render_graph_html(G))) == (2, ["pkg/a.py", "pkg/b.py", "pkg/c.py"])

@pytest.mark.parametrize("name,text,other", [
    ("a.py", "import a\nimport b\n", "z = 1\n"),
    ("a.js", 'import x from "./a";\nimport y from "./b";\n', "export const z = 1;\n")])
def test_f1_self_import_adds_no_edge(tmp_path, name, text, other):
    # F1 edge, existing code builder.py:418 (python), :446 (js). Break: `target != rel_path` dropped: a self-loop
    # a->a, counted as 1 cycle and drawn red. The a->b edge proves the file was parsed.
    ext = name[1:]
    (tmp_path / name).write_text(text)
    (tmp_path / f"b{ext}").write_text(other)
    lang = {".py": "python", ".js": "javascript"}[ext]
    files = [{"path": str(tmp_path / n), "rel_path": f"pkg/{n}", "language": lang, "size": 1} for n in (name, f"b{ext}")]
    G = build_dependency_graph(files)
    assert (list(G.edges), get_graph_stats(G)["cycles"], red_nodes(render_graph_html(G))) == (
        [(f"pkg/a{ext}", f"pkg/b{ext}")], 0, [])

def graph_run(file_list, conn):  # child process: each entry point's answer, sent as soon as it is ready
    G = build_dependency_graph(file_list)
    conn.send(("build", G.number_of_edges()))
    conn.send(("stats", get_graph_stats(G)["cycles"]))
    conn.send(("render", red_nodes(render_graph_html(G))))

def run_bounded(file_list, seconds=8.0):  # hard timeout (no pytest-timeout installed): a hang is killed, never hangs the suite
    ctx = multiprocessing.get_context("fork")
    recv, send = ctx.Pipe(duplex=False)
    child = ctx.Process(target=graph_run, args=(file_list, send))
    child.start()
    child.join(seconds)
    if child.is_alive():
        child.kill()
        child.join()
    got = {}
    while recv.poll():
        key, value = recv.recv()
        got[key] = value
    return got

def cycle_cap():
    cap = getattr(builder, "CYCLE_COUNT_CAP", None)
    assert cap, "builder.CYCLE_COUNT_CAP (the fixed cap on the stats cycle count) is missing"
    return cap

def test_f1_dense_import_graph_finishes_in_time(tmp_path):
    # F1 bad. 12 modules each importing the other 11 (a barrel-like knot): 132 edges, every node on a cycle.
    # Break: list(nx.simple_cycles) at builder.py:460, :491 or renderer.py:93 walks ~1e8 cycles -> killed at 8 s.
    names = "abcdefghijkl"
    got = run_bounded(py_repo(tmp_path, {n: [m for m in names if m != n] for n in names}))
    assert (got.get("build"), got.get("render")) == (132, [f"pkg/{n}.py" for n in names]), f"done in 8 s: {sorted(got)}"
    assert 0 < got["stats"] <= cycle_cap()

def on_a_cycle(imports):  # independent oracle, no networkx: v is on a cycle iff v reaches itself over 1+ imports
    def back_to_self(v):
        seen, todo = set(), list(imports[v])
        while todo:
            u = todo.pop()
            if u == v:
                return True
            if u not in seen:
                seen.add(u)
                todo += imports[u]
        return False
    return sorted(f"pkg/{v}.py" for v in imports if back_to_self(v))

@pytest.mark.parametrize("seed", range(6))
def test_f1_random_graph_colours_exactly_the_cycle_nodes_in_time(tmp_path, seed):
    # F1 bad, property over size 4-14 (seed sweep) and density 0.5-0.95 (FALLBACK: hypothesis not installed -> seeded
    # draws). Break: a hang on dense draws; colour set other than cycle membership; cycles 0 with a cycle, or over cap.
    rnd = random.Random(seed)
    names = [f"m{i:02}" for i in range(4 + 2 * seed)]
    density = rnd.uniform(0.5, 0.95)
    imports = {n: [m for m in names if m != n and rnd.random() < density] for n in names}
    got, want = run_bounded(py_repo(tmp_path, imports)), on_a_cycle(imports)
    assert got.get("render") == want, f"done in 8 s: {sorted(got)}"
    assert (0 < got["stats"] <= cycle_cap()) if want else got["stats"] == 0


# --- F2: download cap and deadline (seam B; Streamed cuts each piece to chunk_size like requests) ---
CAP = 4000  # MAX_ZIP_BYTES for these tests; the archive holds 6 bytes uncompressed, so only the download can trip it

def sized_zip(size):  # a valid one-file GitHub archive, padded by its zip comment to exactly `size` bytes
    bare = zip_of("repo-abc", {"src/a.py": "x = 1\n"})
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("repo-abc/src/a.py", "x = 1\n")
        zf.comment = b"#" * (size - len(bare))
    assert len(buf.getvalue()) == size
    return buf.getvalue()

@pytest.mark.parametrize("size", [CAP - 1, CAP, CAP + 1, 3 * CAP] + random.Random(4).sample(range(300, 3 * CAP), 3))
def test_f2_archive_over_the_byte_cap_is_cut_mid_stream(dirs, monkeypatch, harness, size):
    # F2 edge + bad, property over archive size (FALLBACK: hypothesis not installed -> 4 literal + 3 seeded sizes).
    # Break: no byte check in the loop (cloner.py:357-359): an over-cap archive clones, every piece pulled; `>=` for
    # `>`: an archive exactly at the cap refused; half file left in TMP_DIR.
    tmp_dir, _ = dirs
    harness.reload("core.ingestion.cloner", env={"MAX_ZIP_BYTES": str(CAP)})
    body, pulled = sized_zip(size), []
    serve(monkeypatch, Streamed(200, [lambda p=body[i:i + 1000]: pulled.append(len(p)) or p for i in range(0, size, 1000)]))
    got = clone()
    if size <= CAP:
        assert got["status"] == "cloned", got["message"]
    else:
        assert (got["status"], files_in(tmp_dir), sum(pulled) <= CAP + 1000) == ("error", [], True), sum(pulled)

@pytest.mark.parametrize("pace,want", [(4, ("error", True, [])), (20, ("cloned", True, None))])
def test_f2_slow_stream_is_cut_at_the_total_deadline(dirs, monkeypatch, harness, pace, want):
    # F2 bad. 10 pieces, each costing deadline/pace s on a fake clock: pace 4 passes the deadline at piece 5, pace 20
    # ends at half of it. Break: only the per-read timeout=60 (cloner.py:333), no total deadline: the slow archive
    # clones after 2.5x the deadline; or a half file left in TMP_DIR.
    import config, time  # noqa: E401
    tmp_dir, _ = dirs
    deadline = getattr(config, "DOWNLOAD_DEADLINE_SECONDS", None)
    assert deadline, "config.DOWNLOAD_DEADLINE_SECONDS (total download deadline) is missing"
    now, pulled = [1000.0], []
    for name in ("monotonic", "time", "perf_counter"):
        monkeypatch.setattr(time, name, lambda: now[0])
    harness.reload("core.ingestion.cloner")  # binds the fake clock even for `from time import monotonic`
    def slow(part):
        def arrive():
            now[0] += deadline / pace
            pulled.append(part)
            return part
        return arrive
    step = -(-len(ZIP) // 10)
    serve(monkeypatch, Streamed(200, [slow(ZIP[i:i + step]) for i in range(0, len(ZIP), step)]))
    got = clone()
    assert (got["status"], len(pulled) <= (5 if pace == 4 else 10), files_in(tmp_dir) if got["status"] == "error"
            else None) == want, len(pulled)


# --- F4: Groq prompt size (seam C; fake Groq server from the harness) ---
def test_f4_2000_paths_give_a_bounded_prompt_that_says_how_many_were_left_out(harness):
    # F4 bad (owner ruling 2026-11-30 over AD7). Break: every path joined into the prompt (architecture.py:69-74):
    # 2,000 lines, about 20k tokens against the 6000 TPM tier; or the cut is silent (no left-out count).
    from core.llm import architecture
    ctx = {"node_count": 0, "edge_count": 0, "entry_points": [], "most_depended_on": [], "largest_modules": [],
           "dependencies": []}
    paths = [f"src/f{i:04d}.py" for i in range(2000)]
    def prompt(n):
        architecture.generate_architecture([], ctx, paths[:n])
        return harness.groq.requests[-1]["messages"][-1]["content"]
    big = prompt(2000)
    listed = sum(p in big for p in paths)
    assert listed < 2000, "all 2000 paths sent to Groq"
    cap = getattr(architecture, "MAX_PROMPT_PATHS", None)
    assert cap and cap < 2000, f"architecture.MAX_PROMPT_PATHS missing or not below 2000: {cap}"
    left = re.compile(rf"(?<![\d,]){2000 - cap:,}(?![\d,])|(?<!\d){2000 - cap}(?!\d)")
    at_cap = prompt(cap)
    assert (listed, bool(left.search(big)), bool(left.search(at_cap)), len(big) - len(at_cap) <= 200) == (
        cap, True, False, True)


# --- F5: Qdrant upsert retry (seam D: POST ingest; Qdrant is the harness store with a refusing upsert) ---
@pytest.mark.parametrize("fails,want", [(1, (200, [100, 100, 50], 4, True)), (99, (500, [100, 100], 4, False))])
def test_f5_upsert_gets_three_attempts_and_never_re_embeds(api, harness, monkeypatch, fails, want):
    # F5 edge (one blip) + bad (lasting failure). Upload group 2 is refused `fails` times with a Qdrant 503.
    # Break: no retry (embedder.py:58-59): the blip fails the run; a 4th attempt or fewer than 3; texts re-embedded
    # per attempt (Voyage sizes past [100, 100, ...]); metadata saved after a lasting failure.
    from qdrant_client.http.exceptions import UnexpectedResponse
    real, calls = harness.store.upsert, []
    def upsert(collection_name, points, **kwargs):
        if collection_name == NAME:
            calls.append(len(points))
            if 2 <= len(calls) <= 1 + fails:
                raise UnexpectedResponse(503, "Service Unavailable", b'{"status": "timeout"}', {})
        return real(collection_name, points, **kwargs)
    monkeypatch.setattr(harness.store, "upsert", upsert)
    api.push(SHA1, repo("abcde", 50))  # 250 chunks -> upload groups 100, 100, 50
    response = api.post()
    assert (response.status_code, [len(b) for b in documents_sent(harness)], len(calls), stored(harness) != {}) == want


# --- F6: Voyage token-limit 400 (seam D: embed path; sizes counted at the fake Voyage server) ---
TOKEN_400 = (400, json.dumps({"detail": "The max allowed tokens per submitted batch is 120000. Your batch has 131072 "
                                        "tokens."}))  # [guess: wording]; the lab rule only needs "token" in detail

def embed(harness, n):  # embed_documents of n texts; each text's vector starts with its position
    from core.embeddings import voyage
    texts = [f"piece number {i}" for i in range(n)]
    for i, t in enumerate(texts):
        harness.voyage.vectors[t] = [float(i)] + [0.0] * 1023
    return [v[0] for v in voyage.embed_documents(texts)]

def sizes(harness):
    return [len(body["input"]) for path, body in harness.voyage.requests if path == "embeddings"]

@pytest.mark.parametrize("n,fails,want", [(100, 1, [100, 50, 50]), (7, 1, [7, 3, 4]), (100, 2, [100, 50, 25, 25, 50])])
def test_f6_token_400_splits_the_group_in_half_and_resends(harness, n, fails, want):
    # F6 bad (lab voyage_v1.py:385-394: half = len // 2, first half first). Break: the 400 stops the run
    # (voyage.py:143-144); a split not in half; halves joined out of order (vectors no longer by position).
    harness.voyage.queue = [TOKEN_400] * fails
    assert (embed(harness, n), sizes(harness)) == ([float(i) for i in range(n)], want)

@pytest.mark.parametrize("n,reply,want", [(1, TOKEN_400, [1]), (2, TOKEN_400, [2, 1]), (3, TOKEN_400, [3, 1]),
                                          (100, (400, '{"detail": "Input type must be document or query"}'), [100])])
def test_f6_lone_text_still_refused_or_other_400_raises_the_clear_error(harness, n, reply, want):
    # F6 bad. Every reply is that 400. Break: no split (sizes stop at [n]); endless split or a resend of a lone text;
    # any 400 split, not only a "token" one; the error swallowed.
    from core.embeddings.voyage import VoyageError
    harness.voyage.queue = [reply] * 10
    with pytest.raises(VoyageError):
        embed(harness, n)
    assert sizes(harness) == want

def test_f6_text_over_60k_tokens_goes_alone(harness):
    # F6 edge, existing code voyage.py:52-58. Harness tokenizer: 1 token per word + 2, so big = 60,003 tokens.
    # Break: the 60,000-token budget dropped (:58 counts texts only): one request of 5 texts.
    from core.embeddings import voyage
    voyage.embed_documents(["a one", "b two", "word " * 60_001, "c three", "d four"])
    assert sizes(harness) == [2, 1, 2]


# --- F7: BM25 cache (seam E: keyword.search on a fake Qdrant scroll source; scroll requests counted per collection) ---
PIECES = {"cart.py": "def cart_total(items): return sum(items)", "mail.py": "def send_mail(to): return to",
          "tax.py": "def tax_rate(cart): return cart"}

class Source:  # Qdrant scroll: every collection holds PIECES, point ids "<collection>-<file>"; one page each
    def __init__(self):
        self.scrolls = {}
    def scroll(self, coll, scroll_filter=None, limit=10, offset=None, with_payload=True, with_vectors=False):
        self.scrolls[coll] = self.scrolls.get(coll, 0) + 1
        return [SimpleNamespace(id=f"{coll}-{f}", payload={"text": t, "file_path": f, "start_line": 1, "end_line": 1,
                                                           "name": f[:-3]}) for f, t in PIECES.items()], None

def bm25_cap():
    from core.retrieval import keyword
    cap = getattr(keyword, "MAX_BM25_INDEXES", None)
    assert cap and cap >= 2, f"keyword.MAX_BM25_INDEXES (indexes kept) missing or below 2: {cap}"
    return keyword, cap

def test_f7_cap_plus_one_collections_evicts_the_least_recently_used():
    # F7 edge. Order: c0..c(cap-1), c0 again, c(cap) -> c1 is least recent; then c0, c1. Break: no eviction
    # (keyword.py:25, :78): c1 never rebuilt; oldest-built (FIFO) evicted: c0 rebuilt; clear-all: c0 rebuilt.
    keyword, cap = bm25_cap()
    src = Source()
    for i in [*range(cap), 0, cap, 0, 1]:
        keyword.search(src, f"c{i}", None, "send mail", 5)
    assert src.scrolls == {**{f"c{i}": 1 for i in range(cap + 1)}, "c1": 2}

def test_f7_evicted_index_is_rebuilt_and_ranks_the_same():
    # F7 bad. "mail total": one hit each in mail.py (7 tokens) and cart.py (8), same idf, shorter wins; tax.py 0.
    # Break: evicted entry served empty or stale, rebuilt from another collection, or never rebuilt (1 scroll).
    keyword, cap = bm25_cap()
    src = Source()
    first = [d for d, _ in keyword.search(src, "c0", None, "mail total", 5)]
    for i in range(1, cap + 1):
        keyword.search(src, f"c{i}", None, "mail total", 5)
    again = [d for d, _ in keyword.search(src, "c0", None, "mail total", 5)]
    assert (first, again, src.scrolls["c0"]) == (["c0-mail.py", "c0-cart.py"], ["c0-mail.py", "c0-cart.py"], 2)
