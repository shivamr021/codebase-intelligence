"""Lane qf-p4-lab-swap scorer tests (lane .venv: torch). No real model or tokenizer is loaded.
Run: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider test_scoring.py"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestQwen:
    def test_score_is_the_yes_probability_over_yes_and_no_at_the_last_position(self):  # new
        import torch
        from scoring import yes_scores
        vocab = torch.zeros(2, 3, 5)  # batch 2, 3 positions, vocab 5; yes id 4, no id 1
        vocab[0, -1, 4], vocab[0, -1, 1] = 2.0, 0.0  # p(yes) = e^2 / (e^2 + 1)
        vocab[1, -1, 4], vocab[1, -1, 1] = 0.0, 3.0  # p(yes) = 1 / (1 + e^3)
        vocab[1, 0, 4] = 50.0  # an earlier position must not count
        got = yes_scores(vocab, yes_id=4, no_id=1)
        assert got == pytest.approx([0.8807970779778823, 0.04742587317756678], abs=1e-6)

    def test_prompt_follows_the_card_template_with_the_fixed_code_instruction(self):  # new
        from scoring import qwen_text
        got = qwen_text("Where is x set?", "def f():\n    x = 1")
        assert got == ("<Instruct>: Given a question about a codebase, retrieve the code that answers it\n"
                       "<Query>: Where is x set?\n<Document>: def f():\n    x = 1")


class _FakeTok:  # the outside boundary: records how the scorer calls the tokenizer
    def __init__(self):
        self.calls = []

    def __call__(self, pairs, **kw):
        import torch
        self.calls.append((pairs, kw))
        return {"input_ids": torch.tensor([[len(p[1])] for p in pairs])}


class _FakeSeqModel:  # logit = text length / 10, shape (batch, 1) as the real head returns
    def __call__(self, input_ids, return_dict=True):
        import types
        return types.SimpleNamespace(logits=input_ids.float() / 10)


class TestGte:
    def test_scores_are_the_raw_logits_in_input_order_from_query_first_pairs_in_batches(self):  # new
        from scoring import GteScorer
        tok = _FakeTok()
        s = GteScorer(tokenizer=tok, model=_FakeSeqModel(), batch=2)
        got = s("q?", ["abcde", "ab", "abcdefghij"])
        assert got == pytest.approx([0.5, 0.2, 1.0])
        assert [c[0] for c in tok.calls] == [[["q?", "abcde"], ["q?", "ab"]], [["q?", "abcdefghij"]]]
        assert tok.calls[0][1] == {"padding": True, "truncation": True, "return_tensors": "pt", "max_length": 8192}
