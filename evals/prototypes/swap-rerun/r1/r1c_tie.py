"""R1c tie-rule wrapper for rerank_r1.py (LANE-R1C-TIE.md, pre-registered merge-aware near-tie rule).

  r1c_tie.py <rerank_r1 step and flags>      e.g. r1c_tie.py rerank --run R --arm r1c --n 1 --sets dev
  r1c_tie.py copy-r1b --run R                step 6: byte-copy old 20261126-200756-p4-r1/r1b/ into R/r1b/ (0 tokens)

Inside one call it swaps `rerank_r1.repeat_check` for `merge_aware_repeat` and `rerank_r1.unseen_gate` for
`r1c_gate`, runs `rerank_r1.main`, and restores both in `finally`. rerank_r1.py, test_rerank_r1.py and LANE-R1.md are
never edited (their sha256 bind every verdict); every call checks them, and open_unseen.py / test_open_unseen.py,
against the sha256 first seen by this lane.

The rule (c1-m): voyage_v1.top5_check runs first and unchanged. On a pass its result is returned with no
merge-cascade. Only on its set-level `api-noise <set> <k> questions` stop does c1-m run, and only for a question that
fails (c1) on order and passes (c2): walk depth d = 1 + the larger 0-based `ranked` position of run 1's and run 2's
5th kept piece (50 if either keeps fewer than 5); every pair whose order differs between the two `ranked[:d]` lists
(an id on one side only sits below every id of the other) must have a run-1 gap, read by piece id from
`fused`-aligned scores, strictly under drift. Any other Blocked is re-raised unchanged; drift is recomputed from the
data, never parsed from a message. Passes are written to run-2/<set>/repeat-pass.json with `rule` and
`merge_cascades` by this file alone, never through voyage_v1.repeat_pass."""
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)  # as rerank_r1.py:37-38; run.sh runs `python -I`, so r1/ is not on the path otherwise
import rerank_r1  # noqa: E402

V = rerank_r1.V
Blocked = rerank_r1.Blocked
RULE = "c1-m LANE-R1C-TIE.md"
SUFFIX = "-p4-r1c-tie"
OLD_NAME = "20261126-200756-p4-r1"
OLD_RUN = os.path.join(rerank_r1.RUNS, OLD_NAME)
SKIP = ("run-2/heldout/repeat-pass.json", "run-2/github/repeat-pass.json")
R1B_STEPS = ("repeat-check", "replay", "judge")
NO_ARM_STEPS = ("parity", "precheck", "smoke", "copy-r1b")
WALK = 50
KEYS = ("level", "drift", "near_tie_swaps", "near_tie_flips")
OWNER_R1B = "check if the rule needs updates? Then apply and run"
PAYS = "r1c_tie.py pays for r1c only"
FOLDER = "r1c_tie.py needs its own new folder"
COPY = f"r1b copy differs from {OLD_NAME}"
# First-seen sha256 of the byte-equal files (LANE-R1C-TIE.md; REPORT-R1-UNSEEN.md:56 and PROOF-R1-UNSEEN.md).
BYTE_EQUAL = {
    os.path.join(HERE, "rerank_r1.py"): "7d52f414ecc24c53f080f34916e366fbfe86d9d966b0843cad905187353bea22",
    os.path.join(HERE, "test_rerank_r1.py"): "b032bc204c9ba8b27b571bb68674e24c82ba5e4d1e45aa7c6d9aef5448144e18",
    rerank_r1.BRIEF: "b3ec648f9b2ea08019828594869b992b52bf7d60dd5e7d10bf3f8688bcb3fa8c",
    os.path.join(HERE, "open_unseen.py"): "ad1eae5fd00b260b8b487a1d121b78861cb17c61913718445401b62c2a1113d8",
    os.path.join(HERE, "test_open_unseen.py"): "be6913528da52c74ddb4782ae89a415e43b7e76dab92dd020b9f77ada42d84f8",
}
CAVEATS = (
    "The merge-aware rule was written after R1c's first run stopped on R4-tsx-14, before any score in this folder.",
    "R1a's and R1b's unseen results may already have been read.",
    "R1b's re-judge was added after R1b's r10 run 2 stopped on R10-python-13; the orchestrator checked that question "
    "under this rule first (by-id gap 0.000815 < drift 0.00133; a by-position lookup would block it at 0.1202). "
    "R1b's unseen result is post-hoc and info-only.",
)
INHERITED = ("the verdict's run2_rule (LANE-V1-FAST.md change 3(c)) and CAVEAT are inherited from rerank_r1.py and "
             "superseded by this file")


