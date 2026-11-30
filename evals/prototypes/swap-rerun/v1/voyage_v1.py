"""V1: on base run H, Voyage `voyage-code-4` (through https://ai.mongodb.com/v1) replaces bge-small as the meaning-search
embedder, for pieces and questions. Every other H step stays fixed: H's pieces and texts (re-derived through header_h,
byte-equal to H's index), BM25, R.rrf fusion, the cut to 50, jina, collapse and the span-hit rule. Nothing is tuned;
the keep/drop decision is the owner's.
Steps, each its own process under swap-rerun/fixplan/run.sh:
  parity   --source RUN --manifest MANIFEST-r10.json --manifest-r9 MANIFEST-r9.json --base R10-BASE --h H --run V1
           change off: H's bge vectors, H's saved jina scores -> V1/parity/parity-v1.json (parity_ok)
  precheck --h H --run V1 --manifest ... --manifest-r9 ...      embed input sha, 205 questions, no write-once target
  smoke    --h H --run V1                                       paid, under 150,000 tokens, repeat within 1e-5
  embed    --h H --run V1 --n 1|2 --manifest ... --manifest-r9 ... [--reuse-cache]   paid -> run-<n>/index/vectors
  build    --source RUN --manifest-r9 ... --h H --run V1 --n 1|2                     -> run-<n>/index/pieces, texts
  score    --source ... --manifest ... --manifest-r9 ... --base ... --h H --run V1 --n 1|2 --sets <list>
  judge    --run V1 --sets dev | heldout,github,r10                                  -> dev-verdict.json | confirm.json
  report   --run V1
  repeat-check --run V1 --n 2      free, no Voyage: check 3(a)-(b) on stored run-1 and run-2 vectors
                                   -> run-2/index/repeat-vectors.json (score --n 2 refuses without it)
Top level imports the standard library only; score_r10, gte_e, header_h, engine and shared/ load inside a step or seam,
each after its pin. The API key is read only inside `_auth_header`, at request time, and is never printed or logged."""
import argparse
import base64
import contextlib
import hashlib
import importlib.util
import json
import math
import os
import re
import struct
import sys
import threading
import time
import urllib.error
import urllib.request
from unittest import mock

sys.dont_write_bytecode = True
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
SHARED = os.path.join(LAB, "shared")
R8 = os.path.join(LAB, "swap-rerun", "r8")
V1 = os.path.join(LAB, "swap-rerun", "v1")
FIXPLAN = os.path.join(LAB, "swap-rerun", "fixplan")
if SHARED not in sys.path:
    sys.path.append(SHARED)
