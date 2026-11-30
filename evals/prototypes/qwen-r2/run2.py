"""Lane qf-p4-lab2-qwen heavy steps (P4/rerankers/.venv as is, offline). Round-1 code imported read only.
  run2.py score --variant V --order FILE --cache-dir D --threads N [--select FILE] [--label L] [--band FILE]
  run2.py bench --variant V --questions q1,q2 --threads N --out JSON [--band FILE]
  run2.py gate1                      (A vs the round-1 trial scores, 50 seeded pairs, 1e-4)
Variants (brief): A round-1 path; B yes/no rows at the last real token; C B + length-sorted batches;
D C + bf16; E C + shared question prefix (KV cache); F D + fp32 rescore near ranks 5-6; G D + E."""
import argparse
import json
import os
import random
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RR = os.path.join(os.path.dirname(HERE), "rerankers")
sys.path.insert(0, HERE)
sys.path.insert(1, RR)
import score as R1  # noqa: E402  round-1 driver: settings, pins, network guard, pid + PROGRESS lines
from r2lib import Cache, band, fingerprint, rescore_set  # noqa: E402

VARIANTS = {"B": dict(sort=False, bf16=False, share=False, net=False),
            "C": dict(sort=True, bf16=False, share=False, net=False),
            "D": dict(sort=True, bf16=True, share=False, net=False),
            "E": dict(sort=True, bf16=False, share=True, net=False),
            "F": dict(sort=True, bf16=True, share=False, net=True),
            "G": dict(sort=True, bf16=True, share=True, net=False)}
BATCH = 4
TRIAL = os.path.join(os.path.dirname(HERE), "shared", "data", "runs", "20261121-134921-p4-lab-trial-lab",
                     "scores-qwen-6d-trial-681c7f822ad3.jsonl")


def settings(v, threads, band=None):
    """A: the round-1 settings as is (same fingerprint). B-G: one key per change, F with its drift band."""
    st = R1.settings("qwen-6d", threads, BATCH)
    if v == "A":
        return st
    s = VARIANTS[v]
    return dict(st, variant=v, dtype="bfloat16" if s["bf16"] else "float32",
                head="no and yes rows at the last real token",
                batch_order="length-sorted within the question" if s["sort"] else "pool order",
                padding="right, after the shared prefix KV cache" if s["share"] else "left",
                fp32_net=band if s["net"] else None)


