"""Lane qf-p4-coverage: index every tracked code line (rows e, g, h), gate the line coverage, then score search.
Rows: e = mirror.py fixes ext, size, module, decorators as saved; g = e + every tracked code file (walker skips off
in process); h = g + class_head + between-method pieces + the row-g whole-class piece + a sweep of every free line.
Line rule: read as mirror.py:157, then source.split("\n"); a line counts only where a piece's final text holds it whole.
The app, mirror.py and engine.py are imported read only."""
import hashlib
import json
import os
import random
import re
import sys
from itertools import groupby

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "index"))
import engine as E  # noqa: E402
from engine import R, mirror  # noqa: E402

ROW_E = mirror.FIXES[:4]
CLASSES = ("class_definition", "class_declaration")  # the class nodes class_head cuts (mirror.methods)
BODY_CLASSES = CLASSES + ("abstract_class_declaration", "class")  # change-set letter C
SEED, PROBES = 20261123, 60
IDENT = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")


def walker():
    return mirror.app()[0]


def chunker():
    return mirror.app()[1]


def code_ext():
    return {**walker().SUPPORTED_EXTENSIONS, **mirror.EXTRA}


def read_lines(path):
    """The line rule: read as mirror.py:157 does, then split on "\\n"; line n is item n - 1."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read().split("\n")


def code_files(root):
    """Tracked files (git ls-files) whose extension the walker supports or mirror.EXTRA adds."""
    names = E.git(root, "ls-files", "-z").split("\0")
    ext = code_ext()
    return sorted(f for f in names if f and os.path.splitext(f)[1] in ext and os.path.isfile(os.path.join(root, f)))


def language_of(rel):
    return "tsx" if rel.endswith(".tsx") else code_ext()[os.path.splitext(rel)[1]]


def is_test(rel):
    return walker().is_test_file(os.path.basename(rel))


def skipped_by_name(rel):
    name, w = os.path.basename(rel), walker()
    return name in w.SKIP_FILENAMES or any(name.endswith(s) for s in w.SKIP_SUFFIXES)


def class_bodies(source, rel):
    """(first, last) line of every class body by tree-sitter, with the app's grammar for the file."""
    tree = chunker()._get_parser(language_of(rel), rel).parse(source.encode())
    out, stack = [], [tree.root_node]
    while stack:
        node = stack.pop()
        body = node.child_by_field_name("body") if node.type in BODY_CLASSES else None
        if body is not None:
            out.append((body.start_point[0] + 1, body.end_point[0] + 1))
        stack.extend(node.children)
    return out


def changeset(questions, data=R.DATA):
    """Letters per question: T test file, B file over 50,000 bytes, X extension mirror.EXTRA adds, C inside a class body."""
    reasons = {}
    for q in questions:
        path = os.path.join(data, q["repo"], q["file"])
        with open(path, encoding="utf-8", errors="replace") as fh:
            source = fh.read()
        letters = "".join(k for k, hit in (
            ("T", is_test(q["file"])), ("B", os.path.getsize(path) > mirror.SIZE_LIMIT),
            ("X", os.path.splitext(q["file"])[1] in mirror.EXTRA),
            ("C", any(a <= q["start_line"] and q["end_line"] <= b for a, b in class_bodies(source, q["file"])))) if hit)
        if letters:
            reasons[q["id"]] = letters
    count = {k: sum(k in v for v in reasons.values()) for k in "TBXC"}
    return {"ids": sorted(reasons), "reasons": reasons, "count": count, "size": len(reasons)}


def longest_identifier(line):
    words = IDENT.findall(line)
    return max(words, key=len) if words else None  # max keeps the first of equal length


def probe_pool(data=R.DATA):
    """Non-blank lines with an identifier, from code hidden before: test files, name and suffix skips, and the lines
    class_head dropped (held by a unit at step e, by none at step f: R/audit/classhead.py)."""
    pool = {}
    for repo in R.R4_REPOS:
        root = os.path.join(data, repo)
        for rel in code_files(root):
            tags = "T" * is_test(rel) + "N" * skipped_by_name(rel)
            if tags:
                for n, text in enumerate(read_lines(os.path.join(root, rel)), start=1):
                    if longest_identifier(text):
                        pool[(repo, rel, n)] = tags
        held = []
        for fixes in (set(ROW_E), set(mirror.FIXES)):
            held.append({(u["file"], n) for u in mirror.build_units(root, fixes, lambda text: 0)[1]
                         for n in range(u["start_line"], u["end_line"] + 1)})
        cache = {}
        for rel, n in sorted(held[0] - held[1]):
            text = cache.setdefault(rel, read_lines(os.path.join(root, rel)))[n - 1]
            if longest_identifier(text):
                pool[(repo, rel, n)] = pool.get((repo, rel, n), "") + "K"
    return pool


