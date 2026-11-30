"""Lane qf-p4-lab2-qwen unit tests. Real models are never loaded: model tests use a tiny Qwen3 built
from a seeded random config (2 layers, hidden 32), so masks, padding and the KV cache are the real
transformers code. Every case is tagged `# new`. Groups follow the brief's "What varies" list."""
import json
import os

import pytest


# ---------------------------------------------------------------- cache (middle, bad)

def test_middle_cache_keeps_each_score_by_question_and_piece_after_reopen(tmp_path):  # new
    from r2lib import Cache
    p = str(tmp_path / "c.jsonl")
    st = {"variant": "C", "dtype": "float32"}
    c = Cache(p, st)
    c.add("R4-python-01", "aa", "h1", 0.25)
    c.add("R4-python-01", "bb", "h2", 0.5)
    again = Cache(p, st)
    assert again.scores == {("R4-python-01", "aa"): 0.25, ("R4-python-01", "bb"): 0.5}
    assert again.by_hash == {("R4-python-01", "h1"): 0.25, ("R4-python-01", "h2"): 0.5}


def test_bad_a_cache_line_written_under_other_settings_is_never_reused(tmp_path):  # new
    from r2lib import Cache, fingerprint
    p = str(tmp_path / "c.jsonl")
    st = {"variant": "D", "dtype": "bfloat16"}
    Cache(p, st).add("R4-tsx-07", "aa", "h1", 0.9)
    other = fingerprint({"variant": "A", "dtype": "float32"})
    with open(p, "a") as fh:  # a line some other variant appended to this file
        fh.write(json.dumps({"fp": other, "q": "R4-tsx-07", "id": "bb", "h": "h2", "s": 0.1}) + "\n")
    again = Cache(p, st)
    assert again.scores == {("R4-tsx-07", "aa"): 0.9}
    assert again.foreign == 1
    with pytest.raises(Exception, match="other settings"):
        Cache(p, {"variant": "A", "dtype": "float32"})  # a whole file under other settings


def test_bad_a_torn_last_line_is_skipped_not_parsed_and_the_next_append_stays_whole(tmp_path, capsys):  # new
    from r2lib import Cache
    p = str(tmp_path / "c.jsonl")
    st = {"variant": "E"}
    Cache(p, st).add("R5-tsx-03", "aa", "h1", 0.75)
    with open(p, "a") as fh:  # power cut half way through an append
        fh.write('{"fp": "x", "q": "R5-tsx-03", "id": "bb", "h": "h2", "s": 0.12')
    again = Cache(p, st)
    assert again.scores == {("R5-tsx-03", "aa"): 0.75}
    assert "skipped torn last line 3" in capsys.readouterr().err
    again.add("R5-tsx-03", "cc", "h3", 0.5)
    assert Cache(p, st).scores == {("R5-tsx-03", "aa"): 0.75, ("R5-tsx-03", "cc"): 0.5}


# ---------------------------------------------------------------- rank-5 match, pick rule (middle, edge, bad)

POOL = ["p1", "p2", "p3", "p4", "p5", "p6", "p7"]  # pool order; ties keep it (shared/rerank.py:15)


def test_middle_rank5_match_is_per_question_and_a_tie_keeps_the_pool_order():  # new
    from r2lib import rank5_match
    ref = {"q1": dict(zip(POOL, [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3])),
           "q2": dict(zip(POOL, [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]))}
    var = {"q1": dict(zip(POOL, [0.9, 0.8, 0.7, 0.65, 0.6, 0.6, 0.1])),  # p5 and p6 tie at 0.6: p5 stays in
           "q2": dict(zip(POOL, [0.1, 0.95, 0.3, 0.4, 0.5, 0.6, 0.7]))}  # p2 jumps in, p3 drops out
    assert rank5_match({"q1": POOL, "q2": POOL}, ref, var) == {"q1": True, "q2": False}


