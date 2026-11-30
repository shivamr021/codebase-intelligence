"""V1-fast tests (.venv-app), all tagged `new` (LANE-V1-FAST.md "What varies"): parallel requests (seam A), the embed
call site (seam B), the run-2 repeat check (seam C), the replay and judge refusals (seam D) and the `workers` pin
(seam E). Each test names the break it catches. Expectations are hand-worked literals. No test makes a real network
call: `send` is a double at the HTTP boundary returning hand JSON in the shape of a Voyage embeddings reply; the real
key file is never read (a hand key in tmp only). Run under the 16G scope command (test 6 loads jina)."""
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import threading
import time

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
WAIT = 3.0  # seconds: every barrier and event wait has this timeout, so serial code fails and never hangs


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except V.Blocked as err:
        return str(err)
    return "no refusal"


def _first(msg, n=1):
    return msg.split(" ")[:n] if n > 1 else msg.split(" ")[0]


def _unit(k, scale=1.0):
    """A hand 1024-vector: `scale` at coordinate k, 0 elsewhere (exact in float32)."""
    return [scale if j == k % 1024 else 0.0 for j in range(1024)]


def _body(texts, kind="document"):
    """A hand-written Voyage request body (LANE-V1.md rule 1)."""
    return {"input": list(texts), "model": "voyage-code-4", "input_type": kind, "output_dimension": 1024,
            "output_dtype": "float", "truncation": True}


def _reply(vectors, tokens):
    """A hand 200 reply in the shape of a Voyage embeddings response."""
    return 200, json.dumps({"object": "list", "data": [{"object": "embedding", "embedding": v, "index": i}
                                                       for i, v in enumerate(vectors)],
                            "model": "voyage-code-4", "usage": {"total_tokens": tokens}})


def _error(status, detail):
    return status, json.dumps({"detail": detail})


def _ledger_seed(path, rows, tokens, build="old/run-1"):
    """Hand ledger lines in the rule-5 format (one JSON object per line)."""
    line = json.dumps({"ts": 0, "build": build, "tokens": tokens, "kind": "usage"}) + "\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line * rows)


def _par(send, bodies, ledger, workers, count=None, estimate=None, sleep=None, build="B/run-1"):
    """request_all at seam A with an injected count (1 bge token per text unless given) and sleep."""
    count = count or (lambda t: 1)
    est = sum(count(t) for b in bodies for t in b["input"]) if estimate is None else estimate
    return V.request_all(send, bodies, count, ledger=str(ledger), build=build, voyage_estimate=est,
                         sleep=sleep or (lambda s: None), workers=workers)


class _Server:
    """A thread-safe HTTP-boundary double: counts calls in flight and their maximum, records each body's first text
    in call order, and replies by `script(body, call_number)`."""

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
            self.started.append(body["input"][0])
        try:
            return self.script(body, n)
        finally:
            with self.lock:
                self.now -= 1
                self.replied.append(body["input"][0])


# --- seam A: parallel send ---------------------------------------------------------------------------------------------

def test_8_workers_replying_out_of_order_give_the_same_vector_bytes_as_1_worker(tmp_path):
    """Break (A, middle 1): results placed in reply order instead of input order (body 1 replies last here), a body's
    vectors lost or doubled when two replies land together, or usage not summed across workers. Hand expectation:
    body i holds texts t{2i}, t{2i+1}; text tj's vector is unit(j); usage 2 per body, 16 bodies -> 32."""
    import numpy as np
    bodies = [_body([f"t{2 * i}", f"t{2 * i + 1}"]) for i in range(16)]

    def script(body, n):
        i = int(body["input"][0][1:]) // 2
        time.sleep(0.01 * (16 - i))  # later bodies reply first
        return _reply([_unit(int(t[1:])) for t in body["input"]], 2)
    fast = _Server(script)
    vecs8, use8 = _par(fast, bodies, tmp_path / "l8.jsonl", workers=8)
    vecs1, use1 = _par(_Server(script), bodies, tmp_path / "l1.jsonl", workers=1)
    want = np.asarray([_unit(j) for j in range(32)], dtype=np.float32).tobytes()
    assert (fast.replied != fast.started, np.asarray(vecs8, dtype=np.float32).tobytes() == want,
            np.asarray(vecs1, dtype=np.float32).tobytes() == want) == (True, True, True)
    assert (use8["total_tokens"], use8["requests"], use1["total_tokens"]) == (32, 16, 32)


def _barrier_script(parties, hold=0.05):
    """The first `parties` calls meet at a threading.Barrier (timeout WAIT, so serial code breaks it and goes on);
    each call then holds `hold` s, so a 9th concurrent call would overlap and be counted."""
    gate = threading.Barrier(parties, timeout=WAIT)

    def script(body, n):
        if n <= parties:
            try:
                gate.wait()
            except threading.BrokenBarrierError:
                pass
        time.sleep(hold)
        return _reply([_unit(1) for _ in body["input"]], 1)
    return script


def test_8_workers_put_exactly_8_requests_in_flight_never_9(tmp_path):
    """Break (A, middle 2): `workers` accepted but the sends still made one at a time (max in flight 1: the barrier
    of 8 breaks after WAIT s), a pool larger than 8 (16 bodies would put 9 or more in flight), or fewer than 8."""
    server = _Server(_barrier_script(8))
    vecs, usage = _par(server, [_body([f"t{i}"]) for i in range(16)], tmp_path / "ledger.jsonl", workers=8)
    assert (server.max, server.calls, len(vecs), usage["requests"]) == (8, 16, 16, 16)


# --- seam B: the embed step entry (voyage_v1.py `embed`), with V.make_send monkeypatched ------------------------------

def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _hand_vec(text):
    """The hand Voyage vector of a text: a unit vector at a coordinate taken from the text's sha256."""
    return _unit(int(_sha(text)[:8], 16))


def _tiny_h(tmp_path, monkeypatch, n):
    """A tmp stand-in for H's index (n short hand texts, its manifest) in place of H's 20795 texts, so the real embed
    step runs in seconds; V.H_RUN, V.H_TEXTS_SHA and V.H_TEXTS follow it (as test_voyage_v1.py:623-625 does for
    H_RUN). The 205 real questions still load from the real manifests."""
    h = tmp_path / "h-run"
    index = h / "run-1" / "index"
    index.mkdir(parents=True)
    texts = [f"def f{i}(x):\n    return x + {i}" for i in range(n)]
    (index / "texts.json").write_text(json.dumps(texts))
    sha = _sha_file(index / "texts.json")
    (index / "manifest.json").write_text(json.dumps({"files": {"texts.json": sha}}))
    monkeypatch.setattr(V, "H_RUN", str(h))
    monkeypatch.setattr(V, "H_TEXTS_SHA", sha)
    monkeypatch.setattr(V, "H_TEXTS", n)
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    return h, texts


