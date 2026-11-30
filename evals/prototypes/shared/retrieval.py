"""P4 round 4: does splitting help search find the right code?

One shared retrieval step for all 4 arms. Runs in p4-chunking/.venv-app (the app's
pins + rich). It embeds every arm's chunks with the app's own vector functions
(core/embeddings/vectors.py), keys them with the app's own point ID
(core/embeddings/embedder.py:_chunk_id, so a repeated ID overwrites as the app's
upsert does), searches one index per repo, and scores hit@1, hit@5 and MRR@10.
A hit is exact: a retrieved chunk from the answer's file whose lines overlap the
answer lines. No AI judge.

The splitter arms import only the pure helpers here (no app, no numpy at import).
Run from p4-chunking/, see README.md "Round 4".
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
APP_ROOT = "/home/anshu0312/worktrees/codebase-intelligence"
LIMIT = 512  # BAAI/bge-small-en-v1.5 window, 2 special tokens included (fastembed truncation)


def _count(lines, first, last, count_tokens):
    return count_tokens("\n".join(lines[first - 1:last]))


def span_position(lines, unit_start, span_start, span_end, count_tokens, limit=LIMIT):
    """Where an answer span sits against the app's truncation of its unit.

    "inside": the unit's lines through the span's end fit the limit, so today's
    single chunk embeds the whole span. "past": the lines before the span already
    fill the limit, so today's embedding holds none of it. Else "crossing"."""
    if _count(lines, unit_start, span_end, count_tokens) <= limit:
        return "inside"
    if _count(lines, unit_start, span_start - 1, count_tokens) >= limit:
        return "past"
    return "crossing"


def pick_units(units, language, n, seed, limit=LIMIT):
    """n units of one language over the limit, seeded, taking turns over repos
    (sorted by name) so no repo crowds out another; a repo that runs out is skipped."""
    import random
    rng = random.Random(seed)
    by_repo = {}
    for u in units:
        if u["language"] == language and u["tokens"] > limit:
            by_repo.setdefault(u["repo"], []).append(u)
    queues = []
    for repo in sorted(by_repo):
        pool = list(by_repo[repo])
        rng.shuffle(pool)
        queues.append(pool)
    picks = []
    while len(picks) < n and any(queues):
        for queue in queues:
            if queue and len(picks) < n:
                picks.append(queue.pop())
    return picks


# ---------------------------------------------------------------------------
# Corpus: the round-3 unit lists, one per repo (shared/units.py at the app commit).
# ---------------------------------------------------------------------------
R4_REPOS = ("requests", "flask", "chartjs", "zod", "excalidraw")
LANGUAGES = ("python", "javascript", "typescript", "tsx")
TOKENIZER = os.path.join(DATA, "tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55", "tokenizer.json")
# Round-3 unit lists were built at app 5667733587d5. The app moved to 8626c8b64d69 (TSX grammar
# fix, the same change units.py mirrored); units.py at 8626c8b64d69 gives equal unit lists for all
# 5 repos, and the baseline writer re-checks this on every run (baseline_chunks).
UNITS_APP_COMMIT = "5667733587d5"
SEED = 20261119
PER_LANGUAGE = 20


class WrongCommit(ValueError):
    """A unit list built at another app commit than the one being measured (as scorer.WrongCommit;
    scorer.py itself cannot load in .venv-app: its tree-sitter API is newer than the app's pin)."""