def length_edges():
    """Band edges: the 9 decile cuts of all 10,000 pairs' Qwen input lengths (round-1 lengths file)."""
    with open(os.path.join(RR, "data", "lengths-qwen-6d.json")) as fh:
        v = sorted(json.load(fh)["lengths"].values())
    return [v[len(v) * p // 10] for p in range(1, 10)]


class Variant:
    def __init__(self, v, threads, band=None):
        self.v, self.band, self.rescored = v, band, 0
        if v == "A":  # round-1 path as is: sha256 check, fp32 load, QwenScorer (scoring.py:49-87)
            self.r1 = R1.load_scorer("qwen-6d", threads, BATCH)
            return
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        import scoring
        from r2model import Scorer
        pin = R1.PINS[R1.MODEL["qwen-6d"]]
        got = R1.sha_file(os.path.join(pin["path"], "model.safetensors"))
        if got != pin["weights"]["model.safetensors"]:
            raise SystemExit(f"weight sha256 {got} != pinned {pin['weights']['model.safetensors']}")
        tok = AutoTokenizer.from_pretrained(pin["path"], local_files_only=True, padding_side="left")
        self.r1 = scoring.QwenScorer(tok, None, BATCH)  # card prefix, suffix, yes/no ids; no model
        s, pad = VARIANTS[v], tok.pad_token_id
        self.edges = length_edges()

        def load(dtype):
            return AutoModelForCausalLM.from_pretrained(pin["path"], local_files_only=True, torch_dtype=dtype).eval()
        m32 = load(torch.float32) if (not s["bf16"] or s["net"]) else None
        main = load(torch.bfloat16) if s["bf16"] else m32
        self.main = Scorer(main, self.r1.yes, self.r1.no, BATCH, sort=s["sort"], share=s["share"], pad_id=pad)
        self.fp32 = Scorer(m32, self.r1.yes, self.r1.no, BATCH, sort=True, pad_id=pad) if s["net"] else None

    def encode(self, query, texts):
        """Card template, as round-1 scoring.py:63-66: prefix + truncated formatted pair + suffix."""
        r1 = self.r1
        import scoring
        enc = r1.tok([scoring.qwen_text(query, t, r1.instruction) for t in texts], padding=False,
                     truncation="longest_first", return_attention_mask=False,
                     max_length=r1.max_length - len(r1.prefix) - len(r1.suffix))
        return [r1.prefix + ids + r1.suffix for ids in enc["input_ids"]]

    def __call__(self, query, texts):
        if self.v == "A":
            return self.r1(query, texts)
        ids = self.encode(query, texts)
        out = self.main(ids)
        if self.fp32 is not None:  # F: redo in fp32 every piece whose bf16 score can cross the rank-5 line
            top = max(self.band.values())
            drift = {i: self.band.get(str(band(len(x), self.edges)), top) for i, x in enumerate(ids)}
            sel = rescore_set(list(range(len(ids))), dict(enumerate(out)), drift)
            for i, s in zip(sel, self.fp32([ids[i] for i in sel])):
                out[i] = s
            self.rescored += len(sel)
        return out


PAIRS = os.path.join(RR, "data", "pairs.jsonl")


def read_pairs(qids=None, select=None):
    keep = None
    if select:
        with open(select) as fh:
            keep = {tuple(json.loads(line)) for line in fh}
    by_q = {}
    with open(PAIRS) as fh:  # streamed
        for line in fh:
            p = json.loads(line)
            if (qids is None or p["q"] in qids) and (keep is None or (p["q"], p["id"]) in keep):
                by_q.setdefault(p["q"], []).append(p)
    return by_q


def own_pressure():
    """`some avg10` of this process's own cgroup (the systemd-run scope)."""
    with open("/proc/self/cgroup") as fh:
        path = fh.read().strip().split("::", 1)[1]
    with open(f"/sys/fs/cgroup{path}/cpu.pressure") as fh:
        return float(fh.readline().split()[1].split("=")[1]), path


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def load_band(path):
    if not path:
        return None
    with open(path) as fh:
        return json.load(fh)["band"]


def cmd_score(a):
    bd = load_band(a.band)
    st = settings(a.variant, a.threads, bd)
    st = dict(st, run=a.run) if a.run != 1 else st  # run 2: rerankers/evaluate.py:51 drops only "run"
    os.makedirs(a.cache_dir, exist_ok=True)
    name = f"scores-qwen-{a.variant}{'-' + a.label if a.label else ''}-{fingerprint(st)[:12]}.jsonl"
    cache = Cache(os.path.join(a.cache_dir, name), st)
    with open(a.order) as fh:
        order = json.load(fh)
    by_q = read_pairs(set(order), a.select)
    left = {q: [p for p in by_q.get(q, []) if (q, p["id"]) not in cache.scores] for q in order}
    total = sum(map(len, left.values()))
    print(f"cache {cache.path}: {len(cache.scores)} cached ({cache.foreign} foreign lines), {total} to score", flush=True)
    t0 = time.time()
    scorer = Variant(a.variant, a.threads, bd)
    load_s, done, t1, per_q = time.time() - t0, 0, time.time(), {}
    R1.progress(done=0, total=total)
    for q in order:
        ps = left[q]
        if not ps:
            continue
        t = time.time()
        for p, s in zip(ps, scorer(ps[0]["query"], [p["text"] for p in ps])):
            cache.add(q, p["id"], p["h"], s)
        done += len(ps)
        per_q[q] = round(time.time() - t, 3)
        print(f"TIME q={q} pairs={len(ps)} s={per_q[q]}", flush=True)
        R1.progress(done=done, total=total)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    facts = {"settings": st, "variant": a.variant, "scored_now": done, "load_s": round(load_s, 2),
             "score_s": round(time.time() - t1, 2), "per_question_s": per_q, "peak_rss_mb": peak,
             "network_calls": len(R1.CALLS), "network": R1.CALLS, "select": a.select, "order": a.order,
             "f_rescored": getattr(scorer, "rescored", 0), "cache": cache.path,
             "affinity": sorted(os.sched_getaffinity(0))}
    write_json(cache.path + f".facts-{int(t1)}.json", facts)
    print(f"PEAK rss_mb={peak}\nNETWORK calls={len(R1.CALLS)}\nDONE scored={done} s={facts['score_s']}", flush=True)


def cmd_bench(a):
    """One timed step: load (untimed), warm up on 4 pieces (untimed), then time the whole questions."""
    bd = load_band(a.band)
    qs = a.questions.split(",")
    by_q = read_pairs(set(qs))
    scorer = Variant(a.variant, a.threads, bd)
    warm = by_q[qs[0]][:4]
    scorer(warm[0]["query"], [p["text"] for p in warm])
    scorer.rescored = 0
    t, per_q, scores = time.time(), {}, {}
    for q in qs:
        tq = time.time()
        for p, s in zip(by_q[q], scorer(by_q[q][0]["query"], [p["text"] for p in by_q[q]])):
            scores[f"{q} {p['id']}"] = s
        per_q[q] = round(time.time() - tq, 3)
    secs = time.time() - t
    pressure, cg = own_pressure()
    out = {"variant": a.variant, "threads": a.threads, "questions": qs, "pairs": len(scores), "seconds": round(secs, 3),
           "s_per_query": round(secs / len(qs), 3), "per_question_s": per_q, "f_rescored": scorer.rescored,
           "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
           "scope_cpu_pressure_some_avg10": pressure, "cgroup": cg, "network_calls": len(R1.CALLS),
           "affinity": sorted(os.sched_getaffinity(0)),
           "env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "ONEDNN_MAX_CPU_ISA", "MKL_ENABLE_INSTRUCTIONS",
                                                  "ATEN_CPU_CAPABILITY")},
           "settings": settings(a.variant, a.threads, bd), "scores": scores}
    write_json(a.out, out)
    print(f"BENCH {a.variant} threads={a.threads} s_per_query={out['s_per_query']} pressure={pressure} "
          f"peak_rss_mb={out['peak_rss_mb']}", flush=True)