def test_middle_pick_is_the_fastest_variant_whose_rank5_sets_match_a_on_every_canary_question():  # new
    from r2lib import pick
    rows = [{"variant": "A", "s_per_q": 40.0, "match": {"q1": True, "q2": True}},
            {"variant": "C", "s_per_q": 20.0, "match": {"q1": True, "q2": True}},
            {"variant": "E", "s_per_q": 25.0, "match": {"q1": True, "q2": True}},
            {"variant": "D", "s_per_q": 8.0, "match": {"q1": True, "q2": False}}]
    assert pick(rows) == "C"


def test_edge_a_variant_matching_99_of_100_canary_questions_is_not_picked():  # new
    from r2lib import pick
    near = {f"q{i}": i != 37 for i in range(100)}  # 99 of 100 match
    rows = [{"variant": "A", "s_per_q": 40.0, "match": {f"q{i}": True for i in range(100)}},
            {"variant": "D", "s_per_q": 8.0, "match": near}]
    assert pick(rows) == "A"


def test_bad_a_scorer_giving_every_piece_the_same_score_fails_the_canary_and_is_not_picked():  # new
    from r2lib import pick, rank5_match
    pools = {"q1": POOL, "q2": POOL}
    ref = {"q1": dict(zip(POOL, [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])),  # A's rank 5: p3-p7
           "q2": dict(zip(POOL, [0.9, 0.1, 0.8, 0.7, 0.6, 0.5, 0.2]))}  # A's rank 5: p1, p3-p6
    flat = {q: {p: 0.5 for p in POOL} for q in pools}  # ties keep pool order: p1-p5
    m = rank5_match(pools, ref, flat)
    assert m == {"q1": False, "q2": False}
    assert pick([{"variant": "A", "s_per_q": 40.0, "match": {"q1": True, "q2": True}},
                 {"variant": "Z", "s_per_q": 0.1, "match": m}]) == "A"


# ---------------------------------------------------------------- drift band and F rescore (middle, edge)

def test_middle_drift_band_is_the_largest_bf16_vs_fp32_gap_per_input_length_band():  # new
    from r2lib import drift_bands
    edges = [100, 300]  # bands: <100 -> 0, 100-299 -> 1, >=300 -> 2
    length = {("q1", "a"): 50, ("q1", "b"): 99, ("q1", "c"): 100, ("q2", "d"): 299, ("q2", "e"): 300}
    fp32 = {("q1", "a"): 0.5, ("q1", "b"): 0.5, ("q1", "c"): 0.25, ("q2", "d"): 0.75, ("q2", "e"): 0.125}
    bf16 = {("q1", "a"): 0.5625, ("q1", "b"): 0.375, ("q1", "c"): 0.25, ("q2", "d"): 0.8125, ("q2", "e"): 0.125}
    assert drift_bands(fp32, bf16, length, edges) == {0: 0.125, 1: 0.0625, 2: 0.0}


def test_middle_f_rescores_only_pieces_whose_bf16_score_can_cross_the_rank_5_line():  # new
    from r2lib import rescore_set
    s16 = dict(zip(POOL, [0.875, 0.75, 0.6875, 0.5625, 0.5, 0.4375, 0.125]))  # rank 5 = p5, rank 6 = p6
    drift = {"p1": 0.0625, "p2": 0.0625, "p3": 0.0625, "p4": 0.0625, "p5": 0.0625, "p6": 0.0625,
             "p7": 0.3125}  # p7 sits in a wide (long-input) band
    # line band: [s6 - d6, s5 + d5] = [0.375, 0.5625]; a piece is redone when its own band touches it
    assert rescore_set(POOL, s16, drift) == ["p4", "p5", "p6", "p7"]


def test_edge_a_piece_exactly_on_the_drift_band_edge_is_rescored():  # new
    from r2lib import rescore_set
    s16 = dict(zip(POOL, [0.875, 0.75, 0.625, 0.5625, 0.5, 0.4375, 0.25]))
    drift = {p: 0.0625 for p in POOL}
    # hi = s5 + d5 = 0.5625 = s(p3) - d(p3), so p3 is on the edge; p7: s + d = 0.3125 < lo = 0.375
    assert rescore_set(POOL, s16, drift) == ["p3", "p4", "p5", "p6"]


# ---------------------------------------------------------------- canary sample (middle)

