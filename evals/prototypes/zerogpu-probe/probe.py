"""Call loop: probe.py <jina|gte|qwen> <pass-tag> [--limit N]. Cold call first (sample question 1), then one warm call per
sampled question. Each call: ledger gate -> client.call_question -> score match -> flushed row in calls-<model>-<tag>.jsonl.
Run as `env -u HF_TOKEN python -I probe.py ...`; the saved login token is read by huggingface_hub, never printed."""
import json
import os
import sys

from gradio_client import Client
from huggingface_hub import get_token

from client import call_question
from ledger import Ledger
from match import compare

RUN = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/20261121-130126-p4-zerogpu"
SPACE = "shivamr021/p4-zerogpu-probe"
FIRST_GUESS_S = 20.0  # no call seen yet for a model: assume the full @spaces.GPU duration


def main(model, tag, limit=None):
    sample, reqs, ref = (json.load(open(f"{RUN}/{n}.json")) for n in ("sample", "requests", "reference"))
    questions = sample["qwen"] if model == "qwen" else sample["jina_gte"]
    questions = questions[:limit] if limit else questions
    ledger, out = Ledger(f"{RUN}/ledger.jsonl"), f"{RUN}/calls-{model}-{tag}.jsonl"
    space = Client(SPACE, token=get_token(), verbose=False)
    seen, plan = [], [("cold", questions[0])] + [("warm", q) for q in questions]
    for n, (kind, q) in enumerate(plan):
        expected = max(seen) if seen else FIRST_GUESS_S
        if not ledger.allows(expected):
            print(f"BLOCKED quota total={ledger.total:.1f} expected={expected:.1f}; stop before call {n}")
            return 3
        r = reqs[q]
        try:
            got = call_question(space, model, r["query"], r["send_ids"], r["texts"])
        except Exception as e:  # keep the text, never the token
            print(f"CALL-FAILED {model} {q}: {type(e).__name__}: {str(e)[:300]}")
            return 4
        seen.append(got.gpu_s)
        ledger.add(f"{model}-{tag}-{n}", model, got.gpu_s)
        m = compare(r["send_ids"], ref[model][q], got.scores)
        row = {"n": n, "kind": kind, "q": q, **got._asdict(), "same_top5": m.same_top5, "max_abs_diff": m.max_abs_diff,
               "ledger_total": ledger.total}
        with open(out, "a") as fh:
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        print(f"{kind} {q} e2e={got.e2e_s:.2f} gpu={got.gpu_s:.2f} grab={got.grab_s:.2f} top5={m.same_top5} "
              f"diff={m.max_abs_diff:.4g} total={ledger.total:.1f}", flush=True)
    return 0


if __name__ == "__main__":
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    sys.exit(main(sys.argv[1], sys.argv[2], lim))
