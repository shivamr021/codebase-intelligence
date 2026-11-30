"""DEFER:p4-r9-haiku-after-voyage: the 6 stage 2 / Haiku-cache / jina-base tests moved verbatim out of
test_s012.py and test_s012_e2e.py (round 9 stage 2 runs after group 2, Voyage; owner 2026-11-26). The whole module
is skipped; it carries its own copies of every helper and fixture, so un-skipping needs no edit. The e2e test
(real jina) must run under `systemd-run --user --scope -p MemoryMax=16G -p MemorySwapMax=0 env OMP_NUM_THREADS=8
MKL_NUM_THREADS=8 EMBED_THREADS=8 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false taskset -c 0-7`
(LANE-R9-S012.md Limits); it calls `R.no_network()` itself.
Seams: J (join, jina limit), K (cache key and miss), S (summarizer), B (jina-cache guard), K/B (no live claude)."""
import hashlib
import json
import os
import sys

import pytest

sys.dont_write_bytecode = True
import s012  # noqa: E402

pytestmark = pytest.mark.skip(reason="DEFER:p4-r9-haiku-after-voyage")

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
PROTO = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes"
BRIEF = os.path.join(PROTO, "split-p4", "LANE-R9-S012.md")
RULING = os.path.join(PROTO, "reports", "RULING-R9-S012.md")
JINA_TOK = os.path.join(LAB, "shared/data/models/models--jinaai--jina-reranker-v2-base-multilingual/snapshots/"
                        "9cfeff2df7d40d1b78e75e5e9cebec92a99813c9/tokenizer.json")
JINA_TOK_SHA = "3a56def25aa40facc030ea8b0b87f3688e4b3c39eb8b45d5702b3a1300fe2a20"
SYSTEM = "You write short plain summaries of code."
PROMPT_HEAD = ("Say what this code does in 1-2 plain sentences. Reply with only those sentences: no list, no code, "
               "no preamble.\n\n")
MODEL = "claude-haiku-test"
H = os.path.join(LAB, "shared/data/runs/20261125-184640-p4-r8-h-n")
GOLD = os.path.join(LAB, "swap-rerun/questions/queries-r9-dev.json")
QID = "R4-python-20"  # an H near-miss (first_hit_rank 2) under every OQ0 option
DUP = "R4-typescript-03"  # its fused 50 hold one text under 3 ids
DUP_IDS = ("d484cb389ae90f8d07526d599dd70f08", "53bebdbee00065403b0de185658a521c", "1688df3c76fbe2b6d3f958bf3cc8bd28")
HEAD0 = "src/requests/sessions.py :: resolve_redirects\n"  # H's header line of QID's fused[0]


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()

PROMPT_SHA = _sha(json.dumps([SYSTEM, PROMPT_HEAD]))  # S0-K 1, written out from the brief



def _key(text, model_id=MODEL, prompt_sha=PROMPT_SHA):
    """S0-K 1 written out from the brief: sha256(json.dumps([sha256(text), model_id, prompt_sha256]))."""
    return _sha(json.dumps([_sha(text), model_id, prompt_sha]))


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except s012.Blocked as err:
        return str(err)
    return "no refusal"


@pytest.fixture(autouse=True)
def no_real_claude(tmp_path_factory, monkeypatch):
    """Safety net, asserts nothing: every test runs with a `claude` first on PATH that exits 1, so no bug or mutant
    can reach the owner's real CLI and subscription (tests that need a marker put their own script before it)."""
    folder = tmp_path_factory.mktemp("fake-claude-bin")
    (folder / "claude").write_text("#!/bin/sh\nexit 1\n")
    (folder / "claude").chmod(0o755)
    monkeypatch.setenv("PATH", f"{folder}:{os.environ['PATH']}")


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _hand_summaries(texts):
    keys = sorted({_key(t) for t in texts})
    return {k: f"S{n}." for n, k in enumerate(keys, start=1)}


def _fused(row, by_id):
    keep = ("id", "repo", "file", "name", "unit_start", "start_line", "end_line")
    return [dict({k: by_id[i][k] for k in keep}, read_end_line=by_id[i]["end_line"]) for i in row["fused"]]

