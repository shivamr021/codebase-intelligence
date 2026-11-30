"""Driver for lane qf-p4-swap-22: gte and Qwen C on 22 fixed questions, one run each, against saved jina.

It holds no scorer. It runs rerankers/score.py and qwen-r2/run2.py unchanged, with separate folders for
the gate and the run, and judges with shared/retrieval.py span_hit.

  qf-p4-swap-22-run.py check                              every pin and the saved jina result; no model
  qf-p4-swap-22-run.py all --run NEW_DIR --start EPOCH    gates, both runs, result.json and result.md
  qf-p4-swap-22-run.py gates --run NEW_DIR --start EPOCH  gates only
"""
import argparse
import hashlib
import json
import math
import os
import signal
import subprocess
import sys
import time
import traceback
from collections import Counter

sys.dont_write_bytecode = True
L = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
sys.path.insert(0, L + "/shared")
import retrieval as T  # noqa: E402
from rerank import rerank_saved  # noqa: E402

PY = L + "/rerankers/.venv/bin/python"
R = "shared/data/runs/20261122-205222-p4-swap-index"
GTE_GATE = "shared/data/runs/20261121-082311-p4-lab-gte-6d/scores-gte-6d-4d192fe85064.jsonl"
QWEN_GATE = "shared/data/runs/20261121-105529-p4-lab2-qwen-speed/canary/scores-qwen-C-canary-355fb069669b.jsonl"
PINS = {
    f"{R}/freeze/manifest.json": "a42726f5c844c35caed516dfcb93600e2600aeb0901a4d2920174ad194b28fa0",
    f"{R}/freeze/fused.json": "0ecebc4e2347febd67e16cdf98d7d3175b9a3603623e4e37e74a718d8863024b",
    f"{R}/freeze/chunks.json": "09584f4f1f3ac26d09e0ac9e011806a218b910fb5636058668eb44cea9ac667d",
    f"{R}/freeze/questions.json": "146eb15d6458d057abada0c1700d4085978014a025b24376fedfbc0a8d1c1c18",
    f"{R}/run-1/jina.json": "a08be3f6ac0a14426d3e59410b41abae1f951f52f2a7af04574d834217ff1a93",
    f"{R}/run-1/cache.jsonl": "229e193055102a2cb50d517e683df30ad6bea5bb06dab7baa116113d4d9ef856",
    f"{R}/step-f.json": "77fd3d8d6c51fc9a8ce46d6276af8a6992c77e40f29aa29e470e0fc306379bea",
    f"{R}/close.json": "9e4fef4503a9b20a002c9c6a915dad803ff79fb924ec5d43898c68c97614dc3d",
    "shared/queries-r5.json": "c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5",
    "shared/retrieval.py": "f5d09745d27163f630bc59549c013295cc6b6574a55ea15a80e7e69bcfdd4795",
    "shared/rerank.py": "68a650e79e13de72c727020c2d38e5b7a3914be1d6759798c5f07696a9185920",
    "rerankers/score.py": "cc507c8be4c6b038372272890c7413346b7f9f6a8ab0b60ba5023fa4d93e9414",
    "rerankers/scoring.py": "5e47b4fea4f1d43610bd392d1488ab8f91b4e8c50368cbea7a56d065eedc9329",
    "rerankers/scorecache.py": "1fd904f3d07783d87168e250d2781a0fd02171a7ff22a15eb0acbe40f7a085ad",
    "rerankers/logs/download.json": "8f4f546dcd0e6c5f78d2dd207a79aae98bd57ea79f6153fd760d919604ec1738",
    "rerankers/data/pairs.jsonl": "9b96fa9391ac0c613b88fcec6c5b8de20a04c692424339f38b379c4a6fec5da8",
    "rerankers/data/lengths-qwen-6d.json": "9b93277eb98483f35f67e6f7ee338961b7602082bf011c7f4d81f06016593d9d",
    "qwen-r2/run2.py": "7ebfc8e9726318daff5796249c59635f57c91a8852cf0fe5cd70224c235c6c3c",
    "qwen-r2/r2model.py": "c70e99be6061b02a0487308fa89b3e74adc236989ea0db82e4132e651c38ff81",
    "qwen-r2/r2lib.py": "795433dc7081400cd11d98962268598c17609370935949b03059d5a6d79e4807",
    GTE_GATE: "189a297b96dc1b9b9c01a57baf4a6524a8f6235c08ba3440d39f0a8dd5dfc04e",
    QWEN_GATE: "cf563a9779c32f0ca0c37965603302559741822cde3cfbbcc49c569403a88c6e",
}
APP = "/home/anshu0312/worktrees/codebase-intelligence"
APP_HEAD = "85d985a596b2fa609691bdc9dcf36b8ea8fd67ab"
APP_FILES = {
    "core/ingestion/walker.py": "b8a6050eecae87fba12b002b3758feb229f77c1673db2c1769e45a2c0edd2b01",
    "core/ingestion/chunker.py": "dc97f62f948fb6ba9bcb22f369f82a252d62261c3e2833e4c268e1e0f6262b5f",
    "core/embeddings/vectors.py": "dc679bc8efc4cc5039197a888ad65c9e5481f1f47766b977c0fcb980895bebe8",
    "config.py": "1b29bc87b46514214e3f1bf05bda7ffa5eb8c18c8c856ca31596caee6de9850d",
}
GROUPS = {
    "class-change repair": "R4-python-12 R4-typescript-06 R5-javascript-05 R5-javascript-06 R5-python-03 R5-typescript-06",
    "other fixable miss": "R4-python-10 R4-python-11 R5-typescript-08 R4-python-15 R4-tsx-04 R4-tsx-07 R5-javascript-04",
    "pass broken before": "R4-typescript-05 R4-typescript-12 R4-typescript-19 R5-python-08 R5-typescript-04 R5-typescript-09",
    "narrow pass": "R4-javascript-17 R4-typescript-02 R5-typescript-03",
}
GROUP = {q: name for name, ids in GROUPS.items() for q in ids.split()}
IDS = list(GROUP)  # misses first, so a run cut by the clock still answers the main question
COMMON = {"batch": 4, "threads": 8, "dtype": "float32", "max_length": 8192,
          "runtime": {"torch": "2.9.1+cpu", "transformers": "4.57.6", "tokenizers": "0.22.2"}}
