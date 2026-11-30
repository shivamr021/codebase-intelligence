"""Lane qf-p4-lab-swap scorers (lane .venv, torch CPU fp32): (query, texts) -> scores.
gte: the card's transformers formula, the raw logit (cards/Alibaba-NLP--gte-reranker-modernbert-base.md:69).
Qwen3: the card's yes/no formula and prompt (cards/Qwen--Qwen3-Reranker-0.6B.md:110-149)."""


def yes_scores(logits, yes_id, no_id):
    """Card compute_logits: last position, log_softmax over [no, yes], exp of the yes column."""
    import torch
    last = logits[:, -1, :]
    pair = torch.stack([last[:, no_id], last[:, yes_id]], dim=1)
    return torch.nn.functional.log_softmax(pair, dim=1)[:, 1].exp().tolist()


QWEN_INSTRUCTION = "Given a question about a codebase, retrieve the code that answers it"  # brief, fixed
QWEN_PREFIX = ("<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the "
               "Instruct provided. Note that the answer can only be \"yes\" or \"no\".<|im_end|>\n<|im_start|>user\n")
QWEN_SUFFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def qwen_text(query, doc, instruction=QWEN_INSTRUCTION):
    """Card format_instruction."""
    return "<Instruct>: {instruction}\n<Query>: {query}\n<Document>: {doc}".format(
        instruction=instruction, query=query, doc=doc)


MAX_LENGTH = 8192  # both cards: the model's own max input length


class GteScorer:
    """Card transformers path: tokenizer(pairs, padding, truncation, max_length), logits.view(-1)."""

    def __init__(self, tokenizer, model, batch, max_length=MAX_LENGTH):
        self.tok, self.model, self.batch, self.max_length = tokenizer, model, batch, max_length

    def __call__(self, query, texts):
        import torch
        out = []
        for i in range(0, len(texts), self.batch):
            pairs = [[query, t] for t in texts[i:i + self.batch]]
            with torch.no_grad():
                enc = self.tok(pairs, padding=True, truncation=True, return_tensors="pt", max_length=self.max_length)
                out += self.model(**enc, return_dict=True).logits.view(-1).float().tolist()
        return out

    def length(self, query, text):
        return len(self.tok(query, text)["input_ids"])


class QwenScorer:
    """Card transformers path: format_instruction, truncate to max_length - prefix - suffix, prefix +
    ids + suffix, left pad, yes/no at the last position."""

    def __init__(self, tokenizer, model, batch, max_length=MAX_LENGTH, instruction=QWEN_INSTRUCTION):
        self.tok, self.model, self.batch, self.max_length, self.instruction = tokenizer, model, batch, max_length, instruction
        self.prefix = tokenizer.encode(QWEN_PREFIX, add_special_tokens=False)
        self.suffix = tokenizer.encode(QWEN_SUFFIX, add_special_tokens=False)
        self.yes, self.no = tokenizer.convert_tokens_to_ids("yes"), tokenizer.convert_tokens_to_ids("no")

    def __call__(self, query, texts):
        import torch
        out = []
        for i in range(0, len(texts), self.batch):
            pairs = [qwen_text(query, t, self.instruction) for t in texts[i:i + self.batch]]
            enc = self.tok(pairs, padding=False, truncation="longest_first", return_attention_mask=False,
                           max_length=self.max_length - len(self.prefix) - len(self.suffix))
            enc["input_ids"] = [self.prefix + ids + self.suffix for ids in enc["input_ids"]]
            enc = self.tok.pad(enc, padding=True, return_tensors="pt", max_length=self.max_length)
            with torch.no_grad():
                out += yes_scores(self.model(**enc).logits, self.yes, self.no)
        return out

    def length(self, query, text):
        return len(self.prefix) + len(self.tok(qwen_text(query, text, self.instruction))["input_ids"]) + len(self.suffix)


def load(arm, path, threads, batch):
    """The arm's scorer from local files only, fp32 CPU, `threads` torch threads."""
    import torch
    from transformers import AutoModelForCausalLM, AutoModelForSequenceClassification, AutoTokenizer
    torch.set_num_threads(threads)
    if arm == "gte-6d":
        tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
        model = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True, torch_dtype=torch.float32)
        return GteScorer(tok, model.eval(), batch)
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True, torch_dtype=torch.float32)
    return QwenScorer(tok, model.eval(), batch)
