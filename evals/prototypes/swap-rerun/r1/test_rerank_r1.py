"""R1 tests (.venv-app), all tagged `new` (LANE-R1.md "What varies"): R1a's list and scoring path, parity on a real
question, the rerank-3 request and reply, the arm inputs, the request cap, the token throttle, parallel order, the 429
pause, the near-tie repeat rule, and the money, secret and wrong-input guards. Each test names the break it catches.
Expectations are hand-worked literals. No test makes a real network call: `send` is a double at the HTTP boundary
returning hand JSON in the shape of a rerank reply; the real key file is never read (a hand key in tmp only)."""
import json
import os
import re
import sys
import threading
import time
import urllib.error

import pytest

sys.dont_write_bytecode = True
import rerank_r1 as R1  # noqa: E402

V = R1.V
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
RUNS = os.path.join(LAB, "shared/data/runs")
V1_RUN = os.path.join(RUNS, "20261126-165810-p4-v1-fast")
H_RUN = os.path.join(RUNS, "20261125-184640-p4-r8-h-n")
HAND_KEY = "pa-HANDKEYxq7Rz0123456789abcdefghijklmnopqrstu"  # a hand key string, never the real one
WAIT = 5


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except V.Blocked as err:
        return str(err)
    return "no refusal"


def _first(msg, n=1):
    return msg.split(" ")[:n] if n > 1 else msg.split(" ")[0]


def _piece(pid, file, start, end, repo="flask"):
    return {"id": pid, "repo": repo, "file": file, "start_line": start, "end_line": end, "read_end_line": end}


# Hand pieces: A (app.py 1-10) and A2-A4 (app.py 2-11 .. 4-13) overlap, so collapse keeps A only; B-F sit in their own
# files; G (gold.py 20-30) holds the answer span 25-26.
HAND = {p["id"]: p for p in [_piece("A", "app.py", 1, 10)] + [_piece(f"A{i}", "app.py", i, i + 9) for i in range(2, 5)]
        + [_piece(x, f"{x.lower()}.py", 1, 9) for x in "BCDEF"] + [_piece("G", "gold.py", 20, 30)]}
GOLD = {"id": "D-1", "repo": "flask", "language": "python", "file": "gold.py", "start_line": 25, "end_line": 26,
        "question": "where is the gold?"}


# --- middle -----------------------------------------------------------------------------------------------------------

def test_r1a_keeps_voyages_order_and_scores_through_collapse_and_the_span_hit_rule():
    """Break (middle 1): R1a re-sorting the vec-leg list (by id: A A2 A3 A4 B C D E F G collapses to A B C D E, a miss;
    reversed: G is collapsed 5th), the hit judged on the raw `ranked[:5]` (A A2 A3 A4 B: no hit, though collapse drops
    A2-A4 and lifts G to collapsed rank 3), or `scores` not `50 - i`. Hand: Voyage order A A2 A3 A4 B G C D E F ->
    collapsed top 5 A B G C D, first_hit_rank 3, hit5 True; scores 50..41."""
    order = ["A", "A2", "A3", "A4", "B", "G", "C", "D", "E", "F"]
    row = R1.r1a_row(GOLD, order, HAND)
    got = {k: row.get(k) for k in ("fused", "ranked", "scores", "hit5", "first_hit_rank")}
    assert got == {"fused": order, "ranked": order, "scores": [50, 49, 48, 47, 46, 45, 44, 43, 42, 41],
                   "hit5": True, "first_hit_rank": 3}


def _real_dev(qids):
    """V1 run 1's saved dev rows and the r9 dev records for `qids` (read only)."""
    rows = json.load(open(os.path.join(V1_RUN, "run-1/dev/result.json"), encoding="utf-8"))["questions"]
    recs = {q["id"]: q for q in json.load(open(os.path.join(LAB, "swap-rerun/questions/queries-r9-dev.json"),
                                               encoding="utf-8"))["queries"]}
    return {q: (recs[q], rows[q]) for q in qids}