def test_middle_canary_takes_one_whole_question_from_each_length_band_by_total_tokens():  # new
    from r2lib import canary
    # 12 questions, listed out of length order; by total tokens the 6 bands are
    # {k, c} {f, a} {l, h} {b, i} {e, j} {g, d}
    tokens = {"a": 400, "b": 800, "c": 150, "d": 1200, "e": 950, "f": 300,
              "g": 1100, "h": 650, "i": 850, "j": 1000, "k": 100, "l": 600}
    got = canary(tokens, bands=6, seed=20261121)
    assert len(got) == 6
    for picked, band in zip(got, [{"k", "c"}, {"f", "a"}, {"l", "h"}, {"b", "i"}, {"e", "j"}, {"g", "d"}]):
        assert picked in band
    assert canary(dict(reversed(list(tokens.items()))), bands=6, seed=20261121) == got  # input order is irrelevant


# ---------------------------------------------------------------- run order (middle)

def test_middle_scoring_order_is_dev_misses_then_fragile_hits_at_ranks_4_5_then_the_rest():  # new
    from r2lib import score_order
    qids = ["d1", "d2", "d3", "d4", "d5", "h1", "g1"]  # query file order: dev, held-out, GitHub
    rank6d = {"d1": 1, "d2": None, "d3": 5, "d4": 7, "d5": 4}  # dev strict span rank under 6d; None: not in 50
    assert score_order(qids, rank6d) == ["d2", "d4", "d3", "d5", "d1", "h1", "g1"]


# ---------------------------------------------------------------- scoring paths B-E (middle, edge)

def test_middle_b_reads_yes_probability_from_the_yes_and_no_rows_only():  # new
    import math
    import torch
    from r2model import yes_prob
    h = torch.tensor([[1.0, 0.0], [0.0, 1.0]])
    w_no = torch.tensor([0.0, 0.0])
    w_yes = torch.tensor([math.log(3.0), -math.log(3.0)])  # row 1: yes logit ln 3 vs 0 -> 3/4; row 2 -> 1/4
    assert yes_prob(h, w_no, w_yes) == pytest.approx([0.75, 0.25], abs=1e-7)


def test_edge_the_last_real_token_is_read_with_left_padding_and_with_right_padding():  # new
    import torch
    from r2model import last_real
    h = torch.arange(8.0).view(2, 4, 1)  # value = 4 * row + position
    left = torch.tensor([[0, 0, 1, 1], [1, 1, 1, 1]])
    right = torch.tensor([[1, 1, 0, 0], [1, 1, 1, 0]])
    assert last_real(h, left).view(-1).tolist() == [3.0, 7.0]
    assert last_real(h, right).view(-1).tolist() == [1.0, 6.0]


class FakeQwen:
    """Model boundary only: last_hidden_state[b, t] = [x of token, 0]; head rows no = [0, 0],
    yes = [1, 0], so P(yes) = sigmoid(x of the last real token). Records each batch's padded width."""

    X = {0: 0.0, 1: 1.0986122886681098, 2: -1.0986122886681098, 3: 0.0, 4: 1.9459101090932196, 5: 9.0}

    def __init__(self):
        import torch
        self.widths = []
        self.lm_head = type("H", (), {"weight": torch.tensor([[0.0, 0.0], [1.0, 0.0]])})()  # id 0 no, id 1 yes
        outer = self

        class Body:
            def __call__(self, input_ids, attention_mask, past_key_values=None, use_cache=False):
                outer.widths.append(input_ids.shape[1])
                x = torch.tensor([[FakeQwen.X[int(t)] for t in row] for row in input_ids])
                return type("O", (), {"last_hidden_state": torch.stack([x, torch.zeros_like(x)], dim=-1)})()
        self.model = Body()


def test_middle_c_length_sorted_batches_return_scores_in_pool_order():  # new
    from r2model import Scorer
    fake = FakeQwen()
    ids = [[5, 5, 5, 1], [5, 2], [5, 5, 5, 5, 5, 3], [4]]  # P(yes) of last tokens 1, 2, 3, 4: 3/4, 1/4, 1/2, 7/8
    s = Scorer(fake, yes=1, no=0, batch=2, sort=True)
    assert s(ids) == pytest.approx([0.75, 0.25, 0.5, 0.875], abs=1e-6)
    assert fake.widths == [2, 6]  # batches {[4], [5, 2]} then {[5, 5, 5, 1], [5 x5, 3]}