ARMS = {
    "gte": {"gate_q": "R4-python-01", "gate_file": GTE_GATE,
            "file": "scores-gte-6d-4d192fe85064.jsonl",
            "fixed": dict(COMMON, model="Alibaba-NLP/gte-reranker-modernbert-base", score="raw logit",
                          revision="f7481e6055501a30fb19d090657df9ec1f79ab2c",
                          weight_sha256="13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31")},
    "qwen": {"gate_q": "R4-javascript-09", "gate_file": QWEN_GATE,
             "file": "scores-qwen-C-355fb069669b.jsonl",
             "fixed": dict(COMMON, model="Qwen/Qwen3-Reranker-0.6B", variant="C", padding="left",
                           revision="e61197ed45024b0ed8a2d74b80b4d909f1255473",
                           weight_sha256="27cd75a405b9c1b46b59abfd88aaa209e6fed2a1972cde9b70e7659537c5e65b",
                           batch_order="length-sorted within the question",
                           instruction="Given a question about a codebase, retrieve the code that answers it")},
}
DEPTH, GATE_DIFF, JINA_120, BEFORE_CHANGE, NEEDED_FIXES = 50, 1e-4, 79, 85, 6
LIMIT_S, REPORT_S, NEED_KB, MEM_WAIT_S, MIN_STEP_S = 2400, 180, 20 * 1024 * 1024, 300, 10
MACHINE_S, OVER_S, GRACE_S = 60, 30, 10
TIMEOUT_CODES = (124, 137, -9)  # timeout: cut at the bound, or killed after -k
TASKSET = ["taskset", "-c", "0-7"]


class Blocked(Exception):
    """An input, pin or machine fact differs from the brief."""


class Stopped(BaseException):
    """A signal stops the whole run, so guarded() must not catch it."""


def need(ok, text):
    if not ok:
        raise Blocked(text)


def load(path):
    with open(os.path.join(L, path)) as fh:
        return json.load(fh)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def publish(path, text):
    """Write once: temp file, fsync, os.link."""
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.link(tmp, path)
    os.unlink(tmp)


def say(text):
    print(f"{text} ts={int(time.time())}", flush=True)


