"""R8 Stack D′ on the saved fixed-index run: one fixed variant, no setting chosen from scores.
1. Query prefix: each question's vector is the pinned bge embedder's on PREFIX + question; piece vectors stay
   `freeze/vectors.npy`; keyword list, fusion and the cut to 50 are fixplan/run.py's (`engine.search`).
2. Sibling pool: the 50 reranked on plain text; the units (repo, units-n index) of the top 10 PIECES of that order
   add every other piece of theirs, in index order, after the 50 (no cap).
3. Identifier split: every pool piece's reranker input is its text with each identifier `code_tokens` splits into 2+
   parts replaced by the parts joined by spaces, case kept; the question is never split. Stable sort, then collapse
   and strict span-hit@5 (rescore.hit).
CLI: --source RUN --manifest MANIFEST-r9.json --out DIR --sets dev|heldout,github [--rows] [--run1 RUN1-DIR]
  --run1 marks run 2: fresh reranker cache (the source cache is never read) and flips counted against run 1.
Run under fixplan/run.sh. Writes only inside --out: `rerank-cache.jsonl` (append) and `result-<sets>.json`
(write-once). Refuses an --out inside the source run (rc 2) and a source with no freeze/ (rc 1) before any load."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.realpath(os.path.join(HERE, "..", ".."))
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
SHARED = os.path.join(LAB, "shared")
if SHARED not in sys.path:
    sys.path.append(SHARED)

PREFIX = "Represent this sentence for searching relevant passages: "  # bge-small-en-v1.5 card (embed_any.py:23)
TOP_UNITS = 10
SETS = ("dev", "heldout", "github")
BGE_ID = "Qdrant/bge-small-en-v1.5-onnx-Q"
WORD = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*|[0-9]+")  # shared/bm25.py:9-10
CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
SCORE_TOL, COS_MIN = 1e-4, 0.9999
NEED = ("repo", "question", "file", "start_line", "end_line")  # run.py:224


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`."""


