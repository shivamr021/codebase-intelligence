"""Setup, local only (no network): fix the sample, write requests and lab reference scores into the run folder.
  prepare.py RUN_DIR      -> sample.json, requests.json, reference.json, manifest.json"""
import hashlib
import json
import os
import sys
from collections import defaultdict

from sample import pick_sample

LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
RUNS = LAB + "/shared/data/runs"
SEED = 20261121
CACHES = {"jina": "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch/scores-70ee21e7ff95.jsonl",
          "gte": RUNS + "/20261121-082311-p4-lab-gte-6d/scores-gte-6d-4d192fe85064.jsonl",
          "qwen": RUNS + "/20261121-105529-p4-lab2-qwen-speed/canary/scores-qwen-A-canary-681c7f822ad3.jsonl"}
CANARY = LAB + "/qwen-r2/data/canary.json"  # owner exception: only this key


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_cache(path):
    with open(path) as fh:
        next(fh)
        rows = (json.loads(line) for line in fh)
        return {(r["q"], r["h"]): r["s"] for r in rows}


def main(run):
    pools, queries = defaultdict(list), {}
    with open(LAB + "/rerankers/data/pairs.jsonl") as fh:
        for line in fh:
            p = json.loads(line)
            pools[p["q"]].append(p)
            queries[p["q"]] = (p["part"], p["query"])
    lengths = json.load(open(LAB + "/rerankers/data/lengths-gte-6d.json"))["lengths"]
    caches = {m: load_cache(f) for m, f in CACHES.items()}
    dev = [q for q, (part, _) in queries.items() if part == "dev"]
    qlen = {q: sum(lengths[f"{q} {p['id']}"] for p in pools[q]) for q in dev}
    covered = lambda q: all((q, p["h"]) in caches[m] for p in pools[q] for m in ("jina", "gte"))  # noqa: E731
    got = pick_sample(qlen, SEED, usable=covered)
    canary = json.load(open(CANARY))["canary"]
    for q in canary:  # a canary pair missing from the Qwen cache is BRIEF-WRONG
        miss = [p["id"] for p in pools[q] if (q, p["h"]) not in caches["qwen"]]
        if miss:
            raise SystemExit(f"BRIEF-WRONG {CACHES['qwen']} observed={len(miss)} pairs of {q} missing")
    sample = {"seed": SEED, "banding": "120 dev questions sorted by (sum of gte token counts over the 50 pairs, id), "
              "10 equal bands of 12, seeded shuffle per band, first 2 usable", "jina_gte": got.questions,
              "swaps": got.swaps, "qwen": canary, "lengths": {q: qlen[q] for q in got.questions}}
    asked = sorted(set(got.questions) | set(canary))
    requests = {q: {"query": queries[q][1], "send_ids": [str(i) for i in range(len(pools[q]))],
                    "chunk_ids": [p["id"] for p in pools[q]], "texts": [p["text"] for p in pools[q]]} for q in asked}
    reference = {m: {q: [caches[m][(q, p["h"])] for p in pools[q]] for q in (canary if m == "qwen" else got.questions)}
                 for m in caches}
    for name, obj in (("sample", sample), ("requests", requests), ("reference", reference)):
        with open(os.path.join(run, name + ".json"), "w") as fh:
            json.dump(obj, fh, indent=1)
    print(json.dumps({"questions": len(got.questions), "swaps": got.swaps, "canary": canary,
                      "caches_sha256": {m: sha(f) for m, f in CACHES.items()}, "sample": got.questions}))


if __name__ == "__main__":
    main(sys.argv[1])