def _say(line):
    print(line, flush=True)


def _sha(path):
    return V._sha_file(path)


def _me():
    return _sha(os.path.abspath(__file__))


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


# --- the rule ----------------------------------------------------------------------------------------------------------

def collapsed_check(name, one, two, by_id):
    """top5_check's (c1)/(c2) computed again without stopping (voyage_v1.py:687-739, same drift, same pairs, same
    level), plus the failing entries, the (question, id) that set drift and each question's kept lists. The pass path
    checks this against top5_check's own return."""
    collapse = V._collapse()
    if sorted(one) != sorted(two):
        raise Blocked(f"api-noise {name} question ids differ between run 1 and run 2")

    def kept(row):
        return [p["id"] for p in collapse([by_id[i] for i in row["ranked"]], len(row["ranked"]))]
    seen, drift, src = {}, 0.0, None
    for q in sorted(one):
        s1, s2, c1, c2 = V._id_scores(name, q, one[q]), V._id_scores(name, q, two[q]), kept(one[q]), kept(two[q])
        seen[q] = (s1, c1, c2)
        for i in sorted(set(c1[:10]) & set(c2[:10])):
            if i not in s1 or i not in s2:
                raise Blocked(f"api-noise {name} {q}: ranked id {i} has no score")
            d = abs(s2[i] - s1[i])
            if d > drift:
                drift, src = d, (q, i)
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
    tops = {q: (seen[q][1][:5], seen[q][2][:5]) for q in one}
    held = [all(a == b for a, b in tops.values()), all(set(a) == set(b) for a, b in tops.values()),
            all(one[q]["hit5"] == two[q]["hit5"] for q in one),
            sum(bool(one[q]["hit5"]) for q in one) == sum(bool(two[q]["hit5"]) for q in one)]
    level = V.LEVELS[held.index(True)] if True in held else V.LEVELS[-1]
    return {"questions": len(one), "level": level, "drift": drift, "near_tie_swaps": swaps, "near_tie_flips": flips,
            "bad": bad, "drift_from": src, "kept": {q: (seen[q][1], seen[q][2]) for q in one},
            "scores": {q: seen[q][0] for q in one}}


def walk_depth(row1, kept1, row2, kept2):
    """1 + the larger 0-based `ranked` position of each run's 5th kept piece; 50 if either keeps fewer than 5."""
    if len(kept1) < 5 or len(kept2) < 5:
        return WALK
    return 1 + max(row1["ranked"].index(kept1[4]), row2["ranked"].index(kept2[4]))


def c1m_question(q, row1, row2, kept1, kept2, s1, drift):
    """(c1-m) for one question: every inversion between run 1's and run 2's ranked[:d], gap by piece id from run 1's
    fused-aligned scores (`s1` = voyage_v1._id_scores), strictly under drift."""
    d = walk_depth(row1, kept1, row2, kept2)
    r1, r2 = row1["ranked"][:d], row2["ranked"][:d]
    p1, p2 = {i: k for k, i in enumerate(r1)}, {i: k for k, i in enumerate(r2)}
    inf = float("inf")
    union = list(dict.fromkeys(r1 + r2))
    inv = []
    for x in range(len(union)):
        for y in range(x + 1, len(union)):
            a, b = union[x], union[y]
            a1, b1, a2, b2 = p1.get(a, inf), p1.get(b, inf), p2.get(a, inf), p2.get(b, inf)
            if not ((a1 < b1 and a2 > b2) or (a1 > b1 and a2 < b2)):
                continue
            hi, lo = (a, b) if a1 < b1 else (b, a)
            gap = abs(s1[a] - s1[b]) if a in s1 and b in s1 else inf
            inv.append({"ids": [hi, lo], "gap": gap})
    return {"question": q, "depth": d, "inversions": inv, "holds": all(e["gap"] < drift for e in inv)}


def _set_level_stop(name, err):
    return re.match(rf"api-noise {re.escape(name)} \d+ questions ", str(err)) is not None


