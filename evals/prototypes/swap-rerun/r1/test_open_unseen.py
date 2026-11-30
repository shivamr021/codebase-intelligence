"""open_unseen.py tests (.venv-app), all tagged `new` (LANE-R1-UNSEEN.md "What varies" D1): the owner-open wrapper
that swaps rerank_r1's "all 3 dev verdicts" unseen gate for an owner gate covering r1a and r1b only, keeping the
asked arm's own verdict check, its dev part 4, and (r1b) its dev repeat-pass. Each test names the break it catches.
Expectations are hand-worked literals. The run folders are tmp folders whose dev verdicts are written by rerank_r1's
own writer (`_stamp` + `_publish`), so `rerank_r1._verdict_ok` passes for real. Step functions are stubbed where a
test needs the gate to open, so no result is computed and no test makes a real network call."""
import hashlib
import json
import os
import sys

import pytest

sys.dont_write_bytecode = True
import rerank_r1 as R1  # noqa: E402

ORIGINAL_GATE = R1.unseen_gate  # captured before open_unseen is ever imported (test 1 checks it is restored)
V = R1.V
HERE = os.path.dirname(os.path.abspath(__file__))
BRIEF_R1 = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/split-p4/LANE-R1.md"
RULING = 'owner 2026-11-26 "ok, go": open unseen sets for R1a and R1b before R1c\'s dev verdict'  # brief, verbatim
HAND_KEY = "pa-HANDKEYxq7Rz0123456789abcdefghijklmnopqrstu"  # a hand key string, never the real one
UNSEEN = "heldout,github,r10"


def _wrapper():
    """open_unseen, imported only inside a test (after ORIGINAL_GATE was taken)."""
    import open_unseen
    return open_unseen


def _refusal(fn, *args, **kwargs):
    """The Blocked message, or the string `no refusal` (so a gate that accepts fails on its own assertion)."""
    try:
        fn(*args, **kwargs)
    except V.Blocked as err:
        return str(err)
    return "no refusal"


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _piece(pid, file, start, end, repo="flask"):
    return {"id": pid, "repo": repo, "file": file, "start_line": start, "end_line": end, "read_end_line": end}


# Hand pieces (as test_rerank_r1.py): B-F in their own files, G (gold.py 20-30) holds the answer span 25-26.
HAND = {p["id"]: p for p in [_piece("A", "app.py", 1, 10)] + [_piece(x, f"{x.lower()}.py", 1, 9) for x in "BCDEF"]
        + [_piece("G", "gold.py", 20, 30)]}
GOLD = {"id": "D-1", "repo": "flask", "language": "python", "file": "gold.py", "start_line": 25, "end_line": 26,
        "question": "where is the gold?"}
CANDS = ["F", "E", "D", "C", "B", "G", "A"]
S_ONE = {"F": 0.30, "E": 0.40, "D": 0.50, "C": 0.60, "B": 0.90, "G": 0.80, "A": 0.10}


def _put(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))


def _dev_arm(run, arm, part4=True):
    """One arm's dev evidence as rerank_r1 leaves it: run-1 and replay-1 (and run-2 for a paid arm) result.json from
    rerank_r1.rerank_row; a paid arm's run-2/dev/repeat-pass.json from rerank_r1.repeat_check (its only writer); and
    dev-verdict.json from rerank_r1's own stamp and write-once publish, naming each result file's sha256."""
    d = run / arm
    order = sorted(range(len(CANDS)), key=lambda k: -S_ONE[CANDS[k]])
    rows = {GOLD["id"]: R1.rerank_row(GOLD, CANDS, [S_ONE[c] for c in CANDS], order, HAND)}
    labs = ("run-1", "replay-1") + (("run-2",) if arm in R1.PAID_ARMS else ())
    for lab in labs:
        _put(d / lab / "dev" / "result.json", {"set": "dev", "run": lab, "questions": rows})
    if arm in R1.PAID_ARMS:
        R1.repeat_check(str(d), "dev", HAND)
    shas = {f"{lab}/dev/result.json": _sha(d / lab / "dev" / "result.json") for lab in labs}
    R1._publish(str(d / "dev-verdict.json"), dict(R1._stamp(), arm=arm, arms=3, result_sha256=shas,
                                                  part4={"holds": part4, "flips": []}))


def _folder(tmp_path, arms, part4=None):
    run = tmp_path / "run"
    run.mkdir()
    for arm in arms:
        _dev_arm(run, arm, (part4 or {}).get(arm, True))
    return run


def _tree(root):
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


