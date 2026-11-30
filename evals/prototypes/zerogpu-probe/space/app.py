"""P4 ZeroGPU probe Space: jina / gte / Qwen rerankers behind one /rerank call (fp32, lab batch 4).
Score formulas and input text copied from P4/rerankers/scoring.py (gte, Qwen) and the jina card (raw logit)."""
import time

import spaces
import gradio as gr
import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoModelForSequenceClassification, AutoTokenizer

from app_core import serve

BATCH = 4
REV = {"jina": ("jinaai/jina-reranker-v2-base-multilingual", "9cfeff2df7d40d1b78e75e5e9cebec92a99813c9"),
       "gte": ("Alibaba-NLP/gte-reranker-modernbert-base", "f7481e6055501a30fb19d090657df9ec1f79ab2c"),
       "qwen": ("Qwen/Qwen3-Reranker-0.6B", "e61197ed45024b0ed8a2d74b80b4d909f1255473")}
QWEN_INSTRUCTION = "Given a question about a codebase, retrieve the code that answers it"
QWEN_PREFIX = ("<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the "
               "Instruct provided. Note that the answer can only be \"yes\" or \"no\".<|im_end|>\n<|im_start|>user\n")
QWEN_SUFFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def to_cuda(enc):
    return {k: v.to("cuda") for k, v in enc.items()}


def make_logit_scorer(name, max_length, truncation, **model_kw):
    repo, rev = REV[name]
    tok = AutoTokenizer.from_pretrained(repo, revision=rev, trust_remote_code=model_kw.get("trust_remote_code", False))
    if name == "jina":
        config = AutoConfig.from_pretrained(repo, revision=rev, trust_remote_code=True)
        if hasattr(config, "use_flash_attn"):
            config.use_flash_attn = False
        model_kw["config"] = config
    model = AutoModelForSequenceClassification.from_pretrained(repo, revision=rev, torch_dtype=torch.float32, **model_kw)
    model = model.eval().to("cuda")

    def score(query, texts):
        out = []
        for i in range(0, len(texts), BATCH):
            pairs = [[query, t] for t in texts[i:i + BATCH]]
            enc = tok(pairs, padding=True, truncation=truncation, return_tensors="pt", max_length=max_length)
            with torch.no_grad():
                out += model(**to_cuda(enc), return_dict=True).logits.view(-1).float().tolist()
        return out
    return score


def make_qwen_scorer():
    repo, rev = REV["qwen"]
    tok = AutoTokenizer.from_pretrained(repo, revision=rev, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(repo, revision=rev, torch_dtype=torch.float32).eval().to("cuda")
    prefix = tok.encode(QWEN_PREFIX, add_special_tokens=False)
    suffix = tok.encode(QWEN_SUFFIX, add_special_tokens=False)
    yes, no = tok.convert_tokens_to_ids("yes"), tok.convert_tokens_to_ids("no")
    max_length = 8192

    def score(query, texts):
        out = []
        for i in range(0, len(texts), BATCH):
            pairs = ["<Instruct>: {}\n<Query>: {}\n<Document>: {}".format(QWEN_INSTRUCTION, query, t)
                     for t in texts[i:i + BATCH]]
            enc = tok(pairs, padding=False, truncation="longest_first", return_attention_mask=False,
                      max_length=max_length - len(prefix) - len(suffix))
            enc["input_ids"] = [prefix + ids + suffix for ids in enc["input_ids"]]
            enc = tok.pad(enc, padding=True, return_tensors="pt", max_length=max_length)
            with torch.no_grad():
                last = model(**to_cuda(enc)).logits[:, -1, :]
            pair = torch.stack([last[:, no], last[:, yes]], dim=1)
            out += torch.nn.functional.log_softmax(pair, dim=1)[:, 1].exp().tolist()
        return out
    return score


SCORERS = {"jina": make_logit_scorer("jina", 1024, "only_second", trust_remote_code=True),
           "gte": make_logit_scorer("gte", 8192, True),
           "qwen": make_qwen_scorer()}


@spaces.GPU(duration=20)
def gpu_rerank(model, query, ids, texts, entered_at):
    return serve(SCORERS, model, query, ids, texts, entered_at)  # first line inside the GPU function


def rerank(model, query, ids, texts):
    """Plain handler (outside @spaces.GPU): its entry time starts the GPU grab wait."""
    return gpu_rerank(model, query, ids, texts, time.time())


def info():
    import transformers
    return {"torch": torch.__version__, "transformers": transformers.__version__,
            "revisions": {k: v[1] for k, v in REV.items()}}


with gr.Blocks() as demo:
    gr.Markdown("P4 ZeroGPU probe")
    m, q, i, t, o = gr.Textbox(), gr.Textbox(), gr.JSON(), gr.JSON(), gr.JSON()
    gr.Button("rerank").click(rerank, [m, q, i, t], o, api_name="rerank")
    gr.Button("info").click(info, None, o, api_name="info")

demo.queue().launch()