def probes(pool):
    picked = random.Random(SEED).sample(sorted(pool), PROBES)
    out = []
    for i, (repo, rel, n) in enumerate(picked, start=1):
        text = read_lines(os.path.join(R.DATA, repo, rel))[n - 1]
        out.append({"id": f"PROBE-{i:02d}", "repo": repo, "file": rel, "line": n, "tags": pool[(repo, rel, n)],
                    "text": text, "question": longest_identifier(text)})
    return out


def file_info(root, rel):
    path = os.path.join(root, rel)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    return {"path": path, "rel_path": rel, "language": code_ext()[os.path.splitext(rel)[1]],
            "size": os.path.getsize(path), "content_hash": digest}


def walk_all(root, tracked):
    """Row g's files: the app's walk with the test-file filter and the name, suffix and folder skip lists off (in
    process), kept to the tracked list; a tracked file the walk still misses is added through the same chunk path."""
    w = walker()
    off = {"is_test_file": lambda name: False, "SKIP_FILENAMES": set(), "SKIP_SUFFIXES": (), "SKIP_DIRS": set()}
    with mirror.patched(w, **off):
        found = mirror.walk(root, ROW_E)
    if len(found) >= w.MAX_FILES:
        raise SystemExit(f"BLOCKED cap: {root} walked {len(found)} files, cap {w.MAX_FILES}")
    want = set(tracked)
    walked = sorted((i for i in found if i["rel_path"] in want), key=lambda i: i["rel_path"])
    seen = {i["rel_path"] for i in walked}
    added = [file_info(root, f) for f in tracked if f not in seen and os.path.getsize(os.path.join(root, f)) > 0]
    return walked, added, len(found)


def units_of(root, fixes, infos, count):
    """mirror.build_units over a given file list (its walk is swapped in this process only)."""
    with mirror.patched(mirror, walk=lambda _root, _fixes: infos):
        return mirror.build_units(root, set(fixes), count)[1]


def as_unit(rel, language, chunk, lines, count, kind, **extra):
    """A chunk as mirror.build_units stores it (mirror.py:166-173)."""
    text, app_text = "\n".join(lines[chunk["start_line"] - 1:chunk["end_line"]]), chunk["text"]
    if app_text.endswith(mirror.CUT) and len(app_text) == chunker().MAX_CHUNK_CHARS + len(mirror.CUT):
        app_text = text
    return dict({"file": rel, "language": language, "node_type": chunk.get("node_type"), "name": chunk["name"],
                 "start_line": chunk["start_line"], "end_line": chunk["end_line"], "text": text,
                 "chunk_text": app_text, "tokens": count(text), "kind": kind}, **extra)


def new_unit(rel, language, name, first, last, lines, count, kind):
    text = "\n".join(lines[first - 1:last])
    return {"file": rel, "language": language, "node_type": None, "name": name, "start_line": first,
            "end_line": last, "text": text, "chunk_text": text, "tokens": count(text), "kind": kind}


def finalize(repo, root, units, count):
    """The final pieces as BM25 and the embedder read them: line windows with names (engine.window_doc), then the
    app's text for pieces at or under the limit (retrieval.resolve_texts). Each piece keeps its unit's kind."""
    read = lambda _repo, rel: "\n".join(read_lines(os.path.join(root, rel)))  # noqa: E731
    doc = R.build_arm("line-windows+name", [(repo, {"files": 0, "units": units})], read, E.line_windows(), count,
                      header=True)
    pieces = iter(doc["chunks"])
    for n, u in enumerate(units):
        c = next(pieces)
        c.update(kind=u.get("kind"), part=u.get("part"), unit=n)
        while u["tokens"] > R.LIMIT and c["end_line"] != u["end_line"]:
            c = next(pieces)
            c.update(kind=u.get("kind"), part=u.get("part"), unit=n)
    return R.resolve_texts(doc, {"chunks": [dict(u, repo=repo, text=u["chunk_text"]) for u in units]})


def held_lines(chunks, lines_of):
    """{file: {line: [piece index]}}: where a piece's final text, name header off, equals the source line."""
    out = {}
    for i, c in enumerate(chunks):
        rows, src = c["text"].split("\n"), lines_of(c["file"])
        if c["text"].startswith(R.name_header(c["file"], c["name"]) + "\n"):
            rows = rows[1:]
        for k, text in enumerate(rows):
            n = c["start_line"] + k
            if n <= min(c["end_line"], len(src)) and text == src[n - 1]:
                out.setdefault(c["file"], {}).setdefault(n, []).append(i)
    return out


def free_runs(lines, first, last, held):
    """Runs of consecutive non-blank lines in first..last that `held` lacks."""
    free = lambda n: bool(lines[n - 1].strip()) and n not in held  # noqa: E731
    out = []
    for is_free, group in groupby(range(first, last + 1), free):
        if is_free:
            group = list(group)
            out.append((group[0], group[-1]))
    return out


def kinds_e_g(units):
    for u in units:
        u["kind"] = "whole-class" if u["node_type"] in CLASSES else "unit"
    return units