def _stamp():
    return {"voyage_v1_sha256": _sha_file(V.__file__), "brief_sha256": _sha_file(BRIEF),
            "base_sha256": _sha_file(BASE_BRIEF), "ruling_sha256": _sha_file(RULING)}


def _ready_run(root):
    """A tmp run folder past steps 0-1: parity-v1.json with parity_ok and the live shas, smoke.json smoke_ok."""
    (root / "parity").mkdir(parents=True)
    (root / "parity" / "parity-v1.json").write_text(json.dumps(dict(_stamp(), parity_ok=True)))
    (root / "smoke").mkdir()
    (root / "smoke" / "smoke.json").write_text(json.dumps({"smoke_ok": True}))
    return root


def _embed(h, run, n, server, monkeypatch, capsys):
    """(rc, printed lines) of the real `embed --n <n>` step with `server` as the HTTP boundary."""
    monkeypatch.setattr(V, "make_send", lambda key_path, opener=None: server)
    capsys.readouterr()
    try:
        rc = V.main(["embed", "--h", str(h), "--run", str(run), "--n", str(n), "--manifest", MANIFEST,
                     "--manifest-r9", MANIFEST_R9])
    except SystemExit as err:
        rc = err.code
    return rc, capsys.readouterr().out.splitlines()


def _vec_script(change=None, parties=0):
    """Replies with each text's hand vector (`change` maps a text to its replacement vector); usage 1 per text.
    The first `parties` calls meet at a barrier (timeout WAIT)."""
    change = change or {}
    gate = threading.Barrier(parties, timeout=WAIT) if parties else None

    def script(body, n):
        if gate is not None and n <= parties:
            try:
                gate.wait()
            except threading.BrokenBarrierError:
                pass
            time.sleep(0.05)
        return _reply([change.get(t) or _hand_vec(t) for t in body["input"]], len(body["input"]))
    return script


def test_the_embed_step_sends_with_8_workers(tmp_path, monkeypatch, capsys):
    """Break (B, middle 3): the embed call site (voyage_v1.py:997) not passing `workers=WORKERS` (request_all's
    default 1 keeps it serial: max in flight 1), or `WORKERS` not 8. 1100 hand texts make 9 document bodies and the
    205 questions 2 query bodies: 11 bodies, so 8 can be in flight at once; PROGRESS still counts 11 batches done."""
    h, texts = _tiny_h(tmp_path, monkeypatch, 1100)
    run = _ready_run(tmp_path / "run")
    server = _Server(_vec_script(parties=8))
    rc, out = _embed(h, run, 1, server, monkeypatch, capsys)
    progress = [ln.split(" ")[1] for ln in out if ln.startswith("PROGRESS")]
    assert (rc, server.max, server.calls, progress[-1:]) == (0, 8, 11, ["embedded=11/11"])


def _noisy(text, extra):
    """The text's hand vector plus `extra` {offset from its unit coordinate: value} (a hand perturbation)."""
    vec = _hand_vec(text)
    k = vec.index(1.0)
    for off, value in extra.items():
        vec[(k + off) % 1024] = value
    return vec


NOISE = re.compile(r"^NOISE (pieces|questions) max-diff (\S+) min-cos (\S+) over1e-4 (\d+)/(\d+)$")


def _noise(out):
    """{kind: (max-diff, min-cos, over, n)} from the NOISE lines."""
    got = {}
    for ln in out:
        m = NOISE.match(ln)
        if m:
            got[m.group(1)] = (float(m.group(2)), float(m.group(3)), int(m.group(4)), int(m.group(5)))
    return got


def test_embed_run_2_with_api_noise_on_one_piece_exits_0_and_prints_both_noise_lines(tmp_path, monkeypatch, capsys):
    """Break (B, middle 4): `embed --n 2` keeping the 1e-5 vector stop (voyage_v1.py:1031: exit 4 on a 0.0009
    diff), or not printing the NOISE lines (change 3(a)). Hand run 2: piece 3 gets 0.0009 on a second coordinate
    (cosine 1/sqrt(1 + 0.0009^2) = 0.9999996 > 0.9999), everything else equal: pieces max-diff 0.0009 (float32),
    over1e-4 1/300; questions max-diff 0, min-cos 1, over1e-4 0/205."""
    h, texts = _tiny_h(tmp_path, monkeypatch, 300)
    run = _ready_run(tmp_path / "run")
    rc1, _ = _embed(h, run, 1, _Server(_vec_script()), monkeypatch, capsys)
    rc2, out = _embed(h, run, 2, _Server(_vec_script({texts[3]: _noisy(texts[3], {1: 0.0009})})), monkeypatch,
                      capsys)
    noise = _noise(out)
    pieces, questions = noise.get("pieces", (None,) * 4), noise.get("questions", (None,) * 4)
    assert (rc1, rc2, sorted(noise)) == (0, 0, ["pieces", "questions"])
    assert (pieces[0] == pytest.approx(0.0009, abs=1e-9), 0.9999 < pieces[1] < 1.0, pieces[2:]) == (True, True, (1, 300))
    assert questions == (0.0, 1.0, 0, 205)


# --- seam D: replay comparator ---------------------------------------------------------------------------------------

def _result_doc():
    """A hand run-1 result.json in the shape `score` writes: two questions, totals, plus meta, stamp and jina facts."""
    rows = {"D-1": {"repo": "flask", "language": "python", "hit5": True, "first_hit_rank": 2,
                    "fused": [f"p{i}" for i in range(50)], "ranked": [f"p{(i * 7) % 50}" for i in range(50)],
                    "scores": [round(1.0 - i / 64, 6) for i in range(50)], "fused_overlap": 41, "vec_gold50": 1},
            "D-2": {"repo": "zod", "language": "tsx", "hit5": False, "first_hit_rank": None,
                    "fused": [f"z{i}" for i in range(50)], "ranked": [f"z{49 - i}" for i in range(50)],
                    "scores": [0.5 - i / 128 for i in range(50)], "fused_overlap": 37, "vec_gold50": 0}}
    return {"meta": {"wall": 812.4}, "stamp": {"voyage_v1_sha256": "a" * 64}, "run": "1", "set": "dev",
            "jina": {"pairs": 100, "reused": 0, "seconds": 61.0}, "jina_same": [12, 12, 0.0], "questions": rows,
            "totals": {"all": [1, 2], "language": {"python": [1, 1], "tsx": [0, 1]},
                       "repo": {"flask": [1, 1], "zod": [0, 1]}}}


def test_replay_comparator_passes_a_replay_equal_to_run_1_in_every_judged_field():
    """Break (D, middle 5): the comparator refusing an honest replay because a field outside the judged ones differs
    (meta wall time, jina timing, stamp: a replay always has its own), or comparing whole file bytes. The judged
    fields (fused, ranked, scores, first_hit_rank, hit5, totals) are equal here."""
    one = _result_doc()
    replay = copy.deepcopy(one)
    replay.update(meta={"wall": 799.0}, stamp={"voyage_v1_sha256": "b" * 64}, run="replay-1",
                  jina={"pairs": 100, "reused": 0, "seconds": 58.2})
    assert _refusal(V.replay_compare, "dev", one, replay) == "no refusal"