def _stub_steps(monkeypatch, run):
    """Replace rerank_r1's step functions (the work after the gate) with recorders: which step ran, for which arm and
    sets, whether the gate then in force was not the original, and whether owner-open.json already existed."""
    calls = []

    def make(name):
        def step(a, sets, *_x, **_k):
            calls.append({"step": name, "arm": a.arm, "sets": sets, "gate_patched": R1.unseen_gate is not ORIGINAL_GATE,
                          "owner_open_seen": (run / a.arm / "owner-open.json").exists()})
            return 0
        return step
    for name in ("_judge", "_rerank", "_score", "_replay_paid", "_repeat_step"):
        monkeypatch.setattr(R1, name, make(name))
    return calls


def _open(capsys, argv):
    """(rc, stdout lines) of open_unseen.main(argv); an argparse exit comes back as the rc `SystemExit <code>`."""
    capsys.readouterr()
    try:
        rc = _wrapper().main(argv)
    except SystemExit as err:
        rc = f"SystemExit {err.code}"
    return rc, capsys.readouterr().out.splitlines()


# --- middle -----------------------------------------------------------------------------------------------------------

def test_r1b_with_its_own_dev_verdict_and_repeat_pass_but_no_r1c_verdict_opens_unseen_through_the_patched_gate(
        tmp_path, monkeypatch, capsys):
    """Break (middle 1): the wrapper not swapping the gate (the original refuses: r1c has no verdict), swapping a copy
    the CLI never calls (rerank_r1.main looks `unseen_gate` up at call time), not restoring the original after main
    returns (a later plain rerank_r1 call in the same process would skip the 3-verdict gate), or no OWNER-OPEN line.
    Hand: r1a and r1b hold valid dev verdicts, r1c none -> the original says `r1c has no readable dev-verdict.json
    (FileNotFoundError)`; the wrapper runs judge once for r1b on the 3 unseen sets with the patched gate in force."""
    run = _folder(tmp_path, ("r1a", "r1b"))
    refused = _refusal(R1.unseen_gate, str(run), "r1b")
    calls = _stub_steps(monkeypatch, run)
    rc, out = _open(capsys, ["--owner-open", RULING, "judge", "--run", str(run), "--arm", "r1b", "--sets", UNSEEN])
    assert (refused, rc, [{k: c[k] for k in ("step", "arm", "sets", "gate_patched")} for c in calls],
            [ln for ln in out if ln.startswith("OWNER-OPEN")], R1.unseen_gate is ORIGINAL_GATE) == (
        "read-once unseen sets need all 3 dev verdicts first: r1c has no readable dev-verdict.json (FileNotFoundError)",
        0, [{"step": "_judge", "arm": "r1b", "sets": ["heldout", "github", "r10"], "gate_patched": True}],
        [f"OWNER-OPEN r1b {RULING}"], True)


def test_owner_open_json_is_written_once_before_any_step_and_a_second_look_keeps_it_and_adds_a_log_row(
        tmp_path, monkeypatch, capsys):
    """Break (middle 2): owner-open.json written after the step (a crash mid-pass leaves results with no record of
    the ruling), rewritten on each call (its time moves, so the first opening is lost), missing a field or a hash
    (the ruling not tied to the code and brief that ran), or the log not append-only (a crash rerun hides as a first
    look). Hand: `rerank --n 1` then `judge` for r1b -> owner-open.json present when each step starts, the same bytes,
    mtime and inode after the second call, 2 log rows [rerank, judge], and only those 2 new files in the folder."""
    run = _folder(tmp_path, ("r1a", "r1b"))
    calls = _stub_steps(monkeypatch, run)
    before = _tree(run)
    path, log = run / "r1b" / "owner-open.json", run / "r1b" / "owner-open-log.jsonl"
    rc1, _out = _open(capsys, ["--owner-open", RULING, "rerank", "--run", str(run), "--arm", "r1b", "--n", "1",
                               "--sets", UNSEEN])
    raw1, st1 = (path.read_bytes(), path.stat()) if path.exists() else (b"{}", None)
    rc2, _out = _open(capsys, ["--owner-open", RULING, "judge", "--run", str(run), "--arm", "r1b", "--sets", UNSEEN])
    raw2, st2 = (path.read_bytes(), path.stat()) if path.exists() else (b"", None)
    doc = json.loads(raw1)
    rows = [json.loads(ln) for ln in log.read_text().splitlines()] if log.exists() else []
    same_file = st1 is not None and st2 is not None and (st1.st_mtime_ns, st1.st_ino) == (st2.st_mtime_ns, st2.st_ino)
    assert (rc1, rc2, sorted(doc), {k: doc.get(k) for k in ("ruling", "covers", "rerank_r1_sha256",
                                                            "open_unseen_sha256", "brief_sha256")},
            [c["owner_open_seen"] for c in calls], raw2 == raw1, same_file, [r.get("step") for r in rows],
            [sorted(r) for r in rows], sorted(set(_tree(run)) - set(before))) == (
        0, 0, ["brief_sha256", "covers", "open_unseen_sha256", "rerank_r1_sha256", "ruling", "time"],
        {"ruling": RULING, "covers": ["r1b"], "rerank_r1_sha256": _sha(os.path.join(HERE, "rerank_r1.py")),
         "open_unseen_sha256": _sha(os.path.join(HERE, "open_unseen.py")), "brief_sha256": _sha(BRIEF_R1)},
        [True, True], True, True, ["rerank", "judge"], [["step", "time"], ["step", "time"]],
        ["r1b/owner-open-log.jsonl", "r1b/owner-open.json"])