def app_head():
    import subprocess
    return subprocess.run(["git", "-C", APP_ROOT, "rev-parse", "--short=12", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()


def load_repo_units(data_dir, app_commit=None):
    """[(repo, data)] in R4_REPOS order; a unit list from another app commit raises."""
    app_commit = app_commit or UNITS_APP_COMMIT
    out = []
    for repo in R4_REPOS:
        with open(os.path.join(data_dir, f"units-{repo}.json")) as fh:
            data = json.load(fh)
        if data["app_commit"] != app_commit:
            raise WrongCommit(f"units-{repo}.json was built at app {data['app_commit']}, not {app_commit}")
        out.append((repo, data))
    return out


def apply_names(repo_units, names_doc):
    """Round 6 step 6a: each unit takes its saved name (`name`) and keeps the app's (`app_name`).
    The names file must list the same units in the same order, else GateFail."""
    out = []
    for repo, data in repo_units:
        rows = names_doc["repos"][repo]["units"]
        units = data["units"]
        if [r[:4] for r in rows] != [[u["file"], u["start_line"], u["end_line"], u["name"]] for u in units]:
            raise GateFail(f"the names file lists other units than units-{repo}.json")
        out.append((repo, dict(data, units=[dict(u, name=r[4], app_name=u["name"]) for u, r in zip(units, rows)])))
    return out


def read_source(data_dir, repo, file):
    with open(os.path.join(data_dir, repo, file), encoding="utf-8", errors="replace") as fh:  # as chunker.py:439
        return fh.read()


def pick_all(data_dir, app_commit=UNITS_APP_COMMIT, seed=SEED):
    """The 80 query units: 20 per language, half asked inside the first 512 tokens, half past."""
    import random
    pool = [dict(u, repo=repo) for repo, data in load_repo_units(data_dir, app_commit) for u in data["units"]]
    out = []
    for language in LANGUAGES:
        picks = pick_units(pool, language, PER_LANGUAGE, seed)
        positions = ["inside"] * (PER_LANGUAGE // 2) + ["past"] * (PER_LANGUAGE // 2)
        random.Random(f"{seed}:{language}").shuffle(positions)
        out += [dict(u, position=p) for u, p in zip(picks, positions)]
    return out


# ---------------------------------------------------------------------------
# The exact hit rule and the scores. No AI judge.
# ---------------------------------------------------------------------------
def is_hit(chunk, query):
    """The answer's repo and file, and a line range that overlaps the answer span."""
    return (chunk["repo"] == query["repo"] and chunk["file"] == query["file"]
            and chunk["start_line"] <= query["end_line"] and chunk["end_line"] >= query["start_line"])


CUT_MARKER = "\n... [truncated]"  # what the app appends after its 3000-character cut (chunker.py:267)


def read_end_line(chunk, content_offsets, limit=LIMIT):
    """Round 5: the last file line of a chunk the model reads. The embedder keeps the first
    limit - 2 content tokens (2 specials); the line holding the last kept token's last
    character is the last line read, even when it is read only in part."""
    text = chunk["text"]
    body = len(text) - len(CUT_MARKER) if text.endswith(CUT_MARKER) else len(text)
    kept = content_offsets(text)[:limit - 2]
    if body == len(text) and len(kept) == len(content_offsets(text)):
        return chunk["end_line"]
    last = min(kept[-1][1], body)  # the marker is not a file line
    header = text.startswith(name_header(chunk["file"], chunk["name"]) + "\n")  # nor is the +name header
    return chunk["start_line"] + text.count("\n", 0, last - 1) - header


TOKENIZER_SHA256 = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"  # round 3 bytes


def pinned_tokenizer():
    """The model's own tokenizer.json (round 3 sha256), truncation and padding off."""
    from tokenizers import Tokenizer
    if sha256_file(TOKENIZER) != TOKENIZER_SHA256:
        raise GateFail(f"tokenizer is not the pinned one: {TOKENIZER}")
    tok = Tokenizer.from_file(TOKENIZER)
    tok.no_truncation()
    tok.no_padding()
    return tok


def pinned_offsets():
    """Text -> character offsets of its content tokens (specials dropped), all of them."""
    tok = pinned_tokenizer()

    def offsets(text):
        enc = tok.encode(text)
        return [o for o, special in zip(enc.offsets, enc.special_tokens_mask) if not special]
    return offsets


def strict_hit(chunk, query):
    """The round-4 hit rule over the lines the model read (start_line .. read_end_line)."""
    return is_hit(dict(chunk, end_line=chunk["read_end_line"]), query)


TOP_K = 10  # MRR@10; hit@1 and hit@5 read the same ranking


def first_hit_rank(query, ranked, k=TOP_K, hit=is_hit):
    """1-based rank of the first hit in the top k, or None. Later hits never count again."""
    for rank, c in enumerate(ranked[:k], start=1):
        if hit(c, query):
            return rank
    return None


def in_top5(rank):
    return rank is not None and rank <= 5


def truncation_class(queries, ranked):
    """Query ids missed by the strict rule at hit@5 but hit by the lenient one: the answer
    sat in a returned chunk's lines, past what the model read."""
    return [q["id"] for q in queries if in_top5(first_hit_rank(q, ranked[q["id"]]))
            and not in_top5(first_hit_rank(q, ranked[q["id"]], hit=strict_hit))]


def score_queries(queries, ranked, hit=is_hit):
    """{language: {"inside" | "past" | "all": {n, hit1, hit5, mrr}}} from {query id: ranked chunks}."""
    out = {}
    for query in queries:
        rank = first_hit_rank(query, ranked[query["id"]], hit=hit)
        for position in (query["position"], "all"):
            cell = out.setdefault(query["language"], {}).setdefault(position, {"n": 0, "hit1": 0, "hit5": 0, "rr": 0.0})
            cell["n"] += 1
            cell["hit1"] += rank == 1
            cell["hit5"] += rank is not None and rank <= 5
            cell["rr"] += 1 / rank if rank else 0.0
    for cells in out.values():
        for cell in cells.values():
            cell["mrr"] = round(cell.pop("rr") / cell["n"], 5)
    return out


# ---------------------------------------------------------------------------
# One index per repo, as the app keeps one collection per repo.
# ---------------------------------------------------------------------------
def _app_path():
    """App modules on sys.path; MAX_FILES set first, since config.py reads it once at import (units.py:31)."""
    os.environ["MAX_FILES"] = "5000"
    os.environ["EMBED_CACHE_DIR"] = os.path.join(DATA, "models")  # pinned model (config.py reads it once)
    if APP_ROOT not in sys.path:
        sys.path.insert(0, APP_ROOT)


NETWORK_CALLS = []


def no_network():
    """Record and refuse every socket connect or name lookup in this process (audit hook)."""
    def hook(event, args):
        if event in ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname"):
            NETWORK_CALLS.append(f"{event} {args[1] if event == 'socket.connect' else args[0]}")
            raise OSError(f"network refused in a measured run: {event}")
    sys.addaudithook(hook)


_APP_CHUNK_ID = []
# The "app ID" measured here is the old key md5(repo:file:name:start:commit), embedder.py:83 at
# 8626c8b64d69. The app moved to 85d985a596b2 (QAD17 key) during round 5; owner go 2026-11-19:
# keep measuring the old key, read from that commit, never from the live worktree.
APP_ID_COMMIT = "8626c8b64d69"


def _app_chunk_id():
    """The app's own _chunk_id function (embedder.py:64-84 at APP_ID_COMMIT), compiled from the
    app's source alone: importing embedder.py would build its QdrantClient (embedder.py:30),
    whose version check is a network call."""
    if not _APP_CHUNK_ID:
        import ast
        import hashlib as md5_module
        import subprocess
        path = f"{APP_ID_COMMIT}:core/embeddings/embedder.py"
        source = subprocess.run(["git", "-C", APP_ROOT, "show", path], capture_output=True, text=True, check=True).stdout
        tree = ast.parse(source, path)
        fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_chunk_id"]
        space = {"hashlib": md5_module}
        exec(compile(ast.Module(body=fn, type_ignores=[]), path, "exec"), space)
        _APP_CHUNK_ID.append(space["_chunk_id"])
    return _APP_CHUNK_ID[0]


def chunk_id(repo, chunk):
    """The app's own point ID (embedder.py:64-84), commit None as a full index of HEAD."""
    return _app_chunk_id()(repo, chunk["file"], chunk["name"], chunk["start_line"], None)


def fixed_chunk_id(repo, chunk, commit=None):
    """Round 5: the QAD17 collision-free point ID; `text` is the chunk text as indexed."""
    text_sum = hashlib.sha256(chunk["text"].encode()).hexdigest()[:16]
    raw = (f"{repo}:{chunk['file']}:{chunk['name']}:{chunk['start_line']}:{chunk['end_line']}:"
           f"{text_sum}:{commit or 'HEAD'}")
    return hashlib.md5(raw.encode()).hexdigest()


class RepoIndex:
    """Every chunk of one repo, keyed by a point ID (the app's by default): a repeated ID
    replaces the earlier point, as Qdrant's upsert does (embedder.py:53). Exact cosine search."""

    def __init__(self, repo, chunks, embed, key=chunk_id):
        points, self.merged, self.lost = {}, 0, 0
        for c in chunks:
            k = key(repo, c)
            if k in points:  # a repeat: the same text is a harmless dedupe, other text is a loss
                same = points[k]["text"] == c["text"]
                self.merged, self.lost = self.merged + same, self.lost + (not same)
            points[k] = dict(c, id=k)  # dict keeps the first slot, holds the last value
        self.chunks = list(points.values())
        self.stored, self.overwritten = len(self.chunks), len(chunks) - len(points)
        if embed is None:  # keyword arm: the same points, no vectors
            return
        import numpy as np
        vecs = np.array(embed([c["text"] for c in self.chunks]), dtype=np.float64)
        self.vecs = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)

    def search(self, query_vec, k=TOP_K):
        """Top k chunks by cosine; ties keep upload order (stable sort)."""
        import numpy as np
        q = np.asarray(query_vec, dtype=np.float64)
        scores = self.vecs @ (q / np.linalg.norm(q))
        order = np.argsort(-scores, kind="stable")[:k]
        return [self.chunks[i] for i in order]


def attach_read_end(ranked, chunks, content_offsets, limit=LIMIT):
    """{query id: saved ranked entries} -> the same entries plus read_end_line, read from the
    text of the chunk the app ID kept (the last write, as RepoIndex and Qdrant's upsert)."""
    stored = {}
    for c in chunks:
        stored[chunk_id(c["repo"], c)] = c
    memo = {}
    out = {}
    for qid, entries in ranked.items():
        rows = []
        for e in entries:
            key = chunk_id(e["repo"], e)
            if key not in memo:
                memo[key] = read_end_line(stored[key], content_offsets, limit)
            rows.append(dict(e, read_end_line=memo[key]))
        out[qid] = rows
    return out


# ---------------------------------------------------------------------------
# Gates, checked before every run: frozen queries, the same units in every arm.
# ---------------------------------------------------------------------------
class GateFail(RuntimeError):
    """An input differs from the frozen one; nothing is scored."""


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def check_queries(path, sums_file):
    """sha256 of queries.json must equal the one recorded when it was frozen."""
    with open(sums_file) as fh:
        frozen = fh.read().split()[0]
    got = sha256_file(path)
    if got != frozen:
        raise GateFail(f"{os.path.basename(path)} changed since it was frozen: sha256 {got} != {frozen}")
    return got


R4_QUERIES_SHA256 = "3b18c8cfcfac080516eb94a731b7ceaf6da54987c9b8d9aee6276bb38f0422d6"  # P4-r4-retrieval.md:29


def check_r5_queries(path, r4_path, sums_file, r4_sha=R4_QUERIES_SHA256):
    """queries-r5.json must match its frozen sum, and its first queries must be round 4's, unchanged."""
    got = check_queries(path, sums_file)
    if sha256_file(r4_path) != r4_sha:
        raise GateFail(f"queries.json is not round 4's frozen file: sha256 {sha256_file(r4_path)} != {r4_sha}")
    old = load_json(r4_path)["queries"]
    if load_json(path)["queries"][:len(old)] != old:
        raise GateFail("queries-r5.json does not hold round 4's queries unchanged")
    return got


def units_fingerprint(repo_units):
    """sha256 over every unit's repo, file, name, lines and token count, in list order."""
    rows = [[repo, u["file"], u.get("app_name", u["name"]), u["start_line"], u["end_line"], u["tokens"]]
            for repo, data in repo_units for u in data["units"]]
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()


def check_units(docs, expected):
    """Every arm's chunk file must come from the same unit lists as the others."""
    for doc in docs:
        if doc["units_sha256"] != expected:
            raise GateFail(f"arm {doc['arm']} saw other units: sha256 {doc['units_sha256']} != {expected}")


# ---------------------------------------------------------------------------
# Arm chunk files: written once per arm, from that arm's own venv (main.py --r4-chunks).
# A unit at or under the limit is stored as the app stores it today ("text": None, the
# baseline's app text is used); a unit over the limit is cut by the arm's splitter.
# ---------------------------------------------------------------------------
def name_header(file, name):
    """The one line arm 3 puts before every window after the first."""
    return f"{file} :: {name}"


def rerank_text(c):
    """Step 6r1: the reranker's input, the piece's text with its file and name header put first
    when the text does not already start with it."""
    head = name_header(c["file"], c["name"]) + "\n"
    return c["text"] if c["text"].startswith(head) else head + c["text"]


def renamed(u):
    """Round 6: the app called the unit anonymous and step 6a gave it a name."""
    return u.get("app_name") == "anonymous" and u["name"] != "anonymous"


def build_arm(arm, repo_units, read, factory, count_tokens, header=False, limit=LIMIT, header_all=False):
    """header: the name header on windows 2+. header_all (step 6a-all): also on window 1 and on
    units at or under the limit, for renamed units only (their text gets it in resolve_texts)."""
    import time
    t0, chunks, splitters = time.time(), [], {}
    for repo, data in repo_units:
        for u in data["units"]:
            base = {"repo": repo, "file": u["file"], "name": u["name"], "language": u["language"],
                    "unit_start": u["start_line"]}
            if "app_name" in u:  # round 6: a renamed unit keeps the app's name for every gate and hit rule
                base["app_name"] = u["app_name"]
            every = header_all and renamed(u)
            if u["tokens"] <= limit:
                chunks.append(dict(base, start_line=u["start_line"], end_line=u["end_line"], text=None,
                                   **({"name_header": True} if every else {})))
                continue
            if u["language"] not in splitters:
                splitters[u["language"]] = factory(count_tokens, 0, u["language"])
            windows = splitters[u["language"]](read(repo, u["file"]), u["start_line"], u["end_line"], limit)
            for i, (start, end, text) in enumerate(windows):
                if header and (i > 0 or every):
                    text = name_header(u["file"], u["name"]) + "\n" + text
                chunks.append(dict(base, start_line=start, end_line=end, text=text))
    return {"arm": arm, "units_sha256": units_fingerprint(repo_units),
            "app_head": app_head(), "units": sum(len(d["units"]) for _, d in repo_units), "chunks": chunks,
            "seconds": round(time.time() - t0, 2)}


def baseline_chunks(repo, repo_dir, units_data):
    """Arm 1: the app's own chunk text for every unit (chunker.py:251-265, the 3000-character cut
    included), read through the app's walker and chunker as units.py does. The units the app
    emits now must equal the stored list, else the app changed under the round-3 lists."""
    _app_path()
    import units as lab_units
    walker, chunker = lab_units.load_app(lab_units.DEFAULT_MAX_FILES)
    app = []
    for info in walker.walk_repo(repo_dir):
        with open(info["path"], encoding="utf-8", errors="replace") as fh:
            source = fh.read()
        if not source.strip():
            continue
        language = "tsx" if info["rel_path"].endswith(".tsx") else info["language"]
        app += [dict(c, file=c["file_path"]) for c in chunker._chunk_by_ast(source, language, info["rel_path"])]
    app.sort(key=lambda c: (c["file"], c["start_line"], -c["end_line"], c["name"]))  # units.py:97
    key = lambda u: (u["file"], u["name"], u["start_line"], u["end_line"])  # noqa: E731
    if [key(c) for c in app] != [key(u) for u in units_data["units"]]:
        raise GateFail(f"{repo}: the app's units now differ from units-{repo}.json")
    return [{"repo": repo, "file": c["file"], "name": c["name"], "language": c["language"],
             "unit_start": c["start_line"], "start_line": c["start_line"], "end_line": c["end_line"], "text": c["text"]} for c in app]


# ---------------------------------------------------------------------------
# One measured run of one arm (.venv-app): gates, embed with the app, search, score.
# ---------------------------------------------------------------------------
ARMS = ("baseline", "line-windows", "line-windows+name", "text-splitter-snapped")
MODEL_DIR = os.path.join(DATA, "models")
MODEL_REV = "aa8f8b060edb00e03bfdd08813a2949946c8ba55"  # Qdrant/bge-small-en-v1.5-onnx-Q, as the tokenizer
MODEL_SHA256 = "51f1bd0addd6e859e42c2c8021a5e5461385bb676a649f4b269aa445449f2431"  # model_optimized.onnx
MODEL_FILE = os.path.join(MODEL_DIR, "models--Qdrant--bge-small-en-v1.5-onnx-Q", "snapshots", MODEL_REV,
                          "model_optimized.onnx")


def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def write_baseline(data_dir=DATA):
    """shared/data/r4-chunks-baseline.json: the app's own chunks of every unit."""
    import time
    no_network()
    t0, repo_units = time.time(), load_repo_units(data_dir)
    chunks = [c for repo, data in repo_units for c in baseline_chunks(repo, os.path.join(data_dir, repo), data)]
    doc = {"arm": "baseline", "units_sha256": units_fingerprint(repo_units),
           "app_head": app_head(), "units": sum(len(d["units"]) for _, d in repo_units), "chunks": chunks, "seconds": round(time.time() - t0, 2)}
    if NETWORK_CALLS:
        raise GateFail(f"network calls while chunking: {NETWORK_CALLS}")
    with open(os.path.join(data_dir, "r4-chunks-baseline.json"), "w") as fh:
        json.dump(doc, fh)
    print(f"baseline: {doc['units']} units -> {len(chunks)} chunks, {doc['seconds']} s")


def resolve_texts(doc, baseline):
    """An arm's chunk with text None is a unit at or under the limit: it gets the app's text."""
    app = {}
    for c in baseline["chunks"]:
        app.setdefault((c["repo"], c["file"], c["name"], c["start_line"], c["end_line"]), []).append(c["text"])
    seen, out = {}, []
    for c in doc["chunks"]:
        if c["text"] is None:
            key = (c["repo"], c["file"], c.get("app_name", c["name"]), c["start_line"], c["end_line"])
            n = seen[key] = seen.get(key, -1) + 1
            c = dict(c, text=app[key][n])
            if c.get("name_header"):  # step 6a-all: the renamed unit's header before the app's text
                c["text"] = name_header(c["file"], c["name"]) + "\n" + c["text"]
        out.append(c)
    return out


def app_embedder():
    """The app's vector functions (vectors.py:36-43) at EMBED_BATCH 1 (embedder.py:39); identical
    texts are embedded once per run, which changes no vector."""
    _app_path()
    from core.embeddings import vectors
    vectors.require_model_cache()
    cache = {}

    def embed(texts):
        for t in texts:
            if t not in cache:
                cache[t] = vectors.passage_vectors([t])[0]
        return [cache[t] for t in texts]
    return embed, vectors.query_vector


def run_arm(arm, run_dir, run_no, data_dir=DATA, queries_path=os.path.join(HERE, "queries.json")):
    """Gates, then one index per repo, the 80 queries, and the facts; written to run_dir/run-<n>/."""
    import time
    from tokenizers import Tokenizer
    no_network()
    queries_sha = check_queries(queries_path, os.path.join(run_dir, "queries.sha256"))
    if sha256_file(MODEL_FILE) != MODEL_SHA256:
        raise GateFail(f"embedding model file is not the pinned one: {MODEL_FILE}")
    expected = units_fingerprint(load_repo_units(data_dir))
    baseline = load_json(os.path.join(data_dir, "r4-chunks-baseline.json"))
    doc = baseline if arm == "baseline" else load_json(os.path.join(data_dir, f"r4-chunks-{arm}.json"))
    check_units([baseline, doc], expected)
    queries = load_json(queries_path)["queries"]
    tok = Tokenizer.from_file(TOKENIZER)
    tok.no_truncation()
    tok.no_padding()
    t0 = time.time()
    embed, query_vector = app_embedder()
    chunks = resolve_texts(doc, baseline)
    ranked, facts = {}, {"chunks": len(chunks), "stored": 0, "overwritten": 0, "over_512": 0, "with_header": 0}
    for repo in R4_REPOS:
        repo_chunks = [c for c in chunks if c["repo"] == repo]
        index = RepoIndex(repo, repo_chunks, embed)
        facts["stored"] += index.stored
        facts["overwritten"] += index.overwritten
        facts["over_512"] += sum(len(tok.encode(c["text"]).ids) > LIMIT for c in index.chunks)
        facts["with_header"] += sum(c["text"].startswith(name_header(c["file"], c["name"]) + "\n") for c in index.chunks)
        for query in (q for q in queries if q["repo"] == repo):
            ranked[query["id"]] = [{k: c[k] for k in ("repo", "file", "name", "start_line", "end_line")}
                                   for c in index.search(query_vector(query["question"]))]
    if NETWORK_CALLS:
        raise GateFail(f"network calls in a measured run: {NETWORK_CALLS}")
    result = {"arm": arm, "network_calls": len(NETWORK_CALLS), "queries_sha256": queries_sha, "units_sha256": expected, "app_head": app_head(),
              "facts": facts, "scores": score_queries(queries, ranked), "ranked": ranked,
              "ranks": {q["id"]: first_hit_rank(q, ranked[q["id"]]) for q in queries},
              "seconds": {"chunking": doc["seconds"], "embed_and_search": round(time.time() - t0, 1)}}
    os.makedirs(os.path.join(run_dir, f"run-{run_no}"), exist_ok=True)
    out = os.path.join(run_dir, f"run-{run_no}", f"{arm}.json")
    if os.path.exists(out):
        raise GateFail(f"{out} exists; raw run data is write-once")
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1)
    print(f"{arm}: {facts}, {result['seconds']}")


# ---------------------------------------------------------------------------
# Printer (rich): one output-r4.md per candidate, read from the 2 saved runs.
# ---------------------------------------------------------------------------
def without_seconds(result):
    """Every output of one arm-run except wall-clock time."""
    return [("facts", k, v) for k, v in sorted(result["facts"].items())] + \
           [("rank", q, r) for q, r in sorted(result["ranks"].items())] + \
           [("ranked", q, json.dumps(r)) for q, r in sorted(result["ranked"].items())] + \
           [("score", lang, pos, json.dumps(c, sort_keys=True)) for lang, cells in sorted(result["scores"].items())
            for pos, c in sorted(cells.items())]


def runs_differ(first, second):
    a, b = without_seconds(first), without_seconds(second)
    return sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))