def h_units(root, repo, infos, count):
    """Row h: parts 1 (class_head), 3 (row g's whole-class piece, copied before mirror._respan rewrites it),
    2 (between pieces) and 4 (sweep), in that order; parts 2 and 4 skip the app's size floor."""
    ch = chunker()
    true_ast, true_name, nodes, seen = ch._chunk_by_ast, ch._extract_name, [], []

    def name(node, src, language):
        nodes.append(node)
        return true_name(node, src, language)

    def by_ast(source, language, rel):  # runs inside mirror's by_ast, before its _respan
        del nodes[:]
        chunks = true_ast(source, language, rel)
        for chunk, node in zip(chunks, nodes, strict=True):
            if node.type in CLASSES:
                copy = dict(chunk)
                mirror._respan([copy], [node], source, {"decorators"})  # row g's piece: decorators only
                starts = {mirror.first_node(m).start_point[0] + 1 for m in mirror.methods(node)}
                seen.append((rel, language, chunk, copy, starts))
        return chunks
    with mirror.patched(ch, _chunk_by_ast=by_ast, _extract_name=name):
        units = units_of(root, mirror.FIXES, infos, count)
    lines = {i["rel_path"]: read_lines(i["path"]) for i in infos}
    cut = [(rel, language, copy, starts) for rel, language, chunk, copy, starts in seen
           if (chunk["start_line"], chunk["end_line"]) != (copy["start_line"], copy["end_line"])]
    heads = {(rel, copy["start_line"], copy["name"]) for rel, _, copy, _ in cut}
    class_starts = {(rel, copy["start_line"]) for rel, _, _, copy, _ in seen}
    in_methods = {(rel, s) for rel, _, _, starts in cut for s in starts}
    cut_in = {}
    for rel, _, copy, _ in cut:
        cut_in.setdefault(rel, []).append(copy)
    for u in units:
        key, inside = (u["file"], u["start_line"]), [c for c in cut_in.get(u["file"], ())
                                                       if c["start_line"] <= u["start_line"] <= c["end_line"]]
        if u["node_type"] in CLASSES and (u["file"], u["start_line"], u["name"]) in heads:
            u["kind"] = "head"
        elif u["node_type"] in CLASSES and key not in class_starts and any(c["name"] == u["name"] for c in inside):
            u["kind"] = "tail"
        elif u["node_type"] in CLASSES:
            u["kind"] = "whole-class"
        elif u["node_type"] is not None and key in in_methods:
            u["kind"] = "method"
        else:
            u["kind"] = "unit"
    units += [as_unit(rel, language, copy, lines[rel], count, "whole-class", part=3) for rel, language, copy, _ in cut]
    chunks = finalize(repo, root, units, count)
    rest = held_lines([c for c in chunks if c["part"] != 3], lines.__getitem__)
    for rel, language, copy, _ in sorted(cut, key=lambda c: c[2]["end_line"] - c[2]["start_line"]):  # inner first
        held = rest.setdefault(rel, {})
        for first, last in free_runs(lines[rel], copy["start_line"], copy["end_line"], held):
            units.append(new_unit(rel, language, copy["name"], first, last, lines[rel], count, "between"))
            held.update(dict.fromkeys(range(first, last + 1), []))
    every = held_lines(chunks, lines.__getitem__)
    for u in units:
        if u["kind"] == "between":
            every.setdefault(u["file"], {}).update(dict.fromkeys(range(u["start_line"], u["end_line"] + 1), []))
    defs = {}
    for u in units:
        if u["node_type"] is not None:
            defs.setdefault(u["file"], []).append(u)
    for info in infos:
        rel = info["rel_path"]
        for first, last in free_runs(lines[rel], 1, len(lines[rel]), every.get(rel, {})):
            around = [u for u in defs.get(rel, ()) if u["start_line"] <= first <= u["end_line"]]
            name = min(around, key=lambda u: u["end_line"] - u["start_line"])["name"] if around else os.path.basename(rel)
            units.append(new_unit(rel, language_of(rel), name, first, last, lines[rel], count, "sweep"))
    units.sort(key=lambda u: (u["file"], u["start_line"], -u["end_line"], u["name"]))
    return units


def build_rows(root, repo, count):
    """{"e", "g", "h", "h-no3"}: each {"walked", "added", "units", "chunks"} for one checkout."""
    tracked = code_files(root)
    e_files = mirror.walk(root, ROW_E)
    e_units = kinds_e_g(mirror.build_units(root, set(ROW_E), count)[1])
    walked, added, raw = walk_all(root, tracked)
    g_units = kinds_e_g(units_of(root, ROW_E, walked + added, count))
    h = h_units(root, repo, walked + added, count)
    rows = {"e": {"walked": [i["rel_path"] for i in e_files], "added": [], "units": e_units},
            "g": {"walked": [i["rel_path"] for i in walked], "added": [i["rel_path"] for i in added],
                  "walk_raw": raw, "units": g_units},
            "h": {"walked": [i["rel_path"] for i in walked], "added": [i["rel_path"] for i in added], "units": h}}
    for row in rows.values():
        row.update(root=root, repo=repo, chunks=finalize(repo, root, row["units"], count))
    rows["h-no3"] = dict(rows["h"], units=[u for u in h if u.get("part") != 3],
                         chunks=[c for c in rows["h"]["chunks"] if c["part"] != 3])
    return rows


