"""Quota ledger: one row per call, running total, 240 s cap."""
import json

from ledger import Ledger


def test_rows_carry_running_total_and_survive_reload(tmp_path):
    """Catches: a total that restarts, double counts, or is lost when the process restarts (quota is per 24 h, not per process)."""
    path = tmp_path / "ledger.jsonl"
    led = Ledger(str(path))
    led.add("q1", "gte", 3.5)
    led.add("q2", "gte", 4.25)
    led.add("q3", "jina", 2.0)
    assert led.total == 9.75
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert [(r["call"], r["model"], r["s"], r["cum"]) for r in rows] == [
        ("q1", "gte", 3.5, 3.5), ("q2", "gte", 4.25, 7.75), ("q3", "jina", 2.0, 9.75)]
    assert Ledger(str(path)).total == 9.75


def test_call_that_would_land_exactly_on_cap_is_refused(tmp_path):
    """Catches: `<=` instead of `<` at the cap, which lets the 240.0 s call through and leaves no margin."""
    led = Ledger(str(tmp_path / "l.jsonl"), cap=240.0)
    led.add("q1", "gte", 230.0)
    assert led.allows(10.0) is False   # 230 + 10 == 240 exactly
    assert led.allows(9.99) is True    # 239.99 < 240
    assert led.allows(10.01) is False  # 240.01