def test_parity_v1s_real_ranked_lists_reproduce_v1s_saved_hit5_and_first_hit_rank():
    """Break (middle 2): the scoring path not V1's (raw `ranked[:5]`: R4-javascript-17's gold piece sits at raw rank
    7, so a raw check says miss; R4-tsx-07's gold piece sits at raw rank 5 but overlaps a higher kept piece, so a raw
    check says hit), `read_end_line` not derived from the pinned offsets (pieces.json has none: KeyError), or pieces
    looked up by the wrong id. Hand literals from V1's saved run-1/dev/result.json: (True, 4) and (False, None)."""
    real = _real_dev(["R4-javascript-17", "R4-tsx-07"])
    pieces = json.load(open(os.path.join(V1_RUN, "run-1/index/pieces.json"), encoding="utf-8"))
    by_id = R1.pieces_by_id(pieces)
    got = {q: R1.score_list(rec, row["ranked"], by_id) for q, (rec, row) in real.items()}
    assert got == {"R4-javascript-17": (True, 4), "R4-tsx-07": (False, None)}


IDS = [f"p{i:02d}" for i in range(49, -1, -1)]  # hand candidate ids p49 .. p00 (not sorted ascending)
TMAP = {f"p{i:02d}": f"text of piece {i}" for i in range(50)}
TMAP.update({f"q{i:02d}": f"other text {i}" for i in range(50)})


def test_the_rerank_request_holds_rerank_3_top_k_50_truncation_on_the_docs_in_input_order_and_the_question():
    """Break (middle 3): another model (rerank-3-lite, rerank-2.5), `top_k` under 50 (the tail comes back unscored),
    truncation off (a long piece is refused), documents sorted or deduped instead of kept in candidate order, a doc
    text from the wrong id, or the query not the question text jina saw (e.g. with an instruction prefix).
    Hand body: candidates p49 .. p00 -> documents "text of piece 49" .. "text of piece 0"."""
    rec = dict(GOLD, question="how does the router pick a handler?")
    body = R1.arm_request("r1b", rec, {"id": "D-1", "vector": IDS}, {"fused": []}, TMAP)
    assert body == {"query": "how does the router pick a handler?",
                    "documents": [f"text of piece {i}" for i in range(49, -1, -1)],
                    "model": "rerank-3", "top_k": 50, "truncation": True}


def _rr(pairs, tokens=123, model="rerank-3"):
    """A hand 200 reply in the shape of a Voyage rerank response (docs.voyageai.com/reference/reranker-api, read
    2026-11-26: `object`, `data[{relevance_score, index}]`, `model`, `usage.total_tokens`), `pairs` in reply order."""
    return 200, json.dumps({"object": "list", "data": [{"relevance_score": s, "index": i} for i, s in pairs],
                            "model": model, "usage": {"total_tokens": tokens}})


def test_the_reply_handler_ranks_by_score_with_ties_by_input_position_and_keeps_scores_by_input():
    """Break (middle 4): the reply order trusted as the ranking (3 0 4 1 2 here), ties left in reply order (0 4 2,
    not 0 2 4) or broken by index descending, scores stored by reply position instead of by input position, or usage
    not read. Hand: scores by input [0.5, 0.7, 0.5, 0.9, 0.5] -> ranked positions 3 1 0 2 4; tokens 123."""
    _status, text = _rr([(3, 0.9), (0, 0.5), (4, 0.5), (1, 0.7), (2, 0.5)])
    assert R1.check_reply(text, 5) == ([3, 1, 0, 2, 4], [0.5, 0.7, 0.5, 0.9, 0.5], 123)


