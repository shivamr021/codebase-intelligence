"""R8 run E': the gte reranker replaces jina on row N; every other row-N step stays fixed. Nothing is tuned.
Steps, each its own process (no step loads both models):
  pairs  (.venv-app, under swap-rerun/fixplan/run.sh)  --source RUN --manifest MANIFEST-r10.json
         --manifest-r9 MANIFEST-r9.json --base R10-BASE --out RUN-E      row N up to the reranker -> pairs/
  replay (.venv-app, plain)  --source RUN --base R10-BASE --run RUN-E    N's saved jina scores through this file's
         writer, reader and rank seam -> parity/replay.json (parity_ok)
  score  (rerankers/.venv, under rerankers/run_heavy.sh cap)  --run RUN-E --sets dev | heldout,github,r10 --n 1|2
  judge  (.venv-app, plain)  --run RUN-E --sets dev | heldout,github,r10  -> dev-verdict.json | confirm.json
  report (.venv-app, plain)  --run RUN-E   table, totals and rule lines from replay/dev-verdict/confirm only
Top level imports the standard library only; models, score_r10, rerankers/score.py and shared/ load inside a step."""
import argparse
import hashlib
import importlib
import importlib.util
import json
import os
import resource
import sys
import time

sys.dont_write_bytecode = True
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
R8 = os.path.join(LAB, "swap-rerun", "r8")
SHARED = os.path.join(LAB, "shared")
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
RERANKERS = os.path.join(LAB, "rerankers")
if SHARED not in sys.path:
    sys.path.append(SHARED)

