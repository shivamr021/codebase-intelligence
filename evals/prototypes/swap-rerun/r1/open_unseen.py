"""Owner-open wrapper for rerank_r1.py (LANE-R1-UNSEEN.md): opens the unseen sets (heldout, github, r10) for r1a and
r1b before r1c's dev verdict exists, by owner override ("ok, go", 2026-11-26).

  open_unseen.py --owner-open "<ruling text>" <rerank_r1 step and flags>

It overrides ONLY the "all 3 dev verdicts" part of `rerank_r1.unseen_gate`, ONLY for r1a and r1b. The asked arm's own
dev verdict must still pass the unchanged `rerank_r1._verdict_ok`, its dev part 4 must hold, and for r1b its dev
run-2/dev/repeat-pass.json must still match its result files (`voyage_v1._pass_doc`, read only). rerank_r1.py,
test_rerank_r1.py and LANE-R1.md are not edited (editing either hashed file would void both dev verdicts), so the
gate is swapped in-process around one `rerank_r1.main` call and restored in `finally`. Before a step runs, the gate
writes <run>/<arm>/owner-open.json once (write-once; the same ruling keeps it) and appends one {step, time} row to
<run>/<arm>/owner-open-log.jsonl. Plain rerank_r1.py keeps the original gate."""
import datetime
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)  # as rerank_r1.py:37-38; run.sh runs `python -I`, so r1/ is not on the path otherwise
import rerank_r1  # noqa: E402

Blocked = rerank_r1.Blocked
RULING = 'owner 2026-11-26 "ok, go": open unseen sets for R1a and R1b before R1c\'s dev verdict'
COVERS = ("r1a", "r1b")
_CALL = {"ruling": None, "step": None}  # set by main for the one rerank_r1.main call it wraps


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _me():
    return rerank_r1._sha_file(os.path.abspath(__file__))


def owner_gate(run, arm):
    """The unseen gate while the wrapper runs: (a) arm r1a or r1b only; (b) a non-blank ruling; (c) the asked arm's
    own dev verdict passes rerank_r1._verdict_ok; (d) its dev part 4 holds; (e) r1b: its dev repeat-pass.json still
    matches (read only). The other arms' verdicts are not required. Then owner-open.json (once) and a log row."""
    ruling = _CALL["ruling"]
    if arm not in COVERS:
        raise Blocked("owner-open covers r1a and r1b only")
    if not isinstance(ruling, str) or not ruling.strip():
        raise Blocked("owner-open needs ruling text")
    doc, err = rerank_r1._verdict_ok(run, arm)
    if err:
        raise Blocked(err)
    if not isinstance(doc.get("part4"), dict) or doc["part4"].get("holds") is not True:
        raise Blocked(f"read-once {arm}: dev part 4 (flips) does not hold")
    arm_dir = os.path.join(run, arm)
    if arm == "r1b":
        rerank_r1.V._pass_doc(arm_dir, "repeat", "dev")
    path = os.path.join(arm_dir, "owner-open.json")
    if os.path.lexists(path):
        try:
            have = rerank_r1._json(path)
        except (OSError, ValueError) as err:
            raise Blocked(f"owner-open.json exists and is unreadable ({type(err).__name__})")
        if not isinstance(have, dict) or have.get("ruling") != ruling:
            raise Blocked("owner-open.json exists with another ruling")
        word = "kept"
    else:
        rec = {"ruling": ruling, "time": _now(), "rerank_r1_sha256": rerank_r1._me(), "open_unseen_sha256": _me(),
               "brief_sha256": rerank_r1._sha_file(rerank_r1.BRIEF), "covers": [arm]}
        sha = rerank_r1._publish(path, rec)
        word = f"written sha256 {sha}"
    row = json.dumps({"step": _CALL["step"], "time": _now()}) + "\n"
    with open(os.path.join(arm_dir, "owner-open-log.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(row)
        fh.flush()
        os.fsync(fh.fileno())
    print(f"OWNER-OPEN {arm} {ruling}", flush=True)
    print(f"OWNER-FILE {arm}/owner-open.json {word}; owner-open-log.jsonl +1 row step {_CALL['step']}", flush=True)
    return {arm: doc}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if len(argv) < 2 or argv[0] != "--owner-open":
            raise Blocked("open_unseen.py needs --owner-open")
        ruling, rest = argv[1], argv[2:]
        if ruling != RULING:
            raise Blocked("owner-open ruling differs from RULING")
    except Blocked as err:
        print(f"BLOCKED {err}", flush=True)
        return 1
    original = rerank_r1.unseen_gate
    _CALL.update(ruling=ruling, step=rest[0] if rest else None)
    rerank_r1.unseen_gate = owner_gate
    try:
        return rerank_r1.main(rest)
    finally:
        rerank_r1.unseen_gate = original
        _CALL.update(ruling=None, step=None)


if __name__ == "__main__":
    sys.exit(main())