def test_r1b_and_r1a_take_voyages_vec_leg_and_r1c_takes_v1s_fused_50():
    """Break (middle 5): R1b fed V1's `fused` (keyword merge kept), R1c fed the vec leg (merge dropped), R1a not the
    vec leg, or an unknown arm accepted. Hand: vec leg p49 .. p00, fused q00 .. q49 (disjoint ids)."""
    vec, fused = {"id": "D-1", "vector": IDS}, {"fused": [f"q{i:02d}" for i in range(50)]}
    b = R1.arm_request("r1b", GOLD, vec, fused, TMAP)
    c = R1.arm_request("r1c", GOLD, vec, fused, TMAP)
    assert (b.get("documents"), c.get("documents"), R1.arm_candidates("r1a", vec, fused),
            _refusal(R1.arm_candidates, "r1d", vec, fused).split(" ")[:2]) == (
        [f"text of piece {i}" for i in range(49, -1, -1)], [f"other text {i}" for i in range(50)], IDS,
        ["arm", "r1d"])


def _counter(table):
    """A bge count at the tokenizer boundary, keyed by the exact text; an unlisted text fails the test loudly."""
    def count(text):
        if text not in table:
            raise AssertionError(f"count asked for an unlisted text {text!r}")
        return table[text]
    return count


# --- edges ------------------------------------------------------------------------------------------------------------

def test_precheck_passes_a_request_of_exactly_550000_and_stops_one_of_550001():
    """Break (edge 6): the cap written `>=` (550,000 refused) or not checked (550,001 passes), a long doc not capped
    at 32,000 (17 docs of 40,000 would make 680,170), the query's tokens not added per doc, or the stop not naming the
    question. Hand: query 10 tokens; 17 docs of 40,000 -> 17 x (32,000 + 10) = 544,170; one more doc of 5,820 ->
    + 5,830 = 550,000; of 5,821 -> 550,001."""
    count = _counter({"q": 10, "big": 40000, "mid": 5820, "mid1": 5821})
    ok = {"D-1": {"query": "q", "documents": ["big"] * 17 + ["mid"]}}
    over = {"D-1": ok["D-1"], "D-2": {"query": "q", "documents": ["big"] * 17 + ["mid1"]}}
    got = R1.request_cap(ok, count)
    assert ((got or {}).get("max"), (got or {}).get("total"), _first(_refusal(R1.request_cap, over, count), 3)) == (
        550000, 550000, ["rerank", "request-cap", "D-2"])


def _body(query, docs):
    """A hand-written rerank request body (LANE-R1.md client rule 1)."""
    return {"query": query, "documents": list(docs), "model": "rerank-3", "top_k": 50, "truncation": True}


class _Clock:
    """A hand clock: `sleep(s)` moves `now` on by s; nothing really waits."""

    def __init__(self):
        self.now, self.lock = 0.0, threading.Lock()

    def clock(self):
        with self.lock:
            return self.now

    def sleep(self, seconds):
        with self.lock:
            self.now += seconds


def _all(send, bodies, ledger, estimates, workers=1, clock=None, sleep=None, build="R/r1b/run-1/dev"):
    return R1.rerank_all(send, bodies, estimates, ledger=str(ledger), build=build, pass_estimate=sum(estimates),
                         sleep=sleep or (lambda s: None), clock=clock or (lambda: 0.0), workers=workers)


def test_the_throttle_keeps_every_rolling_60_s_window_at_or_under_1000000_tokens(tmp_path):
    """Break (edge 7): no throttle (all 60 sends at t 0: 1,115,460 tokens in one window, over half of rerank-3's
    2,000,000 TPM), a window of the wrong length, a request counted only after its reply, or the limit compared with
    `<` (53 x 18,591 = 985,323 fits; a 54th makes 1,003,914). Hand: 60 requests of 18,591 tokens on a hand clock ->
    sends at t 0 x 53, then t 60 x 7 (the first 53 leave the window at t 60)."""
    clk, times = _Clock(), []

    def send(body):
        times.append(clk.clock())
        return _rr([(0, 0.2), (1, 0.1)], tokens=18591)
    bodies = [_body(f"q{i}", ["a", "b"]) for i in range(60)]
    out, usage = _all(send, bodies, tmp_path / "ledger.jsonl", [18591] * 60, clock=clk.clock, sleep=clk.sleep)
    worst = max((sum(18591 for u in times if t <= u < t + 60) for t in times), default=0)
    assert (times, worst, usage["requests"], usage["total_tokens"]) == ([0.0] * 53 + [60.0] * 7, 985323, 60,
                                                                       1115460)