def gate(root, row, offsets, count=None):
    """Every non-blank line of every tracked code file: covered where a final text holds it; else lost, by cause
    not-walked (file never chunked), line-mismatch (inside a piece's lines, held by none), min-chars (a piece
    holds it when the app's 50-character floor is 0), no-piece. gap18: covered lines no piece reads in its
    first 512 tokens."""
    tracked, chunks = code_files(root), row["chunks"]
    lines = {f: read_lines(os.path.join(root, f)) for f in tracked}
    held, spans, chunked = held_lines(chunks, lines.__getitem__), {}, set(row["walked"]) | set(row["added"])
    for c in chunks:
        spans.setdefault(c["file"], set()).update(range(c["start_line"], c["end_line"] + 1))
    reads = {}
    out = {"code_files": len(tracked), "walked": len(row["walked"]), "added": len(row["added"]), "nonblank": 0,
           "covered": 0, "gap18": 0, "lost_lines": {k: [] for k in ("not-walked", "min-chars", "no-piece", "line-mismatch")}}
    for f in tracked:
        floorless = None
        for n, text in enumerate(lines[f], start=1):
            if not text.strip():
                continue
            out["nonblank"] += 1
            if n in held.get(f, {}):
                out["covered"] += 1
                ids = held[f][n]
                for i in ids:
                    if i not in reads:
                        reads[i] = R.read_end_line(chunks[i], offsets)
                out["gap18"] += all(n > reads[i] for i in ids)
                continue
            if f not in chunked:
                cause = "not-walked"
            elif n in spans.get(f, ()):
                cause = "line-mismatch"
            else:
                if floorless is None:
                    with mirror.patched(chunker(), MIN_CHUNK_CHARS=0):
                        floorless = {k for u in units_of(root, ROW_E, [file_info(root, f)], count or (lambda t: 0))
                                     for k in range(u["start_line"], u["end_line"] + 1)}
                cause = "min-chars" if n in floorless else "no-piece"
            out["lost_lines"][cause].append([f, n])
    out["lost"] = {k: len(v) for k, v in out["lost_lines"].items()}
    return out


def pick(run, meta):
    """Step 2: changeset.json and probes.json, written once, before any score."""
    cs = changeset(E.questions("dev"))
    sha = E.publish(os.path.join(run, "changeset.json"), cs)
    print(f"CHANGESET sha256 {sha} size {cs['size']} count {cs['count']}", flush=True)
    pool = probe_pool()
    doc = {"seed": SEED, "pool": len(pool), "pool_by_tag": {t: sum(t in v for v in pool.values()) for t in "TNK"},
           "probes": probes(pool)}
    print(f"PROBES sha256 {E.publish(os.path.join(run, 'probes.json'), doc)} pool {doc['pool']} {doc['pool_by_tag']}")


# ---- scoring driver: one process builds e, g and h, gates them, embeds the union once, then searches and reranks --
SAVED = os.path.join(R.DATA, "runs", "20261122-205222-p4-swap-index")  # R, read only
E_PIN = {"files": 1716, "units": 17764, "units_sha256": "ae63c1ed26cac15e71a5fded4cdf003b4a29f0c6fb9335b7102c7adc79c250f8",
         "index": "06edc04e8144816cdcc09bf8f3f3ab2d9ff51e429e2635196d11255dc5b0bbd0"}
SAMPLE = 500


def stop(text, code=3):
    print(text, flush=True)
    raise SystemExit(code)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class Vectors:
    """Passage vectors by text sha256: R/freeze's store as a start cache (equal embed settings only), then the app's
    embedder; each new vector is one flushed JSONL line (float32, base64), so a resume embeds nothing twice."""

    def __init__(self, path, settings):
        import base64
        import numpy as np
        self.np, self.b64, self.path, self.v, self.app = np, base64, path, {}, None
        freeze = os.path.join(SAVED, "freeze")
        if R.load_json(os.path.join(freeze, "manifest.json"))["settings"]["embed"] == settings:
            texts = [c["text"] for c in R.load_json(os.path.join(freeze, "chunks.json"))]
            self.v.update(zip(map(sha, texts), np.load(os.path.join(freeze, "vectors.npy"))))
        self.seeded, head = len(self.v), json.dumps({"settings": settings}, sort_keys=True)
        if not os.path.exists(path):
            E.W.write_safe(path, head + "\n")
        rows = open(path).read().split("\n")
        if rows[0] != head:
            stop(f"BLOCKED {path} holds other settings")
        for n, line in enumerate(rows[1:-1], start=2):
            try:
                row = json.loads(line)
            except ValueError:
                if n < len(rows) - 1:
                    stop(f"BLOCKED {path} torn at line {n}")
                print(f"vectors: skipped torn last line {n}", flush=True)
                continue
            self.v[row["h"]] = np.frombuffer(base64.b64decode(row["v"]), dtype=np.float32)
        self.reused = len(self.v) - self.seeded

    def __call__(self, texts):
        todo = list(dict.fromkeys(t for t in texts if sha(t) not in self.v))
        if todo and self.app is None:
            self.app = R.app_embedder()[0]
        with open(self.path, "a") as fh:
            for n, text in enumerate(todo, start=1):
                vec = self.np.asarray(self.app([text])[0], dtype=self.np.float32)
                self.v[sha(text)] = vec
                fh.write(json.dumps({"h": sha(text), "v": self.b64.b64encode(vec.tobytes()).decode()}) + "\n")
                fh.flush()
                if n % 256 == 0 or n == len(todo):
                    os.fsync(fh.fileno())
                    E.W.progress(embedded=n, total=len(todo))
        return [self.v[sha(t)] for t in texts]