RUNS = os.path.join(SHARED, "data", "runs")
SOURCE_RUN = os.path.join(RUNS, "20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(RUNS, "20261125-022948-p4-r8-r10-base")
LAB_CACHE = os.path.join(RUNS, "20261121-082311-p4-lab-gte-6d", "scores-gte-6d-4d192fe85064.jsonl")
DOWNLOAD = os.path.join(RERANKERS, "logs", "download.json")
LAB_PAIRS = os.path.join(RERANKERS, "data", "pairs.jsonl")
LAB_LENGTHS = os.path.join(RERANKERS, "data", "lengths-gte-6d.json")
ARM, MODEL = "gte-6d", "Alibaba-NLP/gte-reranker-modernbert-base"
REVISION = "f7481e6055501a30fb19d090657df9ec1f79ab2c"
WEIGHT_SHA = "13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31"
SNAPSHOT = {"config.json": "c9316ff715158502dad782f35454eee18de984160618dc30afe7508feb46b7ce",
            "tokenizer.json": "2aea6ff4701d063e7e029b6be695a1659f2caaa2ae4fb0e8b18285818271becd",
            "tokenizer_config.json": "626c86908d7c711f93b0feffd8657b782cc2727b391f9be190240e8cafb626d5",
            "special_tokens_map.json": "ea97ecdbcc73713039d8d64dbb05e3689495c96657fbd9a18f5bed381be81049"}
PINS = {os.path.join(RERANKERS, "score.py"): "cc507c8be4c6b038372272890c7413346b7f9f6a8ab0b60ba5023fa4d93e9414",
        os.path.join(RERANKERS, "scoring.py"): "5e47b4fea4f1d43610bd392d1488ab8f91b4e8c50368cbea7a56d065eedc9329",
        os.path.join(RERANKERS, "scorecache.py"): "1fd904f3d07783d87168e250d2781a0fd02171a7ff22a15eb0acbe40f7a085ad",
        os.path.join(RERANKERS, "run_heavy.sh"): "b263f3eb457ac187edc5ec81b4da20cf41ae14eede4bb45df9a6a1053b3a69d4",
        DOWNLOAD: "8f4f546dcd0e6c5f78d2dd207a79aae98bd57ea79f6153fd760d919604ec1738",
        LAB_CACHE: "189a297b96dc1b9b9c01a57baf4a6524a8f6235c08ba3440d39f0a8dd5dfc04e",
        os.path.join(R8, "score_r10.py"): "930d00ab1b0d31fc21e54b1bb0774374aad43802c07cc1dede228b63d5431ddc",
        os.path.join(R10_BASE, "run-1", "result.json"):
            "ed5b7f6afabdcace3f7c3a3c11ce341e52560c24145b4b52b78684e136849dd9",
        os.path.join(R10_BASE, "parity", "parity.json"):
            "8fdcb3a3a0fdaa532fa1050ac37669f502bc1224fb23f7ad7a47e67de664e121"}
R10_PIN = "f7666d5393b97721810d3b44ea831b7e0e382c6dc3d22d5346621c4976fb0b24"
THREADS, BATCH, MAX_LENGTH, DEPTH = 8, 4, 8192, 50
SETS, R9_SETS, UNSEEN = ("dev", "heldout", "github", "r10"), ("dev", "heldout", "github"), ("heldout", "github", "r10")
WANT = {"dev": 100, "heldout": 32, "github": 33, "r10": 40}
N_TOTALS = {"dev": [80, 100], "heldout": [20, 32], "github": [23, 33], "r10": [20, 40]}  # REPORT-CK-RUN.md:31-33
BARS = {"heldout": 20, "github": 23, "r10": 20}  # N's numbers, ties pass
ARTIFACTS = ("R4-tsx-14", "R5-python-02")  # fixes count 0, losses still count
LANGUAGES = ("javascript", "python", "tsx", "typescript")
AT_RISK = {"dev": ("R4-typescript-12", "R5-typescript-04"), "github": ("R7-javascript-01",)}
EXPECTATION = ("about 2 reachable dev fixes (R4-tsx-07, R4-typescript-10, both N misses) against 2 at-risk hits, "
               "so rule 1 is expected to fail (ADHD-P4-r8-plan.md:24); a label, it changes nothing")
ANCHOR_LINES, ANCHOR_TOL, OVERLAP_TOL, PROBE = (9951, 10000), 1e-4, 1e-3, "R4-typescript-12"
LAB_RATE_S, LAB_RATE_PAIRS = 2524.4, 10000  # P4-lab-swap.md:127


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`; the message starts with the gate's word."""


# --- small helpers -------------------------------------------------------------------------------------------------

def _sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _sha_text(text):
    return _sha_bytes(text.encode())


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


def _jsonl(path):
    """Plain JSON lines (never through ScoreCache, which cuts a torn last line in place)."""
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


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


def _score_r10():
    if R8 not in sys.path:
        sys.path.append(R8)
    import score_r10
    if os.path.realpath(score_r10.__file__) != os.path.realpath(os.path.join(R8, "score_r10.py")):
        raise Blocked(f"module score_r10 is {score_r10.__file__}")
    return score_r10


def _by_path(name, path):
    """The lab module `name`, loaded read only from `path` once (reused when already loaded from that file)."""
    mod = sys.modules.get(name)
    if mod is not None:
        if os.path.realpath(getattr(mod, "__file__", "") or "") != os.path.realpath(path):
            raise Blocked(f"module {name} is {getattr(mod, '__file__', None)}, not {path}")
        return mod
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _lab():
    """(score, scoring, scorecache): rerankers/score.py by path (it puts rerankers/ on sys.path, score.py:16-18)."""
    score = _by_path("score", os.path.join(RERANKERS, "score.py"))
    scoring = importlib.import_module("scoring")
    if os.path.realpath(scoring.__file__) != os.path.realpath(os.path.join(RERANKERS, "scoring.py")):
        raise Blocked(f"module scoring is {scoring.__file__}")
    return score, scoring, _scorecache()


def _scorecache():
    return _by_path("scorecache", os.path.join(RERANKERS, "scorecache.py"))


def _pins():
    """G03: every pinned file re-hashed before it is imported or read."""
    for path, want in PINS.items():
        got = _sha_file(path) if os.path.isfile(path) else "missing"
        if got != want:
            raise Blocked(f"pin-file {path} sha256 {got} != {want}")
        _say(f"PIN {path} {got} ok")


# --- seams (tested) ------------------------------------------------------------------------------------------------

def pin_gate(download_json):
    """G2: the snapshot folder of the gte entry of `download_json` (the file score.py:20 reads) when its revision,
    folder name, weight sha256 and 4 snapshot files equal this file's literals; decided before any load."""
    with open(download_json, encoding="utf-8") as fh:
        entry = json.load(fh).get(MODEL) or {}
    if entry.get("revision") != REVISION:
        raise Blocked(f"pin revision {entry.get('revision')} != {REVISION}")
    path = entry.get("path") or ""
    if os.path.basename(os.path.normpath(path)) != REVISION:
        raise Blocked(f"pin path {path} does not end in the revision folder {REVISION}")
    weights = os.path.join(path, "model.safetensors")
    got = _sha_file(weights) if os.path.isfile(weights) else "missing"
    listed = (entry.get("weights") or {}).get("model.safetensors")
    if got != WEIGHT_SHA or listed != WEIGHT_SHA:
        raise Blocked(f"pin sha model.safetensors {got} (listed {listed}) != {WEIGHT_SHA}")
    for name, want in SNAPSHOT.items():
        file = os.path.join(path, name)
        got = _sha_file(file) if os.path.isfile(file) else "missing"
        if got != want:
            raise Blocked(f"pin {name} sha256 {got} != {want}")
    return path


def offline_gate(environ):
    """G3: refuses unless HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1, then installs score.no_network."""
    for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"):
        if environ.get(key) != "1":
            raise Blocked(f"offline {key} is {environ.get(key)!r}, want '1'")
    score, _, _ = _lab()
    score.no_network()


def network_end(calls):
    """G3 end check: refuses when the socket guard counted any call."""
    if calls:
        raise Blocked(f"network calls {len(calls)} {list(calls)[:5]}")


def gte_scorer(revision, weight_sha, threads, batch):
    """G1: the lab's gte scorer (score.load_scorer -> scoring.load -> scoring.GteScorer), raw logits, pinned."""
    score, scoring, _ = _lab()
    pin_gate(DOWNLOAD)
    pin = score.PINS[score.MODEL[ARM]]
    if pin["revision"] != revision or pin["weights"]["model.safetensors"] != weight_sha:
        raise Blocked(f"pin score.PINS {pin['revision']} {pin['weights']['model.safetensors']} differ")
    scorer = score.load_scorer(ARM, threads, batch)
    if type(scorer) is not scoring.GteScorer or scorer.batch != BATCH or scorer.max_length != MAX_LENGTH:
        raise Blocked(f"scorer {type(scorer).__name__} batch {getattr(scorer, 'batch', None)} max_length "
                      f"{getattr(scorer, 'max_length', None)} != GteScorer {BATCH} {MAX_LENGTH}")
    return scorer


def pair_plan(fused_by_set, ids_by_set):
    """P: {set: pairs, total}, counting each question's own fused list."""
    plan = {s: sum(len(fused_by_set[s][q]) for q in ids) for s, ids in ids_by_set.items()}
    return dict(plan, total=sum(plan.values()))


def plan_gate(plan, ids_by_set):
    """P gate: each set's plan equals len(ids) x 50 and the total is their sum."""
    for s, ids in ids_by_set.items():
        if plan.get(s) != len(ids) * DEPTH:
            raise Blocked(f"plan {s} {plan.get(s)} != {len(ids) * DEPTH}")
    if plan.get("total") != sum(len(ids) * DEPTH for ids in ids_by_set.values()):
        raise Blocked(f"plan total {plan.get('total')}")
    return plan


def rank_question(record, fused, texts, scores):
    """K: (ranked entries, hit5, first_hit_rank): `RR.rerank_saved` with these scores (stable sort, ties keep fused
    order, depth 50) then `score_r10.score_row` (collapse, strict span-hit@5, 1-based rank)."""
    if len(scores) != len(fused) or len(texts) != len(fused):
        raise Blocked(f"count {len(scores)} scores and {len(texts)} texts for {len(fused)} fused entries "
                      f"({record.get('id')})")
    import rerank as RR
    S = _score_r10()
    qid = record["id"]
    got = [float(s) for s in scores]
    ranked = RR.rerank_saved([record], {qid: fused}, {e["id"]: t for e, t in zip(fused, texts)},
                             lambda *_: got)[qid]
    hit5, rank = S.score_row(ranked, record)
    return ranked, hit5, rank


def flip_ids(one, two):
    """D: score_r10.flips on {id: {hit5, scores}} rows (hit change, or any of the 50 scores past 1e-4)."""
    return _score_r10().flips({"questions": one}, {"questions": two})


def _sign_test(wins, losses):
    import retrieval
    return retrieval.sign_test(wins, losses)


def verdict(rows, flips):
    """V: pre-registered parts 1, 2, 4, 5 on dev rows {id: {language, n_hit5, gte_hit5}}; a measurement only."""
    fixes = sorted(q for q, r in rows.items() if not r["n_hit5"] and r["gte_hit5"])
    losses = sorted(q for q, r in rows.items() if r["n_hit5"] and not r["gte_hit5"])
    counted = [q for q in fixes if q not in ARTIFACTS]
    p = _sign_test(len(counted), len(losses))
    one = len(counted) > len(losses) and p < 0.05
    by = {lang: [0, 0] for lang in LANGUAGES}
    for q in counted:
        by.setdefault(rows[q]["language"], [0, 0])[0] += 1
    for q in losses:
        by.setdefault(rows[q]["language"], [0, 0])[1] += 1
    two = sum(f > 0 for f, _ in by.values()) >= 2 and all(l <= f for f, l in by.values())
    four = not flips
    label = "promising" if not losses and len(counted) >= 3 else None
    word = {True: "holds", False: "fails"}
    text = "\n".join([
        f"part 1: {word[one]} (sign test: counted fixes {len(counted)}, losses {len(losses)}, p {p}; needs fixes > "
        f"losses and p < 0.05; artifact fixes not counted {[q for q in fixes if q in ARTIFACTS]})",
        f"part 2: {word[two]} (spread, counted fixes/losses by language: "
        + ", ".join(f"{k} {f}/{l}" for k, (f, l) in sorted(by.items())) + ")",
        f"part 4: {word[four]} (dev run-2 flips {len(flips)} {list(flips)})",
        "part 5: holds (declared pick: 1 arm, 0 variants, no pick)",
        f"label: {label or 'none'}",
        "decision: owner"])
    return {"part1": {"holds": one, "p": p, "fixes": len(counted), "losses": len(losses), "fix_ids": fixes,
                      "counted_fix_ids": counted, "loss_ids": losses},
            "part2": {"holds": two, "languages": by}, "part4": {"holds": four, "flips": list(flips)},
            "part5": {"holds": True, "arms": 1, "variants": 0, "pick": None}, "label": label, "text": text}


def part3(totals):
    """V part 3: held-out >= 20/32, GitHub >= 23/33, r10 >= 20/40 (N's numbers; ties pass)."""
    for s in UNSEEN:
        if totals[s][1] != WANT[s]:
            raise Blocked(f"count {s} {totals[s][1]} != {WANT[s]}")
    each = {s: totals[s][0] >= BARS[s] for s in UNSEEN}
    holds = all(each.values())
    text = (f"part 3: {'holds' if holds else 'fails'} (one look: "
            + ", ".join(f"{s} {totals[s][0]}/{totals[s][1]} bar {BARS[s]}" for s in UNSEEN) + "; ties pass)")
    return {"holds": holds, "sets": each, "totals": {s: totals[s] for s in UNSEEN}, "text": text}


def read_once(run, name):
    """O: the pairs path of `name`; held-out, GitHub and r10 only after a dev-verdict.json written by this file for the
    dev scores files on disk. Decided before any pairs, cache or scores file of that set is opened."""
    pairs = os.path.join(run, "pairs", f"pairs-{name}.json")
    if name == "dev":
        return pairs
    if name not in UNSEEN:
        raise Blocked(f"read-once unknown set {name}")
    path = os.path.join(run, "dev-verdict.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"read-once {name}: no readable {path} ({type(err).__name__})")
    if not isinstance(doc, dict) or doc.get("gte_e_sha256") != _me():
        raise Blocked(f"read-once {name}: dev-verdict.json was not written by this gte_e.py")
    want = doc.get("scores_sha256") or {}
    for rel in ("run-1/scores-dev.json", "run-2/scores-dev.json"):
        file = os.path.join(run, rel)
        if not isinstance(want.get(rel), str) or not os.path.isfile(file) or _sha_file(file) != want[rel]:
            raise Blocked(f"read-once {name}: {rel} differs from its dev-verdict.json sha256")
    return pairs


# --- shared run pieces ---------------------------------------------------------------------------------------------

def _sets(text):
    names = [s for s in text.split(",") if s]
    if not names or any(s not in SETS for s in names) or len(set(names)) != len(names):
        raise Blocked(f"sets {text}: want dev or a list of {list(UNSEEN)}")
    if "dev" in names and len(names) > 1:
        raise Blocked(f"sets-mixed {text}: dev is judged alone, before any other set")
    return [s for s in SETS if s in names]


def _load_pairs(run, sets, gate=True):
    """{set: pairs doc} after each pairs file re-hashes to pairs/manifest.json; with `gate`, through read_once (score
    and judge). Replay (gate off) reads N's own saved scores only, before any gte score of an unseen set exists."""
    try:
        files = _json(os.path.join(run, "pairs", "manifest.json"))["files"]
    except (OSError, ValueError, KeyError, TypeError) as err:
        raise Blocked(f"pairs-sha manifest unreadable: {err!r}")
    out = {}
    for s in sets:
        path = read_once(run, s) if gate else os.path.join(run, "pairs", f"pairs-{s}.json")
        name = os.path.basename(path)
        if not os.path.isfile(path) or _sha_file(path) != files.get(name):
            raise Blocked(f"pairs-sha {name} differs from pairs/manifest.json")
        out[s] = _json(path)
        if len(out[s]) != WANT[s]:
            raise Blocked(f"count {s} {len(out[s])} != {WANT[s]}")
    return out


def _open_cache(path, settings):
    if os.path.lexists(path):
        raise Blocked(f"cache-exists {path}")
    return _scorecache().ScoreCache(path, settings)


def _cache_question(cache, qid, texts, scores):
    """Cache rows (G01): (question id, fused index 0-49, sha256 of the text at that index, score)."""
    if len(texts) != len(scores):
        raise Blocked(f"count {len(scores)} scores for {len(texts)} texts ({qid})")
    for i, (text, s) in enumerate(zip(texts, scores)):
        cache.add(qid, i, _sha_text(text), float(s))


def _publish_scores(path, scores):
    return _publish(path, {q: [float(x) for x in v] for q, v in scores.items()})


def _read_scores(folder, name, prefix, pairs):
    """{id: 50 floats} of folder/scores-<name>.json once the cache folder/<prefix>-<name>.jsonl holds, for every id,
    indexes 0-49 exactly once, each `h` the sha256 of texts[i] and each `s` equal to the saved float."""
    scores = _json(os.path.join(folder, f"scores-{name}.json"))
    rows = _jsonl(os.path.join(folder, f"{prefix}-{name}.jsonl"))
    seen = {}
    for row in rows[1:]:
        seen.setdefault(row["q"], {}).setdefault(row["id"], []).append(row)
    bad = [] if sorted(scores) == sorted(pairs) == sorted(seen) else ["ids"]
    for q, doc in pairs.items():
        got, vals, n = seen.get(q, {}), scores.get(q), len(doc["texts"])
        if (sorted(got) != list(range(n)) or any(len(v) != 1 for v in got.values()) or not isinstance(vals, list)
                or len(vals) != n or any(got[i][0]["h"] != _sha_text(t) or got[i][0]["s"] != vals[i]
                                         for i, t in enumerate(doc["texts"]))):
            bad.append(q)
    if bad:
        raise Blocked(f"scores {folder}/scores-{name}.json: {len(bad)} fail the cache check {bad[:5]}")
    return scores


def _replay_doc(run):
    path = os.path.join(run, "parity", "replay.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {path} missing or unreadable: {type(err).__name__}")
    if doc.get("parity_ok") is not True:
        raise Blocked(f"parity {path} parity_ok={doc.get('parity_ok')!r}")
    return doc


# --- step: pairs ---------------------------------------------------------------------------------------------------

def _pairs(a):
    out = os.path.join(a.out, "pairs")
    if os.path.lexists(os.path.join(out, "manifest.json")):
        raise Blocked(f"out-exists {out}/manifest.json")
    if os.path.realpath(a.source) != os.path.realpath(SOURCE_RUN) or os.path.realpath(a.base) != os.path.realpath(
            R10_BASE):
        raise Blocked(f"source-or-base {a.source} {a.base}")
    _say(f"GTE_E sha256 {_me()}")
    _pins()
    S = _score_r10()
    S.check_source(a.source)
    ctx = S._setup(a)
    E, src = ctx["E"], ctx["src"]
    import retrieval as R
    folder9 = os.path.dirname(os.path.abspath(a.manifest_r9))
    base9 = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    by_set = {}
    for s in R9_SETS:
        recs = _json(os.path.join(folder9, f"queries-r9-{s}.json"))["queries"]
        recs = [q for q in recs if all(k in q for k in S.NEED) and q["repo"] in ctx["repos"]]  # score_r10.py:285
        by_set[s] = [q for q in recs if isinstance(base9["sets"][s]["main"].get(q["id"]), bool)]  # score_r10.py:303
    qpath = os.path.join(os.path.dirname(os.path.abspath(a.manifest)), S.QUESTIONS_KEY)
    S.name_rule(a.manifest, qpath)
    records = S.sha_gate(qpath, a.manifest, R10_PIN)
    doc10 = _json(a.manifest)
    if doc10.get("counts", {}).get("per_repo") != {r: S.PER_REPO for r in ctx["repos"]}:
        raise Blocked(f"per-repo MANIFEST-r10 counts {doc10.get('counts')}")
    scorable, unscorable, test_golds = S.check_records(records, ctx["repos"], R.DATA)
    if unscorable or test_golds:
        raise Blocked(f"unscorable {unscorable} test_golds {test_golds}")
    by_set["r10"] = scorable
    if {s: len(v) for s, v in by_set.items()} != WANT:
        raise Blocked(f"count {({s: len(v) for s, v in by_set.items()})} != {WANT}")
    every = [q for s in SETS for q in by_set[s]]
    if len({q["id"] for q in every}) != len(every):
        raise Blocked("count duplicate question ids across sets")
    qv = S.question_vectors(every)
    qvec = {r["question"]: v for r, v in zip(every, qv)}
    found = E.search(ctx["pieces"], every, ctx["piece_embed"], qvec.__getitem__, ctx["offsets"])
    fz = {n: _json(os.path.join(src, "freeze", f"{n}.json")) for n in ("query-vectors", "fused")}
    b10 = _json(os.path.join(R10_BASE, "run-1", "result.json"))
    bqv = _json(os.path.join(R10_BASE, "run-1", "query-vectors.json"))
    r9, r10 = [q for s in R9_SETS for q in by_set[s]], by_set["r10"]
    va = [S._diff(qvec[q["question"]], fz["query-vectors"][q["question"]]) for q in r9]
    vb = [S._diff(qvec[q["question"]], bqv[q["question"]]) for q in r10]
    fa = sum(found["fused"][q["id"]] == fz["fused"][q["id"]] for q in r9)
    fb = sum([e["id"] for e in found["fused"][q["id"]]] == b10["questions"][q["id"]]["fused"] for q in r10)
    full = sum(len(found["fused"][q["id"]]) == DEPTH for q in every)
    cfg = ctx["meta"]["settings"]["jina"]
    keys9 = {row["q"] for row in _jsonl(os.path.join(R10_BASE, "parity", "jina-cache.jsonl"))[1:]}
    keys10 = {row["q"] for row in _jsonl(os.path.join(R10_BASE, "run-1", "jina-cache.jsonl"))[1:]}

    def key(x):  # engine.py:201-202
        pieces = [found["texts"][e["id"]] for e in found["fused"][x["id"]]]
        return _sha_text(json.dumps([cfg["model"], cfg["revision"], "rerank", "", x["question"], pieces]))
    kk = sum(key(q) in keys9 for q in r9) + sum(key(q) in keys10 for q in r10)
    pa, pb = sum(d <= S.VEC_TOL for d in va), sum(d <= S.VEC_TOL for d in vb)
    checks = {"query_vectors_r9": [pa, len(r9)], "query_vectors_r10": [pb, len(r10)], "fused_r9": [fa, len(r9)],
              "fused_r10": [fb, len(r10)], "lists_of_50": [full, len(every)], "jina_keys": [kk, len(every)],
              "max_vector_diff_r9": max(va), "max_vector_diff_r10": max(vb)}
    _say(f"PAIRS-CHECK query vectors r9 {pa}/{len(r9)} max-diff {max(va):.3g} r10 {pb}/{len(r10)} "
         f"max-diff {max(vb):.3g}")
    _say(f"PAIRS-CHECK fused r9 {fa}/{len(r9)} r10 {fb}/{len(r10)}; lists of 50 {full}/{len(every)}")
    _say(f"PAIRS-CHECK jina keys {kk}/{len(every)}")
    if not (pa == fa == len(r9) and pb == fb == len(r10) and full == kk == len(every)):
        raise Blocked(f"pairs-check {checks}")
    ids = {s: [q["id"] for q in by_set[s]] for s in SETS}
    plan = plan_gate(pair_plan({s: found["fused"] for s in SETS}, ids), ids)
    os.makedirs(out, exist_ok=True)
    files = {}
    for s in SETS:
        doc = {q["id"]: {"record": q, "fused": found["fused"][q["id"]],
                         "texts": [found["texts"][e["id"]] for e in found["fused"][q["id"]]]} for q in by_set[s]}
        files[f"pairs-{s}.json"] = E.publish(os.path.join(out, f"pairs-{s}.json"), doc)
        _say(f"WROTE pairs-{s}.json sha256 {files[f'pairs-{s}.json']}")
    _say("PLAN new reranker pairs " + " ".join(f"{s} {plan[s]}" for s in SETS) + f" total {plan['total']}")
    man = {"files": files, "plan": plan, "checks": checks, "gte_e_sha256": _me(), "meta": E.finish(ctx["meta"])}
    _say(f"WROTE pairs/manifest.json sha256 {E.publish(os.path.join(out, 'manifest.json'), man)}")
    return 0


# --- step: replay --------------------------------------------------------------------------------------------------

def _replay(a):
    if os.path.realpath(a.source) != os.path.realpath(SOURCE_RUN) or os.path.realpath(a.base) != os.path.realpath(
            R10_BASE):
        raise Blocked(f"source-or-base {a.source} {a.base}")
    par = os.path.join(a.run, "parity")
    if os.path.lexists(os.path.join(par, "replay.json")):
        raise Blocked(f"out-exists {par}/replay.json")
    _say(f"GTE_E sha256 {_me()}")
    _pins()
    S = _score_r10()
    S.check_source(a.source)
    for n in (1, 2):
        if os.path.lexists(os.path.join(a.run, f"run-{n}")):
            raise Blocked(f"out-exists {a.run}/run-{n}: replay runs before any gte score")
    pairs = _load_pairs(a.run, SETS, gate=False)
    fz = {n: _json(os.path.join(a.source, "freeze", f"{n}.json")) for n in ("scores", "ranked")}
    res = _json(os.path.join(a.source, "result.json"))
    b10 = _json(os.path.join(R10_BASE, "run-1", "result.json"))
    cfg = res["settings"]["jina"]
    os.makedirs(par, exist_ok=True)
    rows, totals, written = {}, {}, {}
    ok_ranked = {"r9": 0, "r10": 0}
    ok_hit = {"r9": 0, "r10": 0}
    ok_rank10 = 0
    for s in SETS:
        saved = {q: (b10["questions"][q]["scores"] if s == "r10" else fz["scores"][q]) for q in pairs[s]}
        cache = _open_cache(os.path.join(par, f"jina-{s}.jsonl"), cfg)
        for q, doc in pairs[s].items():
            _cache_question(cache, q, doc["texts"], saved[q])
        written[f"scores-{s}.json"] = _publish_scores(os.path.join(par, f"scores-{s}.json"), saved)
        back = _read_scores(par, s, "jina", pairs[s])
        part = "r10" if s == "r10" else "r9"
        for q, doc in pairs[s].items():
            ranked, hit5, rank = rank_question(doc["record"], doc["fused"], doc["texts"], back[q])
            want_ranked = b10["questions"][q]["ranked"] if s == "r10" else [e["id"] for e in fz["ranked"][q]]
            want_hit = b10["questions"][q]["hit5"] if s == "r10" else res["hits"][q][0]
            ok_ranked[part] += [e["id"] for e in ranked] == want_ranked
            ok_hit[part] += hit5 == want_hit
            if s == "r10":
                ok_rank10 += rank == b10["questions"][q]["first_hit_rank"]
            rows[q] = {"set": s, "language": doc["record"]["language"], "hit5": hit5, "first_hit_rank": rank}
        totals[s] = [sum(rows[q]["hit5"] for q in pairs[s]), len(pairs[s])]
        written[f"jina-{s}.jsonl"] = _sha_file(os.path.join(par, f"jina-{s}.jsonl"))
    n9 = sum(len(pairs[s]) for s in R9_SETS)
    ok = (ok_ranked == {"r9": n9, "r10": 40} and ok_hit == {"r9": n9, "r10": 40} and ok_rank10 == 40
          and totals == N_TOTALS)
    doc = {"parity_ok": ok, "ranked": {k: [v, n9 if k == "r9" else 40] for k, v in ok_ranked.items()},
           "hit5": {k: [v, n9 if k == "r9" else 40] for k, v in ok_hit.items()}, "r10_first_hit_rank": [ok_rank10, 40],
           "totals": totals, "rows": rows, "written_sha256": written, "gte_e_sha256": _me()}
    _say(f"REPLAY ranked ids r9 {ok_ranked['r9']}/{n9} r10 {ok_ranked['r10']}/40")
    _say(f"REPLAY hit5 r9 {ok_hit['r9']}/{n9} r10 {ok_hit['r10']}/40; r10 first_hit_rank {ok_rank10}/40")
    _say("REPLAY totals " + " ".join(f"{s} {t[0]}/{t[1]}" for s, t in totals.items()))
    for name, sha in written.items():
        _say(f"WROTE parity/{name} sha256 {sha}")
    _say(f"REPLAY parity_ok {ok} sha256 {_publish(os.path.join(par, 'replay.json'), doc)}")
    if not ok:
        raise Blocked("parity-miss: see the REPLAY lines; nothing is adjusted")
    return 0


# --- step: score ---------------------------------------------------------------------------------------------------

class _Counting:
    """The loaded model, unchanged, with a callback after each forward (one per 4-pair batch) for PROGRESS lines."""

    def __init__(self, model, tick):
        self.model, self.tick = model, tick

    def __call__(self, *args, **kwargs):
        out = self.model(*args, **kwargs)
        self.tick(int(kwargs["input_ids"].shape[0]))
        return out


def _census(snap, scoring, pairs, sets):
    """I3, information only: gte token lengths per set and a minutes projection from the lab rate."""
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(snap, local_files_only=True)
    one = scoring.GteScorer(tok, None, 1)
    lab = _json(LAB_LENGTHS)
    lab_tokens = sum(lab["lengths"].values())
    pairs_n = tokens = 0
    for s in sets:
        lens, worst = [], 0
        for doc in pairs[s].values():
            got = [one.length(doc["record"]["question"], t) for t in doc["texts"]]
            lens += got
            worst = max([worst] + [len(got[i:i + BATCH]) * max(got[i:i + BATCH]) for i in range(0, len(got), BATCH)])
        v = sorted(lens)
        _say(f"LENGTHS {s} max {v[-1]} median {v[len(v) // 2]} over8192 {sum(n > MAX_LENGTH for n in v)} "
             f"worst-batch {worst}")
        pairs_n, tokens = pairs_n + len(v), tokens + sum(v)
    _say(f"PROJECTION pairs {pairs_n} tokens {tokens}: {pairs_n * LAB_RATE_S / LAB_RATE_PAIRS / 60:.1f} min by pairs, "
         f"{tokens * LAB_RATE_S / lab_tokens / 60:.1f} min by tokens (lab {LAB_RATE_S} s for {LAB_RATE_PAIRS} pairs, "
         f"{lab_tokens} tokens, median {lab['median']})")


def _anchor(scorer):
    """I2: lab pairs.jsonl lines 9951-10000 (R7-tsx-10, 50 pairs, one call in file order) within 1e-4 of the lab."""
    lo, hi = ANCHOR_LINES
    with open(LAB_PAIRS, encoding="utf-8") as fh:
        ps = [json.loads(line) for n, line in enumerate(fh, start=1) if lo <= n <= hi]
    lab = {(r["q"], r["id"]): r["s"] for r in _jsonl(LAB_CACHE)[1:]}
    if len(ps) != hi - lo + 1 or {p["q"] for p in ps} != {"R7-tsx-10"}:
        raise Blocked(f"anchor lines {lo}-{hi} are not the 50 R7-tsx-10 pairs")
    got = scorer(ps[0]["query"], [p["text"] for p in ps])
    diffs = [abs(float(g) - lab[(p["q"], p["id"])]) for g, p in zip(got, ps)]
    _say(f"ANCHOR R7-tsx-10 pairs {len(diffs)} max-diff {max(diffs):.3g}")
    if len(diffs) != hi - lo + 1 or max(diffs) > ANCHOR_TOL:
        raise Blocked(f"anchor max-diff {max(diffs):.3g} > {ANCHOR_TOL}")


def _score(a):
    sets = _sets(a.sets)
    sub = os.path.join(a.run, f"run-{a.n}")
    for s in sets:  # C: checked before G1 and before any ScoreCache opens
        for name in (f"gte-{s}.jsonl", f"scores-{s}.json"):
            if os.path.lexists(os.path.join(sub, name)):
                raise Blocked(f"cache-exists {os.path.join(sub, name)}: every run scores into a new cache")
    for s in sets:
        read_once(a.run, s)
    _say(f"GTE_E sha256 {_me()}")
    _pins()
    score, scoring, _ = _lab()
    snap = pin_gate(DOWNLOAD)
    for name, sha in SNAPSHOT.items():
        _say(f"PIN {os.path.join(snap, name)} {sha} ok")
    _say(f"PIN {os.path.join(snap, 'model.safetensors')} {WEIGHT_SHA} ok (revision {REVISION})")
    offline_gate(os.environ)
    st = score.settings(ARM, THREADS, BATCH)
    with open(LAB_CACHE, encoding="utf-8") as fh:
        header = json.loads(fh.readline())["settings"]
    if st != header:
        raise Blocked(f"settings {st} != lab header {header}")
    _say(f"SETTINGS = lab header {json.dumps(st, sort_keys=True)}")
    _replay_doc(a.run)
    pairs = _load_pairs(a.run, sets)
    ids = {s: list(pairs[s]) for s in sets}
    plan = plan_gate(pair_plan({s: {q: d["fused"] for q, d in pairs[s].items()} for s in sets}, ids), ids)
    _say(f"PLAN new reranker pairs {plan['total']}")
    score.lane_start()
    _census(snap, scoring, pairs, sets)
    t0 = time.time()
    scorer = gte_scorer(REVISION, WEIGHT_SHA, THREADS, BATCH)
    if scorer.batch != header["batch"] or scorer.max_length != header["max_length"]:
        raise Blocked(f"scorer batch {scorer.batch} max_length {scorer.max_length} != lab header")
    _say(f"SCORER GteScorer batch {scorer.batch} max_length {scorer.max_length} load_s {time.time() - t0:.1f}")
    _anchor(scorer)
    model = scorer.model
    state = {"set": None, "done": 0}

    def tick(k):
        state["done"] += k
        score.progress(set=state["set"], done=state["done"], total=plan[state["set"]])
    scorer.model = _Counting(model, tick)
    os.makedirs(sub, exist_ok=True)
    out, scored, t1 = {}, 0, time.time()
    for s in sets:
        cache = _open_cache(os.path.join(sub, f"gte-{s}.jsonl"), st)
        state.update(set=s, done=0)
        out[s] = {}
        for q, doc in pairs[s].items():
            t = time.time()
            vals = [float(x) for x in scorer(doc["record"]["question"], doc["texts"])]
            _say(f"TIME {q} pairs {len(vals)} s {time.time() - t:.3f}")
            _cache_question(cache, q, doc["texts"], vals)
            out[s][q] = vals
            scored += len(vals)
    if scored != plan["total"]:
        raise Blocked(f"plan scored {scored} != {plan['total']}")
    network_end(score.CALLS)
    _say(f"SCORED pairs {scored} = plan; s {time.time() - t1:.1f}")
    _say("NETWORK calls=0")
    for s in sets:
        _say(f"WROTE run-{a.n}/scores-{s}.json sha256 {_publish_scores(os.path.join(sub, f'scores-{s}.json'), out[s])}")
        _say(f"CACHE run-{a.n}/gte-{s}.jsonl sha256 {_sha_file(os.path.join(sub, f'gte-{s}.jsonl'))}")
    if sets == ["dev"] and a.n == 1:  # I7, information only: never written to any cache or scores file
        probe = scoring.GteScorer(scorer.tok, model, 1)
        doc = pairs["dev"][PROBE]
        got = probe(doc["record"]["question"], doc["texts"])
        _say(f"BATCH1 max-diff {max(abs(float(x) - y) for x, y in zip(got, out['dev'][PROBE])):.3g} ({PROBE})")
        network_end(score.CALLS)
    _say(f"PEAK rss_mb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}")
    return 0


# --- step: judge ---------------------------------------------------------------------------------------------------

def _lab_overlap(pairs, rows1, sets):
    """I1: E' pairs whose question id, query string and text sha256 equal a lab row, run-1 logit vs lab value."""
    lab_s = {(r["q"], r["id"]): r["s"] for r in _jsonl(LAB_CACHE)[1:]}
    lab = {}
    with open(LAB_PAIRS, encoding="utf-8") as fh:
        for line in fh:
            p = json.loads(line)
            lab[(p["q"], p["query"], p["h"])] = lab_s[(p["q"], p["id"])]
    k, worst = 0, 0.0
    for s in sets:
        for q, doc in pairs[s].items():
            for i, text in enumerate(doc["texts"]):
                hit = lab.get((q, doc["record"]["question"], _sha_text(text)))
                if hit is not None:
                    k, worst = k + 1, max(worst, abs(rows1[q]["scores"][i] - hit))
    _say(f"LAB-OVERLAP pairs {k} max-diff {worst:.3g}")
    if worst > OVERLAP_TOL:
        raise Blocked(f"lab-overlap max-diff {worst:.3g} > {OVERLAP_TOL}")
    return {"pairs": k, "max_diff": worst}


def _change(n_hit, g_hit):
    return "fix" if g_hit and not n_hit else "loss" if n_hit and not g_hit else "same"


def _judge(a):
    sets = _sets(a.sets)
    for s in sets:
        read_once(a.run, s)
    dest = os.path.join(a.run, "dev-verdict.json" if sets == ["dev"] else "confirm.json")
    if os.path.lexists(dest):
        raise Blocked(f"out-exists {dest}")
    _say(f"GTE_E sha256 {_me()}")
    _pins()
    replay = _replay_doc(a.run)
    pairs = _load_pairs(a.run, sets)
    rows, shas = {1: {}, 2: {}}, {}
    for n in (1, 2):
        sub = os.path.join(a.run, f"run-{n}")
        for s in sets:
            scores = _read_scores(sub, s, "gte", pairs[s])
            for name in (f"scores-{s}.json", f"gte-{s}.jsonl"):
                shas[f"run-{n}/{name}"] = _sha_file(os.path.join(sub, name))
            for q, doc in pairs[s].items():
                ranked, hit5, rank = rank_question(doc["record"], doc["fused"], doc["texts"], scores[q])
                rows[n][q] = {"set": s, "hit5": hit5, "first_hit_rank": rank, "scores": scores[q],
                              "ranked": [e["id"] for e in ranked]}
    flips = {s: flip_ids({q: rows[1][q] for q in pairs[s]}, {q: rows[2][q] for q in pairs[s]}) for s in sets}
    for s in sets:
        _say(f"FLIPS {s} {len(flips[s])} {flips[s]}")
    for name, sha in shas.items():
        _say(f"READ {name} sha256 {sha}")
    overlap = _lab_overlap(pairs, rows[1], sets)
    if any(flips.values()):
        raise Blocked(f"(nondeterminism) run-2 flips {flips}: no verdict")
    table = {}
    for s in sets:
        for q, doc in pairs[s].items():
            nr, g = replay["rows"][q], rows[1][q]
            table[q] = {"set": s, "language": doc["record"]["language"], "n_hit5": nr["hit5"],
                        "n_first_hit_rank": nr["first_hit_rank"], "gte_hit5": g["hit5"],
                        "gte_first_hit_rank": g["first_hit_rank"], "change": _change(nr["hit5"], g["hit5"])}
    totals = {s: {"n": [sum(table[q]["n_hit5"] for q in pairs[s]), len(pairs[s])],
                  "gte": [sum(table[q]["gte_hit5"] for q in pairs[s]), len(pairs[s])]} for s in sets}
    for s in sets:
        _say(f"TOTAL {s} gte {totals[s]['gte'][0]}/{totals[s]['gte'][1]} N {totals[s]['n'][0]}/{totals[s]['n'][1]}")
    risk = {q: ("held" if table[q]["gte_hit5"] else "lost") for s in sets for q in AT_RISK.get(s, ()) if q in table}
    for q, word in risk.items():
        _say(f"AT-RISK {q} N hit -> gte {'hit' if word == 'held' else 'miss'}: {word}")
    if sets == ["dev"]:
        v = verdict({q: {k: table[q][k] for k in ("language", "n_hit5", "gte_hit5")} for q in table}, flips["dev"])
        doc = {"gte_e_sha256": _me(), "scores_sha256": {k: shas[k] for k in ("run-1/scores-dev.json",
                                                                              "run-2/scores-dev.json")},
               "read_sha256": shas, "verdict": v, "rows": table, "totals": totals, "flips": flips, "at_risk": risk,
               "lab_overlap": overlap, "expectation": EXPECTATION}
        p1 = v["part1"]
        _say(f"DEV gte {totals['dev']['gte'][0]}/100 N {totals['dev']['n'][0]}/100 fixes {p1['fix_ids']} "
             f"losses {p1['loss_ids']} counted {p1['fixes']}-{p1['losses']} p {p1['p']}")
        for line in v["text"].splitlines():
            _say(line)
        _say(f"EXPECTATION {EXPECTATION}")
    else:
        dv = _json(os.path.join(a.run, "dev-verdict.json"))
        p3 = part3({s: totals[s]["gte"] for s in UNSEEN})
        base9 = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
        info = {s: [sum(base9["sets"][s]["main"][q] is True for q in pairs[s]), len(pairs[s])]
                for s in ("heldout", "github")}
        fixes = sorted(q for q in table if table[q]["change"] == "fix")
        losses = sorted(q for q in table if table[q]["change"] == "loss")
        pooled = {"questions": len(table), "fixes": len(fixes), "losses": len(losses),
                  "p": _sign_test(len(fixes), len(losses)), "fix_ids": fixes, "loss_ids": losses}
        dvv = dv["verdict"]
        parts = {"1": dvv["part1"]["holds"], "2": dvv["part2"]["holds"], "3": p3["holds"],
                 "4": dvv["part4"]["holds"] and not any(flips.values()), "5": dvv["part5"]["holds"]}
        outcome = ("outcome: pre-registered rule parts " + ", ".join(f"{k} {'holds' if h else 'fails'}"
                                                                     for k, h in parts.items())
                   + f"; all five hold: {'yes' if all(parts.values()) else 'no'}; label: {dvv['label'] or 'none'}; "
                   "decision: owner")
        doc = {"gte_e_sha256": _me(), "dev_verdict_sha256": _sha_file(os.path.join(a.run, "dev-verdict.json")),
               "read_sha256": shas, "part3": p3, "flips": flips, "rows": table, "totals": totals, "at_risk": risk,
               "lab_overlap": overlap, "info_baselines_r9_main": info, "unseen": pooled, "parts": parts,
               "outcome": outcome}
        _say(p3["text"])
        for s in ("heldout", "github"):
            _say(f"INFO {s} gte {totals[s]['gte'][0]}/{totals[s]['gte'][1]} vs baselines-r9 main "
                 f"{info[s][0]}/{info[s][1]} (information only)")
        _say(f"UNSEEN {pooled['questions']} fixes {pooled['fixes']} losses {pooled['losses']} p {pooled['p']}")
        _say(outcome)
    _say(f"WROTE {os.path.basename(dest)} sha256 {_publish(dest, doc)}")
    return 0


# --- step: report --------------------------------------------------------------------------------------------------

def _report(a):
    names = ("parity/replay.json", "dev-verdict.json", "confirm.json")
    docs = {}
    for name in names:
        path = os.path.join(a.run, name)
        if os.path.isfile(path):
            docs[name] = _json(path)
            _say(f"FILE {name} sha256 {_sha_file(path)}")
    rows = dict(docs.get("dev-verdict.json", {}).get("rows", {}))
    rows.update(docs.get("confirm.json", {}).get("rows", {}))
    _say("id | set | language | N hit5 | N first_hit_rank | gte hit5 | gte first_hit_rank | change")
    _say("---|---|---|---|---|---|---|---")

    def rk(v):
        return "miss" if v is None else str(v)
    for q, r in sorted(rows.items(), key=lambda kv: (kv[1]["set"], kv[0])):
        _say(f"{q} | {r['set']} | {r['language']} | {'yes' if r['n_hit5'] else 'no'} | {rk(r['n_first_hit_rank'])} | "
             f"{'yes' if r['gte_hit5'] else 'no'} | {rk(r['gte_first_hit_rank'])} | {r['change']}")
    _say("")
    for s in sorted({r["set"] for r in rows.values()}):
        mine = [r for r in rows.values() if r["set"] == s]
        by = {}
        for r in mine:
            got = by.setdefault(r["language"], [0, 0, 0])
            got[0], got[1], got[2] = got[0] + r["n_hit5"], got[1] + r["gte_hit5"], got[2] + 1
        _say(f"TOTAL {s}: N {sum(r['n_hit5'] for r in mine)}/{len(mine)} gte {sum(r['gte_hit5'] for r in mine)}/"
             f"{len(mine)}; by language (N/gte/n): " + ", ".join(f"{k} {n}/{g}/{t}" for k, (n, g, t) in sorted(by.items())))
    rp = docs.get("parity/replay.json")
    if rp:
        _say(f"replay: parity_ok {rp['parity_ok']} ranked {rp['ranked']} hit5 {rp['hit5']} totals {rp['totals']}")
    dv = docs.get("dev-verdict.json")
    if dv:
        _say(f"dev: fixes {dv['verdict']['part1']['fix_ids']} losses {dv['verdict']['part1']['loss_ids']} "
             f"flips {dv['flips']} at-risk {dv['at_risk']} lab-overlap {dv['lab_overlap']}")
        for line in dv["verdict"]["text"].splitlines():
            _say(line)
    cf = docs.get("confirm.json")
    if cf:
        _say(cf["part3"]["text"])
        _say(f"unseen: flips {cf['flips']} at-risk {cf['at_risk']} info {cf['info_baselines_r9_main']} "
             f"UNSEEN {cf['unseen']['questions']} fixes {cf['unseen']['fixes']} losses {cf['unseen']['losses']} "
             f"p {cf['unseen']['p']}")
        _say(cf["outcome"])
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="step", required=True)
    p = sub.add_parser("pairs")
    for flag in ("--source", "--manifest", "--manifest-r9", "--base", "--out"):
        p.add_argument(flag, required=True)
    r = sub.add_parser("replay")
    for flag in ("--source", "--base", "--run"):
        r.add_argument(flag, required=True)
    s = sub.add_parser("score")
    s.add_argument("--run", required=True)
    s.add_argument("--sets", required=True)
    s.add_argument("--n", required=True, type=int, choices=(1, 2))
    j = sub.add_parser("judge")
    j.add_argument("--run", required=True)
    j.add_argument("--sets", required=True)
    rp = sub.add_parser("report")
    rp.add_argument("--run", required=True)
    a = ap.parse_args(argv)
    if a.step == "pairs" and any(_inside(a.out, root) for root in (a.source, a.base, SOURCE_RUN, R10_BASE)):
        print(f"BLOCKED out-inside-source {a.out}", flush=True)
        return 2
    step = {"pairs": _pairs, "replay": _replay, "score": _score, "judge": _judge, "report": _report}[a.step]
    try:
        return step(a)
    except Exception as err:  # a gate's refusal (this file's or score_r10's Blocked); anything else is a crash
        if type(err).__name__ != "Blocked":
            raise
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