class _Server:
    """A thread-safe HTTP-boundary double: counts calls in flight and their maximum, records each body's query in call
    and reply order, and replies by `script(body, call_number)`."""

    def __init__(self, script):
        self.script, self.lock = script, threading.Lock()
        self.now = self.max = self.calls = 0
        self.started, self.replied = [], []

    def __call__(self, body):
        with self.lock:
            self.now += 1
            self.calls += 1
            n = self.calls
            self.max = max(self.max, self.now)
            self.started.append(body["query"])
        try:
            return self.script(body, n)
        finally:
            with self.lock:
                self.now -= 1
                self.replied.append(body["query"])


def test_4_workers_replying_out_of_order_give_the_same_result_bytes_as_1_worker(tmp_path):
    """Break (edge 8): results placed in reply order instead of input order (later bodies reply first here), a reply
    lost or doubled when two land together, the pool not really parallel (max in flight 1), or usage not summed.
    Hand: body i (query qi, docs a b): odd i -> scores a 0.4, b 0.5 -> order [1, 0]; even i -> a 0.6, b 0.5 -> [0, 1];
    usage 2 per body, 16 bodies -> 32."""
    def script(body, n):
        i = int(body["query"][1:])
        time.sleep(0.01 * (16 - i))
        return _rr([(1, 0.5), (0, 0.4 if i % 2 else 0.6)], tokens=2)
    bodies = [_body(f"q{i}", ["a", "b"]) for i in range(16)]
    fast = _Server(script)
    out4, use4 = _all(fast, bodies, tmp_path / "l4.jsonl", [2] * 16, workers=4)
    out1, use1 = _all(_Server(script), bodies, tmp_path / "l1.jsonl", [2] * 16, workers=1)
    want = [[[1, 0], [0.4, 0.5]] if i % 2 else [[0, 1], [0.6, 0.5]] for i in range(16)]
    assert (fast.replied != fast.started, fast.max, json.dumps(out4) == json.dumps(want),
            json.dumps(out1) == json.dumps(want), use4["total_tokens"], use1["total_tokens"]) == (
        True, 4, True, True, 32, 32)


def _background(fn):
    """Run fn() on a thread; returns (thread, box) where box holds its result or exception."""
    box = {}

    def go():
        try:
            box["result"] = fn()
        except BaseException as err:  # noqa: BLE001 - handed back to the test
            box["error"] = err
    th = threading.Thread(target=go, daemon=True)
    th.start()
    return th, box


def test_a_429_on_one_worker_pauses_every_worker_until_its_wait_returns(tmp_path):
    """Break (edge 9): a 429 that pauses only its own worker (the other 3 go on sending bodies 5-16 during the wait,
    hitting the rate limit again), or a 429 not retried. The first 4 calls are in flight together (barrier); body q2's
    first call gets 429, the other 3 reply 200 after 0.2 s. The injected sleep blocks on an event; while it blocks, no
    send may start: 4 calls. After it returns, every body is sent: 16 + 1 retry = 17 calls, one wait of 2 s."""
    gate = threading.Barrier(4, timeout=WAIT)
    slept, release, waits = threading.Event(), threading.Event(), []

    def script(body, n):
        if n <= 4:
            try:
                gate.wait()
            except threading.BrokenBarrierError:
                pass
        if body["query"] == "q2" and n <= 4:
            return 429, json.dumps({"detail": "Rate limit exceeded, please slow down"})
        time.sleep(0.2)
        return _rr([(0, 0.2), (1, 0.1)], tokens=1)

    def sleep(seconds):
        waits.append(seconds)
        slept.set()
        release.wait(WAIT)
    server = _Server(script)
    th, box = _background(lambda: _all(server, [_body(f"q{i}", ["a", "b"]) for i in range(16)],
                                       tmp_path / "ledger.jsonl", [1] * 16, workers=4, sleep=sleep))
    slept.wait(WAIT + 1)
    time.sleep(0.5)
    during = server.calls
    release.set()
    th.join(WAIT * 4)
    out, usage = box.get("result", ([], {}))
    assert (repr(box.get("error")), during, server.calls, waits, len(out), usage.get("retries")) == (
        "None", 4, 17, [2], 16, 1)


