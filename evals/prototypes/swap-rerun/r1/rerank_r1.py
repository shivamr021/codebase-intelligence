"""R1 (LANE-R1.md): on V1 run 1's saved candidate lists, three arms replace V1's jina step, one change each.
  r1a (free)  ranked = Voyage's own vec-leg top 50, in Voyage's order; no BM25, no fusion, no reranker
  r1b (paid)  Voyage rerank-3 reorders the r1a list
  r1c (paid)  Voyage rerank-3 reorders V1's fused 50 (keyword merge kept); jina dropped
Every list is scored through H's collapse and strict span-hit rule (`score_r10.score_row`, the call V1's `_rows_core`
makes on `ranked`). Document text per id = the text jina saw in V1; query = the question text jina saw.
Steps, each its own process under swap-rerun/fixplan/run.sh (script `../r1/rerank_r1.py`):
  parity  --run R                       free: V1's and H's saved ranked lists re-scored -> parity/parity-r1.json
  precheck --run R                      free: input pins, text map, rerank request estimates -> precheck/
  smoke   --run R                       paid (< 50,000 tokens): 1 hand query over 3 hand docs, twice -> smoke/
  score   --run R --arm r1a --sets S    free: r1a run 1 -> r1a/run-1/<set>/result.json
  replay  --run R --arm A --sets S      free: run 1 re-scored (r1a) or re-ranked from saved replies -> replay-1/
  rerank  --run R --arm r1b|r1c --n 1|2 --sets S   paid -> <arm>/run-<n>/<set>/{result.json,replies.jsonl}
  repeat-check --run R --arm r1b|r1c --sets S      free: LANE-V1-FAST.md change 3(c) -> run-2/<set>/repeat-pass.json
  judge   --run R --arm A --sets dev | heldout,github,r10   -> <arm>/dev-verdict.json | <arm>/confirm.json
  report  --run R                       tables -> report-r1.md
Reuses voyage_v1.py read only (ledger, key header, guards, top5/repeat rule, replay compare, verdict, part 3).
The API key is read only inside `voyage_v1._auth_header`, at request time, and is never printed or logged."""
import argparse
import collections
import hashlib
import json
import math
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
V1_DIR = os.path.join(LAB, "swap-rerun", "v1")
R8 = os.path.join(LAB, "swap-rerun", "r8")
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
if V1_DIR not in sys.path:
    sys.path.append(V1_DIR)
import voyage_v1 as V  # noqa: E402

Blocked = V.Blocked
RUNS = V.RUNS
V1_RUN = os.path.join(RUNS, "20261126-165810-p4-v1-fast")
H_RUN = V.H_RUN
PROTECTED = (V.SOURCE_RUN, V.R10_BASE, V.H_RUN, V1_RUN, os.path.join(RUNS, "20261126-142009-p4-v1-voyage"),
             os.path.join(RUNS, "20261126-145121-p4-v1-voyage"))
QDIR = os.path.join(LAB, "swap-rerun", "questions")
MANIFEST, MANIFEST_R9 = os.path.join(QDIR, "MANIFEST-r10.json"), os.path.join(QDIR, "MANIFEST-r9.json")
BRIEF = os.path.join(V.PROTO, "split-p4", "LANE-R1.md")
CACHE = os.path.join(LAB, "shared", "data", "voyage-cache", "rerank-3.jsonl")
ENDPOINT = "https://ai.mongodb.com/v1/rerank"
HOST, PORT = "ai.mongodb.com", 443
MODEL, TOP_K, TRUNCATION, TIMEOUT, RETRIES = "rerank-3", 50, True, 120, 6
DOC_CAP, REQUEST_CAP, PASS_BUDGET, SMOKE_CAP = 32000, 550000, 5000000, 50000
WORKERS = 4  # LANE-R1.md rule 5: the throttle below, not the worker count, holds half of 2,000,000 TPM
THROTTLE_TOKENS, THROTTLE_WINDOW = 1000000, 60.0
ARMS, PAID_ARMS = ("r1a", "r1b", "r1c"), ("r1b", "r1c")
PAID_STEPS = ("smoke", "rerank")
SETS, UNSEEN, WANT = V.SETS, V.UNSEEN, V.WANT
H_TOTALS = V.H_TOTALS
V1_TOTALS = {"dev": [84, 100], "heldout": [23, 32], "github": [23, 33], "r10": [30, 40]}  # REPORT-V1-FAST.md:20-23
R1_PIN = {"model": MODEL, "endpoint": ENDPOINT, "top_k": TOP_K, "truncation": TRUNCATION, "timeout": TIMEOUT,
          "retries": RETRIES, "doc_cap": DOC_CAP, "request_cap": REQUEST_CAP, "pass_budget": PASS_BUDGET,
          "lane_cap": V.LANE_CAP, "smoke_cap": SMOKE_CAP, "workers": WORKERS, "throttle": [THROTTLE_TOKENS,
                                                                                          THROTTLE_WINDOW]}
CAVEAT = ("The arms were chosen after reading V1's dev and unseen results (ANALYSIS-V1-LOSSES.md), so the unseen sets "
          "are no longer fully unseen for this choice.")
PICK = ("arms 3 (r1a, r1b, r1c), each judged alone by the H rule; an arm is kept only if it passes all parts; no arm "
        "is picked by comparing dev numbers; the keep decision is the owner's")


# --- small helpers ---------------------------------------------------------------------------------------------------

def _sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _sha_file(path):
    return V._sha_file(path)


def _me():
    return _sha_file(os.path.abspath(__file__))


def _json(path):
    return V._json(path)


def _say(line):
    print(line, flush=True)


