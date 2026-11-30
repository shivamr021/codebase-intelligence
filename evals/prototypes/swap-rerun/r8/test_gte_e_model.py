"""R8 run E' tests, model side (rerankers/.venv): seams G1 (middle), G2, G3, C (bad). Each test names the break it
catches. Expectations are hand-worked literals or the lab's saved values; lab files are read only. Mocks only at the
external boundary: the model load (tripwires) and the network."""
import json
import os
import socket
import sys

sys.dont_write_bytecode = True
import gte_e  # noqa: E402

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
RERANKERS = os.path.join(LAB, "rerankers")
PAIRS = os.path.join(RERANKERS, "data", "pairs.jsonl")
DOWNLOAD = os.path.join(RERANKERS, "logs", "download.json")
MODEL = "Alibaba-NLP/gte-reranker-modernbert-base"
REVISION = "f7481e6055501a30fb19d090657df9ec1f79ab2c"
WEIGHT_SHA = "13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31"


def _refusal(fn, *args):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args)
    except gte_e.Blocked as err:
        return str(err)
    return "no refusal"


def _two(msg):
    return " ".join(msg.split(" ")[:2])


class TripwireHit(Exception):
    """Raised by a tripwire: a model load or a ScoreCache was reached."""


def _tripwires(monkeypatch, names):
    """The lab modules (rerankers/ on sys.path, the way score.py:16-18 puts it) with the named attributes replaced by
    tripwires that record their name and raise TripwireHit. Returns the list of names hit."""
    monkeypatch.syspath_prepend(RERANKERS)
    import score
    import scorecache
    import scoring
    mods, hits = {"score": score, "scoring": scoring, "scorecache": scorecache}, []

    def trip(name):
        def wire(*args, **kwargs):
            hits.append(name)
            raise TripwireHit(name)
        return wire
    for name in names:
        mod, attr = name.split(".")
        monkeypatch.setattr(mods[mod], attr, trip(name))
    return hits


# --- middle -------------------------------------------------------------------------------------------------------

def test_gte_scorer_gives_the_lab_raw_logits_on_4_real_pairs_with_a_2512_token_text():
    """Break (G1): a sigmoid added (every value would be under 1; these are 1.55 .. 1.72), the pair reversed to
    [text, query] (every score moves), or a length cap of 512 or 1024 (cuts line 9963, 2512 gte tokens). The REAL
    gte model on rerankers/data/pairs.jsonl lines 9963-9966 (R7-tsx-10, its 4th batch; gte lengths 2512, 541, 52,
    47 per data/lengths-gte-6d.json), one call with the line's query and the 4 texts in order. Want the lab cache
    values for those keys (scores-gte-6d-4d192fe85064.jsonl), each within 1e-4."""
    with open(PAIRS, encoding="utf-8") as fh:
        ps = [json.loads(line) for n, line in enumerate(fh, start=1) if 9963 <= n <= 9966]
    scorer = gte_e.gte_scorer(REVISION, WEIGHT_SHA, 8, 4)
    got = scorer(ps[0]["query"], [p["text"] for p in ps])
    want = [1.6010172367095947, 1.6405712366104126, 1.5546268224716187, 1.716406226158142]
    assert ([p["q"] for p in ps], len(got)) == (["R7-tsx-10"] * 4, 4)
    assert [abs(g - w) <= 1e-4 for g, w in zip(got, want)] == [True, True, True, True], got


# --- bad ----------------------------------------------------------------------------------------------------------