def _jina_tokenizer():
    from tokenizers import Tokenizer
    assert _sha_file(JINA_TOK) == JINA_TOK_SHA
    tok = Tokenizer.from_file(JINA_TOK)
    tok.no_truncation()
    tok.no_padding()
    return tok


JQ = "Where is the retry loop?"
JHEAD = "S1. Sends a request.\na/b.py :: send\n"  # summary line, then H's header line
J1024 = JHEAD + " ".join(["the"] * 998)  # (JQ, J1024) counts 1024 jina tokens (RED scratch count, checked below)
J1025 = JHEAD + " ".join(["the"] * 999)


class _FakeCrossEncoder:
    """The model boundary of rerank.CrossEncoderScorer: the real jina tokenizer (truncation at 1024, as fastembed sets
    it) and a `rerank` that records the texts it is given; no ONNX model."""
    calls = []

    def __init__(self, model_name, cache_dir, threads, local_files_only):
        from tokenizers import Tokenizer

        class Model:
            tokenizer = Tokenizer.from_file(JINA_TOK)
        Model.tokenizer.enable_truncation(max_length=1024)
        self.model = Model()

    def rerank(self, query, texts, batch_size):
        _FakeCrossEncoder.calls.append((query, list(texts)))
        return [0.0] * len(texts)


def test_jina_limit_counts_the_pair_with_the_summary_and_a_cut_keeps_the_summary_and_header_whole():
    """Break (J edge): `>=` for `>` at the limit (1024 tokens is not over), the pair counted without the question or
    without special tokens (1025 read as in), or a cut that removes the summary or header instead of the code's tail.
    The real pinned jina tokenizer.json (file, sha256 checked, no model); the cut goes through the frozen
    rerank.CrossEncoderScorer.fit with a double at the model boundary."""
    tok = _jina_tokenizer()
    counts = (len(tok.encode(JQ, J1024).ids), len(tok.encode(JQ, J1025).ids))
    over = (s012.jina_limit(JQ, J1024, tok), s012.jina_limit(JQ, J1025, tok))
    sys.path.insert(0, os.path.join(LAB, "shared"))
    import rerank
    scorer = rerank.CrossEncoderScorer("6d", "/nonexistent", 1, encoder_cls=_FakeCrossEncoder)
    _FakeCrossEncoder.calls.clear()
    scorer(JQ, [J1024, J1025])
    sent = _FakeCrossEncoder.calls[0][1]
    assert (counts, over) == ((1024, 1025), (False, True))
    assert (sent[0] == J1024, sent[1] == J1024, sent[1].startswith(JHEAD), scorer.counts()["cut"]) == (
        True, True, True, 1)

class TripwireHit(Exception):
    """Raised by a tripwire: `engine.start`, `engine.scorecache.ScoreCache` or `s012.run_claude` was reached."""


@pytest.fixture
def tripwires(monkeypatch):
    """`engine.start` (engine.py:102) and `engine.scorecache.ScoreCache` (engine.py:198) replaced by tripwires that
    record their name and raise TripwireHit; `engine` is the module coverage.py:17 imports by name, so every route of
    s012 to E.start or ScoreCache reaches these. Returns the list of names hit."""
    monkeypatch.syspath_prepend(os.path.join(LAB, "swap-rerun", "index"))
    import engine
    hits = []

    def trip(name):
        def wire(*args, **kwargs):
            hits.append(name)
            raise TripwireHit(name)
        return wire
    monkeypatch.setattr(engine, "start", trip("E.start"))
    monkeypatch.setattr(engine.scorecache, "ScoreCache", trip("ScoreCache"))
    return hits

def _main(argv):
    """(rc, tripwire name or None): main's return code, or the tripwire that stopped it."""
    try:
        return s012.main(argv), None
    except TripwireHit as err:
        return None, str(err)

def _write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))
    return _sha_file(path)


QID = "R4-python-20"  # a real dev id (its gold record is read); the pool below is hand-made
T1 = "a/b.py :: f\ndef f():\n    return 1"
T2 = "a/b.py :: g\ndef g():\n    return 2"
POOL_PIECES = {pid: {"id": pid, "repo": "requests", "file": "a/b.py", "name": name, "language": "python",
                     "unit_start": start, "start_line": start, "end_line": start + 1, "read_end_line": start + 1,
                     "text": text}
               for pid, name, start, text in (("p1", "f", 1, T1), ("p2", "g", 3, T2), ("p3", "f", 1, T1))}