def test_replay_rescores_one_real_question_into_a_fresh_jina_cache_and_equals_run_1(tmp_path):
    """Break (D, middle 6): a replay that copies run 1's saved rows instead of re-scoring (no jina cache is created
    in the replay folder: it must appear during the call, header plus 50 pair lines), one that reuses run 1's cache,
    or one whose re-scored fused, ranked, scores, hit5 or first_hit_rank differ from run 1 on the same vectors. Run 1
    is the existing change-on path `V.one_question` (test_voyage_v1_e2e.py:97); one real question, `R4-python-12`, on
    H's 481 requests pieces with hand vectors (piece row i = unit(i), question = unit(1))."""
    import numpy as np
    sys.path.append(os.path.join(LAB, "swap-rerun", "r8"))
    import score_r10
    ix = score_r10._load("index")
    E = ix.C.E
    pieces = [p for p in json.load(open(os.path.join(H_RUN, "run-1", "index", "pieces.json"), encoding="utf-8"))
              if p["repo"] == "requests"]
    record = [q for q in json.load(open(os.path.join(QDIR, "queries-r9-dev.json"), encoding="utf-8"))["queries"]
              if q["id"] == "R4-python-12"][0]
    req = list(dict.fromkeys(p["text"] for p in pieces))
    lookup = V.vector_lookup(req, np.asarray([_unit(i) for i in range(len(req))], dtype=np.float32))
    qlookup = V.query_lookup({record["id"]: {"question_sha256": _sha(record["question"]), "vector": _unit(1)}})
    meta = {"settings": E.settings()}
    (tmp_path / "run-1").mkdir()
    (tmp_path / "replay-1").mkdir()
    one = V.one_question(pieces, lookup, record, meta, cache_dir=str(tmp_path / "run-1"), query_lookup=qlookup)
    want = {"fused": [e["id"] for e in one["fused"]], "ranked": [e["id"] for e in one["ranked"]],
            "scores": [float(s) for s in one["scores"]], "first_hit_rank": one["first_hit_rank"], "hit5": one["hit5"]}
    cache = tmp_path / "replay-1" / "jina-cache.jsonl"
    before = cache.exists()
    got = V.replay_question(pieces, lookup, record, meta, cache_dir=str(tmp_path / "replay-1"), query_lookup=qlookup)
    lines = cache.read_text(encoding="utf-8").splitlines() if cache.exists() else []
    assert (before, len(lines), len(want["fused"])) == (False, 51, 50)
    assert {k: json.dumps(got.get(k)) for k in want} == {k: json.dumps(v) for k, v in want.items()}


# --- seam A: edges -----------------------------------------------------------------------------------------------------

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


def test_a_429_on_worker_3_pauses_every_worker_until_its_wait_returns(tmp_path):
    """Break (A, edge 7): a 429 that pauses only its own worker (the other 7 go on sending bodies 9-16 during the
    wait, hitting the rate limit again), or a 429 not retried. The first 8 calls are in flight together (barrier);
    body t2's first call gets 429, the other 7 reply 200 after 0.2 s. The injected sleep blocks on an event; while it
    blocks, no send may start: 8 calls. After it returns, every body is sent: 16 + 1 retry = 17 calls, one wait of 2 s."""
    gate = threading.Barrier(8, timeout=WAIT)
    slept, release, waits = threading.Event(), threading.Event(), []

    def script(body, n):
        if n <= 8:
            try:
                gate.wait()
            except threading.BrokenBarrierError:
                pass
        if body["input"][0] == "t2" and n <= 8:
            return _error(429, "Rate limit exceeded, please slow down")
        time.sleep(0.2)
        return _reply([_unit(1)], 1)

    def sleep(seconds):
        waits.append(seconds)
        slept.set()
        release.wait(WAIT)
    server = _Server(script)
    th, box = _background(lambda: _par(server, [_body([f"t{i}"]) for i in range(16)], tmp_path / "ledger.jsonl",
                                       workers=8, sleep=sleep))
    slept.wait(WAIT + 1)
    time.sleep(0.5)
    during = server.calls
    release.set()
    th.join(WAIT * 4)
    vecs, usage = box.get("result", ([], {}))
    assert (repr(box.get("error")), during, server.calls, waits, len(vecs), usage.get("retries")) == (
        "None", 8, 17, [2], 16, 1)


def _hold_until(server, k, hold=0.3, tokens=1):
    """A script holding each call until k calls are in flight (or WAIT s pass), then `hold` s more; usage `tokens`."""
    def script(body, n):
        end = time.monotonic() + WAIT
        while server.now < k and time.monotonic() < end:
            time.sleep(0.005)
        time.sleep(hold)
        return _reply([_unit(1) for _ in body["input"]], tokens)
    return script


def test_the_lane_cap_gate_counts_requests_in_flight(tmp_path):
    """Break (A, edge 8): the gate counting only the ledger, not the estimates of requests still in flight (all 3
    would pass at 39,984,000 + 6,000), so 8 parallel requests can overrun the 40,000,000 cap. Hand: ledger
    39,984,000; three 6,000-token requests; the first two gate (39,990,000, 39,996,000) and stay in flight; the third
    would make 40,002,000 > 40,000,000 -> `voyage lane-cap`, send not called for it. The two replies (usage 1 each)
    still reach the ledger: 39,984,002."""
    ledger = tmp_path / "ledger.jsonl"
    _ledger_seed(ledger, 1, 39984000)
    server = _Server(None)
    server.script = _hold_until(server, 2)
    msg = _refusal(_par, server, [_body([f"t{i}"]) for i in range(3)], ledger, workers=8, count=lambda t: 6000)
    assert (_first(msg, 2), server.calls, V.ledger_total(str(ledger))) == (["voyage", "lane-cap"], 2, 39984002)


def test_8_workers_racing_to_the_gate_with_room_for_2_estimates_make_exactly_2_sends(tmp_path):
    """Break (A, edge 9): gate and reserve as two steps (each worker reads the ledger, all 8 see room, then each
    reserves: 8 sends, 80,000 tokens past a cap with room for 20,000), the lock released between the check and the
    reservation, or a reservation dropped. The ledger holds 19,990 rows of 2,000 (39,980,000), so each read is slow
    enough for a non-atomic gate to race; 8 bodies of 10,000 bge tokens; replies held 0.3 s, usage 10,000."""
    ledger = tmp_path / "ledger.jsonl"
    _ledger_seed(ledger, 19990, 2000)
    server = _Server(lambda body, n: (time.sleep(0.3), _reply([_unit(1)], 10000))[1])
    msg = _refusal(_par, server, [_body([f"t{i}"]) for i in range(8)], ledger, workers=8, count=lambda t: 10000)
    assert (_first(msg, 2), server.calls, V.ledger_total(str(ledger))) == (["voyage", "lane-cap"], 2, 40000000)