def _put(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))


CANDS = ["F", "E", "D", "C", "B", "G", "A"]  # input (fused) order; G holds the gold span
S_ONE = {"F": 0.30, "E": 0.40, "D": 0.50, "C": 0.60, "B": 0.9000, "G": 0.8996, "A": 0.10}


def _order(score):
    """Hand ranking: positions in CANDS by score, highest first (no ties in these hands)."""
    return sorted(range(len(CANDS)), key=lambda k: -score[CANDS[k]])


def _arm_run(root, two_scores):
    """Hand R1b runs: run 1 and run 2 result.json built by R1.rerank_row from hand reply scores (by input)."""
    rec2 = dict(GOLD, id="D-2")
    for folder, s in (("run-1", S_ONE), ("run-2", two_scores)):
        rows = {r["id"]: R1.rerank_row(r, CANDS, [x[c] for c in CANDS], _order(x), HAND)
                for r, x in ((GOLD, s), (rec2, S_ONE))}
        _put(root / folder / "dev" / "result.json", {"set": "dev", "questions": rows})
    return root


def test_a_near_tie_swap_in_run_2_passes_and_a_swap_across_a_real_gap_stops_as_api_noise(tmp_path, capsys):
    """Break (edge 10): exact equality of the ordered top 5 kept (the near tie refused), `scores` stored by ranked
    position instead of by input position (drift and gaps read for the wrong ids), relevance_score not used as
    `scores`, or a swap across a real gap passed. D-1 run 1: B 0.9000, G 0.8996 (gap 0.0004) -> collapsed B G C D E.
    Near tie: run 2 B 0.8997, G 0.8999 (swapped), D 0.501 -> drift 0.001 > 0.0004 -> pass, level same-set, 1 swap.
    Real gap: run 2 swaps B and G with no other move -> drift 0.0003 <= 0.0004 -> `api-noise dev 1 questions`."""
    near = _arm_run(tmp_path / "near", dict(S_ONE, B=0.8997, G=0.8999, D=0.501))
    capsys.readouterr()
    try:
        got = R1.repeat_check(str(near), "dev", HAND)
    except V.Blocked as err:
        got = {"blocked": str(err)}
    line = [ln for ln in capsys.readouterr().out.splitlines() if ln.startswith("REPEAT dev")]
    far = _arm_run(tmp_path / "far", dict(S_ONE, B=0.8997, G=0.8999))
    msg = _refusal(R1.repeat_check, str(far), "dev", HAND)
    assert ((got or {}).get("level"), len((got or {}).get("near_tie_swaps", [])), line,
            (near / "run-2/dev/repeat-pass.json").exists(), _first(msg, 4),
            (far / "run-2/dev/repeat-pass.json").exists()) == (
        "same-set", 1, ["REPEAT dev level same-set drift 0.001 near-tie-swaps 1 near-tie-flips 0"], True,
        ["api-noise", "dev", "1", "questions"], False)


# --- bad ----------------------------------------------------------------------------------------------------------------

def _ledger_seed(path, rows, tokens, build="old/run-1"):
    """Hand ledger lines in the LANE-V1.md rule-5 format (one JSON object per line)."""
    line = json.dumps({"ts": 0, "build": build, "tokens": tokens, "kind": "usage"}) + "\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line * rows)