def _publish(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        return V._publish(path, doc)
    except FileExistsError:
        raise Blocked(f"out-exists {path}") from None


def _publish_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        return V._publish_text(path, text)
    except FileExistsError:
        raise Blocked(f"out-exists {path}") from None


# --- arms, scoring path ----------------------------------------------------------------------------------------------

def arm_candidates(arm, vec_row, v1_row):
    """The 50 candidate ids an arm ranks: r1a and r1b Voyage's vec-leg top 50, r1c V1's fused 50."""
    if arm in ("r1a", "r1b"):
        return list(vec_row["vector"])
    if arm == "r1c":
        return list(v1_row["fused"])
    raise Blocked(f"arm {arm} unknown: want one of {list(ARMS)}")


class _ById(dict):
    """id -> piece with `read_end_line`, derived on first use exactly as E.search does (engine.py:178-182)."""

    def __init__(self, pieces, offsets):
        super().__init__()
        self._src = {p["id"]: p for p in pieces}
        self._offsets, self._memo = offsets, {}

    def __missing__(self, pid):
        p = self._src[pid]
        key = (p["file"], p["name"], p["text"])
        if key not in self._memo:
            self._memo[key] = V._retrieval().read_end_line(p, self._offsets) - p["start_line"]
        c = {k: v for k, v in p.items() if k != "text"}
        c["read_end_line"] = p["start_line"] + self._memo[key]
        self[pid] = c
        return c


def _offsets():
    return V._score_r10()._load("index")._tools()[1]


def pieces_by_id(pieces):
    return _ById(pieces, _offsets())


def score_list(record, ids, by_id):
    """(hit5, first_hit_rank) of an id list through score_r10.score_row (collapse_top, strict span-hit@5)."""
    S = V._score_r10()
    try:
        return S.score_row([by_id[i] for i in ids], record)
    except S.Blocked as err:
        raise Blocked(str(err)) from None


def _row(record, fused, ranked, scores, by_id):
    hit5, rank = score_list(record, ranked, by_id)
    return {"repo": record["repo"], "language": record["language"], "hit5": hit5, "first_hit_rank": rank,
            "fused": list(fused), "ranked": list(ranked), "scores": list(scores)}


def r1a_row(record, vec_ids, by_id):
    """R1a: Voyage's order kept; `scores` = the rank position 50 - i (stated in meta)."""
    ids = list(vec_ids)
    return _row(record, ids, ids, [50 - i for i in range(len(ids))], by_id)


def rank_positions(scores):
    """Positions sorted by score descending, ties by input position."""
    return sorted(range(len(scores)), key=lambda k: (-scores[k], k))


def rerank_row(record, cand_ids, scores, order, by_id):
    """R1b/R1c: `fused` = the candidates as sent, `scores` aligned to `fused` (relevance_score by input position),
    `ranked` = the candidates in rerank order."""
    return _row(record, cand_ids, [cand_ids[k] for k in order], [float(x) for x in scores], by_id)


# --- request, reply ------------------------------------------------------------------------------------------------

def rerank_body(query, docs, top_k=TOP_K):
    return {"query": query, "documents": list(docs), "model": MODEL, "top_k": top_k, "truncation": TRUNCATION}


def arm_request(arm, record, vec_row, v1_row, tmap):
    if arm not in PAID_ARMS:
        raise Blocked(f"arm {arm}: no rerank request (r1a is free)")
    ids = arm_candidates(arm, vec_row, v1_row)
    missing = [i for i in ids if i not in tmap]
    if missing:
        raise Blocked(f"text-map {missing[0]} has no text ({len(missing)} ids)")
    return rerank_body(record["question"], [tmap[i] for i in ids])


def check_reply(text, n):
    """(ranked positions, scores by input position, total_tokens). Rule 1 check: n results, each index 0..n-1 once,
    finite scores, model rerank-3; else `rerank response`. A body that is not JSON raises ValueError (retried).
    The list is read from `data` (docs.voyageai.com reranker reply, read 2026-11-26); `results` (LANE-R1.md wording)
    is accepted only when `data` is absent."""
    doc = json.loads(text)
    if not isinstance(doc, dict):
        raise Blocked("rerank response not an object")
    if "data" in doc and "results" in doc:
        raise Blocked("rerank response holds both data and results")
    rows = doc.get("data", doc.get("results"))
    if not isinstance(rows, list) or len(rows) != n or doc.get("model") != MODEL:
        raise Blocked(f"rerank response results {len(rows) if isinstance(rows, list) else None} for {n} documents, "
                      f"model {doc.get('model')}")
    scores = [None] * n
    for row in rows:
        i = row.get("index") if isinstance(row, dict) else None
        s = row.get("relevance_score") if isinstance(row, dict) else None
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < n or scores[i] is not None:
            raise Blocked(f"rerank response index {i}")
        if not isinstance(s, (int, float)) or isinstance(s, bool) or not math.isfinite(s):
            raise Blocked(f"rerank response score {s} at index {i}")
        scores[i] = float(s)
    tokens = (doc.get("usage") or {}).get("total_tokens")
    if not isinstance(tokens, int) or isinstance(tokens, bool) or tokens < 0:
        raise Blocked(f"rerank response usage {tokens}")
    return rank_positions(scores), scores, tokens


def request_estimate(query, docs, count):
    """bge estimate of one request: each doc capped at 32,000, plus the query once per doc."""
    q = count(query)
    return sum(min(count(d), DOC_CAP) + q for d in docs)


def request_cap(bodies, count):
    """{max, total, estimates} over {qid: body}; any request over 550,000 is `rerank request-cap <qid>`."""
    est = {q: request_estimate(b["query"], b["documents"], count) for q, b in bodies.items()}
    for q, e in est.items():
        if e > REQUEST_CAP:
            raise Blocked(f"rerank request-cap {q} {e} > {REQUEST_CAP}")
    return {"max": max(est.values(), default=0), "total": sum(est.values()), "estimates": est}


# --- money gate, parallel send with the token throttle ---------------------------------------------------------------

def money_gate(ledger, estimate, build, in_flight=0):
    """voyage_v1.ledger_gate (40,000,000 lane cap over the one ledger plus in-flight estimates), then this arm-pass's
    5,000,000 budget."""
    V.ledger_gate(ledger, estimate, build, in_flight)
    mine = V.ledger_total(ledger, build)
    if mine + in_flight + estimate > PASS_BUDGET:
        raise Blocked(f"voyage budget pass {build} {mine} + in-flight {in_flight} + estimate {estimate} > "
                      f"{PASS_BUDGET}")
    return "ok"


RETRY_ERRORS = V.RETRY_ERRORS


class _Halt(Exception):
    """Internal: another worker raised the stop, so this worker starts no further send."""


def rerank_all(send, bodies, estimates, ledger, build, pass_estimate, sleep=None, clock=None, workers=1,
               on_reply=None):
    """([[ranked positions, scores by input]] in body order, usage). LANE-V1.md rules 3, 5 and LANE-V1-FAST.md change
    1 with rerank's reply check: gate-and-reserve (ledger + in-flight + this estimate, lane cap and pass budget) and
    the token throttle (every rolling 60 s window <= 1,000,000 tokens: each request counted at its estimate when sent,
    raised to its usage when answered) in one locked step; retry 429, 5xx, timeouts, URL and connection errors and
    bad JSON with waits 2^k s (k = 1..6), each failure charged at its estimate; a 429 pauses every worker; 404, or a
    400 naming the model, is `rerank endpoint <status>` (no retry, no other model); 401/403 auth and 402 or quota stop
    at once; a bad reply is `rerank response`, charged at its estimate, never retried; the pass projection runs after
    every reply. Any stop halts every worker; a reply that lands after it still reaches the ledger."""
    sleep = time.sleep if sleep is None else sleep
    clock = time.monotonic if clock is None else clock
    state = {"tokens": 0, "bge": 0, "requests": 0, "retries": 0}
    lock = threading.Lock()
    resume = threading.Condition(lock)
    shared = {"in_flight": 0, "stop": None, "next": 0, "pauses": 0}
    window = collections.deque()
    results = [None] * len(bodies)

    def gate(est):
        if est > THROTTLE_TOKENS:
            raise Blocked(f"rerank throttle estimate {est} > {THROTTLE_TOKENS}")
        while True:
            with lock:
                while shared["pauses"] and shared["stop"] is None:
                    resume.wait()
                if shared["stop"] is not None:
                    raise _Halt()
                now = clock()
                while window and now - window[0][0] >= THROTTLE_WINDOW:
                    window.popleft()
                if sum(e[1] for e in window) + est <= THROTTLE_TOKENS:
                    money_gate(ledger, est, build, shared["in_flight"])
                    shared["in_flight"] += est
                    entry = [now, est]
                    window.append(entry)
                    return entry
                wait = window[0][0] + THROTTLE_WINDOW - now
            sleep(wait)

    def charge(est, kind_tokens, kind):
        shared["in_flight"] -= est
        V.ledger_append(ledger, build, kind_tokens, kind)

    def one(body, i, est):
        k = 0
        while True:
            entry = gate(est)
            settled = False
            label = None
            try:
                try:
                    status, text = send(body)
                except Blocked:
                    raise
                except RETRY_ERRORS as err:
                    label = type(err).__name__
                except Exception as err:  # noqa: BLE001 - class name only, never the message
                    raise Blocked(f"voyage {type(err).__name__} batch={i}") from None
                if label is None:
                    if status == 200:
                        try:
                            order, scores, tokens = check_reply(text, len(body["documents"]))
                        except ValueError as err:
                            label = type(err).__name__
                        except Blocked:
                            with lock:
                                settled = True
                                charge(est, est, "failed-estimate")
                            raise
                        else:
                            with lock:
                                settled = True
                                charge(est, tokens, "usage")
                                entry[1] = max(entry[1], tokens)
                                state["tokens"] += tokens
                                state["bge"] += est
                                state["requests"] += 1
                                if on_reply is not None and shared["stop"] is None:
                                    on_reply(i, body, text, dict(state))
                                projection = state["tokens"] / state["bge"] * pass_estimate if state["bge"] else 0
                            if projection > PASS_BUDGET:
                                raise Blocked(f"voyage budget-projection {projection:.0f} > {PASS_BUDGET} after "
                                              f"request {i}")
                            return [order, scores]
                    else:
                        detail = V._detail(text).lower()
                        if status == 404 or (status == 400 and "token" not in detail and "model" in detail):
                            raise Blocked(f"rerank endpoint {status} batch={i}")
                        if status == 401 or (status == 403 and "quota" not in detail):
                            raise Blocked(f"voyage auth status={status} batch={i}")
                        if status == 402 or (status in (403, 429) and "quota" in detail):
                            raise Blocked(f"voyage quota batch={i} tokens={V.ledger_total(ledger, build)} "
                                          f"status={status}")
                        if status == 429 or 500 <= status <= 599:
                            label = str(status)
                            if status == 429:
                                said = re.sub(r"(?i)bearer\s+\S+", "Bearer [redacted]", V._detail(text))[:300]
                                _say(f"VOYAGE 429 detail={json.dumps(said)} batch={i}")
                        else:
                            raise Blocked(f"voyage {status} batch={i}")
                with lock:
                    settled = True
                    charge(est, est, "failed-estimate")
            finally:
                if not settled:
                    with lock:
                        shared["in_flight"] -= est
            if k >= RETRIES:
                raise Blocked(f"voyage {label} batch={i} retries={k}")
            k += 1
            with lock:
                state["retries"] += 1
            _say(f"VOYAGE retry batch={i} reason={label} wait={2 ** k}")
            if label != "429":
                sleep(2 ** k)
                continue
            with lock:
                shared["pauses"] += 1
            try:
                sleep(2 ** k)
            finally:
                with lock:
                    shared["pauses"] -= 1
                    resume.notify_all()

    def worker():
        while True:
            with lock:
                if shared["stop"] is not None or shared["next"] >= len(bodies):
                    return
                n = shared["next"]
                shared["next"] += 1
            try:
                results[n] = one(bodies[n], n + 1, estimates[n])
            except _Halt:
                return
            except BaseException as err:  # noqa: BLE001 - the first stop is re-raised on the calling thread
                with lock:
                    if shared["stop"] is None:
                        shared["stop"] = err
                    resume.notify_all()
                return

    if workers <= 1:
        worker()
    else:
        threads = [threading.Thread(target=worker, daemon=True) for _ in range(min(workers, len(bodies)))]
        for th in threads:
            th.start()
        for th in threads:
            th.join()
    if shared["stop"] is not None:
        raise shared["stop"]
    return results, {"total_tokens": state["tokens"], "requests": state["requests"], "retries": state["retries"]}


# --- key handling, network guard, smoke ------------------------------------------------------------------------------

def make_send(key_path, opener=None):
    """send(body) -> (status, text) to the rerank endpoint over urllib.request only; the header comes from
    voyage_v1._auth_header (the one place the key is read). Errors are re-raised as their own class with no message."""
    if opener is None:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({})).open

    def send(body):
        try:
            request = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode("utf-8"), method="POST",
                                             headers=dict(V._auth_header(key_path),
                                                          **{"Content-Type": "application/json"}))
            with opener(request, timeout=TIMEOUT) as resp:
                return resp.status, resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as err:
            try:
                text = err.read().decode("utf-8", "replace")
            except Exception:  # noqa: BLE001
                text = ""
            return err.code, text
        except urllib.error.URLError:
            raise urllib.error.URLError("redacted") from None
        except TimeoutError:
            raise TimeoutError("redacted") from None
        except ConnectionError as err:
            raise type(err)("redacted") from None
        except Exception as err:  # noqa: BLE001
            raise RuntimeError(f"send failed: {type(err).__name__}") from None
    return send


