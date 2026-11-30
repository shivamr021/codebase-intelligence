"""V1 tests (.venv-app): seams Q, R, K, N, L, X, V, P, B, O, C. Each test names the break it catches. Expectations
are hand-worked literals. No test makes a real network call: `send` is a double at the HTTP boundary that returns hand
JSON in the shape of a Voyage embeddings reply; the real key file is never read (a hand key in tmp only)."""
import base64
import copy
import hashlib
import json
import os
import re
import struct
import sys
import urllib.error

import pytest

sys.dont_write_bytecode = True
import voyage_v1 as V  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
RUNS = os.path.join(LAB, "shared/data/runs")
SOURCE = os.path.join(RUNS, "20261124-145210-p4-fixed-index")
R10_BASE = os.path.join(RUNS, "20261125-022948-p4-r8-r10-base")
H_RUN = os.path.join(RUNS, "20261125-184640-p4-r8-h-n")
QDIR = os.path.join(LAB, "swap-rerun/questions")
MANIFEST = os.path.join(QDIR, "MANIFEST-r10.json")
MANIFEST_R9 = os.path.join(QDIR, "MANIFEST-r9.json")
PROTO = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes"
BRIEF = os.path.join(PROTO, "split-p4", "LANE-V1.md")
BASE_BRIEF = os.path.join(PROTO, "split-p4", "LANE-R8-H-N.md")
RULING = os.path.join(PROTO, "reports", "RULING-V1.md")
HAND_KEY = "pa-HANDKEYxq7Rz0123456789abcdefghijklmnopqrstu"  # a hand key string, never the real one
TOKEN_LIMIT = ("Request to model 'voyage-code-4' failed. The max allowed tokens per submitted batch is 120000. "
               "Your batch has 140000 tokens after truncation. Please lower the number of tokens in the batch.")


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except V.Blocked as err:
        return str(err)
    return "no refusal"


def _first(msg, n=1):
    return msg.split(" ")[:n] if n > 1 else msg.split(" ")[0]


def _counter(table):
    """A bge count at the tokenizer boundary, keyed by the exact text; an unlisted text fails the test loudly."""
    def count(text):
        if text not in table:
            raise AssertionError(f"count asked for an unlisted text {text!r}")
        return table[text]
    return count


def _vec(i):
    """A hand 1024-vector of multiples of 1/8 (exact in float32), different for each i."""
    return [float((i + j) % 7) / 8 - 0.25 for j in range(1024)]


# --- X: cache ---------------------------------------------------------------------------------------------------------

def test_cache_round_trips_vectors_and_keeps_document_and_query_keys_apart(tmp_path):
    """Break (X, middle 1): cache_load not returning what cache_append wrote (vector bytes changed, a line dropped),
    or the key built without `input_type` (the query vector of "alpha" would overwrite its document vector: 2 hits,
    not 3), or a key that is not a sha256 hex string."""
    path = tmp_path / "cache.jsonl"
    V.cache_append(str(path), "document", ["alpha", "beta"], [_vec(1), _vec(2)])
    V.cache_append(str(path), "query", ["alpha"], [_vec(3)])
    hits, torn, badsha = V.cache_load(str(path))
    doc = V.cache_key("voyage-code-4", "document", 1024, "float", True, "alpha")
    qry = V.cache_key("voyage-code-4", "query", 1024, "float", True, "alpha")
    assert (len(hits), torn, badsha, doc != qry, bool(re.fullmatch(r"[0-9a-f]{64}", doc))) == (3, 0, 0, True, True)
    assert ([float(x) for x in hits[doc]], [float(x) for x in hits[qry]]) == (_vec(1), _vec(3))


# --- Q: request builder and batcher -------------------------------------------------------------------------------

def _body(texts, kind):
    """A hand-written Voyage request body (rule 1)."""
    return {"input": list(texts), "model": "voyage-code-4", "input_type": kind, "output_dimension": 1024,
            "output_dtype": "float", "truncation": True}


def test_129_short_pieces_make_bodies_of_128_and_1_as_documents_and_questions_go_as_query_text_only():
    """Break (Q, middle 2): a batch over 128 texts (129 in one body), the order changed, a text dropped or sent
    twice, the wrong model, dims not 1024, dtype not float, truncation off, pieces sent as `query` or questions as
    `document`, or a question body holding the record (id, repo) instead of the question text only."""
    texts = [f"def f{i}(): pass" for i in range(129)]
    records = [{"id": "Q-1", "repo": "zod", "language": "tsx", "question": "where is the schema parsed?"},
               {"id": "Q-2", "repo": "flask", "language": "python", "question": "how is a route registered?"}]
    table = dict({t: 6 for t in texts}, **{r["question"]: 8 for r in records})
    got = V.plan_bodies(texts, records, _counter(table))
    assert got == {"document": [_body(texts[:128], "document"), _body([texts[128]], "document")],
                   "query": [_body(["where is the schema parsed?", "how is a route registered?"], "query")]}