def test_the_40m_lane_cap_stops_before_the_first_send_when_the_ledger_is_at_39990000(tmp_path):
    """Break (bad 11): the lane-cap gate skipped or run after the send (one paid request past the cap), the ledger
    read from a per-arm file (sees 0), or the cap taken as 9,000,000 / 50,000,000. Hand: ledger 39,990,000 + estimate
    18,591 = 40,008,591 > 40,000,000 -> `voyage lane-cap`, 0 sends, ledger unchanged; 39,981,409 + 18,591 =
    40,000,000 exactly -> sent once (ties pass), ledger 39,981,409 + 18,591 usage = 40,000,000."""
    over, edge = tmp_path / "over.jsonl", tmp_path / "edge.jsonl"
    _ledger_seed(over, 1, 39990000)
    _ledger_seed(edge, 1, 39981409)
    s_over, s_edge = _Server(lambda b, n: _rr([(0, 0.2), (1, 0.1)], 18591)), _Server(
        lambda b, n: _rr([(0, 0.2), (1, 0.1)], 18591))
    msg = _refusal(_all, s_over, [_body("q0", ["a", "b"])], over, [18591])
    ok = _refusal(_all, s_edge, [_body("q0", ["a", "b"])], edge, [18591])
    assert (_first(msg, 2), s_over.calls, V.ledger_total(str(over)), ok, s_edge.calls, V.ledger_total(str(edge))) == (
        ["voyage", "lane-cap"], 0, 39990000, "no refusal", 1, 40000000)


FIFTY = [(i, 1.0 - i / 100) for i in range(50)]
BAD_REPLIES = {"49 results": FIFTY[:49],
               "index 3 twice, 7 missing": [(3 if i == 7 else i, s) for i, s in FIFTY],
               "a NaN score": [(i, float("nan") if i == 9 else s) for i, s in FIFTY]}


@pytest.mark.parametrize("case", sorted(BAD_REPLIES))
def test_a_short_repeated_or_non_finite_rerank_reply_stops_as_rerank_response_without_a_retry(tmp_path, case):
    """Break (bad 12): a reply with 49 results accepted (one candidate silently unranked), a repeated index accepted
    (one candidate ranked twice, one lost), a NaN score accepted (sorts anywhere), the bad reply retried (paid again),
    or its tokens not charged. Hand: 50 docs, estimate 100 -> `rerank response`, 1 send, ledger 100."""
    ledger = tmp_path / "ledger.jsonl"
    server = _Server(lambda b, n: _rr(BAD_REPLIES[case], tokens=90))
    msg = _refusal(_all, server, [_body("q0", [f"d{i}" for i in range(50)])], ledger, [100])
    assert (_first(msg, 2), server.calls, V.ledger_total(str(ledger))) == (["rerank", "response"], 1, 100)


ENDPOINT_REPLIES = {"404": (404, json.dumps({"detail": "Not Found"})),
                    "400": (400, json.dumps({"detail": "Model rerank-3 is not supported. Supported models are "
                                                       "rerank-2.5, rerank-2.5-lite."}))}


@pytest.mark.parametrize("status", sorted(ENDPOINT_REPLIES))
def test_a_404_or_a_400_naming_the_model_in_smoke_stops_as_rerank_endpoint_with_no_retry_and_no_other_model(
        tmp_path, status):
    """Break (bad 13): the 404 retried (paid nothing, but hides a wrong path), a fallback to another model or host
    (rerank-2.5 tried after rerank-3 fails), the 400 read as a token limit and split, or the stop word not `rerank
    endpoint <status>`. Hand: every reply is the given status -> 1 send, its model rerank-3, stop at once."""
    server = _Server(lambda b, n: ENDPOINT_REPLIES[status])
    seen = []

    def send(body):
        seen.append(body.get("model"))
        return server(body)
    msg = _refusal(R1.smoke, send, lambda t: 10, str(tmp_path / "ledger.jsonl"), "R/smoke",
                   sleep=lambda s: None)
    assert (_first(msg, 3), server.calls, seen) == (["rerank", "endpoint", status], 1, ["rerank-3"])