def test_pin_gate_refuses_a_wrong_revision_weight_sha_or_snapshot_folder_before_any_load(tmp_path, monkeypatch):
    """Break (G2): the revision not checked against the literal (case 1: one character changed), the weight sha not
    checked (case 2: a folder named for the revision whose model.safetensors is 1 hand byte), or the snapshot folder
    name not checked (case 3: right revision, folder `main`); or any of them decided only after `scoring.load`
    (tripwire). Each case is a tmp copy of the real rerankers/logs/download.json with one field changed."""
    hits = _tripwires(monkeypatch, ["scoring.load"])
    with open(DOWNLOAD, encoding="utf-8") as fh:
        real = json.load(fh)
    snap = tmp_path / "snap" / REVISION
    snap.mkdir(parents=True)
    (snap / "model.safetensors").write_bytes(b"x")
    other = tmp_path / "other" / "main"
    other.mkdir(parents=True)
    (other / "model.safetensors").write_bytes(b"x")
    changes = [("revision", REVISION[:-1] + "d"), ("path", str(snap)), ("path", str(other))]
    got = []
    for n, (key, value) in enumerate(changes):
        doc = json.loads(json.dumps(real))
        doc[MODEL][key] = value
        path = tmp_path / f"download-{n}.json"
        path.write_text(json.dumps(doc))
        got.append(_two(_refusal(gte_e.pin_gate, str(path))))
    assert (REVISION[-1], got, hits) == ("c", ["pin revision", "pin sha", "pin path"], [])


def test_offline_gate_refuses_an_open_hub_and_the_end_check_counts_a_blocked_call(monkeypatch):
    """Break (G3): a run with HF_HUB_OFFLINE unset accepted, the socket guard not installed (the connect then fails
    as ConnectionRefusedError, not the guard's own OSError, and nothing is counted), or a counted network call not
    reported by the end check. The guard is installed through `monkeypatch` (socket.socket.connect is restored
    afterwards) and score.CALLS starts empty, so the count 1 is this test's own call."""
    _tripwires(monkeypatch, [])
    import score
    monkeypatch.setattr(socket.socket, "connect", socket.socket.connect)
    monkeypatch.setattr(score, "CALLS", [])
    no_hub = _two(_refusal(gte_e.offline_gate, {"TRANSFORMERS_OFFLINE": "1"}))
    gte_e.offline_gate({"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"})
    clean = _refusal(gte_e.network_end, list(score.CALLS))
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect(("127.0.0.1", 9))
        raised = "connected"
    except OSError as err:
        raised = type(err).__name__
    finally:
        sock.close()
    counted = _refusal(gte_e.network_end, list(score.CALLS))
    assert (no_hub, clean, raised, counted.startswith("network calls 1")) == (
        "offline HF_HUB_OFFLINE", "no refusal", "OSError", True), counted


def _blocked(out):
    return [" ".join(ln.split(" ")[:2]) for ln in out.splitlines() if ln.startswith("BLOCKED")]


def test_score_refuses_an_existing_gte_cache_before_the_scorer_or_any_score_cache(tmp_path, capsys, monkeypatch):
    """Break (C): `score` reuses or truncates an old gte cache (ScoreCache, scorecache.py:48-49, would reuse its rows or
    cut a torn line, so "every pair re-scored" is false), or refuses only after the scorer loads or a ScoreCache opens
    (tripwires), or changes the file's bytes. Then the same call with no cache file must get past this guard: it may
    stop at a later gate (the tmp run has no replay.json), never with the cache text."""
    hits = _tripwires(monkeypatch, ["score.load_scorer", "scoring.load", "scorecache.ScoreCache", "score.ScoreCache"])
    monkeypatch.setattr(socket.socket, "connect", socket.socket.connect)
    run = tmp_path / "run"
    cache = run / "run-1" / "gte-dev.jsonl"
    cache.parent.mkdir(parents=True)
    cache.write_text('{"settings": {"model": "hand"}}\n')
    argv = ["score", "--run", str(run), "--sets", "dev", "--n", "1"]
    rc1 = gte_e.main(argv)
    first = (rc1, _blocked(capsys.readouterr().out), cache.read_text(), list(hits))
    cache.unlink()
    rc2 = gte_e.main(argv)
    second = _blocked(capsys.readouterr().out)
    assert first == (1, ["BLOCKED cache-exists"], '{"settings": {"model": "hand"}}\n', [])
    assert (rc2, len(second), "BLOCKED cache-exists" in second, hits) == (1, 1, False, [])