def check_pins():
    for rel, want in PINS.items():
        need(sha(os.path.join(L, rel)) == want, f"BRIEF-WRONG {rel} observed=changed")
    head = subprocess.run(["git", "--no-optional-locks", "-C", APP, "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    need(head == APP_HEAD, f"BRIEF-WRONG app HEAD observed={head}")
    for rel, want in APP_FILES.items():
        need(sha(os.path.join(APP, rel)) == want, f"BRIEF-WRONG app {rel} observed=changed")
    return {"files": PINS, "app_head": head, "app": APP_FILES, "driver": sha(os.path.abspath(__file__))}


def rows_of(path):
    """(settings, rows, torn): only whole lines count."""
    with open(path, "rb") as fh:
        lines = fh.readlines()
    whole = [x for x in lines if x.endswith(b"\n")]
    need(whole, f"empty score file {path}")
    return json.loads(whole[0])["settings"], [json.loads(x) for x in whole[1:]], len(lines) - len(whole)


def prepare():
    """Everything the run reads, checked against the saved jina run. No model."""
    need(len(IDS) == 22 and len(set(IDS)) == 22, "the list is not 22 different questions")
    doc = {q["id"]: q for q in load("shared/queries-r5.json")["queries"]}
    need(len(doc) == 120 and set(IDS) <= set(doc), "the 22 are not all in the 120")
    blind = {q["id"]: q for q in load(f"{R}/freeze/questions.json")}
    fused = load(f"{R}/freeze/fused.json")
    texts = {c["id"]: c["text"] for c in load(f"{R}/freeze/chunks.json")}
    jina, close = load(f"{R}/run-1/jina.json"), load(f"{R}/close.json")
    measured = load(f"{R}/step-f.json")["measured"]["questions"]
    cache = {}
    with open(os.path.join(L, R, "run-1/cache.jsonl")) as fh:
        cfg = json.loads(next(fh))["settings"]
        for line in fh:
            row = json.loads(line)
            cache[row["q"], row["id"]] = row["h"], row["s"]
    ctx = {"q": doc, "fused": fused, "texts": texts, "jina_rank": {}, "pairs": []}
    hits = 0
    for q, x in doc.items():
        need(len(fused[q]) == DEPTH and len({c["id"] for c in fused[q]}) == DEPTH, f"{q}: pool is not 50 pieces")
        need(blind[q]["question"] == x["question"], f"{q}: question text differs from the freeze")
        saved = jina["scores"][q]
        need(len(saved) == DEPTH, f"{q}: jina does not have 50 scores")
        order, rank = judge_one(ctx, q, saved)
        need(order == [c["id"] for c in jina["ranked"][q]], f"{q}: re-sort differs from saved jina")
        need(rank == measured[q]["jina"], f"{q}: jina rank {rank} differs from step f")
        need(int(T.in_top5(rank)) == jina["dev_hits"][q], f"{q}: hit differs from saved jina")
        ctx["jina_rank"][q] = rank
        hits += T.in_top5(rank)
    need(hits == JINA_120, f"jina has {hits} hits on the 120, not {JINA_120}")
    misses = {q for q in IDS if not T.in_top5(ctx["jina_rank"][q])}
    need(len(misses) == 13 and misses == set(IDS[:13]), "jina does not give 13 misses then 9 hits on the 22")
    need(set(close["fixable_all"]) == misses, "a fixable miss sits outside the 22, so fixes would not be exact")
    for q in IDS:
        pieces = [texts[c["id"]] for c in fused[q]]
        # the key of swap-rerun/index/engine.py:201-211: the whole list in pool order, id = position
        raw = json.dumps([cfg["model"], cfg["revision"], "rerank", "", doc[q]["question"], pieces])
        key = hashlib.sha256(raw.encode()).hexdigest()
        for i, (c, text, s) in enumerate(zip(fused[q], pieces, jina["scores"][q])):
            h = hashlib.sha256(text.encode()).hexdigest()
            need(cache.get((key, i)) == (h, s), f"{q} {c['id']}: text is not the one jina scored")
            ctx["pairs"].append({"q": q, "query": doc[q]["question"], "id": c["id"], "text": text, "h": h})
    need(len(ctx["pairs"]) == 1100, "not 1,100 pairs")
    return ctx


def judge_one(ctx, q, scores):
    """(ids best first, 1-based rank of the first strict hit in the 50)."""
    x = ctx["q"][q]
    best = rerank_saved([x], ctx["fused"], ctx["texts"], lambda *_: scores)[q]
    return [c["id"] for c in best], T.first_hit_rank(x, best, k=DEPTH, hit=T.span_hit)


def outcome(ctx, ranks, state):
    """`ranks` holds scored questions only. An unfinished model fails only when a fail is certain."""
    was = {q: T.in_top5(ctx["jina_rank"][q]) for q in IDS}
    lang = {q: ctx["q"][q]["language"] for q in IDS}
    fixes = [q for q in IDS if q in ranks and not was[q] and T.in_top5(ranks[q])]
    losses = [q for q in IDS if q in ranks and was[q] and not T.in_top5(ranks[q])]
    open_misses = [q for q in IDS if q not in ranks and not was[q]]
    possible = fixes + open_misses
    f, n = len(possible), len(losses)
    won, lost = Counter(lang[q] for q in possible), Counter(lang[q] for q in losses)
    p = T.sign_test(f, n)
    why = []
    if f < NEEDED_FIXES:
        why.append("under 6 fixes")
    if not (f > n and p < 0.05):
        why.append("sign test not met")
    if len(won) < 2:
        why.append("fixes in under 2 languages")
    if any(lost[x] > won[x] for x in lost):
        why.append("a language lost more than it won")
    done = state == "done" and len(ranks) == len(IDS)  # only a clean exit has checked facts
    best = JINA_120 + f - n
    return {"outcome": "fail" if why else "worth confirming" if done else "no outcome (unfinished)",
            "why": why, "scored_questions": len(ranks), "fixes": fixes, "losses_found": losses,
            "repair_fixes": sum(GROUP[q] == "class-change repair" for q in fixes),
            "other_fixes": sum(GROUP[q] == "other fixable miss" for q in fixes),
            "p_at_best": p, "best_possible_120": best, "can_beat_85": best > BEFORE_CHANGE,
            "can_beat_79": best > JINA_120}


def left(deadline):
    return int(deadline - time.time())


def scope(seconds, argv):
    return ["systemd-run", "--user", "--scope", "--quiet", "-p", "MemoryMax=16G", "-p", "MemorySwapMax=0",
            "timeout", "-k", "5", str(seconds), *TASKSET, *argv]


def machine(run):
    code = ("import json,os;p='/sys/fs/cgroup'+open('/proc/self/cgroup').read().strip().split('::',1)[1];"
            "print(json.dumps({'cpus':sorted(os.sched_getaffinity(0)),"
            "'memory_max':open(p+'/memory.max').read().strip(),'swap_max':open(p+'/memory.swap.max').read().strip()}))")
    got = subprocess.run(scope(20, [PY, "-B", "-c", code]), capture_output=True, text=True, timeout=MACHINE_S)
    need(got.returncode == 0, f"machine check exit {got.returncode}: {got.stderr.strip()[-300:]}")
    facts = json.loads(got.stdout.strip().splitlines()[-1])
    need(facts == {"cpus": list(range(8)), "memory_max": str(16 * 1024 ** 3), "swap_max": "0"},
         f"machine limits differ: {facts}")
    publish(os.path.join(run, "machine.json"), json.dumps(facts))
    return facts


def available_kb():
    with open("/proc/meminfo") as fh:
        return next(int(line.split()[1]) for line in fh if line.startswith("MemAvailable:"))


def command(arm, folder, pairs, select, order):
    if arm == "gte":
        cmd = [PY, "-B", L + "/rerankers/score.py", "score", "--arm", "gte-6d"]
        cmd += ["--select", select] if select else ["--pairs", pairs]
    else:
        cmd = [PY, "-B", L + "/qwen-r2/run2.py", "score", "--variant", "C", "--order", order]
        cmd += ["--pairs", pairs] if pairs else []
    cmd += ["--cache-dir", folder, "--threads", "8"]
    return cmd + (["--batch", "4"] if arm == "gte" else [])


def stop_child(child):
    """TERM lets timeout pass the stop on; after the grace its whole process group is killed."""
    child.terminate()
    try:
        child.wait(timeout=GRACE_S)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait()


def step(name, cmd, log, deadline):
    """One bounded heavy process. It never waits past the limit and never changes the batch."""
    began = time.time()
    while available_kb() < NEED_KB:
        if time.time() - began >= MEM_WAIT_S or left(deadline) <= MIN_STEP_S:
            publish(log + ".exit", "98\n")
            return {"state": "BLOCKED memory", "exit": 98, "seconds": round(time.time() - began, 1)}
        say(f"WAITING-MEM {name} avail_mb={available_kb() // 1024}")
        time.sleep(15)
    seconds = left(deadline)
    if seconds <= MIN_STEP_S:
        publish(log + ".exit", "99\n")
        return {"state": "NOT RUN time limit", "exit": 99, "seconds": 0}
    env = dict(os.environ, OMP_NUM_THREADS="8", MKL_NUM_THREADS="8", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               PYTHONDONTWRITEBYTECODE="1", TOKENIZERS_PARALLELISM="false", R7_LOG=log)
    full = scope(seconds, cmd)
    say(f"START {name} bound_s={seconds}")
    began, hung = time.monotonic(), False
    with open(log, "x") as out:
        # its own session, so child.pid is the process group of everything the step starts
        child = subprocess.Popen(full, stdout=out, stderr=subprocess.STDOUT, env=env, cwd=os.path.dirname(log),
                                 start_new_session=True)
        try:
            while child.poll() is None:
                spare = began + seconds + OVER_S - time.monotonic()
                if spare <= 0:
                    hung = True
                    break
                try:
                    child.wait(timeout=min(30, spare))
                except subprocess.TimeoutExpired:
                    say(f"PROGRESS {name} elapsed_s={int(time.monotonic() - began)}")
        finally:
            if child.poll() is None:
                stop_child(child)
    code, took = child.returncode, time.monotonic() - began
    publish(log + ".exit", f"{code}\n")
    if hung:
        state = f"BLOCKED hung {OVER_S} s past its bound, exit {code}"
    elif code == 0:
        state = "done"
    elif took >= seconds and code in TIMEOUT_CODES:
        state = "NOT RUN time limit"
    else:
        state = f"BLOCKED exit {code}"
    say(f"END {name} exit={code} state={state}")
    return {"state": state, "exit": code, "seconds": round(took, 1), "command": full}


def read_scores(arm, folder, pairs, want_settings):
    """{question: 50 scores in pool order}. A question without all 50 scores is NOT RUN."""
    path = os.path.join(folder, ARMS[arm]["file"])
    settings, rows, torn = rows_of(path)
    need(settings == want_settings, f"{arm}: settings differ from the saved run")
    wanted = {(p["q"], p["id"]): p["h"] for p in pairs}
    got = {}
    for r in rows:
        key = (r["q"], r["id"])
        need(key in wanted and key not in got and r["h"] == wanted[key], f"{arm}: unexpected score row {key}")
        need(math.isfinite(r["s"]), f"{arm}: score is not a finite number {key}")
        got[key] = r["s"]
    by_q = {}
    for p in pairs:
        by_q.setdefault(p["q"], []).append(got.get((p["q"], p["id"])))
    whole = {q: s for q, s in by_q.items() if None not in s}
    for q, s in whole.items():
        need(len(set(s)) > 1, f"{arm} {q}: all 50 scores are equal")
    return whole, len(got), torn


def facts_of(folder):
    names = [n for n in os.listdir(folder) if ".facts-" in n and n.endswith(".json")]
    need(len(names) == 1, f"{folder}: {len(names)} facts files")
    with open(os.path.join(folder, names[0])) as fh:
        facts = json.load(fh)
    need(facts["network_calls"] == 0, f"{folder}: network calls {facts['network']}")
    return {k: facts[k] for k in ("scored_now", "load_s", "score_s", "peak_rss_mb", "network_calls")}


def gate(arm, run, deadline):
    spec = ARMS[arm]
    settings, saved, _ = rows_of(os.path.join(L, spec["gate_file"]))
    for key, value in spec["fixed"].items():
        need(settings.get(key) == value, f"{arm}: fixed {key} differs from the saved settings")
    q = spec["gate_q"]
    pairs = []
    with open(L + "/rerankers/data/pairs.jsonl") as fh:
        for line in fh:
            p = json.loads(line)
            if p["q"] == q:
                pairs.append(p)
    want = {r["id"]: r for r in saved if r["q"] == q}
    need(len(pairs) == DEPTH and set(want) == {p["id"] for p in pairs}, f"{arm}: gate question is not 50 pairs")
    need(all(want[p["id"]]["h"] == p["h"] for p in pairs), f"{arm}: gate text differs from the saved run")
    folder = os.path.join(run, f"gate-{arm}")
    os.mkdir(folder)
    select, order = None, None
    if arm == "gte":
        select = os.path.join(folder, "select.jsonl")
        publish(select, "".join(json.dumps([q, p["id"]]) + "\n" for p in pairs))
    else:
        order = os.path.join(folder, "order.json")
        publish(order, json.dumps([q]))
    res = step(f"gate-{arm}", command(arm, folder, None, select, order), os.path.join(folder, "step.log"), deadline)
    if res["state"] != "done":
        return res
    whole, count, _ = read_scores(arm, folder, pairs, settings)
    need(count == DEPTH and q in whole, f"{arm}: gate scored {count} of 50")
    diff = max(abs(s - want[p["id"]]["s"]) for p, s in zip(pairs, whole[q]))
    res.update(facts_of(folder), max_diff=diff, settings=settings)
    if diff > GATE_DIFF:
        res["state"] = f"BLOCKED gate diff {diff:.3g}"
    say(f"GATE {arm} max_diff={diff:.3g} state={res['state']}")
    return res


def score(arm, run, ctx, gated, deadline):
    folder = os.path.join(run, f"run-{arm}")
    os.mkdir(folder)
    res = step(f"run-{arm}", command(arm, folder, os.path.join(run, "pairs.jsonl"), None,
                                     os.path.join(run, "order.json")), os.path.join(folder, "step.log"), deadline)
    if res["exit"] != 0:
        os.rename(folder, folder + ".crash")
        folder += ".crash"
    ranks = {}
    if os.path.exists(os.path.join(folder, ARMS[arm]["file"])):
        whole, res["scores"], res["torn_lines"] = read_scores(arm, folder, ctx["pairs"], gated["settings"])
        if res["exit"] == 0:
            res.update(facts_of(folder))
            need(res["scores"] == 1100 and len(whole) == 22, f"{arm}: exit 0 with {res['scores']} of 1,100 scores")
        if res["state"] in ("done", "NOT RUN time limit"):
            ranks = {q: judge_one(ctx, q, whole[q])[1] for q in IDS if q in whole}
    return res, ranks


def table(result, ctx):
    show = lambda v: "none" if v is None else str(v)  # noqa: E731
    out = ["| model | state | scored | repair fixes (of 6) | other fixes (of 7) | losses found | best possible on 120 "
           "| can beat 85 | can beat 79 | outcome |", "|---|---|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        m = result["models"][arm]
        j = m.get("judged")
        if j:
            out.append(f"| {arm} | {m['state']} | {j['scored_questions']}/22 | {j['repair_fixes']} | {j['other_fixes']} "
                       f"| {len(j['losses_found'])} | {j['best_possible_120']} (limit) | {'yes' if j['can_beat_85'] else 'no'} "
                       f"| {'yes' if j['can_beat_79'] else 'no'} | {j['outcome']} |")
        else:
            scored = "not judged" if "unjudged" in m or ("run" in m and m["state"].startswith("BLOCKED") and m["state"] != "BLOCKED memory") else "0/22"
            out.append(f"| {arm} | {m['state']} | {scored} | - | - | - | - | - | - | none |")
    out += ["", "| question | group | language | jina rank | gte rank | Qwen rank |", "|---|---|---|---|---|---|"]
    for q in IDS:
        cells = []
        for a in ARMS:
            m = result["models"][a]
            cells.append(show(m["ranks"][q]) if q in m["ranks"] else "NOT JUDGED" if "unjudged" in m or ("run" in m and m["state"].startswith("BLOCKED") and m["state"] != "BLOCKED memory") else "NOT RUN")
        out.append(f"| {q} | {GROUP[q]} | {ctx['q'][q]['language']} | {show(ctx['jina_rank'][q])} | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def guarded(arm, fn):
    """A failure blocks that model only."""
    try:
        return fn()
    except Exception as exc:
        say(f"BLOCKED {arm}: {exc}")
        return {"state": f"BLOCKED {exc}", "exit": None, "trace": traceback.format_exc()[-1500:]}


def drive(run, start, gates_only=False):
    deadline = start + LIMIT_S - REPORT_S
    began = time.time()
    need(0 <= began - start < LIMIT_S - REPORT_S, f"--start {start} is not inside the 40 minutes")
    pins = check_pins()
    ctx = prepare()
    publish(os.path.join(run, "pairs.jsonl"), "".join(json.dumps(p) + "\n" for p in ctx["pairs"]))
    publish(os.path.join(run, "order.json"), json.dumps(IDS))
    result = {"pins_before": pins, "machine": machine(run), "start": start, "deadline": deadline,
              "jina_on_22": {"hits": 9, "misses": 13}, "jina_on_120": JINA_120, "models": {}}
    gates = {arm: guarded(arm, lambda arm=arm: gate(arm, run, deadline)) for arm in ARMS}
    for arm in ARMS:
        row = {"state": gates[arm]["state"], "gate": gates[arm], "ranks": {}}
        if gates[arm]["state"] == "done" and gates_only:
            row["state"] = "gate passed"
        elif gates[arm]["state"] == "done":
            got = guarded(arm, lambda arm=arm: score(arm, run, ctx, gates[arm], deadline))
            res, row["ranks"] = got if isinstance(got, tuple) else (got, {})
            row.update(state=res["state"], run=res)
            if row["ranks"]:
                row["judged"] = outcome(ctx, row["ranks"], row["state"])
        result["models"][arm] = row
    try:
        result["pins_after"] = check_pins()
        need(result["pins_after"] == pins, "pins moved during the run")
    except Exception as exc:
        result["pins_error"] = str(exc)
        for row in result["models"].values():
            row["unjudged"] = {"state": row["state"], "ranks": row["ranks"], "judged": row.pop("judged", None)}
            row.update(state=f"BLOCKED pins changed during the run: {exc}", ranks={})
    result["minutes_from_lane_start"] = round((time.time() - start) / 60, 1)
    publish(os.path.join(run, "result.json"), json.dumps(result, indent=1))
    publish(os.path.join(run, "result.md"), table(result, ctx))
    return 0 if all(m["state"] in ("done", "gate passed") for m in result["models"].values()) else 1


def catch_signals():
    """TERM and INT stop the run; HUP too, unless it is already ignored. A second signal changes nothing."""
    caught = [signal.SIGTERM, signal.SIGINT]
    if signal.getsignal(signal.SIGHUP) != signal.SIG_IGN:
        caught.append(signal.SIGHUP)

    def stop(number, _frame):
        for s in caught:
            signal.signal(s, signal.SIG_IGN)
        raise Stopped(f"stopped by {signal.Signals(number).name}")

    for s in caught:
        signal.signal(s, stop)
    return caught


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("check", "all", "gates"))
    ap.add_argument("--run")
    ap.add_argument("--start", type=int)
    a = ap.parse_args()
    if a.what == "check":
        try:
            check_pins()
            ctx = prepare()
        except Exception as exc:
            print(f"CHECK FAIL {exc}")
            return 2
        print(f"CHECK OK pairs={len(ctx['pairs'])} jina_on_22=9 hits, 13 misses jina_on_120={JINA_120}")
        return 0
    if not a.run or a.start is None:
        ap.error("--run and --start are required")
    run = os.path.abspath(a.run)
    os.makedirs(run)  # a new folder each time: no resume, no mixed rows
    publish(os.path.join(run, "driver.pid"), f"{os.getpid()}\n")
    code = 2
    caught = catch_signals()
    try:
        code = drive(run, a.start, a.what == "gates")
    except (Exception, Stopped) as exc:
        publish(os.path.join(run, "blocked.txt"), traceback.format_exc())
        say(f"BLOCKED {exc}")
    finally:
        for s in caught:
            signal.signal(s, signal.SIG_IGN)
        publish(os.path.join(run, "driver.exit"), f"{code}\n")
        say(f"DRIVER exit={code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