def _bar(good, total, width=20):
    from rich.text import Text
    pct = good / total if total else 0
    color = "green" if pct >= 0.8 else "yellow" if pct >= 0.5 else "red"
    return Text(f"{'X' * round(pct * width)}{'.' * (width - round(pct * width))}  {good}/{total}  ({int(pct * 100)}%)",
                style=color)


def print_r4(arms, run_dir, queries_path=os.path.join(HERE, "queries.json")):
    from rich.console import Console
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.table import Table
    console = Console(width=200)
    runs = {a: [load_json(os.path.join(run_dir, f"run-{n}", f"{a}.json")) for n in (1, 2)] for a in arms}
    first = {a: runs[a][0] for a in arms}
    queries = load_json(queries_path)["queries"]
    differ = sum(runs_differ(*runs[a]) for a in arms)
    r0 = first[arms[0]]
    console.print(Panel(f"[bold]P4 round 4: does splitting help search find the right code?[/bold]\n"
                        f"{' / '.join(arms)}: app embedding (bge-small-en-v1.5, 512-token truncation), one index per "
                        "repo, exact hit = answer file and overlapping lines.\n"
                        f"2 runs × {len(arms)} arms × {len(queries)} queries (4 languages × 20: 10 inside / 10 past "
                        "the first 512 tokens)", expand=False))
    console.print(f"  app HEAD {r0['app_head']}; unit lists {UNITS_APP_COMMIT}; queries.json sha256 "
                  f"{r0['queries_sha256']}; units sha256 {r0['units_sha256'][:16]}; model {MODEL_REV[:12]} "
                  f"sha256 {MODEL_SHA256[:16]}; gates passed for every arm-run")
    pf = lambda r: "PASS" if r is not None and r <= 5 else "FAIL"  # noqa: E731
    base, others = arms[0], arms[1:]
    for lang in LANGUAGES:
        qs = [q for q in queries if q["language"] == lang]
        console.print(Rule(f"[bold yellow]{lang}: 20 queries, hit@5 before ({base}) / after[/bold yellow]", style="yellow"))
        t = Table(title=f"Case Report ({lang})", show_lines=False)
        for col in ["#", "Where", "Answer", base, *[c for a in others for c in (a, "Delta")]]:
            t.add_column(col)
        reg = {a: 0 for a in others}
        fix = {a: 0 for a in others}
        for q in qs:
            b = first[base]["ranks"][q["id"]]
            row = [q["id"], q["position"], f"{q['repo']}/{q['file']}:{q['start_line']}-{q['end_line']}", pf(b)]
            for a in others:
                r = first[a]["ranks"][q["id"]]
                delta = "REGRESSED ✗" if pf(b) == "PASS" and pf(r) == "FAIL" else \
                        "FIXED ✓" if pf(b) == "FAIL" and pf(r) == "PASS" else "same"
                reg[a] += delta.startswith("REG")
                fix[a] += delta.startswith("FIX")
                row += [pf(r), delta]
            t.add_row(*row)
        console.print(t)
        for a in arms:
            console.print(f"  {a:<22}: {sum(pf(first[a]['ranks'][q['id']]) == 'PASS' for q in qs)}/20 hit@5")
        for a in others:
            console.print(f"  {a:<22}: regressions (before PASS → after FAIL) {reg[a]}, fixes (before FAIL → after PASS) {fix[a]}")
        t = Table(title=f"Scores ({lang}): hit@1 / hit@5 / MRR@10", show_lines=True)
        t.add_column("Arm", style="bold")
        for pos in ("inside", "past", "all"):
            t.add_column(f"{pos} 512 (n={first[base]['scores'][lang][pos]['n']})" if pos != "all" else "all (n=20)",
                         justify="right")
        for a in arms:
            cells = first[a]["scores"][lang]
            t.add_row(a, *(f"{c['hit1']} / {c['hit5']} / {c['mrr']:.3f}" for c in (cells[p] for p in ("inside", "past", "all"))))
        console.print(t)
        for a in arms:
            console.print(f"  {a:<22} hit@5 past 512 ", _bar(first[a]["scores"][lang]["past"]["hit5"], 10))
        failed = [(a, q) for a in others for q in qs if pf(first[a]["ranks"][q["id"]]) == "FAIL"]
        if failed:
            console.print(Rule(f"[bold red]Failure Details ({lang})[/bold red]", style="red"))
            for a, q in failed:
                top = first[a]["ranked"][q["id"]][0]
                r = first[a]["ranks"][q["id"]]
                console.print(f"[bold]{q['id']}[/bold] ({a})  Expected: {q['file']}:{q['start_line']}-{q['end_line']} "
                              f"in the top 5  Got: top 1 {top['file']}:{top['start_line']}-{top['end_line']} "
                              f"({top['name']}), first hit rank {r if r else 'none in top 10'}  Failed Reason: "
                              + ("a hit, but below rank 5" if r else "no top-10 chunk overlaps the answer lines"))
    console.print(Rule("[bold yellow]Index facts per arm (all 5 repos)[/bold yellow]", style="yellow"))
    t = Table(show_lines=True)
    t.add_column("Measure", style="bold")
    for a in arms:
        t.add_column(a, justify="right")
    for label, key in (("Chunks made", "chunks"), ("Chunks indexed", "stored"),
                       ("Chunks lost to ID collisions (overwritten)", "overwritten"),
                       ("Indexed chunks over 512 tokens (embedder cuts them)", "over_512"),
                       ("Indexed chunks with a name header", "with_header")):
        t.add_row(label, *(str(first[a]["facts"][key]) for a in arms))
    t.add_row("Seconds: chunking (not compared)", *(str(first[a]["seconds"]["chunking"]) for a in arms))
    t.add_row("Seconds: embed + search, run 1 (not compared)", *(str(first[a]["seconds"]["embed_and_search"]) for a in arms))
    console.print(t)
    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds and base run path excluded)"
                                       if not differ else f"[bold red]{differ} outputs differ[/bold red]"))
    t = Table(title="Results per language: hit@5 all / hit@5 past 512 / MRR@10 all", show_lines=True)
    t.add_column("Arm", style="bold cyan")
    for lang in LANGUAGES:
        t.add_column(lang)
    t.add_column("total hit@5 (of 80)")
    total = {}
    for a in arms:
        s = first[a]["scores"]
        total[a] = (sum(s[lang]["all"]["hit5"] for lang in LANGUAGES), sum(s[lang]["all"]["mrr"] for lang in LANGUAGES))
        t.add_row(a, *(f"{s[lang]['all']['hit5']}/20 | {s[lang]['past']['hit5']}/10 | {s[lang]['all']['mrr']:.3f}"
                       for lang in LANGUAGES), str(total[a][0]))
    console.print(t)
    best = max(arms, key=lambda a: total[a])
    console.print(Panel(f"[bold green]Verdict:[/bold green] [bold cyan]{best}[/bold cyan] finds the answer in the top 5 "
                        f"for {total[best][0]}/80 queries; " + "; ".join(f"{a}: {total[a][0]}/80" for a in arms if a != best)
                        + ".", title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


# ---------------------------------------------------------------------------
# Round 5 Part 1: strict re-score of the saved round-4 runs (no re-embedding).
# ---------------------------------------------------------------------------
R4_ARMS = ARMS


def rescore_r4(r4_dir, out_dir, data_dir=DATA, queries_path=os.path.join(HERE, "queries.json")):
    """Both saved runs of every round-4 arm, scored lenient (as saved) and strict (read lines only)."""
    no_network()
    queries_sha = check_queries(queries_path, os.path.join(r4_dir, "queries.sha256"))
    queries = load_json(queries_path)["queries"]
    offsets = pinned_offsets()
    baseline = load_json(os.path.join(data_dir, "r4-chunks-baseline.json"))
    for arm in R4_ARMS:
        doc = baseline if arm == "baseline" else load_json(os.path.join(data_dir, f"r4-chunks-{arm}.json"))
        chunks = resolve_texts(doc, baseline)
        stored = {chunk_id(c["repo"], c): c for c in chunks}
        ends = {k: read_end_line(c, offsets) for k, c in stored.items()}
        facts = {"stored": len(stored), "read_in_part": sum(ends[k] < c["end_line"] for k, c in stored.items())}
        for n in (1, 2):
            run = load_json(os.path.join(r4_dir, f"run-{n}", f"{arm}.json"))
            ranked = attach_read_end(run["ranked"], chunks, offsets)
            lenient = {q["id"]: first_hit_rank(q, ranked[q["id"]]) for q in queries}
            if lenient != run["ranks"]:
                raise GateFail(f"{arm} run {n}: lenient ranks re-derived here differ from the saved ones")
            result = {"arm": arm, "run": n, "network_calls": len(NETWORK_CALLS), "queries_sha256": queries_sha,
                      "tokenizer_sha256": TOKENIZER_SHA256, "app_head": run["app_head"], "facts": facts,
                      "lenient": run["scores"], "strict": score_queries(queries, ranked, hit=strict_hit),
                      "lenient_ranks": lenient,
                      "strict_ranks": {q["id"]: first_hit_rank(q, ranked[q["id"]], hit=strict_hit) for q in queries},
                      "truncation_class": truncation_class(queries, ranked), "ranked": ranked}
            if NETWORK_CALLS:
                raise GateFail(f"network calls in the re-score: {NETWORK_CALLS}")
            os.makedirs(os.path.join(out_dir, f"run-{n}"), exist_ok=True)
            out = os.path.join(out_dir, f"run-{n}", f"{arm}.json")
            if os.path.exists(out):
                raise GateFail(f"{out} exists; raw run data is write-once")
            with open(out, "w") as fh:
                json.dump(result, fh, indent=1)
        print(f"{arm}: {facts}, truncation-class {len(result['truncation_class'])}")


def print_strict(out_dir, queries_path=os.path.join(HERE, "queries.json")):
    from rich.console import Console
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.table import Table
    console = Console(width=200)
    arms = R4_ARMS
    runs = {a: [load_json(os.path.join(out_dir, f"run-{n}", f"{a}.json")) for n in (1, 2)] for a in arms}
    first = {a: runs[a][0] for a in arms}
    queries = load_json(queries_path)["queries"]
    strip = lambda r: {k: v for k, v in r.items() if k != "run"}  # noqa: E731
    differ = sum(strip(x) != strip(y) for x, y in runs.values())
    console.print(Panel("[bold]P4 round 5 Part 1: strict re-score of round 4[/bold]\n"
                        "Lenient = round 4's rule (answer file, overlapping lines). Strict = only the lines the model "
                        "read: after the app's 3000-char cut, then the first 510 content tokens (512 with 2 specials).\n"
                        f"2 saved runs × {len(arms)} arms × {len(queries)} queries, no re-embedding", expand=False))
    r0 = first[arms[0]]
    console.print(f"  queries.json sha256 {r0['queries_sha256']}; tokenizer sha256 {r0['tokenizer_sha256']}; "
                  f"app HEAD {r0['app_head']}; network_calls {sum(r['network_calls'] for rs in runs.values() for r in rs)}")
    pf = lambda r: "PASS" if in_top5(r) else "FAIL"  # noqa: E731
    for lang in LANGUAGES:
        qs = [q for q in queries if q["language"] == lang]
        console.print(Rule(f"[bold yellow]{lang}: hit@5 before (lenient) → after (strict)[/bold yellow]", style="yellow"))
        t = Table(title=f"Case Report ({lang})")
        for col in ["#", "Where", "Answer", *arms]:
            t.add_column(col)
        for q in qs:
            cells = []
            for a in arms:
                b, s = pf(first[a]["lenient_ranks"][q["id"]]), pf(first[a]["strict_ranks"][q["id"]])
                cells.append(f"{b}→{s}" + (" REGRESSED ✗" if b == "PASS" and s == "FAIL" else ""))
            t.add_row(q["id"], q["position"], f"{q['repo']}/{q['file']}:{q['start_line']}-{q['end_line']}", *cells)
        console.print(t)
        t = Table(title=f"Scores ({lang}): hit@1 / hit@5 / MRR@10, lenient | strict", show_lines=True)
        t.add_column("Arm", style="bold")
        for pos in ("inside", "past", "all"):
            t.add_column(f"lenient {pos}", justify="right")
            t.add_column(f"strict {pos}", justify="right")
        t.add_column("truncation-class")
        for a in arms:
            fmt = lambda c: f"{c['hit1']} / {c['hit5']} / {c['mrr']:.3f}"  # noqa: E731
            row = [x for p in ("inside", "past", "all")
                   for x in (fmt(first[a]["lenient"][lang][p]), fmt(first[a]["strict"][lang][p]))]
            tc = [i for i in first[a]["truncation_class"] if i in {q["id"] for q in qs}]
            t.add_row(a, *row, str(len(tc)))
        console.print(t)
        for a in arms:
            console.print(f"  {a:<22} strict hit@5 all ", _bar(first[a]["strict"][lang]["all"]["hit5"], len(qs)))
        details = [(a, q) for a in arms for q in qs if q["id"] in first[a]["truncation_class"]]
        if details:
            console.print(Rule(f"[bold red]Failure Details ({lang}): truncation-class misses[/bold red]", style="red"))
        for a, q in details:
            r = first[a]["lenient_ranks"][q["id"]]
            c = first[a]["ranked"][q["id"]][r - 1]
            console.print(f"[bold]{q['id']}[/bold] ({a})  Expected: {q['file']}:{q['start_line']}-{q['end_line']} in "
                          f"lines the model read, top 5  Got: rank {r} {c['file']}:{c['start_line']}-{c['end_line']} "
                          f"read only to line {c['read_end_line']}  Failed Reason: the answer is past the model's cut")
    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds and base run path excluded)"
                                       if not differ else f"[bold red]{differ} arm results differ[/bold red]"))
    t = Table(title="All 80 queries: hit@5 lenient → strict, truncation-class misses", show_lines=True)
    for col in ("Arm", "lenient hit@5", "strict hit@5", "strict misses", "truncation-class", "share of strict misses",
                "chunks indexed", "indexed chunks read in part"):
        t.add_column(col)
    for a in arms:
        s = first[a]
        lh = sum(in_top5(r) for r in s["lenient_ranks"].values())
        sh = sum(in_top5(r) for r in s["strict_ranks"].values())
        tc, miss = len(s["truncation_class"]), len(queries) - sh
        t.add_row(a, f"{lh}/{len(queries)}", f"{sh}/{len(queries)}", str(miss), str(tc),
                  f"{tc / miss:.0%}" if miss else "-", str(s["facts"]["stored"]), str(s["facts"]["read_in_part"]))
    console.print(t)
    best = max(arms, key=lambda a: sum(in_top5(r) for r in first[a]["strict_ranks"].values()))
    console.print(Panel(f"[bold green]Verdict:[/bold green] under the strict rule [bold cyan]{best}[/bold cyan] finds the "
                        f"answer in the top 5 for {sum(in_top5(r) for r in first[best]['strict_ranks'].values())}/"
                        f"{len(queries)} queries; " + "; ".join(
                            f"{a}: {sum(in_top5(r) for r in first[a]['strict_ranks'].values())}" for a in arms if a != best)
                        + ".", title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


# ---------------------------------------------------------------------------
# Round 5 Part 2: collision-free IDs, BM25, hybrid (RRF) and small-to-big.
# ---------------------------------------------------------------------------
R5_PER_LANGUAGE = 10


def past_code_lines(lines, unit, count_tokens, limit=LIMIT):
    """Lines of a unit (more than 1 non-blank character) whose earlier unit lines fill the limit."""
    s = unit["start_line"]
    return sum(len(lines[n - 1].strip()) > 1 for n in range(s, unit["end_line"] + 1)
               if count_tokens("\n".join(lines[s - 1:n - 1])) >= limit)


def pick_r5(data_dir, round4_queries, count_tokens, seed=SEED):
    """The 40 new query units: picks 21-30 per language of the same seeded draw (round 4 took
    1-20), 5 asked inside the first 512 tokens and 5 past, positions seeded per language.
    A past slot whose unit has under 3 code lines past the limit takes the first spare pick
    (31, 32, ...) that has them; the other slots keep their picks."""
    import random
    pool = [dict(u, repo=repo) for repo, data in load_repo_units(data_dir) for u in data["units"]]
    old = {(x["repo"], x["file"], x["unit"], x["unit_start"]) for x in round4_queries}
    out = []
    for language in LANGUAGES:
        picks = pick_units(pool, language, PER_LANGUAGE + 2 * R5_PER_LANGUAGE, seed)
        head = {(u["repo"], u["file"], u["name"], u["start_line"]) for u in picks[:PER_LANGUAGE]}
        if len(head & old) != PER_LANGUAGE:
            raise GateFail(f"{language}: picks 1-20 are not round 4's units")
        positions = ["inside"] * (R5_PER_LANGUAGE // 2) + ["past"] * (R5_PER_LANGUAGE // 2)
        random.Random(f"{seed}:r5:{language}").shuffle(positions)
        spare = iter(picks[PER_LANGUAGE + R5_PER_LANGUAGE:])
        ok = lambda u: past_code_lines(read_source(data_dir, u["repo"], u["file"]).split("\n"), u, count_tokens) >= 3  # noqa: E731
        for u, p in zip(picks[PER_LANGUAGE:], positions):
            if p == "past" and not ok(u):
                u = next(s for s in spare if ok(s))
            out.append(dict(u, position=p))
    return out


def fixed_index(arm, repo, chunks, embed, key=fixed_chunk_id):
    """One repo's index under the QAD17 ID; a chunk lost with different text fails the gate."""
    index = RepoIndex(repo, chunks, embed, key=key)
    if index.lost:
        raise GateFail(f"arm {arm}: {index.lost} chunks of {repo} lost with different text under the fixed ID")
    return index


RRF_K, RRF_PER_LEG = 60, 50  # InboxZen SEMANTIC_ASK_RUNTIME.md:136-141


def rrf(legs, k=RRF_K, n=RRF_PER_LEG):
    """Reciprocal rank fusion of ranked ID lists: sum of 1 / (k + rank) over the top n of each
    leg. Ties keep first-appearance order, legs read in the order given (vector leg first)."""
    score = {}
    for leg in legs:
        for rank, ident in enumerate(leg[:n], start=1):
            score[ident] = score.get(ident, 0.0) + 1 / (k + rank)
    return sorted(score, key=lambda i: -score[i])  # dict order = first appearance; sorted is stable


def unit_key(c):
    """A piece's parent unit, by the app's own name (round 6: a renamed unit keeps it as app_name)."""
    return (c["repo"], c["file"], c.get("app_name", c["name"]), c["unit_start"])


def small_to_big(ranked, unit_end):
    """Ranked windows -> one entry per parent unit, in the rank of its best window. The entry
    spans the whole unit; `matched` is the window that ranked it (span-hit reads that one)."""
    out, seen = [], set()
    for c in ranked:
        k = unit_key(c)
        if k not in seen:
            seen.add(k)
            out.append(dict(c, start_line=c["unit_start"], end_line=unit_end[k], matched=c))
    return out


def span_hit(c, query):
    """Strict span-hit; a small-to-big entry is judged by the window that matched."""
    return strict_hit(c.get("matched", c), query)


def unit_hit(c, query):
    """The piece comes from the answer's unit: same repo, file, unit name and unit start line."""
    return unit_key(c) == (query["repo"], query["file"], query["unit"], query["unit_start"])


def budget_cut(entries, budget, offsets, top=5):
    """The top entries cut to `budget` content tokens in all: whole entries while they fit, the
    next one cut at its last kept line (its matched window clipped to it), the rest dropped."""
    out, left = [], budget
    for e in entries[:top]:
        if left <= 0:
            break
        end = read_end_line(e, offsets, left + 2)  # + 2: read_end_line takes the model's 2 specials off
        if end < e["start_line"]:
            break
        n = len(offsets(e["text"]))
        out.append(dict(e, end_line=end, kept_tokens=min(n, left), matched=dict(e["matched"], read_end_line=min(e["matched"]["read_end_line"], end))))
        left -= n
    return out


def sign_test(wins, losses):
    """Two-sided exact sign test over the flips (ties dropped): p = 2 x P(X <= min), capped at 1."""
    from math import comb
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(wins, losses) + 1)) / 2 ** n) if n else 1.0