def merge_aware_repeat(arm_dir, name, by_id):
    """3(c) with (c1-m) for one arm and set: run-1 vs run-2 result.json. Prints merge-cascade, DRIFT-FROM and the
    `REPEAT <arm> <set> rule c1-m ... merge-cascades <j>` line; writes run-2/<set>/repeat-pass.json only on a pass."""
    rels = {n: f"run-{n}/{name}/result.json" for n in (1, 2)}
    shas = {rel: _sha(os.path.join(arm_dir, rel)) for rel in rels.values()}
    one, two = (V._json(os.path.join(arm_dir, rels[n]))["questions"] for n in (1, 2))
    arm = os.path.basename(os.path.normpath(arm_dir))
    try:
        got = V.top5_check(name, one, two, by_id)
    except Blocked as err:
        if not _set_level_stop(name, err):
            raise
        mine, got = collapsed_check(name, one, two, by_id), None
    else:
        mine = collapsed_check(name, one, two, by_id)
        if any(mine[k] != got[k] for k in KEYS):
            raise Blocked(f"c1-m self-check {name}: collapsed_check differs from top5_check")
    drift, cascades, fails, failing = mine["drift"], [], [], set()
    if got is None:
        byq = {}
        for e in mine["bad"]:
            byq.setdefault(e["question"], []).append(e)
        if not byq:
            raise Blocked(f"c1-m self-check {name}: top5_check stopped but collapsed_check finds no failing question")
        for q in sorted(byq):
            hit = [e for e in byq[q] if e["check"] == "hit5"]
            if hit:
                failing.add(q)
                fails += [f"{q} hit5 {'/'.join(e['ids'])} gap {e['gap']:.6g} drift {drift:.6g}" for e in hit]
                continue
            k1, k2 = mine["kept"][q]
            res = c1m_question(q, one[q], two[q], k1, k2, mine["scores"][q], drift)
            if res["holds"]:
                cascades.append({k: res[k] for k in ("question", "depth", "inversions")})
            else:
                failing.add(q)
                fails += [f"{q} c1-m {'/'.join(e['ids'])} gap {e['gap']:.6g} drift {drift:.6g}"
                          for e in res["inversions"] if not e["gap"] < drift]
        got = {k: mine[k] for k in ("questions",) + KEYS}
    src = mine["drift_from"]
    casc_q = {c["question"] for c in cascades}
    for c in cascades:
        _say(f"merge-cascade {name} {c['question']} depth {c['depth']} inversions "
             + ", ".join(f"{'/'.join(e['ids'])} gap {e['gap']:.6g}" for e in c["inversions"]) + f" drift {drift:.6g}")
    _say("DRIFT-FROM none" if src is None else f"DRIFT-FROM {src[0]} {src[1]}" + (" merge-cascade" if src[0] in casc_q
                                                                                   else ""))
    if fails:
        raise Blocked(f"api-noise {name} {len(failing)} questions " + "; ".join(fails))
    _say(f"REPEAT {arm} {name} rule c1-m level {got['level']} drift {got['drift']:.6g} near-tie-swaps "
         f"{len(got['near_tie_swaps'])} near-tie-flips {len(got['near_tie_flips'])} merge-cascades {len(cascades)}")
    doc = dict(got, set=name, repeat_pass=True, result_sha256=shas, rule=RULE, merge_cascades=cascades,
               drift_from=list(src) if src else None, r1c_tie_sha256=_me())
    path = os.path.join(arm_dir, "run-2", name, "repeat-pass.json")
    _say(f"WROTE {arm}/run-2/{name}/repeat-pass.json sha256 {rerank_r1._publish(path, doc)}")
    return dict(got, merge_cascades=cascades)


# --- gate, r1b copy --------------------------------------------------------------------------------------------------

def _files(root):
    out = []
    for base, _dirs, names in os.walk(root):
        out += [os.path.relpath(os.path.join(base, n), root) for n in names]
    return sorted(out)