CACHE_HEADER = {"model_id": MODEL, "prompt_sha256": PROMPT_SHA, "system": SYSTEM, "prompt_head": PROMPT_HEAD,
                "cli_version": "2.0.0 (Claude Code)"}


def _line(text, summary, model=MODEL, prompt=PROMPT_SHA):
    raw = summary + "\n"
    return {"key": _key(text, model, prompt), "text_sha256": _sha(text), "model_id": model, "prompt_sha256": prompt,
            "summary": summary, "raw": raw, "raw_sha256": _sha(raw), "seconds": 1.5,
            "usage": {"input_tokens": 40, "output_tokens": 12}}


def _run_folder(tmp_path, pieces, questions, group="near"):
    """A run folder after freeze, parity, stage 1's screen and jina-base: freeze/ (manifest with the live brief and
    ruling sha256), parity.json saying parity_ok true, screen-1.json not-carried, jina-base/result.json."""
    run = tmp_path / "run"
    stamp = {"brief_sha256": _sha_file(BRIEF), "ruling_sha256": _sha_file(RULING)}
    files = {"pools.json": _write(run / "freeze" / "pools.json", {"stamp": stamp, "questions": questions,
                                                                  "pieces": pieces}),
             "shortlist.json": _write(run / "freeze" / "shortlist.json", {"stamp": stamp, "questions": {
                 q: {"repo": "requests", "language": "python", "group": group, "first_hit_rank": 2}
                 for q in questions}})}
    _write(run / "freeze" / "manifest.json", dict(stamp, files=files))
    _write(run / "parity.json", dict(stamp, parity_ok=True))
    _write(run / "screen-1.json", dict(stamp, screen="not-carried", decision="owner"))
    _write(run / "jina-base" / "result.json", dict(stamp, jina_parity_ok=True))
    return run


def _cache_dir(tmp_path, lines):
    folder = tmp_path / "summaries"
    folder.mkdir()
    (folder / "summaries.jsonl").write_text("".join(json.dumps(x) + "\n" for x in [CACHE_HEADER] + lines))
    return folder


def _scoring_run(tmp_path, monkeypatch, texts):
    """The hand pool of QID (p1, p2, p3; p3 has p1's text) with a summary cache holding a line for each of `texts`."""
    run = _run_folder(tmp_path, POOL_PIECES, {QID: {"fused": ["p1", "p2", "p3"], "ranked": ["p2", "p1", "p3"],
                                                    "scores": [0.25, 0.5, 0.25]}})
    monkeypatch.setattr(s012, "SUMMARIES", str(_cache_dir(tmp_path, [_line(t, f"Does {i}.")
                                                                     for i, t in enumerate(texts)])))
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    return run


def _missing(fn, *args):
    try:
        fn(*args)
    except s012.Missing:
        return "Missing"
    return "no miss"


def test_a_summary_cache_miss_refuses_scoring_before_jina_and_keys_carry_model_and_prompt(tmp_path, capsys,
                                                                                         monkeypatch, tripwires):
    """Break (K edge): a scoring step whose cache lacks one pool key goes on (or stops only after E.start or a
    ScoreCache open, tripwires), or names another key; a key that ignores the model id or the prompt sha256 (a lookup
    under model-B or prompt P2 would find model-A's line); `get` returning None instead of raising Missing; `put`
    overwriting a present key (bytes must not change)."""
    run = _scoring_run(tmp_path, monkeypatch, [T1])
    rc = _main(["stage2", "--run", str(run), "--n", "1"])
    out = capsys.readouterr().out
    blocked = [ln for ln in out.splitlines() if ln.startswith("BLOCKED")]
    assert (rc, blocked, tripwires) == ((1, None), [f"BLOCKED summary-missing {_key(T2, MODEL, PROMPT_SHA)}"], [])
    path = tmp_path / "one" / "summaries.jsonl"
    path.parent.mkdir()
    line = _line(T1, "Returns 1.", model="model-A")
    path.write_text(json.dumps(dict(CACHE_HEADER, model_id="model-A")) + "\n" + json.dumps(line) + "\n")
    before = path.read_bytes()
    cache = s012.Cache(str(path))
    p2 = "0" * 64
    keys = [s012.key(T1, "model-A", PROMPT_SHA), s012.key(T1, "model-B", PROMPT_SHA), s012.key(T1, "model-A", p2)]
    got = (cache.get(_key(T1, "model-A", PROMPT_SHA)), _missing(cache.get, _key(T1, "model-B", PROMPT_SHA)),
           _missing(cache.get, _key(T1, "model-A", p2)))
    dup = _refusal(cache.put, dict(line, summary="Returns 2."))
    assert (keys[0] == _key(T1, "model-A", PROMPT_SHA), len(set(keys)), got) == (
        True, 3, ("Returns 1.", "Missing", "Missing"))
    assert (dup.split(" ")[0], path.read_bytes() == before) == ("cache-dup", True)