def qad18(queries, arm_runs, base_runs, alpha=0.05):
    """QAD18: propose only if, on strict span-hit@5, the arm beats the baseline in both runs and in
    at least 3 of 4 languages, and its flip table passes a two-sided sign test at p < alpha (0.05).
    Runs are {query id: strict span rank}; flips, p and languages are reported from run 1."""
    per_run = []
    for arm, base in zip(arm_runs, base_runs):
        a = {x["id"]: in_top5(arm[x["id"]]) for x in queries}
        b = {x["id"]: in_top5(base[x["id"]]) for x in queries}
        flips = (sum(a[i] and not b[i] for i in a), sum(b[i] and not a[i] for i in a))
        won = sum(sum(a[x["id"]] for x in queries if x["language"] == lang) >
                  sum(b[x["id"]] for x in queries if x["language"] == lang) for lang in LANGUAGES)
        p = sign_test(*flips)
        per_run.append({"flips": flips, "p": p, "languages_won": won,
                        "ok": sum(a.values()) > sum(b.values()) and won >= 3 and p < alpha})
    return dict(per_run[0], propose=len(per_run) == 2 and all(r["ok"] for r in per_run), runs=per_run)


def shuffled_ranking(queries, chunks_by_repo, seed, k=TOP_K):
    """The shuffled probe: k chunks of the query's repo drawn at random (seeded per query)."""
    import random
    return {x["id"]: random.Random(f"{seed}:{x['id']}").sample(chunks_by_repo[x["repo"]], k) for x in queries}


