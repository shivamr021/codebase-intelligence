"""Lane RT-Q slice 2: red tests for question repair (P1) at seam S-Q, the `questions.py` CLI (`--dry-run`, `--freeze`)
run by path. Rows 3-8, 14, 47, 54, 59. The temp-folder fixture (`World`, pinned old files, repairs, blind reads, labels,
corpus in temp git repos) is slice 1's, loaded by path from `test_questions.py` (read only). No mocks. Every expected
value is a literal worked out by hand from that fixture (`test_questions.py:22-118`).

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_freeze_r9.py"""
import copy
import importlib.util
import json
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rtq_fixture", os.path.join(HERE, "test_questions.py"))
T = importlib.util.module_from_spec(_spec)
sys.modules["rtq_fixture"] = T
_spec.loader.exec_module(T)
EX, V4, REPAIRS, READS, World, refused = T.EX, T.V4, T.REPAIRS, T.READS, T.World, T.refused


def removed_ids(w):
    return {r["id"]: r.get("reason") for r in json.loads((w.out / "questions-removed-r9.json").read_text())["removed"]}


def all_ids(w):
    return [r["id"] for n in T.R9[:3] for r in json.loads((w.out / n).read_text())["queries"]]


@pytest.mark.parametrize("old,want", [  # 9000-9010 opens renderStaticScene; models.py 300 sits ~4350 tokens into `whole`
    ("R4-tsx-01", dict(id="R4-tsx-01-r9", language="tsx", repo="excalidraw", file=EX + "App.tsx", start_line=9000,
                       end_line=9010, unit="renderStaticScene", unit_start=9000, unit_end=9100, unit_tokens=900,
                       position="inside", question="New?")),
    ("R5-python-10", dict(id="R5-python-10-r9", language="python", repo="requests", file="src/requests/models.py",
                          start_line=300, end_line=310, unit="whole", unit_start=4, unit_end=1400, unit_tokens=99,
                          position="past", question="New?"))])
def test_questions_replace_adds_r9_id_and_lists_old_id_removed(tmp_path, old, want):
    """Break: REPLACE overwrites the old id in place, keeps the old record too, or never lists the old id as removed."""
    w = World(tmp_path)
    recs = w.frozen()
    assert {k: recs.get(want["id"], {}).get(k) for k in want} == want
    dev = [r["id"] for r in json.loads((w.out / "queries-r9-dev.json").read_text())["queries"]]
    assert want["id"] in dev and old not in all_ids(w) and old in removed_ids(w)


def patch_old(monkeypatch, qid, **fields):
    """Edit one old record before `World` writes and pins the old files."""
    oldq = copy.deepcopy(T.OLDQ)
    for r in (r for rs in oldq.values() for r in rs if r["id"] == qid):
        r.update(fields)
    monkeypatch.setattr(T, "OLDQ", oldq)
    monkeypatch.setattr(T, "BY_ID", {r["id"]: r for rs in oldq.values() for r in rs})


MD = EX + "Stats/MultiDimension.tsx"


@pytest.mark.parametrize("alts,want", [  # real shape (PF-A-build:12); then test alternate first, other test file, other span
    (None, [[MD, 503, 504]]),
    ([["packages/excalidraw/tests/dragCreate.test.tsx", 100, 104], [MD, 600, 610]], [[MD, 600, 610]])])
def test_questions_r6_tsx_09_drops_only_the_test_alternate(tmp_path, monkeypatch, alts, want):
    """Break: every alternate is dropped, none is, or the filter drops by position instead of by the test rule."""
    if alts:
        patch_old(monkeypatch, "R6-tsx-09", alternates=alts)
    assert World(tmp_path).frozen()["R6-tsx-09"].get("alternates") == want


def passes_dry_run(w):
    before = w.tree()
    rc, out = w.run("--dry-run")
    assert rc == 0 and re.search(r"\bOK\b", out) and w.tree() == before, out[-600:]


def refused_where_clean_passes(tmp_path, token, **bad):
    """The full draft passes `--dry-run`, the bad one is refused in both modes: accept-all and refuse-all both fail."""
    passes_dry_run(World(tmp_path / "clean"))
    refused(World(tmp_path / "bad", **bad), token)


def test_questions_r5_python_10_caught_only_by_folder_rule(tmp_path):  # gold tests/testserver/server.py
    """Break: the test rule is the app's basename-only `is_test_file` (walker.py:107-113 passes `server.py`), so
    `R5-python-10` needs no repair; with its REPLACE record the same draft passes."""
    gone = ("R5-python-10", "R5-python-10-r9")
    refused_where_clean_passes(tmp_path, "R5-python-10", repairs={k: v for k, v in REPAIRS.items() if k not in gone},
                               reads={k: v for k, v in READS.items() if k not in gone})


@pytest.mark.parametrize("record", [None, {"verdict": "KEEP"}])  # no repair row (implicit KEEP), then an explicit KEEP
def test_questions_flask_testing_py_stays_keep(tmp_path, record):
    """Break: the substring `test` (or `testing`) marks `src/flask/testing.py` a test file, so R5-python-03 is refused."""
    w = World(tmp_path, repairs={**REPAIRS, **({"R5-python-03": record} if record else {})})
    passes_dry_run(w)
    recs = w.frozen()
    assert len({json.dumps({k: v for k, v in r.items() if k not in T.FIVE}) for r in (recs["R5-python-03"], T.BY_ID["R5-python-03"])}) == 1
    assert "R5-python-10" not in recs  # the same freeze did run the rule: the `tests/` gold was replaced