def _load(name):
    spec = importlib.util.spec_from_file_location(f"r8_{name}", os.path.join(FIXPLAN, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _sha_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# --- the variant: pure parts (tested) ------------------------------------------------------------------------------

def embedders(questions, query_fn, saved_texts, saved_vectors):
    """(piece_embed, {question: vector}): pieces get their saved vector by exact text (KeyError for any other
    text, never embedded); each question is embedded once as PREFIX + question."""
    row = {t: i for i, t in enumerate(saved_texts)}

    def piece_embed(texts):
        return [[float(x) for x in saved_vectors[row[t]]] for t in texts]
    return piece_embed, {q: [float(x) for x in query_fn(PREFIX + q)] for q in questions}


def sibling_pool(top50, ranked, index_chunks, top=TOP_UNITS):
    """The 50 as given, then every index piece (in index order) of the units of the top `top` pieces of `ranked`
    that is not already in the pool. A unit is (repo, unit number)."""
    units = {(e["repo"], e["unit"]) for e in ranked[:top]}
    seen = {e["id"] for e in top50}
    extra = []
    for c in index_chunks:
        if (c["repo"], c["unit"]) in units and c["id"] not in seen:
            seen.add(c["id"])
            extra.append(c)
    return list(top50) + extra


def split_identifiers(text):
    def rep(m):
        w = m.group(0)
        parts = [p for piece in re.split(r"[_$]+", w) for p in CAMEL.split(piece) if p]
        return " ".join(parts) if len(parts) > 1 else w
    return WORD.sub(rep, text)


def reranker_inputs(question, pool):
    """(question unchanged, each pool piece's split text)."""
    return question, [split_identifiers(e["text"]) for e in pool]


def rank_pool(pool, scores):
    """Best score first; equal scores keep pool order (sorted is stable)."""
    return [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[i])]


def pipeline(questions, query_fn, search_fn, texts, index_chunks, rerank_fn, rows=False, top=TOP_UNITS):
    """The seam main calls: prefixed question vectors -> search_fn (fused 50) -> plain rerank -> sibling pool seeded
    from the top `top` pieces of that order -> split-text rerank of the pool. Returns {question id: {"prefix": plain
    order of the 50, "pool": pool, "final": ranked pool[, "siblings": pool ranked on plain text]}}."""
    _, qvec = embedders([x["question"] for x in questions], query_fn, [], [])
    fused = search_fn(qvec)
    out = {}
    for x in questions:
        unit = {c["id"]: c["unit"] for c in index_chunks[x["repo"]]}
        head = [dict(e, unit=unit[e["id"]]) for e in fused[x["id"]]]
        plain = rank_pool(head, rerank_fn(x["question"], [texts[e["id"]] for e in head]))
        pool = sibling_pool(head, plain, index_chunks[x["repo"]], top)
        question, inputs = reranker_inputs(x["question"], [dict(e, text=texts[e["id"]]) for e in pool])
        out[x["id"]] = {"prefix": plain, "pool": pool, "final": rank_pool(pool, rerank_fn(question, inputs))}
        if rows:
            out[x["id"]]["siblings"] = rank_pool(pool, rerank_fn(x["question"], [texts[e["id"]] for e in pool]))
    return out


def _questions(manifest, repos=None):
    """{set: frozen r9 records}; records missing a field run.py:224 needs, or outside `repos`, are never scored."""
    folder = os.path.dirname(os.path.abspath(manifest))
    out = {}
    for s in SETS:
        recs = _json(os.path.join(folder, f"queries-r9-{s}.json"))["queries"]
        out[s] = [q for q in recs if all(k in q for k in NEED) and (repos is None or q["repo"] in repos)]
    return out


def _common(base, s, qs):
    return [q for q in qs if isinstance(base["sets"][s]["main"].get(q["id"]), bool)]


def saved_hits(source, manifest, baselines):
    """The source run's saved `freeze/ranked.json` re-scored with no change: collapsed strict span-hit@5 summed over
    each set's questions that baselines-r9 scores (its `main` holds a bool; new `-r9` ids are "n/a")."""
    RS, base = _load("rescore"), _json(baselines)
    ranked = _json(os.path.join(source, "freeze", "ranked.json"))
    return {s: sum(RS.hit(ranked[q["id"]], q, True) for q in _common(base, s, qs))
            for s, qs in _questions(manifest).items()}


def inside(path, root):
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or p.startswith(r + os.sep)


# --- the run -------------------------------------------------------------------------------------------------------

class Reranker:
    """rerank_fn: (question, texts) -> scores from the pinned 6d reranker, cached by (model, question, sha256 of the
    input text) in this run's own `rerank-cache.jsonl`; `seed` (the source cache, run 1 only) is read, never written.
    Only missing texts go to the model, one call per (question, missing texts)."""

    def __init__(self, E, W, RR, R, cfg, path, seed=None):
        self.E, self.W, self.RR, self.R, self.cfg, self.path = E, W, RR, R, cfg, path
        self.seed, self.scores, self.scorer = seed or {}, {}, None
        self.facts = {"model_pairs": 0, "seed_pairs": 0, "cache_pairs": 0}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
            if json.loads(lines[0]).get("settings") != cfg:
                raise Blocked(f"cache-settings {path}")
            for ln in lines[1:]:
                row = json.loads(ln)
                self.scores[(row["q"], row["h"])] = row["s"]
        else:
            with open(path, "x", encoding="utf-8") as fh:
                fh.write(json.dumps({"settings": cfg}, sort_keys=True) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

    def known(self, question, h):
        return (question, h) in self.scores or (question, h) in self.seed

    def missing(self, question, texts):
        return len({_sha_text(t) for t in texts if not self.known(question, _sha_text(t))})

    def __call__(self, question, texts):
        hs = [_sha_text(t) for t in texts]
        need, seen = [], set()
        for t, h in zip(texts, hs):
            if not self.known(question, h) and h not in seen:
                seen.add(h)
                need.append((t, h))
        if need:
            if self.scorer is None:
                self.scorer = self.W.scorer_cls(self.RR.CrossEncoderScorer)("6d", self.R.MODEL_DIR, self.cfg["threads"])
                if self.scorer.limit != self.cfg["max_length"]:
                    raise Blocked(f"jina limit {self.scorer.limit} != {self.cfg['max_length']}")
            got = [float(s) for s in self.scorer(question, [t for t, _ in need])]
            lines = "".join(json.dumps({"m": self.cfg["model"], "q": question, "h": h, "s": s}) + "\n"
                            for (_, h), s in zip(need, got))
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(lines)
                fh.flush()
                os.fsync(fh.fileno())
            for (_, h), s in zip(need, got):
                self.scores[(question, h)] = s
            self.facts["model_pairs"] += len(need)
            self.W.progress(rerank_new=self.facts["model_pairs"])
        out = []
        for h in hs:
            if (question, h) in self.scores:
                out.append(self.scores[(question, h)])
            else:
                out.append(self.seed[(question, h)])
                self.facts["seed_pairs"] += 1
        return out


def _source_cache(path, cfg, fused, texts_by_id, questions):
    """The saved jina cache read only (never through ScoreCache, which can truncate it). It keys whole lists
    (engine.py:196-203): per question, the list key of its saved fused texts gives row i -> (text sha, score).
    Returns ({question id: saved plain scores in fused order}, {(question, text sha): score})."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    if json.loads(lines[0]).get("settings") != cfg:
        raise Blocked("source jina-cache settings differ from this run's jina settings")
    rows = {}
    for ln in lines[1:]:
        r = json.loads(ln)
        rows[(r["q"], r["id"])] = (r["h"], r["s"])
    per_q, pairs = {}, {}
    for x in questions:
        pieces = [texts_by_id[e["id"]] for e in fused[x["id"]]]
        key = _sha_text(json.dumps([cfg["model"], cfg["revision"], "rerank", "", x["question"], pieces]))
        got = []
        for i, t in enumerate(pieces):
            h, s = rows[(key, i)]
            if h != _sha_text(t):
                raise Blocked(f"source cache text sha differs at {x['id']} row {i}")
            got.append(s)
            pairs.setdefault((x["question"], h), s)
        per_q[x["id"]] = got
    return per_q, pairs


def _cos(a, b):
    import numpy as np
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def _setup(a, sets):
    """Load, pin and port-check everything; returns the parts the scoring step needs."""
    import numpy as np
    ix, RS = _load("index"), _load("rescore")
    E = ix.C.E
    R, W, RR = E.R, E.W, E.RR
    meta = E.start() if os.environ.get("LANE_LOG") else {"pins_before": E.pins(), "settings": E.settings()}
    meta["lane_code"] = dict(meta.get("lane_code", {}), r8={f: _sha_file(os.path.join(HERE, f))
                                                             for f in ("stack_d.py", "test_stack_d.py")})
    src = os.path.abspath(a.source)
    frozen = _json(os.path.join(src, "freeze", "manifest.json"))["files"]
    for name, want in sorted(frozen.items()):
        if _sha_file(os.path.join(src, "freeze", name)) != want:
            raise Blocked(f"source freeze/{name} sha256 differs from freeze/manifest.json")
    saved = _json(os.path.join(src, "result.json"))
    for part in ("embed", "jina"):
        if saved["settings"][part] != meta["settings"][part]:
            raise Blocked(f"settings {part} differ from the source run's")
    if meta["settings"]["embed"]["model"]["id"] != BGE_ID:
        print(f"BRIEF-WRONG result.json settings.embed.model observed={meta['settings']['embed']['model']}")
        raise SystemExit(3)
    doc = _json(a.manifest)
    folder = os.path.dirname(os.path.abspath(a.manifest))
    for name, want in sorted(doc["files"].items()):
        if _sha_file(os.path.join(folder, name)) != want:
            raise Blocked(f"manifest {name} sha256 differs")
    repos, units_dir, pieces = sorted(doc["units"]), os.path.join(FIXPLAN, "index-n"), []
    count, offsets = ix._tools()
    for repo in repos:
        path = os.path.join(units_dir, f"units-n-{repo}.json")
        if _sha_file(path) != doc["units"][repo]:
            raise Blocked(f"units-n-{repo}.json sha256 differs from the manifest pin")
        root = os.path.join(R.DATA, repo)
        pieces += ix.finalize_n(repo, root, ix.load_units_n(units_dir, repo, root), count)
    bad = [i for i, p in enumerate(pieces) if not isinstance(p.get("unit"), int)]
    if bad:
        print(f"BRIEF-WRONG index.py:56 observed=piece {bad[0]} has no unit field ({len(bad)} pieces)")
        raise SystemExit(3)
    texts = _json(os.path.join(src, "freeze", "texts.json"))
    if list(dict.fromkeys(p["text"] for p in pieces)) != texts:
        raise Blocked("rebuilt piece texts differ from freeze/texts.json")
    print(f"PIECES {len(pieces)} texts {len(texts)} = freeze/texts.json; units from units-n ({len(repos)} repos)",
          flush=True)
    piece_embed, _ = embedders([], None, texts, np.load(os.path.join(src, "freeze", "vectors.npy")))
    qs = _questions(a.manifest, set(repos))
    every = [q for s in SETS for q in qs[s]]
    # port check 1: the fused 50 rebuilt from the saved question vectors
    saved_q = _json(os.path.join(src, "freeze", "query-vectors.json"))
    saved_fused = _json(os.path.join(src, "freeze", "fused.json"))
    found = E.search(pieces, every, piece_embed, saved_q.__getitem__, offsets)
    same = sum(found["fused"][q["id"]] == saved_fused[q["id"]] for q in every)
    print(f"PORT fused {same}/{len(every)}", flush=True)
    if same != len(every):
        raise Blocked(f"port fused {same}/{len(every)}")
    # port check 2: the plain-text rerank order from the cached scores
    cfg = meta["settings"]["jina"]
    per_q, seed = _source_cache(os.path.join(src, "jina-cache.jsonl"), cfg, saved_fused, found["texts"], every)
    saved_ranked, saved_scores = _json(os.path.join(src, "freeze", "ranked.json")), _json(
        os.path.join(src, "freeze", "scores.json"))
    same = sum([e["id"] for e in rank_pool(saved_fused[q["id"]], per_q[q["id"]])] ==
               [e["id"] for e in saved_ranked[q["id"]]] and per_q[q["id"]] == saved_scores[q["id"]] for q in every)
    print(f"PORT ranked {same}/{len(every)} (order and scores from the cached scores)", flush=True)
    if same != len(every):
        raise Blocked(f"port ranked {same}/{len(every)}")
    # port check 3: 3 questions re-embedded without the prefix; the query path adds no prefix of its own
    embed, query = R.app_embedder()
    picks = [qs[s][0] for s in SETS]
    cos = [_cos(query(q["question"]), saved_q[q["question"]]) for q in picks]
    raw = [_cos(query(q["question"]), embed([q["question"]])[0]) for q in picks]
    print(f"PORT query-vectors {[q['id'] for q in picks]} cos={[round(c, 6) for c in cos]}"
          f" query-vs-passage cos={[round(c, 6) for c in raw]}", flush=True)
    if min(cos) < COS_MIN or min(raw) < COS_MIN:
        raise Blocked(f"port query vectors cos {cos} / query path vs passage path {raw}")
    hits0 = saved_hits(src, a.manifest, os.path.join(FIXPLAN, "baselines-r9.json"))
    print(f"RESCORE saved order dev={hits0['dev']} heldout={hits0['heldout']} github={hits0['github']}", flush=True)
    if hits0 != {"dev": 80, "heldout": 20, "github": 23}:
        raise Blocked(f"saved order re-score {hits0} != dev 80, heldout 20, github 23")
    index_chunks = {r: [dict(R.compact(c, len(offsets(c["text"]))), unit=c["unit"]) for c in idx.chunks]
                    for r, idx in found["indexes"].items()}
    return dict(E=E, R=R, W=W, RR=RR, RS=RS, meta=meta, cfg=cfg, seed=seed, saved=saved, saved_ranked=saved_ranked,
                pieces=pieces, piece_embed=piece_embed, offsets=offsets, query=query, qs=qs,
                texts=found["texts"], index_chunks=index_chunks,
                selected=[q for s in sets for q in qs[s]])


def _r7_order(pool, n50, plain, top=TOP_UNITS):
    """Round 7's sibling order (ideas.py:662-680): unit by unit in rank order; for the Q1 count only."""
    keys = list(dict.fromkeys((e["repo"], e["unit"]) for e in plain[:top]))
    sibs = pool[n50:]
    return pool[:n50] + [c for k in keys for c in sibs if (c["repo"], c["unit"]) == k]


def _run(a, sets):
    ctx = _setup(a, sets)
    E, R, W, RS, sel, texts = ctx["E"], ctx["R"], ctx["W"], ctx["RS"], ctx["selected"], ctx["texts"]
    rr = Reranker(E, W, ctx["RR"], R, ctx["cfg"], os.path.join(a.out, "rerank-cache.jsonl"),
                  None if a.run1 else ctx["seed"])
    # prefixed question vectors and the fused 50, once; the pipeline below reuses them (no second embed or search)
    memo = {}

    def query_fn(text):
        if text not in memo:
            memo[text] = ctx["query"](text)
        return memo[text]
    _, qvec = embedders([x["question"] for x in sel], query_fn, [], [])
    fused = E.search(ctx["pieces"], sel, ctx["piece_embed"], qvec.__getitem__, ctx["offsets"])["fused"]
    units = {r: {c["id"]: c["unit"] for c in cs} for r, cs in ctx["index_chunks"].items()}
    by_unit = {}
    for r, cs in ctx["index_chunks"].items():
        for c in cs:
            by_unit.setdefault((r, c["unit"]), []).append(c)
    plain_new = sum(rr.missing(x["question"], [texts[e["id"]] for e in fused[x["id"]]]) for x in sel)
    bound = 0
    for x in sel:
        ids = {e["id"] for e in fused[x["id"]]}
        cand = {c["id"] for u in {(x["repo"], units[x["repo"]][i]) for i in ids} for c in by_unit[u]} - ids
        bound += (50 + len(cand)) + (len(cand) if a.rows else 0)
    print(f"PLAN new reranker pairs before any scoring: plain-50 exact={plain_new};"
          f" split pool{' + plain siblings' if a.rows else ''} <= {bound} (bound)", flush=True)
    for x in sel:  # stage 1: the plain 50, so stage 2 can be counted exactly before it is scored
        rr(x["question"], [texts[e["id"]] for e in fused[x["id"]]])
    stage2 = 0
    for x in sel:
        head = [dict(e, unit=units[x["repo"]][e["id"]]) for e in fused[x["id"]]]
        plain = rank_pool(head, rr(x["question"], [texts[e["id"]] for e in head]))
        pool = sibling_pool(head, plain, ctx["index_chunks"][x["repo"]])
        stage2 += rr.missing(x["question"], reranker_inputs(x["question"], [dict(e, text=texts[e["id"]])
                                                                            for e in pool])[1])
        if a.rows:
            stage2 += rr.missing(x["question"], [texts[e["id"]] for e in pool])
    print(f"PLAN stage 2 exact={stage2} (stage 1 scored {rr.facts['model_pairs']} new)", flush=True)

    def search_fn(got):
        if got != qvec:
            raise Blocked("pipeline question vectors differ from the planned ones")
        return fused
    out = pipeline(sel, query_fn, search_fn, texts, ctx["index_chunks"], rr, rows=a.rows)
    per_q, r7_diff = {}, []
    for x in sel:
        o = out[x["id"]]
        q_split, inputs = reranker_inputs(x["question"], [dict(e, text=texts[e["id"]]) for e in o["pool"]])
        scores = rr(q_split, inputs)
        alt = _r7_order(o["pool"], len(fused[x["id"]]), o["prefix"])
        alt_final = rank_pool(alt, rr(q_split, reranker_inputs(x["question"], [dict(e, text=texts[e["id"]])
                                                                                 for e in alt])[1]))
        if [e["id"] for e in alt_final[:50]] != [e["id"] for e in o["final"][:50]]:
            r7_diff.append(x["id"])
        per_q[x["id"]] = {"pool": [e["id"] for e in o["pool"]], "pool_scores": scores, "siblings": len(o["pool"]) -
                          len(fused[x["id"]]), "final": o["final"],
                          "hit": {"saved": RS.hit(ctx["saved_ranked"][x["id"]], x, True),
                                  "prefix": RS.hit(o["prefix"], x, True),
                                  "siblings": RS.hit(o["siblings"], x, True) if a.rows else None,
                                  "final": RS.hit(o["final"], x, True)}}
    base = _json(os.path.join(FIXPLAN, "baselines-r9.json"))
    summary = {}
    for s in sets:
        common = _common(base, s, ctx["qs"][s])
        fixed = {q["id"]: ctx["saved"]["hits"][q["id"]][0] for q in common}
        fin = {q["id"]: per_q[q["id"]]["hit"]["final"] for q in common}
        fixes = sorted(i for i in fin if fin[i] and not fixed[i])
        losses = sorted(i for i in fin if fixed[i] and not fin[i])
        lang = {}
        for q in common:
            if q["id"] in fixes:
                lang[q.get("language")] = lang.get(q.get("language"), 0) + 1
        rows = {k: sum(per_q[q["id"]]["hit"][k] or 0 for q in common) for k in ("saved", "prefix", "siblings", "final")}
        summary[s] = {"n": len(common), "hits": rows["final"], "fixed_index": sum(fixed.values()), "fixes": fixes,
                      "losses": losses, "p": R.sign_test(len(fixes), len(losses)), "fix_languages": lang,
                      "baselines_r9": sum(base["sets"][s]["main"][q["id"]] for q in common), "rows": rows,
                      "new_r9": [sum(per_q[q["id"]]["hit"]["final"] for q in ctx["qs"][s] if q["id"].endswith("-r9")),
                                 sum(q["id"].endswith("-r9") for q in ctx["qs"][s])]}
        if a.rows:
            print(f"ROWS {s} of {len(common)} common: saved={rows['saved']} -> +prefix={rows['prefix']} -> "
                  f"+siblings={rows['siblings']} -> +split={rows['final']} (final; only this row is the result)")
        print(f"RESULT {s} hits={rows['final']}/{len(common)} fixed-index={summary[s]['fixed_index']} "
              f"fixes={len(fixes)} {fixes} losses={len(losses)} {losses} sign-test p={summary[s]['p']:.4g} "
              f"fix-languages={json.dumps(lang, sort_keys=True)} baselines-r9={summary[s]['baselines_r9']} "
              f"new-r9={summary[s]['new_r9'][0]}/{summary[s]['new_r9'][1]}", flush=True)
    sib = [per_q[x["id"]]["siblings"] for x in sel]
    print(f"POOL siblings per question min={min(sib)} max={max(sib)} total={sum(sib)}; r7 sibling order changes the "
          f"final top 50 of {len(r7_diff)}/{len(sel)} {r7_diff[:10]}", flush=True)
    flips = None
    if a.run1:
        one = _json(os.path.join(a.run1, f"result-{'+'.join(sets)}.json"))["questions"]
        flips = sorted(i for i, v in per_q.items() if v["hit"]["final"] != one[i]["hit"]["final"]
                       or v["pool"] != one[i]["pool"]
                       or max(abs(x - y) for x, y in zip(v["pool_scores"], one[i]["pool_scores"])) > SCORE_TOL)
        diff = max(max(abs(x - y) for x, y in zip(v["pool_scores"], one[i]["pool_scores"])) for i, v in per_q.items())
        print(f"RUN 2 flips {len(flips)} {flips[:10]} max-score-diff={diff:.3g} vs {a.run1}", flush=True)
    print(f"RERANK {json.dumps(dict(rr.facts, **(rr.scorer.counts() if rr.scorer else {})))}", flush=True)
    doc = dict(E.finish(ctx["meta"]), sets=list(sets), run2_of=a.run1, summary=summary, flips=flips,
               r7_order_changes=r7_diff, rerank=rr.facts, questions=per_q)
    print(f"WROTE sha256 {E.publish(os.path.join(a.out, f'result-{chr(43).join(sets)}.json'), doc)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for flag in ("--source", "--manifest", "--out", "--sets"):
        ap.add_argument(flag, required=True)
    ap.add_argument("--rows", action="store_true")
    ap.add_argument("--run1", help="run 1's folder: this is run 2 (fresh reranker cache, flips counted)")
    a = ap.parse_args(argv)
    if inside(a.out, a.source):
        print(f"BLOCKED out-inside-source {a.out}")
        return 2
    if not os.path.isdir(os.path.join(a.source, "freeze")):
        print(f"BLOCKED source-no-freeze {a.source}")
        return 1
    sets = tuple(a.sets.split(","))
    if not sets or any(s not in SETS for s in sets) or len(set(sets)) != len(sets):
        print(f"BLOCKED sets {a.sets}")
        return 1
    if a.run1 and not os.path.isfile(os.path.join(a.run1, f"result-{'+'.join(sets)}.json")):
        print(f"BLOCKED run1-missing result-{'+'.join(sets)}.json in {a.run1}")
        return 1
    if os.path.lexists(os.path.join(a.out, f"result-{'+'.join(sets)}.json")):
        print(f"BLOCKED out-exists result-{'+'.join(sets)}.json in {a.out}")
        return 1
    os.makedirs(a.out, exist_ok=True)
    try:
        return _run(a, sets)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