VECTOR_ARMS = ("baseline", "line-windows+name", "text-splitter-snapped")


def arm_rankings(arm, chunks, queries, embed, query_vector, offsets, unit_end, limit=LIMIT, k=TOP_K, facts=None):
    """{query id: top k pieces} for one round-5 arm, one index per repo under the fixed ID.
    Every chunk carries read_end_line (what the model reads of it)."""
    memo, ranked = {}, {}
    facts = {} if facts is None else facts
    for repo in sorted({c["repo"] for c in chunks}):
        rows = []
        for c in (c for c in chunks if c["repo"] == repo):
            key = (c["file"], c["name"], c["text"])  # the header test reads file and name
            if key not in memo:
                memo[key] = read_end_line(c, offsets, limit) - c["start_line"]
            rows.append(dict(c, read_end_line=c["start_line"] + memo[key]))
        index = fixed_index(arm, repo, rows, None if arm == "bm25" else embed)
        facts["stored"] = facts.get("stored", 0) + index.stored
        facts["merged"] = facts.get("merged", 0) + index.merged
        if arm not in VECTOR_ARMS:
            from bm25 import BM25Index
            keyword, by_id = BM25Index(index.chunks), {c["id"]: c for c in index.chunks}
        for x in (x for x in queries if x["repo"] == repo):
            if arm == "bm25":
                ranked[x["id"]] = keyword.search(x["question"], k)
            elif arm in VECTOR_ARMS:
                ranked[x["id"]] = index.search(query_vector(x["question"]), k)
            else:  # hybrid, small-to-big: RRF of the vector and keyword legs
                legs = [[c["id"] for c in index.search(query_vector(x["question"]), RRF_PER_LEG)],
                        [c["id"] for c in keyword.search(x["question"], RRF_PER_LEG)]]
                fused = [by_id[i] for i in rrf(legs)]
                ranked[x["id"]] = (fused if arm == "hybrid" else small_to_big(fused, unit_end))[:k]
    return ranked


R5_ARMS = ("baseline", "line-windows+name", "text-splitter-snapped", "bm25", "hybrid", "small-to-big")
R5_GROUPS = {"baseline": ("baseline",), "text-splitter-snapped": ("text-splitter-snapped",),
             "line-windows+name": ("line-windows+name", "bm25", "hybrid", "small-to-big")}  # one embed per group
R5_QUERIES = os.path.join(HERE, "queries-r5.json")
R4_QUERIES = os.path.join(HERE, "queries.json")


def lenient_hit(c, query):
    """Round 4's rule on the piece that matched (small-to-big: its window), for truncation-class."""
    return is_hit(c.get("matched", c), query)


def r5_scores(queries, ranked):
    """Span-hit and unit-hit scores, strict ranks, and truncation-class misses of one arm-run."""
    ranks = {h: {x["id"]: first_hit_rank(x, ranked[x["id"]], hit=f) for x in queries}
             for h, f in (("span", span_hit), ("unit", unit_hit), ("lenient", lenient_hit))}
    return {"span": score_queries(queries, ranked, hit=span_hit), "unit": score_queries(queries, ranked, hit=unit_hit),
            "span_ranks": ranks["span"], "unit_ranks": ranks["unit"],
            "truncation_class": [i for i in ranks["span"] if in_top5(ranks["lenient"][i]) and not in_top5(ranks["span"][i])]}


def compact(e, tokens):
    keep = ("id", "repo", "file", "name", "unit_start", "start_line", "end_line", "read_end_line")
    out = dict({k: e[k] for k in keep}, tokens=tokens)
    if "app_name" in e:  # round 6: unit-hit keys on the app's name
        out["app_name"] = e["app_name"]
    if "matched" in e:
        out["matched"] = {k: e["matched"][k] for k in keep}
    return out


def run_r5(group, run_dir, run_no, data_dir=DATA):
    """Gates, then every arm of one group over the 120 queries; each arm-run written once to run_dir/run-<n>/."""
    import statistics
    import time
    no_network()
    queries_sha = check_r5_queries(R5_QUERIES, R4_QUERIES, os.path.join(run_dir, "queries-r5.sha256"))
    if sha256_file(MODEL_FILE) != MODEL_SHA256:
        raise GateFail(f"embedding model file is not the pinned one: {MODEL_FILE}")
    repo_units = load_repo_units(data_dir)
    expected = units_fingerprint(repo_units)
    baseline = load_json(os.path.join(data_dir, "r4-chunks-baseline.json"))
    doc = baseline if group == "baseline" else load_json(os.path.join(data_dir, f"r4-chunks-{group}.json"))
    check_units([baseline, doc], expected)
    queries = load_json(R5_QUERIES)["queries"]
    offsets = pinned_offsets()
    unit_end = {(repo, u["file"], u["name"], u["start_line"]): u["end_line"] for repo, d in repo_units for u in d["units"]}
    sources = {}

    def unit_text(e):
        lines = sources.setdefault((e["repo"], e["file"]), read_source(data_dir, e["repo"], e["file"]).split("\n"))
        return "\n".join(lines[e["start_line"] - 1:e["end_line"]])
    embed, query_vector = app_embedder()
    chunks = resolve_texts(doc, baseline)
    app_overwritten = sum(RepoIndex(r, [c for c in chunks if c["repo"] == r], None).overwritten for r in R4_REPOS)
    tok_memo, budget = {}, None
    for arm in R5_GROUPS[group]:
        t0, facts = time.time(), {"chunks": len(chunks), "app_overwritten": app_overwritten}
        ranked = arm_rankings(arm, chunks, queries, embed, query_vector, offsets, unit_end, facts=facts)
        facts["lost_different_text"] = 0  # fixed_index raised GateFail otherwise
        seconds = round(time.time() - t0, 1)
        full = {}
        for qid, entries in ranked.items():
            full[qid] = [dict(e, text=unit_text(e)) if arm == "small-to-big" else e for e in entries]
        count = lambda t: tok_memo.setdefault(t, len(offsets(t)))  # noqa: E731
        saved = {qid: [compact(e, count(e["text"])) for e in es] for qid, es in full.items()}
        top5 = {qid: sum(e["tokens"] for e in es[:5]) for qid, es in saved.items()}
        result = {"arm": arm, "run": run_no, "network_calls": len(NETWORK_CALLS), "queries_sha256": queries_sha,
                  "units_sha256": expected, "app_head": app_head(), "tokenizer_sha256": TOKENIZER_SHA256,
                  "facts": facts, **r5_scores(queries, saved), "top5_tokens": top5,
                  "top5_tokens_median": statistics.median(top5.values()), "ranked": saved,
                  "seconds": {"chunking": doc["seconds"], "rank": seconds}}
        if arm == "hybrid":
            budget = int(result["top5_tokens_median"])  # a token budget is whole
        if arm == "small-to-big":
            cut = {qid: [compact(e, e["kept_tokens"]) for e in budget_cut(es, budget, offsets)] for qid, es in full.items()}
            result["equal_budget"] = dict(r5_scores(queries, cut), budget=budget, ranked=cut,
                                          top5_tokens_median=statistics.median(sum(e["tokens"] for e in es) for es in cut.values()))
        if NETWORK_CALLS:
            raise GateFail(f"network calls in a measured run: {NETWORK_CALLS}")
        os.makedirs(os.path.join(run_dir, f"run-{run_no}"), exist_ok=True)
        out = os.path.join(run_dir, f"run-{run_no}", f"{arm}.json")
        if os.path.exists(out):
            raise GateFail(f"{out} exists; raw run data is write-once")
        with open(out, "w") as fh:
            json.dump(result, fh, indent=1)
        print(f"{arm}: {facts}, {result['seconds']}")


