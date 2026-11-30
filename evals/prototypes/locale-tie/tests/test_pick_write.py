"""Variant pick (dev only) and the no-overwrite run-file write."""
import os

import pytest
from lt_core import pick
from lt_cache import write_once


def test_new_middle_pick_takes_most_fixes_among_zero_loss_variants_then_fewer_changed_questions():
    rows = [("a", 4, 0, 30), ("b", 5, 1, 2), ("c", 4, 0, 10), ("d", 3, 0, 1)]   # (name, fixes, losses, changed)
    assert pick(rows) == "c"          # b has the most fixes but a loss; a/c tie on 4 fixes, c changed fewer
    assert pick([("x", 2, 1, 5), ("y", 3, 2, 9), ("z", 2, 1, 4)]) == "z"   # no zero-loss: best fixes-losses (1,1,1), fewer changed
    assert pick([("p", 0, 0, 0), ("q", 0, 0, 0)]) == "p"                   # full tie: earlier-listed


def test_new_bad_write_once_never_overwrites_an_existing_run_json_and_leaves_no_temp_file(tmp_path):
    p = tmp_path / "run-1" / "arm.json"
    write_once(str(p), {"v": 1})
    with pytest.raises(FileExistsError):
        write_once(str(p), {"v": 2})
    assert p.read_text() == '{"v": 1}'
    assert os.listdir(p.parent) == ["arm.json"]