def test_a_batch_closes_at_60000_bge_tokens_inclusive():
    """Break (Q, middle 3): the 60,000 bge-token cap ignored (all 5 in one body), made strict `<` (A+B+C is exactly
    60,000 and must share a body: `<` gives [A, B] [C, D, E]), set to 120,000 (the assumed Voyage cap), or the count
    taken from another tokenizer than the injected bge count. Bodies are hand-written."""
    a, b, c, d, e = "piece A", "piece B", "piece C", "piece D", "piece E"
    count = _counter({a: 20000, b: 20000, c: 20000, d: 1, e: 7})
    assert V.batch_bodies([a, b, c, d, e], "document", count) == [
        {"input": ["piece A", "piece B", "piece C"], "model": "voyage-code-4", "input_type": "document",
         "output_dimension": 1024, "output_dtype": "float", "truncation": True},
        {"input": ["piece D", "piece E"], "model": "voyage-code-4", "input_type": "document",
         "output_dimension": 1024, "output_dtype": "float", "truncation": True}]


def test_a_single_text_over_60000_bge_tokens_is_sent_alone_and_never_dropped():
    """Break (Q, edge 10): a text over 60,000 bge tokens (the 83,344-token harfbuzz line shape) dropped, split, put
    in a body with a neighbour, or raising; the texts after it reordered. Voyage truncates it (truncation true)."""
    big, s1, s2, s3 = "BIG = '" + "a" * 40 + "'", "x = 1", "y = 2", "z = 3"
    count = _counter({big: 83344, s1: 100, s2: 200, s3: 300})
    got = V.batch_bodies([s1, big, s2, s3], "document", count)
    assert [b["input"] for b in got] == [["x = 1"], ["BIG = '" + "a" * 40 + "'"], ["y = 2", "z = 3"]]
    assert {(b["model"], b["input_type"], b["output_dimension"], b["truncation"]) for b in got} == {
        ("voyage-code-4", "document", 1024, True)}


# --- R: response handler with retries; L: ledger gate -----------------------------------------------------------

def _reply(vectors, tokens, order=None):
    """A hand 200 reply in the shape of a Voyage embeddings response; `order` lists the indexes as sent back."""
    order = list(range(len(vectors))) if order is None else order
    return 200, json.dumps({"object": "list", "data": [{"object": "embedding", "embedding": vectors[i], "index": i}
                                                       for i in order],
                            "model": "voyage-code-4", "usage": {"total_tokens": tokens}})


def _error(status, detail):
    return status, json.dumps({"detail": detail})


class _Send:
    """The HTTP boundary double: plays a script of replies (status, text) or exceptions, one per call, and records
    each body it was given."""

    def __init__(self, *script):
        self.script, self.bodies = list(script), []

    def __call__(self, body):
        self.bodies.append(copy.deepcopy(body))
        if not self.script:
            raise AssertionError(f"send called {len(self.bodies)} times, script exhausted")
        step = self.script.pop(0)
        if isinstance(step, BaseException):
            raise step
        return step


class _Sleep:
    def __init__(self):
        self.waits = []

    def __call__(self, seconds):
        self.waits.append(seconds)


def _run(send, bodies, table, ledger, build="B/run-1", estimate=None, sleep=None):
    """request_all with a hand count table; `estimate` defaults to the bodies' own bge total (ratio-only projection)."""
    count = _counter(table)
    est = sum(count(t) for b in bodies for t in b["input"]) if estimate is None else estimate
    return V.request_all(send, bodies, count, ledger=str(ledger), build=build, voyage_estimate=est,
                         sleep=sleep or _Sleep())


def test_a_200_reply_places_vectors_by_index_and_sums_usage_into_the_ledger(tmp_path):
    """Break (R, middle 4): vectors taken in reply order instead of by `index` (body 1 comes back as 1, 0), usage
    not summed over bodies (18 = 11 + 7), requests not counted, a retry counted on a clean run, or the ledger not
    given each reply's usage; or a short reply (1 vector for 2 texts) or a 1023-long vector accepted (rule 4)."""
    ledger = tmp_path / "ledger.jsonl"
    send = _Send(_reply([_vec(1), _vec(2)], 11, order=[1, 0]), _reply([_vec(3)], 7))
    vecs, usage = _run(send, [_body(["a", "b"], "document"), _body(["c"], "document")], {"a": 5, "b": 5, "c": 4},
                       ledger)
    assert ([list(map(float, v)) for v in vecs], usage) == ([_vec(1), _vec(2), _vec(3)],
                                                            {"total_tokens": 18, "requests": 2, "retries": 0})
    assert (V.ledger_total(str(ledger)), [b["input"] for b in send.bodies]) == (18, [["a", "b"], ["c"]])
    short = _refusal(_run, _Send(_reply([_vec(1)], 5)), [_body(["a", "b"], "document")], {"a": 5, "b": 5},
                     tmp_path / "l2.jsonl")
    narrow = _refusal(_run, _Send(_reply([_vec(1)[:1023]], 5)), [_body(["a"], "document")], {"a": 5},
                      tmp_path / "l3.jsonl")
    assert (_first(short, 2), _first(narrow, 2)) == (["voyage", "response"], ["voyage", "response"])


def test_a_timeout_is_retried_once_and_the_failed_request_is_charged_at_its_bge_estimate(tmp_path):
    """Break (R, edge 7): `TimeoutError` not retried (the step crashes and a rerun pays again), the failed request
    not added to the ledger (a timed-out request may still be billed: 500 bge + 480 Voyage = 980), the wrong wait
    (2 s for the first retry), or the retry counted as a second request."""
    ledger, sleep = tmp_path / "ledger.jsonl", _Sleep()
    send = _Send(TimeoutError("read timed out"), _reply([_vec(4), _vec(5)], 480))
    vecs, usage = _run(send, [_body(["a", "b"], "document")], {"a": 300, "b": 200}, ledger, sleep=sleep)
    assert (len(vecs), usage, sleep.waits, V.ledger_total(str(ledger))) == (
        2, {"total_tokens": 480, "requests": 1, "retries": 1}, [2], 980)