def net_guard(step):
    """(host, port) -> "ok" or raise: only `smoke` and `rerank` may reach ai.mongodb.com:443; every other step, no host."""
    def guard(host, port):
        if step in PAID_STEPS and host == HOST and port == PORT:
            return "ok"
        raise Blocked(f"network {step} refuses {host}:{port}")
    return guard


def _install_net(step):
    """Paid steps: voyage_v1's host guard (the same rule as net_guard: ai.mongodb.com:443 only). Free steps: H's
    socket guard (retrieval.no_network), which refuses every host."""
    if step in PAID_STEPS:
        V._install_net("smoke")
    else:
        V._retrieval().no_network()


def _network_line(step):
    if step in PAID_STEPS:
        _say(f"NETWORK host={HOST} calls={V._NET['calls']}")
    else:
        _say(f"NETWORK calls={len(V._retrieval().NETWORK_CALLS)}")


def smoke(send, count, ledger, build, sleep=None):
    """1 hand query over 3 hand docs (voyage_v1.SMOKE_*), twice, serial; max score difference as information."""
    bodies = [rerank_body(V.SMOKE_QUERY, V.SMOKE_DOCS, top_k=len(V.SMOKE_DOCS)) for _ in range(2)]
    ests = [request_estimate(b["query"], b["documents"], count) for b in bodies]
    if sum(ests) > SMOKE_CAP:
        raise Blocked(f"voyage smoke-cap estimate {sum(ests)} > {SMOKE_CAP}")
    out, usage = rerank_all(send, bodies, ests, ledger, build, sum(ests), sleep=sleep, workers=1)
    diff = max(abs(a - b) for a, b in zip(out[0][1], out[1][1]))
    return {"max_diff": diff, "orders": [o for o, _ in out], "scores": [s for _, s in out], "usage": usage,
            "estimate": sum(ests)}


