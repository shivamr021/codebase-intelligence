"""Lane qf-p4-lab2-qwen Qwen3 scoring paths B-F (lane .venv, torch CPU). Every path scores token id
lists built by the card's template (encode) and returns P(yes) over [no, yes] at the last real token."""
import copy

import torch


def yes_prob(h, w_no, w_yes):
    """Card compute_logits on hidden states h (n, d): only the no and yes rows of the head, then
    log_softmax over [no, yes] and exp of the yes column, in fp32."""
    pair = torch.stack([h.float() @ w_no.float(), h.float() @ w_yes.float()], dim=1)
    return torch.nn.functional.log_softmax(pair, dim=1)[:, 1].exp().tolist()


def last_real(h, mask):
    """h (b, t, d) at each row's last position whose mask is 1 (works for left and right padding)."""
    t = mask.shape[1]
    idx = t - 1 - torch.flip(mask, dims=[1]).argmax(dim=1)
    return h[torch.arange(h.shape[0]), idx]


def pad(seqs, side, pad_id):
    width = max(map(len, seqs))
    ids, mask = [], []
    for s in seqs:
        fill = [pad_id] * (width - len(s))
        ids.append(fill + s if side == "left" else s + fill)
        mask.append([0] * len(fill) + [1] * len(s) if side == "left" else [1] * len(s) + [0] * len(fill))
    return torch.tensor(ids), torch.tensor(mask)


class Scorer:
    """Paths B-E on one question's id lists. B: the yes/no rows at the last real token only.
    sort (C): batches follow input length within the question. share (E): the question's common
    token prefix runs once and its KV cache is reused for every piece."""

    def __init__(self, model, yes, no, batch=4, sort=False, share=False, pad_id=0):
        self.model, self.batch, self.sort, self.share, self.pad_id = model, batch, sort, share, pad_id
        w = model.lm_head.weight
        self.w_no, self.w_yes = w[no].detach().float(), w[yes].detach().float()

    def __call__(self, ids):
        n = len(ids)
        order = sorted(range(n), key=lambda i: (len(ids[i]), i)) if self.sort else list(range(n))
        out = [None] * n
        p = common_prefix_len(ids) if self.share else 0
        with torch.no_grad():
            if p:  # E: instruction + question once; pieces right-padded after it, positions continue at p
                past = self.model.model(input_ids=torch.tensor([ids[0][:p]]), use_cache=True).past_key_values
            for k in range(0, n, self.batch):
                chunk = order[k:k + self.batch]
                input_ids, mask = pad([ids[i][p:] for i in chunk], "right" if p else "left", self.pad_id)
                if p:
                    cache = copy.deepcopy(past)
                    cache.batch_repeat_interleave(len(chunk))
                    full = torch.cat([torch.ones(len(chunk), p, dtype=mask.dtype), mask], dim=1)
                    h = self.model.model(input_ids=input_ids, attention_mask=full, past_key_values=cache,
                                         use_cache=True).last_hidden_state
                else:
                    h = self.model.model(input_ids=input_ids, attention_mask=mask, use_cache=False).last_hidden_state
                for i, s in zip(chunk, yes_prob(last_real(h, mask), self.w_no, self.w_yes)):
                    out[i] = s
        return out


def common_prefix_len(ids):
    """Longest token prefix every piece of the question shares, at most the shortest length - 1."""
    p, cap = 0, min(map(len, ids)) - 1
    while p < cap and all(s[p] == ids[0][p] for s in ids):
        p += 1
    return p