STEP_ARGS = {"freeze": [], "parity": [], "stage1": ["--n", "1"], "screen": ["--stage", "1"], "haiku-time": [],
             "summarize": [], "jina-base": [], "stage2": ["--n", "1"], "report": []}

def _reply(result, is_error=False, model="claude-haiku-4-5-20251001"):
    """The full `claude -p --output-format json` result object (fields as the CLI prints them; UNKNOWN per the brief
    until haiku-time records the real key set)."""
    return json.dumps({"type": "result", "subtype": "success", "is_error": is_error, "duration_ms": 1200,
                       "duration_api_ms": 1100, "num_turns": 1, "result": result, "session_id": "s-1",
                       "total_cost_usd": 0.001,
                       "usage": {"input_tokens": 40, "cache_creation_input_tokens": 0,
                                 "cache_read_input_tokens": 3000, "output_tokens": 12,
                                 "server_tool_use": {"web_search_requests": 0}, "service_tier": "standard"},
                       "modelUsage": {model: {"inputTokens": 40, "outputTokens": 12, "cacheReadInputTokens": 3000,
                                              "cacheCreationInputTokens": 0, "webSearchRequests": 0,
                                              "costUSD": 0.001, "contextWindow": 200000}},
                       "permission_denials": [], "uuid": "u-1"})


class _Runner:
    """The subprocess boundary double: records every call (argv, stdin, env, cwd and what the cwd held at call time)
    and replies with `reply(stdin)` for `claude -p`, or a version line for `claude --version`."""

    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def __call__(self, argv, stdin, cwd, env, timeout):
        self.calls.append({"argv": list(argv), "stdin": stdin, "env": dict(env), "cwd": os.path.realpath(cwd),
                           "cwd_held": sorted(os.listdir(cwd))})
        if list(argv) == ["claude", "--version"]:
            return {"rc": 0, "stdout": "2.0.0 (Claude Code)\n", "stderr": "", "timeout": False, "seconds": 0.1}
        rc, out = self.reply(stdin)
        return {"rc": rc, "stdout": out, "stderr": "", "timeout": False, "seconds": 1.5}

    def asks(self):
        return [c for c in self.calls if "-p" in c["argv"]]


def _haiku_run(tmp_path, monkeypatch, name, reply):
    """haiku-time on a hand freeze/ whose question row holds a question id, a gold line and a score the summarizer
    must never see; a fresh summary cache folder; `reply` behind the runner double. (rc, out, runner, cache file)."""
    root = tmp_path / name
    root.mkdir()
    pieces = {pid: dict(p, repo="requests") for pid, p in POOL_PIECES.items()}
    run = _run_folder(root, pieces, {"Q-SECRET-1": {"fused": ["p1", "p2", "p3"], "ranked": ["p1", "p2", "p3"],
                                                    "scores": [0.123456, 0.0, -1.0], "gold": "G-LINE-481-510"}})
    monkeypatch.setattr(s012, "SUMMARIES", str(root / "summaries"))
    runner = _Runner(reply)
    monkeypatch.setattr(s012, "run_claude", runner)
    rc = s012.main(["haiku-time", "--run", str(run)])
    path = root / "summaries" / "summaries.jsonl"
    lines = path.read_text().splitlines() if path.exists() else []
    return rc, runner, lines