def repeat_check(arm_dir, name, by_id):
    """LANE-V1-FAST.md change 3(c) on run-1 vs run-2 of one arm and set, `scores` = relevance_score (aligned to
    `fused`): voyage_v1.repeat_pass prints the REPEAT line and alone writes run-2/<set>/repeat-pass.json on a pass."""
    try:
        return V.repeat_pass(arm_dir, name, by_id)
    except FileExistsError:
        raise Blocked(f"out-exists {arm_dir}/run-2/{name}/repeat-pass.json") from None


def text_map(pieces, texts, ids):
    """{id: the text jina saw}: the piece's `text` (pieces.json), which must be one of the embedded texts.json texts."""
    have, by = set(texts), {}
    for p in pieces:
        by[p["id"]] = p["text"]
    out = {}
    for i in ids:
        t = by.get(i)
        if t is None or t not in have:
            raise Blocked(f"text-map {i} has no text in pieces.json and texts.json")
        out[i] = t
    return out


def cache_key(query, documents):
    raw = f"{MODEL}|{TRUNCATION}|{query}|" + json.dumps(documents)
    return _sha_bytes(raw.encode("utf-8"))


def cache_append(path, rows):
    """rows: [(body, reply text)]; one line each: key, the reply text, its sha256; fsync per call (append-only)."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    lines = "".join(json.dumps({"k": cache_key(b["query"], b["documents"]), "r": t,
                                "s": _sha_bytes(t.encode("utf-8"))}) + "\n" for b, t in rows)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(lines)
        fh.flush()
        os.fsync(fh.fileno())


# --- inputs, pins, gates ---------------------------------------------------------------------------------------------

def _input_paths():
    out = {f"V1/run-1/index/{f}": os.path.join(V1_RUN, "run-1", "index", f) for f in ("pieces.json", "texts.json")}
    for s in SETS:
        out[f"V1/run-1/{s}/vec-leg.jsonl"] = os.path.join(V1_RUN, "run-1", s, "vec-leg.jsonl")
        out[f"V1/run-1/{s}/result.json"] = os.path.join(V1_RUN, "run-1", s, "result.json")
        out[f"H/run-1/{s}/result.json"] = os.path.join(H_RUN, "run-1", s, "result.json")
    for rel in ("v1/voyage_v1.py", "r8/score_r10.py", "fixplan/collapse.py", "fixplan/rescore.py"):
        out[f"code/{rel}"] = os.path.join(LAB, "swap-rerun", rel)
    return out


def _pins_live():
    return {k: _sha_file(p) for k, p in _input_paths().items()}


def _stamp():
    doc = {"rerank_r1_sha256": _me(), "brief_sha256": _sha_file(BRIEF), "voyage_v1_sha256": V._me(),
           "test_sha256": _sha_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_rerank_r1.py")),
           "settings": dict(R1_PIN)}
    _say(f"RERANK_R1 sha256 {doc['rerank_r1_sha256']} BRIEF sha256 {doc['brief_sha256']} VOYAGE_V1 sha256 "
         f"{doc['voyage_v1_sha256']} TEST sha256 {doc['test_sha256']}")
    return doc


def _parity_gate(run):
    path = os.path.join(run, "parity", "parity-r1.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {path} missing or unreadable: {type(err).__name__}")
    if not isinstance(doc, dict) or doc.get("parity_ok") is not True:
        raise Blocked(f"parity {path} does not say parity_ok: true")
    if doc.get("brief_sha256") != _sha_file(BRIEF):
        raise Blocked("brief-changed LANE-R1.md differs from parity-r1.json")
    if doc.get("rerank_r1_sha256") != _me():
        raise Blocked("pin rerank_r1.py differs from the file that wrote parity-r1.json")
    if doc.get("settings") != R1_PIN:
        raise Blocked("pin rerank settings differ from parity-r1.json")
    live = _pins_live()
    bad = sorted(k for k in live if live[k] != doc.get("pins", {}).get(k))
    if bad:
        raise Blocked(f"pin inputs differ from parity-r1.json: {bad}")
    return doc


def _need(path, flag, word):
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"{word} {path} missing or unreadable: {type(err).__name__}")
    if doc.get(flag) is not True:
        raise Blocked(f"{word} {path} does not say {flag}: true")
    return doc


def _verdict_ok(run, arm):
    path = os.path.join(run, arm, "dev-verdict.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        return None, f"{arm} has no readable dev-verdict.json ({type(err).__name__})"
    if not isinstance(doc, dict) or doc.get("rerank_r1_sha256") != _me() or doc.get("brief_sha256") != _sha_file(BRIEF):
        return None, f"{arm} dev-verdict.json was not written by this rerank_r1.py and LANE-R1.md"
    for rel, want in (doc.get("result_sha256") or {}).items():
        file = os.path.join(run, arm, rel)
        if not os.path.isfile(file) or _sha_file(file) != want:
            return None, f"{arm} {rel} differs from its dev-verdict.json sha256"
    if not doc.get("result_sha256"):
        return None, f"{arm} dev-verdict.json names no result files"
    return doc, None


def unseen_gate(run, arm):
    """Gate O for R1: an unseen set of any arm is read only after all three dev-verdict.json files exist, each written
    by this code and brief, each matching its result files; and the asked arm's dev part 4 holds."""
    docs, why = {}, []
    for a in ARMS:
        docs[a], err = _verdict_ok(run, a)
        if err:
            why.append(err)
    if why:
        raise Blocked(f"read-once unseen sets need all 3 dev verdicts first: {'; '.join(why)}")
    if not isinstance(docs[arm].get("part4"), dict) or docs[arm]["part4"].get("holds") is not True:
        raise Blocked(f"read-once {arm}: dev part 4 (flips) does not hold")
    return docs