def test_a_429_rate_limit_is_retried_with_waits_of_2_then_4_seconds(tmp_path):
    """Break (R, edge 8): a 429 that is not about quota treated as fatal (not retried), retried with no wait or a
    fixed wait (the rule is 2^k s, k = 1..6), or the third send's vectors dropped."""
    sleep = _Sleep()
    send = _Send(_error(429, "Rate limit exceeded, please slow down"), _error(429, "Rate limit exceeded"),
                 _reply([_vec(6)], 9))
    vecs, usage = _run(send, [_body(["a"], "query")], {"a": 9}, tmp_path / "ledger.jsonl", sleep=sleep)
    assert ([list(map(float, v)) for v in vecs], usage["retries"], sleep.waits, len(send.bodies)) == (
        [_vec(6)], 2, [2, 4], 3)


def test_a_400_token_limit_splits_the_batch_in_half_and_keeps_text_order(tmp_path):
    """Break (R, edge 9): a 400 naming the token limit treated as fatal or retried whole, split into 1+3 or into
    singles at once, the halves sent in the wrong order, or the vectors of the halves joined out of order."""
    send = _Send(_error(400, TOKEN_LIMIT), _reply([_vec(1), _vec(2)], 20), _reply([_vec(3), _vec(4)], 22))
    vecs, usage = _run(send, [_body(["a", "b", "c", "d"], "document")], {"a": 10, "b": 10, "c": 10, "d": 10},
                       tmp_path / "ledger.jsonl")
    assert ([b["input"] for b in send.bodies], [list(map(float, v)) for v in vecs], usage["total_tokens"]) == (
        [["a", "b", "c", "d"], ["a", "b"], ["c", "d"]], [_vec(1), _vec(2), _vec(3), _vec(4)], 42)


def test_lane_cap_refuses_before_any_send_when_the_ledger_would_pass_40000000(tmp_path):
    """Break (L, bad 12): the lane-wide 40,000,000 cap (OQ5, owner 2026-11-26 "40M") ignored, still 9,000,000, made
    strict (39,980,000 + 20,000 = 40,000,000 exactly must send once), checked after the call (send reached), or
    counted per build only (this build has spent 0, so only the lane total 39,990,000 + 20,000 stops it)."""
    at = tmp_path / "at.jsonl"
    V.ledger_append(str(at), "old/run-1", 39980000, "usage")
    fits = _Send(_reply([_vec(1)], 1))
    _run(fits, [_body(["a"], "document")], {"a": 20000}, at, build="new/run-1")
    ledger = tmp_path / "ledger.jsonl"
    V.ledger_append(str(ledger), "old/run-1", 39990000, "usage")
    send = _Send(_reply([_vec(1)], 1))
    msg = _refusal(_run, send, [_body(["a"], "document")], {"a": 20000}, ledger, build="new/run-1")
    assert (len(fits.bodies), _first(msg, 2), len(send.bodies)) == (1, ["voyage", "lane-cap"], 0)


def test_build_budget_refuses_before_any_send_when_this_build_would_pass_6000000(tmp_path):
    """Break (L, bad 13): the 6,000,000 per-build budget ignored or checked after the call; the lane total
    (5,990,000 + 20,000) is under 9,000,000, so only the build budget may stop it, with its own text."""
    ledger = tmp_path / "ledger.jsonl"
    V.ledger_append(str(ledger), "B/run-1", 5990000, "usage")
    send = _Send(_reply([_vec(1)], 1))
    msg = _refusal(_run, send, [_body(["a"], "document")], {"a": 20000}, ledger, build="B/run-1")
    assert (_first(msg, 2), len(send.bodies)) == (["voyage", "budget"], 0)


def test_projection_after_batch_1_stops_before_batch_2_when_voyage_counts_twice_the_bge_estimate(tmp_path):
    """Break (L, bad 14): the build projection (Voyage tokens / bge tokens so far) x VOYAGE estimate not run after
    batch 1 (2000 / 1000 x 3,700,000 = 7,400,000 > 6,000,000), run only once at the end, or run on bge tokens alone
    (1000 / 1000 x 3,700,000 passes)."""
    send = _Send(_reply([_vec(1)], 2000), _reply([_vec(2)], 2000))
    msg = _refusal(_run, send, [_body(["a"], "document"), _body(["b"], "document")], {"a": 1000, "b": 1000},
                   tmp_path / "ledger.jsonl", estimate=3700000)
    assert (_first(msg, 2), len(send.bodies)) == (["voyage", "budget-projection"], 1)