def _r1b_copy_problem(run):
    """None if <run>/r1b is a byte copy of the old r1b/ (copy-manifest.json) with a valid old dev verdict and pass;
    else the reason."""
    arm_dir, old_dir = os.path.join(run, "r1b"), os.path.join(OLD_RUN, "r1b")
    try:
        man = V._json(os.path.join(arm_dir, "copy-manifest.json"))
        entries = {e["path"]: e for e in man["files"]}
    except (OSError, ValueError, KeyError, TypeError) as err:
        return f"copy-manifest.json missing or unreadable ({type(err).__name__})"
    if list(man.get("skipped", [])) != list(SKIP):
        return "copy-manifest.json skipped list differs"
    if not os.path.isdir(old_dir) or set(entries) | set(SKIP) != set(_files(old_dir)):
        return "old r1b/ file list differs from copy-manifest.json"
    for rel, e in sorted(entries.items()):
        copy, old = os.path.join(arm_dir, rel), os.path.join(old_dir, rel)
        if not os.path.isfile(copy) or not e["old_sha256"] == e["copy_sha256"] == _sha(copy) == _sha(old):
            return f"{rel} sha256 differs from copy-manifest.json or the old folder"
    for rel in SKIP:
        path = os.path.join(arm_dir, rel)
        if os.path.lexists(path):
            try:
                if V._json(path).get("rule") != RULE:
                    return f"{rel} is present and not a {RULE} pass"
            except (OSError, ValueError, AttributeError) as err:
                return f"{rel} unreadable ({type(err).__name__})"
    if "owner-open.json" not in entries:
        return "owner-open.json is not in the copy"
    doc, err = rerank_r1._verdict_ok(run, "r1b")
    if err:
        return err
    if not isinstance(doc.get("part4"), dict) or doc["part4"].get("holds") is not True:
        return "r1b dev part 4 (flips) does not hold"
    try:
        V._pass_doc(arm_dir, "repeat", "dev")
    except Blocked as err:
        return str(err)
    return None


def r1b_copy_check(run):
    why = _r1b_copy_problem(run)
    if why:
        _say(f"R1B-COPY {why}")
        raise Blocked(COPY)
    _say(f"R1B-COPY ok: r1b/ matches {OLD_NAME} by copy-manifest.json; old dev verdict and old 3(c) dev pass accepted")


def r1c_gate(run, arm):
    """The unseen gate while the wrapper runs. r1c: its own dev verdict (unchanged rerank_r1._verdict_ok), part 4
    holding, and run-2/dev/repeat-pass.json saying rule c1-m; r1a's verdict is not required. r1b: the byte copy."""
    if arm == "r1b":
        r1b_copy_check(run)
        return {}
    if arm != "r1c":
        raise Blocked(PAYS)
    doc, err = rerank_r1._verdict_ok(run, "r1c")
    if err:
        raise Blocked(f"read-once r1c: {err}")
    if not isinstance(doc.get("part4"), dict) or doc["part4"].get("holds") is not True:
        raise Blocked("read-once r1c: dev part 4 (flips) does not hold")
    rel = "run-2/dev/repeat-pass.json"
    try:
        rp = V._json(os.path.join(run, "r1c", rel))
    except (OSError, ValueError) as err:
        raise Blocked(f"read-once r1c: {rel} missing or unreadable ({type(err).__name__})") from None
    if not isinstance(rp, dict) or rp.get("rule") != RULE:
        raise Blocked(f"read-once r1c: {rel} does not say rule: {RULE}")
    V._pass_doc(os.path.join(run, "r1c"), "repeat", "dev")
    _say(f"GATE r1c open: own dev verdict, part 4 holds, {rel} rule {RULE}")
    return {"r1c": doc}


def copy_r1b(run):
    """Step 6: old r1b/ -> <run>/r1b/ byte for byte except SKIP; copy-manifest.json and owner-open-reuse.json."""
    src, dst = os.path.join(OLD_RUN, "r1b"), os.path.join(run, "r1b")
    if os.path.lexists(dst):
        raise Blocked(f"out-exists {dst}: re-copy only into a fresh r1b/")
    entries = []
    for rel in _files(src):
        if rel in SKIP:
            continue
        os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
        shutil.copyfile(os.path.join(src, rel), os.path.join(dst, rel))
        e = {"path": rel, "old_sha256": _sha(os.path.join(src, rel)), "copy_sha256": _sha(os.path.join(dst, rel))}
        if e["old_sha256"] != e["copy_sha256"]:
            raise Blocked(f"{COPY}: {rel} copied with another sha256")
        entries.append(e)
    when = _now()
    man = {"old_run": OLD_RUN, "files": entries, "skipped": list(SKIP), "time": when, "r1c_tie_sha256": _me()}
    _say(f"WROTE r1b/copy-manifest.json sha256 {rerank_r1._publish(os.path.join(dst, 'copy-manifest.json'), man)} "
         f"files {len(entries)} skipped {len(SKIP)}")
    oo = os.path.join(dst, "owner-open.json")
    reuse = {"ruling": OWNER_R1B, "owner_open_sha256": _sha(oo) if os.path.isfile(oo) else None, "time": when,
             "r1c_tie_sha256": _me()}
    _say(f"WROTE r1b/owner-open-reuse.json sha256 "
         f"{rerank_r1._publish(os.path.join(dst, 'owner-open-reuse.json'), reuse)}")
    return man