class _Inputs:
    """V1 run 1's saved lists and index, H's saved results, and the 205 records (read only, sha-pinned)."""

    def __init__(self, need_records=True):
        self.pieces = _json(os.path.join(V1_RUN, "run-1", "index", "pieces.json"))
        self.texts = _json(os.path.join(V1_RUN, "run-1", "index", "texts.json"))
        got = (_sha_file(os.path.join(V1_RUN, "run-1", "index", "pieces.json")),
               _sha_file(os.path.join(V1_RUN, "run-1", "index", "texts.json")))
        if got != (V.H_PIECES_SHA, V.H_TEXTS_SHA):
            raise Blocked(f"pin V1 pieces/texts sha256 {got} differ from H's index")
        self.vec, self.v1, self.h = {}, {}, {}
        for s in SETS:
            with open(os.path.join(V1_RUN, "run-1", s, "vec-leg.jsonl"), encoding="utf-8") as fh:
                self.vec[s] = {r["id"]: r for r in map(json.loads, fh.read().splitlines()) if r}
            self.v1[s] = _json(os.path.join(V1_RUN, "run-1", s, "result.json"))["questions"]
            self.h[s] = _json(os.path.join(H_RUN, "run-1", s, "result.json"))["questions"]
            if sorted(self.vec[s]) != sorted(self.v1[s]) or sorted(self.v1[s]) != sorted(self.h[s]) or len(
                    self.v1[s]) != WANT[s]:
                raise Blocked(f"count {s}: vec-leg, V1 and H question ids differ or != {WANT[s]}")
            for q in self.v1[s]:
                if len(self.vec[s][q]["vector"]) != TOP_K or len(self.v1[s][q]["fused"]) != TOP_K:
                    raise Blocked(f"count {s} {q}: candidate list is not {TOP_K}")
        self.records = {}
        if need_records:
            ns = argparse.Namespace(manifest=MANIFEST, manifest_r9=MANIFEST_R9)
            scored = V._records_light(ns, V._score_r10())
            for s in SETS:
                self.records[s] = scored[s]
                if sorted(q["id"] for q in scored[s]) != sorted(self.v1[s]):
                    raise Blocked(f"count {s}: records differ from V1's result ids")
        self.by_id = pieces_by_id(self.pieces)

    def ids(self, sets):
        out = []
        for s in sets:
            for q in self.v1[s]:
                out += self.vec[s][q]["vector"] + self.v1[s][q]["fused"]
        return list(dict.fromkeys(out))


def _totals(rows):
    totals = {"all": [sum(bool(v["hit5"]) for v in rows.values()), len(rows)], "language": {}, "repo": {}}
    for v in rows.values():
        for part, key in (("language", v["language"]), ("repo", v["repo"])):
            got = totals[part].setdefault(key, [0, 0])
            got[0], got[1] = got[0] + bool(v["hit5"]), got[1] + 1
    return totals


# --- steps -----------------------------------------------------------------------------------------------------------

def _parity(a):
    folder = os.path.join(a.run, "parity")
    if os.path.lexists(folder):
        raise Blocked(f"store-exists {folder}: parity runs once per run folder")
    _install_net("parity")
    stamp = _stamp()
    pins = _pins_live()
    I = _Inputs()
    c = {"v1": [0, 0], "h": [0, 0]}
    totals = {"v1": {s: [0, 0] for s in SETS}, "h": {s: [0, 0] for s in SETS}}
    bad = []
    for s in SETS:
        for rec in I.records[s]:
            q = rec["id"]
            for who, saved in (("v1", I.v1[s][q]), ("h", I.h[s][q])):
                hit5, rank = score_list(rec, saved["ranked"], I.by_id)
                same = hit5 == saved["hit5"] and rank == saved["first_hit_rank"]
                c[who][0] += same
                c[who][1] += 1
                totals[who][s][0] += bool(hit5)
                totals[who][s][1] += 1
                if not same:
                    bad.append(f"{who} {q}")
    for who in ("v1", "h"):
        _say(f"PARITY {who} hit5+first_hit_rank {c[who][0]}/{c[who][1]} totals "
             + " ".join(f"{s} {t[0]}/{t[1]}" for s, t in totals[who].items()))
    ok = (c["v1"] == [205, 205] and c["h"] == [205, 205] and totals["v1"] == V1_TOTALS and totals["h"] == H_TOTALS)
    doc = dict(stamp, parity_ok=ok, checks=c, totals=totals, mismatches=bad[:20], pins=pins)
    _say(f"PARITY parity_ok {ok} parity-r1.json sha256 {_publish(os.path.join(folder, 'parity-r1.json'), doc)}")
    _network_line("parity")
    if not ok:
        raise Blocked(f"parity miss {bad[:10]}; nothing is adjusted")
    return 0


def _plan(I, arm, sets, tmap):
    """[(set, record, candidate ids, body)] in set order, then question order."""
    out = []
    for s in sets:
        for rec in I.records[s]:
            q = rec["id"]
            ids = arm_candidates(arm, I.vec[s][q], I.v1[s][q])
            out.append((s, rec, ids, arm_request(arm, rec, I.vec[s][q], I.v1[s][q], tmap)))
    return out


def _precheck(a):
    out = os.path.join(a.run, "precheck", "precheck-r1.json")
    if os.path.lexists(out):
        raise Blocked(f"out-exists {out}")
    _install_net("precheck")
    stamp = _stamp()
    doc = _parity_gate(a.run)
    for k, sha in sorted(doc["pins"].items()):
        _say(f"PIN {k} {sha} ok")
    I = _Inputs()
    ids = I.ids(SETS)
    tmap = text_map(I.pieces, I.texts, ids)
    _say(f"TEXT-MAP {len(tmap)}/{len(ids)} candidate ids have the text jina saw")
    count = V._counter()
    est, worst, total = {}, 0, 0
    for arm in PAID_ARMS:
        for s in SETS:
            plan = _plan(I, arm, [s], tmap)
            got = request_cap({rec["id"]: body for _s, rec, _ids, body in plan}, count)
            est[f"{arm}/{s}"] = {"requests": len(plan), "max": got["max"], "total": got["total"]}
            worst, total = max(worst, got["max"]), total + got["total"]
            _say(f"RERANK {arm} {s} requests {len(plan)} max-request {got['max']} total-estimate {got['total']}")
    _say(f"RERANK max-request {worst} total-estimate {total}")
    _say(f"WROTE precheck/precheck-r1.json sha256 {_publish(out, dict(stamp, estimates=est, max=worst, total=total))}")
    _network_line("precheck")
    return 0


def _smoke(a):
    folder = os.path.join(a.run, "smoke")
    if os.path.lexists(folder):
        raise Blocked(f"store-exists {folder}: smoke runs once per run folder")
    _need(os.path.join(a.run, "parity", "parity-r1.json"), "parity_ok", "parity")
    if not os.path.isfile(os.path.join(a.run, "precheck", "precheck-r1.json")):
        raise Blocked("precheck precheck-r1.json missing: run precheck first")
    count = V._counter()
    _install_net("smoke")
    stamp = _stamp()
    ledger = V.ledger_path(a.run)
    before = V.ledger_total(ledger)
    try:
        doc = smoke(make_send(V.KEY_PATH), count, ledger, os.path.realpath(a.run) + "/smoke")
    finally:
        _say(f"LEDGER smoke before {before} after {V.ledger_total(ledger)}")
        _network_line("smoke")
    _say(f"SMOKE rerank max-diff {doc['max_diff']:.3g}")
    _say(f"VOYAGE tokens {doc['usage']['total_tokens']} requests {doc['usage']['requests']} retries "
         f"{doc['usage']['retries']} ledger {V.ledger_total(ledger)}")
    ok = doc["usage"]["total_tokens"] <= SMOKE_CAP
    _say(f"WROTE smoke/smoke.json sha256 {_publish(os.path.join(folder, 'smoke.json'), dict(stamp, smoke_ok=ok, **doc))}")
    if not ok:
        raise Blocked(f"voyage smoke tokens {doc['usage']['total_tokens']} > {SMOKE_CAP}")
    return 0