def test_one_ledger_serves_every_run_folder_so_a_second_folder_sees_the_first_folders_spend(tmp_path, monkeypatch):
    """Break (L, bad 15): the ledger kept per run folder (a crash retry in a new folder would start from 0 and pass
    the lane cap): the one ledger holds old/run-1 30,000,000; folder a spends 5,000,000 (35,000,000, under
    40,000,000), so folder b's 5,500,000 must stop at the lane cap (40,500,000), though build b's 5,500,000 is under
    the 6,000,000 budget."""
    one = tmp_path / "voyage-ledger.jsonl"
    monkeypatch.setattr(V, "LEDGER", str(one))
    V.ledger_append(str(one), "old/run-1", 30000000, "usage")
    a, b = tmp_path / "run-a", tmp_path / "run-b"
    first = _Send(_reply([_vec(1)], 5000000))
    _run(first, [_body(["a"], "document")], {"a": 5000000}, V.ledger_path(str(a)), build="run-a/run-1")
    second = _Send(_reply([_vec(2)], 1))
    msg = _refusal(_run, second, [_body(["b"], "document")], {"b": 5500000}, V.ledger_path(str(b)),
                   build="run-b/run-1")
    assert (V.ledger_path(str(a)), V.ledger_path(str(b)), _first(msg, 2), len(second.bodies)) == (
        str(one), str(one), ["voyage", "lane-cap"], 0)


def test_429_seven_times_gives_6_retries_then_a_stop_and_never_an_8th_send(tmp_path):
    """Break (R, bad 16): a 7th retry (8 sends), fewer than 6 retries, retrying forever, or a stop text other than
    `voyage 429`; the waits must be 2, 4, 8, 16, 32, 64 s."""
    sleep = _Sleep()
    send = _Send(*[_error(429, "Rate limit exceeded")] * 8)
    msg = _refusal(_run, send, [_body(["a"], "document")], {"a": 5}, tmp_path / "ledger.jsonl", sleep=sleep)
    assert (_first(msg, 2), len(send.bodies), sleep.waits) == (["voyage", "429"], 7, [2, 4, 8, 16, 32, 64])


def test_a_402_after_batch_1_stops_as_quota_and_is_never_retried(tmp_path):
    """Break (R, bad 17): a 402 (free tokens used up) retried like a 429, or reported as auth; the stop must name
    `voyage quota` and the batch number, and send is never called after it."""
    send = _Send(_reply([_vec(1)], 3), _error(402, "Payment required: token quota exhausted"), _reply([_vec(2)], 3))
    msg = _refusal(_run, send, [_body(["a"], "document"), _body(["b"], "document")], {"a": 3, "b": 3},
                   tmp_path / "ledger.jsonl")
    assert (_first(msg, 3), len(send.bodies)) == (["voyage", "quota", "batch=2"], 2)


def test_a_401_on_the_first_batch_stops_as_auth_after_one_send(tmp_path):
    """Break (R, bad 18): a 401 (bad key) retried (6 more calls with a bad key), or reported as quota."""
    send = _Send(*[_error(401, "Invalid API key")] * 3)
    msg = _refusal(_run, send, [_body(["a"], "document")], {"a": 3}, tmp_path / "ledger.jsonl")
    assert (_first(msg, 2), len(send.bodies)) == (["voyage", "auth"], 1)


# --- K: key handling; N: network guard ---------------------------------------------------------------------------

def test_the_key_is_read_at_request_time_and_never_reaches_a_log_line_or_an_error_message(tmp_path, capsys):
    """Break (K, bad 19): the key read when the sender is built or at import (the key file does not exist yet then),
    the header not `Bearer <key>`, another endpoint or timeout, or the key (or its first 8 characters) in a printed
    line or in the stop message, when the HTTP layer raises an error whose text holds the request headers."""
    key = tmp_path / "api_key"
    seen = []

    def opener(request, timeout=None):
        seen.append((request.full_url, request.get_method(), request.get_header("Authorization"), timeout,
                     json.loads(request.data)))
        raise urllib.error.URLError(f"connection refused; request headers {request.header_items()}")
    send = V.make_send(str(key), opener=opener)
    key.write_text(HAND_KEY)
    os.chmod(key, 0o600)
    body = _body(["a"], "document")
    msg = _refusal(_run, send, [body], {"a": 3}, tmp_path / "ledger.jsonl")
    out = capsys.readouterr()
    ledger = tmp_path / "ledger.jsonl"
    text = msg + out.out + out.err + (ledger.read_text() if ledger.exists() else "")
    assert (_first(msg, 2), HAND_KEY in text, HAND_KEY[:8] in text, len(seen)) == (["voyage", "URLError"], False,
                                                                                   False, 7)
    assert seen[0] == ("https://ai.mongodb.com/v1/embeddings", "POST", "Bearer " + HAND_KEY, 120, body)


def test_network_guard_allows_only_ai_mongodb_com_443_and_only_in_smoke_and_embed():
    """Break (N, bad 20): the guard allowing any host (the old api.voyageai.com, which answers 403, or a typo host),
    port 80 (plain HTTP would send the key in clear), or any host at all in parity, precheck, build, score, judge
    or report (those steps must make 0 network calls)."""
    got = {}
    for step in ("smoke", "embed", "parity", "precheck", "build", "score", "judge", "report"):
        guard = V.net_guard(step)
        for host, port in (("ai.mongodb.com", 443), ("api.voyageai.com", 443), ("ai.mongodb.com", 80)):
            got[(step, host, port)] = _refusal(guard, host, port)
    allowed = {k for k, v in got.items() if v == "no refusal"}
    assert allowed == {("smoke", "ai.mongodb.com", 443), ("embed", "ai.mongodb.com", 443)}
    assert {_first(v) for k, v in got.items() if k not in allowed} == {"network"}