SAP, LAYER, ACT = EX + "shapeActionPredicates.ts", EX + "LayerUI.tsx:502-502", EX + "Actions.tsx:172-176"


@pytest.mark.parametrize("inner", ["64-77", "66-75"])  # real rival 64-77 (queries-r7-github.json:748), then an interior one
def test_questions_r7_tsx_04_new_gold_leaves_its_own_rivals(tmp_path, monkeypatch, inner):
    """Break: rivals are re-derived by exact span match only, so a rival inside the new gold 64-79 stays in `rivals`."""
    patch_old(monkeypatch, "R7-tsx-04", rivals=[f"{SAP}:{inner}", LAYER])
    reads = {**READS, "R7-tsx-04": ({f"{SAP}:{inner}": True, LAYER: True, ACT: False}, "one")}
    assert World(tmp_path, reads=reads, first=reads).frozen()["R7-tsx-04"].get("rivals") == [LAYER]


WOFF = "scripts/woff2/woff2-vite-plugins.js"


SHRINK = (WOFF, 80, 90)


@pytest.mark.parametrize("qid,gold,widened", [
    ("R4-javascript-04", (WOFF, 77, 106), True),  # 77-92 -> 77-106: grows at the end
    ("R4-tsx-14", ("packages/docs/components/blog-toc.tsx", 73, 78), True),  # 76-78 -> 73-78: grows at the start only
    ("R4-javascript-04", SHRINK, False),  # same file, shrinks inside the old span
    ("R5-tsx-07", (T.STICKY, 406, 423), False),  # other file: not a widening
    ("R7-typescript-02", ("packages/zod/src/v3/types.ts", 1354, 1361), False)])
def test_questions_widened_repoints_are_flagged(tmp_path, qid, gold, widened):
    """Break: widening is never flagged, flagged for every re-point, or flagged for any same-file re-point."""
    rec = World(tmp_path, repairs={**REPAIRS, qid: T.rp(*SHRINK)} if gold == SHRINK else REPAIRS).frozen()[qid]
    assert (rec.get("file"), rec.get("start_line"), rec.get("end_line"), bool(rec.get("widened"))) == (*gold, widened)


@pytest.mark.parametrize("still", [V4 + ":327-334", V4 + ":340-345"])  # gold 327-334 and alternate 340-345 both leave
def test_questions_repoint_old_gold_joins_rivals_only_if_it_still_answers(tmp_path, still):
    """Break: every old gold joins `rivals`, none does, or only the first one is weighed and the alternate is ignored."""
    reads = {**READS, "R7-typescript-02": ({s: s == still for s in (V4 + ":327-334", V4 + ":340-345")}, "one")}
    assert World(tmp_path, reads=reads, first=reads).frozen()["R7-typescript-02"].get("rivals") == [still]


HIT_LEAKS = [  # each edits only R6-tsx-09's read record; candidates and answers stay well formed
    pytest.param(lambda r: r["packet"].update(results=[{"span": MD + ":503-504", "hit": True, "rank": 2}]), id="packet-results"),
    pytest.param(lambda r: r["packet"].update(measured={"6d": "miss", "M1": "hit"}), id="packet-measured"),
    pytest.param(lambda r: r.update(hit=True), id="record-hit")]


@pytest.mark.parametrize("leak", HIT_LEAKS)
def test_questions_reader_record_showing_hit_results_fails_blind_check(tmp_path, leak):
    """Break: the blind check is missing, or looks for one key only, so a read made with hit results in view counts."""
    refused_where_clean_passes(tmp_path, "R6-tsx-09", leak=("R6-tsx-09", leak))


VERDICT_LEAKS = [  # DEC q5: the packet is stem, repo, pin and unlabelled candidates only
    pytest.param(lambda r: r["packet"].update(first_verdict="REPOINT"), id="packet-first-verdict"),
    pytest.param(lambda r: r["packet"].update(proposed=MD + ":503-504"), id="packet-labels-proposed-gold")]


@pytest.mark.parametrize("leak", VERDICT_LEAKS)
def test_questions_reader_packet_carrying_first_verdict_fails_blind_check(tmp_path, leak):
    """Break: the blind check scans for hit results only, so a packet that shows the first verdict or its gold counts."""
    refused_where_clean_passes(tmp_path, "R6-tsx-09", leak=("R6-tsx-09", leak))


def test_questions_freeze_writes_five_files_with_matching_manifest(tmp_path):
    """Break: `--dry-run` writes, `--freeze` skips a file, the manifest hashes go stale, a removal has no reason, or the
    old files are rewritten in place."""
    w = World(tmp_path)
    pins = json.loads(w.pins.read_text())
    passes_dry_run(w)
    w.frozen()
    assert sorted(os.listdir(w.out)) == sorted(T.R9)
    assert json.loads((w.out / "MANIFEST-r9.json").read_text())["files"] == {n: T.sha(w.out / n) for n in T.R9[:4]}
    gone = removed_ids(w)
    assert set(gone) == {"R4-tsx-01", "R5-python-10", "R4-python-01"} and all(isinstance(v, str) and v for v in gone.values())
    assert {n: T.sha(w.old / n) for n in T.OLD.values()} == pins