def _write_set(folder, label, arm, s, rows, meta, stamp, replies=None):
    for f in ("result.json", "replies.jsonl"):
        if os.path.lexists(os.path.join(folder, f)):
            raise Blocked(f"out-exists {folder}/{f}")
    doc = {"meta": dict(meta, arm=arm), "stamp": stamp, "run": label, "set": s, "questions": rows,
           "totals": _totals(rows)}
    if replies is not None:
        _say(f"WROTE {arm}/{label}/{s}/replies.jsonl sha256 "
             f"{_publish_text(os.path.join(folder, 'replies.jsonl'), replies)}")
    sha = _publish(os.path.join(folder, "result.json"), doc)
    t = doc["totals"]
    _say(f"RESULT {arm} {label} {s} hit5 {t['all'][0]}/{t['all'][1]} language "
         f"{json.dumps(t['language'], sort_keys=True)}")
    _say(f"WROTE {arm}/{label}/{s}/result.json sha256 {sha}")
    return sha


def _replay_pass(arm_dir, arm, s, sha_r):
    one_path = os.path.join(arm_dir, "run-1", s, "result.json")
    one, mine = _json(one_path), _json(os.path.join(arm_dir, "replay-1", s, "result.json"))
    n = V.replay_compare(s, one, mine)
    _say(f"REPLAY {arm} {s} pass: fused, ranked, scores, first_hit_rank, hit5 byte-equal for {n}/{n} questions and "
         f"totals equal")
    pdoc = {"set": s, "replay_pass": True, "questions": n,
            "result_sha256": {f"run-1/{s}/result.json": _sha_file(one_path), f"replay-1/{s}/result.json": sha_r}}
    _say(f"WROTE {arm}/replay-1/{s}/replay-pass.json sha256 "
         f"{_publish(os.path.join(arm_dir, 'replay-1', s, 'replay-pass.json'), pdoc)}")


R1A_META = {"candidates": "V1 run-1 vec-leg.jsonl (Voyage's top 50, its order)", "reranker": None,
            "scores": "rank position 50 - i (no reranker; Voyage's order kept)"}


def _score(a, sets, replay=False):
    """r1a run 1 (or, with `replay`, its re-score into replay-1 and the byte-equality check)."""
    _install_net("replay" if replay else "score")
    stamp = _stamp()
    _parity_gate(a.run)
    I = _Inputs()
    label = "replay-1" if replay else "run-1"
    arm_dir = os.path.join(a.run, "r1a")
    for s in sets:
        folder = os.path.join(arm_dir, label, s)
        rows = {rec["id"]: r1a_row(rec, I.vec[s][rec["id"]]["vector"], I.by_id) for rec in I.records[s]}
        sha = _write_set(folder, label, "r1a", s, rows, R1A_META, stamp)
        if replay:
            _replay_pass(arm_dir, "r1a", s, sha)
    _network_line("replay" if replay else "score")
    return 0


def _rerank(a, sets):
    arm, n = a.arm, a.n
    arm_dir = os.path.join(a.run, arm)
    for s in sets:
        for f in ("result.json", "replies.jsonl"):
            if os.path.lexists(os.path.join(arm_dir, f"run-{n}", s, f)):
                raise Blocked(f"out-exists {arm_dir}/run-{n}/{s}/{f}")
        if n == "2" and not os.path.isfile(os.path.join(arm_dir, "run-1", s, "result.json")):
            raise Blocked(f"order {s}: rerank --n 1 first (repeat-check compares run 2 with run 1)")
    _need(os.path.join(a.run, "smoke", "smoke.json"), "smoke_ok", "smoke")
    _parity_gate(a.run)
    I = _Inputs()
    tmap = text_map(I.pieces, I.texts, I.ids(sets))
    plan = _plan(I, arm, sets, tmap)
    count = V._counter()
    cap = request_cap({f"{s}/{rec['id']}": body for s, rec, _ids, body in plan}, count)
    ests = [cap["estimates"][f"{s}/{rec['id']}"] for s, rec, _ids, _b in plan]
    _install_net("rerank")
    stamp = _stamp()
    ledger = V.ledger_path(a.run)
    build = f"{os.path.realpath(a.run)}/{arm}/run-{n}/{','.join(sets)}"
    before = V.ledger_total(ledger)
    _say(f"RERANK {arm} run-{n} {','.join(sets)} requests {len(plan)} max-request {cap['max']} total-estimate "
         f"{cap['total']} workers {WORKERS}")
    texts, done = {}, {"n": 0}

    def on_reply(i, body, text, state):
        texts[i] = text
        if n == "1":
            cache_append(CACHE, [(body, text)])
        done["n"] += 1
        _say(f"PROGRESS reranked={done['n']}/{len(plan)} tokens={state['tokens']} ts={int(time.time())}")
    started = time.monotonic()
    try:
        out, usage = rerank_all(make_send(V.KEY_PATH), [b for *_x, b in plan], ests, ledger, build, cap["total"],
                                workers=WORKERS, on_reply=on_reply)
    finally:
        wall = time.monotonic() - started
        _say(f"LEDGER {arm} run-{n} {','.join(sets)} before {before} after {V.ledger_total(ledger)}")
        _network_line("rerank")
    _say(f"RERANK wall {wall:.1f} s workers {WORKERS} requests {usage['requests']} retries {usage['retries']}")
    _say(f"VOYAGE tokens {usage['total_tokens']} requests {usage['requests']} retries {usage['retries']} ledger "
         f"{V.ledger_total(ledger)}")
    _say(f"CACHE {'appended' if n == '1' else 'not read or written (run 2)'} {len(texts)} replies")
    meta = {"candidates": "V1 run-1 vec-leg.jsonl" if arm == "r1b" else "V1 run-1 result.json fused",
            "reranker": MODEL, "scores": "relevance_score by input position (aligned to fused)", "settings": R1_PIN,
            "wall_s": round(wall, 1), "usage": usage, "ledger": [before, V.ledger_total(ledger)], "build": build,
            "estimate": cap["total"]}
    for s in sets:
        rows, lines = {}, []
        for k, (ps, rec, ids, _body) in enumerate(plan):
            if ps != s:
                continue
            order, scores = out[k]
            rows[rec["id"]] = rerank_row(rec, ids, scores, order, I.by_id)
            lines.append(json.dumps({"id": rec["id"], "reply": texts[k + 1],
                                     "sha256": _sha_bytes(texts[k + 1].encode("utf-8"))}) + "\n")
        _write_set(os.path.join(arm_dir, f"run-{n}", s), f"run-{n}", arm, s, rows, meta, stamp, "".join(lines))
    return 0