def print_r5(arms, run_dir):
    import importlib.metadata
    from rich.console import Console
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.table import Table
    console = Console(width=220)
    runs = {a: [load_json(os.path.join(run_dir, f"run-{n}", f"{a}.json")) for n in (1, 2)] for a in arms}
    first = {a: runs[a][0] for a in arms}
    qdoc = load_json(R5_QUERIES)
    queries, subset = qdoc["queries"], set(qdoc["no_shared_identifier_subset"])
    strip = lambda r: {k: v for k, v in r.items() if k not in ("run", "seconds", "base_run")}  # noqa: E731
    differ = sum(strip(x) != strip(y) for x, y in runs.values())
    base, others = arms[0], arms[1:]
    r0 = first[base]
    console.print(Panel(f"[bold]P4 round 5: strict scoring, collision-free IDs, better search strategies[/bold]\n"
                        f"{' / '.join(arms)}: strict span-hit (answer span overlaps the lines the model read) and "
                        "unit-hit (piece from the answer's unit); QAD17 point IDs; one index per repo.\n"
                        f"2 runs × {len(arms)} arms × {len(queries)} queries (4 languages × 30: 15 inside / 15 past "
                        "the first 512 tokens)", expand=False))
    console.print(f"  app HEAD {r0['app_head']}; queries-r5.json sha256 {r0['queries_sha256']}; tokenizer sha256 "
                  f"{r0['tokenizer_sha256'][:16]}; model {MODEL_REV[:12]}; rank-bm25 {importlib.metadata.version('rank-bm25')}; "
                  f"network_calls {sum(r['network_calls'] for rs in runs.values() for r in rs)}; gates passed for every arm-run")
    pf = lambda r: "PASS" if in_top5(r) else "FAIL"  # noqa: E731
    fmt = lambda c: f"{c['hit1']} / {c['hit5']} / {c['mrr']:.3f}"  # noqa: E731
    for lang in LANGUAGES:
        qs = [x for x in queries if x["language"] == lang]
        console.print(Rule(f"[bold yellow]{lang}: {len(qs)} queries, strict span-hit@5 before ({base}) / after[/bold yellow]",
                           style="yellow"))
        t = Table(title=f"Case Report ({lang})")
        for col in ["#", "Where", "Answer", base, *[c for a in others for c in (a, "Delta")]]:
            t.add_column(col)
        reg, fix = {a: 0 for a in others}, {a: 0 for a in others}
        for x in qs:
            b = pf(first[base]["span_ranks"][x["id"]])
            row = [x["id"], x["position"], f"{x['repo']}/{x['file']}:{x['start_line']}-{x['end_line']}", b]
            for a in others:
                r = pf(first[a]["span_ranks"][x["id"]])
                delta = "REGRESSED ✗" if b == "PASS" and r == "FAIL" else "FIXED ✓" if b == "FAIL" and r == "PASS" else "same"
                reg[a] += delta.startswith("REG")
                fix[a] += delta.startswith("FIX")
                row += [r, delta]
            t.add_row(*row)
        console.print(t)
        for a in arms:
            console.print(f"  {a:<22}: {sum(in_top5(first[a]['span_ranks'][x['id']]) for x in qs)}/{len(qs)} strict span-hit@5")
        for a in others:
            console.print(f"  {a:<22}: regressions (before PASS → after FAIL) {reg[a]}, fixes (before FAIL → after PASS) {fix[a]}")
        t = Table(title=f"Scores ({lang}): hit@1 / hit@5 / MRR@10", show_lines=True)
        t.add_column("Arm", style="bold")
        for kind in ("span", "unit"):
            for pos in ("inside", "past", "all"):
                t.add_column(f"{kind} {pos} (n={r0[kind][lang][pos]['n']})", justify="right")
        t.add_column("truncation-class")
        for a in arms:
            tc = sum(i in {x["id"] for x in qs} for i in first[a]["truncation_class"])
            t.add_row(a, *(fmt(first[a][k][lang][p]) for k in ("span", "unit") for p in ("inside", "past", "all")), str(tc))
        console.print(t)
        for a in arms:
            console.print(f"  {a:<22} span-hit@5 all ", _bar(first[a]["span"][lang]["all"]["hit5"], len(qs)))
        failed = [(a, x) for a in arms for x in qs if not in_top5(first[a]["span_ranks"][x["id"]])]
        if failed:
            console.print(Rule(f"[bold red]Failure Details ({lang}): strict span-hit@5 misses[/bold red]", style="red"))
        for a, x in failed:
            got, r = first[a]["ranked"][x["id"]], first[a]["span_ranks"][x["id"]]
            top = got[0] if got else None
            why = ("truncation-class: the answer sits in a top-5 piece's lines, past what the model read"
                   if x["id"] in first[a]["truncation_class"] else "a hit, but below rank 5" if r
                   else "no top-10 piece's read lines overlap the answer")
            console.print(f"[bold]{x['id']}[/bold] ({a})  Expected: {x['file']}:{x['start_line']}-{x['end_line']} in the "
                          f"read lines of a top-5 piece  Got: " + (f"top 1 {top['file']}:{top['start_line']}-{top['end_line']} "
                                                                    f"read to {top.get('matched', top)['read_end_line']}" if top else "nothing")
                          + f", unit-hit rank {first[a]['unit_ranks'][x['id']] or 'none'}  Failed Reason: {why}")
    console.print(Rule("[bold yellow]Index facts per arm (all 5 repos)[/bold yellow]", style="yellow"))
    t = Table(show_lines=True)
    t.add_column("Measure", style="bold")
    for a in arms:
        t.add_column(a, justify="right")
    for label, key in (("Chunks made", "chunks"), ("Chunks indexed (fixed ID)", "stored"),
                       ("Overwritten under the app ID", "app_overwritten"),
                       ("Lost with different text under the fixed ID (gate: 0)", "lost_different_text"),
                       ("Merged true duplicates under the fixed ID", "merged")):
        t.add_row(label, *(str(first[a]["facts"][key]) for a in arms))
    t.add_row("Median tokens returned in the top 5", *(str(first[a]["top5_tokens_median"]) for a in arms))
    t.add_row("Seconds: rank (embed + search), run 1 (not compared)", *(str(first[a]["seconds"]["rank"]) for a in arms))
    console.print(t)
    if "small-to-big" in arms:
        eb = first["small-to-big"]["equal_budget"]
        console.print(Rule(f"[bold yellow]small-to-big at an equal budget: top 5 cut to {eb['budget']} tokens "
                           "(hybrid's median top-5 count)[/bold yellow]", style="yellow"))
        t = Table(show_lines=True)
        for col in ("Language", "span all: hit@1 / hit@5 / MRR", "unit all: hit@1 / hit@5 / MRR"):
            t.add_column(col)
        for lang in LANGUAGES:
            t.add_row(lang, fmt(eb["span"][lang]["all"]), fmt(eb["unit"][lang]["all"]))
        console.print(t)
        console.print(f"  equal budget: span-hit@5 {sum(in_top5(r) for r in eb['span_ranks'].values())}/{len(queries)}, "
                      f"unit-hit@5 {sum(in_top5(r) for r in eb['unit_ranks'].values())}/{len(queries)}, "
                      f"median top-5 tokens {eb['top5_tokens_median']}")
    console.print(Rule(f"[bold yellow]Keyword fairness: the {len(subset)} queries sharing no identifier with the "
                       "answer unit[/bold yellow]", style="yellow"))
    console.print(f"  identifier rule: {qdoc['identifier_rule']}")
    for a in arms:
        console.print(f"  {a:<22} span-hit@5 {sum(in_top5(first[a]['span_ranks'][i]) for i in subset)}/{len(subset)}, "
                      f"unit-hit@5 {sum(in_top5(first[a]['unit_ranks'][i]) for i in subset)}/{len(subset)}")
    console.print(Rule("[bold yellow]Decision (QAD18): strict span-hit@5 against the baseline[/bold yellow]", style="yellow"))
    t = Table(show_lines=True)
    for col in ("Arm", "flips run 1 (arm hit, base miss / reverse)", "flips run 2", "sign test p", "languages won",
                f"hit@5 run 1 / run 2 (base {sum(in_top5(r) for r in first[base]['span_ranks'].values())})", "verdict"):
        t.add_column(col)
    verdict = {}
    for a in others:
        d = qad18(queries, [r["span_ranks"] for r in runs[a]], [r["span_ranks"] for r in runs[base]])
        verdict[a] = "propose" if d["propose"] else "keep the app's search"
        t.add_row(a, " / ".join(map(str, d["runs"][0]["flips"])), " / ".join(map(str, d["runs"][1]["flips"])),
                  f"{d['p']:.6f}", str(d["languages_won"]),
                  " / ".join(str(sum(in_top5(v) for v in r["span_ranks"].values())) for r in runs[a]), verdict[a])
    console.print(t)
    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds and base run path excluded)"
                                       if not differ else f"[bold red]{differ} arm results differ[/bold red]"))
    t = Table(title="Results per language: span-hit@5 all / span-hit@5 past 512 / unit-hit@5 all", show_lines=True)
    t.add_column("Arm", style="bold cyan")
    for lang in LANGUAGES:
        t.add_column(lang)
    t.add_column(f"span-hit@5 (of {len(queries)})")
    t.add_column(f"unit-hit@5 (of {len(queries)})")
    total = {}
    for a in arms:
        s = first[a]
        total[a] = sum(in_top5(r) for r in s["span_ranks"].values())
        t.add_row(a, *(f"{s['span'][lang]['all']['hit5']}/30 | {s['span'][lang]['past']['hit5']}/15 | {s['unit'][lang]['all']['hit5']}/30"
                       for lang in LANGUAGES), str(total[a]), str(sum(in_top5(r) for r in s["unit_ranks"].values())))
    console.print(t)
    best = max(arms, key=lambda a: total[a])
    console.print(Panel(f"[bold green]Verdict:[/bold green] [bold cyan]{best}[/bold cyan] has the most strict span-hits@5, "
                        f"{total[best]}/{len(queries)}; " + "; ".join(f"{a}: {total[a]}" for a in arms if a != best) + ". QAD18: "
                        + "; ".join(f"{a} → {v}" for a, v in verdict.items()) + ".",
                        title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


# ---------------------------------------------------------------------------
# Round 6: deeper lists (top 50), held-out queries, names, rerankers, the QAD19 keep rule.
# ---------------------------------------------------------------------------
R6_DEPTH = 50
RECALL_KS = (10, 20, 50)


def recall_at(queries, ranked, hit=span_hit, ks=RECALL_KS):
    """{language: {"inside" | "past" | "all": {"10": n, "20": n, "50": n}}}: queries whose first
    hit sits in the top k, the most any re-sort of the top k can bring into reach."""
    out = {}
    for query in queries:
        rank = first_hit_rank(query, ranked[query["id"]], k=max(ks), hit=hit)
        for position in (query["position"], "all"):
            cell = out.setdefault(query["language"], {}).setdefault(position, {str(k): 0 for k in ks})
            for k in ks:
                cell[str(k)] += rank is not None and rank <= k
    return out


def qad19(queries, step_runs, stack_runs, held, held_step_runs, held_stack_runs, alpha=0.05):
    """QAD19 keep rule: the QAD18 test against the current stack on the dev set (sign-test bar
    alpha), and in both runs at least as many held-out span-hits@5 as the stack."""
    d = qad18(queries, step_runs, stack_runs, alpha)
    hits = lambda run: sum(in_top5(run[x["id"]]) for x in held)  # noqa: E731
    held_runs = [(hits(s), hits(b)) for s, b in zip(held_step_runs, held_stack_runs)]
    s, b = held_step_runs[0], held_stack_runs[0]
    flips = (sum(in_top5(s[x["id"]]) and not in_top5(b[x["id"]]) for x in held),
             sum(in_top5(b[x["id"]]) and not in_top5(s[x["id"]]) for x in held))
    held_ok = len(held_runs) == 2 and all(h >= k for h, k in held_runs)
    return dict(d, dev_ok=d["propose"], held_hits=held_runs[0], held_runs=held_runs, held_flips=flips,
                kept=d["propose"] and held_ok)


PIECE_KEY = ("repo", "file", "name", "start_line", "end_line")


def top10_diff(ranked, saved):
    """Query ids whose first 10 pieces differ from a saved round-5 top 10 (repo, file, name, lines)."""
    row = lambda es: [tuple(e[k] for k in PIECE_KEY) for e in es[:TOP_K]]  # noqa: E731
    return sorted(qid for qid in saved if row(ranked[qid]) != row(saved[qid]))


R6_HELDOUT = os.path.join(HERE, "queries-r6-heldout.json")
R5_ARMS_DIR = os.path.join(DATA, "runs", "20261119-161930-p4-r5-arms")  # round 5's saved runs (RD6)
R6_STEPS = {"6-base": {"chunks": "r4-chunks-line-windows+name.json",  # step -> its one change
                      "change": "one change: depth (top 50 saved, recall@10/20/50, held-out scored) on round 5's hybrid"},
            "6a": {"chunks": "r6-chunks-6a.json",
                   "change": "one change: names (each anonymous unit takes its binding's name before chunking) on 6-base"}}
R6_STEPS["6a-all"] = {"chunks": "r6-chunks-6a-all.json",
                      "change": "one change on 6a: every chunk of a renamed unit carries the name header (window 1 and units of 512 tokens or fewer too)"}
R6_BASE_DIR = os.path.join(DATA, "runs", "20261119-181439-p4-r6-base")  # RDB: the kept stack is 6-base (6a dropped)
for _step, _what in (("6b", "Xenova/ms-marco-MiniLM-L-6-v2"), ("6c", "jinaai/jina-reranker-v1-turbo-en"),
                     ("6d", "jinaai/jina-reranker-v2-base-multilingual")):
    R6_STEPS[_step] = {"chunks": "r4-chunks-line-windows+name.json", "rerank": True, "base": "6-base",
                       "change": f"one change: the stack's top 50 re-sorted by {_what} on 6-base"}
R6_STEPS["6c-2k"] = {"chunks": "r4-chunks-line-windows+name.json", "rerank": True, "base": "6-base",
                     "change": "one change on 6c: the reranker's input limit 2048 tokens, not the 512 fastembed sets"}
RERANK_MODELS = {  # step -> (snapshot revision, onnx/model.onnx sha256), from RD0/models.txt
    "6b": ("models--Xenova--ms-marco-MiniLM-L-6-v2", "a09144355adeed5f58c8ed011d209bf8ee5a1fec",
           "c623d0bcb99f4622beb413eaef00cfbe5db20df9f1dd982da4b4f26022881870"),
    "6c": ("models--jinaai--jina-reranker-v1-turbo-en", "b8c14f4e723d9e0aab4732a7b7b93741eeeb77c2",
           "c1296c66c119de645fa9cdee536d8637740efe85224cfa270281e50f213aa565"),
    "6d": ("models--jinaai--jina-reranker-v2-base-multilingual", "9cfeff2df7d40d1b78e75e5e9cebec92a99813c9",
           "0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012")}
RERANK_MODELS["6c-2k"] = RERANK_MODELS["6c"]  # same model and revision as 6c
R6_STEPS["6r1"] = {"chunks": "r4-chunks-line-windows+name.json", "rerank": True, "base": "6-base", "rerank_header": True,
                   "change": "miss repair 1, on 6d: every reranker input starts with its file and name header"}
RERANK_MODELS["6r1"] = RERANK_MODELS["6d"]  # the kept reranker, unchanged
R6_STEPS["6r2"] = {"chunks": "r4-chunks-line-windows+name.json", "rerank": True, "base": "6-base", "siblings": True,
                   "change": "miss repair 2, on 6d: the other windows of the reranked top 10's units join the re-sort"}
RERANK_MODELS["6r2"] = RERANK_MODELS["6d"]


def r6_scores(queries, saved):
    """Round 5 scores plus recall@10/20/50 (span and unit) of one query set."""
    return dict(r5_scores(queries, saved), recall={"span": recall_at(queries, saved, span_hit),
                                                   "unit": recall_at(queries, saved, unit_hit)})


def run_r6(step, run_dir, run_no, data_dir=DATA):
    """Gates (both frozen query files), then one step over the 120 + 40 queries; top 50 saved."""
    import statistics
    import time
    no_network()
    if R6_STEPS[step].get("rerank"):
        return run_r6_rerank(step, run_dir, run_no, data_dir)
    gates = {"queries_sha256": check_r5_queries(R5_QUERIES, R4_QUERIES, os.path.join(run_dir, "queries-r5.sha256")),
             "heldout_sha256": check_queries(R6_HELDOUT, os.path.join(run_dir, "queries-r6-heldout.sha256"))}
    if sha256_file(MODEL_FILE) != MODEL_SHA256:
        raise GateFail(f"embedding model file is not the pinned one: {MODEL_FILE}")
    repo_units = load_repo_units(data_dir)
    expected = units_fingerprint(repo_units)
    baseline = load_json(os.path.join(data_dir, "r4-chunks-baseline.json"))
    doc = load_json(os.path.join(data_dir, R6_STEPS[step]["chunks"]))
    check_units([baseline, doc], expected)
    sets = {"dev": load_json(R5_QUERIES)["queries"], "heldout": load_json(R6_HELDOUT)["queries"]}
    offsets = pinned_offsets()
    unit_end = {(repo, u["file"], u["name"], u["start_line"]): u["end_line"] for repo, d in repo_units for u in d["units"]}
    t0 = time.time()
    embed, query_vector = app_embedder()
    chunks = resolve_texts(doc, baseline)
    facts = {"chunks": len(chunks), "with_header": sum(c["text"].startswith(name_header(c["file"], c["name"]) + "\n")
                                                       for c in chunks)}
    ranked = arm_rankings("hybrid", chunks, sets["dev"] + sets["heldout"], embed, query_vector, offsets, unit_end,
                          k=R6_DEPTH, facts=facts)
    seconds = round(time.time() - t0, 1)
    tok_memo = {}
    count = lambda t: tok_memo.setdefault(t, len(offsets(t)))  # noqa: E731
    saved = {qid: [compact(e, count(e["text"])) for e in es] for qid, es in ranked.items()}
    result = {"step": step, "run": run_no, "network_calls": len(NETWORK_CALLS), **gates, "units_sha256": expected,
              "app_head": app_head(), "tokenizer_sha256": TOKENIZER_SHA256, "chunks_file": R6_STEPS[step]["chunks"],
              "chunks_sha256": sha256_file(os.path.join(data_dir, R6_STEPS[step]["chunks"])), "depth": R6_DEPTH,
              "threads": {k: os.environ.get(k) for k in ("EMBED_THREADS", "OMP_NUM_THREADS")}, "facts": facts,
              "seconds": {"rank": seconds, "per_query": round(seconds / len(saved), 3)}}
    for name, qs in sets.items():
        part = {x["id"]: saved[x["id"]] for x in qs}
        top5 = {qid: sum(e["tokens"] for e in es[:5]) for qid, es in part.items()}
        result[name] = dict(r6_scores(qs, part), top5_tokens_median=statistics.median(top5.values()), ranked=part)
    if step == "6-base":  # its top 10 must be round 5's saved top 10, query by query
        r5 = load_json(os.path.join(R5_ARMS_DIR, f"run-{run_no}", "hybrid.json"))["ranked"]
        result["top10_diff_vs_r5"] = top10_diff(result["dev"]["ranked"], r5)
    if NETWORK_CALLS:
        raise GateFail(f"network calls in a measured run: {NETWORK_CALLS}")
    os.makedirs(os.path.join(run_dir, f"run-{run_no}"), exist_ok=True)
    out = os.path.join(run_dir, f"run-{run_no}", f"{step}.json")
    if os.path.exists(out):
        raise GateFail(f"{out} exists; raw run data is write-once")
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1)
    print(f"{step}: {facts}, {result['seconds']}, dev span-hit@5 "
          f"{sum(in_top5(r) for r in result['dev']['span_ranks'].values())}, top10 diff {result.get('top10_diff_vs_r5')}")


def run_r6_rerank(step, run_dir, run_no, data_dir=DATA):
    """Gates, then the base step's saved top 50 of run <n> re-sorted by the step's reranker."""
    import statistics
    import time
    from rerank import CrossEncoderScorer, rerank_saved
    gates = {"queries_sha256": check_r5_queries(R5_QUERIES, R4_QUERIES, os.path.join(run_dir, "queries-r5.sha256")),
             "heldout_sha256": check_queries(R6_HELDOUT, os.path.join(run_dir, "queries-r6-heldout.sha256"))}
    folder, rev, onnx_sha = RERANK_MODELS[step]
    if sha256_file(os.path.join(MODEL_DIR, folder, "snapshots", rev, "onnx", "model.onnx")) != onnx_sha:
        raise GateFail(f"reranker model file of {step} is not the pinned one")
    repo_units = load_repo_units(data_dir)
    expected = units_fingerprint(repo_units)
    chunks_file = R6_STEPS[step]["chunks"]
    baseline, doc = load_json(os.path.join(data_dir, "r4-chunks-baseline.json")), load_json(os.path.join(data_dir, chunks_file))
    check_units([baseline, doc], expected)
    base = load_json(os.path.join(R6_BASE_DIR, f"run-{run_no}", f"{R6_STEPS[step]['base']}.json"))
    if base["chunks_sha256"] != sha256_file(os.path.join(data_dir, chunks_file)):
        raise GateFail(f"the base run read other chunks than {chunks_file}")
    sets = {"dev": load_json(R5_QUERIES)["queries"], "heldout": load_json(R6_HELDOUT)["queries"]}
    texts = {fixed_chunk_id(c["repo"], c): c for c in resolve_texts(doc, baseline)}
    stack = {qid: es for part in sets for qid, es in base[part]["ranked"].items()}
    as_input = rerank_text if R6_STEPS[step].get("rerank_header") else (lambda c: c["text"])  # 6r1: header on every input
    inputs = [texts[e["id"]] for es in stack.values() for e in es]
    facts = {"inputs": len(inputs), "with_marker": sum(CUT_MARKER in c["text"] for c in inputs),
             "no_header": sum(not as_input(c).startswith(name_header(c["file"], c["name"]) + "\n") for c in inputs)}
    threads = int(os.environ.get("EMBED_THREADS", "8"))
    t0 = time.time()
    scorer = CrossEncoderScorer(step, MODEL_DIR, threads)
    load_seconds = round(time.time() - t0, 1)
    t0 = time.time()
    units = None
    if R6_STEPS[step].get("siblings"):  # 6r2: every unit's saved pieces, for its sibling windows
        units, memo, offsets = {}, {}, pinned_offsets()
        for i, c in texts.items():
            key = (c["file"], c["name"], c["text"])
            if key not in memo:
                memo[key] = read_end_line(c, offsets) - c["start_line"]
            e = compact(dict(c, id=i, read_end_line=c["start_line"] + memo[key]), len(offsets(c["text"])))
            units.setdefault((c["repo"], c["file"], c["name"], c["unit_start"]), []).append(e)
    saved = rerank_saved(sets["dev"] + sets["heldout"], stack, {i: as_input(c) for i, c in texts.items()}, scorer,
                         units=units)
    seconds = round(time.time() - t0, 1)
    facts.update(scorer.counts(), limit=scorer.limit, model=scorer.model_name, revision=rev, onnx_sha256=onnx_sha)
    result = {"step": step, "run": run_no, "network_calls": len(NETWORK_CALLS), **gates, "units_sha256": expected,
              "app_head": app_head(), "tokenizer_sha256": TOKENIZER_SHA256, "chunks_file": chunks_file,
              "chunks_sha256": base["chunks_sha256"], "depth": R6_DEPTH, "base": R6_STEPS[step]["base"],
              "base_run": os.path.join(R6_BASE_DIR, f"run-{run_no}"),
              "threads": {k: os.environ.get(k) for k in ("EMBED_THREADS", "OMP_NUM_THREADS")}, "facts": facts,
              "seconds": {"load": load_seconds, "rank": seconds, "per_query": round(seconds / len(saved), 3)}}
    for name, qs in sets.items():
        part = {x["id"]: saved[x["id"]] for x in qs}
        top5 = {qid: sum(e["tokens"] for e in es[:5]) for qid, es in part.items()}
        result[name] = dict(r6_scores(qs, part), top5_tokens_median=statistics.median(top5.values()), ranked=part)
    if NETWORK_CALLS:
        raise GateFail(f"network calls in a measured run: {NETWORK_CALLS}")
    os.makedirs(os.path.join(run_dir, f"run-{run_no}"), exist_ok=True)
    out = os.path.join(run_dir, f"run-{run_no}", f"{step}.json")
    if os.path.exists(out):
        raise GateFail(f"{out} exists; raw run data is write-once")
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1)
    print(f"{step}: {facts}, {result['seconds']}, dev span-hit@5 {r6_hits(result)}, held-out {r6_hits(result, 'heldout')}")