# --- edges (the original gate's own-arm parts, kept) ------------------------------------------------------------------

def _refused(capsys, monkeypatch, run, argv):
    """(rc, BLOCKED lines, step calls, files added under run) for one wrapper call."""
    calls = _stub_steps(monkeypatch, run)
    before = _tree(run)
    rc, out = _open(capsys, argv)
    return rc, [ln for ln in out if ln.startswith("BLOCKED")], calls, sorted(set(_tree(run)) - set(before))


def test_an_r1b_verdict_whose_dev_part_4_does_not_hold_is_refused(tmp_path, monkeypatch, capsys):
    """Break (edge 3): the owner gate dropping the original gate's part-4 check (an arm whose dev run 1 and replay
    flipped hit5 opens its unseen sets), or reading part 4 of another arm. Hand: r1b's own verdict is valid by
    `_verdict_ok` but says part4.holds false; r1a's says true -> `read-once r1b: dev part 4 (flips) does not hold`,
    no step, no file written."""
    run = _folder(tmp_path, ("r1a", "r1b"), part4={"r1b": False})
    got = _refused(capsys, monkeypatch, run, ["--owner-open", RULING, "judge", "--run", str(run), "--arm", "r1b",
                                              "--sets", UNSEEN])
    assert got == (1, ["BLOCKED read-once r1b: dev part 4 (flips) does not hold"], [], [])


def _repeat_missing(path):
    path.unlink()


def _repeat_sha_changed(path):
    doc = json.loads(path.read_text())
    doc["result_sha256"]["run-2/dev/result.json"] = "0" * 64
    path.unlink()
    path.write_text(json.dumps(doc))


REPEAT_BREAKS = {"missing": (_repeat_missing, "no readable {path} (FileNotFoundError)"),
                 "sha changed": (_repeat_sha_changed, "run-2/dev/result.json differs from {path}")}


@pytest.mark.parametrize("case", sorted(REPEAT_BREAKS))
def test_an_r1b_verdict_without_a_matching_dev_repeat_pass_is_refused(tmp_path, monkeypatch, capsys, case):
    """Break (edge 4): the owner gate dropping r1b's dev repeat-pass check (the dev run 2 that judged rerank-3's noise
    could be gone or swapped), checking only that the file exists (a repeat-pass naming another run-2 passes), or
    calling repeat_check / repeat_pass in the gate (they write, and raise `out-exists` on a second look). Hand: r1b's
    verdict is valid; its run-2/dev/repeat-pass.json is deleted -> `repeat-pass dev - no readable <path>
    (FileNotFoundError)`; or its run-2 result sha256 set to 64 zeros -> `repeat-pass dev - run-2/dev/result.json
    differs from <path>`. No step, no file written."""
    run = _folder(tmp_path, ("r1a", "r1b"))
    path = run / "r1b" / "run-2" / "dev" / "repeat-pass.json"
    brk, tail = REPEAT_BREAKS[case]
    brk(path)
    got = _refused(capsys, monkeypatch, run, ["--owner-open", RULING, "judge", "--run", str(run), "--arm", "r1b",
                                              "--sets", UNSEEN])
    want = "BLOCKED repeat-pass dev - " + tail.format(path=os.path.join(str(run / "r1b"), "run-2", "dev",
                                                                        "repeat-pass.json"))
    assert got == (1, [want], [], [])


# --- bad (wrong arm, missing ruling, tampered verdict) -----------------------------------------------------------------

def test_the_wrapper_without_owner_open_refuses_before_any_step_and_writes_nothing(tmp_path, monkeypatch, capsys):
    """Break (bad 5): the wrapper running with no ruling (it would open unseen sets on a bare call, or fall through
    to rerank_r1's own CLI and its argparse exit), the flag accepted anywhere but first, or a file written before the
    refusal. Hand: no args at all (step 0's free check), and a full judge call with no flag -> both `open_unseen.py
    needs --owner-open`, rc 1, no step, no file."""
    run = _folder(tmp_path, ("r1a", "r1b"))
    got = [_refused(capsys, monkeypatch, run, argv) for argv in
           ([], ["judge", "--run", str(run), "--arm", "r1b", "--sets", UNSEEN])]
    assert got == [(1, ["BLOCKED open_unseen.py needs --owner-open"], [], [])] * 2