def _replay_paid(a, sets):
    """Free: run 1's saved replies (replies.jsonl) re-read through check_reply, re-ranked and re-scored."""
    _install_net("replay")
    stamp = _stamp()
    _parity_gate(a.run)
    I = _Inputs()
    arm, arm_dir = a.arm, os.path.join(a.run, a.arm)
    for s in sets:
        with open(os.path.join(arm_dir, "run-1", s, "replies.jsonl"), encoding="utf-8") as fh:
            saved = {r["id"]: r for r in map(json.loads, fh.read().splitlines())}
        rows = {}
        for rec in I.records[s]:
            r = saved[rec["id"]]
            if _sha_bytes(r["reply"].encode("utf-8")) != r["sha256"]:
                raise Blocked(f"replay {s} {rec['id']}: saved reply sha256 differs")
            ids = arm_candidates(arm, I.vec[s][rec["id"]], I.v1[s][rec["id"]])
            order, scores, _t = check_reply(r["reply"], len(ids))
            rows[rec["id"]] = rerank_row(rec, ids, scores, order, I.by_id)
        meta = dict(_json(os.path.join(arm_dir, "run-1", s, "result.json"))["meta"], replay_of="run-1 replies.jsonl")
        sha = _write_set(os.path.join(arm_dir, "replay-1", s), "replay-1", arm, s, rows, meta, stamp)
        _replay_pass(arm_dir, arm, s, sha)
    _network_line("replay")
    return 0


def _repeat_step(a, sets):
    _install_net("repeat-check")
    _stamp()
    _parity_gate(a.run)
    I = _Inputs(need_records=False)
    ledger = V.ledger_path(a.run)
    before = V.ledger_total(ledger)
    for s in sets:
        got = repeat_check(os.path.join(a.run, a.arm), s, I.by_id)
        _say(f"REPEAT {a.arm} {s} level {got['level']} drift {got['drift']:.6g} near-tie-swaps "
             f"{len(got['near_tie_swaps'])} near-tie-flips {len(got['near_tie_flips'])}")
    _say(f"LEDGER repeat-check before {before} after {V.ledger_total(ledger)}")
    _network_line("repeat-check")
    return 0


def _judge(a, sets):
    arm, arm_dir = a.arm, os.path.join(a.run, a.arm)
    for s in sets:
        V._pass_doc(arm_dir, "replay", s)
        if arm in PAID_ARMS:
            V._pass_doc(arm_dir, "repeat", s)
        _say(f"PASS-FILES {arm} {s} replay-pass.json" + (" and repeat-pass.json" if arm in PAID_ARMS else "")
             + " match their result files")
    _install_net("judge")
    stamp = _stamp()
    _parity_gate(a.run)
    G = V._gte_e()
    res = {}
    for s in sets:
        for lab in ("run-1", "replay-1") + (("run-2",) if arm in PAID_ARMS else ()):
            path = os.path.join(arm_dir, lab, s, "result.json")
            res[(s, lab)] = (_json(path), _sha_file(path))
            _say(f"READ {arm}/{lab}/{s}/result.json sha256 {res[(s, lab)][1]}")
    shas = {f"{lab}/{s}/result.json": v[1] for (s, lab), v in res.items()}
    common = dict(stamp, arm=arm, arms=3, pick_rule=PICK, caveat=CAVEAT, result_sha256=shas,
                  part4_pair="run-1 vs replay-1",
                  run2_rule=("LANE-V1-FAST.md change 3(c), repeat-pass.json" if arm in PAID_ARMS
                             else "r1a is deterministic: its run 2 is its replay"))
    if sets == ["dev"]:
        one, two = res[("dev", "run-1")][0]["questions"], res[("dev", "replay-1")][0]["questions"]
        hrow = V._h_rows("dev")
        if len(one) != WANT["dev"] or sorted(one) != sorted(hrow):
            raise Blocked(f"count dev {len(one)}")
        rows = {q: {"language": v["language"], "h_hit5": hrow[q]["hit5"], "v_hit5": v["hit5"]} for q, v in one.items()}
        v = V.verdict_dev(rows, one, two)
        text = v["text"] + f"\npart 5 (R1): {PICK}\ncaveat: {CAVEAT}"
        doc = dict(common, **{k: v[k] for k in ("part1", "part2", "part4", "part5", "label", "power")}, text=text,
                   totals={"H": [sum(r["h_hit5"] for r in rows.values()), len(rows)],
                           arm: [sum(r["v_hit5"] for r in rows.values()), len(rows)]})
        _say(f"DEV {arm} H {doc['totals']['H'][0]}/100 {arm} {doc['totals'][arm][0]}/100 fixes "
             f"{v['part1']['fix_ids']} losses {v['part1']['loss_ids']} p {v['part1']['p']}")
        for line in text.splitlines():
            _say(line)
        _say(f"FLIPS {arm} dev {len(v['part4']['flips'])} {v['part4']['flips']}")
        _say(f"WROTE {arm}/dev-verdict.json sha256 {_publish(os.path.join(arm_dir, 'dev-verdict.json'), doc)}")
        _network_line("judge")
        if v["part4"]["flips"]:
            _say(f"BLOCKED (nondeterminism) {v['part4']['flips']}")
            return 1
        return 0
    dev = _json(os.path.join(arm_dir, "dev-verdict.json"))
    flips, totals, fixes, losses = {}, {}, [], []
    for s in sets:
        one, two = res[(s, "run-1")][0]["questions"], res[(s, "replay-1")][0]["questions"]
        hrow = V._h_rows(s)
        flips[s] = G.flip_ids(one, two)
        totals[s] = [sum(bool(v["hit5"]) for v in one.values()), len(one)]
        fixes += [q for q, v in one.items() if v["hit5"] and not hrow[q]["hit5"]]
        losses += [q for q, v in one.items() if not v["hit5"] and hrow[q]["hit5"]]
        _say(f"FLIPS {arm} {s} {len(flips[s])} {flips[s]}")
    p = V._retrieval().sign_test(len(fixes), len(losses))
    n = sum(t[1] for t in totals.values())
    _say(f"UNSEEN {arm} {n} fixes {len(fixes)} losses {len(losses)} p {p}")
    any_flip = any(flips.values())
    p3 = None if any_flip else V.part3(totals)
    word = {True: "holds", False: "fails"}
    info_only = not (dev["part1"]["holds"] and dev["part2"]["holds"])
    outcome = (f"OUTCOME {arm} part1 {word[dev['part1']['holds']]} part2 {word[dev['part2']['holds']]} part3 "
               f"{'n/a' if p3 is None else word[p3['holds']]} part4 {word[dev['part4']['holds'] and not any_flip]} "
               f"part5 holds (arms 3, each alone) label {dev['label'] or 'none'} info-only "
               f"{'yes' if info_only else 'no'} decision: owner")
    doc = dict(common, part3=p3, flips=flips, totals=totals,
               unseen={"n": n, "fixes": sorted(fixes), "losses": sorted(losses), "p": p}, outcome=outcome)
    if p3 is not None:
        _say(p3["text"])
    _say(outcome)
    _say(f"CAVEAT {CAVEAT}")
    _say(f"WROTE {arm}/confirm.json sha256 {_publish(os.path.join(arm_dir, 'confirm.json'), doc)}")
    _network_line("judge")
    if any_flip:
        _say(f"BLOCKED (nondeterminism) {sorted(q for v in flips.values() for q in v)}")
        return 1
    return 0


