"""Lane qf-p4-lab2-speed speed variants: score re-sorts (V5, V6), batch order (V1), caps (V4), int8 (V2)."""


def rerank_top(pool, scores, k, keep_tail=True):
    """The first `k` of the fusion list re-sorted by score (ties keep fusion order); with `keep_tail`
    the rest follow in fusion order (V5), else they are dropped (V6: only k enter)."""
    head = sorted(pool[:k], key=lambda c: -scores[c])  # sorted is stable
    return head + (list(pool[k:]) if keep_tail else [])


class SettingsMismatch(RuntimeError):
    """A score file written under other settings; never reused."""


def read_scores(path, settings):
    """{(q, sha256 of input text): score} from a score cache, streamed line by line. The header line holds
    `header` (replay format) or `settings` (lane format); any difference from `settings` -> SettingsMismatch."""
    import json
    with open(path) as fh:
        head = json.loads(fh.readline())
        got = head.get("header", head.get("settings"))
        if got != settings:
            raise SettingsMismatch(f"{path} holds other settings: {got}")
        out = {}
        for line in fh:
            r = json.loads(line)
            out[(r["q"], r["h"])] = float(r["s"])
    return out


GATE_TOL = 1e-4


def gate(new, ref, tol=GATE_TOL):
    """New scores vs saved ones on the same keys: ok only when every |diff| <= tol and the new scores are
    not all one value (a constant scorer never passes, even against a flat reference)."""
    diff = max(abs(new[k] - ref[k]) for k in ref)
    flat = len({new[k] for k in ref}) == 1
    return {"ok": diff <= tol and not flat, "max_abs_diff": diff, "pairs": len(ref), "flat": flat, "tol": tol}


class SortedScorer:
    """V1: one question's texts sent to `inner` shortest input first (ties keep pool order), so a batch
    holds inputs of like length and pads less; scores are returned in the caller's order."""

    def __init__(self, inner, length):
        self.inner, self.length = inner, length

    def __call__(self, query, texts):
        order = sorted(range(len(texts)), key=lambda i: self.length(query, texts[i]))
        got = self.inner(query, [texts[i] for i in order])
        out = [None] * len(texts)
        for i, s in zip(order, got):
            out[i] = s
        return out


def cap_rescore_set(pairs, lengths, cap):
    """V4: the pairs whose input is longer than `cap` tokens (pool order); only these change under the cap."""
    return [p for p in pairs if lengths[p] > cap]


def overlay(base, new):
    """A copy of `base` scores with `new` laid over it."""
    return {**base, **new}


def fixes_losses(base, arm):
    """(fixes, losses) vs the model's own V0, each a sorted list of question ids."""
    fixes = sorted(q for q in base if arm[q] and not base[q])
    losses = sorted(q for q in base if base[q] and not arm[q])
    return fixes, losses


class OnnxPairScorer:
    """V2 (gte): the card's formula on an onnxruntime session: tokenizer(pairs, padding, truncation,
    max_length) in batches, only the graph's own inputs fed, logits flattened to one float per pair."""

    def __init__(self, session, tokenizer, batch, max_length):
        self.sess, self.tok, self.batch, self.max_length = session, tokenizer, batch, max_length
        self.inputs = {i.name for i in session.get_inputs()}

    def __call__(self, query, texts):
        out = []
        for i in range(0, len(texts), self.batch):
            enc = self.tok([[query, t] for t in texts[i:i + self.batch]], padding=True, truncation=True,
                           return_tensors="np", max_length=self.max_length)
            feed = {k: v for k, v in enc.items() if k in self.inputs}
            out += [float(x) for x in self.sess.run(None, feed)[0].reshape(-1)]
        return out


RERANKERS = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/rerankers"  # round-1 gte path, import read only


def torch_gte(tok, model, batch, max_length, dtype):
    """gte on the round-1 torch path (rerankers/scoring.py GteScorer) with the model cast to `dtype`
    (V0, V1, V4: float32; V3: bfloat16). GteScorer returns `.float()` logits, so scores stay Python floats."""
    import sys
    import torch
    if RERANKERS not in sys.path:
        sys.path.insert(0, RERANKERS)
    from scoring import GteScorer
    return GteScorer(tok, model.to(getattr(torch, dtype)), batch, max_length)