# --- X: bad cache lines, drift, run 2 ----------------------------------------------------------------------------

def _cache_line(key, vec):
    """One cache line written by hand in the rule-7a format: key, base64 float32 (little-endian) vector, and the
    sha256 of those vector bytes."""
    raw = struct.pack(f"<{len(vec)}f", *vec)
    return json.dumps({"k": key, "v": base64.b64encode(raw).decode(), "s": hashlib.sha256(raw).hexdigest()})


def test_cache_load_skips_and_counts_a_torn_line_and_a_bad_sha_line(tmp_path):
    """Break (X, bad 21): a torn last line (a crash mid-append) or a line whose vector bytes do not match its sha256
    accepted as a hit (a poisoned vector reaches search), or skipped without being counted."""
    path = tmp_path / "cache.jsonl"
    lines = [_cache_line("1" * 64, _vec(1)), _cache_line("2" * 64, _vec(2)), _cache_line("3" * 64, _vec(3))]
    row = json.loads(lines[1])
    flipped = row["s"][:-1] + ("0" if row["s"][-1] != "0" else "1")
    path.write_text("\n".join([lines[0], json.dumps(dict(row, s=flipped)), lines[2], lines[2][:40]]))
    hits, torn, badsha = V.cache_load(str(path))
    assert (len(hits), torn, badsha) == (2, 1, 1)


class TripwireHit(Exception):
    """Raised by a tripwire: a paid sender was built, or engine.start / ScoreCache / score_r10._setup was reached."""


def _trip(hits, name):
    def wire(*args, **kwargs):
        hits.append(name)
        raise TripwireHit(name)
    return wire