def test_haiku_sees_only_the_prompt_and_piece_text_with_tools_off_in_an_empty_cwd_and_stops_on_a_usage_limit(
        tmp_path, capsys, monkeypatch):
    """Break (S): the question id, gold line or a score in any stdin, argv or env; stdin other than PROMPT_HEAD + the
    piece text (or not in sha256 order); `--tools ""` missing; a cwd inside the lab or not empty; a CLAUDE* variable
    or anything beyond HOME PATH USER LANG DISABLE_AUTOUPDATER in the env; a usage-limit reply (is_error true, or
    exit 0 with the limit text as the result) written as a summary, retried, or not ending with exit 3."""
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.setenv("CLAUDE_CODE_MESSAGING_TOKEN", "x")
    monkeypatch.setenv("LANG", "C.UTF-8")
    monkeypatch.setenv("USER", "tester")
    rc, runner, lines = _haiku_run(tmp_path, monkeypatch, "ok", lambda stdin: (0, _reply("Returns a number.")))
    capsys.readouterr()
    asks = runner.asks()
    order = sorted([T1, T2], key=_sha)
    seen = json.dumps(runner.calls)
    tools = [c["argv"][c["argv"].index("--tools") + 1] if "--tools" in c["argv"] else None for c in asks]
    assert (rc, [c["stdin"] for c in asks], len(lines)) == (0, [PROMPT_HEAD + t for t in order], 3)
    assert ([s for s in ("Q-SECRET-1", "G-LINE-481-510", "0.123456") if s in seen], tools) == ([], ["", ""])
    assert ({c["cwd_held"] == [] and not c["cwd"].startswith(LAB) for c in runner.calls},
            {frozenset(c["env"]) for c in runner.calls}) == (
        {True}, {frozenset({"HOME", "PATH", "USER", "LANG", "DISABLE_AUTOUPDATER"})})
    limit = []
    for name, reply in (("err", lambda stdin: (1, _reply("usage limit reached", is_error=True))),
                        ("zero", lambda stdin: (0, _reply("You've hit your usage limit · resets 5pm")))):
        rc, runner, lines = _haiku_run(tmp_path, monkeypatch, name, reply)
        out = capsys.readouterr().out
        limit.append((rc, "BLOCKED usage-limit" in out, len(runner.asks()),
                      [ln for ln in lines if '"summary"' in ln]))
    assert limit == [(3, True, 1, []), (3, True, 1, [])]


def test_a_scoring_step_never_starts_claude_on_a_full_cache_or_on_a_missing_key(tmp_path, capsys, monkeypatch,
                                                                                 tripwires):
    """Break (K/B): a scoring step that calls the summarizer (a live `claude`) for a missing key, or at all, instead of
    reading the cache as plain JSON lines. `claude` on PATH is a tmp script that writes a marker; the jina model
    loader (E.start) is tripwired, so the full-cache run must reach it after the summary read and stop there."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    marker = tmp_path / "claude-was-called"
    script = bin_dir / "claude"
    script.write_text(f"#!/bin/sh\ntouch {marker}\nexit 1\n")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    (tmp_path / "full").mkdir()
    (tmp_path / "part").mkdir()
    full = _scoring_run(tmp_path / "full", monkeypatch, [T1, T2])
    first = _main(["stage2", "--run", str(full), "--n", "1"])
    out1 = capsys.readouterr().out
    hit_full = list(tripwires)
    part = _scoring_run(tmp_path / "part", monkeypatch, [T2])
    second = _main(["stage2", "--run", str(part), "--n", "1"])
    out2 = capsys.readouterr().out
    assert (first, hit_full, "summary-missing" in out1, marker.exists()) == ((None, "E.start"), ["E.start"], False,
                                                                              False)
    assert (second, f"BLOCKED summary-missing {_key(T1, MODEL, PROMPT_SHA)}" in out2, tripwires, marker.exists()) == (
        (1, None), True, ["E.start"], False)


def test_a_model_step_refuses_an_existing_jina_cache_before_start_or_any_score_cache(tmp_path, capsys, monkeypatch,
                                                                                     tripwires):
    """Break (B): `stage2` or `jina-base` accepts a step folder whose jina-cache.jsonl already exists (ScoreCache,
    engine.py:198, would reuse or truncate it, so `reused 0` and JINA-PARITY are false), refuses only after E.start or
    a ScoreCache open (tripwires), changes the file's bytes, or also refuses with the cache text when no file exists."""
    run = tmp_path / "run"
    monkeypatch.setenv("LANE_LOG", str(tmp_path / "lane.log"))
    monkeypatch.setattr(s012, "SUMMARIES", str(tmp_path / "summaries"))
    got = []
    for step, folder, extra in (("stage2", "stage2-1", ["--n", "1"]), ("jina-base", "jina-base", [])):
        cache = run / folder / "jina-cache.jsonl"
        cache.parent.mkdir(parents=True)
        cache.write_text('{"settings": {"model": "hand"}}\n')
        rc = _main([step, "--run", str(run)] + extra)
        got.append((rc, capsys.readouterr().out.split(" ")[0:2], cache.read_text()))
        cache.unlink()
        rc2 = _main([step, "--run", str(run)] + extra)
        got.append((rc2[0] != 0, "cache-exists" in capsys.readouterr().out))
    hand = '{"settings": {"model": "hand"}}\n'
    assert (got, tripwires) == ([((1, None), ["BLOCKED", "cache-exists"], hand), (True, False),
                                 ((1, None), ["BLOCKED", "cache-exists"], hand), (True, False)], [])