RUNS = os.path.join(SHARED, "data", "runs")
SOURCE_RUN = os.path.join(RUNS, "20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(RUNS, "20261125-022948-p4-r8-r10-base")
H_RUN = os.path.join(RUNS, "20261125-184640-p4-r8-h-n")
PROTO = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes"
BRIEF = os.path.join(PROTO, "split-p4", "LANE-V1.md")
BASE_BRIEF = os.path.join(PROTO, "split-p4", "LANE-R8-H-N.md")
RULING = os.path.join(PROTO, "reports", "RULING-V1.md")
LEDGER = os.path.join(V1, "voyage-ledger.jsonl")
CACHE = os.path.join(SHARED, "data", "voyage-cache", "voyage-code-4.jsonl")
KEY_PATH = "/home/anshu0312/.config/voyage/api_key"
ENDPOINT = "https://ai.mongodb.com/v1/embeddings"
HOST, PORT = "ai.mongodb.com", 443
MODEL, DIMS, DTYPE = "voyage-code-4", 1024, "float"
BARS_V1 = {"heldout": 22, "github": 22, "r10": 28}
INPUT_TYPES = {"pieces": "document", "questions": "query"}
MAX_TEXTS, MAX_BGE_TOKENS = 128, 60000
BUILD_BUDGET, LANE_CAP, SMOKE_CAP = 6000000, 40000000, 150000  # lane cap: owner 2026-11-26 "40M" (LANE-V1-FAST.md)
TIMEOUT, RETRIES = 120, 6
WORKERS = 8  # LANE-V1-FAST.md change 1: about 3.6M tokens and 192 requests a minute, under 8M TPM and 2,000 RPM
VOYAGE_CONTEXT = 32000
VOYAGE_PIN = {"model": MODEL, "endpoint": ENDPOINT, "output_dimension": DIMS, "output_dtype": DTYPE, "truncation": True,
              "input_types": dict(INPUT_TYPES), "max_texts": MAX_TEXTS, "max_bge_tokens": MAX_BGE_TOKENS,
              "build_budget": BUILD_BUDGET, "lane_cap": LANE_CAP, "timeout": TIMEOUT, "retries": RETRIES,
              "bars": dict(BARS_V1), "workers": WORKERS}
COS_FLOOR, NOISE_INFO = 0.999, 1e-4  # LANE-V1-FAST.md change 3(b) floor (round 4: was 0.9999); 3(a) information
# Round-4 resume (LANE-V1-FAST.md R4-3, owner 2026-11-26 "New rule, judge paid run"): the one run folder whose
# parity-v1.json, smoke and both embeds were written by the round-3 code, and that code's sha256. `_parity_gate`
# accepts that older sha256 for this folder only, and says so; every other folder needs the live sha256.
RESUME_R4 = {"20261126-165810-p4-v1-fast": "17cfb5ecbe87d298d81da558b35fe88ae314160689ba1656f6306791b05f931f"}
LEVELS = ("exact-order", "same-set", "same-hits", "same-average", "none")  # change 3(c4), highest first
JUDGED = ("fused", "ranked", "scores", "first_hit_rank", "hit5")  # change 4: replay byte-equal fields, plus totals
HEADER_H_SHA = "edef08daa89e5c952080b1a48bea0f4f02baa70a721684b4c7a12856be50b036"  # LANE-V1.md:13
H_TEXTS_SHA = "811738d43d98dc919bcd4c851a7cabe92843b0b1c9c8c064b6c00c5974f8d685"  # LANE-V1.md:72
H_PIECES_SHA = "64271f0a55e2262d37d8e4da442901f21b0ec034f72a2413a75bbda698fc1102"  # H run-1/index/manifest.json
H_TEXTS, H_PIECES = 20795, 21267
SETS, R9_SETS, UNSEEN = ("dev", "heldout", "github", "r10"), ("dev", "heldout", "github"), ("heldout", "github", "r10")
WANT = {"dev": 100, "heldout": 32, "github": 33, "r10": 40}
H_TOTALS = {"dev": [80, 100], "heldout": [22, 32], "github": [22, 33], "r10": [28, 40]}  # OUTCOME-R8-H-N.md
SIGN_TABLE = [6, 8, 10, 12, 13, 15]  # LANE-V1.md:146
VEC_TOL, SCORE_TOL = 1e-5, 1e-4
SMOKE_DOCS = ("def add(a, b):\n    return a + b",
              "class Stack:\n    def __init__(self):\n        self.items = []\n\n    def push(self, x):\n"
              "        self.items.append(x)",
              "export const clamp = (x: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, x));")
SMOKE_QUERY = "where is a failed request retried?"
WRITE_ONCE_EMBED = ("vectors.npy", "query-vectors.json", "voyage-usage.json")
WRITE_ONCE_BUILD = ("pieces.json", "texts.json", "manifest.json")


class Blocked(Exception):
    """A refusal: printed as `BLOCKED <message>`; the message starts with the gate's word."""


# --- small helpers ---------------------------------------------------------------------------------------------------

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


def _publish_npy(path, array):
    import numpy as np
    tmp = f"{path}.{os.getpid()}.tmp.npy"
    np.save(tmp, array)
    with open(tmp, "rb") as fh:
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


def _header_h():
    """header_h.py, read only, after its sha256 pin (LANE-V1.md:13)."""
    path = os.path.join(R8, "header_h.py")
    got = _sha_file(path)
    if got != HEADER_H_SHA:
        raise Blocked(f"pin-code {path} sha256 {got} != {HEADER_H_SHA}")
    if R8 not in sys.path:
        sys.path.append(R8)
    import header_h
    if os.path.realpath(header_h.__file__) != os.path.realpath(path):
        raise Blocked(f"module header_h is {header_h.__file__}")
    return header_h


# --- seam Q: request builder and batcher -------------------------------------------------------------------------

def _body(texts, kind):
    return {"input": list(texts), "model": MODEL, "input_type": kind, "output_dimension": DIMS,
            "output_dtype": DTYPE, "truncation": True}


def batch_bodies(texts, kind, count):
    """Rule 2: bodies in text order, at most 128 texts and at most 60,000 bge tokens each (inclusive); a text over
    60,000 bge tokens goes alone. Every text is sent exactly once."""
    if kind not in INPUT_TYPES.values():
        raise Blocked(f"voyage input_type {kind}")
    out, cur, used = [], [], 0
    for t in texts:
        c = count(t)
        if c > MAX_BGE_TOKENS:
            if cur:
                out.append(_body(cur, kind))
                cur, used = [], 0
            out.append(_body([t], kind))
            continue
        if cur and (len(cur) >= MAX_TEXTS or used + c > MAX_BGE_TOKENS):
            out.append(_body(cur, kind))
            cur, used = [], 0
        cur.append(t)
        used += c
    if cur:
        out.append(_body(cur, kind))
    return out


def plan_bodies(piece_texts, records, count):
    """Pieces as `document`, questions as `query` (question text only)."""
    return {"document": batch_bodies(piece_texts, INPUT_TYPES["pieces"], count),
            "query": batch_bodies([r["question"] for r in records], INPUT_TYPES["questions"], count)}


# --- seam L: ledger gate -----------------------------------------------------------------------------------------

def ledger_path(run):
    """One ledger for every run folder and attempt (rule 5): the run folder never picks its own."""
    return LEDGER


def ledger_append(path, build, tokens, kind):
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    line = json.dumps({"ts": int(time.time()), "build": build, "tokens": int(tokens), "kind": kind}) + "\n"
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(line)
        fh.flush()
        os.fsync(fh.fileno())


def ledger_total(path, build=None):
    if not os.path.exists(path):
        return 0
    total = 0
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                tokens = int(row["tokens"])
            except (ValueError, KeyError, TypeError):
                raise Blocked(f"voyage ledger-line {n} of {path} does not parse")
            if build is None or row.get("build") == build:
                total += tokens
    return total


def ledger_gate(path, estimate, build, in_flight=0):
    """Lane cap and build budget over the ledger plus `in_flight` (the bge estimates of this build's requests already
    sent and not yet answered, LANE-V1-FAST.md change 1)."""
    lane = ledger_total(path)
    if lane + in_flight + estimate > LANE_CAP:
        raise Blocked(f"voyage lane-cap ledger {lane} + in-flight {in_flight} + estimate {estimate} > {LANE_CAP}")
    mine = ledger_total(path, build)
    if mine + in_flight + estimate > BUILD_BUDGET:
        raise Blocked(f"voyage budget build {build} {mine} + in-flight {in_flight} + estimate {estimate} "
                      f"> {BUILD_BUDGET}")
    return "ok"


# --- seam R: response handler with retries -------------------------------------------------------------------------

RETRY_ERRORS = (TimeoutError, urllib.error.URLError, ConnectionError, ValueError)


def _detail(text):
    try:
        doc = json.loads(text)
    except ValueError:
        return ""
    got = doc.get("detail") if isinstance(doc, dict) else None
    return got if isinstance(got, str) else json.dumps(got) if got is not None else ""


def _check_reply(text, n):
    """Rule 4: (vectors by index, total_tokens); a bad reply is `BLOCKED voyage response`. A body that does not
    parse as JSON raises ValueError (retried)."""
    doc = json.loads(text)
    data = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(data, list) or len(data) != n or doc.get("model") != MODEL:
        raise Blocked(f"voyage response data {len(data) if isinstance(data, list) else None} for {n} texts, model "
                      f"{doc.get('model') if isinstance(doc, dict) else None}")
    out = [None] * n
    for row in data:
        i, vec = row.get("index"), row.get("embedding")
        if not isinstance(i, int) or not 0 <= i < n or out[i] is not None:
            raise Blocked(f"voyage response index {i}")
        if not isinstance(vec, list) or len(vec) != DIMS:
            raise Blocked(f"voyage response vector length {len(vec) if isinstance(vec, list) else None}")
        out[i] = vec
    usage = doc.get("usage") or {}
    tokens = usage.get("total_tokens")
    if not isinstance(tokens, int) or tokens < 0:
        raise Blocked(f"voyage response usage {tokens}")
    return out, tokens


class _Halt(Exception):
    """Internal: another worker raised the stop, so this worker starts no further send."""


def request_all(send, bodies, count, ledger, build, voyage_estimate, sleep=None, on_batch=None, workers=1):
    """(vectors in body order, usage). Rules 3-5: the ledger gate before every request; retry 429 (not quota), 5xx,
    timeouts, URL and connection errors and bad JSON with waits 2^k s (k = 1..6), each failure charged at its bge
    estimate; a 400 naming a token limit splits the batch in half, down to 1 text; 401/403 auth and 402 or quota
    stop at once; the build projection runs after every batch. Nothing but status, class and text counts is printed.
    LANE-V1-FAST.md change 1: up to `workers` requests at once. Results are placed in input order. Gate-and-reserve
    is one step under one lock (ledger plus every in-flight estimate). A reply's ledger row is appended in the same
    locked step that releases its reservation, so a reply that lands after a stop is still counted. `on_batch` runs
    under that lock. A 429 pauses every worker for its wait. Any stop halts every worker: no send starts after it."""
    sleep = time.sleep if sleep is None else sleep
    state = {"tokens": 0, "bge": 0, "requests": 0, "retries": 0, "splits": 0}
    lock = threading.Lock()
    resume = threading.Condition(lock)
    shared = {"in_flight": 0, "stop": None, "next": 0, "pauses": 0}
    results = [None] * len(bodies)

    def gate(est):
        with lock:
            while shared["pauses"] and shared["stop"] is None:
                resume.wait()
            if shared["stop"] is not None:
                raise _Halt()
            ledger_gate(ledger, est, build, shared["in_flight"])
            shared["in_flight"] += est

    def one(body, i):
        texts = body["input"]
        est = sum(count(t) for t in texts)
        k = 0
        while True:
            gate(est)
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
                            vecs, tokens = _check_reply(text, len(texts))
                        except ValueError as err:
                            label = type(err).__name__
                        else:
                            with lock:
                                settled = True
                                shared["in_flight"] -= est
                                ledger_append(ledger, build, tokens, "usage")
                                state["tokens"] += tokens
                                state["bge"] += est
                                state["requests"] += 1
                                if on_batch is not None and shared["stop"] is None:
                                    on_batch(body, vecs, dict(state))
                                projection = state["tokens"] / state["bge"] * voyage_estimate if state["bge"] else 0
                            if projection > BUILD_BUDGET:
                                raise Blocked(f"voyage budget-projection {projection:.0f} > {BUILD_BUDGET} after "
                                              f"batch {i}")
                            return vecs
                    else:
                        detail = _detail(text).lower()
                        if status == 401 or (status == 403 and "quota" not in detail):
                            raise Blocked(f"voyage auth status={status} batch={i}")
                        if status == 402 or (status in (403, 429) and "quota" in detail):
                            raise Blocked(f"voyage quota batch={i} tokens={ledger_total(ledger, build)} "
                                          f"status={status}")
                        if status == 400 and "token" in detail:
                            if len(texts) == 1:
                                raise Blocked(f"voyage 400 token-limit on 1 text batch={i}")
                            with lock:
                                settled = True
                                shared["in_flight"] -= est
                                state["splits"] += 1
                            half = len(texts) // 2
                            _say(f"VOYAGE split batch={i} texts={len(texts)} -> {half}+{len(texts) - half}")
                            return one(dict(body, input=texts[:half]), i) + one(dict(body, input=texts[half:]), i)
                        if status == 429 or 500 <= status <= 599:
                            label = str(status)
                            if status == 429:  # owner go 2026-11-26 (Q2): the server's `detail` text only, one line
                                said = re.sub(r"(?i)bearer\s+\S+", "Bearer [redacted]", _detail(text))[:300]
                                _say(f"VOYAGE 429 detail={json.dumps(said)} batch={i} texts={len(texts)}")
                        else:
                            raise Blocked(f"voyage {status} batch={i}")
                with lock:
                    settled = True
                    shared["in_flight"] -= est
                    ledger_append(ledger, build, est, "failed-estimate")
            finally:
                if not settled:
                    with lock:
                        shared["in_flight"] -= est
            if k >= RETRIES:
                raise Blocked(f"voyage {label} batch={i} retries={k}")
            k += 1
            with lock:
                state["retries"] += 1
            _say(f"VOYAGE retry batch={i} reason={label} texts={len(texts)} wait={2 ** k}")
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
                results[n] = one(bodies[n], n + 1)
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
    out = []
    for vecs in results:
        out += vecs
    return out, {"total_tokens": state["tokens"], "requests": state["requests"], "retries": state["retries"]}


# --- seam K: key handling --------------------------------------------------------------------------------------------

def _auth_header(key_path):
    """The one place the key is read: from its file, at request time; never printed, logged or returned elsewhere."""
    with open(key_path, encoding="utf-8") as fh:
        return {"Authorization": "Bearer " + fh.read().strip()}


def make_send(key_path, opener=None):
    """send(body) -> (status, text) over urllib.request only. Errors are re-raised as their own class with no
    message, so no header, URL or reply text can reach a log or a stop line."""
    if opener is None:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({})).open

    def send(body):
        try:
            request = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode("utf-8"), method="POST",
                                             headers=dict(_auth_header(key_path),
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


# --- seam N: network guard -------------------------------------------------------------------------------------------

def net_guard(step):
    """(host, port) -> "ok" or raise: only `smoke` and `embed` may reach ai.mongodb.com:443; every other step, no host."""
    def guard(host, port):
        if step in ("smoke", "embed") and host == HOST and port == PORT:
            return "ok"
        raise Blocked(f"network {step} refuses {host}:{port}")
    return guard


_NET = {"calls": 0, "refused": []}


def _install_net(step):
    """Rule 6 in this process. `smoke` and `embed`: an audit hook over name lookups and connects, through
    net_guard(step); a connect is allowed only to an address the guarded lookup of ai.mongodb.com:443 returned.
    `precheck`, `judge`, `report`: H's socket guard (R.no_network). `parity`, `build`, `score`: E.start installs it."""
    if step not in ("smoke", "embed"):
        if step in ("precheck", "judge", "report", "repeat-check"):
            import retrieval as R
            R.no_network()
        return
    import socket
    guard, allowed, real = net_guard(step), set(), socket.getaddrinfo

    def lookup(host, port, *args, **kwargs):
        guard(host.decode() if isinstance(host, bytes) else host, port)
        res = real(host, port, *args, **kwargs)
        for row in res:
            allowed.add((row[4][0], port))
        return res
    socket.getaddrinfo = lookup

    def hook(event, args):
        if event == "socket.getaddrinfo":
            host = args[0].decode() if isinstance(args[0], bytes) else args[0]
            try:
                guard(host, args[1])
            except Blocked:
                _NET["refused"].append(f"{event} {host}:{args[1]}")
                raise
        elif event == "socket.gethostbyname":
            _NET["refused"].append(f"{event} {args[0]}")
            raise Blocked(f"network {step} refuses gethostbyname {args[0]}")
        elif event == "socket.connect":
            addr = args[1]
            if not (isinstance(addr, tuple) and (addr[0], addr[1]) in allowed):
                _NET["refused"].append(f"{event} {addr}")
                raise Blocked(f"network {step} refuses connect {addr}")
            _NET["calls"] += 1
    sys.addaudithook(hook)


# --- seam X: cache -----------------------------------------------------------------------------------------------------

def cache_key(model, input_type, dims, dtype, truncation, text):
    return _sha_bytes(f"{model}|{input_type}|{dims}|{dtype}|{bool(truncation)}|{text}".encode("utf-8"))


def cache_append(path, kind, texts, vecs):
    """Rule 7a: one line per text (key, base64 float32 little-endian vector, its sha256), fsync per call."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    lines = []
    for t, v in zip(texts, vecs):
        raw = struct.pack(f"<{len(v)}f", *[float(x) for x in v])
        lines.append(json.dumps({"k": cache_key(MODEL, kind, DIMS, DTYPE, True, t),
                                 "v": base64.b64encode(raw).decode(), "s": _sha_bytes(raw)}) + "\n")
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("".join(lines))
        fh.flush()
        os.fsync(fh.fileno())


def cache_load(path):
    """(hits {key: vector}, skipped_torn, skipped_badsha): a line that does not decode is torn; a line whose vector
    bytes do not hash to its sha256 is bad-sha. Both are skipped and counted."""
    hits, torn, badsha = {}, 0, 0
    if not os.path.exists(path):
        return hits, torn, badsha
    with open(path, encoding="utf-8") as fh:
        rows = fh.read().splitlines()
    for line in rows:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            key, raw, sha = row["k"], base64.b64decode(row["v"], validate=True), row["s"]
            if not isinstance(key, str) or not isinstance(sha, str) or len(raw) % 4:
                raise ValueError("shape")
        except (ValueError, KeyError, TypeError):
            torn += 1
            continue
        if _sha_bytes(raw) != sha:
            badsha += 1
            continue
        hits[key] = list(struct.unpack(f"<{len(raw) // 4}f", raw))
    return hits, torn, badsha


def canary_check(cached, fresh):
    """Max abs difference over the canary texts; over 1e-5 (or a shape change) is `BLOCKED cache-drift`."""
    if len(cached) != len(fresh) or any(len(a) != len(b) for a, b in zip(cached, fresh)):
        raise Blocked("cache-drift canary shape differs")
    diff = max((abs(float(x) - float(y)) for a, b in zip(cached, fresh) for x, y in zip(a, b)), default=0.0)
    if diff > VEC_TOL:
        raise Blocked(f"cache-drift canary max-diff {diff:.3g} > {VEC_TOL}")
    return diff


# --- seam C: the run-2 repeat check (LANE-V1-FAST.md change 3) ------------------------------------------------------

def _cosines(a, b):
    """Row cosines by the fixed formula: both stored rows cast to float64, then dot / (norm x norm) in float64."""
    import numpy as np
    a = np.asarray(a, dtype=np.float32).astype(np.float64)
    b = np.asarray(b, dtype=np.float32).astype(np.float64)
    return np.einsum("ij,ij->i", a, b) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)), np.abs(a - b)


def repeat_vectors(v1, v2, q1, q2):
    """3(a): print `NOISE pieces|questions max-diff <x> min-cos <c> over1e-4 <k>/<n>` (information); 3(b): STOP
    `api-noise vectors` if any piece or question vector has cosine under 0.999 against run 1 (a wrong order or a
    wrong model, not noise). Question ids and question sha256 values must be equal."""
    import numpy as np
    one, two = np.asarray(v1, dtype=np.float32), np.asarray(v2, dtype=np.float32)
    if one.shape != two.shape:
        raise Blocked(f"api-noise vectors shape run 1 {one.shape} run 2 {two.shape}")
    ids = sorted(q1)
    if ids != sorted(q2) or any(q1[k]["question_sha256"] != q2[k]["question_sha256"] for k in ids):
        raise Blocked("api-noise vectors question ids or question sha256 differ from run 1")
    out, under = {}, {}
    for kind, a, b in (("pieces", one, two), ("questions", [q1[k]["vector"] for k in ids],
                                               [q2[k]["vector"] for k in ids])):
        cos, diff = _cosines(a, b)
        n = len(cos)
        maxd = float(diff.max()) if n else 0.0
        mincos = float(cos.min()) if n else 1.0
        over = int((diff.max(axis=1) > NOISE_INFO).sum()) if n else 0
        _say(f"NOISE {kind} max-diff {maxd:.6g} min-cos {mincos!r} over1e-4 {over}/{n}")
        out[kind] = {"max_diff": maxd, "min_cos": mincos, "over_1e-4": over, "n": n}
        under[kind] = int((~(cos >= COS_FLOOR)).sum())
    if any(under.values()):
        raise Blocked(f"api-noise vectors under cosine {COS_FLOOR}: pieces {under['pieces']} questions "
                      f"{under['questions']} (min pieces {out['pieces']['min_cos']!r} questions "
                      f"{out['questions']['min_cos']!r})")
    return out


def _collapse():
    """fixplan/collapse.py `collapse_top` (score_r10.py:150 uses it through rescore), loaded read only by path."""
    path = os.path.join(FIXPLAN, "collapse.py")
    spec = importlib.util.spec_from_file_location("v1_collapse", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.collapse_top


def _id_scores(name, q, row):
    """{piece id: score}: `scores` is stored aligned to `fused` (voyage_v1.py `_score`), never to `ranked`."""
    fused, scores = row.get("fused"), row.get("scores")
    if not isinstance(fused, list) or not isinstance(scores, list) or len(fused) != len(scores):
        raise Blocked(f"api-noise {name} {q}: fused and scores are not aligned lists")
    return {i: float(x) for i, x in zip(fused, scores)}


def top5_check(name, one, two, by_id):
    """3(c), round-4 near-tie rule (LANE-V1-FAST.md change 3(c)). `one`, `two`: {id: {fused, ranked, scores, hit5}};
    `by_id`: id -> piece. drift = the largest |run-2 score - run-1 score| over every (question, id) in both runs'
    collapsed top 10 of the set. (c1) a question passes on order if its run-2 collapsed top 5 equals run 1's, or
    every pair of ids that swapped places has a run-1 gap < drift (strict); (c2) a hit5 change passes only if the
    run-1 collapsed 5th and 6th scores are closer than drift; (c3) else STOP `api-noise <set> <k> questions`, each
    listed with its gap and drift. Returns {questions, level, drift, near_tie_swaps, near_tie_flips}."""
    collapse = _collapse()
    if sorted(one) != sorted(two):
        raise Blocked(f"api-noise {name} question ids differ between run 1 and run 2")

    def kept(row):
        return [p["id"] for p in collapse([by_id[i] for i in row["ranked"]], len(row["ranked"]))]
    seen, drift = {}, 0.0
    for q in sorted(one):
        s1, s2, c1, c2 = _id_scores(name, q, one[q]), _id_scores(name, q, two[q]), kept(one[q]), kept(two[q])
        seen[q] = (s1, c1, c2)
        for i in set(c1[:10]) & set(c2[:10]):
            if i not in s1 or i not in s2:
                raise Blocked(f"api-noise {name} {q}: ranked id {i} has no score")
            drift = max(drift, abs(s2[i] - s1[i]))
    inf = float("inf")
    swaps, flips, bad = [], [], []
    for q in sorted(one):
        s1, c1, c2 = seen[q]
        t1, t2 = c1[:5], c2[:5]
        if t1 != t2:
            p1, p2 = {i: k for k, i in enumerate(c1)}, {i: k for k, i in enumerate(c2)}
            union = list(dict.fromkeys(t1 + t2))
            for x in range(len(union)):
                for y in range(x + 1, len(union)):
                    a, b = union[x], union[y]
                    a1, b1, a2, b2 = p1.get(a, inf), p1.get(b, inf), p2.get(a, inf), p2.get(b, inf)
                    if not ((a1 < b1 and a2 > b2) or (a1 > b1 and a2 < b2)):
                        continue
                    hi, lo = (a, b) if a1 < b1 else (b, a)
                    gap = abs(s1[a] - s1[b]) if a in s1 and b in s1 else inf
                    entry = {"question": q, "ids": [hi, lo], "gap": gap}
                    (swaps if gap < drift else bad).append(dict(entry, check="order"))
        if one[q]["hit5"] != two[q]["hit5"]:
            gap = abs(s1[c1[4]] - s1[c1[5]]) if len(c1) >= 6 else inf
            entry = {"question": q, "ids": c1[4:6], "gap": gap, "check": "hit5"}
            (flips if gap < drift else bad).append(entry)
    if bad:
        qs = sorted({e["question"] for e in bad})
        raise Blocked(f"api-noise {name} {len(qs)} questions " + "; ".join(
            f"{e['question']} {e['check']} {'/'.join(e['ids'])} gap {e['gap']:.6g} drift {drift:.6g}" for e in bad))
    tops = {q: (seen[q][1][:5], seen[q][2][:5]) for q in one}
    held = [all(a == b for a, b in tops.values()), all(set(a) == set(b) for a, b in tops.values()),
            all(one[q]["hit5"] == two[q]["hit5"] for q in one),
            sum(bool(one[q]["hit5"]) for q in one) == sum(bool(two[q]["hit5"]) for q in one)]
    level = LEVELS[held.index(True)] if True in held else LEVELS[-1]
    return {"questions": len(one), "level": level, "drift": drift, "near_tie_swaps": swaps, "near_tie_flips": flips}


def repeat_pass(run, name, by_id):
    """3(c) for one set after `score --n 2`: run-1 and run-2 result.json through top5_check; print
    `REPEAT <set> level <L> drift <d> near-tie-swaps <k> near-tie-flips <m>`; only on a pass write
    run-2/<set>/repeat-pass.json (level, drift, near-tie lists, both result sha256). No other code writes it."""
    rels = {n: f"run-{n}/{name}/result.json" for n in (1, 2)}
    shas = {rel: _sha_file(os.path.join(run, rel)) for rel in rels.values()}
    one, two = (_json(os.path.join(run, rels[n]))["questions"] for n in (1, 2))
    got = top5_check(name, one, two, by_id)
    _say(f"REPEAT {name} level {got['level']} drift {got['drift']:.6g} near-tie-swaps {len(got['near_tie_swaps'])} "
         f"near-tie-flips {len(got['near_tie_flips'])}")
    doc = dict(got, set=name, repeat_pass=True, result_sha256=shas)
    _say(f"WROTE run-2/{name}/repeat-pass.json sha256 "
         f"{_publish(os.path.join(run, 'run-2', name, 'repeat-pass.json'), doc)}")
    return got


REPEAT_VECTORS = ("run-1/index/vectors.npy", "run-1/index/query-vectors.json", "run-2/index/vectors.npy",
                  "run-2/index/query-vectors.json")


def _repeat_vectors_gate(run):
    """`score --n 2` reads run-2 vectors only after `repeat-check` passed on these very files."""
    path = os.path.join(run, "run-2", "index", "repeat-vectors.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"repeat-vectors run-2 - no readable {path} ({type(err).__name__}): run repeat-check --n 2 "
                      f"first")
    shas = doc.get("vectors_sha256") if isinstance(doc, dict) else None
    if doc.get("repeat_vectors_pass") is not True or not isinstance(shas, dict) or set(shas) != set(REPEAT_VECTORS):
        raise Blocked(f"repeat-vectors run-2 - {path} does not say repeat_vectors_pass: true for the 4 vector files")
    for rel, want in shas.items():
        if _sha_file(os.path.join(run, rel)) != want:
            raise Blocked(f"repeat-vectors run-2 - {rel} differs from {path}")
    return doc


# --- seam D: replay (LANE-V1-FAST.md change 4) ---------------------------------------------------------------------

def replay_compare(name, one, replay):
    """Byte-equality of the judged fields of each question (fused, ranked, scores, first_hit_rank, hit5) and of
    `totals`, between run 1's result.json and the replay's; else STOP `replay <set>`."""
    a, b = one.get("questions") or {}, replay.get("questions") or {}
    if sorted(a) != sorted(b):
        raise Blocked(f"replay {name} question ids differ")
    bad = sorted({f"{q}.{f}" for q in a for f in JUDGED if json.dumps(a[q].get(f)) != json.dumps(b[q].get(f))})
    if json.dumps(one.get("totals"), sort_keys=True) != json.dumps(replay.get("totals"), sort_keys=True):
        bad.append("totals")
    if bad:
        raise Blocked(f"replay {name} {len(bad)} fields differ from run 1: {bad[:10]}")
    return len(a)


def _rows_core(S, records, found, scores, ranked):
    """{id: {fused, ranked, scores, first_hit_rank, hit5}} as result.json holds them."""
    out = {}
    for q in records:
        qid = q["id"]
        hit5, rank = S.score_row(ranked[qid], q)
        out[qid] = {"hit5": hit5, "first_hit_rank": rank, "fused": [e["id"] for e in found["fused"][qid]],
                    "ranked": [e["id"] for e in ranked[qid]], "scores": [float(x) for x in scores[qid]]}
    return out


def replay_question(pieces, piece_lookup, record, meta, cache_dir, query_lookup):
    """One question re-scored from stored vectors into a fresh jina cache in `cache_dir` (score_r10._score, the
    path `score` uses), returning the judged fields of its result row."""
    S = _score_r10()
    ix = S._load("index")
    _count, offsets = ix._tools()
    ctx = {"E": ix.C.E, "pieces": pieces, "piece_embed": piece_lookup, "offsets": offsets, "meta": meta}
    with _patched(S, query_lookup):
        _qvec, found, scores, ranked, _facts = S._score(ctx, [record], cache_dir, S.DEPTH)
    return _rows_core(S, [record], found, scores, ranked)[record["id"]]


def _pass_doc(run, kind, name):
    """The pass file of check 3(c) (`repeat`) or of the replay (`replay`) for a set, checked against the live sha256
    of every result file it names; else STOP `repeat-pass <set>` or `replay <set>`."""
    folder, flag, word = {"repeat": ("run-2", "repeat_pass", "repeat-pass"),
                          "replay": ("replay-1", "replay_pass", "replay")}[kind]
    path = os.path.join(run, folder, name, f"{kind}-pass.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"{word} {name} - no readable {path} ({type(err).__name__})")
    need = {f"run-1/{name}/result.json", f"{folder}/{name}/result.json"}
    shas = doc.get("result_sha256") if isinstance(doc, dict) else None
    if doc.get(flag) is not True or not isinstance(shas, dict) or not need <= set(shas):
        raise Blocked(f"{word} {name} - {path} does not say {flag}: true for both result files")
    for rel, want in shas.items():
        file = os.path.join(run, rel)
        if not os.path.isfile(file) or _sha_file(file) != want:
            raise Blocked(f"{word} {name} - {rel} differs from {path}")
    return doc


# --- seam E: one question end to end ---------------------------------------------------------------------------------

def vector_lookup(texts, vectors):
    row = {t: i for i, t in enumerate(texts)}

    def lookup(batch):  # a text outside texts raises KeyError, never embeds
        return [[float(x) for x in vectors[row[t]]] for t in batch]
    return lookup


def query_lookup(doc):
    """question text -> its Voyage vector, keyed by the question's sha256 (query-vectors.json); unknown -> KeyError."""
    by_sha = {}
    for qid, row in doc.items():
        by_sha[row["question_sha256"]] = row["vector"]

    def lookup(question):
        return by_sha[_sha_bytes(question.encode("utf-8"))]
    return lookup


def _patched(S, qlookup):
    """The one change for questions: score_r10.question_vectors patched inside a `with` block only (LANE-V1.md:49)."""
    if qlookup is None:
        return contextlib.nullcontext()
    return mock.patch.object(S, "question_vectors", lambda records: [list(qlookup(r["question"])) for r in records])


def one_question(pieces, piece_lookup, record, meta, cache_dir=None, saved_scores=None, query_lookup=None):
    """One question: score_r10's query path (patched to the Voyage lookup when `query_lookup` is given), E.search
    (legs, fusion, cut), then jina into a new cache in `cache_dir` (score_r10._score), or H's saved scores ranked
    through gte_e.rank_question; then score_row."""
    S = _score_r10()
    ix = S._load("index")
    E = ix.C.E
    _count, offsets = ix._tools()
    qid = record["id"]
    with _patched(S, query_lookup):
        if cache_dir is None:
            qv = S.question_vectors([record])
            qvec = {record["question"]: qv[0]}
            found = E.search(pieces, [record], piece_lookup, qvec.__getitem__, offsets)
            fused = found["fused"][qid]
            ptexts = [found["texts"][e["id"]] for e in fused]
            ranked, hit5, rank = _gte_e().rank_question(record, fused, ptexts, saved_scores)
            scores = [float(s) for s in saved_scores]
        else:
            ctx = {"E": E, "pieces": pieces, "piece_embed": piece_lookup, "offsets": offsets, "meta": meta}
            qvec, found, sc, rk, _facts = S._score(ctx, [record], cache_dir, S.DEPTH)
            fused, ranked, scores = found["fused"][qid], rk[qid], sc[qid]
            hit5, rank = S.score_row(ranked, record)
    return {"fused": fused, "ranked": ranked, "hit5": hit5, "first_hit_rank": rank, "legs": found["legs"][qid],
            "qvec": qvec[record["question"]], "scores": scores}


# --- seam V: verdict with H as the base; part 3 with V1's own bars ----------------------------------------------------

def verdict_dev(rows, run1, run2):
    """Parts 1, 2, 4, 5 on dev rows {id: {language, h_hit5, v_hit5}} through gte_e.verdict (its n_hit5 column holds
    H's hit5, its gte_hit5 column V1's), flips through score_r10.flips on the run-1 and run-2 rows."""
    G = _gte_e()
    if sorted(rows) != sorted(run1) or any(rows[q]["v_hit5"] != run1[q]["hit5"] for q in rows):
        raise Blocked("rows: V1's hit5 differs from the run-1 rows")
    flips = G.flip_ids(run1, run2)
    v = G.verdict({q: {"language": r["language"], "n_hit5": r["h_hit5"], "gte_hit5": r["v_hit5"]}
                   for q, r in rows.items()}, flips)
    f, l = v["part1"]["fixes"], v["part1"]["losses"]
    v["power"] = "underpowered" if not v["part1"]["holds"] and f + l < 5 else None
    if v["power"]:
        v["text"] += f"\npower: underpowered (counted fixes {f} + losses {l} < 5; information only)"
    return v


def part3(totals):
    """Held-out >= 22/32, GitHub >= 22/33, r10 >= 28/40 (H's numbers; ties pass); a wrong count stops."""
    for s in UNSEEN:
        if totals[s][1] != WANT[s]:
            raise Blocked(f"count {s} {totals[s][1]} != {WANT[s]}")
    each = {s: totals[s][0] >= BARS_V1[s] for s in UNSEEN}
    holds = all(each.values())
    text = (f"part 3: {'holds' if holds else 'fails'} (one look: "
            + ", ".join(f"{s} {totals[s][0]}/{totals[s][1]} bar {BARS_V1[s]}" for s in UNSEEN) + "; ties pass)")
    return {"holds": holds, "sets": each, "totals": {s: list(totals[s]) for s in UNSEEN}, "text": text}


def sign_table():
    import retrieval
    out = []
    for losses in range(6):
        f = losses + 1
        while not retrieval.sign_test(f, losses) < 0.05:
            f += 1
        out.append(f)
    return out


# --- seam P: pin gate -----------------------------------------------------------------------------------------------

def pin_gate(live, pinned=None):
    """H's pins (embed, tokenizer, keyword and fusion, cap) through header_h.pin_gate, then the Voyage settings
    literals, live and as pinned at parity."""
    H = _header_h()
    try:
        H.pin_gate(live)
    except H.Blocked as err:
        raise Blocked(str(err)) from None
    if live.get("voyage") != VOYAGE_PIN:
        raise Blocked(f"pin voyage settings differ: {json.dumps(live.get('voyage'), sort_keys=True)}")
    if pinned is not None and pinned != VOYAGE_PIN:
        raise Blocked(f"pin voyage settings pinned at parity differ: {json.dumps(pinned, sort_keys=True)}")
    return "ok"


# --- seam O: read-once gate ------------------------------------------------------------------------------------------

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
    if not isinstance(doc, dict) or doc.get("voyage_v1_sha256") != _me():
        raise Blocked(f"read-once {name}: dev-verdict.json was not written by this voyage_v1.py")
    if (doc.get("brief_sha256") != _sha_file(BRIEF) or doc.get("base_sha256") != _sha_file(BASE_BRIEF)
            or doc.get("ruling_sha256") != _sha_file(RULING)):
        raise Blocked(f"read-once {name}: brief-changed (brief, base brief or ruling sha256 differs)")
    want = doc.get("result_sha256") or {}
    for rel in ["run-1/dev/result.json", "run-2/dev/result.json"] + sorted(
            set(want) - {"run-1/dev/result.json", "run-2/dev/result.json"}):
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


# --- step plumbing ---------------------------------------------------------------------------------------------------

def _stamp():
    doc = {"voyage_v1_sha256": _me(), "brief_sha256": _sha_file(BRIEF), "base_sha256": _sha_file(BASE_BRIEF),
           "ruling_sha256": _sha_file(RULING),
           "tests_sha256": {f: _sha_file(os.path.join(V1, f)) for f in ("test_voyage_v1.py", "test_voyage_v1_e2e.py",
                                                                         "test_voyage_v1_fast.py")}}
    _say(f"VOYAGE_V1 sha256 {doc['voyage_v1_sha256']}")
    _say(f"BRIEF sha256 {doc['brief_sha256']} BASE sha256 {doc['base_sha256']} RULING sha256 {doc['ruling_sha256']}")
    _say("TESTS sha256 " + " ".join(f"{k} {v}" for k, v in doc["tests_sha256"].items()))
    return doc


def _parity_gate(run):
    path = os.path.join(run, "parity", "parity-v1.json")
    try:
        doc = _json(path)
    except (OSError, ValueError) as err:
        raise Blocked(f"parity {path} missing or unreadable: {type(err).__name__}")
    if not isinstance(doc, dict) or doc.get("parity_ok") is not True:
        raise Blocked(f"parity {path} does not say parity_ok: true")
    for k, path_k in (("brief_sha256", BRIEF), ("base_sha256", BASE_BRIEF), ("ruling_sha256", RULING)):
        if doc.get(k) != _sha_file(path_k):
            raise Blocked(f"brief-changed {k} differs from parity-v1.json")
    if doc.get("voyage_v1_sha256") != _me():
        if RESUME_R4.get(os.path.basename(os.path.realpath(run))) != doc.get("voyage_v1_sha256"):
            raise Blocked("pin voyage_v1.py differs from the file that wrote parity-v1.json")
        _say(f"PIN voyage_v1.py resume: parity-v1.json by {doc['voyage_v1_sha256']}, live {_me()} "
             f"(LANE-V1-FAST.md R4-3, this folder only)")
    return doc


def _pins():
    H = _header_h()
    _say(f"PIN {os.path.join(R8, 'header_h.py')} {HEADER_H_SHA} ok")
    try:
        H._pins()
    except H.Blocked as err:
        raise Blocked(str(err)) from None
    return H


def _manifest_r9(path):
    doc = _json(path)
    folder = os.path.dirname(os.path.abspath(path))
    for name, want in sorted(doc["files"].items()):
        if _sha_file(os.path.join(folder, name)) != want:
            raise Blocked(f"manifest-r9 {name} sha256 differs")
    return doc


def _records_light(a, S):
    """The 205 scored records (dev 100, held-out 32, GitHub 33, r10 40) without E.start, through header_h._records."""
    import retrieval as R
    H = _header_h()
    repos = sorted(_manifest_r9(a.manifest_r9)["units"])
    try:
        _every, scored = H._records({"S": S, "R": R, "repos": repos}, a)
    except H.Blocked as err:
        raise Blocked(str(err)) from None
    for s in SETS:
        if len(scored[s]) != WANT[s]:
            raise Blocked(f"count {s} {len(scored[s])} != {WANT[s]}")
    return scored


def _model_setup(a, H):
    """check_source, brief pin, score_r10._setup (E.start: socket guard, pins, settings; N's 21190 pieces), pin gate
    (with the Voyage settings pinned at parity when given), then H's pieces through header_h's own header step."""
    S = _score_r10()
    S.check_source(a.source)
    stamp = _stamp()
    ctx = S._setup(a)
    E, R = ctx["E"], ctx["R"]
    import rerank as RR
    live = {"embed": ctx["meta"]["settings"]["embed"], "tokenizer_sha256": _sha_file(R.TOKENIZER),
            "RRF_K": R.RRF_K, "RRF_PER_LEG": R.RRF_PER_LEG, "DEPTH": RR.DEPTH, "LEG_DEPTH": E.W.LEG_DEPTH,
            "LIMIT": R.LIMIT, "cap": H.CAP, "bm25_sha256": _sha_file(os.path.join(SHARED, "bm25.py")),
            "voyage": dict(VOYAGE_PIN)}
    pinned = None
    ppath = os.path.join(a.run, "parity", "parity-v1.json")
    if os.path.isfile(ppath):
        pinned = _json(ppath).get("voyage")
    _say(f"PIN-GATE {pin_gate(live, pinned=pinned)} "
         + json.dumps({k: v for k, v in live.items() if k != "embed"}, sort_keys=True))
    ctx["meta"]["lane_code"] = dict(ctx["meta"].get("lane_code", {}), voyage_v1=stamp)
    ctx["S"], ctx["ix"], ctx["stamp"] = S, S._load("index"), stamp
    out, _logs, _before = H._apply(ctx, "a", H._lines_cache(ctx["ix"], R))
    pieces = [dict(p, id=R.fixed_chunk_id(p["repo"], p)) for p in out]
    with open(os.path.join(H_RUN, "run-1", "index", "pieces.json"), "rb") as fh:
        if fh.read() != json.dumps(pieces).encode():
            raise Blocked("pieces: header_h's re-derived list differs from H's run-1/index/pieces.json")
    texts = list(dict.fromkeys(p["text"] for p in out))
    with open(os.path.join(H_RUN, "run-1", "index", "texts.json"), "rb") as fh:
        if fh.read() != json.dumps(texts).encode():
            raise Blocked("texts: V1's text list differs from H's run-1/index/texts.json")
    _say(f"PIECES {len(pieces)} = H run-1/index/pieces.json (byte-equal); TEXTS {len(texts)} = H texts.json")
    h_pieces = _json(os.path.join(H_RUN, "run-1", "index", "pieces.json"))
    same = sum(R.read_end_line(p, ctx["offsets"]) == R.read_end_line(q, ctx["offsets"]) for p, q in zip(out, h_pieces))
    _say(f"READ-END same-as-H {same}/{len(h_pieces)}")
    if same != len(h_pieces) or len(out) != H_PIECES:
        raise Blocked(f"read-end {same}/{len(h_pieces)}")
    ctx["v_pieces"], ctx["v_texts"], ctx["h_pieces"] = out, texts, h_pieces
    return ctx


def _h_cache(path, live):
    """H's jina cache read as plain JSON lines (never ScoreCache): {q key: {slot: (text sha256, score)}}."""
    with open(path, encoding="utf-8") as fh:
        rows = fh.read().splitlines()
    try:
        head = json.loads(rows[0])
    except (IndexError, ValueError):
        raise Blocked(f"parity jina-settings {path}: no header line")
    if head.get("settings") != live:
        raise Blocked(f"parity jina-settings {path}")
    out = {}
    for n, line in enumerate(rows[1:], start=2):
        try:
            row = json.loads(line)
            out.setdefault(row["q"], {})[int(row["id"])] = (row["h"], float(row["s"]))
        except (ValueError, KeyError, TypeError):
            raise Blocked(f"parity cache-line {n} of {path}")
    return out


def _jina_key(cfg, question, ptexts):
    raw = json.dumps([cfg["model"], cfg["revision"], "rerank", "", question, ptexts])
    return _sha_bytes(raw.encode())


def _gold50(found, q, RS):
    by_id = {c["id"]: c for idx in found["indexes"].values() for c in idx.chunks}
    return int(any(RS.span_hit(by_id[i], q) for i, _ in found["legs"][q["id"]]["vector"]))


def _texts_check(h):
    path = os.path.join(h, "run-1", "index", "texts.json")
    got = _sha_file(path)
    man = _json(os.path.join(h, "run-1", "index", "manifest.json"))["files"]["texts.json"]
    texts = _json(path)
    if got != H_TEXTS_SHA or man != H_TEXTS_SHA or len(texts) != H_TEXTS:
        raise Blocked(f"precheck input-sha {got} manifest {man} texts {len(texts)}")
    _say("EMBED input-sha same-as-H " + got)
    return texts


def _targets(run):
    return [os.path.join(run, f"run-{n}", "index", f) for n in (1, 2) for f in WRITE_ONCE_EMBED + WRITE_ONCE_BUILD]


def _retrieval():
    import retrieval
    return retrieval


def _network_line(R=None):
    calls = len(R.NETWORK_CALLS) if R is not None else 0
    _say(f"NETWORK calls={calls + len(_NET['refused'])}")


# --- steps -------------------------------------------------------------------------------------------------------------

def _parity(a):
    import numpy as np
    folder = os.path.join(a.run, "parity")
    if os.path.lexists(folder):
        raise Blocked(f"store-exists {folder}: parity runs once per run folder")
    H = _pins()
    _install_net("parity")
    ctx = _model_setup(a, H)
    S, R, E, RS = ctx["S"], ctx["R"], ctx["E"], ctx["RS"]
    _every, scored = H._records(ctx, a)
    records = [q for s in SETS for q in scored[s]]
    set_of = {q["id"]: s for s in SETS for q in scored[s]}
    if [len(scored[s]) for s in SETS] != [WANT[s] for s in SETS]:
        raise Blocked(f"count parity records {[len(scored[s]) for s in SETS]}")
    hvec = np.load(os.path.join(H_RUN, "run-1", "index", "vectors.npy"))
    lookup = vector_lookup(ctx["v_texts"], hvec)
    qv = S.question_vectors(records)  # change off: bge, fresh
    qvec = {r["question"]: v for r, v in zip(records, qv)}
    found = E.search(ctx["v_pieces"], records, lookup, qvec.__getitem__, ctx["offsets"])
    jcfg = ctx["meta"]["settings"]["jina"]
    G = _gte_e()
    c = {k: [0, 0] for k in ("fused", "keys", "scores", "ranked", "hits")}
    rows, totals = {}, {s: [0, 0] for s in SETS}
    for s in SETS:
        hres = _json(os.path.join(H_RUN, "run-1", s, "result.json"))["questions"]
        cache = _h_cache(os.path.join(H_RUN, "run-1", s, "jina-cache.jsonl"), jcfg)
        for q in scored[s]:
            qid, h = q["id"], hres[q["id"]]
            fused = found["fused"][qid]
            ptexts = [found["texts"][e["id"]] for e in fused]
            for k in c:
                c[k][1] += 1
            c["fused"][0] += [e["id"] for e in fused] == h["fused"]
            slots = cache.get(_jina_key(jcfg, q["question"], ptexts))
            c["keys"][0] += slots is not None
            saved = [slots[i][1] for i in range(len(ptexts))] if slots and len(slots) == len(ptexts) else h["scores"]
            c["scores"][0] += max((abs(x - y) for x, y in zip(saved, h["scores"])), default=0.0) <= SCORE_TOL
            ranked, hit5, rank = G.rank_question(q, fused, ptexts, saved)
            c["ranked"][0] += [e["id"] for e in ranked] == h["ranked"]
            c["hits"][0] += hit5 == h["hit5"] and rank == h["first_hit_rank"]
            totals[s][0] += hit5
            totals[s][1] += 1
            rows[qid] = {"set": s, "repo": q["repo"], "language": q["language"], "hit5": hit5,
                         "first_hit_rank": rank, "h_fused": h["fused"],
                         "h_vec_leg": [i for i, _ in found["legs"][qid]["vector"]],
                         "h_vec_gold50": _gold50(found, q, RS)}
    for k, (got, n) in c.items():
        _say(f"PARITY {k} {got}/{n}")
    _say("PARITY totals " + " ".join(f"{s} {t[0]}/{t[1]}" for s, t in totals.items()))
    ok = all(got == n == 205 for got, n in c.values()) and totals == H_TOTALS and len(set_of) == 205
    os.makedirs(folder)
    meta = E.finish(ctx["meta"])
    doc = dict(ctx["stamp"], parity_ok=ok, checks=c, totals=totals, questions=rows, voyage=dict(VOYAGE_PIN),
               read_end=[H_PIECES, H_PIECES], meta=meta)
    _say(f"PARITY parity_ok {ok} parity-v1.json sha256 {_publish(os.path.join(folder, 'parity-v1.json'), doc)}")
    _network_line(R)
    if not ok:
        raise Blocked("parity-miss: see the PARITY lines; nothing is adjusted")
    return 0


def _precheck(a):
    _pins()
    _install_net("precheck")
    _stamp()
    texts = _texts_check(a.h)
    S = _score_r10()
    scored = _records_light(a, S)
    _say("QUESTIONS " + " ".join(f"{s} {len(scored[s])}" for s in SETS) + f" total {sum(map(len, scored.values()))}")
    there = [p for p in _targets(a.run) if os.path.lexists(p)]
    if there:
        raise Blocked(f"precheck write-once targets exist: {there}")
    got = sign_table()
    _say(f"SIGN-TABLE losses 0..5 min-fixes {' '.join(map(str, got))} max-fixes {H_TOTALS['dev'][1] - H_TOTALS['dev'][0]}")
    if got != SIGN_TABLE:
        raise Blocked(f"precheck sign-table {got} != {SIGN_TABLE}")
    _say(f"PRECHECK ok texts {len(texts)}")
    _network_line(_retrieval())
    return 0


def _counter():
    S = _score_r10()
    return S._load("index")._tools()[0]


def _norms(vecs):
    import numpy as np
    arr = np.asarray(vecs, dtype=np.float64)
    norms = np.linalg.norm(arr, axis=1)
    if not np.all(np.isfinite(arr)) or not np.all(norms > 0):
        raise Blocked("norm zero or non-finite vector")
    return float(norms.min()), float(norms.max())


def _smoke(a):
    folder = os.path.join(a.run, "smoke")
    if os.path.lexists(folder):
        raise Blocked(f"store-exists {folder}: smoke runs once per run folder")
    _pins()
    _parity_gate(a.run)
    _install_net("smoke")
    _stamp()
    texts = _texts_check(a.h)
    count = _counter()
    first = batch_bodies(texts, INPUT_TYPES["pieces"], count)[0]
    bodies = [_body(SMOKE_DOCS, "document"), _body([SMOKE_QUERY], "query"), first]
    bodies = bodies + [dict(b) for b in bodies]
    est = sum(count(t) for b in bodies for t in b["input"])
    _say(f"VOYAGE estimate {est} (smoke, {len(bodies)} requests, first real batch {len(first['input'])} texts)")
    if est > SMOKE_CAP:
        raise Blocked(f"voyage smoke-cap estimate {est} > {SMOKE_CAP}")
    build = os.path.realpath(a.run) + "/smoke"
    vecs, usage = request_all(make_send(KEY_PATH), bodies, count, ledger_path(a.run), build, est, workers=WORKERS)
    half = len(vecs) // 2
    diff = max(abs(float(x) - float(y)) for u, v in zip(vecs[:half], vecs[half:]) for x, y in zip(u, v))
    lo, hi = _norms(vecs)
    _say(f"SMOKE repeat max-diff {diff:.3g}")
    _say(f"NORM min {lo:.6g} max {hi:.6g}")
    _say(f"VOYAGE tokens {usage['total_tokens']} requests {usage['requests']} retries {usage['retries']} "
         f"ledger {ledger_total(ledger_path(a.run))}")
    _say(f"NETWORK host={HOST} calls={_NET['calls']}")
    os.makedirs(folder)
    ok = diff <= VEC_TOL and usage["total_tokens"] <= SMOKE_CAP
    doc = {"smoke_ok": ok, "repeat_max_diff": diff, "norm": [lo, hi], "usage": usage, "estimate": est,
           "texts": len(vecs), "first_batch": len(first["input"]), "voyage": dict(VOYAGE_PIN)}
    _say(f"WROTE smoke/smoke.json sha256 {_publish(os.path.join(folder, 'smoke.json'), doc)}")
    if diff > VEC_TOL:
        raise Blocked(f"(nondeterminism) smoke repeat max-diff {diff:.3g}")
    if not ok:
        raise Blocked(f"voyage smoke tokens {usage['total_tokens']} > {SMOKE_CAP}")
    return 0


def _embed(a):
    import numpy as np
    index = os.path.join(a.run, f"run-{a.n}", "index")
    _pins()
    _parity_gate(a.run)
    smoke = os.path.join(a.run, "smoke", "smoke.json")
    if not os.path.isfile(smoke) or _json(smoke).get("smoke_ok") is not True:
        raise Blocked(f"smoke {smoke} missing or not smoke_ok")
    if a.n == "2" and not os.path.isfile(os.path.join(a.run, "run-1", "index", "voyage-usage.json")):
        raise Blocked("embed run-1 missing: embed --n 1 first")
    _install_net("embed")
    _stamp()
    texts = _texts_check(a.h)
    S = _score_r10()
    scored = _records_light(a, S)
    records = [q for s in SETS for q in scored[s]]
    count = _counter()
    plan = plan_bodies(texts, records, count)
    bodies = plan["document"] + plan["query"]
    counts = [count(t) for t in texts]
    est = sum(counts) + sum(count(r["question"]) for r in records)
    _say(f"VOYAGE estimate {est}")
    _say(f"VOYAGE truncated-estimate {sum(c > VOYAGE_CONTEXT for c in counts)}")
    _say(f"VOYAGE bodies document {len(plan['document'])} query {len(plan['query'])} texts {len(texts)} "
         f"questions {len(records)}")
    if any(os.path.lexists(os.path.join(index, f)) for f in WRITE_ONCE_EMBED):
        raise Blocked(f"store-exists {index}")
    os.makedirs(index, exist_ok=True)
    build = os.path.realpath(a.run) + f"/run-{a.n}"
    done = {"n": 0}

    def on_batch(body, vecs, state):
        if a.n == "1":
            cache_append(CACHE, body["input_type"], body["input"], vecs)
        done["n"] += 1
        _say(f"PROGRESS embedded={done['n']}/{len(bodies)} tokens={state['tokens']} ts={int(time.time())}")
    started = time.monotonic()
    vecs, usage = request_all(make_send(KEY_PATH), bodies, count, ledger_path(a.run), build, est, on_batch=on_batch,
                              workers=WORKERS)
    _say(f"EMBED wall {time.monotonic() - started:.1f} s workers {WORKERS} requests {usage['requests']}")
    if len(vecs) != len(texts) + len(records):
        raise Blocked(f"voyage response total {len(vecs)} != {len(texts) + len(records)}")
    doc_vecs = np.asarray(vecs[:len(texts)], dtype=np.float32)
    lo, hi = _norms(doc_vecs)
    qlo, qhi = _norms(vecs[len(texts):])
    _say(f"NORM min {lo:.6g} max {hi:.6g} (pieces) query min {qlo:.6g} max {qhi:.6g}")
    qdoc = {}
    for r, v in zip(records, vecs[len(texts):]):
        qdoc[r["id"]] = {"question_sha256": _sha_bytes(r["question"].encode("utf-8")),
                         "vector": [float(x) for x in np.asarray(v, dtype=np.float32)]}
    sha_v = _publish_npy(os.path.join(index, "vectors.npy"), doc_vecs)
    sha_q = _publish(os.path.join(index, "query-vectors.json"), qdoc)
    use = dict(usage, estimate=est, ledger=ledger_total(ledger_path(a.run)), build=build, cache_written=a.n == "1",
               sha256={"vectors.npy": sha_v, "query-vectors.json": sha_q}, texts=len(texts), questions=len(records))
    sha_u = _publish(os.path.join(index, "voyage-usage.json"), use)
    _say(f"WROTE run-{a.n}/index/vectors.npy sha256 {sha_v}")
    _say(f"WROTE run-{a.n}/index/query-vectors.json sha256 {sha_q}")
    _say(f"WROTE run-{a.n}/index/voyage-usage.json sha256 {sha_u}")
    _say(f"VOYAGE tokens {usage['total_tokens']} requests {usage['requests']} retries {usage['retries']} "
         f"ledger {use['ledger']}")
    _say(f"CACHE hit 0 miss {len(vecs)}" + (" (appended)" if a.n == "1" else " (run 2: cache not read or written)"))
    _say(f"NETWORK host={HOST} calls={_NET['calls']}")
    if a.n == "2":  # LANE-V1-FAST.md change 3(a)-(b): NOISE lines as information, cosine floor 0.9999 as the stop
        one = os.path.join(a.run, "run-1", "index")
        noise = repeat_vectors(np.load(os.path.join(one, "vectors.npy")), doc_vecs,
                               _json(os.path.join(one, "query-vectors.json")), qdoc)
        _say(f"REPEAT run2 vectors pass (cosine >= {COS_FLOOR}); run repeat-check --n 2, then score --n 2 (3(c)) "
             f"{json.dumps(noise, sort_keys=True)}")
    return 0


def _build(a):
    import numpy as np
    index = os.path.join(a.run, f"run-{a.n}", "index")
    H = _pins()
    _install_net("build")
    use_path = os.path.join(index, "voyage-usage.json")
    if not os.path.isfile(use_path):
        raise Blocked(f"build {use_path} missing: embed --n {a.n} first")
    use = _json(use_path)
    for name, want in use["sha256"].items():
        if _sha_file(os.path.join(index, name)) != want:
            raise Blocked(f"index-sha {name} differs from voyage-usage.json")
    ctx = _model_setup(a, H)
    R, E = ctx["R"], ctx["E"]
    vecs = np.load(os.path.join(index, "vectors.npy"))
    qdoc = _json(os.path.join(index, "query-vectors.json"))
    if vecs.shape != (len(ctx["v_texts"]), DIMS) or vecs.dtype != np.float32 or len(qdoc) != sum(WANT.values()):
        raise Blocked(f"index-align vectors {vecs.shape} {vecs.dtype} texts {len(ctx['v_texts'])} queries {len(qdoc)}")
    lo, hi = _norms(vecs)
    _say(f"NORM min {lo:.6g} max {hi:.6g}")
    pieces = [dict(p, id=R.fixed_chunk_id(p["repo"], p)) for p in ctx["v_pieces"]]
    files = {"pieces.json": E.publish(os.path.join(index, "pieces.json"), pieces),
             "texts.json": E.publish(os.path.join(index, "texts.json"), ctx["v_texts"])}
    if (files["pieces.json"], files["texts.json"]) != (H_PIECES_SHA, H_TEXTS_SHA):
        raise Blocked(f"pieces sha {files} differs from H's index")
    files.update({n: _sha_file(os.path.join(index, n)) for n in WRITE_ONCE_EMBED})
    for name, sha in files.items():
        _say(f"WROTE run-{a.n}/index/{name} sha256 {sha}" if name in ("pieces.json", "texts.json")
             else f"HASHED run-{a.n}/index/{name} sha256 {sha}")
    man = E.publish(os.path.join(index, "manifest.json"), dict(ctx["stamp"], files=files, voyage=dict(VOYAGE_PIN)))
    _say(f"WROTE run-{a.n}/index/manifest.json sha256 {man}")
    if a.n == "2":
        one = os.path.join(a.run, "run-1", "index")
        same = {n: _sha_file(os.path.join(one, n)) == files[n] for n in ("pieces.json", "texts.json")}
        _say(f"RUN-2 BUILD pieces.json equal {same['pieces.json']} texts.json equal {same['texts.json']}")
        if not all(same.values()):
            _say(f"BLOCKED (nondeterminism) build {same}")
            raise SystemExit(4)
    E.finish(ctx["meta"])
    _network_line(R)
    return 0


def _score(a, sets, replay=False):
    """`score --n <n>` into run-<n>/<set>/; with `replay`, run 1's own vectors re-scored into replay-1/<set>/ with a
    fresh jina cache (LANE-V1-FAST.md change 4). After run 2 is scored on a set, check 3(c) runs and, only when it
    passes, writes run-2/<set>/repeat-pass.json; after a replay, the byte-equality check writes replay-pass.json."""
    import numpy as np
    src = "1" if replay else a.n
    label = "replay-1" if replay else f"run-{a.n}"
    H = _pins()
    _install_net("replay" if replay else "score")
    ctx = _model_setup(a, H)
    S, R, E, RS = ctx["S"], ctx["R"], ctx["E"], ctx["RS"]
    _every, scored = H._records(ctx, a)
    index = os.path.join(a.run, f"run-{src}", "index")
    man = _json(os.path.join(index, "manifest.json"))
    for name, want in sorted(man["files"].items()):
        if _sha_file(os.path.join(index, name)) != want:
            raise Blocked(f"index-sha {name} differs from manifest.json")
    if man.get("voyage") != VOYAGE_PIN:
        raise Blocked("pin voyage settings in manifest.json differ")
    with open(os.path.join(index, "pieces.json"), "rb") as fh:
        if fh.read() != json.dumps([dict(p, id=R.fixed_chunk_id(p["repo"], p)) for p in ctx["v_pieces"]]).encode():
            raise Blocked("index-sha pieces.json differs from header_h's list")
    texts = _json(os.path.join(index, "texts.json"))
    vecs = np.load(os.path.join(index, "vectors.npy"))
    qdoc = _json(os.path.join(index, "query-vectors.json"))
    lookup, qlookup = vector_lookup(texts, vecs), query_lookup(qdoc)
    _say(f"INDEX run-{src} for {label} pieces {len(ctx['v_pieces'])} texts {len(texts)} vectors {vecs.shape}; manifest re-hashed")
    ctx_v = dict(ctx, pieces=ctx["v_pieces"], piece_embed=lookup)
    jcfg = ctx["meta"]["settings"]["jina"]
    h_text = {p["id"]: p["text"] for p in ctx["h_pieces"]}
    for s in sets:
        records = scored[s]
        if len(records) != WANT[s]:
            raise Blocked(f"count {s} {len(records)} != {WANT[s]}")
        for q in records:
            row = qdoc.get(q["id"])
            if row is None or row["question_sha256"] != _sha_bytes(q["question"].encode("utf-8")):
                raise Blocked(f"qvec {q['id']} missing or its question sha256 differs")
        folder = os.path.join(a.run, label, s)
        os.makedirs(folder, exist_ok=True)
        for f in ("result.json", "vec-leg.jsonl"):
            if os.path.lexists(os.path.join(folder, f)):
                raise Blocked(f"out-exists {folder}/{f}")
        original = S.question_vectors
        with _patched(S, qlookup):
            qvec, found, scores, ranked, facts = S._score(ctx_v, records, folder, len(records) * S.DEPTH)
        if S.question_vectors is not original:
            raise Blocked("patch of score_r10.question_vectors still active")
        qok = sum(list(qvec[q["question"]]) == list(qlookup(q["question"])) for q in records)
        _say(f"QUERY-VECTORS {s} Voyage lookup {qok}/{len(records)}")
        if qok != len(records):
            raise Blocked(f"qvec {s} {qok}/{len(records)}")
        hres = _json(os.path.join(H_RUN, "run-1", s, "result.json"))["questions"]
        hcache = _h_cache(os.path.join(H_RUN, "run-1", s, "jina-cache.jsonl"), jcfg)
        both = drift = 0
        worst = 0.0
        for q in records:
            hq = hres[q["id"]]
            hp = [h_text[i] for i in hq["fused"]]
            slots = hcache.get(_jina_key(jcfg, q["question"], hp), {})
            hs = {}
            for i, (h, sc) in slots.items():
                hs.setdefault(h, []).append(sc)
            vt = [found["texts"][e["id"]] for e in found["fused"][q["id"]]]
            vs = {}
            for t, sc in zip(vt, scores[q["id"]]):
                vs.setdefault(_sha_bytes(t.encode()), []).append(float(sc))
            for h, got in vs.items():
                if len(got) == 1 and len(hs.get(h, [])) == 1:
                    both += 1
                    d = abs(got[0] - hs[h][0])
                    worst = max(worst, d)
                    drift += d > SCORE_TOL
        _say(f"JINA-SAME {s} {both - drift}/{both} max-diff {worst:.3g}")
        if drift:
            raise Blocked(f"jina-drift {s} {drift} of {both} shared pairs differ by more than {SCORE_TOL}")
        rows, legs = {}, []
        core = _rows_core(S, records, found, scores, ranked)
        for q in records:
            qid, c = q["id"], core[q["id"]]
            vec_ids = [i for i, _ in found["legs"][qid]["vector"]]
            legs.append(json.dumps({"id": qid, "vector": vec_ids}) + "\n")
            rows[qid] = {"repo": q["repo"], "language": q["language"], "hit5": c["hit5"],
                         "first_hit_rank": c["first_hit_rank"], "fused": c["fused"], "ranked": c["ranked"],
                         "scores": c["scores"], "fused_overlap": len(set(c["fused"]) & set(hres[qid]["fused"])),
                         "vec_gold50": _gold50(found, q, RS)}
        totals = {"all": [sum(v["hit5"] for v in rows.values()), len(rows)], "language": {}, "repo": {}}
        for v in rows.values():
            for part, key in (("language", v["language"]), ("repo", v["repo"])):
                got = totals[part].setdefault(key, [0, 0])
                got[0], got[1] = got[0] + v["hit5"], got[1] + 1
        _publish_text(os.path.join(folder, "vec-leg.jsonl"), "".join(legs))
        doc = {"meta": E.finish(ctx["meta"]), "stamp": ctx["stamp"], "run": "replay-1" if replay else a.n, "set": s,
               "jina": facts,
               "jina_same": [both - drift, both, worst], "questions": rows, "totals": totals}
        _say(f"RESULT {s} {label} hit5 {totals['all'][0]}/{totals['all'][1]} language "
             f"{json.dumps(totals['language'], sort_keys=True)}")
        sha_r = _publish(os.path.join(folder, "result.json"), doc)
        _say(f"WROTE {label}/{s}/result.json sha256 {sha_r}")
        _say(f"WROTE {label}/{s}/jina-cache.jsonl sha256 {_sha_file(os.path.join(folder, 'jina-cache.jsonl'))}")
        _say(f"WROTE {label}/{s}/vec-leg.jsonl sha256 {_sha_file(os.path.join(folder, 'vec-leg.jsonl'))}")
        if replay or a.n == "2":
            one_path = os.path.join(a.run, "run-1", s, "result.json")
            sha_1 = _sha_file(one_path)
            one = _json(one_path)
            mine = _json(os.path.join(folder, "result.json"))
            if replay:
                n = replay_compare(s, one, mine)
                _say(f"REPLAY {s} pass: fused, ranked, scores, first_hit_rank, hit5 byte-equal for {n}/{n} questions "
                     f"and totals equal")
            else:  # LANE-V1-FAST.md change 3(c), round-4 near-tie rule; repeat_pass alone writes repeat-pass.json
                by_id = {c["id"]: c for idx in found["indexes"].values() for c in idx.chunks}
                repeat_pass(a.run, s, by_id)
                continue
            pdoc = {"set": s, "replay_pass": True, "questions": n,
                    "result_sha256": {f"run-1/{s}/result.json": sha_1, f"{label}/{s}/result.json": sha_r}}
            _say(f"WROTE {label}/{s}/replay-pass.json sha256 "
                 f"{_publish(os.path.join(folder, 'replay-pass.json'), pdoc)}")
    _network_line(R)
    return 0


def _repeat_check(a):
    """Free step (LANE-V1-FAST.md R4-3): check 3(a)-(b) on the stored run-1 and run-2 vectors, under H's socket
    guard, no Voyage call; the ledger total is printed before and after and must not move. Writes
    run-2/index/repeat-vectors.json (write-once) only when 3(b) passes."""
    import numpy as np
    if a.n != "2":
        raise Blocked(f"n {a.n}: repeat-check compares run 2 with run 1, so only --n 2")
    _install_net("repeat-check")
    stamp = _stamp()
    _parity_gate(a.run)
    before = ledger_total(ledger_path(a.run))
    out = os.path.join(a.run, "run-2", "index", "repeat-vectors.json")
    if os.path.lexists(out):
        raise Blocked(f"out-exists {out}")
    shas = {}
    for n in ("1", "2"):
        index = os.path.join(a.run, f"run-{n}", "index")
        use = _json(os.path.join(index, "voyage-usage.json"))
        for f in ("vectors.npy", "query-vectors.json"):
            shas[f"run-{n}/index/{f}"] = got = _sha_file(os.path.join(index, f))
            if got != use["sha256"][f]:
                raise Blocked(f"index-sha run-{n}/index/{f} differs from voyage-usage.json")
    vec = {n: np.load(os.path.join(a.run, f"run-{n}", "index", "vectors.npy")) for n in ("1", "2")}
    qv = {n: _json(os.path.join(a.run, f"run-{n}", "index", "query-vectors.json")) for n in ("1", "2")}
    noise = repeat_vectors(vec["1"], vec["2"], qv["1"], qv["2"])
    after = ledger_total(ledger_path(a.run))
    _say(f"LEDGER total before {before} after {after}")
    if after != before:
        raise Blocked(f"ledger moved during repeat-check: {before} -> {after}")
    doc = dict(stamp, repeat_vectors_pass=True, cos_floor=COS_FLOOR, noise=noise, vectors_sha256=shas,
               workers={"run-1": WORKERS, "run-2": WORKERS}, ledger=[before, after])
    _say(f"REPEAT run2 vectors pass (cosine >= {COS_FLOOR}) for {len(vec['2'])} pieces and {len(qv['2'])} questions")
    _say(f"WROTE run-2/index/repeat-vectors.json sha256 {_publish(out, doc)}")
    _network_line(_retrieval())
    return 0


def _publish_text(path, text):
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.link(tmp, path)
    finally:
        os.unlink(tmp)
    return _sha_file(path)


def _h_rows(s):
    return _json(os.path.join(H_RUN, "run-1", s, "result.json"))["questions"]


def _judge(a, sets):
    """Part 4 (flips) compares run 1 with replay-1, never with run 2 (LANE-V1-FAST.md change 4); run 2 is judged by
    check 3(c) only. No verdict file is written unless every set holds run-2/<set>/repeat-pass.json and
    replay-1/<set>/replay-pass.json, each matching the live result files."""
    for s in sets:
        read_once(a.run, s)
    for s in sets:
        _pass_doc(a.run, "repeat", s)
        _pass_doc(a.run, "replay", s)
        _say(f"PASS-FILES {s} repeat-pass.json and replay-pass.json match their result files")
    _pins()
    _install_net("judge")
    stamp = _stamp()
    _parity_gate(a.run)
    G = _gte_e()
    res = {}
    for s in sets:
        for n in (1, 2, "replay"):
            path = os.path.join(a.run, "replay-1" if n == "replay" else f"run-{n}", s, "result.json")
            res[(s, n)] = (_json(path), _sha_file(path))
            _say(f"READ {os.path.relpath(path, a.run)} sha256 {res[(s, n)][1]}")
    if sets == ["dev"]:
        one, two = res[("dev", 1)][0]["questions"], res[("dev", "replay")][0]["questions"]
        hrow = _h_rows("dev")
        if len(one) != WANT["dev"] or sorted(one) != sorted(hrow):
            raise Blocked(f"count dev {len(one)}")
        rows = {q: {"language": v["language"], "h_hit5": hrow[q]["hit5"], "v_hit5": v["hit5"]} for q, v in one.items()}
        v = verdict_dev(rows, one, two)
        table = sign_table()
        _say(f"SIGN-TABLE losses 0..5 min-fixes {' '.join(map(str, table))} max-fixes "
             f"{H_TOTALS['dev'][1] - H_TOTALS['dev'][0]}")
        doc = dict(stamp, **{k: v[k] for k in ("part1", "part2", "part4", "part5", "label", "power", "text")},
                   result_sha256={"run-1/dev/result.json": res[("dev", 1)][1],
                                  "run-2/dev/result.json": res[("dev", 2)][1],
                                  "replay-1/dev/result.json": res[("dev", "replay")][1]},
                   part4_pair="run-1 vs replay-1",
                   totals={"H": [sum(r["h_hit5"] for r in rows.values()), len(rows)],
                           "V1": [sum(r["v_hit5"] for r in rows.values()), len(rows)]}, sign_table=table)
        _say(f"DEV H {doc['totals']['H'][0]}/100 V1 {doc['totals']['V1'][0]}/100 fixes {v['part1']['fix_ids']} "
             f"losses {v['part1']['loss_ids']} p {v['part1']['p']}")
        for line in v["text"].splitlines():
            _say(line)
        _say(f"FLIPS dev {len(v['part4']['flips'])} {v['part4']['flips']}")
        _say(f"WROTE dev-verdict.json sha256 {_publish(os.path.join(a.run, 'dev-verdict.json'), doc)}")
        _network_line(_retrieval())
        if v["part4"]["flips"]:
            _say(f"BLOCKED (nondeterminism) {v['part4']['flips']}")
            return 1
        return 0
    dev = _json(os.path.join(a.run, "dev-verdict.json"))
    flips, totals, fixes, losses = {}, {}, [], []
    for s in sets:
        one, two = res[(s, 1)][0]["questions"], res[(s, "replay")][0]["questions"]
        hrow = _h_rows(s)
        flips[s] = G.flip_ids(one, two)
        totals[s] = [sum(v["hit5"] for v in one.values()), len(one)]
        fixes += [q for q, v in one.items() if v["hit5"] and not hrow[q]["hit5"]]
        losses += [q for q, v in one.items() if not v["hit5"] and hrow[q]["hit5"]]
        _say(f"FLIPS {s} {len(flips[s])} {flips[s]}")
    import retrieval
    p = retrieval.sign_test(len(fixes), len(losses))
    n = sum(t[1] for t in totals.values())
    _say(f"UNSEEN {n} fixes {len(fixes)} losses {len(losses)} p {p}")
    any_flip = any(flips.values())
    p3 = None if any_flip else part3(totals)
    word = {True: "holds", False: "fails"}
    info_only = not (dev["part1"]["holds"] and dev["part2"]["holds"])
    outcome = (f"OUTCOME part1 {word[dev['part1']['holds']]} part2 {word[dev['part2']['holds']]} part3 "
               f"{'n/a' if p3 is None else word[p3['holds']]} part4 {word[dev['part4']['holds'] and not any_flip]} "
               f"part5 holds label {dev['label'] or 'none'} info-only {'yes' if info_only else 'no'} decision: owner")
    doc = dict(stamp, part3=p3, flips=flips, totals=totals,
               unseen={"n": n, "fixes": sorted(fixes), "losses": sorted(losses), "p": p}, outcome=outcome,
               result_sha256={("replay-1" if k[1] == "replay" else f"run-{k[1]}") + f"/{k[0]}/result.json": v[1]
                              for k, v in res.items()}, part4_pair="run-1 vs replay-1")
    if p3 is not None:
        _say(p3["text"])
    _say(outcome)
    _say(f"WROTE confirm.json sha256 {_publish(os.path.join(a.run, 'confirm.json'), doc)}")
    _network_line(_retrieval())
    if any_flip:
        _say(f"BLOCKED (nondeterminism) {sorted(q for v in flips.values() for q in v)}")
        return 1
    return 0


def _report(a):
    _install_net("report")
    read = {}

    def load(rel):
        path = os.path.join(a.run, rel)
        if not os.path.isfile(path):
            return None
        read[rel] = _sha_file(path)
        return _json(path)
    parity, dev, confirm = load("parity/parity-v1.json"), load("dev-verdict.json"), load("confirm.json")
    if parity is None or parity.get("parity_ok") is not True:
        raise Blocked("parity parity-v1.json missing or not parity_ok")
    pq = parity["questions"]
    _say("PARITY " + " ".join(f"{k} {v[0]}/{v[1]}" for k, v in parity["checks"].items())
         + f" totals {json.dumps(parity['totals'])}")
    _say("id | set | language | H hit5 | H first_hit_rank | V1 hit5 | V1 first_hit_rank | change | fused-overlap | "
         "H vec-leg gold@50 | V1 vec-leg gold@50")
    _say("---|---|---|---|---|---|---|---|---|---|---")
    by_lang = {}
    for s in SETS:
        r1, r2 = load(f"run-1/{s}/result.json"), load(f"run-2/{s}/result.json")
        if r1 is None:
            continue
        gold = [0, 0]
        for q in sorted(r1["questions"]):
            v, h = r1["questions"][q], pq[q]
            change = "fix" if v["hit5"] and not h["hit5"] else "loss" if h["hit5"] and not v["hit5"] else "same"
            _say(f"{q} | {s} | {v['language']} | {h['hit5']} | {h['first_hit_rank']} | {v['hit5']} | "
                 f"{v['first_hit_rank']} | {change} | {v['fused_overlap']} | {h['h_vec_gold50']} | {v['vec_gold50']}")
            row = by_lang.setdefault((s, v["language"]), [0, 0, 0])
            row[0], row[1], row[2] = row[0] + h["hit5"], row[1] + v["hit5"], row[2] + 1
            gold[0], gold[1] = gold[0] + h["h_vec_gold50"], gold[1] + v["vec_gold50"]
        n = len(r1["questions"])
        _say(f"TOTAL {s} H {sum(pq[q]['hit5'] for q in r1['questions'])}/{n} V1 run-1 "
             f"{r1['totals']['all'][0]}/{r1['totals']['all'][1]} V1 run-2 "
             f"{'-' if r2 is None else r2['totals']['all'][0]}")
        _say(f"VEC-LEG {s} gold@50 H {gold[0]}/{n} V1 {gold[1]}/{n}")
        _say(f"JINA {s} run-1 {json.dumps(r1['jina'], sort_keys=True)} same {r1['jina_same']}")
    for (s, lang), (h, v, m) in sorted(by_lang.items()):
        _say(f"LANGUAGE {s} {lang} H {h}/{m} V1 {v}/{m}")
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
    _network_line(_retrieval())
    return 0


# --- CLI ---------------------------------------------------------------------------------------------------------------

def _parser():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="step", required=True)
    flags = {"parity": ("--source", "--manifest", "--manifest-r9", "--base", "--h", "--run"),
             "precheck": ("--h", "--run", "--manifest", "--manifest-r9"),
             "smoke": ("--h", "--run"),
             "embed": ("--h", "--run", "--n", "--manifest", "--manifest-r9"),
             "build": ("--source", "--manifest-r9", "--h", "--run", "--n"),
             "score": ("--source", "--manifest", "--manifest-r9", "--base", "--h", "--run", "--n", "--sets"),
             "replay": ("--source", "--manifest", "--manifest-r9", "--base", "--h", "--run", "--sets"),
             "judge": ("--run", "--sets"), "report": ("--run",), "repeat-check": ("--run", "--n")}
    for step, names in flags.items():
        p = sub.add_parser(step)
        for name in names:
            p.add_argument(name, required=True)
        if step == "embed":
            p.add_argument("--reuse-cache", action="store_true")
    return ap