def test_the_key_is_read_at_request_time_and_never_reaches_a_log_line_the_ledger_or_an_error_message(tmp_path,
                                                                                                     capsys):
    """Break (bad 14): the key read when the sender is built (the key file does not exist yet then), the header not
    `Bearer <key>`, the embeddings URL or another host, a timeout other than 120 s, or the key (or its first 8
    characters) in a printed line, the ledger or the stop message, when the HTTP layer raises an error whose text holds
    the request headers. Hand: URLError on every try -> 7 sends (6 retries), stop `voyage URLError`."""
    key = tmp_path / "api_key"
    seen = []

    def opener(request, timeout=None):
        seen.append((request.full_url, request.get_method(), request.get_header("Authorization"), timeout,
                     json.loads(request.data)))
        raise urllib.error.URLError(f"connection refused; request headers {request.header_items()}")
    send = R1.make_send(str(key), opener=opener)
    key.write_text(HAND_KEY)
    os.chmod(key, 0o600)
    body = _body("q0", ["a", "b"])
    ledger = tmp_path / "ledger.jsonl"
    msg = _refusal(_all, send, [body], ledger, [3])
    out = capsys.readouterr()
    text = msg + out.out + out.err + (ledger.read_text() if ledger.exists() else "")
    assert (_first(msg, 2), HAND_KEY in text, HAND_KEY[:8] in text, len(seen)) == (["voyage", "URLError"], False,
                                                                                   False, 7)
    assert seen[0] == ("https://ai.mongodb.com/v1/rerank", "POST", "Bearer " + HAND_KEY, 120, body)


def test_network_guard_allows_only_ai_mongodb_com_443_and_only_in_smoke_and_rerank():
    """Break (bad 15): the guard allowing any host (api.voyageai.com, which answers 403 to this key, or a typo host),
    port 80 (the key in clear), or any host at all in parity, precheck, score, replay, repeat-check, judge or report
    (those steps must make 0 network calls). Hand table: smoke and rerank allow only ai.mongodb.com:443."""
    hosts = (("ai.mongodb.com", 443), ("api.voyageai.com", 443), ("ai.mongodb.com", 80), ("example.com", 443))
    got = {}
    for step in ("smoke", "rerank", "parity", "precheck", "score", "replay", "repeat-check", "judge", "report"):
        guard = R1.net_guard(step)
        got[step] = ["ok" if _refusal(guard, h, p) == "no refusal" else _first(_refusal(guard, h, p))
                     for h, p in hosts]
    paid, refused = ["ok", "network", "network", "network"], ["network"] * 4
    assert got == {"smoke": paid, "rerank": paid, "parity": refused, "precheck": refused, "score": refused,
                   "replay": refused, "repeat-check": refused, "judge": refused, "report": refused}


def _tree(root):
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


def test_a_rerank_pass_asked_to_read_the_cache_is_refused_before_any_send_for_run_2_and_without_a_go_for_run_1(
        tmp_path, monkeypatch, capsys):
    """Break (bad 16): run 2 seeded from run 1's saved replies (`--reuse-cache` accepted: the repeat check would
    compare run 1 with itself and always pass), or run 1 reading the cache without an owner go (LANE-R1.md rule 6),
    or the refusal coming after a send or after a file is written. Hand: both refused, 0 sends, run folder untouched."""
    calls = []
    monkeypatch.setattr(R1, "make_send", lambda *a, **k: (lambda body: calls.append(body) or _rr(FIFTY)))
    run = tmp_path / "run"
    run.mkdir()
    before = _tree(run)
    got = []
    for n in ("2", "1"):
        rc = R1.main(["rerank", "--run", str(run), "--arm", "r1b", "--n", n, "--sets", "dev", "--reuse-cache"])
        got.append((n, rc, _first(capsys.readouterr().out, 2)))
    assert (got, calls, _tree(run)) == ([("2", 1, ["BLOCKED", "reuse-cache"]), ("1", 1, ["BLOCKED", "reuse-cache"])],
                                        [], before)