# --- seam C: the run-2 check ---------------------------------------------------------------------------------------

def _head(*xs):
    """A 1024-vector starting with the hand integers xs (exact in float32), 0 elsewhere."""
    return [float(x) for x in xs] + [0.0] * (1024 - len(xs))


# Round 4 (LANE-V1-FAST.md change 3(b): floor 0.999). Each row's squares sum to a perfect square, so its norm is an
# exact integer and its cosine against unit(0) is first / norm, worked by hand:
FLOOR = _head(12987, 581, 16, 3, 2, 1)      # 12987^2 + 581^2 + 16^2 + 9 + 4 + 1 = 13000^2: 12987 / 13000 = 0.999
UNDER = _head(99899, 4493, 52, 6, 3, 1)     # 99899^2 + 4493^2 + 52^2 + 36 + 9 + 1 = 100000^2: 0.99899
WORST = _head(99930, 3741, 4, 1, 1, 1)      # 99930^2 + 3741^2 + 16 + 1 + 1 + 1 = 100000^2: 0.9993 (run 2's real worst)


def _cos64(a, b):
    import numpy as np
    a, b = np.asarray(a, dtype=np.float32).astype(np.float64), np.asarray(b, dtype=np.float32).astype(np.float64)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def _cos32(a, b):
    import numpy as np
    a, b = np.asarray(a, dtype=np.float32), np.asarray(b, dtype=np.float32)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def _qdoc(vectors):
    return {f"Q-{i}": {"question_sha256": _sha(f"question {i}"), "vector": v} for i, v in enumerate(vectors)}


def test_a_piece_cosine_of_exactly_0_999_passes_0_99899_stops_and_run_2s_worst_0_9993_passes():
    """Break (C, edge 10', round 4): the floor left at 0.9999 (the 0.999 pair and run 2's real worst 0.9993 refused),
    made strict (`>` for `>=` refuses the 0.999 pair), set looser (0.9985 lets 0.99899 through), the cosine taken in
    float32 (the 0.999 pair gives 0.99899995... in float32, as `np.einsum` on float32 rows: refused; the formula is
    fixed to float64, DEFER:V1F-COS32), or the check skipped. Stored rows are float32, as vectors.npy."""
    import numpy as np
    assert (_cos64(_unit(0), FLOOR) == 0.999, _cos32(_unit(0), FLOOR) < 0.999, _cos64(_unit(0), UNDER) == 0.99899,
            _cos64(_unit(0), WORST) == 0.9993) == (True, True, True, True)
    one = np.asarray([_unit(0), _unit(5)], dtype=np.float32)
    q = _qdoc([_unit(7), _unit(9)])
    got = [_refusal(V.repeat_vectors, one, np.asarray([row, _unit(5)], dtype=np.float32), q, copy.deepcopy(q))
           for row in (FLOOR, UNDER, WORST)]
    assert (got[0], _first(got[1], 2), got[2]) == ("no refusal", ["api-noise", "vectors"], "no refusal")


def test_embed_run_2_stops_on_one_question_or_one_piece_at_0_99899_and_passes_both_at_0_9993(tmp_path,
                                                                                           monkeypatch, capsys):
    """Break (B, edge 11', round 4): the cosine floor applied to pieces only (a question vector at 0.99899 passes:
    wrong order or wrong model for questions goes unseen), or to questions only, not wired into `embed --n 2`, or the
    embed wiring left at 0.9999 (run 2's real worst, 0.9993, refused for a question and a piece). Same seam as test 4:
    run 1 from the real embed step, then run 2 in three copies of that folder: (a) the dev question `R4-python-12` at
    0.99899, every piece equal; (b) piece 7 at 0.99899, every question equal; (c) both at 0.9993 -> exit 0."""
    h, texts = _tiny_h(tmp_path, monkeypatch, 300)
    run_a = _ready_run(tmp_path / "run-a")
    rc1, _ = _embed(h, run_a, 1, _Server(_vec_script()), monkeypatch, capsys)
    run_b, run_c = tmp_path / "run-b", tmp_path / "run-c"
    shutil.copytree(run_a, run_b)
    shutil.copytree(run_a, run_c)
    question = [q for q in json.load(open(os.path.join(QDIR, "queries-r9-dev.json"), encoding="utf-8"))["queries"]
                if q["id"] == "R4-python-12"][0]["question"]
    under = dict(enumerate([99899.0, 4493.0, 52.0, 6.0, 3.0, 1.0]))   # 0.99899, as UNDER
    worst = dict(enumerate([99930.0, 3741.0, 4.0, 1.0, 1.0, 1.0]))    # 0.9993, as WORST
    got = []
    for run, change in ((run_a, {question: _noisy(question, under)}), (run_b, {texts[7]: _noisy(texts[7], under)}),
                        (run_c, {question: _noisy(question, worst), texts[7]: _noisy(texts[7], worst)})):
        rc, out = _embed(h, run, 2, _Server(_vec_script(change)), monkeypatch, capsys)
        got.append((rc, [ln.split(" ")[:3] for ln in out if ln.startswith("BLOCKED")]))
    assert (rc1, got) == (0, [(1, [["BLOCKED", "api-noise", "vectors"]])] * 2 + [(0, [])])


def _piece(pid, file, start, end):
    return {"id": pid, "repo": "flask", "file": file, "start_line": start, "end_line": end, "read_end_line": end}


# Round 4 near-tie rule (LANE-V1-FAST.md change 3(c)): hand pieces A (app.py 1-10) and A2-A5 (app.py 2-11 .. 5-14)
# overlap, so collapse keeps A only; B-J sit in their own files. RANK1 collapses to A B C D E (top 5) and
# A B C D E F G H I J (top 10). Hand run-1 scores S1 (per id; `scores` is stored aligned to `fused`, as score writes).
TIE = {p["id"]: p for p in [_piece("A", "app.py", 1, 10)] + [_piece(f"A{i}", "app.py", i, i + 9) for i in range(2, 6)]
       + [_piece(x, f"{x.lower()}.py", 1, 9) for x in "BCDEFGHIJ"]}
RANK1 = ["A", "A2", "A3", "A4", "A5", "B", "C", "D", "E", "F", "G", "H", "I", "J"]
S1 = {"A": 0.99, "A2": 0.98, "A3": 0.97, "A4": 0.96, "A5": 0.95, "B": 0.90, "C": 0.85, "D": 0.80, "E": 0.75,
      "F": 0.70, "G": 0.65, "H": 0.60, "I": 0.55, "J": 0.50}


def _swap(order, x, y):
    out = list(order)
    i, j = out.index(x), out.index(y)
    out[i], out[j] = out[j], out[i]
    return out


def _row(order, score, hit5):
    """A hand result row: `order` is `ranked`; `fused` holds the ids alphabetically (not in ranked order) and
    `scores[i]` is fused[i]'s score, so a check reading scores by ranked position reads the wrong ones."""
    fused = sorted(score)
    return {"fused": fused, "ranked": list(order), "scores": [score[i] for i in fused], "hit5": hit5}


