"""Lane qf-p4-lab2-speed tests (all new). Groups from the brief's "What varies":
middle = one normal check per new path; edge = the 4 marks / cut points; bad = 3 false-pass guards.
Real models are never loaded here. Run: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


# edge (new): timing ratio exactly 1.15 is not NOISY, 1.16 is; slower run first or second
@pytest.mark.parametrize("t1, t2, want_ratio, want", [(1.15, 1.0, 1.15, False), (1.0, 1.15, 1.15, False),
                                                      (1.16, 1.0, 1.16, True), (2.0, 2.32, 1.16, True)])
def test_edge_ratio_noisy_cut_at_1_15(t1, t2, want_ratio, want):
    from marks import ratio_marks
    ratio, marks = ratio_marks(t1, t2)
    assert ("NOISY" in marks) is want
    assert ratio == pytest.approx(want_ratio)


# edge (new): scope cpu.pressure `some avg10` 5 at the end is not VOID-LOAD, 5.1 is; the `full` line is never read
@pytest.mark.parametrize("some, want", [("5.00", []), ("5.10", ["VOID-LOAD"]), ("0.00", [])])
def test_edge_pressure_void_load_cut_at_5(some, want):
    from marks import pressure_marks
    text = (f"some avg10={some} avg60=1.20 avg300=0.30 total=987654\n"
            "full avg10=9.50 avg60=0.40 avg300=0.10 total=123456\n")
    avg10, marks = pressure_marks(text)
    assert avg10 == float(some)
    assert marks == want


POOL = [f"c{i:02d}" for i in range(1, 51)]  # fusion order c01..c50


# edge (new): V5 re-sorts only the fusion top 20; 21-50 stay in fusion order even when they score higher
def test_edge_top20_keeps_21_to_50_in_fusion_order():
    from variants import rerank_top
    scores = {c: float(i) for i, c in enumerate(POOL, start=1)}  # later = higher: a full re-sort reverses all 50
    scores["c05"] = scores["c06"] = 3.5  # a tie inside the top 20 keeps fusion order
    out = rerank_top(POOL, scores, k=20)
    assert out[:4] == ["c20", "c19", "c18", "c17"]
    assert out[13:20] == ["c07", "c04", "c05", "c06", "c03", "c02", "c01"]
    assert out[20:] == ["c21", "c22", "c23", "c24", "c25", "c26", "c27", "c28", "c29", "c30", "c31", "c32", "c33",
                        "c34", "c35", "c36", "c37", "c38", "c39", "c40", "c41", "c42", "c43", "c44", "c45", "c46",
                        "c47", "c48", "c49", "c50"]


# 4 questions x 10 pieces, input lengths 1..40 (deciles: 1-4, 5-8, ..., 37-40); bands per question are uneven
LENS = {"q1": [1, 2, 3, 5, 6, 9, 13, 17, 21, 25], "q2": [4, 7, 10, 11, 14, 18, 22, 26, 29, 33],
        "q3": [8, 12, 15, 19, 23, 27, 30, 34, 37, 38], "q4": [16, 20, 24, 28, 31, 32, 35, 36, 39, 40]}
PAIRS = [(q, f"{q}-p{j}") for q in LENS for j in range(10)]  # pool order, grouped by question
LENGTHS = {(q, f"{q}-p{j}"): n for q, ns in LENS.items() for j, n in enumerate(ns)}


# edge (new): length-band sample has 1 pair per band x 10 bands and each question's pairs stay together, pool order
@pytest.mark.parametrize("seed", [1, 7, 20261121])
def test_edge_band_sample_equal_per_band_grouped_by_question(seed):
    from sample import band_sample
    got = band_sample(PAIRS, LENGTHS, seed=seed, per_band=1)
    bands = sorted((LENGTHS[p] - 1) // 4 for p in got)  # hand rule for this fixture: length 1-4 -> band 0, ...
    assert bands == [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    qs = [q for q, _ in got]
    runs = [q for i, q in enumerate(qs) if i == 0 or q != qs[i - 1]]
    assert len(runs) == len(set(qs))  # no question comes back after another one started
    for q in set(qs):
        js = [int(cid.split("-p")[1]) for qq, cid in got if qq == q]
        assert js == sorted(js)


LOCKS = ("1: FLOCK  ADVISORY  READ 3271027 00:24:3124932 0 EOF\n"
         "2: FLOCK  ADVISORY  WRITE 4100 00:3b:352293 0 EOF\n"  # the timing lock, held by pid 4100
         "3: POSIX  ADVISORY  WRITE 5000 00:3b:777 0 EOF\n")


# bad (new): a timing taken without the lock is refused: lock held by another lane, or not held at all
@pytest.mark.parametrize("dev, inode, ancestors", [
    (0x3b, 352293, [5000, 1]),       # the lock is held, but by a process that is not ours (the Qwen lane)
    (0x3b, 999, [4100, 1]),          # our ancestor holds a lock, but on another file
    (0x24, 352293, [4100, 1])])      # same inode number on another device
def test_bad_timing_without_lock_is_refused(dev, inode, ancestors):
    from marks import Refused, require_lock
    with pytest.raises(Refused):
        require_lock(LOCKS, dev, inode, ancestors)


def test_bad_lock_held_by_our_flock_parent_is_accepted():
    from marks import require_lock
    assert require_lock(LOCKS, 0x3b, 352293, [4200, 4100, 1]) == 4100


JINA_ST = {"model": "models--jinaai--jina-reranker-v2-base-multilingual", "batch": 4, "mem_pool": "off",
           "threads": 8, "max_length": 1024}


def _cache(tmp_path, head, rows):
    import json
    path = tmp_path / "scores.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in [head] + rows))
    return str(path)


# bad (new): a cache whose settings differ in one field (threads 2 vs 8, or max_length 512) is never reused
@pytest.mark.parametrize("field, other", [("threads", 2), ("max_length", 512)])
def test_bad_cache_with_other_settings_is_never_reused(tmp_path, field, other):
    from variants import SettingsMismatch, read_scores
    path = _cache(tmp_path, {"header": dict(JINA_ST, **{field: other}), "fp": "x"},
                  [{"q": "R5-go-01", "h": "aa", "s": 1.5}])
    with pytest.raises(SettingsMismatch):
        read_scores(path, JINA_ST)


def test_middle_cache_with_same_settings_is_read_both_formats(tmp_path):
    from variants import read_scores
    jina = _cache(tmp_path, {"header": JINA_ST, "fp": "x"},
                  [{"q": "R5-go-01", "h": "aa", "s": 1.5, "label": "6d"}, {"q": "R5-go-02", "h": "bb", "s": -0.25}])
    assert read_scores(jina, JINA_ST) == {("R5-go-01", "aa"): 1.5, ("R5-go-02", "bb"): -0.25}
    (tmp_path / "gte").mkdir()
    gte = _cache(tmp_path / "gte", {"settings": {"arm": "gte-6d", "threads": 8}, "fp": "y"},
                 [{"q": "R5-go-01", "id": "c1", "h": "cc", "s": 2.0}])
    assert read_scores(gte, {"arm": "gte-6d", "threads": 8}) == {("R5-go-01", "cc"): 2.0}


REF = {("R4-typescript-14", "05b7"): 1.9417765140533447, ("R4-typescript-14", "8fa2"): -0.3610575795173645,
       ("R5-python-07", "8163"): -2.6142923831939697}  # 3 real lines of the 6d replay cache


# bad (new): a scorer giving every pair the same score fails the gate, even against a flat (broken) reference
@pytest.mark.parametrize("ref, const", [(REF, 0.0), ({k: 0.5 for k in REF}, 0.5)])
def test_bad_constant_scorer_fails_gate(ref, const):
    from variants import gate
    res = gate({k: const for k in ref}, ref)
    assert res["ok"] is False


def test_middle_gate_passes_within_1e_4_and_reports_max_diff():
    from variants import gate
    new = dict(REF)
    new[("R5-python-07", "8163")] += 9e-5
    res = gate(new, REF)
    assert res["ok"] is True and res["pairs"] == 3
    assert res["max_abs_diff"] == pytest.approx(9e-5, abs=1e-9)
    new[("R5-python-07", "8163")] += 2e-5  # now 1.1e-4 off
    assert gate(new, REF)["ok"] is False


class _Batcher:
    """A scorer that, like GteScorer / fastembed, scores in batches of 2 in the order it gets; records batches."""

    def __init__(self):
        self.batches = []

    def __call__(self, query, texts):
        out = []
        for i in range(0, len(texts), 2):
            self.batches.append(texts[i:i + 2])
            out += [float(len(t)) + 0.5 * (len(query) == 1) for t in texts[i:i + 2]]
        return out


# middle (new, V1): batches go shortest first within the question; scores come back in the caller's order
def test_middle_v1_sorted_batches_return_scores_in_input_order():
    from variants import SortedScorer
    inner = _Batcher()
    s = SortedScorer(inner, length=lambda q, t: len(t))
    out = s("q", ["aaaa", "b", "ccc", "dd", "eeeee"])
    assert inner.batches == [["b", "dd"], ["ccc", "aaaa"], ["eeeee"]]
    assert out == [4.5, 1.5, 3.5, 2.5, 5.5]


# middle (new, V4): only pieces longer than the cap are cut and re-scored; a piece of exactly the cap is kept
def test_middle_v4_cap_picks_only_longer_pieces_and_overlays_their_scores():
    from variants import cap_rescore_set, overlay
    cut = cap_rescore_set(PAIRS, LENGTHS, cap=30)
    assert cut == [("q2", "q2-p9"), ("q3", "q3-p7"), ("q3", "q3-p8"), ("q3", "q3-p9"), ("q4", "q4-p4"),
                   ("q4", "q4-p5"), ("q4", "q4-p6"), ("q4", "q4-p7"), ("q4", "q4-p8"), ("q4", "q4-p9")]
    assert ("q3", "q3-p6") not in cut  # length 30 == cap
    v0 = {("q2", "q2-p8"): 1.0, ("q2", "q2-p9"): 2.0}
    assert overlay(v0, {("q2", "q2-p9"): -3.0}) == {("q2", "q2-p8"): 1.0, ("q2", "q2-p9"): -3.0}
    assert v0[("q2", "q2-p9")] == 2.0  # V0 scores are never changed in place


# middle (new, answers): fixes = V0 miss -> variant hit, losses = V0 hit -> variant miss, per question id
def test_middle_fixes_and_losses_vs_v0():
    from variants import fixes_losses
    v0 = {"R5-go-01": True, "R5-go-02": False, "R5-rust-03": True, "R5-rust-04": False, "R5-java-05": True}
    arm = {"R5-go-01": False, "R5-go-02": True, "R5-rust-03": True, "R5-rust-04": True, "R5-java-05": True}
    assert fixes_losses(v0, arm) == (["R5-go-02", "R5-rust-04"], ["R5-go-01"])


# middle (new, V6): only the fusion top 30 enter the reranker; 31-50 are not in the result at all
def test_middle_v6_pool_30_drops_31_to_50():
    from variants import rerank_top
    scores = {c: -float(i) for i, c in enumerate(POOL, start=1)}  # fusion order already best first
    scores["c30"] = 99.0
    out = rerank_top(POOL, scores, k=30, keep_tail=False)
    assert len(out) == 30 and out[0] == "c30" and out[1:4] == ["c01", "c02", "c03"] and out[-1] == "c29"


# middle (new, timing): two timed manifests -> s/query for 50 pieces each, ratio, all marks kept, the higher peak
def test_middle_speed_row_from_two_timings():
    from marks import speed_row
    m1 = {"score_s": 12.0, "pairs": 60, "marks": [], "peak_rss_mb": 1300}
    m2 = {"score_s": 13.5, "pairs": 60, "marks": ["VOID-LOAD"], "peak_rss_mb": 1350}
    row = speed_row(m1, m2)
    assert row["s_per_query"] == [10.0, 11.25]
    assert row["ratio"] == pytest.approx(1.125)
    assert row["marks"] == ["VOID-LOAD"]
    assert row["peak_rss_mb"] == 1350
    noisy = speed_row(m1, dict(m2, score_s=14.4, marks=[]))  # 12.0 s/q vs 10.0: ratio 1.2
    assert noisy["marks"] == ["NOISY"] and noisy["s_per_query"] == pytest.approx([10.0, 12.0])


STAT_A = ("cpu  9000 0 900 90000 0 0 0 0 0 0\n"
          "cpu0 100 0 0 900 0 0 0 0 0 0\ncpu1 50 0 0 950 0 0 0 0 0 0\ncpu8 0 0 0 1000 0 0 0 0 0 0\n")
STAT_B = ("cpu  9999 0 999 99999 0 0 0 0 0 0\n"
          "cpu0 105 0 5 980 10 0 0 0 0 0\ncpu1 50 0 0 1050 0 0 0 0 0 0\ncpu8 100 0 0 1000 0 0 0 0 0 0\n")


# middle (new, timing): busy percent over the timed CPU set only; idle + iowait are not busy; cpu8 is ignored
def test_middle_busy_percent_of_timed_cpus_only():
    from marks import busy_percent
    # cpu0: d_total 100, d_idle 80 + d_iowait 10 -> 10 busy; cpu1: d_total 100, 0 busy -> 10 / 200 = 5.0 %
    assert busy_percent(STAT_A, STAT_B, {0, 1}) == pytest.approx(5.0)


class _CharTok:
    """Tokenizer double with the HF call contract GteScorer uses: [CLS] query [SEP] text [SEP], one id per char,
    cut to max_length (required keyword), padded to the batch's longest; also returns token_type_ids,
    which a ModernBERT ONNX graph does not take."""

    def __call__(self, pairs, *, padding, truncation, return_tensors, max_length):
        import numpy as np
        assert padding is True and truncation is True and return_tensors in ("np", "pt")
        rows = [([1] + [ord(c) for c in q] + [2] + [ord(c) for c in t] + [2])[:max_length] for q, t in pairs]
        width = max(map(len, rows))
        ids = np.array([r + [0] * (width - len(r)) for r in rows], dtype=np.int64)
        mask = np.array([[1] * len(r) + [0] * (width - len(r)) for r in rows], dtype=np.int64)
        if return_tensors == "pt":
            import torch
            return {"input_ids": torch.from_numpy(ids), "attention_mask": torch.from_numpy(mask)}
        return {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}


def _mask_sum_session():
    """A real onnxruntime session on a 2-node graph: logits[b, 0] = number of real tokens in row b."""
    import onnx
    import onnxruntime as ort
    from onnx import TensorProto, helper
    g = helper.make_graph(
        [helper.make_node("Cast", ["attention_mask"], ["m"], to=TensorProto.FLOAT),
         helper.make_node("ReduceSum", ["m", "axes"], ["logits"], keepdims=1)],
        "mask_sum",
        [helper.make_tensor_value_info("input_ids", TensorProto.INT64, ["b", "t"]),
         helper.make_tensor_value_info("attention_mask", TensorProto.INT64, ["b", "t"])],
        [helper.make_tensor_value_info("logits", TensorProto.FLOAT, ["b", 1])],
        [helper.make_tensor("axes", TensorProto.INT64, [1], [1])])
    model = helper.make_model(g, opset_imports=[helper.make_opsetid("", 18)])
    model.ir_version = 9
    return ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"])


# middle (new, V2): the ONNX scorer feeds only the graph's inputs, batches, cuts at max_length, flattens logits
def test_middle_v2_onnx_scorer_on_a_real_session():
    from variants import OnnxPairScorer
    s = OnnxPairScorer(_mask_sum_session(), _CharTok(), batch=2, max_length=7)
    # lengths: 2 + 1 + 3 = 6; 2 + 4 + 3 = 9 -> 7; 2 + 3 + 3 = 8 -> 7
    assert s("hi", ["a", "abcd", "xyz"]) == [6.0, 7.0, 7.0]


def _tiny_modernbert():
    """A randomly initialised 1-layer ModernBERT classifier (no real weights), seed 0."""
    import torch
    from transformers import ModernBertConfig, ModernBertForSequenceClassification
    torch.manual_seed(0)
    cfg = ModernBertConfig(vocab_size=128, hidden_size=32, intermediate_size=64, num_hidden_layers=1,
                           num_attention_heads=2, num_labels=1, pad_token_id=0, max_position_embeddings=64,
                           global_attn_every_n_layers=1, attn_implementation="eager")
    return ModernBertForSequenceClassification(cfg).eval()


# middle (new, V3): bf16 really runs in bf16 (scores move off fp32, but less than 0.05) and returns floats
def test_middle_v3_bf16_scores_differ_slightly_from_fp32():
    from variants import torch_gte
    texts = ["def add(a, b): return a + b", "class Cache: pass", "x = 1"]
    fp32 = torch_gte(_CharTok(), _tiny_modernbert(), batch=2, max_length=48, dtype="float32")("where is add", texts)
    bf16 = torch_gte(_CharTok(), _tiny_modernbert(), batch=2, max_length=48, dtype="bfloat16")("where is add", texts)
    assert all(type(x) is float for x in bf16)
    diffs = [abs(a - b) for a, b in zip(fp32, bf16)]
    assert max(diffs) > 0 and max(diffs) < 0.05


MOUNTINFO = ("44 1 0:36 /@ / rw,relatime shared:1 - btrfs /dev/mapper/root rw,subvol=/@\n"
             "46 44 0:24 / /sys rw,nosuid shared:5 - sysfs sysfs rw\n"
             "60 44 0:40 /@home /home/anshu0312/personal rw shared:9 - btrfs /dev/mapper/root rw,subvol=/@home\n")


# middle (new, timing lock): on btrfs /proc/locks names the mount's device, not stat's; the longest mount prefix wins
@pytest.mark.parametrize("path, want", [("/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lab-timing.lock", (0, 40)),
                                        ("/home/anshu0312/other/.lock", (0, 36)), ("/sysfoo/x", (0, 36))])
def test_middle_lock_device_comes_from_the_mount(path, want):
    from marks import mount_dev
    dev = mount_dev(MOUNTINFO, path)
    assert (os.major(dev), os.minor(dev)) == want


# middle (new, timing pin): a timed step runs only on exactly the asked CPU set (Cpus_allowed_list of the process)
@pytest.mark.parametrize("asked, allowed, ok", [("0,16", "0,16", True), ("0-7", "0-7", True), ("0,1", "0-1", True),
                                                ("0-7", "0-31", False), ("0,16", "0,1", False)])
def test_middle_timed_step_requires_the_asked_cpu_set(asked, allowed, ok):
    from marks import Refused, require_cpus
    if ok:
        assert require_cpus(asked, f"Name:\tpython\nCpus_allowed_list:\t{allowed}\nMems_allowed:\t1\n") == allowed
    else:
        with pytest.raises(Refused):
            require_cpus(asked, f"Name:\tpython\nCpus_allowed_list:\t{allowed}\n")
