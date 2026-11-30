"""gte-F2 lane tests. No real model is ever loaded; every expected value is worked by hand."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ST = {"arm": "gte-6d", "batch": 4, "threads": 8, "max_length": 8192}


def write_cache(path, settings, rows, torn=None):
    with open(path, "w") as fh:
        fh.write(json.dumps({"settings": settings, "fp": "x"}) + "\n")
        for q, cid, h, s in rows:
            fh.write(json.dumps({"q": q, "id": cid, "h": h, "s": s}) + "\n")
        if torn is not None:
            fh.write(torn)  # no newline: a write cut in half


# ---------------- middle (new): one normal check per new path ----------------

def test_m1_reuse_reads_scores_keyed_by_question_and_text_hash(tmp_path):
    """Break caught: reuse keyed by chunk id or by hash alone would hand a score to the wrong question."""
    from cachelib import read_scores
    p = tmp_path / "c.jsonl"
    write_cache(p, ST, [("Q1", "c1", "hA", 1.5), ("Q2", "c1", "hA", -2.25)])
    assert read_scores(str(p), ST) == {("Q1", "hA"): 1.5, ("Q2", "hA"): -2.25}


# ---------------- bad (new): stale caches and false passes ----------------

def test_b1_cache_with_other_settings_is_never_reused(tmp_path):
    """Break caught: scores written at another batch/threads/max_length leak into this arm's ranks."""
    from cachelib import SettingsMismatch, read_scores
    p = tmp_path / "c.jsonl"
    write_cache(p, dict(ST, max_length=1024), [("Q1", "c1", "hA", 9.0)])
    with pytest.raises(SettingsMismatch):
        read_scores(str(p), ST)


def test_b2_torn_last_line_is_skipped_not_parsed(tmp_path):
    """Break caught: a write cut mid-line is parsed (or crashes the load) and a half-score is used."""
    from cachelib import read_scores
    p = tmp_path / "c.jsonl"
    write_cache(p, ST, [("Q1", "c1", "hA", 1.5)], torn='{"q": "Q2", "id": "c2", "h": "hB", "s": 7.')
    before = p.read_bytes()
    assert read_scores(str(p), ST) == {("Q1", "hA"): 1.5}
    assert p.read_bytes() == before  # a read-only cache is never rewritten


QS = [{"id": "Q1", "question": "how does A work"}, {"id": "Q2", "question": "where is B"}]
TEXT = {"c1": "text one", "c2": "text two", "c3": "text three"}


def h(t):
    import hashlib
    return hashlib.sha256(t.encode()).hexdigest()


def test_m2_plan_splits_pairs_into_reused_and_to_score():
    """Break caught: a cached pair is scored again (wasted hours) or an uncached one is silently dropped."""
    from cachelib import plan_pairs
    pools = [{"Q1": ["c1", "c2"], "Q2": ["c3"]}]
    cache = {("Q1", h("text one")): 4.0}
    reused, need = plan_pairs(pools, QS, TEXT, cache)
    assert reused == {("Q1", h("text one")): 4.0}
    assert [(p["q"], p["id"], p["h"], p["query"], p["text"]) for p in need] == [
        ("Q1", "c2", h("text two"), "how does A work", "text two"),
        ("Q2", "c3", h("text three"), "where is B", "text three")]


# ---------------- edges (new): the reuse split and the overlap are where counts go wrong ----------------

def test_e1_pair_in_both_pools_is_scored_once():
    """Break caught: run 1 and run 2 pools (or two chunk ids with one text) double-count a pair for the scorer."""
    from cachelib import plan_pairs
    texts = dict(TEXT, c4="text two")  # c4 is a second id with the same text as c2
    pools = [{"Q1": ["c2", "c1"], "Q2": []}, {"Q1": ["c1", "c2", "c4"], "Q2": []}]
    _, need = plan_pairs(pools, QS, texts, {})
    assert [(p["q"], p["id"]) for p in need] == [("Q1", "c2"), ("Q1", "c1")]


def test_e2_pair_only_in_f2_is_scored_even_when_another_question_cached_the_same_text():
    """Break caught: reuse by text hash alone hands Q2's cached score to Q1's new F2-only pair."""
    from cachelib import plan_pairs
    f2 = {"Q1": ["c1", "c3"], "Q2": []}  # c3 is the pair only F2 added for Q1
    cache = {("Q1", h("text one")): 1.0, ("Q2", h("text three")): 8.0}
    reused, need = plan_pairs([f2], QS, TEXT, cache)
    assert reused == {("Q1", h("text one")): 1.0}
    assert [(p["q"], p["id"]) for p in need] == [("Q1", "c3")]


def test_m3_merged_scores_resort_the_pool_best_first_ties_keep_pool_order():
    """Break caught: wrong sort direction, or a tie reshuffled, or a score read from the wrong cache half."""
    from rankcore import rerank_ids
    texts = {"c1": "text one", "c2": "text two", "c3": "text three", "c4": "text four"}
    scores = {("Q1", h("text one")): 2.0, ("Q1", h("text two")): 9.5,
              ("Q1", h("text three")): 2.0, ("Q1", h("text four")): -1.0}
    # c3 and c1 tie at 2.0 and c3 comes first in the pool: it must stay first (not id order)
    assert rerank_ids("Q1", ["c3", "c2", "c1", "c4"], texts, scores) == ["c2", "c3", "c1", "c4"]


