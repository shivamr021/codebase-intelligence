"""R8 run H: on row N, every piece's text starts with its own `file :: name` header; the 77 units the header pushes
over 512 are re-cut into headed windows (owner OQ2 (a)). The index and vectors are rebuilt with N's embedder, keyword
code and settings; jina and every later row-N step stay fixed. Nothing is tuned; the keep/drop decision is the owner's.
Steps, each its own process:
  parity  (run.sh)  --source RUN --manifest MANIFEST-r10.json --manifest-r9 MANIFEST-r9.json --base R10-BASE --run H
          header off, fresh embed, rebuilt search, N's saved jina scores -> H/parity/parity-h.json (parity_ok)
  build   (run.sh)  --source RUN --manifest-r9 MANIFEST-r9.json --run H --n 1|2        -> H/run-<n>/index/
  score   (run.sh)  --source RUN --manifest ... --manifest-r9 ... --base R10-BASE --run H --n 1|2 --sets <list>
  judge   (plain)   --run H --sets dev | heldout,github,r10                            -> dev-verdict.json | confirm.json
  report  (plain)   --run H
Top level imports the standard library only; models, score_r10, gte_e, run.py, index.py and shared/ load inside a step,
each after its pin."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
R8 = os.path.join(LAB, "swap-rerun", "r8")
SHARED = os.path.join(LAB, "shared")
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
if SHARED not in sys.path:
    sys.path.append(SHARED)
RUNS = os.path.join(SHARED, "data", "runs")
SOURCE_RUN = os.path.join(RUNS, "20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(RUNS, "20261125-022948-p4-r8-r10-base")
PROTO = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes"
BRIEF = os.path.join(PROTO, "split-p4", "LANE-R8-H-N.md")
RULING = os.path.join(PROTO, "reports", "RULING-R8-H-N.md")
CAP = 512
FIELDS = ("repo", "file", "name", "language", "unit_start", "kind", "part", "unit")
FREE = ("between", "sweep")  # run.py:32
SETS, R9_SETS, UNSEEN = ("dev", "heldout", "github", "r10"), ("dev", "heldout", "github"), ("heldout", "github", "r10")
WANT = {"dev": 100, "heldout": 32, "github": 33, "r10": 40}
N_TOTALS = {"dev": [80, 100], "heldout": [20, 32], "github": [23, 33], "r10": [20, 40]}
EMBED_MODEL = {"id": "Qdrant/bge-small-en-v1.5-onnx-Q", "revision": "aa8f8b060edb00e03bfdd08813a2949946c8ba55"}
EMBED_WEIGHTS = "51f1bd0addd6e859e42c2c8021a5e5461385bb676a649f4b269aa445449f2431"
TOKENIZER_SHA = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"
BM25_SHA = "c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7827"
KEYWORD = {"RRF_K": 60, "RRF_PER_LEG": 50, "DEPTH": 50, "LEG_DEPTH": 200}
TOKENIZER = os.path.join(SHARED, "data", "tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55", "tokenizer.json")
PINNED = {  # LANE-R8-H-N.md:61, checked before the pinned file is imported
    "swap-rerun/r8/score_r10.py": "930d00ab1b0d31fc21e54b1bb0774374aad43802c07cc1dede228b63d5431ddc",
    "swap-rerun/r8/gte_e.py": "9e8494168598a8ec750c46d4ff86e45900026fb79dbd0aed8c08cd7a38f83def",
    "swap-rerun/index/engine.py": "9928dc73739e1e88153109dc86403dadffbde490aae1ea03a1b43e223eb25ab1",
    "shared/rerank.py": "68a650e79e13de72c727020c2d38e5b7a3914be1d6759798c5f07696a9185920",
    "shared/retrieval.py": "f5d09745d27163f630bc59549c013295cc6b6574a55ea15a80e7e69bcfdd4795",
    "shared/bm25.py": BM25_SHA,
    "code-models/wrapper_r7.py": "380a1251746e4e2d503f204f9c1f9a4c0d26cb5ec20b93e361ca1f0cc852d57a",
    "swap-rerun/fixplan/index.py": "5d3c39be88ec812da856a821fdb7244f047e11dc58f6f93c90a56f9a21a2da23",
    "swap-rerun/fixplan/run.py": "16301d403d89e45f2a55f9a18e54529baf552ee46c19813ffc175bf34bd63f47",
    "swap-rerun/fixplan/rescore.py": "bcc7ae19a907d177c2c034aa64adb28762d69ab66b154443944b2cebed4b9a6d",
    "swap-rerun/fixplan/collapse.py": "eb257c9c4de24835f106ca0c1e4fd80e0057c353da548323b60e409cf9bf7851",
    "swap-rerun/coverage/coverage.py": "0690d64d7fda93dfb9b792f8c251a941fb04a24e8fffd974fa3078ae8bd8e119",
    "shared/data/tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55/tokenizer.json": TOKENIZER_SHA,
    "line-windows/main.py": "3e55805515fe59a7be0c8dd4b643384569c386621ed420acd058637ed87da77c"}
R10_RESULT_SHA = "ed5b7f6afabdcace3f7c3a3c11ce341e52560c24145b4b52b78684e136849dd9"
R10_PARITY_SHA = "8fdcb3a3a0fdaa532fa1050ac37669f502bc1224fb23f7ad7a47e67de664e121"
# Rule 6 (LANE-R8-H-N.md:70): per repo (pieces, already, headed, crossing, after); never changed after a run.
EXPECTED = {"chartjs": (2385, 240, 2145, 6, 2391), "excalidraw": (10820, 1946, 8874, 54, 10874),
            "flask": (737, 158, 579, 2, 739), "requests": (479, 79, 400, 2, 481), "zod": (6769, 599, 6170, 13, 6782)}
EXPECTED_TOTAL = (21190, 3022, 18168, 77, 21267)
RECUT_WINDOWS, BODY_UNCHANGED, OVER512, UNCHANGED_TEXTS = 154, 21113, 70, 3012
ORACLE_UNITS, ORACLE_WINDOWS = 1250, 4272
VEC_TOL, SCORE_TOL = 1e-5, 1e-4
AT_RISK = {"recut": ("R4-python-12", "R10-python-02"),
           "names gold stem or unit via the header": ("R4-python-03", "R4-python-17", "R4-typescript-17", "R4-tsx-02"),
           "names a word already in the unit": ("R4-javascript-02", "R4-tsx-06", "R4-tsx-12", "R4-tsx-20",
                                                "R4-python-16"),
           "named unseen at-risk hit": ("R7-javascript-01",),
           "plausible fixes (information only)": ("R4-tsx-04", "R4-typescript-18", "R5-typescript-01",
                                                  "R5-typescript-07", "R10-typescript-04")}
EXPECTATION = ("dev reach about 1 (R4-tsx-04) against 80 hits whose input changes, so part 1, which needs at least 6 "
               "counted fixes even with 0 losses, is expected to fail; a label, it changes nothing")


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`; the message starts with the gate's word."""


def _sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _me():
    return _sha_file(os.path.abspath(__file__))


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _inside(path, root):
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or p.startswith(r + os.sep)


def _say(line):
    print(line, flush=True)


def _publish(path, doc):
    """Write-once for the plain steps: temp file, fsync, os.link (an existing name raises FileExistsError)."""
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc))
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.link(tmp, path)
    finally:
        os.unlink(tmp)
    return _sha_file(path)