def index_of(chunks, offsets):
    """swaplab.index_sha before any embedding: the ids and read_end_line E.search would store."""
    import swaplab
    rows = {}
    for c in chunks:
        rows.setdefault(c["repo"], []).append(dict(c, read_end_line=R.read_end_line(c, offsets)))
    return swaplab.index_sha({r: R.fixed_index("hybrid", r, v, None) for r, v in rows.items()})


def corpus_rows(count, repos=R.R4_REPOS):
    out = {}
    for repo in repos:
        E.W.progress(build=repo)
        out[repo] = build_rows(os.path.join(R.DATA, repo), repo, count)
    return out


def check_e(rows, offsets):
    units = [(r, {"files": len(rows[r]["e"]["walked"]), "units": rows[r]["e"]["units"]}) for r in R.R4_REPOS]
    got = {"files": sum(d["files"] for _, d in units), "units": sum(len(d["units"]) for _, d in units),
           "units_sha256": R.units_fingerprint(units),
           "index": index_of([c for r in R.R4_REPOS for c in rows[r]["e"]["chunks"]], offsets)}
    print(f"ROW-E {got} equal {got == E_PIN}", flush=True)
    return got


def coverage(rows, offsets, count):
    """Per row and repo: the gate's counts (lost lines by cause kept in full), plus the whole-class check of part 3."""
    out = {}
    for name in ("e", "g", "h", "h-no3"):
        for repo, rr in rows.items():
            E.W.progress(gate=name, repo=repo)
            out.setdefault(name, {})[repo] = gate(rr[name]["root"], rr[name], offsets, count)
            out[name][repo]["added_files"] = rr[name]["added"] if name != "e" else []
    key = lambda u: (u["file"], u["start_line"], u["end_line"], u["name"], u["text"], u["chunk_text"])  # noqa: E731
    out["part3_not_in_g"] = sum(key(u) not in {key(v) for v in rr["g"]["units"]}
                                for rr in rows.values() for u in rr["h"]["units"] if u.get("part") == 3)
    return out


def score_row(name, chunks, qs, vec, qvec, run, meta, offsets):
    E.W.progress(score=name, questions=len(qs))
    found = E.search(chunks, qs, vec, qvec.__getitem__, offsets)
    scored = [q for q in qs if not q["id"].startswith("PROBE-")]
    scores, ranked, facts = E.jina(scored, found["fused"], found["texts"], os.path.join(run, "jina-cache.jsonl"), meta)
    import swaplab
    parts = {p: [q for q in scored if q["id"] in ids] for p, ids in IDS.items()}
    by_id = {c["id"]: c for idx in found["indexes"].values() for c in idx.chunks}
    out = {"measured": {p: swaplab.measure(pq, found, ranked) for p, pq in parts.items() if pq}, "jina": facts,
           "index": swaplab.index_sha(found["indexes"]), "stored": len(by_id), "ranked": ranked, "scores": scores,
           "fused": {q["id"]: found["fused"][q["id"]] for q in scored},
           "kinds": {i: by_id[i]["kind"] for q in scored for i in [e["id"] for e in ranked[q["id"]]]}}
    probes = [q for q in qs if q["id"].startswith("PROBE-")]
    if probes:
        lines = {}
        hold = lambda e, p: p["line"] in held_lines([by_id[e["id"]]], lambda f: lines.setdefault(  # noqa: E731
            (p["repo"], f), read_lines(os.path.join(R.DATA, p["repo"], f)))).get(p["file"], {})
        out["probes"] = {p["id"]: next((r for r, e in enumerate(found["fused"][p["id"]], 1) if hold(e, p)), None)
                         for p in probes}
    return out, found


IDS = {}


def questions(run):
    qs = {p: E.questions(p) for p in ("dev", "github")}
    IDS.update({p: {q["id"] for q in v} for p, v in qs.items()})
    probes = R.load_json(os.path.join(run, "probes.json"))["probes"]
    return qs, [{"id": p["id"], "repo": p["repo"], "question": p["question"], "file": p["file"], "line": p["line"]}
                for p in probes]