def main(argv=None):
    a = _parser().parse_args(argv)
    for root in (SOURCE_RUN, R10_BASE, H_RUN, getattr(a, "source", None), getattr(a, "base", None),
                 getattr(a, "h", None)):
        if root and _inside(a.run, root):
            print(f"BLOCKED out-inside {a.run} is inside {root}", flush=True)
            return 2
    if getattr(a, "source", None) and os.path.realpath(a.source) != os.path.realpath(SOURCE_RUN):
        print(f"BLOCKED source {a.source} is not {SOURCE_RUN}", flush=True)
        return 1
    if getattr(a, "h", None) and os.path.realpath(a.h) != os.path.realpath(H_RUN):
        print(f"BLOCKED h-run {a.h} is not {H_RUN}", flush=True)
        return 1
    if getattr(a, "base", None) and os.path.realpath(a.base) != os.path.realpath(R10_BASE):
        print(f"BLOCKED base {a.base} is not {R10_BASE}", flush=True)
        return 1
    if getattr(a, "n", None) is not None and a.n not in ("1", "2"):
        print(f"BLOCKED n {a.n}: only 1 or 2", flush=True)
        return 1
    try:
        if a.step == "embed":
            if getattr(a, "reuse_cache", False):
                if a.n == "2":
                    print("BLOCKED reuse-cache run 2 re-embeds into a fresh store and never reads the cache",
                          flush=True)
                    return 1
                print("BLOCKED reuse-cache needs an owner go and a new folder (rule 7a); not enabled in this lane",
                      flush=True)
                return 1
            index = os.path.join(a.run, f"run-{a.n}", "index")
            there = [f for f in WRITE_ONCE_EMBED if os.path.lexists(os.path.join(index, f))]
            if there:
                print(f"BLOCKED store-exists {index} holds {there}: embed writes once, before any paid call",
                      flush=True)
                return 1
            _parity_gate(a.run)
            return _embed(a)
        if a.step == "build":
            index = os.path.join(a.run, f"run-{a.n}", "index")
            there = [f for f in WRITE_ONCE_BUILD if os.path.lexists(os.path.join(index, f))]
            if there:
                print(f"BLOCKED store-exists {index} holds {there}: every build writes once", flush=True)
                return 1
            _parity_gate(a.run)
            return _build(a)
        if a.step == "score":
            sets = _sets(a.sets)
            for s in sets:
                cache = os.path.join(a.run, f"run-{a.n}", s, "jina-cache.jsonl")
                if os.path.lexists(cache):
                    print(f"BLOCKED cache-exists {cache}: every score needs a new empty cache", flush=True)
                    return 1
            for s in sets:
                read_once(a.run, s)
            if a.n == "2":
                _repeat_vectors_gate(a.run)
            _parity_gate(a.run)
            if a.n == "2":
                for s in sets:
                    if not os.path.isfile(os.path.join(a.run, "run-1", s, "result.json")):
                        raise Blocked(f"order {s}: score --n 1 first (check 3(c) compares run 2 with run 1)")
            return _score(a, sets)
        if a.step == "replay":  # LANE-V1-FAST.md change 4: unseen only after dev-verdict.json, as run 2's scoring
            sets = _sets(a.sets)
            for s in sets:
                read_once(a.run, s)
            for s in sets:
                cache = os.path.join(a.run, "replay-1", s, "jina-cache.jsonl")
                if os.path.lexists(cache):
                    print(f"BLOCKED cache-exists {cache}: every replay needs a new empty cache", flush=True)
                    return 1
            _parity_gate(a.run)
            for s in sets:
                if not os.path.isfile(os.path.join(a.run, "run-1", s, "result.json")):
                    raise Blocked(f"order {s}: score --n 1 first (the replay re-scores run 1's vectors)")
            return _score(a, sets, replay=True)
        if a.step == "judge":
            return _judge(a, _sets(a.sets))
        if a.step == "repeat-check":
            return _repeat_check(a)
        if a.step == "parity":
            return _parity(a)
        if a.step == "precheck":
            return _precheck(a)
        if a.step == "smoke":
            if os.path.lexists(os.path.join(a.run, "smoke")):
                print(f"BLOCKED store-exists {os.path.join(a.run, 'smoke')}: smoke runs once", flush=True)
                return 1
            _parity_gate(a.run)
            return _smoke(a)
        return _report(a)
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