def test_cache_drift_of_2e_5_stops_and_run_2_never_reads_the_cache(tmp_path, monkeypatch, capsys):
    """Break (X, bad 22): the 8-text canary passing when a fresh vector differs from its cached one by 2e-5 (over
    the 1e-5 tolerance: Voyage changed the model silently), or blocking at 5e-6 (under it); `embed --n 2
    --reuse-cache` accepted, or refused only after a paid sender exists (run 2 must re-embed into a fresh store)."""
    cached = [_vec(i) for i in range(8)]
    drift = copy.deepcopy(cached)
    drift[5][700] += 2e-5
    near = copy.deepcopy(cached)
    near[2][3] += 5e-6
    stop = _first(_refusal(V.canary_check, cached, drift))
    ok = V.canary_check(cached, near)
    hits = []
    monkeypatch.setattr(V, "make_send", _trip(hits, "make_send"))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    capsys.readouterr()
    try:
        rc = V.main(["embed", "--h", H_RUN, "--run", str(tmp_path / "run"), "--n", "2", "--reuse-cache",
                     "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9])
    except TripwireHit:
        rc = "tripwire"
    out = capsys.readouterr().out
    assert (stop, ok <= 1e-5, rc, _first(out, 2), hits) == ("cache-drift", True, 1, ["BLOCKED", "reuse-cache"], [])


# --- V: verdict with H as the base, part 3 with V1's own bars --------------------------------------------------------

SCORES = [float(i) for i in range(50)]
BANNED = r"\b(keep|kept|drop|dropped|adopt|winner)\b"


def _fx(lang, n, tag="F"):
    """n hand (id, language) pairs, ids never an answer-key artifact."""
    return [(f"{tag}-{lang}-{k}", lang) for k in range(n)]


def _dev(fixes=(), losses=()):
    """(rows, run-1 rows, run-2 rows): each fix H miss -> V1 hit, each loss H hit -> V1 miss, plus one unchanged hit
    and one unchanged miss that count as neither. Run 1 and run 2 hold V1's hit5 and 50 equal scores."""
    rows = {"S-hit": {"language": "javascript", "h_hit5": True, "v_hit5": True},
            "S-miss": {"language": "python", "h_hit5": False, "v_hit5": False}}
    for qid, lang in fixes:
        rows[qid] = {"language": lang, "h_hit5": False, "v_hit5": True}
    for qid, lang in losses:
        rows[qid] = {"language": lang, "h_hit5": True, "v_hit5": False}
    one = {q: {"hit5": r["v_hit5"], "scores": list(SCORES)} for q, r in rows.items()}
    return rows, one, copy.deepcopy(one)


def _parts(v):
    return re.findall(r"^part (\d): (holds|fails)\b", v["text"], re.M)


def test_dev_verdict_uses_h_as_base_and_part_3_uses_v1s_bars_22_22_28():
    """Break (V, middle 6): H and V1 columns swapped (8-1 becomes 1-8), run-2 rows not turned into flips (a score
    moved 0.00011 must fail part 4; 0.00009 holds), artifact fixes counted (5 + R4-tsx-14 + R5-python-02 would be
    7-0, p 0.015625, a pass), part 2 with 1 language or a language from anywhere but the row, decision words;
    part 3 with N's bars 20/23/20 (gte_e.part3 or header_h.part3: held-out 21/32 and r10 27/40 would pass, GitHub
    22/33 would fail), with `>` (a tie must pass), or a wrong count (22/31) not stopping.
    Hand p: 8-1 -> 2*(1+9)/2^9 = 0.0390625; 7-1 -> 2*(1+8)/2^8 = 0.0703125; 5-0 -> 2/2^5 = 0.0625."""
    eight = _fx("python", 5) + _fx("tsx", 3)
    a = V.verdict_dev(*_dev(eight, _fx("tsx", 1, "L")))
    b = V.verdict_dev(*_dev(_fx("python", 5) + _fx("tsx", 2), _fx("tsx", 1, "L")))
    c = V.verdict_dev(*_dev(_fx("tsx", 8), _fx("tsx", 1, "L")))
    art = V.verdict_dev(*_dev(_fx("python", 3) + _fx("typescript", 2) + [("R4-tsx-14", "tsx"),
                                                                         ("R5-python-02", "python")]))
    moved = []
    for by in (0.00011, 0.00009):
        rows, one, two = _dev(eight, _fx("tsx", 1, "L"))
        two["F-python-0"]["scores"][37] += by
        moved.append(V.verdict_dev(rows, one, two))
    assert [(v["part1"]["holds"], v["part1"]["p"], v["part2"]["holds"], v["part4"]["holds"]) for v in (a, b, c)] == [
        (True, 0.0390625, True, True), (False, 0.0703125, True, True), (True, 0.0390625, False, True)]
    assert ((art["part1"]["fixes"], art["part1"]["p"], art["part1"]["holds"]), [v["part4"]["holds"] for v in moved]) \
        == ((5, 0.0625, False), [False, True])
    assert (_parts(a), "decision: owner" in a["text"].splitlines(), re.findall(BANNED, a["text"] + b["text"], re.I)) == (
        [("1", "holds"), ("2", "holds"), ("4", "holds"), ("5", "holds")], True, [])
    tie = V.part3({"heldout": [22, 32], "github": [22, 33], "r10": [28, 40]})
    cases = [V.part3({"heldout": [21, 32], "github": [22, 33], "r10": [28, 40]})["holds"],
             V.part3({"heldout": [22, 32], "github": [21, 33], "r10": [28, 40]})["holds"],
             V.part3({"heldout": [22, 32], "github": [22, 33], "r10": [27, 40]})["holds"]]
    assert (tie["holds"], cases, re.findall(r"(\w+) (\d+)/(\d+) bar (\d+)", tie["text"])) == (
        True, [False, False, False], [("heldout", "22", "32", "22"), ("github", "22", "33", "22"),
                                      ("r10", "28", "40", "28")])
    assert _first(_refusal(V.part3, {"heldout": [22, 31], "github": [22, 33], "r10": [28, 40]})) == "count"


# --- P, O, C, B: as LANE-R8-H-N.md, with V1's settings and folders ------------------------------------------------

def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


VOYAGE = {"model": "voyage-code-4", "endpoint": "https://ai.mongodb.com/v1/embeddings", "output_dimension": 1024,
          "output_dtype": "float", "truncation": True, "input_types": {"pieces": "document", "questions": "query"},
          "max_texts": 128, "max_bge_tokens": 60000, "build_budget": 6000000, "lane_cap": 40000000, "timeout": 120,
          "retries": 6, "bars": {"heldout": 22, "github": 22, "r10": 28}, "workers": 8}


def test_pin_gate_refuses_a_changed_voyage_setting_and_hs_changed_settings(monkeypatch):
    """Break (P, bad 23): a Voyage settings literal changed (dims 2048) accepted, live or against the value pinned at
    parity (`pinned`), or refused with another gate's text; H's own pins (tokenizer sha256, RRF_PER_LEG 49) no
    longer checked. Live H pins come from the real modules; the Voyage settings are hand literals of the brief."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine
    R, RR, W = engine.R, engine.RR, engine.W
    live = {"embed": _json(os.path.join(SOURCE, "result.json"))["settings"]["embed"],
            "tokenizer_sha256": _sha_file(R.TOKENIZER), "RRF_K": R.RRF_K, "RRF_PER_LEG": R.RRF_PER_LEG,
            "DEPTH": RR.DEPTH, "LEG_DEPTH": W.LEG_DEPTH, "LIMIT": R.LIMIT, "cap": 512,
            "bm25_sha256": _sha_file(os.path.join(LAB, "shared", "bm25.py")), "voyage": copy.deepcopy(VOYAGE)}
    assert [live[k] for k in ("RRF_K", "RRF_PER_LEG", "DEPTH", "LEG_DEPTH", "LIMIT")] == [60, 50, 50, 200, 512]
    dims = dict(live, voyage=dict(VOYAGE, output_dimension=2048))
    got = {"dims": _first(_refusal(V.pin_gate, dims), 2),
           "pinned": _first(_refusal(V.pin_gate, live, pinned=dict(VOYAGE, output_dimension=2048)), 2),
           "tokenizer": _first(_refusal(V.pin_gate, dict(live, tokenizer_sha256="0" * 64)), 2),
           "per-leg": _first(_refusal(V.pin_gate, dict(live, RRF_PER_LEG=49)), 2)}
    assert (V.pin_gate(copy.deepcopy(live), pinned=copy.deepcopy(VOYAGE)), got) == ("ok", {
        "dims": ["pin", "voyage"], "pinned": ["pin", "voyage"], "tokenizer": ["pin", "tokenizer"],
        "per-leg": ["pin", "keyword"]})


def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_read_once_refuses_unseen_sets_before_a_matching_dev_verdict_and_before_any_open(tmp_path, capsys):
    """Break (O, bad 24): held-out, GitHub or r10 allowed before `dev-verdict.json` exists (or decided only after an
    open: the folder does not exist, so a late gate raises FileNotFoundError); dev refused; a verdict accepted whose
    run-2 dev sha256 is wrong, whose `part4.holds` is false, or whose brief, base brief, ruling or voyage_v1.py
    sha256 is not the live file's (`brief-changed`); `judge --sets dev,heldout` accepted."""
    missing = tmp_path / "never-made"
    early = []
    for name in ("heldout", "github", "r10"):
        try:
            early.append(_first(_refusal(V.read_once, str(missing), name)))
        except FileNotFoundError:
            early.append("FileNotFoundError")
    dev = V.read_once(str(missing), "dev")
    run = tmp_path / "run"
    s1 = _write(run / "run-1" / "dev" / "result.json", {"questions": {"D1": {"hit5": True}}})
    s2 = _write(run / "run-2" / "dev" / "result.json", {"questions": {"D1": {"hit5": False}}})
    good = {"voyage_v1_sha256": _sha_file(V.__file__), "brief_sha256": _sha_file(BRIEF),
            "base_sha256": _sha_file(BASE_BRIEF), "ruling_sha256": _sha_file(RULING),
            "result_sha256": {"run-1/dev/result.json": s1, "run-2/dev/result.json": s2}, "part4": {"holds": True}}
    _write(run / "dev-verdict.json", good)
    after = V.read_once(str(run), "heldout")
    wrong = []
    for doc in (dict(good, result_sha256={"run-1/dev/result.json": s1, "run-2/dev/result.json": "0" * 64}),
                dict(good, part4={"holds": False}), dict(good, brief_sha256="0" * 64),
                dict(good, base_sha256="0" * 64), dict(good, ruling_sha256="0" * 64),
                dict(good, voyage_v1_sha256="0" * 64)):
        (run / "dev-verdict.json").unlink()
        _write(run / "dev-verdict.json", doc)
        wrong.append(_first(_refusal(V.read_once, str(run), "heldout")))
    capsys.readouterr()
    rc = V.main(["judge", "--run", str(run), "--sets", "dev,heldout"])
    mixed = [ln.split(" ")[:2] for ln in capsys.readouterr().out.splitlines() if ln.startswith("BLOCKED")]
    assert (early, dev, after, wrong) == (["read-once"] * 3, "dev", "heldout", ["read-once"] * 6)
    assert (rc, mixed) == (1, [["BLOCKED", "sets-mixed"]])


def _tree(root):
    out = []
    for folder, dirs, files in os.walk(root):
        out += [os.path.relpath(os.path.join(folder, n), root) for n in dirs + files]
    return sorted(out)


@pytest.fixture
def tripwires(monkeypatch):
    """`engine.start` (engine.py:102), `engine.scorecache.ScoreCache` (engine.py:198), `score_r10._setup`
    (score_r10.py:209) and `voyage_v1.make_send` (the only builder of a paid sender) replaced by tripwires that
    record their name and raise TripwireHit. Returns the list of names hit."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "r8"))
    import engine
    import score_r10
    hits = []
    monkeypatch.setattr(engine, "start", _trip(hits, "E.start"))
    monkeypatch.setattr(engine.scorecache, "ScoreCache", _trip(hits, "ScoreCache"))
    monkeypatch.setattr(score_r10, "_setup", _trip(hits, "_setup"))
    monkeypatch.setattr(V, "make_send", _trip(hits, "make_send"))
    return hits


def _main(argv):
    """(rc, tripwire name or None): main's return code, or the tripwire that stopped it."""
    try:
        return V.main(argv), None
    except TripwireHit as err:
        return None, str(err)


def _argv(step, run, source=SOURCE, base=R10_BASE, h=H_RUN):
    common = ["--source", source, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--base", base, "--h", h]
    qs = ["--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9]
    return {"parity": ["parity"] + common + ["--run", run],
            "precheck": ["precheck", "--h", h, "--run", run] + qs,
            "smoke": ["smoke", "--h", h, "--run", run],
            "embed": ["embed", "--h", h, "--run", run, "--n", "1"] + qs,
            "build": ["build", "--source", source, "--manifest-r9", MANIFEST_R9, "--h", h, "--run", run, "--n", "1"],
            "score": ["score"] + common + ["--run", run, "--n", "1", "--sets", "dev"],
            "judge": ["judge", "--run", run, "--sets", "dev"],
            "report": ["report", "--run", run]}[step]


STEPS = ("parity", "precheck", "smoke", "embed", "build", "score", "judge", "report")


def test_paid_and_scoring_steps_refuse_an_existing_store_or_cache_before_setup_or_a_paid_sender(tmp_path, capsys,
                                                                                               monkeypatch, tripwires):
    """Break (C, bad 25): `score` accepting a run-1/dev/ whose jina-cache.jsonl exists (ScoreCache would reuse or
    truncate it); `embed` accepting an existing write-once target (vectors.npy or query-vectors.json: run.sh reruns a
    crashed step, which would pay first and fail on write); `build` accepting an existing pieces.json; any of them
    refusing only after `_setup`, E.start, a ScoreCache open or a paid sender (tripwires), or changing the file; or
    the guard refusing when no such file exists (those calls may stop later, never with the cache or store text)."""
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    run = tmp_path / "run"
    index = run / "run-1" / "index"
    cache = run / "run-1" / "dev" / "jina-cache.jsonl"
    cache.parent.mkdir(parents=True)
    index.mkdir(parents=True)
    got = []
    for path, step in ((cache, "score"), (index / "vectors.npy", "embed"), (index / "query-vectors.json", "embed"),
                       (index / "pieces.json", "build")):
        path.write_text('{"hand": 1}\n')
        got.append(_main(_argv(step, str(run))) + (_first(capsys.readouterr().out, 2), path.read_text()))
        path.unlink()
    later = []
    for step in ("score", "embed", "build"):
        rc = _main(_argv(step, str(run)))
        out = capsys.readouterr().out
        later.append((rc[0] == 0, "cache-exists" in out or "store-exists" in out))
    assert got == [(1, None, ["BLOCKED", "cache-exists"], '{"hand": 1}\n'),
                   (1, None, ["BLOCKED", "store-exists"], '{"hand": 1}\n'),
                   (1, None, ["BLOCKED", "store-exists"], '{"hand": 1}\n'),
                   (1, None, ["BLOCKED", "store-exists"], '{"hand": 1}\n')]
    assert (later, tripwires) == ([(False, False)] * 3, [])


def test_every_step_refuses_a_run_inside_hs_ns_or_the_r10_base_folder_before_setup(tmp_path, capsys, monkeypatch,
                                                                                  tripwires):
    """Break (B, bad 26): a --run inside H's run (the base), N's source run or the r10-base run (a new subfolder, the
    folder itself, its run-1/) accepted by any step, or refused only after `_setup`, E.start, a ScoreCache open or a
    paid sender (tripwires), or anything created under those folders; a --source or --h other than the pinned one
    accepted. The three folders are monkeypatched to tmp copies, so a broken build can write only into tmp."""
    src, base, h = tmp_path / "source", tmp_path / "r10-base", tmp_path / "h-run"
    (src / "freeze").mkdir(parents=True)
    (src / "result.json").write_text("{}\n")
    (base / "run-1").mkdir(parents=True)
    (base / "run-1" / "result.json").write_text("{}\n")
    (h / "run-1" / "index").mkdir(parents=True)
    (h / "run-1" / "index" / "texts.json").write_text("[]\n")
    monkeypatch.setattr(V, "SOURCE_RUN", str(src))
    monkeypatch.setattr(V, "R10_BASE", str(base))
    monkeypatch.setattr(V, "H_RUN", str(h))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    before = _tree(tmp_path)
    got = []
    for step in STEPS:
        for run in (src / "x", src, h / "x", h / "run-1", base / "x", base / "run-1"):
            rc, trip = _main(_argv(step, str(run), str(src), str(base), str(h)))
            got.append((step, rc, trip, _first(capsys.readouterr().out, 2)))
    assert got == [(step, 2, None, ["BLOCKED", "out-inside"]) for step in STEPS for _ in range(6)]
    other_src = _main(_argv("build", str(tmp_path / "run"), str(tmp_path / "other"), str(base), str(h)))
    out_src = _first(capsys.readouterr().out, 2)
    other_h = _main(_argv("embed", str(tmp_path / "run"), str(src), str(base), str(tmp_path / "other")))
    out_h = _first(capsys.readouterr().out, 2)
    assert ((other_src, out_src), (other_h, out_h)) == (((1, None), ["BLOCKED", "source"]),
                                                        ((1, None), ["BLOCKED", "h-run"]))
    assert (_tree(tmp_path), tripwires) == (before, [])


# --- Guard for every test in this file (review BLOCK, REVIEW-V1-RED-TESTS.md:83) ------------------------------------

_HOOK = []


@pytest.fixture(autouse=True)
def _no_network_and_tmp_paths(tmp_path, monkeypatch):
    """Break it stops: a GREEN draft that builds its sender without `make_send` (or a `make_send` that ignores
    `opener`) reaching ai.mongodb.com from a unit test, reading the real key, or appending to the real ledger or
    cache. (1) `retrieval.no_network()` is installed once (shared/retrieval.py:241-247, the e2e file's guard): an
    audit hook that refuses every socket connect and name lookup, whatever library opens it, with `network refused`;
    an audit hook cannot be removed, so it stays on for the rest of this process (no unit test needs a socket). A
    refused attempt the code swallows still fails the test here at teardown. (2) `V.KEY_PATH`, `V.LEDGER` and
    `V.CACHE` point under tmp_path; the key file holds HAND_KEY only. T15 still sets its own `LEDGER`."""
    import retrieval as R
    if not _HOOK:
        R.no_network()
        _HOOK.append(True)
    seen = len(R.NETWORK_CALLS)
    guard = tmp_path / "guard"
    guard.mkdir()
    key = guard / "api_key"
    key.write_text(HAND_KEY)
    os.chmod(key, 0o600)
    monkeypatch.setattr(V, "KEY_PATH", str(key))
    monkeypatch.setattr(V, "LEDGER", str(guard / "voyage-ledger.jsonl"))
    monkeypatch.setattr(V, "CACHE", str(guard / "voyage-cache" / "voyage-code-4.jsonl"))
    yield
    tried = R.NETWORK_CALLS[seen:]
    if tried:
        pytest.fail(f"network refused in a unit test: {len(tried)} attempt(s), first {tried[0]}")