def run1(run, meta):
    for f in ("changeset.json", "probes.json"):
        meta.setdefault("hashed_first", {})[f] = R.sha256_file(os.path.join(run, f))
    count, offsets = E.counter(), R.pinned_offsets()
    rows = corpus_rows(count)
    got = check_e(rows, offsets)
    if got != E_PIN:
        E.publish(os.path.join(run, "row-e-check.json"), dict(E.finish(meta), got=got, want=E_PIN))
        stop("BLOCKED e-rebuild")
    cov = coverage(rows, offsets, count)
    E.publish(os.path.join(run, "coverage.json"), dict(E.finish(meta), coverage=cov, row_e=got))
    lost = {n: sum(sum(v["lost"].values()) for v in cov[n].values()) for n in ("g", "h", "h-no3")}
    print(f"COVERAGE lost {lost} part3_not_in_g {cov['part3_not_in_g']}", flush=True)
    if lost["h"] or lost["h-no3"] or cov["part3_not_in_g"]:
        stop("BLOCKED coverage")
    vec = Vectors(os.path.join(run, "vectors.jsonl"), meta["settings"]["embed"])
    union = [c["text"] for rr in rows.values() for n in ("e", "g", "h") for c in rr[n]["chunks"]]
    print(f"EMBED union {len(set(union))} seeded {vec.seeded} reused {vec.reused}", flush=True)
    vec(union)
    qs, probes = questions(run)
    query = R.app_embedder()[1]
    qvec = {x["question"]: query(x["question"]) for x in qs["dev"] + qs["github"] + probes}
    chunks = {n: [c for r in R.R4_REPOS for c in rows[r][n]["chunks"]] for n in ("e", "g", "h")}
    for name, part in (("e", qs["github"]), ("g", qs["dev"] + qs["github"]), ("h", qs["dev"] + qs["github"] + probes)):
        out, found = score_row(name, chunks[name], part, vec, qvec, run, meta, offsets)
        units = [(r, {"files": len(rows[r][name]["walked"]) + len(rows[r][name]["added"]),
                      "units": rows[r][name]["units"]}) for r in R.R4_REPOS]
        out.update(units_sha256=R.units_fingerprint(units), pieces=len(chunks[name]), units=sum(
            len(d["units"]) for _, d in units), files=sum(d["files"] for _, d in units),
            by_kind={k: sum(c["kind"] == k for c in chunks[name]) for k in sorted({c["kind"] for c in chunks[name]})})
        if name == "e":
            saved = R.load_json(os.path.join(SAVED, "step-e.json"))
            by_id = {c["id"]: c for idx in found["indexes"].values() for c in idx.chunks}
            out["kinds_dev"] = {i: by_id[i]["kind"] for v in saved["ranked"].values() for i in [e["id"] for e in v]}
        print(f"ROW {name} " + json.dumps({p: m["total"] for p, m in out["measured"].items()}), flush=True)
        if name == "h":
            freeze(run, meta, rows, found, qvec, vec, out)
        E.publish(os.path.join(run, f"row-{name}.json"), dict(E.finish(meta), row=name, **out))


def freeze(run, meta, rows, found, qvec, vec, out):
    import numpy as np
    folder = os.path.join(run, "freeze")
    os.makedirs(folder, exist_ok=True)
    stored = [c for r in sorted(found["indexes"]) for c in found["indexes"][r].chunks]
    hashes = {"vectors.npy": E.publish_npy(os.path.join(folder, "vectors.npy"),
                                           np.asarray(vec([c["text"] for c in stored]), dtype=np.float32))}
    units = [(r, {"units": rows[r]["h"]["units"]}) for r in R.R4_REPOS]
    for name, doc in (("units", units), ("chunks", stored), ("query-vectors", {q: list(map(float, v)) for q, v in
                      qvec.items()}), ("legs", found["legs"]), ("fused", found["fused"])):
        hashes[f"{name}.json"] = E.publish(os.path.join(folder, f"{name}.json"), doc)
    doc = dict(E.finish(meta), index=out["index"], units_sha256_note="row-h.json units_sha256", files=hashes,
               stored=len(stored))
    print(f"FREEZE {hashes} manifest {E.publish(os.path.join(folder, 'manifest.json'), doc)}", flush=True)


