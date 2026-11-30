"""R8 run A: on row N, every tiny piece (body under 50 characters) merges into its neighbouring piece up to 512 bge
tokens; the index and vectors are rebuilt from that list with N's embedder, keyword index and settings; jina and every
later row-N step stay fixed. Nothing is tuned. Steps, each its own process (.venv-app):
  parity (under fixplan/run.sh)  --source RUN --manifest MANIFEST-r10.json --manifest-r9 MANIFEST-r9.json --base R10
         --run RUN-A                    merge off: N reproduced through run A's own path -> parity/parity-a.json
  build  (under run.sh)  --source RUN --manifest-r9 MANIFEST-r9.json --run RUN-A --n 1|2   -> run-<n>/index/
  score  (under run.sh)  --source RUN --manifest ... --manifest-r9 ... --base R10 --run RUN-A --n 1|2 --sets dev |
         heldout,github,r10                                                   -> run-<n>/<set>/result.json
  judge  (plain)  --run RUN-A --sets dev | heldout,github,r10                 -> dev-verdict.json | confirm.json
  report (plain)  --run RUN-A                                                 table, totals and rule lines
Top level imports the standard library only; score_r10, gte_e, run.py, index.py and shared/ load inside a step, each
after its pin."""
import argparse
import collections
import hashlib
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
R8 = os.path.join(LAB, "swap-rerun", "r8")
SHARED = os.path.join(LAB, "shared")
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
QDIR = os.path.join(LAB, "swap-rerun", "questions")
if SHARED not in sys.path:
    sys.path.append(SHARED)

