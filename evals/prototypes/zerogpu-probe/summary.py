"""Read calls-<model>-<tag>.jsonl + ledger.jsonl from the run folder and print the report tables (markdown)."""
import glob
import json
import os
import re
import sys

from client import summarize

RUN = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/20261121-130126-p4-zerogpu"
N = {"jina": 20, "gte": 20, "qwen": 6}


def rows(model, tag):
    path = f"{RUN}/calls-{model}-{tag}.jsonl"
    return [json.loads(line) for line in open(path)] if os.path.exists(path) else []


def floor_s():
    """Median of every no-GPU /info round trip in noop-*.out (the fixed network + Gradio cost per call)."""
    vals = [float(v) for p in glob.glob(f"{RUN}/noop-*.out") for v in re.findall(r"(\d\.\d+)(?= |$)", open(p).read().split(";")[0].split(":", 1)[1])]
    return summarize(vals)["median"]


def f(d):
    return f"{d['median']:.2f}/{d['p90']:.2f}/{d['max']:.2f}"


def main():
    tags = sys.argv[1:] or ["p1", "p2"]
    print("| Model | Pass (hour IST) | n | Cold e2e (in-fn) | Warm e2e med/p90/max | In-function med/p90/max | Overhead med/p90/max "
          "| Queue share med | Rank-5 | Max abs diff | p90<=3.0 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    p90 = {}
    for m in N:
        for tag in tags:
            r = rows(m, tag)
            if not r:
                continue
            warm = [x for x in r if x["kind"] == "warm"]
            cold = next((x for x in r if x["kind"] == "cold"), None)
            e2e, gpu, over = (summarize([x[k] for x in warm]) for k in ("e2e_s", "gpu_s", "overhead_s"))
            share = [x["queue_share"] for x in warm if x["queue_share"] is not None]
            hours = sorted({x["hour_ist"] for x in r})
            match = sum(x["same_top5"] for x in warm)
            p90[(m, tag)] = e2e["p90"]
            cold_txt = f"{cold['e2e_s']:.2f} ({cold['gpu_s']:.2f})" if cold and tag == tags[0] else "n/a (Space awake)"
            print(f"| {m} | {tag} ({','.join(map(str, hours))}) | {len(warm)} | {cold_txt} | {f(e2e)} | {f(gpu)} | {f(over)} | "
                  f"{summarize(share)['median'] if share else float('nan'):.2f} ({len(share)}/{len(warm)} seen) | {match}/{len(warm)} | {max(x['max_abs_diff'] for x in warm):.2e} | "
                  f"{'yes' if e2e['p90'] <= 3.0 else 'NO'} |")
    floor = floor_s()
    print(f"\nNo-GPU round-trip floor (median of noop-*.out): {floor:.3f} s")
    print()
    print("| Model | Part | median/p90/max s (all warm calls, all passes) |\n|---|---|---|")
    for m in N:
        warm = [x for t in tags for x in rows(m, t) if x["kind"] == "warm"]
        if not warm:
            continue
        unknown = sum(x["gradio_wait_s"] is None for x in warm)
        parts = {"(a) gradio queue wait": "gradio_wait_s", "(b) GPU grab wait": "grab_s", "(c) in-function": "gpu_s", "(d) rest": "rest_s"}
        for name, key in parts.items():
            vals = [x[key] for x in warm if x[key] is not None]
            print(f"| {m} | {name} | {f(summarize(vals)) + f' (n={len(vals)})' if vals else 'unknown (n=0)'} |")
        beyond = [x["e2e_s"] - floor - x["grab_s"] - x["gpu_s"] for x in warm]
        print(f"| {m} | (e) beyond floor = e2e - floor - grab - in-function | {f(summarize(beyond))} |")
        print(f"| {m} | split unknown (PROCESSING never seen) | {unknown} of {len(warm)} calls |")
    print()
    for m in N:
        if (m, "p1") in p90 and (m, "p2") in p90:
            hi, lo = max(p90[(m, "p1")], p90[(m, "p2")]), min(p90[(m, "p1")], p90[(m, "p2")])
            print(f"p90 ratio {m}: {hi / lo:.3f} {'NOISY' if hi / lo > 1.15 else 'ok'}")
    led = [json.loads(line) for line in open(f"{RUN}/ledger.jsonl")]
    print(f"\nledger: {len(led)} calls, cumulative in-function {led[-1]['cum']:.2f} s of 240 s cap")
    for m in N:
        s = [x["s"] for x in led if x["model"] == m]
        print(f"  {m}: {len(s)} calls, {sum(s):.2f} s, mean {sum(s) / len(s):.3f} s per call")
        if m in ("jina", "gte", "qwen"):
            warm_gpu = [x["gpu_s"] for t in tags for x in rows(m, t) if x["kind"] == "warm"]
            mean = sum(warm_gpu) / len(warm_gpu)
            print(f"  PROJECTION {m}: 300 s / {mean:.3f} s mean warm in-function = {300 / mean:.0f} questions per day per free account")


main()