def write_tie_rule(run, arm):
    """<arm>/tie-rule.json: the rule, the caveats and the sha256 of each verdict file present (replaced atomically
    after each judge, so it always names every verdict file)."""
    arm_dir = os.path.join(run, arm)
    verdicts = {f: _sha(os.path.join(arm_dir, f)) for f in ("dev-verdict.json", "confirm.json")
                if os.path.isfile(os.path.join(arm_dir, f))}
    if not verdicts:
        return None
    doc = {"rule": RULE, "arm": arm, "caveats": list(CAVEATS), "verdict_sha256": verdicts, "inherited": INHERITED,
           "r1c_tie_sha256": _me(), "time": _now()}
    path = os.path.join(arm_dir, "tie-rule.json")
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    _say(f"WROTE {arm}/tie-rule.json sha256 {_sha(path)} verdicts {sorted(verdicts)}")
    return doc


# --- CLI guards --------------------------------------------------------------------------------------------------------

def _flags(argv):
    out, k = {}, 1
    while k < len(argv):
        tok = argv[k]
        if tok.startswith("--") and k + 1 < len(argv) and not argv[k + 1].startswith("--"):
            out[tok], k = argv[k + 1], k + 2
        else:
            out[tok], k = True, k + 1
    return out


def _byte_equal():
    for path, want in BYTE_EQUAL.items():
        if not os.path.isfile(path) or _sha(path) != want:
            raise Blocked(f"byte-equal {os.path.basename(path)}")


def _stamped(path):
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError, UnicodeDecodeError):
        return False
    return isinstance(doc, dict) and "r1c_tie_sha256" in doc


def _folder_ok(step, run):
    if not isinstance(run, str) or not run:
        raise Blocked(FOLDER)
    real = os.path.realpath(run)
    if not os.path.basename(real).endswith(SUFFIX) or V._inside(real, OLD_RUN):
        raise Blocked(FOLDER)
    if step == "parity" and os.path.lexists(real):
        log = os.environ.get("LANE_LOG")
        own = {os.path.realpath(log), os.path.realpath(log) + ".pid"} if log else set()
        for rel in _files(real):
            path = os.path.join(real, rel)
            if os.path.realpath(path) not in own and not _stamped(path):
                raise Blocked(FOLDER)


def _guard(step, flags):
    _folder_ok(step, flags.get("--run"))
    arm = flags.get("--arm")
    if arm is None:
        if step not in NO_ARM_STEPS:
            raise Blocked(PAYS)
    elif arm == "r1b":
        if step not in R1B_STEPS:
            raise Blocked(PAYS)
        if flags.get("--sets") is True or "dev" in str(flags.get("--sets", "")).split(","):
            raise Blocked("r1b dev keeps its old 3(c) pass: r1c_tie.py re-checks r1b on heldout,github,r10 only")
    elif arm != "r1c" or step == "copy-r1b":
        raise Blocked(PAYS)


def run(argv):
    argv = list(argv)
    step = argv[0] if argv else None
    try:
        _byte_equal()
        flags = _flags(argv)
        _guard(step, flags)
        _say(f"R1C_TIE sha256 {_me()} rule {RULE} byte-equal ok ({len(BYTE_EQUAL)} files)")
        if step == "copy-r1b":
            copy_r1b(flags["--run"])
            return 0
        if flags.get("--arm") == "r1b":
            r1b_copy_check(flags["--run"])
        if step == "parity":
            path = os.path.join(flags["--run"], "r1c-tie.json")
            os.makedirs(flags["--run"], exist_ok=True)
            if not os.path.lexists(path):
                stamp = {"r1c_tie_sha256": _me(), "rerank_r1_sha256": rerank_r1._me(), "rule": RULE, "time": _now()}
                _say(f"WROTE r1c-tie.json sha256 {rerank_r1._publish(path, stamp)}")
    except Blocked as err:
        _say(f"BLOCKED {err}")
        return 1
    originals = (rerank_r1.repeat_check, rerank_r1.unseen_gate)
    rerank_r1.repeat_check, rerank_r1.unseen_gate = merge_aware_repeat, r1c_gate
    try:
        rc = rerank_r1.main(argv)
        if step == "judge":
            try:
                write_tie_rule(flags["--run"], flags["--arm"])
            except Blocked as err:
                _say(f"BLOCKED {err}")
                return 1
        return rc
    finally:
        rerank_r1.repeat_check, rerank_r1.unseen_gate = originals


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