def _tie_run(root, one, two):
    """A tmp run folder holding the hand rows as run-1/dev and run-2/dev result.json (with totals)."""
    for folder, rows in (("run-1", one), ("run-2", two)):
        _put(root / folder / "dev" / "result.json", {"set": "dev", "questions": rows,
                                                     "totals": {"all": [sum(r["hit5"] for r in rows.values()),
                                                                        len(rows)]}})
    return root


GAP = re.compile(r"gap (\S+)")
DRIFT = re.compile(r"drift (\S+)")


def test_an_order_swap_across_a_real_gap_stops_as_api_noise_dev_1_questions_and_writes_no_pass_file(tmp_path):
    """Break (C, bad 12', round 4): the check on the raw `ranked[:5]` (equal here: passes), on sets instead of ordered
    lists (same set here: passes, DEFER:V1F-ORDER), on hit5 only (equal here), a swap passed without comparing its gap
    to `drift`, the stop not listing the question with its gap and drift (c3), or a pass file written after a stop.
    D-1: run 2 swaps collapsed ranks 2 and 3 (B 0.90, C 0.85: gap 0.05) at raw ranks 6 and 7, so the raw top 5 is
    equal; the only score moved is D's (0.80 -> 0.801), so drift is 0.001 and 0.05 is no near tie. D-2 is equal."""
    one = {"D-1": _row(RANK1, S1, False), "D-2": _row(RANK1, S1, True)}
    two = {"D-1": _row(_swap(RANK1, "B", "C"), dict(S1, D=0.801), False), "D-2": _row(RANK1, S1, True)}
    assert one["D-1"]["ranked"][:5] == two["D-1"]["ranked"][:5]
    msg = _refusal(V.top5_check, "dev", one, two, TIE)
    gap, drift = GAP.search(msg), DRIFT.search(msg)
    assert (_first(msg, 4), "D-1" in msg, "D-2" in msg, gap and float(gap.group(1).rstrip(",;)")),
            drift and float(drift.group(1).rstrip(",;)"))) == (
        ["api-noise", "dev", "1", "questions"], True, False, pytest.approx(0.05), pytest.approx(0.001))
    run = _tie_run(tmp_path / "run", one, two)
    blocked = _refusal(V.repeat_pass, str(run), "dev", TIE)
    assert (_first(blocked, 4), (run / "run-2" / "dev" / "repeat-pass.json").exists()) == (
        ["api-noise", "dev", "1", "questions"], False)


def _outcome(fn, *args, **kwargs):
    """("ok", return value) or ("blocked", the Blocked message)."""
    try:
        return "ok", fn(*args, **kwargs)
    except V.Blocked as err:
        return "blocked", str(err)


REPEAT = re.compile(r"^REPEAT dev level (\S+) drift (\S+) near-tie-swaps (\d+) near-tie-flips (\d+)$")


def _repeat_line(out):
    got = [REPEAT.match(ln) for ln in out.splitlines()]
    got = [m for m in got if m]
    return [(m.group(1), float(m.group(2)), int(m.group(3)), int(m.group(4))) for m in got]


def test_a_near_tie_swap_passes_at_level_same_set_and_writes_repeat_pass_json(tmp_path, capsys):
    """Break (C, 18, round 4): exact equality of the ordered top 5 kept (this swap refused), the swap judged by the
    run-2 gap or by `>=`, drift not taken over every question's shared collapsed top 10 (a top-5 scope misses F, the
    collapsed 6th, whose move sets drift here), the level computed wrong (same set, order differs: `same-set`, not
    `exact-order`), the near-tie swap not counted, or no pass file written.
    D-1: run-1 B 0.9000, C 0.8996 (gap 0.0004); run 2 B 0.8997, C 0.8999 (swapped, as its scores say) and F 0.701:
    drift = max(0.0003, 0.0003, 0.001) = 0.001 > 0.0004, so the swap is a near tie. D-2 is equal in both runs."""
    s = dict(S1, B=0.9000, C=0.8996)
    one = {"D-1": _row(RANK1, s, False), "D-2": _row(RANK1, S1, True)}
    two = {"D-1": _row(_swap(RANK1, "B", "C"), dict(s, B=0.8997, C=0.8999, F=0.701), False),
           "D-2": _row(RANK1, S1, True)}
    kind, check = _outcome(V.top5_check, "dev", one, two, TIE)
    summary = (kind, check.get("level"), check.get("drift"), len(check.get("near_tie_swaps", [])),
               len(check.get("near_tie_flips", []))) if isinstance(check, dict) else (kind, check)
    assert summary == ("ok", "same-set", pytest.approx(0.001), 1, 0)
    run = _tie_run(tmp_path / "run", one, two)
    capsys.readouterr()
    kind, _ = _outcome(V.repeat_pass, str(run), "dev", TIE)
    line = _repeat_line(capsys.readouterr().out)
    path = run / "run-2" / "dev" / "repeat-pass.json"
    doc = json.loads(path.read_text()) if path.exists() else {}
    assert (kind, line, doc.get("repeat_pass"), doc.get("level"), len(doc.get("near_tie_swaps", []))) == (
        "ok", [("same-set", pytest.approx(0.001), 1, 0)], True, "same-set", 1)


def test_a_swap_whose_gap_equals_drift_stops_and_half_that_gap_passes():
    """Break (C, 19, round 4): the near-tie test written `gap <= drift` (the equal case passes), or exact equality
    kept (the half-gap case refused). Dyadic hand scores, exact in float64 (2^-10 = 0.0009765625). Equal: run-1
    B 0.5 + 2^-10, C 0.5 (gap 2^-10); run 2 B 0.5, C 0.5 + 2^-11 (swapped, as its scores say): drift = B's move
    2^-10 = gap -> stop. Half: run-1 B 0.5 + 2^-11, C 0.5 (gap 2^-11); run 2 B 0.5 - 2^-11, C 0.5: drift 2^-10."""
    low = dict(S1, D=0.40, E=0.35, F=0.30, G=0.25, H=0.20, I=0.15, J=0.10)
    swapped = _swap(RANK1, "B", "C")
    eq1, eq2 = dict(low, B=0.5 + 2 ** -10, C=0.5), dict(low, B=0.5, C=0.5 + 2 ** -11)
    half1, half2 = dict(low, B=0.5 + 2 ** -11, C=0.5), dict(low, B=0.5 - 2 ** -11, C=0.5)
    assert (eq1["B"] - eq1["C"], eq1["B"] - eq2["B"], half1["B"] - half1["C"], half1["B"] - half2["B"]) == (
        0.0009765625, 0.0009765625, 0.00048828125, 0.0009765625)
    equal = _refusal(V.top5_check, "dev", {"D-1": _row(RANK1, eq1, False)}, {"D-1": _row(swapped, eq2, False)}, TIE)
    kind, half = _outcome(V.top5_check, "dev", {"D-1": _row(RANK1, half1, False)},
                          {"D-1": _row(swapped, half2, False)}, TIE)
    assert (_first(equal, 4), kind, half.get("level") if isinstance(half, dict) else half) == (
        ["api-noise", "dev", "1", "questions"], "ok", "same-set")