def test_the_summary_goes_in_front_of_h_text_for_each_piece_and_nothing_else_reaches_jina(tmp_path):
    """Break (J): summaries off not equal to H (scores past 1e-4 or other ranked ids: another text or order fed);
    on: the summary after the text, no "\\n" between, H's header line dropped, a summary looked up under another
    piece's key (every slot's text sha256 is checked), candidates or their order changed; and the join giving one text
    under 3 ids different summaries."""
    sys.path.insert(0, os.path.join(LAB, "shared"))
    import retrieval as R
    R.no_network()
    sys.path.insert(0, os.path.join(LAB, "swap-rerun", "r8"))
    import score_r10
    E = score_r10._load("index").C.E
    one = _json(os.path.join(H, "run-1", "dev", "result.json"))["questions"]
    by_id = {p["id"]: p for p in _json(os.path.join(H, "run-1", "index", "pieces.json"))}
    record = [q for q in _json(GOLD)["queries"] if q["id"] == QID][0]
    row = one[QID]
    fused = _fused(row, by_id)
    texts = {i: by_id[i]["text"] for i in row["fused"]}
    meta = {"settings": E.settings()}
    (tmp_path / "off").mkdir()
    (tmp_path / "on").mkdir()
    got = s012.rerank([record], {QID: fused}, texts, None, MODEL, str(tmp_path / "off" / "jina-cache.jsonl"), meta)
    scores, ranked = got[0].get(QID, []), [e["id"] for e in got[1].get(QID, [])]
    diff = max((abs(a - b) for a, b in zip(scores, row["scores"])), default=float("inf"))
    assert (len(scores), diff <= 1e-4, ranked == row["ranked"]) == (50, True, True)

    hand = _hand_summaries(texts.values())
    got = s012.rerank([record], {QID: fused}, texts, hand, MODEL, str(tmp_path / "on" / "jina-cache.jsonl"), meta)
    with open(tmp_path / "on" / "jina-cache.jsonl", encoding="utf-8") as fh:
        slots = {r["id"]: r["h"] for r in map(json.loads, fh.read().splitlines()[1:])}
    want = {n: _sha(hand[_key(texts[i])] + "\n" + texts[i]) for n, i in enumerate(row["fused"])}
    first = got[3].get(row["fused"][0], "")
    assert (len(slots), slots == want, first.startswith(hand[_key(texts[row["fused"][0]])] + "\n" + HEAD0),
            first == hand[_key(texts[row["fused"][0]])] + "\n" + texts[row["fused"][0]]) == (50, True, True, True)
    assert sorted(e["id"] for e in got[1].get(QID, [])) == sorted(row["fused"])

    dup = one[DUP]
    dtexts = {i: by_id[i]["text"] for i in dup["fused"]}
    dhand = _hand_summaries(dtexts.values())
    joined = s012.join(_fused(dup, by_id), dtexts, dhand, MODEL)
    want3 = dhand[_key(dtexts[DUP_IDS[0]])] + "\n" + dtexts[DUP_IDS[0]]
    assert (len(joined), [joined.get(i) == want3 for i in DUP_IDS], len({dtexts[i] for i in DUP_IDS})) == (
        50, [True, True, True], 1)
