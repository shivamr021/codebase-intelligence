"""Lane T03-NONE: red tests for owner ruling T03 (CKQ-RULINGS.md:9, "removals may record category "none"") at seam S-Q,
the `questions.py --dry-run` CLI run by path on slice 1's temp folder (`World`, loaded by path from `test_questions.py`,
read only). No mocks. The removal is R4-python-01 (REMOVE-VAGUE; candidates views.py:44-45 and :66-76). Expected
counts are literals worked out by hand: every other fixture question settles, so only R4-python-01 can be a tie.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_removal_none.py"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rtq_fixture", os.path.join(HERE, "test_questions.py"))
T = importlib.util.module_from_spec(_spec)
sys.modules["rtq_fixture"] = T
_spec.loader.exec_module(T)
READS, World = T.READS, T.World
A, B = "src/flask/views.py:44-45", "src/flask/views.py:66-76"
NONE = ({A: False, B: False}, "none")  # a read that finds no span answers: both candidates False


def dry(tmp, second=None, first=None):
    """`--dry-run` with R4-python-01's second read and first read swapped in (None keeps the fixture's)."""
    w = World(tmp, reads={**READS, **({"R4-python-01": second} if second else {})},
              first={**READS, **({"R4-python-01": first} if first else {})})
    return w, w.run("--dry-run")


def test_removal_none_blind_read_settles(tmp_path):
    """Break: `settle()` lets a removal settle only on category "several", so a removal whose first and second
    reads both find no answering span ("none", all False) stays a tie forever (real tie T03)."""
    _, (rc, out) = dry(tmp_path, second=NONE, first=NONE)
    assert rc == 0 and "DRY-RUN OK" in out and re.search(r"\bties=0\b", out), out[-600:]


def test_removal_none_owner_record_settles(tmp_path):
    """Break: the owner branch of `settle()` still demands "several" of a removal, so the owner's "none" record for
    T03 is refused. The second read says "one" with other answers, so only the owner record can settle it."""
    w = World(tmp_path, reads={**READS, "R4-python-01": ({A: True, B: False}, "one")}, first={**READS, "R4-python-01": NONE})
    rec = {"id": "R4-python-01", "reader": "owner", "packet": {"stem": "stem", "repo": "flask", "pin": "p0",
           "candidates": [A, B]}, "answers": {A: False, B: False}, "extra": [], "category": "none", "opened": []}
    (w.reads / "R4-python-01.owner.json").write_text(json.dumps(rec))
    rc, out = w.run("--dry-run")
    assert rc == 0 and "DRY-RUN OK" in out and re.search(r"\bties=0\b", out), out[-600:]


def ties_one(out):
    return "DRY-RUN OK" in out and re.search(r"\bties=1\b", out)


def test_removal_one_read_stays_tie(tmp_path):
    """Break: `agrees()` stops checking the category, so a removal's second read saying "one" (same answers as the
    "several" first read) settles it."""
    _, (rc, out) = dry(tmp_path, second=({A: True, B: True}, "one"))
    assert rc == 0 and ties_one(out), out[-600:]


def test_repoint_none_read_stays_tie(tmp_path):
    """Break: the fix loosens every verdict, not REMOVE-VAGUE only, so a re-point's "none" read settles R4-tsx-14
    although its new gold answers True."""
    w = World(tmp_path, reads={**READS, "R4-tsx-14": ({"packages/docs/components/blog-toc.tsx:76-78": True}, "none")})
    rc, out = w.run("--dry-run")
    assert rc == 0 and ties_one(out), out[-600:]


def test_removal_none_read_other_answers_stays_tie(tmp_path):
    """Break: a "none" read skips the answer match (`same`), so a second read that says views.py:44-45 answers,
    against the first read's False, settles the removal."""
    _, (rc, out) = dry(tmp_path, second=({A: True, B: False}, "none"), first=NONE)
    assert rc == 0 and ties_one(out), out[-600:]