def test_hit_flips_pass_only_when_the_run_1_5th_and_6th_scores_are_a_near_tie():
    """Break (C, 20, round 4): a hit5 change always refused (exact hit5 kept), always passed (c2 skipped), judged on
    the run-2 5th/6th gap or on raw ranks 5 and 6 (A5 0.95 and B 0.90 here, gap 0.05: the near case refused), or the level wrong (sets and hits
    differ, the hit5 total is equal: `same-average`). Collapsed 5th and 6th of RANK1 are E and F. Near: run-1 E
    0.7500, F 0.7496 (gap 0.0004); run 2 swaps them (E 0.7497, F 0.7499) and moves A 0.99 -> 0.991 (drift 0.001).
    D-1 (gold E) goes hit -> miss, D-2 (gold F) miss -> hit: totals 1/2 both runs. Far: D-1 as near but E 0.75,
    F 0.70 (gap 0.05; run 2 scores equal but A's 0.001): D-1 stops, D-2 still a near tie -> `1 questions`."""
    near = dict(S1, E=0.7500, F=0.7496)
    moved = dict(near, E=0.7497, F=0.7499, A=0.991)
    swapped = _swap(RANK1, "E", "F")
    one = {"D-1": _row(RANK1, near, True), "D-2": _row(RANK1, near, False)}
    two = {"D-1": _row(swapped, moved, False), "D-2": _row(swapped, dict(moved, A=0.99), True)}
    kind, check = _outcome(V.top5_check, "dev", one, two, TIE)
    summary = (kind, check.get("level"), len(check.get("near_tie_swaps", [])),
               len(check.get("near_tie_flips", []))) if isinstance(check, dict) else (kind, check)
    far_one = dict(one, **{"D-1": _row(RANK1, S1, True)})
    far_two = dict(two, **{"D-1": _row(swapped, dict(S1, A=0.991), False)})
    far = _refusal(V.top5_check, "dev", far_one, far_two, TIE)
    assert (summary, _first(far, 4), "D-1" in far, "D-2" in far) == (
        ("ok", "same-average", 2, 2), ["api-noise", "dev", "1", "questions"], True, False)


def _set_fused(doc):
    doc["questions"]["D-1"]["fused"][17] = "p99"


def _set_ranked(doc):
    doc["questions"]["D-2"]["ranked"][30] = "z99"


def _set_scores(doc):
    doc["questions"]["D-1"]["scores"][9] += 1e-9


def _set_rank(doc):
    doc["questions"]["D-1"]["first_hit_rank"] = 3


def _set_hit5(doc):
    doc["questions"]["D-2"]["hit5"] = True


def _set_totals(doc):
    doc["totals"]["language"]["tsx"] = [1, 1]


@pytest.mark.parametrize("change", [_set_fused, _set_ranked, _set_scores, _set_rank, _set_hit5, _set_totals],
                         ids=["fused", "ranked", "scores", "first_hit_rank", "hit5", "totals"])
def test_a_replay_differing_in_one_judged_field_stops_as_replay_dev(change):
    """Break (D, bad 13): the replay comparator skipping a field (each case changes one), comparing scores within a
    tolerance (one score moved by 1e-9 must stop: byte-equal), comparing fused or ranked as sets, or comparing only
    `totals.all` (the tsx language total changes while `all` stays 1/2)."""
    one = _result_doc()
    replay = copy.deepcopy(one)
    change(replay)
    assert _first(_refusal(V.replay_compare, "dev", one, replay), 2) == ["replay", "dev"]


# --- seam D: replay and judge order ------------------------------------------------------------------------------------

def _h_questions(name):
    with open(os.path.join(H_RUN, "run-1", name, "result.json"), encoding="utf-8") as fh:
        return json.load(fh)["questions"]


def _rows(name):
    """Hand result rows for every H question id of a set: H's own hit5 and first_hit_rank, 50 hand ids and scores."""
    rows = {}
    for q, h in _h_questions(name).items():
        rows[q] = {"repo": h["repo"], "language": h["language"], "hit5": h["hit5"],
                   "first_hit_rank": h["first_hit_rank"], "fused": [f"p{i}" for i in range(50)],
                   "ranked": [f"p{i}" for i in range(50)], "scores": [1.0 - i / 64 for i in range(50)],
                   "fused_overlap": 50, "vec_gold50": 0}
    return rows


def _totals(rows):
    out = {"all": [sum(v["hit5"] for v in rows.values()), len(rows)], "language": {}, "repo": {}}
    for v in rows.values():
        for part in ("language", "repo"):
            got = out[part].setdefault(v[part], [0, 0])
            got[0], got[1] = got[0] + v["hit5"], got[1] + 1
    return out