def cmd_gate1(a):
    with open(TRIAL) as fh:
        head = json.loads(fh.readline())
        rows = [json.loads(line) for line in fh if line.endswith("\n")]
    mine = settings("A", 8)
    print(f"gate1: trial settings == variant A settings: {head['settings'] == mine}; fp {fingerprint(mine)[:12]}")
    pick = sorted(random.Random(20261121).sample(range(len(rows)), 50))
    sel = [rows[i] for i in pick]
    by_q = read_pairs({r["q"] for r in sel})
    text = {(q, p["id"]): p for q, ps in by_q.items() for p in ps}
    scorer, diffs, groups = Variant("A", 8), [], {}
    for r in sel:  # grouped by question in trial file order, batch 4, as the trial ran
        groups.setdefault(r["q"], []).append(r)
    for q, rs in groups.items():
        got = scorer(text[(q, rs[0]["id"])]["query"], [text[(q, r["id"])]["text"] for r in rs])
        diffs += [abs(g - r["s"]) for g, r in zip(got, rs)]
    ok = head["settings"] == mine and len(diffs) == 50 and max(diffs) <= 1e-4
    print(f"gate1: {len(diffs)} pairs over {len(groups)} questions, max abs diff {max(diffs):.3g}; "
          f"network_calls {len(R1.CALLS)}\nGATE1 {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("score", "bench", "gate1"))
    ap.add_argument("--variant", choices=("A",) + tuple(VARIANTS), default="A")
    ap.add_argument("--order")
    ap.add_argument("--questions")
    ap.add_argument("--cache-dir")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--select")
    ap.add_argument("--label", default="")
    ap.add_argument("--band")
    ap.add_argument("--out")
    ap.add_argument("--run", type=int, default=1)
    ap.add_argument("--pairs", help="another pairs file (G-B and F2 secondary needs)")
    a = ap.parse_args()
    PAIRS = a.pairs or PAIRS
    R1.no_network()
    import torch
    torch.set_num_threads(a.threads)
    if a.what == "gate1":
        sys.exit(cmd_gate1(a))
    R1.lane_start()
    cmd_score(a) if a.what == "score" else cmd_bench(a)