def run2(run, meta):
    """Row h again: fresh query vectors, 500 fresh passage vectors, the same index, legs and fused lists, then jina
    with an empty cache; flips are hit@5 changes on the 120 and the GitHub 40."""
    import numpy as np
    import swaplab
    folder, checks = os.path.join(run, "freeze"), {}
    manifest, frozen = R.load_json(os.path.join(folder, "manifest.json")), {}
    for name, digest in manifest["files"].items():
        if R.sha256_file(os.path.join(folder, name)) != digest:
            stop(f"BLOCKED frozen {name} changed")
        if name.endswith(".json"):
            frozen[name[:-5]] = R.load_json(os.path.join(folder, name))
    by_text = dict(zip([c["text"] for c in frozen["chunks"]], np.load(os.path.join(folder, "vectors.npy"))))
    embed, query = R.app_embedder()
    sample = random.Random(SEED).sample(sorted(by_text), SAMPLE)
    checks["passage_max_diff"] = swaplab.max_diff(embed(sample), [by_text[t] for t in sample])
    qs, probes = questions(run)
    every = qs["dev"] + qs["github"] + probes
    fresh = {x["question"]: query(x["question"]) for x in every}
    checks["query_max_diff"] = swaplab.max_diff(fresh.values(), [frozen["query-vectors"][q] for q in fresh])
    offsets, rows = R.pinned_offsets(), corpus_rows(E.counter())
    chunks = [c for r in R.R4_REPOS for c in rows[r]["h"]["chunks"]]
    found = E.search(chunks, every, lambda ts: [by_text[t] for t in ts], fresh.__getitem__, offsets)
    ids = lambda legs: {q: {k: [i for i, _ in v] for k, v in p.items()} for q, p in legs.items()}  # noqa: E731
    checks.update(same_index=swaplab.index_sha(found["indexes"]) == manifest["index"],
                  same_fused=found["fused"] == frozen["fused"], same_legs=ids(found["legs"]) == ids(frozen["legs"]))
    if not (checks["same_index"] and checks["same_fused"] and checks["same_legs"]) or max(
            checks["passage_max_diff"], checks["query_max_diff"]) > 1e-5:
        stop(f"BLOCKED (nondeterminism) {checks}", 4)
    scored = qs["dev"] + qs["github"]
    os.makedirs(os.path.join(run, "run-2"), exist_ok=True)
    scores, ranked, facts = E.jina(scored, found["fused"], found["texts"], os.path.join(run, "run-2", "cache.jsonl"), meta)
    one = R.load_json(os.path.join(run, "row-h.json"))
    hit = lambda q, rk: R.in_top5(R.first_hit_rank(q, rk[q["id"]], k=50, hit=R.span_hit))  # noqa: E731
    checks.update(score_max_diff=swaplab.max_diff([scores[q["id"]] for q in scored], [one["scores"][q["id"]] for q in scored]),
                  flips=sorted(q["id"] for q in scored if hit(q, ranked) != hit(q, one["ranked"])),
                  same_order=sum(ranked[q["id"]] == one["ranked"][q["id"]] for q in scored), questions=len(scored))
    out = dict(E.finish(meta), checks=checks, jina=facts, scores=scores, ranked=ranked)
    print(f"RUN 2 {checks} sha {E.publish(os.path.join(run, 'run-2', 'jina.json'), out)}", flush=True)


def trial(run, meta, tag):
    """Kill drill: row h of requests and flask, their first 8 questions, its own jina cache."""
    count, offsets = E.counter(), R.pinned_offsets()
    rows = corpus_rows(count, ("requests", "flask"))
    qs = [q for q in E.questions("dev") + E.questions("github") if q["repo"] in rows][:8]
    vec = Vectors(os.path.join(run, "vectors.jsonl"), meta["settings"]["embed"])
    qvec = {x["question"]: R.app_embedder()[1](x["question"]) for x in qs}
    found = E.search([c for r in rows for c in rows[r]["h"]["chunks"]], qs, vec, qvec.__getitem__, offsets)
    scores, ranked, facts = E.jina(qs, found["fused"], found["texts"], os.path.join(run, f"trial-{tag}.jsonl"), meta)
    digest = sha(json.dumps([scores, ranked], sort_keys=True))
    E.publish(os.path.join(run, f"trial-{tag}.json"), dict(E.finish(meta), scores=scores, ranked=ranked, jina=facts,
                                                          digest=digest))
    print(f"TRIAL {tag} {facts} digest {digest}", flush=True)