def test_b4_pair_with_no_score_raises_instead_of_ranking_silently():
    """Break caught: a missing score defaults to 0 and the pair is ranked on made-up evidence."""
    from rankcore import rerank_ids
    with pytest.raises(KeyError):
        rerank_ids("Q1", ["c1", "c2"], TEXT, {("Q1", h("text one")): 1.0})


def test_b3_query_with_no_gold_in_top5_is_a_miss_not_a_hit():
    """Break caught: a scorer that marks every query a hit would turn 120/120 and fake every fix."""
    from rankcore import hits_at_5, first_hit_ranks
    gold = {"Q1": {"g1"}, "Q2": {"g2", "g2b"}, "Q3": {"g3"}}
    ranked = {"Q1": ["a", "b", "c", "d", "e", "g1"],  # gold at rank 6: outside the cut
              "Q2": ["a", "g2", "b", "g2b"],          # first gold at rank 2, a second one at rank 4
              "Q3": ["a", "b", "c"]}                  # gold never listed
    ranks = first_hit_ranks(ranked, lambda q, cid: cid in gold[q])
    assert ranks == {"Q1": 6, "Q2": 2, "Q3": None}
    assert hits_at_5(ranks) == {"Q1": False, "Q2": True, "Q3": False}


# keep-rule wiring (common file: the bar edges). 12 dev questions, 3 languages x 4.
LANGS = ["python"] * 4 + ["tsx"] * 4 + ["go"] * 4
DEV = [{"id": f"D{i}", "language": lang} for i, lang in enumerate(LANGS)]


def hit_map(*missing):
    """Hits for all 12 dev questions except the listed indexes."""
    return {f"D{i}": i not in missing for i in range(12)}


def test_m4_six_fixes_in_three_languages_and_no_loss_in_both_runs_is_kept():
    """Break caught: the arm is never kept even when it meets the whole owner bar."""
    from rankcore import verdict
    base = hit_map(0, 1, 4, 5, 8, 9)               # 6d misses D0 D1 D4 D5 D8 D9
    arm = hit_map()                                # arm hits all: 6 fixes, python/tsx/go
    v = verdict(DEV, [arm, arm], [base, base], "gte-F2")
    assert v["verdict"] == "keep gte-F2"
    assert [r["fixes"] for r in v["runs"]] == [["D0", "D1", "D4", "D5", "D8", "D9"]] * 2
    assert [r["languages"] for r in v["runs"]] == [3, 3]


BASE6 = hit_map(0, 1, 4, 5, 8, 9)  # 6d misses six dev questions


@pytest.mark.parametrize("name, arm_runs, base_runs", [
    ("5 fixes", [hit_map(0)] * 2, [BASE6] * 2),                    # arm misses D0 (6d missed it too): 5 fixes, 3 languages
    ("6 fixes in 2 languages", [hit_map()] * 2,                    # fixes D0-D5: python and tsx only, no loss
     [hit_map(0, 1, 2, 3, 4, 5)] * 2),
    ("9 fixes 1 loss", [hit_map(9)] * 2, [hit_map(*range(9))] * 2),  # arm misses D9, 6d hit D9
    ("run 1 pass, run 2 fail", [hit_map(), hit_map(0)], [BASE6] * 2),
])
def test_e_keep_rule_bar_edges_all_keep_6d(name, arm_runs, base_runs):
    """Break caught: a rule that keeps below the bar (5 fixes / 2 languages / any loss / one passing run)."""
    from rankcore import verdict
    assert verdict(DEV, arm_runs, base_runs, "gte-F2")["verdict"] == "keep 6d", name


def test_m5_overlap_splits_fixes_into_pool_reranker_and_needs_both():
    """Break caught: a fix credited to the wrong source (pool vs reranker vs both together)."""
    from rankcore import overlap
    o = overlap(f2={"A"}, gte={"C"}, combined={"A", "C", "D"})
    assert o["f2_only"] == ["A"]
    assert o["gte_only"] == ["C"]
    assert o["both_alone"] == []
    assert o["needs_both"] == ["D"]      # fixed only when pool and reranker change together
    assert o["combined"] == ["A", "C", "D"]
    assert o["lost_by_combining"] == []


def test_e3_question_fixed_by_both_f2_and_gte_counts_once():
    """Break caught: a question both F2 and gte fix is listed under each source and counted twice."""
    from rankcore import overlap
    o = overlap(f2={"A", "B"}, gte={"B", "C"}, combined={"A", "B", "D"})
    assert o["f2_only"] == ["A"]
    assert o["gte_only"] == ["C"]
    assert o["both_alone"] == ["B"]                      # once, not in f2_only or gte_only
    assert o["needs_both"] == ["D"]
    assert o["lost_by_combining"] == ["C"]               # gte alone fixed C, the combination loses it
    assert len(o["f2_only"]) + len(o["gte_only"]) + len(o["both_alone"]) == 3  # |{A,B,C}| = 3, not 4
