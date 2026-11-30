"""Lane qf-p4-lab-swap tests. Pure code only: no model is ever loaded here.
Run: PYTHONDONTWRITEBYTECODE=1 ../.venv-app/bin/python -m pytest -q -p no:cacheprovider test_lane.py"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SETTINGS = {"model": "Alibaba-NLP/gte-reranker-modernbert-base", "revision": "r1", "batch": 4, "threads": 8}


def _write(path, lines):
    with open(path, "w") as fh:
        fh.write(lines)


# ---------- score cache ----------

class TestScoreCache:
    def test_bad_torn_last_line_is_skipped_not_parsed_and_the_next_append_stays_whole(self, tmp_path, capsys):  # new
        from scorecache import ScoreCache, header_line
        path = str(tmp_path / "scores.jsonl")
        _write(path, header_line(SETTINGS) + '{"q": "Q1", "id": "c1", "h": "aa", "s": 0.5}\n{"q": "Q2", "id": "c2", "h"')
        cache = ScoreCache(path, SETTINGS)
        assert cache.scores == {("Q1", "c1"): 0.5}
        assert "torn last line 3" in capsys.readouterr().err
        cache.add("Q3", "c3", "cc", -1.25)
        again = ScoreCache(path, SETTINGS)
        assert again.scores == {("Q1", "c1"): 0.5, ("Q3", "c3"): -1.25}

    def test_bad_a_cache_written_under_other_settings_is_never_reused(self, tmp_path):  # new
        from scorecache import ScoreCache, SettingsMismatch, header_line
        path = str(tmp_path / "scores.jsonl")
        other = dict(SETTINGS, batch=64)
        _write(path, header_line(other) + '{"q": "Q1", "id": "c1", "h": "aa", "s": 9.0}\n')
        with pytest.raises(SettingsMismatch):
            ScoreCache(path, SETTINGS)
        with open(path) as fh:
            assert fh.read().count("\n") == 2  # the other arm's file is left as it was

    def test_a_resume_scores_only_the_pairs_the_cache_lacks_in_pair_order(self, tmp_path):  # new
        from scorecache import ScoreCache, todo
        cache = ScoreCache(str(tmp_path / "scores.jsonl"), SETTINGS)
        cache.add("Q1", "c2", "h2", 0.75)
        pairs = [{"q": "Q1", "id": "c1"}, {"q": "Q1", "id": "c2"}, {"q": "Q2", "id": "c2"}]
        assert todo(pairs, ScoreCache(cache.path, SETTINGS)) == [{"q": "Q1", "id": "c1"}, {"q": "Q2", "id": "c2"}]


# ---------- keep rule (dev strict span-hit@5, arm vs 6d, both runs) ----------

LANGS = ["python"] * 4 + ["javascript"] * 4 + ["typescript"] * 4 + ["tsx"] * 4
DEV = [{"id": f"d{i:02d}", "language": lang} for i, lang in enumerate(LANGS)]
NONE = {x["id"]: False for x in DEV}


def _hits(*ids):
    return dict(NONE, **{i: True for i in ids})


SIX_IN_3 = _hits("d00", "d01", "d04", "d05", "d08", "d09")  # python 2, javascript 2, typescript 2


class TestKeepRule:
    def test_six_fixes_in_three_languages_and_no_loss_in_both_runs_keeps_the_arm(self):  # new
        from keeprule import keep_rule
        out = keep_rule(DEV, [SIX_IN_3, SIX_IN_3], [NONE, NONE], arm="gte-6d")
        assert out["verdict"] == "keep gte-6d"
        assert out["runs"][0]["fixes"] == ["d00", "d01", "d04", "d05", "d08", "d09"]
        assert out["runs"][0]["languages"] == 3

    def test_edge_six_fixes_in_only_two_languages_keeps_6d(self):  # new
        from keeprule import keep_rule
        two = _hits("d00", "d01", "d02", "d04", "d05", "d06")  # python 3, javascript 3
        out = keep_rule(DEV, [two, two], [NONE, NONE], arm="gte-6d")
        assert out["verdict"] == "keep 6d"
        assert out["runs"][0]["languages"] == 2

    def test_edge_nine_fixes_with_one_loss_keeps_6d(self):  # new
        from keeprule import keep_rule
        nine = _hits("d00", "d01", "d02", "d04", "d05", "d06", "d08", "d09", "d10")
        base = _hits("d12")  # 6d hit d12 (tsx); the arm misses it
        out = keep_rule(DEV, [nine, nine], [base, base], arm="gte-6d")
        assert out["verdict"] == "keep 6d"
        assert out["runs"][1]["losses"] == ["d12"]

    def test_edge_run_one_passes_and_run_two_fails_keeps_6d(self):  # new
        from keeprule import keep_rule
        five = _hits("d00", "d01", "d04", "d05", "d08")
        out = keep_rule(DEV, [SIX_IN_3, five], [NONE, NONE], arm="qwen-6d")
        assert out["verdict"] == "keep 6d"
        assert [r["ok"] for r in out["runs"]] == [True, False]

    def test_edge_five_fixes_in_three_languages_keeps_6d(self):  # new
        from keeprule import keep_rule
        five = _hits("d00", "d01", "d04", "d05", "d08")
        out = keep_rule(DEV, [five, five], [NONE, NONE], arm="gte-6d")
        assert out["verdict"] == "keep 6d"
        assert len(out["runs"][0]["fixes"]) == 5


# ---------- re-sort by cached scores, then strict span-hit@5 ----------

def _entry(cid, start, end, file="a.py"):
    return {"id": cid, "repo": "r", "file": file, "name": "f", "unit_start": 1, "start_line": start,
            "end_line": end, "read_end_line": end, "tokens": 10}


QA = {"id": "qa", "question": "where is a", "repo": "r", "file": "a.py", "start_line": 100, "end_line": 104}
QB = {"id": "qb", "question": "where is b", "repo": "r", "file": "a.py", "start_line": 200, "end_line": 204}
# qa: gold (lines 100-110) sits 6th in the pool but scores best; qb: gold sits 1st but scores worst
POOLS = {"qa": [_entry(f"a{i}", 10 * i, 10 * i + 5) for i in range(1, 6)] + [_entry("agold", 100, 110)],
         "qb": [_entry("bgold", 200, 210)] + [_entry(f"b{i}", 10 * i, 10 * i + 5) for i in range(1, 6)]}
TEXTS = {e["id"]: f"text of {e['id']}" for es in POOLS.values() for e in es}
SCORES = {("qa", "agold"): 3.0, ("qa", "a1"): 1.0, ("qa", "a2"): 1.0, ("qa", "a3"): 0.5, ("qa", "a4"): 2.0,
          ("qa", "a5"): -1.0, ("qb", "bgold"): -5.0, ("qb", "b1"): 0.1, ("qb", "b2"): 0.2, ("qb", "b3"): 0.3,
          ("qb", "b4"): 0.4, ("qb", "b5"): 0.5}


class TestResort:
    def test_pool_is_resorted_best_score_first_and_ties_keep_the_pool_order(self):  # new
        from evallane import resort
        ranked = resort([QA, QB], POOLS, TEXTS, SCORES)
        assert [e["id"] for e in ranked["qa"]] == ["agold", "a4", "a1", "a2", "a3", "a5"]
        assert [e["id"] for e in ranked["qb"]] == ["b5", "b4", "b3", "b2", "b1", "bgold"]

    def test_bad_a_hit_count_that_marks_every_query_a_hit_turns_red(self):  # new
        from evallane import hits5, resort
        ranked = resort([QA, QB], POOLS, TEXTS, SCORES)
        assert hits5([QA, QB], ranked) == {"qa": True, "qb": False}  # qb's gold fell to rank 6


class TestTwoRuns:
    def test_run_two_matches_only_when_every_rescored_pair_is_within_1e_4(self):  # new
        from keeprule import runs_match
        one = {("q1", "a"): 1.0, ("q1", "b"): -2.0, ("q2", "c"): 0.25}
        close = {("q1", "a"): 1.00005, ("q2", "c"): 0.25}
        far = {("q1", "a"): 1.00005, ("q2", "c"): 0.2502}
        assert runs_match(one, close) == (pytest.approx(5e-5, abs=1e-9), True, 2)
        assert runs_match(one, far) == (pytest.approx(2e-4, abs=1e-9), False, 2)