def test_unseen_score_rerank_replay_or_judge_before_all_three_dev_verdicts_is_refused_with_no_result_written(
        tmp_path, monkeypatch, capsys):
    """Break (bad 17): one arm's unseen sets read as soon as its own dev verdict exists (r1a, r1b here), so the third
    arm's dev verdict could be written after unseen numbers are known; the gate missing from one step; or the
    refusal coming after a send or a write. Hand: r1a and r1b hold dev-verdict.json, r1c does not -> every unseen step
    refused `read-once`, 0 sends, the run folder unchanged."""
    calls = []
    monkeypatch.setattr(R1, "make_send", lambda *a, **k: (lambda body: calls.append(body) or _rr(FIFTY)))
    run = tmp_path / "run"
    for arm in ("r1a", "r1b"):
        _put(run / arm / "dev-verdict.json", {"arm": arm, "part4": {"holds": True}})
    before = _tree(run)
    argvs = [["score", "--arm", "r1a"], ["replay", "--arm", "r1a"], ["rerank", "--arm", "r1b", "--n", "1"],
             ["rerank", "--arm", "r1c", "--n", "2"], ["replay", "--arm", "r1c"], ["repeat-check", "--arm", "r1b"],
             ["judge", "--arm", "r1b"]]
    got = []
    for argv in argvs:
        rc = R1.main(argv[:1] + ["--run", str(run)] + argv[1:] + ["--sets", "heldout,github,r10"])
        got.append((rc, _first(capsys.readouterr().out, 2)))
    assert (got, calls, _tree(run)) == ([(1, ["BLOCKED", "read-once"])] * 7, [], before)


def test_the_text_map_gives_each_candidate_the_text_jina_saw_and_stops_on_an_id_with_no_text():
    """Break (bad 18): a candidate with no piece sent as an empty or `None` document (rerank-3 scores it anyway), a
    piece whose text is not one of the embedded texts.json texts accepted (not the text V1 saw), or the text of a
    different id. Hand: pieces x -> "tx", y -> "ty"; texts.json ["tx", "ty"]; ids y x -> {y: "ty", x: "tx"}; an id z
    with no piece -> `text-map z`; a piece w whose text "tw" is not in texts.json -> `text-map w`."""
    pieces = [{"id": "x", "text": "tx"}, {"id": "y", "text": "ty"}, {"id": "w", "text": "tw"}]
    assert (R1.text_map(pieces, ["tx", "ty"], ["y", "x"]), _first(_refusal(R1.text_map, pieces, ["tx", "ty"],
                                                                            ["x", "z"]), 2),
            _first(_refusal(R1.text_map, pieces, ["tx", "ty"], ["w"]), 2)) == (
        {"y": "ty", "x": "tx"}, ["text-map", "z"], ["text-map", "w"])


# --- guard for every test in this file (copied from test_voyage_v1.py:651-685) ------------------------------------------

_HOOK = []


@pytest.fixture(autouse=True)
def _no_network_and_tmp_paths(tmp_path, monkeypatch):
    """Break it stops: a GREEN draft that builds its sender without `make_send` (or a `make_send` that ignores
    `opener`) reaching ai.mongodb.com from a unit test, reading the real key, or appending to the real ledger or
    cache. (1) `retrieval.no_network()` is installed once (shared/retrieval.py:241-247): an audit hook that refuses
    every socket connect and name lookup, with `network refused`; it stays on for the rest of this process. A refused
    attempt the code swallows still fails the test here at teardown. (2) `V.KEY_PATH`, `V.LEDGER`, `V.CACHE` and
    `R1.CACHE` point under tmp_path; the key file holds HAND_KEY only."""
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
    monkeypatch.setattr(R1, "CACHE", str(guard / "voyage-cache" / "rerank-3.jsonl"))
    yield
    tried = R.NETWORK_CALLS[seen:]
    if tried:
        pytest.fail(f"network refused in a unit test: {len(tried)} attempt(s), first {tried[0]}")