def _score_r10():
    if R8 not in sys.path:
        sys.path.append(R8)
    import score_r10
    if os.path.realpath(score_r10.__file__) != os.path.realpath(os.path.join(R8, "score_r10.py")):
        raise Blocked(f"module score_r10 is {score_r10.__file__}")
    return score_r10


def _gte_e():
    if R8 not in sys.path:
        sys.path.append(R8)
    import gte_e
    if os.path.realpath(gte_e.__file__) != os.path.realpath(os.path.join(R8, "gte_e.py")):
        raise Blocked(f"module gte_e is {gte_e.__file__}")
    return gte_e


def _run_py():
    """fixplan/run.py loaded read only by path, inside a step (it imports retrieval at module level, run.py:25)."""
    spec = importlib.util.spec_from_file_location("h_fixplan_run", os.path.join(FIXPLAN, "run.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- seam H ----------------------------------------------------------------------------------------------------------

def _recut(p, head, source, count, split, cap):
    """The windows of piece p: the splitter of index.py:65-66, sized with the header (the headed text recounted),
    each window headed and carrying p's fields and `recut`."""
    windows = split(lambda t, head=head: count(head + t), 0, p["language"])(source, p["start_line"], p["end_line"], cap)
    base = {k: p[k] for k in FIELDS}
    if "app_name" in p:
        base["app_name"] = p["app_name"]
    return [dict(base, start_line=s, end_line=e, text=head + body, recut=[p["start_line"], p["end_line"]])
            for s, e, body in windows]


def header(pieces, lines_of, count, split, cap=CAP, mode="a"):
    """(headed pieces, log). Rules 2-6: every piece's text starts with its own `file :: name` header once; a piece
    already starting with it is unchanged; a piece that counts <= cap alone and > cap with the header (recounted) is
    replaced by the splitter's windows, sized with the header, each headed and holding `recut`."""
    if mode == "off":
        return [dict(p) for p in pieces], {"mode": "off", "pieces": len(pieces), "already": 0, "headed": 0,
                                           "crossing": 0, "after": len(pieces), "recut": []}
    if mode != "a":
        raise Blocked(f"mode {mode}: only a (owner OQ2) or off")
    import retrieval as R
    out, recut, already = [], [], 0
    for p in pieces:
        head = R.name_header(p["file"], p["name"]) + "\n"
        text = p["text"]
        if text.startswith(head):
            already += 1
            out.append(dict(p))
            continue
        n_count = count(text)
        if n_count <= cap:
            h_count = count(head + text)
            if h_count > cap:
                lines = lines_of(p["file"])
                if text != "\n".join(lines[p["start_line"] - 1:p["end_line"]]):
                    raise Blocked(f"text-recipe {p['file']}:{p['start_line']}-{p['end_line']}")
                windows = _recut(p, head, "\n".join(lines), count, split, cap)
                if len(windows) < 2:
                    raise Blocked(f"recut {p['file']}:{p['start_line']}-{p['end_line']} gives {len(windows)} window")
                out += windows
                recut.append({"id": R.fixed_chunk_id(p["repo"], p), "file": p["file"], "name": p["name"],
                              "lines": [p["start_line"], p["end_line"]], "kind": p.get("kind"), "n_count": n_count,
                              "headed_count": h_count, "windows": [[w["start_line"], w["end_line"]] for w in windows]})
                continue
        out.append(dict(p, text=head + text))
    return out, {"mode": "a", "pieces": len(pieces), "already": already, "headed": len(pieces) - already,
                 "crossing": len(recut), "after": len(out), "recut": recut}


# --- seam E ----------------------------------------------------------------------------------------------------------

def one_question(pieces, lookup, record, meta, cache_dir, header_on):
    """One question end to end: the header rule (on, mode a; or off), then score_r10._score (query vector, E.search,
    fusion and cut, E.jina with a new cache in `cache_dir`) and score_row."""
    import retrieval as R
    S = _score_r10()
    ix = S._load("index")
    E = ix.C.E
    count, offsets = ix._tools()
    if header_on:
        root, lines = os.path.join(R.DATA, record["repo"]), {}

        def lines_of(file):
            if file not in lines:
                lines[file] = ix.C.read_lines(os.path.join(root, file))
            return lines[file]
        used, log = header(pieces, lines_of, count, E.line_windows())
    else:
        used, log = header(pieces, None, count, None, mode="off")
    ctx = {"E": E, "pieces": used, "piece_embed": lookup, "offsets": offsets, "meta": meta}
    qvec, found, scores, ranked, facts = S._score(ctx, [record], cache_dir, S.DEPTH)
    qid = record["id"]
    hit5, rank = S.score_row(ranked[qid], record)
    return {"pieces": used, "log": log, "fused": found["fused"][qid], "ranked": ranked[qid], "scores": scores[qid],
            "hit5": hit5, "first_hit_rank": rank, "facts": facts}


# --- seam V ----------------------------------------------------------------------------------------------------------

def verdict_dev(rows, run1, run2):
    """Parts 1, 2, 4, 5 on dev rows {id: {language, n_hit5, h_hit5}}: flips through score_r10.flips (gte_e.flip_ids)
    on the run-1 and run-2 rows, the verdict through gte_e.verdict (its `gte_hit5` column holds H's hit5)."""
    G = _gte_e()
    if sorted(rows) != sorted(run1) or any(rows[q]["h_hit5"] != run1[q]["hit5"] for q in rows):
        raise Blocked("rows: H's hit5 differs from the run-1 rows")
    flips = G.flip_ids(run1, run2)
    return G.verdict({q: {"language": r["language"], "n_hit5": r["n_hit5"], "gte_hit5": r["h_hit5"]}
                      for q, r in rows.items()}, flips)


def part3(totals):
    return _gte_e().part3(totals)


# --- seam P ----------------------------------------------------------------------------------------------------------

def pin_gate(live):
    saved = _json(os.path.join(SOURCE_RUN, "result.json"))["settings"]["embed"]
    emb = live.get("embed")
    if (not isinstance(emb, dict) or emb != saved or emb.get("model") != EMBED_MODEL
            or emb.get("weights_sha256") != EMBED_WEIGHTS or emb.get("batch") != 1 or emb.get("max_length") != 512):
        raise Blocked("pin embed settings differ from the source run's or from the pinned bge")
    if live.get("tokenizer_sha256") != TOKENIZER_SHA:
        raise Blocked(f"pin tokenizer sha256 {live.get('tokenizer_sha256')} != {TOKENIZER_SHA}")
    if any(live.get(k) != v for k, v in KEYWORD.items()) or live.get("bm25_sha256") != BM25_SHA:
        raise Blocked("pin keyword or fusion setting differs: "
                      + str({k: live.get(k) for k in list(KEYWORD) + ["bm25_sha256"]}))
    if live.get("LIMIT") != 512 or live.get("cap") != CAP:
        raise Blocked(f"pin cap LIMIT {live.get('LIMIT')} cap {live.get('cap')} != 512")
    return "ok"


# --- seam O ----------------------------------------------------------------------------------------------------------

def read_once(run, name):
    if name == "dev":
        return name
    if name not in UNSEEN:
        raise Blocked(f"read-once unknown set {name}")
    path = os.path.join(run, "dev-verdict.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"read-once {name}: no readable {path} ({type(err).__name__})")
    if not isinstance(doc, dict) or doc.get("header_h_sha256") != _me():
        raise Blocked(f"read-once {name}: dev-verdict.json was not written by this header_h.py")
    if doc.get("brief_sha256") != _sha_file(BRIEF) or doc.get("ruling_sha256") != _sha_file(RULING):
        raise Blocked(f"read-once {name}: brief-changed (brief or ruling sha256 differs from dev-verdict.json)")
    want = doc.get("result_sha256") or {}
    for rel in ("run-1/dev/result.json", "run-2/dev/result.json"):
        file = os.path.join(run, rel)
        if not isinstance(want.get(rel), str) or not os.path.isfile(file) or _sha_file(file) != want[rel]:
            raise Blocked(f"read-once {name}: {rel} differs from its dev-verdict.json sha256")
    if not isinstance(doc.get("part4"), dict) or doc["part4"].get("holds") is not True:
        raise Blocked(f"read-once {name}: dev part 4 (run-2 flips) does not hold")
    return name


def _sets(text):
    names = [s for s in text.split(",") if s]
    if not names or any(s not in SETS for s in names) or len(set(names)) != len(names):
        raise Blocked(f"sets {text}: want dev or a list of {list(UNSEEN)}")
    if "dev" in names and len(names) > 1:
        raise Blocked(f"sets-mixed {text}: dev is judged alone, before any other set")
    return [s for s in SETS if s in names]


def _parity_gate(run):
    path = os.path.join(run, "parity", "parity-h.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {path} missing or unreadable: {type(err).__name__}")
    if not isinstance(doc, dict) or doc.get("parity_ok") is not True:
        raise Blocked(f"parity {path} does not say parity_ok: true")
    return doc


# --- step plumbing (runtime evidence; every check is a STOP with its own BLOCKED text) ------------------------------

def _pins():
    for rel, want in PINNED.items():
        path = os.path.join(LAB, rel)
        got = _sha_file(path) if os.path.isfile(path) else "missing"
        if got != want:
            raise Blocked(f"pin-code {path} sha256 {got} != {want}")
        _say(f"PIN {path} {got} ok")
    for path, want in ((os.path.join(R10_BASE, "run-1", "result.json"), R10_RESULT_SHA),
                       (os.path.join(R10_BASE, "parity", "parity.json"), R10_PARITY_SHA)):
        got = _sha_file(path) if os.path.isfile(path) else "missing"
        if got != want:
            raise Blocked(f"pin-code {path} sha256 {got} != {want}")
        _say(f"PIN {path} {got} ok")


def _stamp():
    doc = {"header_h_sha256": _me(), "brief_sha256": _sha_file(BRIEF), "ruling_sha256": _sha_file(RULING),
           "tests_sha256": {f: _sha_file(os.path.join(R8, f)) for f in ("test_header_h.py", "test_header_h_e2e.py")}}
    _say(f"HEADER_H sha256 {doc['header_h_sha256']}")
    _say(f"BRIEF sha256 {doc['brief_sha256']} RULING sha256 {doc['ruling_sha256']}")
    _say("TESTS sha256 " + " ".join(f"{k} {v}" for k, v in doc["tests_sha256"].items()))
    return doc


def _model_setup(a):
    """Pins, check_source, brief pin, score_r10._setup (E.start, settings, MANIFEST-r9, N's 21190 pieces), pin gate."""
    _pins()
    S = _score_r10()
    S.check_source(a.source)
    stamp = _stamp()
    ctx = S._setup(a)
    E, R = ctx["E"], ctx["R"]
    import rerank as RR
    live = {"embed": ctx["meta"]["settings"]["embed"], "tokenizer_sha256": _sha_file(R.TOKENIZER),
            "RRF_K": R.RRF_K, "RRF_PER_LEG": R.RRF_PER_LEG, "DEPTH": RR.DEPTH, "LEG_DEPTH": E.W.LEG_DEPTH,
            "LIMIT": R.LIMIT, "cap": CAP, "bm25_sha256": _sha_file(os.path.join(SHARED, "bm25.py"))}
    _say(f"PIN-GATE {pin_gate(live)} " + json.dumps({k: v for k, v in live.items() if k != "embed"}, sort_keys=True))
    ctx["meta"]["lane_code"] = dict(ctx["meta"].get("lane_code", {}), header_h=stamp)
    if len(ctx["pieces"]) != 21190:
        raise Blocked(f"pieces {len(ctx['pieces'])} != 21190")
    ctx["S"], ctx["ix"], ctx["stamp"] = S, S._load("index"), stamp
    return ctx


def _lines_cache(ix, R):
    cache = {}

    def lines_for(repo):
        def lines_of(file):
            key = (repo, file)
            if key not in cache:
                cache[key] = ix.C.read_lines(os.path.join(R.DATA, repo, file))
            return cache[key]
        return lines_of
    return lines_for


def _apply(ctx, mode, lines_for):
    """The header rule per repo, in ctx["pieces"] order: (headed list, {repo: log}, {repo: N pieces})."""
    E, ix = ctx["E"], ctx["ix"]
    count, split = ix._tools()[0], E.line_windows()
    before = {}
    for p in ctx["pieces"]:
        before.setdefault(p["repo"], []).append(p)
    if [p for repo in before for p in before[repo]] != ctx["pieces"]:
        raise Blocked("header-order: ctx pieces are not grouped by repo")
    out, logs = [], {}
    for k, repo in enumerate(before, start=1):
        got, logs[repo] = header(before[repo], lines_for(repo), count, split, mode=mode)
        out += got
        E.W.progress(header=k, total=len(before))
    return out, logs, before


def _counts_rule6(logs, mode):
    keys = ("pieces", "already", "headed", "crossing", "after")
    total = [0] * 5
    for repo, log in logs.items():
        got = tuple(log[k] for k in keys)
        total = [x + y for x, y in zip(total, got)]
        _say(f"HEADER {repo} pieces {got[0]} already {got[1]} headed {got[2]} crossing {got[3]} after {got[4]}")
        if mode == "a" and got != EXPECTED.get(repo):
            raise Blocked(f"header-count {repo} {got} != {EXPECTED.get(repo)}")
    _say(f"HEADER total pieces {total[0]} already {total[1]} headed {total[2]} crossing {total[3]} after {total[4]}")
    windows = sum(len(c["windows"]) for log in logs.values() for c in log["recut"])
    _say(f"RECUT windows {windows}")
    if mode == "a":
        if tuple(total) != EXPECTED_TOTAL:
            raise Blocked(f"header-count total {tuple(total)} != {EXPECTED_TOTAL}")
        if windows != RECUT_WINDOWS:
            raise Blocked(f"header-count recut windows {windows} != {RECUT_WINDOWS}")
        for log in logs.values():
            for c in log["recut"]:
                if len(c["windows"]) < 2:
                    raise Blocked(f"recut {c['id']}")
    return {"total": dict(zip(keys, total)), "recut_windows": windows}


def _checks(ctx, out, logs, before, mode, lines_for, n_texts):
    """Rules 7, 8, 8a and 9 on the headed list; each miss is a STOP. Returns the summary for header/gate files."""
    R, E, ix = ctx["R"], ctx["E"], ctx["ix"]
    count, offsets = ix._tools()
    split = E.line_windows()
    rid = lambda p: R.fixed_chunk_id(p["repo"], p)  # noqa: E731
    after = {}
    for p in out:
        after.setdefault(p["repo"], []).append(p)
    unchanged = recut_ok = 0
    gate = {"test_files_indexed": 0, "test_signal_failures": 0, "lost_library_lines": 0, "line_mismatch": 0,
            "gap18": 0}
    over, multi = 0, 0
    for k, repo in enumerate(before, start=1):
        lines_of, rows, crossing = lines_for(repo), after[repo], iter(logs[repo]["recut"])
        nxt, j = next(crossing, None), 0
        for p in before[repo]:
            head = R.name_header(p["file"], p["name"]) + "\n"
            if (mode == "a" and nxt is not None and not p["text"].startswith(head)
                    and (p["file"], p["name"], [p["start_line"], p["end_line"]]) == (nxt["file"], nxt["name"],
                                                                                    nxt["lines"])):
                for w in rows[j:j + len(nxt["windows"])]:
                    body = w["text"][len(head):] if w["text"].startswith(head) else None
                    if (w.get("recut") != nxt["lines"] or body is None
                            or body != "\n".join(lines_of(w["file"])[w["start_line"] - 1:w["end_line"]])):
                        raise Blocked(f"header-body recut {rid(w)}")
                    recut_ok += 1
                j += len(nxt["windows"])
                nxt = next(crossing, None)
                continue
            q = rows[j]
            j += 1
            strip = lambda t: t[len(head):] if t.startswith(head) else t  # noqa: E731
            if {x: v for x, v in q.items() if x != "text"} != {x: v for x, v in p.items() if x != "text"} or (
                    strip(q["text"]) != strip(p["text"])):
                raise Blocked(f"header-body {rid(q)}")
            unchanged += 1
            if count(p["text"]) <= CAP and (count(q["text"]) > CAP
                                            or R.read_end_line(q, offsets) != q["end_line"]):
                raise Blocked(f"cap {rid(q)}")
        if j != len(rows) or nxt is not None:
            raise Blocked(f"header-body {repo}: walked {j} of {len(rows)} pieces")
        for q in rows:
            head = R.name_header(q["file"], q["name"]) + "\n"
            if mode == "a" and (not q["text"].startswith(head) or q["text"].startswith(head + head)):
                raise Blocked(f"header {rid(q)}")
            n = count(q["text"])
            if q.get("recut") and (n > CAP or R.read_end_line(q, offsets) != q["end_line"]):
                raise Blocked(f"cap {rid(q)}")
            if n > CAP:
                over += 1
                multi += q["end_line"] > q["start_line"]
        root = os.path.join(R.DATA, repo)
        full, off = ix.gate_n(root, rows), ix.gate_n(root, [p for p in rows if p["kind"] not in FREE])
        for key, v in zip(gate, (len(full["test_files_indexed"]), len(full["test_signal_failures"]),
                                 sum(full["lost"].values()), off["lost"]["line-mismatch"], full["gap18"])):
            gate[key] += v
        cov = lambda ps: {(p["repo"], p["file"], n) for p in ps  # noqa: E731
                          for n in range(p["start_line"], p["end_line"] + 1)}
        if cov(before[repo]) != cov(rows):
            raise Blocked(f"header-invariant {repo}")
        E.W.progress(header=k, total=len(before), phase="gate")
    if mode == "a":
        _say(f"HEADER-BODY unchanged {unchanged}/{BODY_UNCHANGED} recut {recut_ok}/{RECUT_WINDOWS}")
        if (unchanged, recut_ok) != (BODY_UNCHANGED, RECUT_WINDOWS):
            raise Blocked(f"header-body counts {unchanged} {recut_ok}")
    else:
        _say(f"HEADER-BODY off: unchanged {unchanged}/{len(out)}")
    _say("GATE " + json.dumps(gate))
    if any(gate.values()):
        raise Blocked(f"gate {gate}")
    _say(f"OVER512 {over}")
    _say(f"OVER512 multi-line {multi}")
    if over != OVER512 or multi != 0:
        raise Blocked(f"cap OVER512 {over} multi-line {multi}")
    oracle = _recut_oracle(ctx, before, lines_for, count, split)
    texts = list(dict.fromkeys(p["text"] for p in out))
    known = set(n_texts)
    same = sum(t in known for t in texts)
    _say(f"TEXTS unique {len(texts)} unchanged-from-N {same}")
    if same != (UNCHANGED_TEXTS if mode == "a" else len(n_texts)):
        raise Blocked(f"texts unchanged-from-N {same}")
    info = _index_info(ctx, before, after)
    return {"gate": gate, "over512": over, "over512_multi_line": multi, "body_unchanged": unchanged,
            "recut_windows_checked": recut_ok, "oracle": oracle, "texts_unique": len(texts),
            "texts_unchanged_from_n": same, "index": info}, texts


def _recut_oracle(ctx, before, lines_for, count, split):
    """Rule 8a: header_h's re-cut on each of N's units over 512 gives N's windows (lines; window 1 = head + N's text,
    windows 2+ = N's text)."""
    R, ix = ctx["R"], ctx["ix"]
    units_dir, units_n, windows_n, equal = os.path.join(FIXPLAN, "index-n"), 0, 0, 0
    for repo in before:
        root = os.path.join(R.DATA, repo)
        units = ix.load_units_n(units_dir, repo, root)
        by_unit = {}
        for p in before[repo]:
            by_unit.setdefault(p["unit"], []).append(p)
        lines_of = lines_for(repo)
        for n, u in enumerate(units):
            if u["tokens"] <= R.LIMIT:
                continue
            units_n += 1
            head = R.name_header(u["file"], u["name"]) + "\n"
            p = {"repo": repo, "file": u["file"], "name": u["name"], "language": u["language"],
                 "unit_start": u["start_line"], "kind": u.get("kind"), "part": u.get("part"), "unit": n,
                 "start_line": u["start_line"], "end_line": u["end_line"]}
            got = _recut(p, head, "\n".join(lines_of(u["file"])), count, split, CAP)
            want = by_unit.get(n, [])
            windows_n += len(want)
            if len(got) != len(want):
                raise Blocked(f"recut-oracle {repo}:{u['file']}:{u['start_line']} windows {len(got)} != {len(want)}")
            for i, (g, w) in enumerate(zip(got, want)):
                text = head + w["text"] if i == 0 else w["text"]
                if (g["start_line"], g["end_line"], g["text"]) != (w["start_line"], w["end_line"], text):
                    raise Blocked(f"recut-oracle {R.fixed_chunk_id(repo, w)}")
                equal += 1
    _say(f"RECUT-ORACLE units {units_n} windows {windows_n} equal {equal}")
    if (units_n, windows_n, equal) != (ORACLE_UNITS, ORACLE_WINDOWS, ORACLE_WINDOWS):
        raise Blocked(f"recut-oracle counts {units_n} {windows_n} {equal}")
    return {"units": units_n, "windows": windows_n, "equal": equal}


def _index_info(ctx, before, after):
    """Information only: RepoIndex stored/deduped and BM25 docs/avgdl per repo, N's list and H's list; NAMES."""
    R = ctx["R"]
    from bm25 import BM25Index
    out = {}
    for repo in before:
        row = {}
        for side, ps in (("N", before[repo]), ("H", after[repo])):
            idx = R.fixed_index("hybrid", repo, ps, None)
            bm = BM25Index(idx.chunks).bm25
            row[side] = {"stored": idx.stored, "deduped": idx.merged, "docs": bm.corpus_size, "avgdl": bm.avgdl}
        lab = sum(bool(re.fullmatch(r"lines_\d+_\d+", p["name"])) or p["name"] == os.path.basename(p["file"])
                  for p in after[repo])
        row["names_lab_made"] = lab
        out[repo] = row
        _say(f"INDEX {repo} stored N {row['N']['stored']} H {row['H']['stored']} deduped N {row['N']['deduped']}"
             f" H {row['H']['deduped']}")
        _say(f"BM25 {repo} docs N {row['N']['docs']} H {row['H']['docs']} avgdl N {row['N']['avgdl']:.4f}"
             f" H {row['H']['avgdl']:.4f}")
        _say(f"NAMES {repo} lab-made {lab}")
    return out


def _records(ctx, a, need_r10=True):
    """{set: records}: r9 as score_r10.py:285 (all, for parity) and the scored r9 sets (main a bool,
    score_r10.py:303); r10 through name_rule, sha_gate and check_records (score_r10.py:72-115, 324-334)."""
    S, R = ctx["S"], ctx["R"]
    folder = os.path.dirname(os.path.abspath(a.manifest_r9))
    base = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    every, scored = {}, {}
    for s in R9_SETS:
        recs = _json(os.path.join(folder, f"queries-r9-{s}.json"))["queries"]
        every[s] = [q for q in recs if all(k in q for k in S.NEED) and q["repo"] in ctx["repos"]]
        scored[s] = [q for q in every[s] if isinstance(base["sets"][s]["main"].get(q["id"]), bool)]
    if need_r10:
        qpath = os.path.join(os.path.dirname(os.path.abspath(a.manifest)), S.QUESTIONS_KEY)
        S.name_rule(a.manifest, qpath)
        records = S.sha_gate(qpath, a.manifest, S.PIN)
        if _json(a.manifest).get("counts", {}).get("per_repo") != {r: S.PER_REPO for r in ctx["repos"]}:
            raise Blocked("per-repo MANIFEST-r10 counts differ")
        good, unscorable, test_golds = S.check_records(records, ctx["repos"], R.DATA)
        if unscorable or test_golds:
            raise Blocked(f"unscorable {unscorable} test_golds {test_golds}")
        every["r10"] = scored["r10"] = good
    return every, scored


def _lookup(texts, vectors):
    row = {t: i for i, t in enumerate(texts)}

    def lookup(batch):  # a text outside texts.json raises KeyError, never embeds
        return [[float(x) for x in vectors[row[t]]] for t in batch]
    return lookup


def _vdiff(a, b):
    return max((abs(float(x) - float(y)) for x, y in zip(a, b)), default=0.0) if len(a) == len(b) else float("inf")


def _plain_lines(path, live):
    """A jina cache read as plain JSON lines (never ScoreCache): line 1 the settings header, then `q` keys."""
    with open(path, encoding="utf-8") as fh:
        rows = fh.read().splitlines()
    try:
        head = json.loads(rows[0])
    except (IndexError, ValueError):
        raise Blocked(f"parity jina-settings {path}: no header line")
    if head.get("settings") != live:
        raise Blocked(f"parity jina-settings {path}")
    keys = set()
    for n, line in enumerate(rows[1:], start=2):
        try:
            keys.add(json.loads(line)["q"])
        except (ValueError, KeyError, TypeError):
            raise Blocked(f"parity cache-line {n} of {path}")
    return keys


# --- steps -------------------------------------------------------------------------------------------------------------

def _parity(a):
    import numpy as np
    folder = os.path.join(a.run, "parity")
    if os.path.lexists(folder):
        raise Blocked(f"store-exists {folder}: parity runs once per run folder")
    ctx = _model_setup(a)
    S, R, E, ix = ctx["S"], ctx["R"], ctx["E"], ctx["ix"]
    every, scored = _records(ctx, a)
    lines_for = _lines_cache(ix, R)
    out, logs, before = _apply(ctx, "off", lines_for)
    if out != ctx["pieces"]:
        raise Blocked("parity header-off changed a piece")
    _counts_rule6(logs, "off")
    n_texts = _json(os.path.join(ctx["src"], "freeze", "texts.json"))
    summary, texts = _checks(ctx, out, logs, before, "off", lines_for, n_texts)
    if texts != n_texts:
        raise Blocked("parity texts differ from freeze/texts.json")
    os.makedirs(folder)
    store = _run_py().fresh_store(os.path.join(folder, "vectors.jsonl"), ctx["meta"]["settings"]["embed"])
    _say(f"EMBED texts {len(texts)} seeded {store.seeded} reused {store.reused}")
    vecs = np.asarray(store(texts), dtype=np.float32)
    sha_t = E.publish(os.path.join(folder, "texts.json"), texts)
    sha_v = E.publish_npy(os.path.join(folder, "vectors.npy"), vecs)
    _say(f"WROTE parity/texts.json sha256 {sha_t} parity/vectors.npy sha256 {sha_v}")
    mine = np.load(os.path.join(folder, "vectors.npy"))
    theirs = np.load(os.path.join(ctx["src"], "freeze", "vectors.npy"))
    rows_ok = int(sum(float(np.max(np.abs(x.astype(np.float64) - y))) <= VEC_TOL for x, y in zip(mine, theirs)))
    vmax = float(np.max(np.abs(mine.astype(np.float64) - theirs))) if mine.shape == theirs.shape else float("inf")
    _say(f"PARITY vectors {rows_ok}/{len(theirs)} max-diff {vmax:.3g}")
    lookup = _lookup(_json(os.path.join(folder, "texts.json")), mine)
    r9 = [q for s in R9_SETS for q in every[s]]
    r10 = every["r10"]
    if len(r9) != S.R9_RECORDS or len(r10) != S.N_QUESTIONS:
        raise Blocked(f"parity records r9 {len(r9)} r10 {len(r10)}")
    allq = r9 + r10
    qv = S.question_vectors(allq)
    qvec = {r["question"]: v for r, v in zip(allq, qv)}
    found = E.search(out, allq, lookup, qvec.__getitem__, ctx["offsets"])
    _index_n_info(found)
    fz = {n: _json(os.path.join(ctx["src"], "freeze", f"{n}.json")) for n in ("query-vectors", "fused", "scores",
                                                                               "ranked")}
    base = _json(os.path.join(R10_BASE, "run-1", "result.json"))["questions"]
    base_qv = _json(os.path.join(R10_BASE, "run-1", "query-vectors.json"))
    jcfg = ctx["meta"]["settings"]["jina"]
    keys9 = _plain_lines(os.path.join(R10_BASE, "parity", "jina-cache.jsonl"), jcfg)
    keys10 = _plain_lines(os.path.join(R10_BASE, "run-1", "jina-cache.jsonl"), jcfg)
    G = _gte_e()
    c = {k: [0, 0] for k in ("qv9", "qv10", "fused9", "fused10", "keys", "ranked9", "ranked10", "hits9", "hits10")}
    rows = {}
    set_of = {q["id"]: s for s in SETS for q in every[s]}
    for q in allq:
        qid, ten = q["id"], set_of[q["id"]] == "r10"
        tag = "10" if ten else "9"
        fused = found["fused"][qid]
        ptexts = [found["texts"][e["id"]] for e in fused]
        c["qv" + tag][1] += 1
        c["qv" + tag][0] += _vdiff(qvec[q["question"]], (base_qv if ten else fz["query-vectors"])[q["question"]]) <= VEC_TOL
        c["fused" + tag][1] += 1
        c["fused" + tag][0] += [e["id"] for e in fused] == (base[qid]["fused"] if ten else
                                                            [e["id"] for e in fz["fused"][qid]])
        raw = json.dumps([jcfg["model"], jcfg["revision"], "rerank", "", q["question"], ptexts])
        c["keys"][1] += 1
        c["keys"][0] += _sha_bytes(raw.encode()) in (keys10 if ten else keys9)
        saved = base[qid]["scores"] if ten else fz["scores"][qid]
        ranked, hit5, rank = G.rank_question(q, fused, ptexts, saved)
        c["ranked" + tag][1] += 1
        c["ranked" + tag][0] += [e["id"] for e in ranked] == (base[qid]["ranked"] if ten else
                                                              [e["id"] for e in fz["ranked"][qid]])
        c["hits" + tag][1] += 1
        c["hits" + tag][0] += hit5 == (base[qid]["hit5"] if ten else ctx["saved"]["hits"][qid][0])
        rows[qid] = {"set": set_of[qid], "repo": q["repo"], "language": q["language"], "hit5": hit5,
                     "first_hit_rank": rank}
    totals = {s: [sum(rows[q["id"]]["hit5"] for q in scored[s]), len(scored[s])] for s in SETS}
    for k, (got, n) in c.items():
        _say(f"PARITY {k} {got}/{n}")
    _say("PARITY totals " + " ".join(f"{s} {t[0]}/{t[1]}" for s, t in totals.items()))
    ok = (rows_ok == len(n_texts) == 20047 and vmax <= VEC_TOL and all(got == n for got, n in c.values())
          and [c[k][1] for k in ("qv9", "qv10", "keys")] == [175, 40, 215] and totals == N_TOTALS)
    meta = E.finish(ctx["meta"])
    doc = dict(ctx["stamp"], parity_ok=ok, vectors=[rows_ok, len(n_texts)], vector_max_diff=vmax,
               checks=c, totals=totals, questions=rows, header=summary, meta=meta)
    _say(f"PARITY parity_ok {ok} parity-h.json sha256 {E.publish(os.path.join(folder, 'parity-h.json'), doc)}")
    _say(f"NETWORK calls={len(R.NETWORK_CALLS)}")
    if not ok:
        raise Blocked("parity-miss: see the PARITY lines; nothing is adjusted")
    return 0


def _index_n_info(found):
    for repo, idx in sorted(found["indexes"].items()):
        _say(f"SEARCH-INDEX {repo} stored {idx.stored} deduped {idx.merged}")


def _build(a):
    import numpy as np
    index = os.path.join(a.run, f"run-{a.n}", "index")
    ctx = _model_setup(a)
    R, E, ix = ctx["R"], ctx["E"], ctx["ix"]
    lines_for = _lines_cache(ix, R)
    out, logs, before = _apply(ctx, "a", lines_for)
    counts = _counts_rule6(logs, "a")
    n_texts = _json(os.path.join(ctx["src"], "freeze", "texts.json"))
    summary, texts = _checks(ctx, out, logs, before, "a", lines_for, n_texts)
    os.makedirs(index)
    store = _run_py().fresh_store(os.path.join(index, "vectors.jsonl"), ctx["meta"]["settings"]["embed"])
    _say(f"EMBED texts {len(texts)} seeded {store.seeded} reused {store.reused}")
    if store.seeded or store.reused:
        raise Blocked("store-exists: the fresh store holds vectors")
    vecs = np.asarray(store(texts), dtype=np.float32)
    nvec = np.load(os.path.join(ctx["src"], "freeze", "vectors.npy"))
    nrow = {t: i for i, t in enumerate(n_texts)}
    shared = [(i, nrow[t]) for i, t in enumerate(texts) if t in nrow]
    diffs = [float(np.max(np.abs(vecs[i].astype(np.float64) - nvec[j]))) for i, j in shared]
    good = sum(d <= VEC_TOL for d in diffs)
    _say(f"EMBED-PARITY {good}/{len(shared)} max-diff {max(diffs, default=0.0):.3g}")
    if good != len(shared) or len(shared) != UNCHANGED_TEXTS:
        raise Blocked(f"embed-parity {good}/{len(shared)}")
    if len(vecs) != len(texts):
        raise Blocked(f"index-align vectors {len(vecs)} texts {len(texts)}")
    pieces = [dict(p, id=R.fixed_chunk_id(p["repo"], p)) for p in out]
    head_doc = {"rule6": {repo: {k: log[k] for k in ("pieces", "already", "headed", "crossing", "after")}
                          for repo, log in logs.items()}, "total": counts["total"],
                "recut_windows": counts["recut_windows"], "crossing": {repo: log["recut"] for repo, log in logs.items()},
                "names_lab_made": {r: v["names_lab_made"] for r, v in summary["index"].items()}}
    files = {"pieces.json": E.publish(os.path.join(index, "pieces.json"), pieces),
             "header.json": E.publish(os.path.join(index, "header.json"), head_doc),
             "gate.json": E.publish(os.path.join(index, "gate.json"), summary),
             "texts.json": E.publish(os.path.join(index, "texts.json"), texts),
             "vectors.npy": E.publish_npy(os.path.join(index, "vectors.npy"), vecs)}
    for name, sha in files.items():
        _say(f"WROTE run-{a.n}/index/{name} sha256 {sha}")
    _say(f"WROTE run-{a.n}/index/manifest.json sha256 "
         f"{E.publish(os.path.join(index, 'manifest.json'), dict(ctx['stamp'], files=files))}")
    if str(a.n) == "2":
        one = os.path.join(a.run, "run-1", "index")
        same = {n: _sha_file(os.path.join(one, n)) == files[n] for n in ("pieces.json", "texts.json")}
        v1 = np.load(os.path.join(one, "vectors.npy"))
        vmax = float(np.max(np.abs(v1.astype(np.float64) - vecs))) if v1.shape == vecs.shape else float("inf")
        _say(f"RUN-2 BUILD pieces.json equal {same['pieces.json']} texts.json equal {same['texts.json']}"
             f" vectors max-diff {vmax:.3g}")
        if not all(same.values()) or vmax > VEC_TOL:
            _say(f"BLOCKED (nondeterminism) build {same} vectors {vmax:.3g}")
            raise SystemExit(4)
    E.finish(ctx["meta"])
    _say(f"NETWORK calls={len(R.NETWORK_CALLS)}")
    return 0


def _score(a, sets):
    import numpy as np
    ctx = _model_setup(a)
    S, R, E, ix, RS = ctx["S"], ctx["R"], ctx["E"], ctx["ix"], ctx["RS"]
    _, scored = _records(ctx, a, need_r10="r10" in sets)
    index = os.path.join(a.run, f"run-{a.n}", "index")
    man = _json(os.path.join(index, "manifest.json"))
    for name, want in sorted(man["files"].items()):
        if _sha_file(os.path.join(index, name)) != want:
            raise Blocked(f"index-sha {name} differs from manifest.json")
    out, _logs, _before = _apply(ctx, "a", _lines_cache(ix, R))
    pieces = [dict(p, id=R.fixed_chunk_id(p["repo"], p)) for p in out]
    with open(os.path.join(index, "pieces.json"), "rb") as fh:
        if fh.read() != json.dumps(pieces).encode():
            raise Blocked("index-sha pieces.json differs from the header rule's list")
    _say(f"INDEX run-{a.n} pieces {len(pieces)} = pieces.json; manifest re-hashed")
    by_id = {p["id"]: p for p in pieces}
    n_known = set(_json(os.path.join(ctx["src"], "freeze", "texts.json")))
    texts = _json(os.path.join(index, "texts.json"))
    ctx_h = dict(ctx, pieces=out, piece_embed=_lookup(texts, np.load(os.path.join(index, "vectors.npy"))))
    nqv = _json(os.path.join(ctx["src"], "freeze", "query-vectors.json"))
    bqv = _json(os.path.join(R10_BASE, "run-1", "query-vectors.json"))
    for s in sets:
        records = scored[s]
        if len(records) != WANT[s]:
            raise Blocked(f"count {s} {len(records)} != {WANT[s]}")
        folder = os.path.join(a.run, f"run-{a.n}", s)
        os.makedirs(folder, exist_ok=True)
        if os.path.lexists(os.path.join(folder, "result.json")):
            raise Blocked(f"out-exists {folder}/result.json")
        qvec, found, scores, ranked, facts = S._score(ctx_h, records, folder, len(records) * S.DEPTH)
        ref = bqv if s == "r10" else nqv
        qok = sum(_vdiff(qvec[q["question"]], ref[q["question"]]) <= VEC_TOL for q in records)
        _say(f"QUERY-VECTORS {s} within 1e-5 of N {qok}/{len(records)}")
        if qok != len(records):
            raise Blocked(f"query-vectors {s} {qok}/{len(records)}")
        rows = {}
        for q in records:
            hit5, rank = S.score_row(ranked[q["id"]], q)
            top = RS.collapse_top(ranked[q["id"]], RS.K)
            hits = [e["id"] for e in top if RS.span_hit(e, q)]
            cut = [tuple(by_id[e["id"]]["recut"]) + (e["file"],) for e in top if by_id[e["id"]].get("recut")]
            rows[q["id"]] = {"repo": q["repo"], "language": q["language"], "hit5": hit5, "first_hit_rank": rank,
                             "fused": [e["id"] for e in found["fused"][q["id"]]],
                             "ranked": [e["id"] for e in ranked[q["id"]]],
                             "scores": [float(x) for x in scores[q["id"]]],
                             "hit_recut": any(by_id[i].get("recut") for i in hits),
                             "hit_unchanged": bool(hits) and all(by_id[i]["text"] in n_known for i in hits),
                             "top5_recut": len(cut), "top5_both_windows": len(cut) != len(set(cut))}
        totals = {"all": [sum(v["hit5"] for v in rows.values()), len(rows)], "language": {}, "repo": {}}
        for v in rows.values():
            for part, key in (("language", v["language"]), ("repo", v["repo"])):
                got = totals[part].setdefault(key, [0, 0])
                got[0], got[1] = got[0] + v["hit5"], got[1] + 1
        doc = {"meta": E.finish(ctx["meta"]), "stamp": ctx["stamp"], "run": a.n, "set": s, "jina": facts,
               "questions": rows, "totals": totals}
        _say(f"RESULT {s} run-{a.n} hit5 {totals['all'][0]}/{totals['all'][1]} language "
             f"{json.dumps(totals['language'], sort_keys=True)}")
        _say(f"WROTE run-{a.n}/{s}/result.json sha256 {E.publish(os.path.join(folder, 'result.json'), doc)}")
        _say(f"WROTE run-{a.n}/{s}/jina-cache.jsonl sha256 {_sha_file(os.path.join(folder, 'jina-cache.jsonl'))}")
    _say(f"NETWORK calls={len(R.NETWORK_CALLS)}")
    return 0


def _n_hits(sets):
    """N's hit5 per id: the fixed-index result.json hits[id][0] (r9) and the r10 baseline's hit5 (r10)."""
    saved = _json(os.path.join(SOURCE_RUN, "result.json"))["hits"]
    base = _json(os.path.join(R10_BASE, "run-1", "result.json"))["questions"]
    return {s: (lambda q, s=s: base[q]["hit5"] if s == "r10" else saved[q][0]) for s in sets}


def _judge(a, sets):
    for s in sets:
        read_once(a.run, s)
    _pins()
    stamp = _stamp()
    G = _gte_e()
    res = {}
    for s in sets:
        for n in (1, 2):
            path = os.path.join(a.run, f"run-{n}", s, "result.json")
            res[(s, n)] = (_json(path), _sha_file(path))
            _say(f"READ run-{n}/{s}/result.json sha256 {res[(s, n)][1]}")
    nhit = _n_hits(sets)
    if sets == ["dev"]:
        one, two = res[("dev", 1)][0]["questions"], res[("dev", 2)][0]["questions"]
        if len(one) != WANT["dev"]:
            raise Blocked(f"count dev {len(one)}")
        rows = {q: {"language": v["language"], "n_hit5": nhit["dev"](q), "h_hit5": v["hit5"]} for q, v in one.items()}
        v = verdict_dev(rows, one, two)
        at_risk = {k: {q: [nhit["dev"](q), one[q]["hit5"]] for q in ids if q in one} for k, ids in AT_RISK.items()}
        doc = dict(stamp, **{k: v[k] for k in ("part1", "part2", "part4", "part5", "label", "text")},
                   result_sha256={"run-1/dev/result.json": res[("dev", 1)][1],
                                  "run-2/dev/result.json": res[("dev", 2)][1]},
                   totals={"N": [sum(r["n_hit5"] for r in rows.values()), len(rows)],
                           "H": [sum(r["h_hit5"] for r in rows.values()), len(rows)]},
                   at_risk=at_risk, expectation=EXPECTATION)
        _say(f"DEV N {doc['totals']['N'][0]}/100 H {doc['totals']['H'][0]}/100 fixes {v['part1']['fix_ids']} "
             f"losses {v['part1']['loss_ids']} p {v['part1']['p']}")
        for line in v["text"].splitlines():
            _say(line)
        _say("AT-RISK " + json.dumps(at_risk, sort_keys=True))
        _say(f"EXPECTATION {EXPECTATION}")
        _say(f"WROTE dev-verdict.json sha256 {_publish(os.path.join(a.run, 'dev-verdict.json'), doc)}")
        if v["part4"]["flips"]:
            _say(f"BLOCKED (nondeterminism) {v['part4']['flips']}")
            return 1
        return 0
    dev = _json(os.path.join(a.run, "dev-verdict.json"))
    flips, totals, fixes, losses = {}, {}, [], []
    for s in sets:
        one, two = res[(s, 1)][0]["questions"], res[(s, 2)][0]["questions"]
        flips[s] = G.flip_ids(one, two)
        totals[s] = [sum(v["hit5"] for v in one.values()), len(one)]
        fixes += [q for q, v in one.items() if v["hit5"] and not nhit[s](q)]
        losses += [q for q, v in one.items() if not v["hit5"] and nhit[s](q)]
        _say(f"FLIPS {s} {len(flips[s])} {flips[s]}")
    import retrieval
    p = retrieval.sign_test(len(fixes), len(losses))
    n = sum(t[1] for t in totals.values())
    _say(f"UNSEEN {n} fixes {len(fixes)} losses {len(losses)} p {p}")
    base = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    info = {}
    for s in ("heldout", "github"):
        one = res[(s, 1)][0]["questions"]
        main = base["sets"][s]["main"]
        info[s] = {"H": totals[s][0], "baselines_r9_main": sum(bool(main[q]) for q in one), "n": len(one)}
        _say(f"INFO {s} H {totals[s][0]}/{len(one)} baselines-r9 main {info[s]['baselines_r9_main']}/{len(one)}")
    any_flip = any(flips.values())
    p3 = None if any_flip else part3(totals)
    word = {True: "holds", False: "fails"}
    info_only = not (dev["part1"]["holds"] and dev["part2"]["holds"])
    outcome = (f"OUTCOME part1 {word[dev['part1']['holds']]} part2 {word[dev['part2']['holds']]} part3 "
               f"{'n/a' if p3 is None else word[p3['holds']]} part4 {word[dev['part4']['holds'] and not any_flip]} "
               f"part5 holds label {dev['label'] or 'none'} info-only {'yes' if info_only else 'no'} decision: owner")
    at_risk = {k: {q: [nhit[s](q), res[(s, 1)][0]["questions"][q]["hit5"]] for s in sets for q in ids
                   if q in res[(s, 1)][0]["questions"]} for k, ids in AT_RISK.items()}
    doc = dict(stamp, part3=p3, flips=flips, totals=totals,
               unseen={"n": n, "fixes": sorted(fixes), "losses": sorted(losses), "p": p}, info=info,
               at_risk=at_risk, outcome=outcome,
               result_sha256={f"run-{k[1]}/{k[0]}/result.json": v[1] for k, v in res.items()})
    if p3 is not None:
        _say(p3["text"])
    _say(outcome)
    _say(f"WROTE confirm.json sha256 {_publish(os.path.join(a.run, 'confirm.json'), doc)}")
    if any_flip:
        _say(f"BLOCKED (nondeterminism) {sorted(q for v in flips.values() for q in v)}")
        return 1
    return 0


def _report(a):
    read = {}

    def load(rel):
        path = os.path.join(a.run, rel)
        if not os.path.isfile(path):
            return None
        read[rel] = _sha_file(path)
        return _json(path)
    parity, dev, confirm = load("parity/parity-h.json"), load("dev-verdict.json"), load("confirm.json")
    head = load("run-1/index/header.json")
    if parity is None or parity.get("parity_ok") is not True:
        raise Blocked("parity parity-h.json missing or not parity_ok")
    nq = parity["questions"]
    _say("PARITY " + " ".join(f"{k} {v[0]}/{v[1]}" for k, v in parity["checks"].items())
         + f" vectors {parity['vectors'][0]}/{parity['vectors'][1]} totals {json.dumps(parity['totals'])}")
    if head:
        _say(f"HEADER total {json.dumps(head['total'])} recut windows {head['recut_windows']}")
    _say("id | set | language | N hit5 | N first_hit_rank | H hit5 | H first_hit_rank | change | cause")
    _say("---|---|---|---|---|---|---|---|---")
    by_lang = {}
    for s in SETS:
        r1, r2 = load(f"run-1/{s}/result.json"), load(f"run-2/{s}/result.json")
        if r1 is None:
            continue
        rec = {"k": 0, "b": 0, "f": 0, "l": 0}
        for q in sorted(r1["questions"]):
            v, n = r1["questions"][q], nq[q]
            change = "fix" if v["hit5"] and not n["hit5"] else "loss" if n["hit5"] and not v["hit5"] else "same"
            cause = "-" if not v["hit5"] else "recut" if v["hit_recut"] else "order" if v["hit_unchanged"] else "header"
            _say(f"{q} | {s} | {v['language']} | {n['hit5']} | {n['first_hit_rank']} | {v['hit5']} | "
                 f"{v['first_hit_rank']} | {change} | {cause}")
            row = by_lang.setdefault((s, v["language"]), [0, 0, 0])
            row[0], row[1], row[2] = row[0] + n["hit5"], row[1] + v["hit5"], row[2] + 1
            if v["top5_recut"]:
                rec["k"] += 1
                rec["b"] += v["top5_both_windows"]
                rec["f"] += change == "fix"
                rec["l"] += change == "loss"
        _say(f"TOTAL {s} N {sum(nq[q]['hit5'] for q in r1['questions'])}/{len(r1['questions'])} H run-1 "
             f"{r1['totals']['all'][0]}/{r1['totals']['all'][1]} H run-2 "
             f"{'-' if r2 is None else r2['totals']['all'][0]}")
        _say(f"RECUT {s} recut-in-top5 {rec['k']} both-windows-in-top5 {rec['b']} fixes {rec['f']} losses {rec['l']}")
        _say(f"JINA {s} run-1 {json.dumps(r1['jina'], sort_keys=True)}")
    for (s, lang), (n, h, m) in sorted(by_lang.items()):
        _say(f"LANGUAGE {s} {lang} N {n}/{m} H {h}/{m}")
    if dev:
        for line in dev["text"].splitlines():
            _say(f"DEV {line}")
    if confirm:
        if confirm.get("part3"):
            _say(confirm["part3"]["text"])
        _say(f"UNSEEN {confirm['unseen']['n']} fixes {len(confirm['unseen']['fixes'])} losses "
             f"{len(confirm['unseen']['losses'])} p {confirm['unseen']['p']}")
        _say(confirm["outcome"])
    for rel, sha in sorted(read.items()):
        _say(f"READ {rel} sha256 {sha}")
    return 0


# --- CLI ---------------------------------------------------------------------------------------------------------------

def _parser():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="step", required=True)
    flags = {"parity": ("--source", "--manifest", "--manifest-r9", "--base", "--run"),
             "build": ("--source", "--manifest-r9", "--run", "--n"),
             "score": ("--source", "--manifest", "--manifest-r9", "--base", "--run", "--n", "--sets"),
             "judge": ("--run", "--sets"), "report": ("--run",)}
    for step, names in flags.items():
        p = sub.add_parser(step)
        for name in names:
            p.add_argument(name, required=True)
    return ap


def main(argv=None):
    a = _parser().parse_args(argv)
    for root in (SOURCE_RUN, R10_BASE, getattr(a, "source", None), getattr(a, "base", None)):
        if root and _inside(a.run, root):
            print(f"BLOCKED out-inside {a.run} is inside {root}", flush=True)
            return 2
    if getattr(a, "source", None) and os.path.realpath(a.source) != os.path.realpath(SOURCE_RUN):
        print(f"BLOCKED source {a.source} is not {SOURCE_RUN}", flush=True)
        return 1
    if getattr(a, "base", None) and os.path.realpath(a.base) != os.path.realpath(R10_BASE):
        print(f"BLOCKED base {a.base} is not {R10_BASE}", flush=True)
        return 1
    if getattr(a, "n", None) is not None and a.n not in ("1", "2"):
        print(f"BLOCKED n {a.n}: only 1 or 2", flush=True)
        return 1
    try:
        if a.step == "score":
            sets = _sets(a.sets)
            for s in sets:
                cache = os.path.join(a.run, f"run-{a.n}", s, "jina-cache.jsonl")
                if os.path.lexists(cache):
                    print(f"BLOCKED cache-exists {cache}: every score needs a new empty cache", flush=True)
                    return 1
            for s in sets:
                read_once(a.run, s)
            _parity_gate(a.run)
            return _score(a, sets)
        if a.step == "build":
            index = os.path.join(a.run, f"run-{a.n}", "index")
            if os.path.lexists(index):
                print(f"BLOCKED store-exists {index}: every build needs a new empty store", flush=True)
                return 1
            _parity_gate(a.run)
            if a.n == "2" and not os.path.isfile(os.path.join(a.run, "run-1", "index", "manifest.json")):
                raise Blocked("build run-1 index missing: build --n 1 first")
            return _build(a)
        if a.step == "judge":
            return _judge(a, _sets(a.sets))
        if a.step == "parity":
            return _parity(a)
        return _report(a)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