def r6_hits(result, part="dev"):
    return sum(in_top5(r) for r in result[part]["span_ranks"].values())


def print_r6(step, step_dir, base=None, base_dir=None, alpha=0.05):
    """One step's section of output-r6.md: both saved runs, beside its base when it has one."""
    from rich.console import Console
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.table import Table
    console = Console(width=220)
    load = lambda d, s: [load_json(os.path.join(d, f"run-{n}", f"{s}.json")) for n in (1, 2)]  # noqa: E731
    runs = load(step_dir, step)
    bruns = load(base_dir, base) if base else None
    sets = {"dev": load_json(R5_QUERIES)["queries"], "heldout": load_json(R6_HELDOUT)["queries"]}
    strip = lambda r: {k: v for k, v in r.items() if k not in ("run", "seconds", "base_run")}  # noqa: E731
    differ = strip(runs[0]) != strip(runs[1])
    r0 = runs[0]
    console.print(Panel(f"[bold]P4 round 6, step {step}[/bold]" + (f" against {base}" if base else "") + "\n"
                        f"{R6_STEPS[step]['change']}\n"
                        f"2 runs × {1 + bool(base)} arms × ({len(sets['dev'])} dev + {len(sets['heldout'])} held-out "
                        f"queries); top {r0['depth']} saved", expand=False))
    console.print(f"  app HEAD {r0['app_head']}; queries-r5.json sha256 {r0['queries_sha256'][:16]}; queries-r6-heldout.json "
                  f"sha256 {r0['heldout_sha256'][:16]}; chunks {r0['chunks_file']} sha256 {r0['chunks_sha256'][:16]}; "
                  f"threads {r0['threads']}; network_calls {sum(r['network_calls'] for r in runs)}; gates passed")
    pf = lambda r: "PASS" if in_top5(r) else "FAIL"  # noqa: E731
    fmt = lambda c: f"{c['hit1']} / {c['hit5']} / {c['mrr']:.3f}"  # noqa: E731
    arms = [(base, bruns[0])] if base else []
    arms.append((step, r0))
    for part, qs_all in sets.items():
        label = "dev set (120 frozen)" if part == "dev" else "held-out (40)"
        for lang in LANGUAGES:
            qs = [x for x in qs_all if x["language"] == lang]
            console.print(Rule(f"[bold yellow]{label}, {lang}: {len(qs)} queries, strict span-hit@5[/bold yellow]", style="yellow"))
            if base:
                t = Table(title=f"Case Report ({label}, {lang})")
                for col in ("#", "Where", "Answer", base, step, "Delta", f"{step} span rank (top {r0['depth']})"):
                    t.add_column(col)
                reg = fix = 0
                for x in qs:
                    b, s = pf(bruns[0][part]["span_ranks"][x["id"]]), pf(r0[part]["span_ranks"][x["id"]])
                    delta = "REGRESSED ✗" if b == "PASS" and s == "FAIL" else "FIXED ✓" if b == "FAIL" and s == "PASS" else "same"
                    reg, fix = reg + delta.startswith("REG"), fix + delta.startswith("FIX")
                    deep = first_hit_rank(x, r0[part]["ranked"][x["id"]], k=r0["depth"], hit=span_hit)
                    t.add_row(x["id"], x["position"], f"{x['repo']}/{x['file']}:{x['start_line']}-{x['end_line']}", b, s, delta,
                              str(deep or "none"))
                console.print(t)
                console.print(f"  {step}: regressions (before PASS → after FAIL) {reg}, fixes (before FAIL → after PASS) {fix}")
            t = Table(title=f"Scores ({label}, {lang}): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50", show_lines=True)
            t.add_column("Arm", style="bold")
            for kind in ("span", "unit"):
                for pos in ("inside", "past", "all"):
                    t.add_column(f"{kind} {pos} (n={r0[part][kind][lang][pos]['n']})", justify="right")
                t.add_column(f"{kind} recall all", justify="right")
            for name, res in arms:
                cells = []
                for kind in ("span", "unit"):
                    cells += [fmt(res[part][kind][lang][p]) for p in ("inside", "past", "all")]
                    cells.append(" / ".join(str(v) for v in res[part]["recall"][kind][lang]["all"].values()))
                t.add_row(name, *cells)
            console.print(t)
            for name, res in arms:
                console.print(f"  {name:<20} span-hit@5 all ", _bar(res[part]["span"][lang]["all"]["hit5"], len(qs)))
            failed = [x for x in qs if not in_top5(r0[part]["span_ranks"][x["id"]])]
            if failed:
                console.print(Rule(f"[bold red]Failure Details ({label}, {lang}): {step} strict span-hit@5 misses[/bold red]", style="red"))
            for x in failed:
                got = r0[part]["ranked"][x["id"]]
                top = got[0] if got else None
                deep = first_hit_rank(x, got, k=r0["depth"], hit=span_hit)
                why = (f"a hit at rank {deep}, below rank 5" if deep else
                       f"no top-{r0['depth']} piece's read lines overlap the answer")
                console.print(f"[bold]{x['id']}[/bold] ({step})  Expected: {x['file']}:{x['start_line']}-{x['end_line']} in the "
                              f"read lines of a top-5 piece  Got: " + (f"top 1 {top['file']}:{top['start_line']}-{top['end_line']} "
                                                                        f"({top['name']}) read to {top['read_end_line']}" if top else "nothing")
                              + f", unit-hit rank {r0[part]['unit_ranks'][x['id']] or 'none'}  Failed Reason: {why}")
    console.print(Rule(f"[bold yellow]Totals and facts ({step})[/bold yellow]", style="yellow"))
    t = Table(show_lines=True)
    for col in ("Arm", "dev span-hit@5 run 1 / run 2", "dev unit-hit@5", "dev span recall@10/20/50", "held-out span-hit@5 run 1 / run 2",
                "held-out unit-hit@5", "held-out span recall@10/20/50", "median top-5 tokens (dev)", "seconds per query (not compared)"):
        t.add_column(col)
    for name, rs in ([(base, bruns)] if base else []) + [(step, runs)]:
        rec = lambda r, p: " / ".join(str(sum(r[p]["recall"]["span"][lang]["all"][k] for lang in LANGUAGES)) for k in ("10", "20", "50"))  # noqa: E731
        t.add_row(name, " / ".join(str(r6_hits(r)) for r in rs), str(sum(in_top5(v) for v in rs[0]["dev"]["unit_ranks"].values())),
                  rec(rs[0], "dev"), " / ".join(str(r6_hits(r, "heldout")) for r in rs),
                  str(sum(in_top5(v) for v in rs[0]["heldout"]["unit_ranks"].values())), rec(rs[0], "heldout"),
                  str(rs[0]["dev"]["top5_tokens_median"]), str(rs[0]["seconds"]["per_query"]))
    console.print(t)
    console.print(f"  facts run 1: {r0['facts']}")
    if "top10_diff_vs_r5" in r0:
        console.print(f"  top 10 vs round 5's saved top 10: run 1 {len(r0['top10_diff_vs_r5'])} queries differ, run 2 "
                      f"{len(runs[1]['top10_diff_vs_r5'])} differ")
    console.print("  Repeat runs: " + ("[bold red]outputs differ[/bold red]" if differ
                                       else "[bold green]stable[/bold green] (run 1 = run 2, seconds and base run path excluded)"))
    verdict = f"{step}: dev span-hit@5 {r6_hits(r0)}/{len(sets['dev'])}, held-out {r6_hits(r0, 'heldout')}/{len(sets['heldout'])}."
    if base:
        d = qad19(sets["dev"], [r["dev"]["span_ranks"] for r in runs], [r["dev"]["span_ranks"] for r in bruns],
                  sets["heldout"], [r["heldout"]["span_ranks"] for r in runs], [r["heldout"]["span_ranks"] for r in bruns], alpha=alpha)
        t = Table(title=f"Keep rule (QAD19, sign-test bar p < {alpha})", show_lines=True)
        for col in ("Step", "dev flips run 1 (step hit, base miss / reverse)", "dev flips run 2", "net flips", "sign test p",
                    "languages won", "held-out hits step / base (run 1)", "held-out flips", "verdict"):
            t.add_column(col)
        t.add_row(step, " / ".join(map(str, d["runs"][0]["flips"])), " / ".join(map(str, d["runs"][1]["flips"])),
                  str(d["flips"][0] - d["flips"][1]), f"{d['p']:.6f}", str(d["languages_won"]),
                  " / ".join(map(str, d["held_hits"])), " / ".join(map(str, d["held_flips"])), "kept" if d["kept"] else "dropped")
        console.print(t)
        verdict += f" Base {base}: {r6_hits(bruns[0])}, held-out {r6_hits(bruns[0], 'heldout')}. QAD19: " + ("kept" if d["kept"] else "dropped")
    console.print(Panel(f"[bold green]Verdict:[/bold green] {verdict}", title="[bold yellow]Conclusion[/bold yellow]",
                        border_style="yellow"))


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="P4 round 4 retrieval check")
    ap.add_argument("--run-r6", choices=sorted(R6_STEPS))
    ap.add_argument("--print-r6", nargs="+", metavar="STEP_DIR BASE BASE_DIR ALPHA")
    ap.add_argument("--run-r5", choices=sorted(R5_GROUPS))
    ap.add_argument("--print-r5", nargs="+", choices=R5_ARMS, metavar="ARM")
    ap.add_argument("--rescore-r4", action="store_true")
    ap.add_argument("--print-strict", action="store_true")
    ap.add_argument("--out-dir")
    ap.add_argument("--baseline-chunks", action="store_true")
    ap.add_argument("--run", choices=ARMS)
    ap.add_argument("--n", type=int, choices=(1, 2))
    ap.add_argument("--print", nargs="+", choices=ARMS, metavar="ARM")
    ap.add_argument("--run-dir")
    args = ap.parse_args(argv)
    if args.run_r6:
        return run_r6(args.run_r6, args.run_dir, args.n)
    if args.print_r6:
        step, step_dir, *rest = args.print_r6
        return print_r6(step, step_dir, *rest[:2], *map(float, rest[2:]))
    if args.run_r5:
        return run_r5(args.run_r5, args.run_dir, args.n)
    if args.print_r5:
        return print_r5(args.print_r5, args.run_dir)
    if args.rescore_r4:
        return rescore_r4(args.run_dir, args.out_dir)
    if args.print_strict:
        return print_strict(args.out_dir)
    if args.baseline_chunks:
        return write_baseline()
    if args.run:
        return run_arm(args.run, args.run_dir, args.n)
    if args.print:
        return print_r4(args.print, args.run_dir)
    ap.error("one of --baseline-chunks, --run, --print")


if __name__ == "__main__":
    main()
