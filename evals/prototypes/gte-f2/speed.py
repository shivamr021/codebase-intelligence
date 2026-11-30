"""Speed row (lane rerankers/.venv, offline). Imports rerankers/score.py + scoring.py read only.
  speed.py sample              -> data/speed-sample.jsonl: 10 seeded questions; 10 length bands (deciles of input tokens over their F2 pairs) x PER_BAND pairs
  speed.py time --threads N    -> one JSON line: seconds scoring the sample question by question (batch 4), s/pair, s/query (x50), peak RSS,
                                  and the scope's own cpu.pressure (read before exit)"""
import argparse
import json
import os
import random
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rerankers"))
import score  # noqa: E402
import scoring  # noqa: E402

PER_BAND, SEED, BANDS, QUESTIONS = 10, 20261121, 10, 10
ALL, SAMPLE = os.path.join(HERE, "data", "all-pairs.jsonl"), os.path.join(HERE, "data", "speed-sample.jsonl")


def sample():
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(score.PINS[score.MODEL["gte-6d"]]["path"], local_files_only=True)
    s = scoring.GteScorer(tok, None, 1)
    rows = [json.loads(line) for line in open(ALL)]
    qids = sorted({r["q"] for r in rows})
    pick = set(random.Random(SEED).sample(qids, QUESTIONS))  # few questions, so a question's pairs batch as in the full run
    rows = [r for r in rows if r["q"] in pick]
    lens = [s.length(r["query"], r["text"]) for r in rows]
    order = sorted(range(len(rows)), key=lambda i: (lens[i], i))
    rng, out = random.Random(SEED), []
    for b in range(BANDS):
        band = order[b * len(order) // BANDS:(b + 1) * len(order) // BANDS]
        out += [dict(rows[i], tokens=lens[i], band=b) for i in rng.sample(band, PER_BAND)]
    out.sort(key=lambda r: (r["q"], r["band"]))  # grouped by question, as the full run batches
    with open(SAMPLE, "w") as fh:
        for r in out:
            fh.write(json.dumps(r) + "\n")
    print(f"sample: {len(out)} pairs, {len({r['q'] for r in out})} questions, tokens {min(r['tokens'] for r in out)}..{max(r['tokens'] for r in out)}")


def pressure():
    cg = open("/proc/self/cgroup").read().strip().split("::")[-1]
    for line in open(f"/sys/fs/cgroup{cg}/cpu.pressure"):
        if line.startswith("some"):
            return float(dict(kv.split("=") for kv in line.split()[1:])["avg10"]), cg
    return None, cg


def timed(threads):
    score.no_network()
    scorer = score.load_scorer("gte-6d", threads, 4)
    rows = [json.loads(line) for line in open(SAMPLE)]
    by_q = {}
    for r in rows:
        by_q.setdefault(r["q"], []).append(r)
    t0 = time.time()
    for ps in by_q.values():
        scorer(ps[0]["query"], [p["text"] for p in ps])
    secs = time.time() - t0
    p, cg = pressure()
    print(json.dumps({"threads": threads, "pairs": len(rows), "questions": len(by_q), "seconds": round(secs, 2),
                      "s_per_pair": round(secs / len(rows), 4), "s_per_query_50": round(secs / len(rows) * 50, 2),
                      "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
                      "scope_cpu_pressure_some_avg10": p, "cgroup": cg, "network_calls": len(score.CALLS)}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("sample", "time"))
    ap.add_argument("--threads", type=int, default=8)
    a = ap.parse_args()
    sample() if a.what == "sample" else timed(a.threads)