def test_middle_e_shared_prefix_is_the_question_common_token_prefix_leaving_each_piece_a_token():  # new
    from r2model import common_prefix_len
    assert common_prefix_len([[7, 8, 9, 1, 2], [7, 8, 9, 3], [7, 8, 9, 1, 5, 6]]) == 3
    assert common_prefix_len([[7, 8, 9], [7, 8, 9, 4]]) == 2  # the shortest piece keeps its last token


def tiny_qwen():
    """A seeded random 2-layer Qwen3 (no pretrained weights): real attention, RoPE, masks, KV cache."""
    import torch
    from transformers import Qwen3Config, Qwen3ForCausalLM
    torch.manual_seed(20261121)
    cfg = Qwen3Config(vocab_size=40, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                      num_attention_heads=4, num_key_value_heads=2, head_dim=8, max_position_embeddings=64,
                      tie_word_embeddings=True)
    return Qwen3ForCausalLM(cfg).eval()


def one_at_a_time(model, seq, yes, no):
    """Oracle: the card's formula on one unpadded sequence, full head, no cache."""
    import torch
    with torch.no_grad():
        last = model(input_ids=torch.tensor([seq])).logits[0, -1]
    return torch.softmax(torch.stack([last[no], last[yes]]), dim=0)[1].item()


def test_edge_e_shared_prefix_score_equals_the_no_prefix_score_on_a_two_piece_case():  # new
    from r2model import Scorer
    m = tiny_qwen()
    ids = [[3, 4, 5, 6, 7, 8, 11], [3, 4, 5, 6, 9]]  # common prefix 3 4 5 6; pieces of 3 and 1 tokens
    want = [one_at_a_time(m, s, yes=2, no=1) for s in ids]
    widths, body = [], m.model.forward
    m.model.forward = lambda input_ids=None, **kw: widths.append(input_ids.shape[1]) or body(input_ids=input_ids, **kw)
    got = Scorer(m, yes=2, no=1, batch=2, sort=True, share=True)(ids)
    assert got == pytest.approx(want, abs=1e-5)
    assert widths == [4, 3]  # the prefix runs once, then both pieces' own tokens in one batch
    assert abs(want[0] - want[1]) > 1e-3  # the two pieces really score differently


# ---------------------------------------------------------------- variant settings (middle)

def test_middle_variant_a_keeps_the_round_1_fingerprint_and_every_other_variant_gets_its_own():  # new
    from r2lib import fingerprint
    from run2 import settings
    # round-1 trial header: scores-qwen-6d-trial-681c7f822ad3.jsonl (fp 681c7f822ad301d6...)
    assert fingerprint(settings("A", threads=8)).startswith("681c7f822ad3")
    fps = {v: fingerprint(settings(v, threads=8, band={"0": 0.01})) for v in "BCDEFG"}
    assert len(set(fps.values()) | {fingerprint(settings("A", threads=8))}) == 7
    assert settings("D", threads=8)["dtype"] == "bfloat16" and settings("E", threads=8)["dtype"] == "float32"
    assert fingerprint(settings("F", threads=8, band={"0": 0.01})) != fingerprint(settings("F", threads=8, band={"0": 0.02}))


def test_edge_a_pool_of_five_or_fewer_has_no_rank_5_line_so_f_rescores_nothing():  # new
    from r2lib import rescore_set
    # every piece of a pool of <= 5 is in the top 5 whatever its score, so bf16 drift cannot change the set
    s16 = {"p1": 0.5, "p2": 0.5, "p3": 0.25, "p4": 0.125}
    assert rescore_set(["p1", "p2", "p3", "p4"], s16, {p: 0.5 for p in s16}) == []
    assert rescore_set(POOL[:5], dict(zip(POOL, [0.9, 0.8, 0.7, 0.6, 0.5])), {p: 0.5 for p in POOL}) == []