def _report(a):
    _install_net("report")
    _stamp()
    _parity_gate(a.run)
    I = _Inputs(need_records=False)
    out_path = os.path.join(a.run, "report-r1.md")
    if os.path.lexists(out_path):
        raise Blocked(f"out-exists {out_path}")
    lines, stage = [], {s: {"H": H_TOTALS[s][0], "V1": V1_TOTALS[s][0]} for s in SETS}
    for arm in ARMS:
        lines += [f"## {arm}", "", f"id | set | language | H hit5 | H first_hit_rank | V1 hit5 | {arm} hit5 | "
                  f"{arm} first_hit_rank | change", "---|---|---|---|---|---|---|---|---"]
        for s in SETS:
            path = os.path.join(a.run, arm, "run-1", s, "result.json")
            if not os.path.isfile(path):
                continue
            rows = _json(path)["questions"]
            stage[s][arm] = sum(bool(v["hit5"]) for v in rows.values())
            for q in sorted(rows):
                v, h, v1 = rows[q], I.h[s][q], I.v1[s][q]
                change = "fix" if v["hit5"] and not h["hit5"] else "loss" if h["hit5"] and not v["hit5"] else "same"
                lines.append(f"{q} | {s} | {v['language']} | {h['hit5']} | {h['first_hit_rank']} | {v1['hit5']} | "
                             f"{v['hit5']} | {v['first_hit_rank']} | {change}")
        lines.append("")
    head = ["# R1 report tables (rerank_r1.py report)", "", "## Stage table (hit5 per set, run 1)", "",
            "set | H | V1 | R1a | R1b | R1c", "---|---|---|---|---|---"]
    for s in SETS:
        r = stage[s]
        head.append(f"{s} | {r['H']}/{WANT[s]} | {r['V1']}/{WANT[s]} | " + " | ".join(
            f"{r[x]}/{WANT[s]}" if x in r else "-" for x in ARMS))
    head += ["", "## Paid passes (wall time, tokens)", "", "arm | run | sets | wall s | tokens | requests | retries",
             "---|---|---|---|---|---|---"]
    seen = set()
    for arm in PAID_ARMS:
        for n in ("1", "2"):
            for s in SETS:
                path = os.path.join(a.run, arm, f"run-{n}", s, "result.json")
                if not os.path.isfile(path):
                    continue
                m = _json(path)["meta"]
                if m["build"] in seen:
                    continue
                seen.add(m["build"])
                head.append(f"{arm} | {n} | {m['build'].rsplit('/', 1)[1]} | {m['wall_s']} | "
                            f"{m['usage']['total_tokens']} | {m['usage']['requests']} | {m['usage']['retries']}")
    head += ["", "## Verdict files (mtime)", ""]
    for arm in ARMS:
        for f in ("dev-verdict.json", "confirm.json"):
            path = os.path.join(a.run, arm, f)
            if os.path.isfile(path):
                head.append(f"- {arm}/{f} {time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(path)))} "
                            f"sha256 {_sha_file(path)}")
                doc = _json(path)
                head.append(f"  - {doc.get('outcome') or doc.get('text', '').splitlines()[0]}")
    for s in UNSEEN:
        for arm in ARMS:
            path = os.path.join(a.run, arm, "run-1", s)
            if os.path.isdir(path):
                head.append(f"- {arm}/run-1/{s}/ created {time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(path)))}")
    text = "\n".join(head + [""] + lines) + "\n"
    for ln in head:
        _say(ln)
    _say(f"WROTE report-r1.md sha256 {_publish_text(out_path, text)}")
    _network_line("report")
    return 0


# --- CLI ---------------------------------------------------------------------------------------------------------------

def _parser():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="step", required=True)
    flags = {"parity": ("--run",), "precheck": ("--run",), "smoke": ("--run",), "report": ("--run",),
             "score": ("--run", "--arm", "--sets"), "replay": ("--run", "--arm", "--sets"),
             "rerank": ("--run", "--arm", "--n", "--sets"), "repeat-check": ("--run", "--arm", "--sets"),
             "judge": ("--run", "--arm", "--sets")}
    for step, names in flags.items():
        p = sub.add_parser(step)
        for name in names:
            p.add_argument(name, required=True)
        if step == "rerank":
            p.add_argument("--reuse-cache", action="store_true")
    return ap


def main(argv=None):
    a = _parser().parse_args(argv)
    for root in PROTECTED:
        if V._inside(a.run, root):
            print(f"BLOCKED out-inside {a.run} is inside {root}", flush=True)
            return 2
    try:
        arm = getattr(a, "arm", None)
        if arm is not None:
            want = {"score": ("r1a",), "rerank": PAID_ARMS, "repeat-check": PAID_ARMS}.get(a.step, ARMS)
            if arm not in want:
                raise Blocked(f"arm {arm}: step {a.step} takes {list(want)}")
        if a.step == "rerank":
            if a.n not in ("1", "2"):
                raise Blocked(f"n {a.n}: only 1 or 2")
            if a.reuse_cache:
                raise Blocked("reuse-cache refused: run 2 never reads the cache; run 1 may read it only in a new "
                              "folder after an owner go (LANE-R1.md rule 6), not enabled in this lane")
        sets = V._sets(a.sets) if getattr(a, "sets", None) is not None else None
        if sets is not None and any(s in UNSEEN for s in sets):
            unseen_gate(a.run, arm)
        step = {"parity": _parity, "precheck": _precheck, "smoke": _smoke, "report": _report}.get(a.step)
        if step is not None:
            return step(a)
        if a.step == "score":
            return _score(a, sets)
        if a.step == "replay":
            return _score(a, sets, replay=True) if arm == "r1a" else _replay_paid(a, sets)
        if a.step == "rerank":
            return _rerank(a, sets)
        if a.step == "repeat-check":
            return _repeat_step(a, sets)
        return _judge(a, sets)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
