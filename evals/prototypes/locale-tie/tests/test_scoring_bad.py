"""Bad cases: false passes, stale caches, torn files caused wrong numbers before."""
import json

import pytest
from lt_core import strict_hits
from lt_cache import read_scores, StaleCache, TornCache

Q = {"id": "q1", "repo": "zod", "file": "src/a.ts", "start_line": 10, "end_line": 20}
Q2 = {"id": "q2", "repo": "zod", "file": "src/b.ts", "start_line": 5, "end_line": 6}


def e(file, start, end, repo="zod"):
    return {"repo": repo, "file": file, "start_line": start, "end_line": end, "read_end_line": end}


def test_new_bad_a_scorer_that_marks_every_query_a_hit_is_caught_by_wrong_file_late_rank_and_cut_off_gold():
    ranked = {
        "q1": [e("src/other.ts", 10, 20)] + [e("src/a.ts", 30, 40)] * 3 + [e("src/a.ts", 1, 9)],   # all near-misses
        "q2": [e("src/x.ts", 1, 9)] * 5 + [e("src/b.ts", 1, 9)],                                    # hit sits at rank 6
    }
    ranked["q2"][5] = e("src/b.ts", 5, 6)                       # overlaps the gold but is the 6th entry
    assert strict_hits([Q, Q2], ranked) == {"q1": False, "q2": False}
    cut = {"q1": [dict(e("src/a.ts", 1, 30), read_end_line=9)]}   # window covers the gold, the model read only to line 9
    assert strict_hits([Q], cut) == {"q1": False}
    good = {"q1": [e("src/a.ts", 15, 25)]}                       # overlaps 10..20 and is read to its end
    assert strict_hits([Q], good) == {"q1": True}


def _write(path, header_fp, rows, tail=""):
    with open(path, "w") as fh:
        fh.write(json.dumps({"header": {"batch": 4}, "fp": header_fp}) + "\n")
        for r in rows:
            fh.write(json.dumps(r) + "\n")
        fh.write(tail)


def test_new_bad_a_score_cache_written_under_other_settings_is_never_reused(tmp_path):
    p = tmp_path / "scores-aaaa.jsonl"
    _write(p, "fp-of-batch-64", [{"q": "q1", "h": "h1", "s": 0.5}])
    with pytest.raises(StaleCache):
        read_scores(str(p), "fp-of-batch-4")
    assert read_scores(str(p), "fp-of-batch-64")[0] == {("q1", "h1"): 0.5}


def test_new_bad_a_torn_last_line_is_skipped_not_parsed_and_a_torn_middle_line_stops_the_load(tmp_path):
    p = tmp_path / "scores-bbbb.jsonl"
    _write(p, "fp", [{"q": "q1", "h": "h1", "s": 1.5}, {"q": "q1", "h": "h2", "s": 2.5}], tail='{"q": "q1", "h": "h3", "s": 3')
    scores, torn = read_scores(str(p), "fp")
    assert scores == {("q1", "h1"): 1.5, ("q1", "h2"): 2.5}
    assert torn == 4   # line 4 (header = line 1) is the torn tail
    mid = tmp_path / "scores-cccc.jsonl"
    with open(mid, "w") as fh:
        fh.write(json.dumps({"header": {}, "fp": "fp"}) + "\n" + '{"q": "q1", "h": "h1", "s"\n' + json.dumps({"q": "q1", "h": "h2", "s": 1.0}) + "\n")
    with pytest.raises(TornCache):
        read_scores(str(mid), "fp")


def test_new_bad_a_complete_looking_last_line_without_its_newline_is_a_cut_append_and_is_not_used(tmp_path):
    p = tmp_path / "scores-dddd.jsonl"
    _write(p, "fp", [{"q": "q1", "h": "h1", "s": 1.5}], tail=json.dumps({"q": "q1", "h": "h2", "s": 2.5}))   # valid JSON, no "\n"
    scores, torn = read_scores(str(p), "fp")
    assert scores == {("q1", "h1"): 1.5}
    assert torn == 3