def _put(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return _sha_file(path)


def _hand_run(root, sets, two_change=None, skip=()):
    """A tmp run folder after `score` and `replay`: parity-v1.json, then for each set run-1, run-2 and replay-1
    result.json (hand rows; `two_change(name, rows)` edits run 2's rows), run-2/<set>/repeat-pass.json and
    replay-1/<set>/replay-pass.json, each naming the sha256 of the result files it passed. `skip` lists pass files
    (as "repeat <set>" or "replay <set>") left out."""
    root.mkdir(parents=True, exist_ok=True)
    _put(root / "parity" / "parity-v1.json", dict(_stamp(), parity_ok=True))
    shas = {}
    for name in sets:
        rows = _rows(name)
        two = copy.deepcopy(rows)
        if two_change:
            two_change(name, two)
        for folder, r in (("run-1", rows), ("run-2", two), ("replay-1", rows)):
            shas[f"{folder}/{name}/result.json"] = _put(root / folder / name / "result.json",
                                                        {"set": name, "questions": r, "totals": _totals(r)})
        one = f"run-1/{name}/result.json"
        if f"repeat {name}" not in skip:
            _put(root / "run-2" / name / "repeat-pass.json",
                 {"set": name, "repeat_pass": True, "result_sha256": {
                     one: shas[one], f"run-2/{name}/result.json": shas[f"run-2/{name}/result.json"]}})
        if f"replay {name}" not in skip:
            _put(root / "replay-1" / name / "replay-pass.json",
                 {"set": name, "replay_pass": True, "result_sha256": {
                     one: shas[one], f"replay-1/{name}/result.json": shas[f"replay-1/{name}/result.json"]}})
    return shas


def _dev_verdict(root, shas):
    """A hand dev-verdict.json that read_once accepts (as test_voyage_v1.py:511-514), parts 1, 2, 4 holding."""
    _put(root / "dev-verdict.json", dict(_stamp(), result_sha256={
        k: shas[k] for k in ("run-1/dev/result.json", "run-2/dev/result.json")},
        part1={"holds": True}, part2={"holds": True}, part4={"holds": True, "flips": []}, label=None))


class TripwireHit(Exception):
    """Raised by a tripwire: engine.start, ScoreCache, score_r10._setup or a paid sender was reached."""


@pytest.fixture
def tripwires(monkeypatch):
    """As test_voyage_v1.py:538-552: E.start, ScoreCache, score_r10._setup and V.make_send record and raise."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "r8"))
    import engine
    import score_r10
    hits = []

    def trip(name):
        def wire(*args, **kwargs):
            hits.append(name)
            raise TripwireHit(name)
        return wire
    monkeypatch.setattr(engine, "start", trip("E.start"))
    monkeypatch.setattr(engine.scorecache, "ScoreCache", trip("ScoreCache"))
    monkeypatch.setattr(score_r10, "_setup", trip("_setup"))
    monkeypatch.setattr(V, "make_send", trip("make_send"))
    return hits


def _step(argv, capsys):
    """(rc, first BLOCKED line's first 2 words after BLOCKED) of V.main; argparse exits count as their code."""
    capsys.readouterr()
    try:
        rc = V.main(argv)
    except SystemExit as err:
        rc = err.code
    except TripwireHit as err:
        rc = f"tripwire {err}"
    lines = [ln.split(" ")[1:3] for ln in capsys.readouterr().out.splitlines() if ln.startswith("BLOCKED")]
    return rc, (lines or [None])[0]


def test_replay_and_judge_refuse_out_of_order_before_any_result_is_read(tmp_path, capsys, monkeypatch, tripwires):
    """Break (D, bad 14): (a) the unseen replay allowed before `dev-verdict.json` exists (it would read run 1's
    unseen vectors and results before the dev verdict), or refused only after `_setup` (tripwire) or after an open
    (no run-1 result exists here: a late gate fails another way); (b) a dev verdict written with no passed dev replay
    (part 4 would compare run 1 with nothing re-scored); (c) `judge --sets dev` writing `dev-verdict.json` with no
    `run-2/dev/repeat-pass.json` (a score step that skipped check 3(c) reaching a verdict); (d) `judge --sets
    heldout,github,r10` writing `confirm.json` with github's `repeat-pass.json` missing."""
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    early = tmp_path / "early"
    _put(early / "parity" / "parity-v1.json", dict(_stamp(), parity_ok=True))
    a = _step(["replay", "--source", SOURCE, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--base", R10_BASE,
               "--h", H_RUN, "--run", str(early), "--sets", "heldout,github,r10"], capsys)
    got = [(a, (early / "replay-1").exists())]
    for case, skip in (("b", ("replay dev",)), ("c", ("repeat dev",))):
        root = tmp_path / case
        _hand_run(root, ["dev"], skip=skip)
        got.append((_step(["judge", "--run", str(root), "--sets", "dev"], capsys), (root / "dev-verdict.json").exists()))
    root = tmp_path / "d"
    shas = _hand_run(root, ["dev", "heldout", "github", "r10"], skip=("repeat github",))
    _dev_verdict(root, shas)
    got.append((_step(["judge", "--run", str(root), "--sets", "heldout,github,r10"], capsys),
                (root / "confirm.json").exists()))
    assert (got, tripwires) == ([((1, ["read-once", "heldout:"]), False), ((1, ["replay", "dev"]), False),
                                 ((1, ["repeat-pass", "dev"]), False), ((1, ["repeat-pass", "github"]), False)], [])


# --- seam E: the pin gate with `workers` -----------------------------------------------------------------------------

VOYAGE = {"model": "voyage-code-4", "endpoint": "https://ai.mongodb.com/v1/embeddings", "output_dimension": 1024,
          "output_dtype": "float", "truncation": True, "input_types": {"pieces": "document", "questions": "query"},
          "max_texts": 128, "max_bge_tokens": 60000, "build_budget": 6000000, "lane_cap": 40000000, "timeout": 120,
          "retries": 6, "bars": {"heldout": 22, "github": 22, "r10": 28}, "workers": 8}


def test_pin_gate_refuses_a_changed_workers_value_and_a_pin_with_no_workers_key(monkeypatch):
    """Break (E, bad 15): `WORKERS` left out of the pin set (a later step run with 4 or 16 workers, or a pin written
    before this change, with no `workers` key, accepted). The good pin (workers 8, lane cap 40,000,000) passes,
    live and as pinned at parity; the live H pins come from the real modules, as test_voyage_v1.py:467."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine
    R, RR, W = engine.R, engine.RR, engine.W
    with open(os.path.join(SOURCE, "result.json"), encoding="utf-8") as fh:
        embed = json.load(fh)["settings"]["embed"]
    live = {"embed": embed, "tokenizer_sha256": _sha_file(R.TOKENIZER), "RRF_K": R.RRF_K,
            "RRF_PER_LEG": R.RRF_PER_LEG, "DEPTH": RR.DEPTH, "LEG_DEPTH": W.LEG_DEPTH, "LIMIT": R.LIMIT, "cap": 512,
            "bm25_sha256": _sha_file(os.path.join(LAB, "shared", "bm25.py")), "voyage": copy.deepcopy(VOYAGE)}
    old = {k: v for k, v in VOYAGE.items() if k != "workers"}
    got = [_refusal(V.pin_gate, copy.deepcopy(live), pinned=copy.deepcopy(VOYAGE)),
           _first(_refusal(V.pin_gate, dict(live, voyage=dict(VOYAGE, workers=4))), 2),
           _first(_refusal(V.pin_gate, live, pinned=dict(VOYAGE, workers=16)), 2),
           _first(_refusal(V.pin_gate, dict(live, voyage=old)), 2),
           _first(_refusal(V.pin_gate, live, pinned=old), 2)]
    assert got == ["no refusal"] + [["pin", "voyage"]] * 4


# --- seam A: a stop on one worker ------------------------------------------------------------------------------------

def test_a_402_on_one_worker_halts_every_worker_and_late_replies_still_reach_the_ledger(tmp_path):
    """Break (A, bad 16): a stop on one worker that lets the others go on sending (bodies 9-16 queued: more than 8
    sends after a quota stop), a stop that waits for nothing (the in-flight replies lost: paid tokens missing from the
    ledger), or a 402 retried. Body t0's call waits until the 7 others are in flight, then gets 402; t1-t7 reply 200
    only after the 402 is returned, with usage 100 + i: ledger 101 + ... + 107 = 728; sends exactly 8."""
    stopped = threading.Event()
    server = _Server(None)

    def script(body, n):
        i = int(body["input"][0][1:])
        if i == 0:
            end = time.monotonic() + WAIT
            while server.now < 8 and time.monotonic() < end:
                time.sleep(0.005)
            stopped.set()
            return _error(402, "Payment required: token quota exhausted")
        stopped.wait(WAIT)
        time.sleep(0.2)
        return _reply([_unit(i)], 100 + i)
    server.script = script
    ledger = tmp_path / "ledger.jsonl"
    msg = _refusal(_par, server, [_body([f"t{i}"]) for i in range(16)], ledger, workers=8)
    assert (_first(msg, 2), server.calls, sorted(server.started), V.ledger_total(str(ledger))) == (
        ["voyage", "quota"], 8, [f"t{i}" for i in range(8)], 728)


# --- seam D: part 4 on the replay pair ------------------------------------------------------------------------------

def test_part_4_compares_run_1_with_replay_1_so_voyage_noise_below_the_top_5_is_no_flip(tmp_path, capsys,
                                                                                         monkeypatch):
    """Break (D, bad 17): part 4 (`flip_ids`) still fed run 2 (Voyage noise moved one score at rank 20 by 0.0002 >
    1e-4: a flip, exit 1 and `BLOCKED (nondeterminism)` after the paid run), or check 3(c) refusing noise below the
    top 5. Hand dev run: run 2 equals run 1 except question 0's score at rank 20; replay-1 equals run 1. So 3(c)
    passes (ordered collapsed top 5 and hit5 equal), and `judge --sets dev` writes dev-verdict.json with part 4
    flips [] and exit 0."""
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    moved = []

    def nudge(name, rows):
        q = sorted(rows)[0]
        rows[q]["scores"][19] += 0.0002
        moved.append(q)
    root = tmp_path / "run"
    _hand_run(root, ["dev"], two_change=nudge)
    with open(root / "run-1" / "dev" / "result.json", encoding="utf-8") as fh:
        one = json.load(fh)["questions"]
    with open(root / "run-2" / "dev" / "result.json", encoding="utf-8") as fh:
        two = json.load(fh)["questions"]
    by_id = {f"p{i}": _piece(f"p{i}", f"f{i}.py", 1, 9) for i in range(50)}
    check = _refusal(V.top5_check, "dev", one, two, by_id)
    rc, blocked = _step(["judge", "--run", str(root), "--sets", "dev"], capsys)
    verdict = root / "dev-verdict.json"
    flips = json.loads(verdict.read_text())["part4"]["flips"] if verdict.exists() else "no dev-verdict.json"
    assert (len(moved), check, rc, blocked, flips) == (1, "no refusal", 0, None, [])


# --- round 4: the free repeat-check step (LANE-V1-FAST.md R4-3) -----------------------------------------------------

def _hand_index(index, pieces, questions):
    """A run-<n>/index as `embed` leaves it: vectors.npy (float32), query-vectors.json, voyage-usage.json naming both
    files' sha256."""
    import numpy as np
    index.mkdir(parents=True)
    np.save(index / "vectors.npy", np.asarray(pieces, dtype=np.float32))
    (index / "query-vectors.json").write_text(json.dumps(questions))
    (index / "voyage-usage.json").write_text(json.dumps({"total_tokens": 7, "sha256": {
        "vectors.npy": _sha_file(index / "vectors.npy"), "query-vectors.json": _sha_file(index / "query-vectors.json")}}))


LEDGER_LINE = re.compile(r"^LEDGER total before (\d+) after (\d+)$")


def test_repeat_check_judges_stored_vectors_with_no_send_and_score_n_2_refuses_without_its_pass_file(
        tmp_path, capsys, monkeypatch, tripwires):
    """Break (B/D, 21, round 4): round 4 re-embedding (a `send` built: tripwire), the step outside H's socket guard
    (`retrieval.no_network` not called), the ledger touched, `repeat-vectors.json` written on a failed floor, or
    `score --n 2` reading vectors without it (refused only after `_setup`, tripwire). Hand stored vectors: run 1
    pieces unit(0), unit(5), unit(9) and 2 questions; run 2 equal but piece 0 at 0.9993 (WORST: passes) in one
    folder and at 0.99899 (UNDER: stops) in another. Ledger seeded with 3 lines of 1,000,000 = 3,000,000."""
    import retrieval as R
    guard = []
    monkeypatch.setattr(R, "no_network", lambda: guard.append("no_network"))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    _ledger_seed(V.LEDGER, 3, 1000000)
    q = _qdoc([_unit(7), _unit(9)])
    runs = {}
    for name, row in (("pass", WORST), ("stop", UNDER)):
        run = _ready_run(tmp_path / name)
        _hand_index(run / "run-1" / "index", [_unit(0), _unit(5), _unit(9)], q)
        _hand_index(run / "run-2" / "index", [row, _unit(5), _unit(9)], copy.deepcopy(q))
        capsys.readouterr()
        try:
            rc = V.main(["repeat-check", "--n", "2", "--run", str(run)])
        except SystemExit as err:
            rc = err.code
        except TripwireHit as err:
            rc = f"tripwire {err}"
        out = capsys.readouterr().out.splitlines()
        blocked = [ln.split(" ")[1:3] for ln in out if ln.startswith("BLOCKED")]
        written = (run / "run-2" / "index" / "repeat-vectors.json").exists()
        runs[name] = (rc, sorted(_noise(out)), blocked, written) + ((
            "NETWORK calls=0" in out, [m.groups() for m in map(LEDGER_LINE.match, out) if m]) if name == "pass" else ())
    stop = tmp_path / "stop"
    _put(stop / "run-1" / "dev" / "result.json", {"set": "dev", "questions": {}, "totals": {"all": [0, 0]}})
    score = _step(["score", "--source", SOURCE, "--manifest", MANIFEST, "--manifest-r9", MANIFEST_R9, "--base",
                   R10_BASE, "--h", H_RUN, "--run", str(stop), "--n", "2", "--sets", "dev"], capsys)
    assert (runs["pass"], runs["stop"], guard, V.ledger_total(V.LEDGER)) == (
        (0, ["pieces", "questions"], [], True, True, [("3000000", "3000000")]),
        (1, ["pieces", "questions"], [["api-noise", "vectors"]], False), ["no_network"] * 2, 3000000)
    assert (score, (stop / "run-2" / "dev" / "result.json").exists(), tripwires) == (
        (1, ["repeat-vectors", "run-2"]), False, [])


# --- guard for every test in this file (copied from test_voyage_v1.py:645-673) ----------------------------------------

_HOOK = []


@pytest.fixture(autouse=True)
def _no_network_and_tmp_paths(tmp_path, monkeypatch):
    """Break it stops: a GREEN draft that builds its sender without `make_send` (or a `make_send` that ignores
    `opener`) reaching ai.mongodb.com from a unit test, reading the real key, or appending to the real ledger or
    cache. (1) `retrieval.no_network()` is installed once (shared/retrieval.py:241-247, the e2e file's guard): an
    audit hook that refuses every socket connect and name lookup, whatever library opens it, with `network refused`;
    an audit hook cannot be removed, so it stays on for the rest of this process (no unit test needs a socket). A
    refused attempt the code swallows still fails the test here at teardown. (2) `V.KEY_PATH`, `V.LEDGER` and
    `V.CACHE` point under tmp_path; the key file holds HAND_KEY only."""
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
