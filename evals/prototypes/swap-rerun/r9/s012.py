"""R9 stages 0-1 (split-p4/LANE-R9-S01.md) on run H's frozen 50-candidate pools. No model is loaded or called, no index
is rebuilt; only the bge tokenizer is read (for `read_end_line`). Nothing is tuned; the decision stays the owner's.
Steps, each its own process (`.venv-app/bin/python -I -B swap-rerun/r9/s012.py <step> --run <run>`):
  freeze  [--abandoned F]  S0-F: short list (OQ0 (b)), H's pools, ranks and scores -> <run>/freeze/
  parity                   S0-P: collapse_top over the frozen lists gives H's ranks; rule off = collapse_top
  stage1  --n 1|2          S1: near-tie overlap rule (OQ1 (b)) on run 1 (freeze) or run 2 (H run-2) lists
  screen  --stage 1        the owner's screen rule against H -> screen-1.json
  report                   tables and rule lines from the files above
Top level imports the standard library only; score_r10, collapse, index and shared/ load inside a step, after their pin.
DRAFT held in the lane scratchpad: the real swap-rerun/r9/s012.py is sealed (script_seal) until the owner thaws it."""
import argparse
import glob
import hashlib
import importlib.util
import json
import os
import platform
import re
import sys

sys.dont_write_bytecode = True
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
HERE = os.path.join(LAB, "swap-rerun", "r9")
SHARED = os.path.join(LAB, "shared")
RUNS = os.path.join(SHARED, "data", "runs")
H_RUN = os.path.join(RUNS, "20261125-184640-p4-r8-h-n")
SOURCE_RUN = os.path.join(RUNS, "20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(RUNS, "20261125-022948-p4-r8-r10-base")
PROTO = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes"
BRIEF = os.path.join(PROTO, "split-p4", "LANE-R9-S01.md")
RULING = os.path.join(PROTO, "reports", "RULING-R9-S012.md")
GOLD = os.path.join(LAB, "swap-rerun", "questions", "queries-r9-dev.json")
RUN_NAME = re.compile(r"^\d{8}-\d{6}-p4-r9-s012$")
TESTS = ("test_s012.py", "test_s2_haiku_deferred.py")

PINNED = {  # LANE-R9-S01.md:53, checked before the file is imported
    "swap-rerun/r8/score_r10.py": "930d00ab1b0d31fc21e54b1bb0774374aad43802c07cc1dede228b63d5431ddc",
    "swap-rerun/fixplan/collapse.py": "eb257c9c4de24835f106ca0c1e4fd80e0057c353da548323b60e409cf9bf7851",
    "swap-rerun/index/engine.py": "9928dc73739e1e88153109dc86403dadffbde490aae1ea03a1b43e223eb25ab1",
    "shared/rerank.py": "68a650e79e13de72c727020c2d38e5b7a3914be1d6759798c5f07696a9185920",
    "swap-rerun/r8/header_h.py": "edef08daa89e5c952080b1a48bea0f4f02baa70a721684b4c7a12856be50b036"}
H_FILES = {  # ORACLE DECLARATION, LANE-R9-S01.md:46
    "run-1/dev/result.json": "4f7dd509acf7667d2500424c01be8fa1507e2a816ffa483f9c92026ab44a532f",
    "run-2/dev/result.json": "58a4c71f5279908f8ca615c8f697f56dda6bf1f3dfd7180ca01f1811db70e1c3",
    "run-1/index/pieces.json": "64271f0a55e2262d37d8e4da442901f21b0ec034f72a2413a75bbda698fc1102",
    "run-1/index/manifest.json": "15a5c7aa622933629251b7959514763ac05718e8be63b618b68883daf71ca984",
    "dev-verdict.json": "bda8939c94860da750851b28d949c2ed4178d4dfb5e1ea4a5ca1656d976f00ba"}
GOLD_SHA = "8785329ab52b048871c29555ddb8fe2bc0448f804382c4aa0203f61ae5678eb9"
# OQ0 (b) literals (LANE-R9-S01.md:22); never changed after a run.
SHORTLIST = {"questions": 44, "miss": 20, "near": 24,
             "repo": {"chartjs": 12, "excalidraw": 15, "flask": 1, "requests": 6, "zod": 10},
             "language": {"javascript": 9, "python": 7, "tsx": 12, "typescript": 16}}
FREEZE = {"questions": 44, "pool-ids": 1666, "unique-texts": 1664, "chars-by-id": 1695660, "chars-by-text": 1695542,
          "pairs": 2200}
PIECE_IDS = {"repeated": 39, "span-equal": 39, "in-pools": 2}
SPAN = ("repo", "file", "name", "start_line", "end_line", "text")
DEV, DEPTH, K, FRACTION = 100, 50, 5, 0.05
BANNED = re.compile(r"\b(keep|keeps|kept|drop|dropped|adopt|winner)\b", re.IGNORECASE)
EXPECTATION = ("stage 1 changes no short-list hit5 (OQ1 reach 0), so stage 1 is expected not-carried (0 fixes); "
               "a label, it changes nothing")
_MODS, _CALLS = {}, []


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`."""


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _inside(path, root):
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or p.startswith(r + os.sep)


def _say(line):
    print(line, flush=True)


def _publish(path, doc):
    """Write-once (header_h.py:115-126): temp file, fsync, os.link; an existing name is refused."""
    if os.path.lexists(path):
        raise Blocked(f"out-exists {path}")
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


def _pinned(rel):
    path = os.path.join(LAB, rel)
    got = _sha_file(path) if os.path.isfile(path) else "missing"
    if got != PINNED[rel]:
        raise Blocked(f"pin-code {path} sha256 {got} != {PINNED[rel]}")
    _say(f"PIN {path} {got} ok")
    return path


def _module(name, rel):
    """A pinned lab file loaded read only by path, once per process."""
    if name not in _MODS:
        path = _pinned(rel)
        spec = importlib.util.spec_from_file_location(f"s012_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MODS[name] = mod
    return _MODS[name]


def _collapse():
    return _module("collapse", "swap-rerun/fixplan/collapse.py")


def _score_r10():
    return _module("score_r10", "swap-rerun/r8/score_r10.py")


# --- seam T: near-tie collapse -----------------------------------------------------------------------------------------

def bound_of(scores):
    """OQ1 (b): 5% of the spread of the 50 scores of the list being collapsed."""
    return FRACTION * (max(scores) - min(scores))


def _lines(piece):
    return piece["read_end_line"] - piece["start_line"] + 1


def _walk(ranked, scores, bound, k=K, on=True):
    """(kept, events). The walk of collapse.py:24-29; with `on`, a piece that overlaps exactly one kept piece q, is
    near-tied to it (s_q - s_p <= bound, inclusive) and reads more lines takes q's slot (chains allowed, S1)."""
    C = _collapse()
    walk = ranked[:C.WALK]
    limit = bound([scores[e["id"]] for e in walk]) if on else None
    kept, events = [], []
    for p in walk:
        C._read_end(p)
        if len(kept) == k:
            continue
        over = [i for i, q in enumerate(kept) if C._overlaps(p, q)]
        if not over:
            kept.append(p)
            continue
        near = on and len(over) == 1 and scores[kept[over[0]]["id"]] - scores[p["id"]] <= limit
        if near and _lines(p) > _lines(kept[over[0]]):
            events.append({"swap": [kept[over[0]]["id"], p["id"]]})
            kept[over[0]] = p
        else:
            events.append({"overlap": p["id"], "with": len(over), "near_tied": bool(near)})
    return kept, events


def collapse_near(ranked, scores, bound, k=K, on=True):
    """Seam T: the kept list (at most k pieces) of `ranked[:50]`; `on=False` is today's rule (collapse_top)."""
    return _walk(ranked, scores, bound, k, on)[0]


# --- seam V: screen ----------------------------------------------------------------------------------------------------

def _rank(r):
    return "miss" if r is None else str(r)


def screen(base, one, two, near, stage=1):
    """Seam V. Fix = base miss -> stage hit, loss = base hit -> stage miss (run 1); run 2 must give 0 flips
    (score_r10.flips). Carry forward iff fixes > losses and near-miss hits lost <= 1."""
    S = _score_r10()
    if sorted(base) != sorted(one):
        raise Blocked("screen rows: stage run 1 and base hold different ids")
    try:
        flipped = S.flips({"questions": one}, {"questions": two})
    except S.Blocked as err:
        raise Blocked(f"(nondeterminism) {err}")
    if flipped:
        raise Blocked(f"(nondeterminism) {' '.join(flipped)}")
    fixes = sorted(q for q in base if not base[q]["hit5"] and one[q]["hit5"])
    losses = sorted(q for q in base if base[q]["hit5"] and not one[q]["hit5"])
    near_lost = sorted(q for q in losses if q in set(near))
    c1 = "holds" if len(fixes) > len(losses) else "fails"
    c2 = "holds" if len(near_lost) <= 1 else "fails"
    verdict = "carry-forward" if c1 == c2 == "holds" else "not-carried"
    ranks = [f"RANKS {q} {_rank(base[q]['first_hit_rank'])} -> {_rank(one[q]['first_hit_rank'])}"
             for q in sorted(near) if q in one and one[q]["first_hit_rank"] != base[q]["first_hit_rank"]]
    lines = [f"SCREEN stage {stage}: fixes {len(fixes)} {fixes} losses {len(losses)} {losses} "
             f"near-miss hits lost {len(near_lost)} {near_lost} flips 0",
             f"CLAUSE fixes > losses ({len(fixes)} > {len(losses)}): {c1}",
             f"CLAUSE near-miss hits lost <= 1 ({len(near_lost)} of {len(near)}): {c2}"] + ranks + [
             f"screen: {verdict}", "decision: owner"]
    text = "\n".join(lines)
    if BANNED.search(text):
        raise Blocked("text holds a judgement word")
    return {"stage": stage, "fixes": fixes, "losses": losses, "near_lost": near_lost, "clause1": c1, "clause2": c2,
            "screen": verdict, "decision": "owner", "flips": flipped, "ranks": ranks, "text": text}


# --- seam F: freeze (pure) ---------------------------------------------------------------------------------------------

def shortlist_of(rows):
    """OQ0 (b): ids whose H first_hit_rank is None (group miss) or 2-5 (group near), nothing else."""
    out = []
    for q in sorted(rows):
        r = rows[q]["first_hit_rank"]
        if r is None or 2 <= r <= 5:
            out.append({"id": q, "repo": rows[q]["repo"], "language": rows[q]["language"],
                        "group": "miss" if r is None else "near", "first_hit_rank": r, "hit5": rows[q]["hit5"]})
    return out


def by_id_of(records):
    """{id: last record} (header_h.py:783, engine.py:187) and the repeat groups; STOP when an id's repeats differ in a
    span field."""
    groups = {}
    for p in records:
        groups.setdefault(p["id"], []).append(p)
    repeated = {i: g for i, g in groups.items() if len(g) > 1}
    for i, g in repeated.items():
        if any(tuple(x[f] for f in SPAN) != tuple(g[0][f] for f in SPAN) for x in g):
            raise Blocked(f"piece-id {i}")
    return {i: g[-1] for i, g in groups.items()}, repeated


# --- step plumbing ----------------------------------------------------------------------------------------------------

def _guard_calls():
    """Record and refuse every subprocess start and socket connect in this process (no model, no claude, no network)."""
    def hook(event, args):
        if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "socket.connect",
                     "socket.getaddrinfo"):
            _CALLS.append(event)
            raise OSError(f"refused in an s012 step: {event}")
    sys.addaudithook(hook)


def _stamp():
    doc = {"s012_sha256": _sha_file(os.path.join(HERE, "s012.py")), "brief_sha256": _sha_file(BRIEF),
           "ruling_sha256": _sha_file(RULING), "tests_sha256": {f: _sha_file(os.path.join(HERE, f)) for f in TESTS}}
    _say(f"S012 sha256 {doc['s012_sha256']}")
    _say(f"BRIEF sha256 {doc['brief_sha256']} RULING sha256 {doc['ruling_sha256']}")
    _say("TESTS sha256 " + " ".join(f"{k} {v}" for k, v in doc["tests_sha256"].items()))
    return doc


def _meta(step):
    return {"step": step, "python": platform.python_version(), "calls_refused": list(_CALLS)}


def _h(rel):
    return os.path.join(H_RUN, rel)


def _check_h():
    for rel, want in sorted(H_FILES.items()):
        got = _sha_file(_h(rel))
        if got != want:
            raise Blocked(f"h-sha {rel} {got} != {want}")
        _say(f"H {rel} sha256 {got} ok")
    got = _sha_file(GOLD)
    if got != GOLD_SHA:
        raise Blocked(f"gold-sha {GOLD} {got} != {GOLD_SHA}")
    _say(f"GOLD {GOLD} sha256 {got} ok")


def _frozen(run, stamp):
    """freeze/manifest.json after the brief pin; every freeze file re-hashed."""
    man = _json(os.path.join(run, "freeze", "manifest.json"))
    if (man.get("brief_sha256"), man.get("ruling_sha256")) != (stamp["brief_sha256"], stamp["ruling_sha256"]):
        raise Blocked("brief-changed: live brief or ruling sha256 differs from freeze/manifest.json")
    for name, want in sorted(man["files"].items()):
        if _sha_file(os.path.join(run, "freeze", name)) != want:
            raise Blocked(f"freeze-sha {name} differs from freeze/manifest.json")
    return man


def _parity_ok(run):
    try:
        doc = _json(os.path.join(run, "parity.json"))
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {run}/parity.json missing or unreadable: {type(err).__name__}")
    if doc.get("parity_ok") is not True:
        raise Blocked("parity parity.json does not say parity_ok: true")
    return doc


def _offsets():
    return _score_r10()._load("index")._tools()[1]


def _with_read_end(piece, offsets, R):
    return dict(piece, read_end_line=R.read_end_line(piece, offsets))


def _gold():
    return {g["id"]: g for g in _json(GOLD)["queries"]}


def _all_dev(n, offsets):
    """All 100 dev ids from H's frozen files: (rows of run n, {id: piece with read_end_line}, gold)."""
    import retrieval as R
    rows = _json(_h(f"run-{n}/dev/result.json"))["questions"]
    if len(rows) != DEV:
        raise Blocked(f"all-dev {len(rows)} != {DEV}")
    by_id, _ = by_id_of(_json(_h("run-1/index/pieces.json")))
    need = {i for v in rows.values() for i in v["fused"]}
    pieces = {i: _with_read_end(by_id[i], offsets, R) for i in sorted(need)}
    return rows, pieces, _gold()


def _score_kept(kept, record):
    RS = _score_r10()._load("rescore")
    rank = next((n for n, piece in enumerate(kept, start=1) if RS.span_hit(piece, record)), None)
    return rank is not None, rank


def _lists(row, pieces):
    entries = [pieces[i] for i in row["ranked"]]
    if len(entries) != DEPTH or len(row["scores"]) != DEPTH or sorted(row["ranked"]) != sorted(row["fused"]):
        raise Blocked("pool ranked, fused and scores are not 50 of the same ids")
    return entries, dict(zip(row["fused"], row["scores"]))


# --- steps ------------------------------------------------------------------------------------------------------------

def _freeze(a, stamp):
    folder = os.path.join(a.run, "freeze")
    if os.path.lexists(folder):
        raise Blocked(f"out-exists {folder}")
    for rel in PINNED:
        _pinned(rel)
    _check_h()
    S = _score_r10()  # puts shared/ on sys.path (score_r10.py:24-25)
    import retrieval as R
    one = _json(_h("run-1/dev/result.json"))["questions"]
    two = _json(_h("run-2/dev/result.json"))["questions"]
    if len(one) != DEV or sorted(one) != sorted(two):
        raise Blocked(f"h-rows run 1 {len(one)} ids, run 2 {len(two)} ids")
    eq_r = sum(one[q]["ranked"] == two[q]["ranked"] for q in one)
    eq_f = sum(one[q]["first_hit_rank"] == two[q]["first_hit_rank"] for q in one)
    _say(f"RUN-2 ranked equal {eq_r}/{DEV} first_hit_rank equal {eq_f}/{DEV}")
    if eq_r != DEV or eq_f != DEV:
        raise Blocked("run2-differs: H run 2 ranked or first_hit_rank differs from run 1")
    short = shortlist_of(one)
    counts = {"questions": len(short), "miss": sum(s["group"] == "miss" for s in short),
              "near": sum(s["group"] == "near" for s in short), "repo": {}, "language": {}}
    for s in short:
        for part in ("repo", "language"):
            counts[part][s[part]] = counts[part].get(s[part], 0) + 1
    _say(f"SHORTLIST {json.dumps(counts, sort_keys=True)}")
    if counts != SHORTLIST:
        raise Blocked(f"shortlist-count {counts} != {SHORTLIST}")
    by_id, repeated = by_id_of(_json(_h("run-1/index/pieces.json")))
    ids = sorted({i for s in short for i in one[s["id"]]["fused"]})
    dev_pool = {i for v in one.values() for i in v["fused"]}
    for i in sorted(set(repeated) & dev_pool):
        if len({x["unit_start"] for x in repeated[i]}) != 1:
            raise Blocked(f"piece-id {i}")
    pid = {"repeated": len(repeated), "span-equal": len(repeated), "in-pools": len(set(repeated) & set(ids))}
    _say(f"PIECE-IDS repeated {pid['repeated']} span-equal {pid['span-equal']} in-pools {pid['in-pools']}")
    if pid != PIECE_IDS:
        raise Blocked(f"piece-id counts {pid} != {PIECE_IDS}")
    offsets = S._load("index")._tools()[1]
    pieces = {i: _with_read_end(by_id[i], offsets, R) for i in ids}
    same_end = sum(p["read_end_line"] == p["end_line"] for p in pieces.values())
    _say(f"READ-END equal-to-end {same_end}/{len(pieces)}")
    gold = _gold()
    rows = {}
    for s in short:
        v = one[s["id"]]
        if s["id"] not in gold:
            raise Blocked(f"gold {s['id']} missing")
        _lists(v, pieces)
        rows[s["id"]] = {"repo": v["repo"], "language": v["language"], "group": s["group"], "hit5": v["hit5"],
                         "first_hit_rank": v["first_hit_rank"], "fused": v["fused"], "ranked": v["ranked"],
                         "scores": v["scores"]}
    texts = {p["text"] for p in pieces.values()}
    got = {"questions": len(rows), "pool-ids": len(ids), "unique-texts": len(texts),
           "chars-by-id": sum(len(p["text"]) for p in pieces.values()), "chars-by-text": sum(len(t) for t in texts),
           "pairs": sum(len(v["fused"]) for v in rows.values())}
    _say("FREEZE " + " ".join(f"{k} {v}" for k, v in got.items()))
    if got != FREEZE:
        raise Blocked(f"freeze-count {got} != {FREEZE}")
    os.makedirs(folder)
    files = {"shortlist.json": _publish(os.path.join(folder, "shortlist.json"),
                                        dict(stamp, meta=_meta("freeze"), shortlist=short, counts=counts)),
             "pools.json": _publish(os.path.join(folder, "pools.json"),
                                    dict(stamp, meta=_meta("freeze"), questions=rows, pieces=pieces,
                                         read_end_equal=[same_end, len(pieces)], piece_ids=pid))}
    for name, sha in files.items():
        _say(f"WROTE freeze/{name} sha256 {sha}")
    h_sha = {rel: _sha_file(_h(rel)) for rel in H_FILES}
    sha = _publish(os.path.join(folder, "manifest.json"),
                   dict(stamp, meta=_meta("freeze"), files=files, h_sha256=h_sha, gold_sha256=_sha_file(GOLD)))
    _say(f"WROTE freeze/manifest.json sha256 {sha}")
    return 0


def _parity(a, stamp):
    _frozen(a.run, stamp)
    for rel in PINNED:
        _pinned(rel)
    _check_h()
    S, C = _score_r10(), _collapse()
    pools = _json(os.path.join(a.run, "freeze", "pools.json"))
    gold = _gold()
    dev, dev_pieces, _ = _all_dev(1, _offsets())
    res = {}
    for name, rows, pieces in (("shortlist", pools["questions"], pools["pieces"]), ("all-dev", dev, dev_pieces)):
        ok_rank = ok_off = 0
        for q, v in rows.items():
            entries, scores = _lists(v, pieces)
            ok_rank += S.score_row(entries, gold[q]) == (v["hit5"], v["first_hit_rank"])
            off = collapse_near(entries, scores, bound_of, on=False)
            ok_off += [e["id"] for e in off] == [e["id"] for e in C.collapse_top(entries)]
        res[name] = {"rank": [ok_rank, len(rows)], "rule_off": [ok_off, len(rows)]}
    n = len(pools["questions"])
    _say(f"PARITY shortlist {res['shortlist']['rank'][0]}/{n} all-dev {res['all-dev']['rank'][0]}/{DEV}")
    _say(f"PARITY rule-off shortlist {res['shortlist']['rule_off'][0]}/{n} "
         f"all-dev {res['all-dev']['rule_off'][0]}/{DEV}")
    ok = all(v[0] == v[1] for r in res.values() for v in r.values()) and res["all-dev"]["rank"][1] == DEV
    sha = _publish(os.path.join(a.run, "parity.json"), dict(stamp, meta=_meta("parity"), parity_ok=ok, checks=res))
    _say(f"PARITY parity_ok {ok} parity.json sha256 {sha}")
    if not ok:
        raise Blocked("parity: see the PARITY lines; nothing is adjusted")
    return 0


def _stage1(a, stamp):
    _frozen(a.run, stamp)
    _parity_ok(a.run)
    folder = os.path.join(a.run, f"stage1-{a.n}")
    if os.path.lexists(folder):
        raise Blocked(f"out-exists {folder}")
    for rel in PINNED:
        _pinned(rel)
    _check_h()
    pools = _json(os.path.join(a.run, "freeze", "pools.json"))
    gold = _gold()
    src = pools["questions"]
    if a.n == "2":
        two = _json(_h("run-2/dev/result.json"))["questions"]
        if any(two[q]["first_hit_rank"] != v["first_hit_rank"] for q, v in src.items()):
            raise Blocked("run2-differs: H run-2 first_hit_rank differs from run 1 on the short list")
        src = {q: dict(v, fused=two[q]["fused"], ranked=two[q]["ranked"], scores=two[q]["scores"])
               for q, v in src.items()}
    rows, info = {}, {"overlap": 0, "near_tied": 0, "swaps": 0}
    for q, v in sorted(src.items()):
        entries, scores = _lists(v, pools["pieces"])
        kept, events = _walk(entries, scores, bound_of)
        hit5, rank = _score_kept(kept, gold[q])
        swaps = [e["swap"] for e in events if "swap" in e]
        info["overlap"] += any("overlap" in e for e in events) or bool(swaps)
        info["near_tied"] += any(e.get("near_tied") for e in events) or bool(swaps)
        info["swaps"] += bool(swaps)
        rows[q] = {"repo": v["repo"], "language": v["language"], "group": v["group"], "hit5": hit5,
                   "first_hit_rank": rank, "fused": v["fused"], "ranked": v["ranked"], "scores": v["scores"],
                   "kept": [e["id"] for e in kept], "swaps": swaps, "bound": bound_of(v["scores"])}
        for old, new in swaps:
            _say(f"SWAP {q} {old} -> {new}")
    _say(f"STAGE1-INFO short-list questions with an overlap {info['overlap']} near-tied {info['near_tied']} "
         f"swapped {info['swaps']}")
    dev, dev_pieces, _ = _all_dev(a.n, _offsets())
    changes = moves = 0
    for q, v in dev.items():
        entries, scores = _lists(v, dev_pieces)
        hit5, rank = _score_kept(collapse_near(entries, scores, bound_of), gold[q])
        changes += hit5 != v["hit5"]
        moves += rank != v["first_hit_rank"]
    _say(f"ALL-DEV stage1 hit5-changes {changes} rank-moves {moves}")
    totals = {"all": [sum(r["hit5"] for r in rows.values()), len(rows)],
              "group": {g: [sum(r["hit5"] for r in rows.values() if r["group"] == g),
                            sum(r["group"] == g for r in rows.values())] for g in ("miss", "near")}}
    os.makedirs(folder)
    sha = _publish(os.path.join(folder, "result.json"),
                   {"meta": dict(_meta("stage1"), n=a.n, all_dev={"hit5_changes": changes, "rank_moves": moves},
                                 info=info), "stamp": stamp, "questions": rows, "totals": totals})
    _say(f"RESULT stage1-{a.n} hit5 {totals['all'][0]}/{totals['all'][1]} group {json.dumps(totals['group'])}")
    _say(f"WROTE stage1-{a.n}/result.json sha256 {sha}")
    return 0


def _screen(a, stamp):
    _frozen(a.run, stamp)
    _parity_ok(a.run)
    for rel in ("swap-rerun/r8/score_r10.py", "swap-rerun/fixplan/collapse.py"):
        _pinned(rel)
    short = _json(os.path.join(a.run, "freeze", "shortlist.json"))["shortlist"]
    pools = _json(os.path.join(a.run, "freeze", "pools.json"))["questions"]
    base = {s["id"]: {"hit5": s["hit5"], "first_hit_rank": s["first_hit_rank"], "scores": pools[s["id"]]["scores"]}
            for s in short}
    near = [s["id"] for s in short if s["group"] == "near"]
    one = _json(os.path.join(a.run, f"stage{a.stage}-1", "result.json"))["questions"]
    two = _json(os.path.join(a.run, f"stage{a.stage}-2", "result.json"))["questions"]
    v = screen(base, one, two, near, stage=int(a.stage))
    _say(f"FLIPS stage{a.stage} run-1 vs run-2 {len(v['flips'])} {v['flips']}")
    for line in v["text"].splitlines():
        _say(line)
    _say(f"EXPECTATION {EXPECTATION}")
    sha = _publish(os.path.join(a.run, f"screen-{a.stage}.json"),
                   dict(stamp, meta=_meta("screen"), base="H", expectation=EXPECTATION, **v))
    _say(f"WROTE screen-{a.stage}.json sha256 {sha}")
    return 0


def _report(a, stamp):
    man = _frozen(a.run, stamp)
    for folder in sorted(glob.glob(os.path.join(RUNS, "*-p4-r9-s012"))):
        path = os.path.join(folder, "freeze", "manifest.json")
        brief = _json(path).get("brief_sha256") if os.path.isfile(path) else "no freeze/manifest.json"
        _say(f"RUN-FOLDER {folder} brief {brief}")
    read = {f"freeze/{n}": os.path.join(a.run, "freeze", n) for n in list(man["files"]) + ["manifest.json"]}
    read.update({n: os.path.join(a.run, n) for n in ("parity.json", "stage1-1/result.json", "stage1-2/result.json",
                                                    "screen-1.json")})
    for name, path in read.items():
        _say(f"READ {name} sha256 {_sha_file(path)}")
    short = _json(read["freeze/shortlist.json"])["shortlist"]
    par, one = _json(read["parity.json"]), _json(read["stage1-1/result.json"])["questions"]
    scr = _json(read["screen-1.json"])
    _say(f"PARITY parity_ok {par['parity_ok']} {json.dumps(par['checks'], sort_keys=True)}")
    _say("id | group | base hit5 | base rank | stage hit5 | stage rank | change")
    for s in sorted(short, key=lambda s: (s["group"], s["id"])):
        r = one[s["id"]]
        change = ("fix" if r["hit5"] and not s["hit5"] else "loss" if s["hit5"] and not r["hit5"] else
                  "rank" if r["first_hit_rank"] != s["first_hit_rank"] else "same")
        _say(f"{s['id']} | {s['group']} | {'yes' if s['hit5'] else 'no'} | {_rank(s['first_hit_rank'])} | "
             f"{'yes' if r['hit5'] else 'no'} | {_rank(r['first_hit_rank'])} | {change}")
    for line in scr["text"].splitlines():
        _say(line)
    _say(f"EXPECTATION {scr['expectation']}")
    return 0


def _parser():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="step", required=True)
    for step in ("freeze", "parity", "stage1", "screen", "report"):
        p = sub.add_parser(step)
        p.add_argument("--run", required=True)
        if step == "freeze":
            p.add_argument("--abandoned", action="append", default=[], help="a prior run folder named as abandoned")
        if step == "stage1":
            p.add_argument("--n", required=True, choices=("1", "2"))
        if step == "screen":
            p.add_argument("--stage", required=True, choices=("1",))
    return ap


def main(argv=None):
    a = _parser().parse_args(argv)
    for root in (H_RUN, SOURCE_RUN, R10_BASE):
        if _inside(a.run, root):
            print(f"BLOCKED out-inside {a.run} is inside {root}", flush=True)
            return 2
    run = os.path.realpath(a.run)
    if os.path.dirname(run) != os.path.realpath(RUNS) or not RUN_NAME.match(os.path.basename(run)):
        print(f"BLOCKED run-name {a.run}: want {RUNS}/<YYYYMMDD-HHMMSS>-p4-r9-s012", flush=True)
        return 2
    if a.step == "freeze":
        gone = {os.path.realpath(f) for f in a.abandoned}
        for other in sorted(glob.glob(os.path.join(RUNS, "*-p4-r9-s012"))):
            if os.path.realpath(other) != run and os.path.realpath(other) not in gone:
                print(f"BLOCKED prior-run {other}", flush=True)
                return 2
    if not os.path.isdir(run):
        print(f"BLOCKED run-missing {a.run}: mkdir it first", flush=True)
        return 2
    a.run = run
    _guard_calls()
    try:
        stamp = _stamp()
        code = {"freeze": _freeze, "parity": _parity, "stage1": _stage1, "screen": _screen,
                "report": _report}[a.step](a, stamp)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1
    _say(f"CALLS refused {len(_CALLS)} {_CALLS}")
    return code


if __name__ == "__main__":
    sys.exit(main())