def test_the_owner_gate_refuses_arm_r1c_even_with_a_valid_r1c_verdict_and_writes_nothing(tmp_path, monkeypatch,
                                                                                         capsys):
    """Break (bad 6): the override reaching r1c (the owner opened r1a and r1b only; R1c's tie rule is still being
    written in LANE-R1C-TIE.md, so its unseen scores must stay unread), the arm checked after a file is written, or
    an owner-open.json written under r1c/. Hand: all three arms hold valid dev verdicts, part 4 holds and r1c's
    repeat-pass is present, so only the arm rule can refuse: `judge --arm r1c --sets heldout` -> `owner-open covers
    r1a and r1b only`, rc 1, no step, no file."""
    run = _folder(tmp_path, ("r1a", "r1b", "r1c"))
    got = _refused(capsys, monkeypatch, run, ["--owner-open", RULING, "judge", "--run", str(run), "--arm", "r1c",
                                              "--sets", "heldout"])
    assert got == (1, ["BLOCKED owner-open covers r1a and r1b only"], [], [])


def test_an_empty_or_blank_ruling_is_refused_and_a_ruling_other_than_RULING_is_refused(tmp_path, monkeypatch,
                                                                                       capsys):
    """Break (bad 7): an empty or all-space ruling accepted (owner-open.json would record no ruling), the ruling not
    stripped before the check (3 spaces pass as text), or a ruling that differs from the constant accepted (a retyped
    or truncated text, e.g. quotes lost in the shell). Hand, three cases: RULING set to "" and "" passed; RULING set to
    "   " and "   " passed -> both `owner-open needs ruling text` (equality holds, so only the blank check refuses);
    the real RULING with "   " passed -> `owner-open ruling differs from RULING`. Each: rc 1, no step, no file."""
    run = _folder(tmp_path, ("r1a", "r1b"))
    O = _wrapper()
    got = []
    for constant, given in (("", ""), ("   ", "   "), (RULING, "   ")):
        monkeypatch.setattr(O, "RULING", constant)
        got.append(_refused(capsys, monkeypatch, run, ["--owner-open", given, "judge", "--run", str(run), "--arm",
                                                       "r1b", "--sets", UNSEEN]))
    assert got == [(1, ["BLOCKED owner-open needs ruling text"], [], [])] * 2 + [
        (1, ["BLOCKED owner-open ruling differs from RULING"], [], [])]


def test_an_r1b_verdict_whose_result_file_changed_by_one_byte_is_refused_with_verdict_oks_error(tmp_path,
                                                                                                monkeypatch, capsys):
    """Break (bad 8): the owner gate bypassing `rerank_r1._verdict_ok` (checking only that dev-verdict.json exists, or
    only its code and brief hashes), so a verdict whose result file was rewritten after judging opens the unseen
    sets; or the error reworded (the report cites `_verdict_ok`'s own text). Hand: r1b's replay-1/dev/result.json
    gets one byte changed ("dev" -> "deW"); repeat-pass does not name that file, so only the verdict check can refuse:
    `r1b replay-1/dev/result.json differs from its dev-verdict.json sha256`, rc 1, no step, no file."""
    run = _folder(tmp_path, ("r1a", "r1b"))
    path = run / "r1b" / "replay-1" / "dev" / "result.json"
    raw = path.read_bytes()
    path.write_bytes(raw.replace(b'"dev"', b'"deW"', 1))
    got = _refused(capsys, monkeypatch, run, ["--owner-open", RULING, "judge", "--run", str(run), "--arm", "r1b",
                                              "--sets", UNSEEN])
    assert (len(raw) == path.stat().st_size, got) == (
        True, (1, ["BLOCKED r1b replay-1/dev/result.json differs from its dev-verdict.json sha256"], [], []))


# --- guard for every test in this file (copied from test_rerank_r1.py:499-527) ------------------------------------------

_HOOK = []


@pytest.fixture(autouse=True)
def _no_network_and_tmp_paths(tmp_path, monkeypatch):
    """Break it stops: a GREEN draft reaching ai.mongodb.com from a unit test, reading the real key, or appending to
    the real ledger or cache. (1) `retrieval.no_network()` is installed once (shared/retrieval.py:241-247): an audit
    hook that refuses every socket connect and name lookup, with `network refused`; it stays on for the rest of this
    process. A refused attempt the code swallows still fails the test here at teardown. (2) `V.KEY_PATH`, `V.LEDGER`,
    `V.CACHE` and `R1.CACHE` point under tmp_path; the key file holds HAND_KEY only."""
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