RUNS = os.path.join(SHARED, "data", "runs")
SOURCE_RUN = os.path.join(RUNS, "20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(RUNS, "20261125-022948-p4-r8-r10-base")
CAP, TINY, MAX_MERGES, PIECES = 512, 50, 2735, 21190
FREE = ("between", "sweep")  # run.py:32
SETS, R9_SETS, UNSEEN = ("dev", "heldout", "github", "r10"), ("dev", "heldout", "github"), ("heldout", "github", "r10")
WANT = {"dev": 100, "heldout": 32, "github": 33, "r10": 40}
N_TOTALS = {"dev": [80, 100], "heldout": [20, 32], "github": [23, 33], "r10": [20, 40]}
R10_PIN = "f7666d5393b97721810d3b44ea831b7e0e382c6dc3d22d5346621c4976fb0b24"
VEC_TOL, SCORE_TOL = 1e-5, 1e-4
EMBED = {"model": {"id": "Qdrant/bge-small-en-v1.5-onnx-Q", "revision": "aa8f8b060edb00e03bfdd08813a2949946c8ba55"},
         "weights_sha256": "51f1bd0addd6e859e42c2c8021a5e5461385bb676a649f4b269aa445449f2431", "batch": 1,
         "max_length": 512}
TOKENIZER_SHA = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"
BM25_SHA = "c48d1fa6c7eecc60d77e751695f7836c649cc9c7fcd2a4bd254753f2a1aa7827"
KEYWORD = {"rrf_k": 60, "rrf_per_leg": 50, "depth": 50, "leg_depth": 200}
LIMIT = 512
TOKENIZER = os.path.join(SHARED, "data", "tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55", "tokenizer.json")
CODE_PINS = {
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
}
DATA_PINS = {
    os.path.join(R10_BASE, "run-1", "result.json"): "ed5b7f6afabdcace3f7c3a3c11ce341e52560c24145b4b52b78684e136849dd9",
    os.path.join(R10_BASE, "parity", "parity.json"): "8fdcb3a3a0fdaa532fa1050ac37669f502bc1224fb23f7ad7a47e67de664e121",
}
ARTIFACTS = ("R4-tsx-14", "R5-python-02")
EXPECTATION = ("dev reach about 1 (R4-python-14, ADHD-P4-r8-plan.md:20; gold at fused 55, REPORT-DEV-MISS.md:30), so "
               "part 1, which needs at least 6 counted fixes even with 0 losses, is expected to fail; a label, it "
               "changes nothing")
CAUSES = ("cause (information only): fix on a merged piece whose target's own N lines miss the gold -> width; any other "
          "fix on a merged piece -> text; fix on an unchanged piece when N's collapsed top 5 held a piece run A no "
          "longer has -> collapse, else order; loss whose N hitting piece is a merge target -> text; a loss with a "
          "merged piece in A's top 5 -> collapse; else order")
_MODS = {}


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`; the message starts with the gate's word."""


# --- small helpers -------------------------------------------------------------------------------------------------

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


def _publish(path, doc):
    """Write-once: temp file, fsync, os.link (an existing name raises FileExistsError)."""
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


def _inside(path, root):
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or p.startswith(r + os.sep)


def _say(line):
    print(line, flush=True)


def _pin(rel_or_path, want):
    path = rel_or_path if os.path.isabs(rel_or_path) else os.path.join(LAB, rel_or_path)
    got = _sha_file(path) if os.path.isfile(path) else "missing"
    if got != want:
        raise Blocked(f"pin-code {path} sha256 {got} != {want}")
    _say(f"PIN {path} {got} ok")


def _pins(*rels):
    for rel in rels:
        _pin(rel, CODE_PINS[rel])


def _score_r10():
    if "score_r10" not in _MODS:
        _pins("swap-rerun/r8/score_r10.py")
        if R8 not in sys.path:
            sys.path.append(R8)
        import score_r10
        if os.path.realpath(score_r10.__file__) != os.path.realpath(os.path.join(R8, "score_r10.py")):
            raise Blocked(f"pin-code module score_r10 is {score_r10.__file__}")
        _MODS["score_r10"] = score_r10
    return _MODS["score_r10"]


def _gte_e():
    if "gte_e" not in _MODS:
        _pins("swap-rerun/r8/gte_e.py")
        if R8 not in sys.path:
            sys.path.append(R8)
        import gte_e
        if os.path.realpath(gte_e.__file__) != os.path.realpath(os.path.join(R8, "gte_e.py")):
            raise Blocked(f"pin-code module gte_e is {gte_e.__file__}")
        _MODS["gte_e"] = gte_e
    return _MODS["gte_e"]


def _index():
    """fixplan/index.py through score_r10's loader (the module _setup uses), after the pins of everything it loads."""
    if "index" not in _MODS:
        _pins("shared/retrieval.py", "shared/bm25.py", "shared/rerank.py", "code-models/wrapper_r7.py",
              "swap-rerun/index/engine.py", "swap-rerun/coverage/coverage.py", "swap-rerun/fixplan/index.py",
              "swap-rerun/fixplan/rescore.py", "swap-rerun/fixplan/collapse.py")
        _pin(TOKENIZER, TOKENIZER_SHA)
        _MODS["index"] = _score_r10()._load("index")
    return _MODS["index"]


def _run_py():
    if "run" not in _MODS:
        _pins("swap-rerun/fixplan/run.py")
        spec = importlib.util.spec_from_file_location("merge_a_run", os.path.join(FIXPLAN, "run.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MODS["run"] = mod
    return _MODS["run"]


def _header(p):
    import retrieval as R
    return R.name_header(p["file"], p["name"]) + "\n"  # retrieval.py:391-393, as coverage.py:201-202


def _body(p):
    head = _header(p)
    return p["text"][len(head):] if p["text"].startswith(head) else p["text"]


def _piece_id(p):
    import retrieval as R
    return R.fixed_chunk_id(p["repo"], p)


def _overlap(a, b):
    return a[0] <= b[1] and a[1] >= b[0]


# --- seam M: the merge ---------------------------------------------------------------------------------------------

def merge(pieces, lines_of, count, cap=CAP, tiny=TINY, progress=None):
    """(merged pieces, merge log). Rule 7a: per (repo, file) group in list order, walk from the start; the first tiny
    piece (body under `tiny` characters) with a fitting neighbour (rule 3, recount <= `cap`, rule 5) merges into it
    (rule 6: smaller count wins, a tie goes before); the merged piece takes the neighbour's slot; walk again until a
    walk makes no merge. Pure: source lines only through `lines_of(repo, file)`, counts only through `count`."""
    memo = {}

    def n_tokens(text):
        if text not in memo:
            memo[text] = count(text)
        return memo[text]

    groups = collections.OrderedDict()
    for slot, p in enumerate(pieces):
        groups.setdefault((p["repo"], p["file"]), []).append(slot)
    own = {slot: [p["start_line"], p["end_line"]] for slot, p in enumerate(pieces)}
    n_ids = {}

    def n_id(slot):
        if slot not in n_ids:
            n_ids[slot] = _piece_id(pieces[slot])
        return n_ids[slot]

    final, merges, unmerged, by_kind, targets = {}, [], [], collections.Counter(), []
    for done, ((repo, file), slots) in enumerate(groups.items(), start=1):
        work = [(s, dict(pieces[s])) for s in slots]
        while True:
            hit = None
            for i, (ts, t) in enumerate(work):
                if len(_body(t)) >= tiny:
                    continue
                span_t = (t["start_line"], t["end_line"])
                before = [(j, q) for j, (_, q) in enumerate(work) if j != i and q["end_line"] < span_t[0]]
                after = [(j, q) for j, (_, q) in enumerate(work) if j != i and q["start_line"] > span_t[1]]
                cands = []
                if before:
                    j, q = min(before, key=lambda x: (-x[1]["end_line"], -x[1]["start_line"], x[0]))
                    cands.append((0, j, q))
                if after:
                    j, q = min(after, key=lambda x: (x[1]["start_line"], x[1]["end_line"], x[0]))
                    cands.append((1, j, q))
                fits = []
                for side, j, q in cands:
                    start, end = min(t["start_line"], q["start_line"]), max(t["end_line"], q["end_line"])
                    joined = "\n".join(lines_of(repo, file)[start - 1:end])
                    text = _header(q) + joined if q["text"].startswith(_header(q)) else joined
                    n = n_tokens(text)
                    if n <= cap:
                        fits.append((n, side, j, q, start, end, text))
                if fits:
                    hit = (i, ts, t, min(fits, key=lambda f: (f[0], f[1])))
                    break
            if hit is None:
                break
            i, ts, t, (n, side, j, q, start, end, text) = hit
            src = lines_of(repo, file)
            for piece in (t, q):
                if _body(piece) != "\n".join(src[piece["start_line"] - 1:piece["end_line"]]):
                    raise Blocked(f"text-recipe {_piece_id(piece)}")
            qs = work[j][0]
            overlaps = [[o["file"], o["start_line"], o["end_line"], o["kind"]] for k, (_, o) in enumerate(work)
                        if k not in (i, j) and _overlap((o["start_line"], o["end_line"]), (start, end))
                        and not _overlap((o["start_line"], o["end_line"]), (q["start_line"], q["end_line"]))]
            overlap_ids = [n_id(s) for k, (s, o) in enumerate(work)
                           if k not in (i, j) and _overlap((o["start_line"], o["end_line"]), (start, end))
                           and not _overlap((o["start_line"], o["end_line"]), (q["start_line"], q["end_line"]))]
            absorbed = sorted(q.get("merged", []) + t.get("merged", []) + [own[ts]])
            new = dict(q, start_line=start, end_line=end, text=text, merged=absorbed)
            merges.append({"id": _piece_id(t), "repo": repo, "file": file, "lines": [t["start_line"], t["end_line"]],
                           "kind": t["kind"], "target": [q["start_line"], q["end_line"]], "target_kind": q["kind"],
                           "target_n_id": n_id(qs), "target_n_lines": own[qs], "side": "before" if side == 0 else
                           "after", "count": n, "merged_lines": [start, end], "new_overlaps": overlaps,
                           "new_overlap_n_ids": overlap_ids})
            by_kind[f"{t['kind']}->{q['kind']}"] += 1
            work[j] = (qs, new)
            del work[i]
        for s, p in work:
            final[s] = p
            if "merged" in p:  # the merged piece holds its neighbour's slot: N's own lines of that slot
                targets.append({"id": _piece_id(p), "repo": repo, "file": file, "lines": [p["start_line"],
                                p["end_line"]], "n_id": n_id(s), "n_lines": own[s], "merged": p["merged"]})
            if len(_body(p)) < tiny:
                span = (p["start_line"], p["end_line"])
                near = [o for _, o in work if o is not p and not _overlap((o["start_line"], o["end_line"]), span)]
                unmerged.append({"id": _piece_id(p), "repo": repo, "file": file, "lines": list(span), "kind": p["kind"],
                                 "target": "no-fit" if near else "no-neighbour"})
        if progress:
            progress(done, len(groups))
    out = [final[s] for s in sorted(final)]
    return out, {"merges": merges, "unmerged": unmerged, "targets": targets, "by_kind": dict(sorted(by_kind.items()))}


def covered(pieces, lines_of):
    """The (repo, file, line) set of non-blank lines inside some piece's lines (the gate counts non-blank lines)."""
    out = set()
    for p in pieces:
        src = lines_of(p["repo"], p["file"])
        out.update((p["repo"], p["file"], n) for n in range(p["start_line"], p["end_line"] + 1)
                   if n <= len(src) and src[n - 1].strip())
    return out


def invariants(before, after, log, lines_of, tiny=TINY):
    """Rule 9: the pieces still tiny are exactly the logged unmerged ones, and coverage is unchanged."""
    left = sorted(_piece_id(p) for p in after if len(_body(p)) < tiny)
    if left != sorted(u["id"] for u in log["unmerged"]):
        raise Blocked(f"merge-invariant tiny left {len(left)} != logged {len(log['unmerged'])}")
    if covered(before, lines_of) != covered(after, lines_of):
        raise Blocked("merge-invariant covered lines differ before and after the merge")


# --- seam E: one question end to end -------------------------------------------------------------------------------

def _lines_reader(ix):
    cache = {}

    def lines_of(repo, file):
        if (repo, file) not in cache:
            cache[(repo, file)] = ix.C.read_lines(os.path.join(ix.R.DATA, repo, file))
        return cache[(repo, file)]
    return lines_of


def _top5(ranked):
    RS = _score_r10()._load("rescore")
    return [{k: e[k] for k in ("id", "file", "start_line", "end_line", "read_end_line")}
            for e in RS.collapse_top(ranked, RS.K)]


def one_question(pieces, lookup, record, meta, cache_dir, merge_on):
    """{pieces, log, fused, ranked, scores, hit5, first_hit_rank}: score_r10._score (query path, legs, fusion, cut,
    jina with a new cache in `cache_dir`) on `pieces`, merged first when `merge_on`, then score_r10.score_row."""
    S, ix = _score_r10(), _index()
    used, log = (merge(pieces, _lines_reader(ix), ix._tools()[0]) if merge_on else (list(pieces), None))
    ctx = {"E": ix.C.E, "pieces": used, "piece_embed": lookup, "offsets": ix._tools()[1], "meta": meta}
    _, found, scores, ranked, _ = S._score(ctx, [record], cache_dir, S.DEPTH)
    qid = record["id"]
    hit5, rank = S.score_row(ranked[qid], record)
    return {"pieces": used, "log": log, "fused": found["fused"][qid], "ranked": ranked[qid], "scores": scores[qid],
            "hit5": hit5, "first_hit_rank": rank}


# --- seam V: verdict -----------------------------------------------------------------------------------------------

def verdict_dev(rows, run1, run2):
    """Parts 1, 2, 4, 5 on dev rows {id: {language, n_hit5, a_hit5}}; flips from run-1 and run-2 rows {id: {hit5,
    scores}} through score_r10.flips; the verdict through gte_e.verdict (gte_hit5 holds run A's hit5)."""
    flips = _score_r10().flips({"questions": run1}, {"questions": run2})
    return _gte_e().verdict({q: {"language": r["language"], "n_hit5": r["n_hit5"], "gte_hit5": r["a_hit5"]}
                             for q, r in rows.items()}, flips)


def part3(totals):
    """Part 3 through gte_e.part3: held-out >= 20/32, GitHub >= 23/33, r10 >= 20/40 (ties pass)."""
    G = _gte_e()
    try:
        return G.part3(totals)
    except G.Blocked as err:
        raise Blocked(str(err))


# --- seam P: pin gate ----------------------------------------------------------------------------------------------

def pin_gate(live):
    """ok when the live embed settings, tokenizer sha256, keyword and fusion settings, LIMIT and the cap equal this
    file's literals and the source run's `settings.embed`; else a refusal naming the part."""
    saved = _json(os.path.join(SOURCE_RUN, "result.json"))["settings"]["embed"]
    embed = live.get("embed") or {}
    if embed != saved or any(embed.get(k) != v for k, v in EMBED.items()) or live.get("limit") != LIMIT:
        raise Blocked("pin-embed settings differ from merge_a literals or the source run's settings.embed")
    if live.get("tokenizer_sha256") != TOKENIZER_SHA:
        raise Blocked(f"pin-tokenizer sha256 {live.get('tokenizer_sha256')} != {TOKENIZER_SHA}")
    if any(live.get(k) != v for k, v in KEYWORD.items()) or live.get("bm25_sha256") != BM25_SHA:
        raise Blocked("pin-keyword keyword or fusion settings differ: " + json.dumps(
            {k: live.get(k) for k in list(KEYWORD) + ["bm25_sha256"]}, sort_keys=True))
    if live.get("cap") != CAP or CAP != LIMIT:
        raise Blocked(f"pin-cap cap {live.get('cap')} != {CAP}")
    return "ok"


def _live_pins(ix, meta):
    import rerank as RR
    R, E = ix.R, ix.C.E
    return {"embed": meta["settings"]["embed"], "tokenizer_sha256": _sha_file(R.TOKENIZER), "rrf_k": R.RRF_K,
            "rrf_per_leg": R.RRF_PER_LEG, "depth": RR.DEPTH, "leg_depth": E.W.LEG_DEPTH, "limit": R.LIMIT,
            "cap": CAP, "bm25_sha256": _sha_file(os.path.join(SHARED, "bm25.py"))}


# --- seam O: read-once ---------------------------------------------------------------------------------------------

DEV_RESULTS = ("run-1/dev/result.json", "run-2/dev/result.json")


def read_once(run, name):
    """ok for dev; held-out, GitHub and r10 only after a dev-verdict.json written by this merge_a.py for the dev result
    files on disk, with part 4 holding. Decided before any file of that set is opened."""
    if name == "dev":
        return "ok"
    if name not in UNSEEN:
        raise Blocked(f"read-once unknown set {name}")
    path = os.path.join(run, "dev-verdict.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"read-once {name}: no readable {path} ({type(err).__name__})")
    if not isinstance(doc, dict) or doc.get("merge_a_sha256") != _me():
        raise Blocked(f"read-once {name}: dev-verdict.json was not written by this merge_a.py")
    want = doc.get("dev_results_sha256") or {}
    for rel in DEV_RESULTS:
        file = os.path.join(run, rel)
        if not isinstance(want.get(rel), str) or not os.path.isfile(file) or _sha_file(file) != want[rel]:
            raise Blocked(f"read-once {name}: {rel} differs from its dev-verdict.json sha256")
    if (doc.get("part4") or {}).get("holds") is not True:
        raise Blocked(f"read-once {name}: dev-verdict.json part4.holds is not true")
    return "ok"


def _sets(text):
    names = [s for s in text.split(",") if s]
    if not names or any(s not in SETS for s in names) or len(set(names)) != len(names):
        raise Blocked(f"sets {text}: want dev or a list of {list(UNSEEN)}")
    if "dev" in names and len(names) > 1:
        raise Blocked(f"sets-mixed {text}: dev is judged alone, before any other set")
    return [s for s in SETS if s in names]


def parity_gate(run):
    path = os.path.join(run, "parity", "parity-a.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {path} missing or unreadable ({type(err).__name__})")
    if not isinstance(doc, dict) or doc.get("parity_ok") is not True:
        raise Blocked(f"parity {path} does not say parity_ok: true")
    return doc


# --- the run steps -------------------------------------------------------------------------------------------------

def _start(a):
    """Pins, check_source, score_r10._setup (E.start, settings, MANIFEST-r9, 21190 pieces), the pin gate."""
    for path, want in sorted(DATA_PINS.items()):
        _pin(path, want)
    S = _score_r10()
    _gte_e()
    ix = _index()
    S.check_source(a.source)
    ctx = S._setup(a)
    ctx["meta"]["lane_code"]["merge_a"] = {"merge_a.py": _me()}
    _say(f"MERGE_A sha256 {_me()}")
    pin_gate(_live_pins(ix, ctx["meta"]))
    _say("PINS gate ok")
    if len(ctx["pieces"]) != PIECES:
        raise Blocked(f"pieces {len(ctx['pieces'])} != {PIECES}")
    return S, ix, ctx


def _r9_records(a, repos, sets, common):
    folder = os.path.dirname(os.path.abspath(a.manifest_r9))
    base = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    need = ("repo", "question", "file", "start_line", "end_line")
    out = {}
    for s in sets:
        recs = _json(os.path.join(folder, f"queries-r9-{s}.json"))["queries"]
        keep = [q for q in recs if all(k in q for k in need) and q["repo"] in repos]  # score_r10.py:285
        out[s] = [q for q in keep if isinstance(base["sets"][s]["main"].get(q["id"]), bool)] if common else keep
    return out


def _r10_records(S, manifest, repos, R):
    qpath = os.path.join(os.path.dirname(os.path.abspath(manifest)), S.QUESTIONS_KEY)
    S.name_rule(manifest, qpath)
    records = S.sha_gate(qpath, manifest, R10_PIN)
    scorable, unscorable, test_golds = S.check_records(records, repos, R.DATA)
    if unscorable or test_golds:
        raise Blocked(f"unscorable {unscorable} test_golds {test_golds}")
    return scorable


def _gate(ix, repos, pieces):
    """Rule 10: the five counts of run.py:213-215 summed over repos, on this piece list."""
    keys = ("test_files_indexed", "test_signal_failures", "lost_library_lines", "line_mismatch", "gap18")
    gate = dict.fromkeys(keys, 0)
    for repo in repos:
        rp = [p for p in pieces if p["repo"] == repo]
        root = os.path.join(ix.R.DATA, repo)
        full, off = ix.gate_n(root, rp), ix.gate_n(root, [p for p in rp if p["kind"] not in FREE])
        for k, v in zip(keys, (len(full["test_files_indexed"]), len(full["test_signal_failures"]),
                               sum(full["lost"].values()), off["lost"]["line-mismatch"], full["gap18"])):
            gate[k] += v
    _say(f"GATE {json.dumps(gate)} pieces {len(pieces)}")
    if any(gate.values()):
        raise Blocked(f"gate {gate}")
    return gate


def _index_lines(R, repos, pieces, tag, base=None):
    """`INDEX <repo> <tag> stored <s> deduped <d> lost <l>` from RepoIndex; with `base` (N's lost per repo), a repo that
    loses more points than N stops the run."""
    lost = {}
    for repo in repos:
        idx = R.RepoIndex(repo, [p for p in pieces if p["repo"] == repo], None, key=R.fixed_chunk_id)
        lost[repo] = idx.lost
        _say(f"INDEX {repo} {tag} stored {idx.stored} deduped {idx.merged} lost {idx.lost}")
        if base is not None and idx.lost > base[repo]:
            raise Blocked(f"index {repo} lost {idx.lost} > N's {base[repo]}")
    return lost


def _vector_lookup(texts, vectors):
    row = {t: i for i, t in enumerate(texts)}

    def lookup(batch):  # an unknown text raises KeyError, never embeds (score_r10.py:248-249)
        return [[float(x) for x in vectors[row[t]]] for t in batch]
    return lookup


def _maxdiff(a, b):
    if len(a) != len(b):
        return float("inf")
    return max((abs(float(x) - float(y)) for x, y in zip(a, b)), default=0.0)


def _jina_keys(path, settings):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    try:
        head = json.loads(lines[0])
    except (IndexError, ValueError):
        raise Blocked(f"parity cache-line 1 {path}")
    if head.get("settings") != settings:
        raise Blocked(f"parity jina-settings {path}")
    keys = set()
    for n, line in enumerate(lines[1:], start=2):
        try:
            keys.add(json.loads(line)["q"])
        except (ValueError, KeyError, TypeError):
            raise Blocked(f"parity cache-line {n} {path}")
    return keys


def _jina_key(cfg, question, pieces):
    raw = json.dumps([cfg["model"], cfg["revision"], "rerank", "", question, pieces])
    return hashlib.sha256(raw.encode()).hexdigest()


def _parity(a):
    import numpy as np
    S, ix, ctx = _start(a)
    E, R, RUN = ctx["E"], ctx["R"], _run_py()
    pieces = ctx["pieces"]
    merged = list(pieces)  # merge off: the identity
    _gate(ix, ctx["repos"], merged)
    _index_lines(R, ctx["repos"], merged, "N")
    folder = os.path.join(a.run, "parity")
    os.makedirs(folder)
    store = RUN.fresh_store(os.path.join(folder, "vectors.jsonl"), ctx["meta"]["settings"]["embed"])
    texts = list(dict.fromkeys(p["text"] for p in merged))
    _say(f"EMBED texts {len(texts)} seeded {store.seeded} reused {store.reused}")
    got = store(texts)
    src = ctx["src"]
    frozen = np.load(os.path.join(src, "freeze", "vectors.npy"))
    if len(frozen) != len(texts):
        raise Blocked(f"parity vectors freeze rows {len(frozen)} != texts {len(texts)}")
    vd = [float(np.max(np.abs(np.asarray(g, float) - frozen[i]))) for i, g in enumerate(got)]
    va = sum(d <= VEC_TOL for d in vd)
    _say(f"PARITY vectors {va}/{len(texts)} max-diff {max(vd):.3g}")
    lookup = _vector_lookup(texts, got)
    r9 = _r9_records(a, ctx["repos"], R9_SETS, common=False)
    r10 = _r10_records(S, a.manifest, ctx["repos"], R)
    every = [q for s in R9_SETS for q in r9[s]] + r10
    if len(every) != 215:
        raise Blocked(f"parity records {len(every)} != 215")
    fz = {n: _json(os.path.join(src, "freeze", f"{n}.json")) for n in ("query-vectors", "fused", "scores", "ranked")}
    base = _json(os.path.join(R10_BASE, "run-1", "result.json"))["questions"]
    base_qv = _json(os.path.join(R10_BASE, "run-1", "query-vectors.json"))
    saved_hits = ctx["saved"]["hits"]
    qv = S.question_vectors(every)
    qvec = {r["question"]: v for r, v in zip(every, qv)}
    is10 = {q["id"] for q in r10}
    qa9 = sum(_maxdiff(qvec[q["question"]], fz["query-vectors"][q["question"]]) <= VEC_TOL
              for q in every if q["id"] not in is10)
    qa10 = sum(_maxdiff(qvec[q["question"]], base_qv[q["question"]]) <= VEC_TOL for q in r10)
    found = E.search(merged, every, lookup, qvec.__getitem__, ctx["offsets"])
    fused_ok = {q["id"]: [e["id"] for e in found["fused"][q["id"]]] == (
        base[q["id"]]["fused"] if q["id"] in is10 else [e["id"] for e in fz["fused"][q["id"]]]) for q in every}
    cfg = ctx["meta"]["settings"]["jina"]
    keys9 = _jina_keys(os.path.join(R10_BASE, "parity", "jina-cache.jsonl"), cfg)
    keys10 = _jina_keys(os.path.join(R10_BASE, "run-1", "jina-cache.jsonl"), cfg)
    jk = sum(_jina_key(cfg, q["question"], [found["texts"][e["id"]] for e in found["fused"][q["id"]]])
             in (keys10 if q["id"] in is10 else keys9) for q in every)
    G = _gte_e()
    rk = {"r9": 0, "r10": 0}
    hk = {"r9": 0, "r10": 0}
    n_rank, n_top5, hits = {}, {}, {}
    for q in every:
        qid, fused = q["id"], found["fused"][q["id"]]
        part = "r10" if qid in is10 else "r9"
        saved_scores = base[qid]["scores"] if qid in is10 else fz["scores"][qid]
        ranked, hit5, rank = G.rank_question(q, fused, [found["texts"][e["id"]] for e in fused], saved_scores)
        want_ranked = base[qid]["ranked"] if qid in is10 else [e["id"] for e in fz["ranked"][qid]]
        rk[part] += [e["id"] for e in ranked] == want_ranked
        hk[part] += hit5 == (base[qid]["hit5"] if qid in is10 else saved_hits[qid][0])
        n_rank[qid], n_top5[qid], hits[qid] = rank, _top5(ranked), hit5
    base9 = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    totals = {}
    for s in R9_SETS:
        common = [q["id"] for q in r9[s] if isinstance(base9["sets"][s]["main"].get(q["id"]), bool)]
        totals[s] = [sum(hits[i] for i in common), len(common)]
    totals["r10"] = [sum(hits[q["id"]] for q in r10), len(r10)]
    n9, n10 = 175, 40
    fb9 = sum(v for i, v in fused_ok.items() if i not in is10)
    fb10 = sum(v for i, v in fused_ok.items() if i in is10)
    checks = {"vectors": [va, len(texts)], "query_vectors": [qa9, n9, qa10, n10], "fused": [fb9, n9, fb10, n10],
              "jina_keys": [jk, n9 + n10], "ranked": [rk["r9"], n9, rk["r10"], n10],
              "hits": [hk["r9"], n9, hk["r10"], n10]}
    ok = (va == len(texts) == 20047 and qa9 == fb9 == rk["r9"] == hk["r9"] == n9
          and qa10 == fb10 == rk["r10"] == hk["r10"] == n10 and jk == n9 + n10 and totals == N_TOTALS)
    for name in ("query_vectors", "fused", "ranked", "hits"):
        c = checks[name]
        _say(f"PARITY {name} r9 {c[0]}/{c[1]} r10 {c[2]}/{c[3]}")
    _say(f"PARITY jina_keys {jk}/{n9 + n10}")
    _say(f"PARITY totals {json.dumps(totals, sort_keys=True)}")
    doc = {"parity_ok": ok, "checks": checks, "totals": totals, "max_vector_diff": max(vd),
           "n_first_hit_rank": n_rank, "n_hit5": hits, "n_top5": n_top5, "merge_a_sha256": _me(),
           "meta": E.finish(ctx["meta"])}
    _say(f"PARITY parity_ok {ok} sha256 {E.publish(os.path.join(folder, 'parity-a.json'), doc)}")
    _say(f"NETWORK calls={len(R.NETWORK_CALLS)}")
    if not ok:
        raise Blocked("parity-miss: see the PARITY lines; nothing is adjusted")
    return 0


def _merge_all(ix, ctx):
    W = ctx["E"].W
    lines_of = _lines_reader(ix)
    merged, log = merge(ctx["pieces"], lines_of, ix._tools()[0],
                        progress=lambda done, total: W.progress(merge=done, total=total))
    return merged, log, lines_of


def _pieces_doc(R, merged):
    return [dict(p, id=R.fixed_chunk_id(p["repo"], p)) for p in merged]


def _counts(repos, pieces, merged, log):
    total = [0, 0, 0, 0, 0]
    for repo in repos + [None]:
        if repo is None:
            n, t, k, u, after = total
            name = "total"
        else:
            n = sum(p["repo"] == repo for p in pieces)
            k = sum(m["repo"] == repo for m in log["merges"])
            u = sum(m["repo"] == repo for m in log["unmerged"])
            t = sum(p["repo"] == repo and len(_body(p)) < TINY for p in pieces)
            after = sum(p["repo"] == repo for p in merged)
            total = [x + y for x, y in zip(total, (n, t, k, u, after))]
            name = repo
        _say(f"PIECES {name} before {n} tiny {t} merged {k} no-fit {u} after {after}")
        if after != n - k:
            raise Blocked(f"merge-count {name} after {after} != {n} - {k}")
    k = total[2]
    if k == 0 or k > MAX_MERGES:
        raise Blocked(f"merge-count total merged {k} (want 1..{MAX_MERGES})")
    for kind in ("no-fit", "no-neighbour"):
        _say(f"UNMERGED {kind} {sum(u['target'] == kind for u in log['unmerged'])}")
    news = sum(len(m["new_overlaps"]) for m in log["merges"])
    for repo in repos:
        rm = [m for m in log["merges"] if m["repo"] == repo]
        _say(f"NEW-OVERLAP {repo} merges {sum(bool(m['new_overlaps']) for m in rm)} pieces "
             f"{sum(len(m['new_overlaps']) for m in rm)}")
    _say(f"NEW-OVERLAP total merges {sum(bool(m['new_overlaps']) for m in log['merges'])} pieces {news}")
    _say(f"BY-KIND {json.dumps(log['by_kind'], sort_keys=True)}")


def _cap_check(R, merged, count, offsets):
    for p in merged:
        if "merged" not in p:
            continue
        if count(p["text"]) > CAP or R.read_end_line(p, offsets) != p["end_line"]:
            raise Blocked(f"cap {R.fixed_chunk_id(p['repo'], p)}")
    _say(f"CAP merged pieces {sum('merged' in p for p in merged)} all <= {CAP} tokens, read_end_line == end_line")


def _bm25_lines(R, repos, pieces, merged):
    from bm25 import BM25Index
    for repo in repos:
        got = []
        for ps in (pieces, merged):
            idx = R.RepoIndex(repo, [p for p in ps if p["repo"] == repo], None, key=R.fixed_chunk_id)
            bm = BM25Index(idx.chunks).bm25
            got.append((bm.corpus_size, bm.avgdl))
        _say(f"BM25 {repo} docs N {got[0][0]} A {got[1][0]} avgdl N {got[0][1]:.4f} A {got[1][1]:.4f}")


def _at_risk(a, S, ix, ctx, log):
    """Every N hit, in every set, whose collapsed top-5 hitting piece is a merge target or in a new_overlaps list;
    from N's freeze/ranked.json, the r10 baseline `ranked` and the merge log only."""
    R, RS = ctx["R"], S._load("rescore")
    targets = {m["target_n_id"] for m in log["merges"]}
    overlaps = {i for m in log["merges"] for i in m["new_overlap_n_ids"]}
    fz = _json(os.path.join(ctx["src"], "freeze", "ranked.json"))
    base = _json(os.path.join(R10_BASE, "run-1", "result.json"))["questions"]
    n_by_id = {R.fixed_chunk_id(p["repo"], p): p for p in ctx["pieces"]}
    r9 = _r9_records(a, ctx["repos"], R9_SETS, common=True)
    manifest10 = os.path.join(os.path.dirname(os.path.abspath(a.manifest_r9)), "MANIFEST-r10.json")
    recs = [(s, q) for s in R9_SETS for q in r9[s]] + [("r10", q) for q in _r10_records(S, manifest10, ctx["repos"], R)]
    out = []
    for s, q in recs:
        if s == "r10":
            if not base[q["id"]]["hit5"]:
                continue
            ranked = [dict(n_by_id[i], id=i, read_end_line=R.read_end_line(n_by_id[i], ctx["offsets"]))
                      for i in base[q["id"]]["ranked"]]
        else:
            if not ctx["saved"]["hits"][q["id"]][0]:
                continue
            ranked = fz[q["id"]]
        for e in RS.collapse_top(ranked, RS.K):
            if RS.span_hit(e, q) and (e["id"] in targets or e["id"] in overlaps):
                out.append({"id": q["id"], "set": s, "piece": e["id"], "file": e["file"],
                            "lines": [e["start_line"], e["end_line"]],
                            "why": "target" if e["id"] in targets else "new-overlap"})
    return out


def _build(a):
    import numpy as np
    S, ix, ctx = _start(a)
    E, R, RUN = ctx["E"], ctx["R"], _run_py()
    count, offsets = ix._tools()
    pieces = ctx["pieces"]
    n_lost = _index_lines(R, ctx["repos"], pieces, "N")
    merged, log, lines_of = _merge_all(ix, ctx)
    _counts(ctx["repos"], pieces, merged, log)
    invariants(pieces, merged, log, lines_of)
    gate = _gate(ix, ctx["repos"], merged)
    _cap_check(R, merged, count, offsets)
    _index_lines(R, ctx["repos"], merged, "A", base=n_lost)
    _bm25_lines(R, ctx["repos"], pieces, merged)
    folder = os.path.join(a.run, f"run-{a.n}", "index")
    os.makedirs(folder)
    store = RUN.fresh_store(os.path.join(folder, "vectors.jsonl"), ctx["meta"]["settings"]["embed"])
    texts = list(dict.fromkeys(p["text"] for p in merged))
    _say(f"EMBED texts {len(texts)} seeded {store.seeded} reused {store.reused}")
    vecs = np.asarray(store(texts), dtype=np.float32)
    if len(vecs) != len(texts):
        raise Blocked(f"index-align vectors {len(vecs)} texts {len(texts)}")
    frozen_texts = _json(os.path.join(ctx["src"], "freeze", "texts.json"))
    frozen = np.load(os.path.join(ctx["src"], "freeze", "vectors.npy"))
    row = {t: i for i, t in enumerate(frozen_texts)}
    same = [(i, row[t]) for i, t in enumerate(texts) if t in row]
    diffs = [float(np.max(np.abs(vecs[i].astype(float) - frozen[j]))) for i, j in same]
    ok = sum(d <= VEC_TOL for d in diffs)
    _say(f"EMBED-PARITY {ok}/{len(same)} max-diff {max(diffs, default=0.0):.3g}")
    if ok != len(same):
        raise Blocked(f"embed-parity {ok}/{len(same)}")
    files = {"pieces.json": E.publish(os.path.join(folder, "pieces.json"), _pieces_doc(R, merged)),
             "merge.json": E.publish(os.path.join(folder, "merge.json"), log),
             "gate.json": E.publish(os.path.join(folder, "gate.json"), gate),
             "texts.json": E.publish(os.path.join(folder, "texts.json"), texts),
             "vectors.npy": E.publish_npy(os.path.join(folder, "vectors.npy"), vecs)}
    if a.n == 1:
        files["at-risk.json"] = E.publish(os.path.join(folder, "at-risk.json"), _at_risk(a, S, ix, ctx, log))
    for name, sha in files.items():
        _say(f"WROTE run-{a.n}/index/{name} sha256 {sha}")
    _say(f"MANIFEST sha256 {E.publish(os.path.join(folder, 'manifest.json'), {'files': files})}")
    if a.n == 2:
        one = os.path.join(a.run, "run-1", "index")
        same_bytes = all(_sha_file(os.path.join(one, n)) == files[n] for n in ("pieces.json", "texts.json"))
        vmax = float(np.max(np.abs(np.load(os.path.join(one, "vectors.npy")).astype(float) - vecs.astype(float))))
        _say(f"RUN 2 build pieces/texts byte-equal {same_bytes} vector max-diff {vmax:.3g}")
        if not same_bytes or vmax > VEC_TOL:
            _say(f"BLOCKED (nondeterminism) build run 2 byte-equal {same_bytes} max-diff {vmax:.3g}")
            raise SystemExit(4)
    E.finish(ctx["meta"])
    _say(f"NETWORK calls={len(R.NETWORK_CALLS)}")
    return 0


def _load_index(a, R, merged):
    import numpy as np
    folder = os.path.join(a.run, f"run-{a.n}", "index")
    files = _json(os.path.join(folder, "manifest.json"))["files"]
    for name, sha in sorted(files.items()):
        if _sha_file(os.path.join(folder, name)) != sha:
            raise Blocked(f"index-sha {name} differs from its manifest.json")
    with open(os.path.join(folder, "pieces.json"), "rb") as fh:
        if fh.read() != json.dumps(_pieces_doc(R, merged)).encode():
            raise Blocked("index-sha the merge result differs from pieces.json")
    texts = _json(os.path.join(folder, "texts.json"))
    vectors = np.load(os.path.join(folder, "vectors.npy"))
    if len(texts) != len(vectors):
        raise Blocked("index-align")
    return _vector_lookup(texts, vectors), _sha_file(os.path.join(folder, "manifest.json"))


def _n_side(ctx, s):
    """N's per-id fused ids, scores and query vectors for set s."""
    if s == "r10":
        base = _json(os.path.join(R10_BASE, "run-1", "result.json"))["questions"]
        qv = _json(os.path.join(R10_BASE, "run-1", "query-vectors.json"))
        return ({i: v["fused"] for i, v in base.items()}, {i: v["scores"] for i, v in base.items()}, qv,
                {i: v["hit5"] for i, v in base.items()})
    src = ctx["src"]
    fused = {i: [e["id"] for e in v] for i, v in _json(os.path.join(src, "freeze", "fused.json")).items()}
    return (fused, _json(os.path.join(src, "freeze", "scores.json")),
            _json(os.path.join(src, "freeze", "query-vectors.json")), {i: v[0] for i, v in ctx["saved"]["hits"].items()})


def _score(a):
    S, ix, ctx = _start(a)
    E, R = ctx["E"], ctx["R"]
    merged, _, _ = _merge_all(ix, ctx)
    lookup, man_sha = _load_index(a, R, merged)
    _say(f"INDEX run-{a.n} manifest sha256 {man_sha} pieces {len(merged)}")
    ctx_a = dict(ctx, pieces=merged, piece_embed=lookup)
    sets = _sets(a.sets)
    for s in sets:
        read_once(a.run, s)
        records = (_r10_records(S, a.manifest, ctx["repos"], R) if s == "r10"
                   else _r9_records(a, ctx["repos"], [s], common=True)[s])
        if len(records) != WANT[s]:
            raise Blocked(f"count {s} {len(records)} != {WANT[s]}")
        n_fused, n_scores, n_qv, n_hits = _n_side(ctx, s)
        out = os.path.join(a.run, f"run-{a.n}", s)
        os.makedirs(out, exist_ok=True)
        pre = None
        if s == "dev":
            qv = S.question_vectors(records)
            qvec = {r["question"]: v for r, v in zip(records, qv)}
            pre = E.search(merged, records, lookup, qvec.__getitem__, ctx["offsets"])["fused"]
            changed = sum(not n_hits[q["id"]] and [e["id"] for e in pre[q["id"]]] != n_fused[q["id"]] for q in records)
            _say(f"CHANGED dev n-misses-with-changed-fused {changed}")
        qvec, found, scores, ranked, facts = S._score(ctx_a, records, out, len(records) * S.DEPTH)
        qmax = max(_maxdiff(qvec[q["question"]], n_qv[q["question"]]) for q in records)
        _say(f"QUERY-VECTORS {s} max-diff vs N {qmax:.3g}")
        if qmax > VEC_TOL:
            raise Blocked(f"(nondeterminism) query vectors {s} max-diff {qmax:.3g}")
        if pre is not None and any(pre[q["id"]] != found["fused"][q["id"]] for q in records):
            raise Blocked("(nondeterminism) dev fused differs between the pre-search and the scored search")
        rows = {}
        for q in records:
            hit5, rank = S.score_row(ranked[q["id"]], q)
            rows[q["id"]] = {"repo": q["repo"], "language": q["language"], "hit5": hit5, "first_hit_rank": rank,
                             "fused": [e["id"] for e in found["fused"][q["id"]]],
                             "ranked": [e["id"] for e in ranked[q["id"]]],
                             "scores": [float(x) for x in scores[q["id"]]], "top5": _top5(ranked[q["id"]])}
        same = [i for i, v in rows.items() if v["fused"] == n_fused[i]]
        _say(f"UNCHANGED {s} {len(same)}/{len(rows)}")
        for i in same:
            if _maxdiff(rows[i]["scores"], n_scores[i]) > SCORE_TOL:
                raise Blocked(f"(nondeterminism) unchanged {i}")
        totals = {"all": [sum(v["hit5"] for v in rows.values()), len(rows)], "language": {}}
        for v in rows.values():
            got = totals["language"].setdefault(v["language"], [0, 0])
            got[0], got[1] = got[0] + v["hit5"], got[1] + 1
        _say(f"RESULT {s} run-{a.n} {totals['all'][0]}/{totals['all'][1]} language "
             f"{json.dumps(totals['language'], sort_keys=True)}")
        doc = {"meta": E.finish(ctx["meta"]), "set": s, "n": a.n, "merge_a_sha256": _me(),
               "index_manifest_sha256": man_sha, "jina": facts, "questions": rows, "totals": totals}
        _say(f"WROTE run-{a.n}/{s}/result.json sha256 {E.publish(os.path.join(out, 'result.json'), doc)}")
        _say(f"JINA-CACHE run-{a.n}/{s}/jina-cache.jsonl sha256 {_sha_file(os.path.join(out, 'jina-cache.jsonl'))}")
    _say(f"NETWORK calls={len(R.NETWORK_CALLS)}")
    return 0


# --- judge and report (plain python, no model) ---------------------------------------------------------------------

def _hits(entry, record_span):
    return [e for e in entry if e["file"] == record_span[0] and e["start_line"] <= record_span[2]
            and e["read_end_line"] >= record_span[1]]


def _records_by_id():
    out = {}
    for s in R9_SETS:
        for q in _json(os.path.join(QDIR, f"queries-r9-{s}.json"))["queries"]:
            out[q["id"]] = q
    return out


def _gold(record):
    return (record["file"], record["start_line"], record["end_line"])


def _covers(lines, gold):
    return lines[0] <= gold[2] and lines[1] >= gold[1]


def _cause(change, a_row, n_top5, record, maps):
    """width / text / collapse / order for a fix or loss (information only; definitions in CAUSES)."""
    if change == "same" or record is None:
        return ""
    gold = _gold(record)
    if change == "fix":
        hit = _hits(a_row["top5"], gold)
        if not hit:
            return "order"
        piece = hit[0]
        if piece["id"] in maps["merged"]:
            return "text" if _covers(maps["targets"][piece["id"]], gold) else "width"
        return "collapse" if any(e["id"] not in maps["a_ids"] for e in n_top5) else "order"
    hit = _hits(n_top5, gold)
    if hit and hit[0]["id"] in maps["n_targets"]:
        return "text"
    return "collapse" if any(e["id"] in maps["merged"] for e in a_row["top5"]) else "order"


def _width(s, rows_a, rows_n, records, maps):
    """WIDTH line (information only): merged pieces in A's collapsed top 5; fixes whose every hitting piece is merged
    and whose target's own N lines miss the gold; fixes whose first hitting piece is an unchanged (not merged) piece."""
    k = sum(e["id"] in maps["merged"] for v in rows_a.values() for e in v["top5"])
    f = c = 0
    for q, v in rows_a.items():
        if not (v["hit5"] and not rows_n[q]):
            continue
        gold = _gold(records[q])
        hit = _hits(v["top5"], gold)
        if hit and all(e["id"] in maps["merged"] and not _covers(maps["targets"][e["id"]], gold) for e in hit):
            f += 1
        if hit and hit[0]["id"] not in maps["merged"]:
            c += 1
    line = f"WIDTH {s} merged-in-top5 {k} fixes-hit-only-on-absorbed-lines {f} fixes-whose-hitting-piece-text-is-unchanged {c}"
    _say(line)
    return line


def _merge_maps(run):
    folder = os.path.join(run, "run-1", "index")
    pieces = _json(os.path.join(folder, "pieces.json"))
    log = _json(os.path.join(folder, "merge.json"))
    merged = {p["id"]: p for p in pieces if "merged" in p}
    targets = {t["id"]: t["n_lines"] for t in log["targets"]}
    if sorted(targets) != sorted(merged):
        raise Blocked("merge-invariant merge.json targets differ from the merged pieces of pieces.json")
    return {"merged": merged, "targets": targets, "n_targets": {m["target_n_id"] for m in log["merges"]},
            "a_ids": {p["id"] for p in pieces}}


def _r10_R():
    import retrieval as R
    return R


def _judge(a, sets):
    S = _score_r10()
    _gte_e()
    parity = parity_gate(a.run)
    rows1 = {s: _json(os.path.join(a.run, "run-1", s, "result.json")) for s in sets}
    rows2 = {s: _json(os.path.join(a.run, "run-2", s, "result.json")) for s in sets}
    n_hits9 = {i: v[0] for i, v in _json(os.path.join(SOURCE_RUN, "result.json"))["hits"].items()}
    base10 = _json(os.path.join(R10_BASE, "run-1", "result.json"))["questions"]
    n_hits10 = {i: v["hit5"] for i, v in base10.items()}
    records = _records_by_id()
    if "r10" in sets:
        S_records = _r10_records(S, os.path.join(QDIR, "MANIFEST-r10.json"), sorted(
            _json(os.path.join(QDIR, "MANIFEST-r9.json"))["units"]), _r10_R())
        records.update({q["id"]: q for q in S_records})
    maps = _merge_maps(a.run)
    at_risk = _json(os.path.join(a.run, "run-1", "index", "at-risk.json"))
    flips = {s: S.flips(rows1[s], rows2[s]) for s in sets}
    for s in sets:
        _say(f"FLIPS {s} {len(flips[s])} {flips[s]}")
    per, widths = {}, []
    for s in sets:
        one = rows1[s]["questions"]
        n = n_hits10 if s == "r10" else n_hits9
        widths.append(_width(s, one, {q: n[q] for q in one}, records, maps))
        for q, v in one.items():
            change = "fix" if v["hit5"] and not n[q] else "loss" if n[q] and not v["hit5"] else "same"
            n_rank = base10[q]["first_hit_rank"] if s == "r10" else parity["n_first_hit_rank"][q]
            per[q] = {"set": s, "language": v["language"], "n_hit5": n[q], "a_hit5": v["hit5"],
                      "a_first_hit_rank": v["first_hit_rank"], "n_first_hit_rank": n_rank, "change": change,
                      "cause": _cause(change, v, parity["n_top5"][q], records.get(q), maps)}
    risk = [f"AT-RISK {r['set']} {r['id']} {r['why']} {r['file']}:{r['lines'][0]}-{r['lines'][1]} "
            f"{'held' if per[r['id']]['a_hit5'] else 'lost'}" for r in at_risk if r["set"] in sets]
    for line in risk:
        _say(line)
    _say(f"AT-RISK {'+'.join(sets)} listed {len(risk)}")
    return rows1, flips, per, widths, risk


def _judge_dev(a):
    rows1, flips, per, widths, risk = _judge(a, ["dev"])
    run2 = _json(os.path.join(a.run, "run-2", "dev", "result.json"))["questions"]
    rows = {q: {"language": v["language"], "n_hit5": v["n_hit5"], "a_hit5": v["a_hit5"]} for q, v in per.items()}
    v = verdict_dev(rows, rows1["dev"]["questions"], run2)
    one = rows1["dev"]["totals"]["all"]
    line = (f"DEV run A {one[0]}/{one[1]} (N 80/100) counted fixes {v['part1']['fixes']} losses {v['part1']['losses']} "
            f"p {v['part1']['p']} fix ids {v['part1']['fix_ids']} loss ids {v['part1']['loss_ids']}")
    _say(line)
    for ln in v["text"].splitlines():
        _say(ln)
    _say(f"EXPECTATION {EXPECTATION}")
    doc = dict(v, merge_a_sha256=_me(), dev_results_sha256={rel: _sha_file(os.path.join(a.run, rel))
                                                            for rel in DEV_RESULTS},
               flips=flips["dev"], at_risk=risk, width=widths, rows=per, dev_line=line, expectation=EXPECTATION,
               causes=CAUSES)
    _say(f"WROTE dev-verdict.json sha256 {_publish(os.path.join(a.run, 'dev-verdict.json'), doc)}")
    if flips["dev"]:
        _say(f"BLOCKED (nondeterminism) {flips['dev']}")
        return 1
    return 0


def _judge_unseen(a, sets):
    import retrieval as R
    rows1, flips, per, widths, risk = _judge(a, sets)
    dev = _json(os.path.join(a.run, "dev-verdict.json"))
    if any(flips.values()):
        doc = {"flips": flips, "merge_a_sha256": _me()}
        _publish(os.path.join(a.run, "confirm.json"), doc)
        _say(f"BLOCKED (nondeterminism) {sorted(i for f in flips.values() for i in f)}")
        return 1
    totals = {s: rows1[s]["totals"]["all"] for s in sets}
    p3 = part3(totals)
    _say(p3["text"])
    base = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    info = []
    for s in ("heldout", "github"):
        main = base["sets"][s]["main"]
        common = [q for q in rows1[s]["questions"] if isinstance(main.get(q), bool)]
        info.append(f"INFO {s} run A {totals[s][0]}/{totals[s][1]} baselines-r9 main {sum(main[q] for q in common)}"
                    f"/{len(common)}")
        _say(info[-1])
    fixes = sorted(q for q, v in per.items() if v["change"] == "fix")
    losses = sorted(q for q, v in per.items() if v["change"] == "loss")
    unseen = f"UNSEEN 105 fixes {len(fixes)} losses {len(losses)} p {R.sign_test(len(fixes), len(losses))}"
    _say(unseen)
    word = {True: "holds", False: "fails"}
    four = dev["part4"]["holds"] and not any(flips.values())
    info_only = not (dev["part1"]["holds"] and dev["part2"]["holds"])
    outcome = (f"OUTCOME part1 {word[dev['part1']['holds']]} part2 {word[dev['part2']['holds']]} part3 "
               f"{word[p3['holds']]} part4 {word[four]} part5 holds label {dev['label'] or 'none'} info-only "
               f"{'yes' if info_only else 'no'} decision: owner")
    _say(outcome)
    doc = {"part3": p3, "flips": flips, "unseen": unseen, "unseen_fix_ids": fixes, "unseen_loss_ids": losses,
           "info": info, "outcome": outcome, "width": widths, "at_risk": risk, "rows": per, "merge_a_sha256": _me()}
    _say(f"WROTE confirm.json sha256 {_publish(os.path.join(a.run, 'confirm.json'), doc)}")
    return 0


def _report(a):
    read = {}

    def load(rel):
        path = os.path.join(a.run, rel)
        read[rel] = _sha_file(path)
        return _json(path)
    parity, dev, confirm = load("parity/parity-a.json"), load("dev-verdict.json"), load("confirm.json")
    results = {(n, s): load(f"run-{n}/{s}/result.json") for n in (1, 2) for s in SETS}
    log, risk = load("run-1/index/merge.json"), load("run-1/index/at-risk.json")
    rows = dict(dev["rows"], **confirm["rows"])
    _say("id | set | language | N hit5 | N first_hit_rank | A hit5 | A first_hit_rank | change | cause")
    _say("---|---|---|---|---|---|---|---|---")
    order = {s: i for i, s in enumerate(SETS)}
    yn = {True: "yes", False: "no"}
    for q, v in sorted(rows.items(), key=lambda kv: (order[kv[1]["set"]], kv[0])):
        rank = lambda r: "miss" if r is None else str(r)  # noqa: E731
        _say(f"{q} | {v['set']} | {v['language']} | {yn[v['n_hit5']]} | {rank(v['n_first_hit_rank'])} | "
             f"{yn[v['a_hit5']]} | {rank(v['a_first_hit_rank'])} | {v['change']} | {v['cause']}")
    for s in SETS:
        t1, t2 = results[(1, s)]["totals"], results[(2, s)]["totals"]
        _say(f"TOTAL {s} N {N_TOTALS[s][0]}/{N_TOTALS[s][1]} A run-1 {t1['all'][0]}/{t1['all'][1]} run-2 "
             f"{t2['all'][0]}/{t2['all'][1]} by language {json.dumps(t1['language'], sort_keys=True)}")
        nl = {}
        for v in rows.values():
            if v["set"] == s:
                got = nl.setdefault(v["language"], [0, 0])
                got[0], got[1] = got[0] + v["n_hit5"], got[1] + 1
        _say(f"TOTAL-N {s} by language {json.dumps(nl, sort_keys=True)}")
    for ln in dev["text"].splitlines() + [confirm["part3"]["text"], confirm["unseen"], confirm["outcome"]]:
        _say(ln)
    for ln in dev["at_risk"] + confirm["at_risk"] + dev["width"] + confirm["width"]:
        _say(ln)
    _say(f"MERGES {len(log['merges'])} unmerged {len(log['unmerged'])} by_kind {json.dumps(log['by_kind'])}")
    _say(f"AT-RISK listed {len(risk)}")
    _say(f"PARITY parity_ok {parity['parity_ok']} totals {json.dumps(parity['totals'], sort_keys=True)}")
    _say(f"EXPECTATION {dev['expectation']}")
    _say(f"CAUSES {dev['causes']}")
    for rel, sha in sorted(read.items()):
        _say(f"READ {rel} sha256 {sha}")
    return 0


# --- CLI -----------------------------------------------------------------------------------------------------------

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
            p.add_argument(name, required=True, type=int if name == "--n" else str)
    return ap


def main(argv=None):
    a = _parser().parse_args(argv)
    for root in (SOURCE_RUN, R10_BASE) + tuple(getattr(a, k) for k in ("source", "base") if getattr(a, k, None)):
        if _inside(a.run, root):
            print(f"BLOCKED out-inside {a.run} is inside {root}", flush=True)
            return 2
    try:
        if getattr(a, "source", None) is not None and os.path.realpath(a.source) != os.path.realpath(SOURCE_RUN):
            raise Blocked(f"source-not-fixed-index {a.source}")
        if getattr(a, "base", None) is not None and os.path.realpath(a.base) != os.path.realpath(R10_BASE):
            raise Blocked(f"base-not-r10-base {a.base}")
        if getattr(a, "n", None) is not None and a.n not in (1, 2):
            raise Blocked(f"flags --n {a.n}: want 1 or 2")
        sets = _sets(a.sets) if getattr(a, "sets", None) is not None else None
        if a.step == "score":
            for s in sets:
                cache = os.path.join(a.run, f"run-{a.n}", s, "jina-cache.jsonl")
                if os.path.lexists(cache):
                    raise Blocked(f"cache-exists {cache}: every run needs a new empty cache")
                if os.path.lexists(os.path.join(a.run, f"run-{a.n}", s, "result.json")):
                    raise Blocked(f"out-exists run-{a.n}/{s}/result.json")
        if a.step == "build" and os.path.lexists(os.path.join(a.run, f"run-{a.n}", "index")):
            raise Blocked(f"store-exists {os.path.join(a.run, f'run-{a.n}', 'index')}: every build embeds into a new "
                          "empty store")
        if a.step == "parity" and os.path.lexists(os.path.join(a.run, "parity")):
            raise Blocked(f"store-exists {os.path.join(a.run, 'parity')}")
        for s in sets or ():
            read_once(a.run, s)
        if a.step != "parity":
            parity_gate(a.run)
        if a.step == "judge" and sets == ["dev"] and os.path.lexists(os.path.join(a.run, "dev-verdict.json")):
            raise Blocked("out-exists dev-verdict.json")
        if a.step == "judge" and sets != ["dev"] and os.path.lexists(os.path.join(a.run, "confirm.json")):
            raise Blocked("out-exists confirm.json")
        _say(f"MERGE_A sha256 {_me()} step {a.step}")
        if a.step == "parity":
            return _parity(a)
        if a.step == "build":
            return _build(a)
        if a.step == "score":
            return _score(a)
        if a.step == "judge":
            return _judge_dev(a) if sets == ["dev"] else _judge_unseen(a, sets)
        return _report(a)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