def bar(run, meta):
    """The five bar parts (fixed in the brief before run 1), then information that is never part of the verdict."""
    from statistics import median
    rows = {n: R.load_json(os.path.join(run, f"row-{n}.json")) for n in "egh"}
    cov, two = R.load_json(os.path.join(run, "coverage.json"))["coverage"], R.load_json(
        os.path.join(run, "run-2", "jina.json"))["checks"]
    cs, base = R.load_json(os.path.join(run, "changeset.json")), R.load_json(os.path.join(SAVED, "baseline.json"))
    step_e = R.load_json(os.path.join(SAVED, "step-e.json"))
    qs = {q["id"]: q for p in ("dev", "github") for q in E.questions(p)}
    dev, gh = [q for q in qs if q.startswith("R4") or q.startswith("R5")], [q for q in qs if q.startswith("R7")]
    hit = lambda q, ranked: R.in_top5(R.first_hit_rank(qs[q], ranked[q], k=50, hit=R.span_hit))  # noqa: E731
    ranked = {"e": {**step_e["ranked"], **rows["e"]["ranked"]}, "g": rows["g"]["ranked"], "h": rows["h"]["ranked"]}
    hits = {n: {q: hit(q, ranked[n]) for q in dev + gh} for n in "egh"}
    hits["6d"] = {q: v["hit"] for p in ("dev", "github") for q, v in base["measured"][p]["questions"].items()}
    f_ranked = R.load_json(os.path.join(SAVED, "run-1", "jina.json"))["ranked"]
    hits["f"] = {q: hit(q, f_ranked) for q in gh}
    if [sum(hits["e"][q] for q in dev), sum(hits["6d"][q] for q in dev), sum(hits["6d"][q] for q in gh)] != [85, 99, 28]:
        stop("BRIEF-WRONG saved totals differ from 85, 99, 28")
    sets = {"github": gh, "changeset": cs["ids"], "rest": [q for q in dev if q not in cs["ids"]], "dev120": dev,
            **{f"changeset-{k}": [q for q in cs["ids"] if k in cs["reasons"][q]] for k in "TBXC"}}

    def flip(a, b, ids):
        fixes, losses = [q for q in ids if hits[a][q] and not hits[b][q]], [q for q in ids if hits[b][q] and not hits[a][q]]
        lang = {}
        for kind, group in (("fixes", fixes), ("losses", losses)):
            for q in group:
                lang.setdefault(qs[q]["language"], {"fixes": 0, "losses": 0})[kind] += 1
        return {"fixes": fixes, "losses": losses, "by_language": lang, "p": R.sign_test(len(fixes), len(losses))}
    lost = {n: sum(sum(v["lost"].values()) for v in cov[n].values()) for n in ("h", "h-no3")}
    cs_flip, rest_flip = flip("h", "6d", sets["changeset"]), flip("h", "e", sets["rest"])
    flags = {"1 coverage h and h-no3 lose 0": lost == {"h": 0, "h-no3": 0},
             "2 GitHub h >= 28/40": sum(hits["h"][q] for q in gh) >= 28,
             "3 change set h fixes > losses vs old 6d": len(cs_flip["fixes"]) > len(cs_flip["losses"]),
             "4 rest of 120 h losses <= fixes vs e": len(rest_flip["losses"]) <= len(rest_flip["fixes"]),
             "5 run 2 of h 0 flips": not two["flips"] and two["score_max_diff"] <= 1e-4}
    verdict = "KEEP-CANDIDATE" if all(flags.values()) else "NOT KEPT: " + ", ".join(k for k, v in flags.items() if not v)
    totals = {n: {s: sum(hits[n][q] for q in ids if q in hits[n]) for s, ids in sets.items()} for n in hits}
    steps = {f"{a} vs {b}": {s: flip(a, b, sets[s]) for s in sets} for a, b in (("g", "e"), ("h", "g"), ("h", "e"),
                                                                                   ("h", "6d"))}
    kinds = {n: {**rows[n]["kinds"], **rows[n].get("kinds_dev", {})} for n in "egh"}
    per_kind = {}
    for n in "egh":
        firsts = [next(x for x in ranked[n][q][:5] if R.span_hit(x, qs[q])) for q in dev + gh if hits[n][q]]
        per_kind[n] = {"hits": {k: sum(kinds[n][x["id"]] == k for x in firsts) for k in sorted({kinds[n][x["id"]] for x in firsts})},
                       "median_hit_width": median(x["end_line"] - x["start_line"] + 1 for x in firsts)}
    owners = {}
    for q in sorted(set(steps["h vs e"]["dev120"]["losses"] + steps["h vs e"]["github"]["losses"] +
                        steps["h vs 6d"]["dev120"]["losses"] + steps["h vs 6d"]["github"]["losses"])):
        gold = qs[q]
        with open(os.path.join(R.DATA, gold["repo"], gold["file"]), encoding="utf-8", errors="replace") as fh:
            body = [b for b in class_bodies(fh.read(), gold["file"]) if b[0] <= gold["start_line"] <= b[1]]
        own = lambda x: ("test" if is_test(x["file"]) else "same-class" if body and x["file"] == gold["file"]  # noqa: E731
                         and x["start_line"] <= body[-1][1] and x["end_line"] >= body[-1][0] else "other")
        owners[q] = [f"{own(x)}:{kinds['h'][x['id']]}:{x['file']}:{x['start_line']}-{x['end_line']}" for x in ranked["h"][q][:5]]
    probes = rows["h"]["probes"]
    out = dict(E.finish(meta), flags=flags, verdict=verdict, totals=totals, top50={n: {p: m["total"]["top50"] for p, m in
               rows[n]["measured"].items()} for n in "egh"}, steps=steps, per_kind=per_kind, owners=owners,
               probes={"in_top50": sum(v is not None for v in probes.values()), "of": len(probes), "ranks": probes},
               run2=two, coverage_lost=lost)
    print(f"BAR sha {E.publish(os.path.join(run, 'bar.json'), out)}\nFLAGS {json.dumps(flags)}\nVERDICT {verdict}")


if __name__ == "__main__":
    what, run_dir, *rest = sys.argv[1:]
    meta = E.start()
    meta["lane_code"]["coverage"] = {f: R.sha256_file(os.path.join(HERE, f)) for f in sorted(os.listdir(HERE))
                                     if f.endswith((".py", ".sh"))}
    {"pick": pick, "trial": trial, "run1": run1, "run2": run2, "bar": bar}[what](run_dir, meta, *rest)
