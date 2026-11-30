"""P4 Semble prototype: index each repo with Semble defaults and search the 200 questions.

Runs in semble/.venv through run.sh (memory cap, offline, thread count). One index per repo,
each question searches only its own repo's index (as shared/retrieval.py:955-968).

  run.py full  --threads N --log L                 all 200 questions -> out/results-<fp12>.jsonl
  run.py trial --threads N --log L [--out F] [--drill-sleep S]
                                                   largest repo + seeded 10% of questions
"""
import argparse
import hashlib
import importlib.metadata as md
import json
import os
import random
import resource
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
SHARED = os.path.join(P4, "shared")
DATA = os.path.join(SHARED, "data")
OUT = os.path.join(HERE, "out")
REPOS = ("requests", "flask", "chartjs", "zod", "excalidraw")  # R4_REPOS order
PINS = {"requests": "3c7baaa05ab4", "flask": "49943b5a9441", "chartjs": "56682e54a082bc7a83d4e3c04f779ef0e0021a4f",
        "zod": "e32e08836e451e26f53f5ff6efe4fb92b07a47ad", "excalidraw": "894589f39979ef567c46962f32f4cf6ab8b1f926"}
QUESTION_FILES = ("queries-r5.json", "queries-r6-heldout.json", "queries-r7-github.json")
SEMBLE_COMMIT = "a1ba6c18a4b0a58a3d1a15217d64bc92678d1d9d"
MODEL = "minishlab/potion-code-16M-v2"
MODEL_REVISION = "e9d2a44ca6a05ac6685f3b23709ea57eb7352d5b"
MODEL_SHA256 = "75cf7a6c2171b230ad19b1e7d8e0b1aee86da5a02af8e7cacedd9921d227623c"  # model.safetensors
TOP_K = (5, 10)
TRIAL_SEED = 20261123
MEM_NEED_KB = 16 * 1024 * 1024
NETWORK_CALLS = []


class BriefWrong(SystemExit):
    pass


def no_network():
    """Record and refuse every socket connect or name lookup (as shared/retrieval.py:241)."""
    def hook(event, args):
        if event in ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname"):
            NETWORK_CALLS.append(f"{event} {args[1] if event == 'socket.connect' else args[0]}")
            raise OSError(f"network refused in a measured run: {event}")
    sys.addaudithook(hook)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def model_file():
    hub = os.path.join(os.environ["HF_HOME"], "hub", "models--minishlab--potion-code-16M-v2", "snapshots", MODEL_REVISION)
    return os.path.join(hub, "model.safetensors")


def settings(threads):
    pkgs = {d.metadata["Name"].lower(): d.version for d in md.distributions()}
    s = {"semble_commit": SEMBLE_COMMIT, "semble_version": pkgs.get("semble"), "model": MODEL,
         "model_revision": MODEL_REVISION, "model_sha256": MODEL_SHA256, "top_k": list(TOP_K), "threads": threads,
         "python": sys.version.split()[0], "packages": dict(sorted(pkgs.items())),
         "semble_defaults": {"content": "code", "alpha": None, "rerank": None, "chunk_chars": 750,
                             "max_file_bytes": int(os.environ.get("SEMBLE_MAX_FILE_BYTES", 1_000_000)),
                             "index_workers": int(os.environ.get("SEMBLE_INDEX_WORKERS", 0))}}
    s["fp"] = hashlib.sha256(json.dumps(s, sort_keys=True).encode()).hexdigest()
    s["fp12"] = s["fp"][:12]
    return s


# --------------------------------------------------------------------------- restart-safe file
def load_done(path, header, log):
    """{qid: row} already written for this fingerprint. Torn LAST line dropped (file truncated);
    a bad middle line stops the run."""
    if not os.path.exists(path):
        return {}
    with open(path, "rb") as fh:
        raw = fh.read()
    lines = raw.split(b"\n")
    tail = lines.pop()  # b"" when the file ends with a newline
    good_end, rows = 0, {}
    parsed = []
    for i, ln in enumerate(lines, start=1):
        try:
            parsed.append((i, json.loads(ln)))
        except ValueError:
            if i == len(lines) and not tail:
                parsed.append((i, None))
            else:
                raise BriefWrong(f"BRIEF-WRONG results torn at line {i}")
    if tail:  # no newline at the end: torn last line
        log(f"TORN-LAST-LINE dropped line {len(lines) + 1} ({len(tail)} bytes)")
    if parsed and parsed[-1][1] is None:  # last line ends with a newline but is not JSON
        log(f"TORN-LAST-LINE dropped line {parsed[-1][0]} (bad JSON)")
        parsed.pop()
    if not parsed:
        good_end = 0
    else:
        good_end = sum(len(ln) + 1 for ln in lines[:parsed[-1][0]])
    if parsed:
        if parsed[0][1].get("fp") != header["fp"]:
            raise BriefWrong(f"BRIEF-WRONG {path} has another fingerprint")
        for _, r in parsed[1:]:
            rows[r["id"]] = r
    if good_end != len(raw):
        with open(path, "r+b") as fh:
            fh.truncate(good_end)
            fh.flush()
            os.fsync(fh.fileno())
    return rows


def append(fh, obj):
    fh.write(json.dumps(obj, sort_keys=True) + "\n")
    fh.flush()
    os.fsync(fh.fileno())


def write_state(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


# --------------------------------------------------------------------------- liveness
class Life:
    def __init__(self, log_path):
        self.fh = open(log_path, "a", buffering=1)
        self.phase, self.done, self.total = "load", 0, 0
        stat = open(f"/proc/{os.getpid()}/stat").read().rsplit(")", 1)[1].split()
        tmp = log_path + ".pid.tmp"
        with open(tmp, "w") as fh:
            fh.write(f"{os.getpid()} {stat[19]}\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, log_path + ".pid")
        threading.Thread(target=self._beat, daemon=True).start()

    def log(self, msg):
        self.fh.write(msg + "\n")

    def tick(self):
        if self.phase == "load":
            self.log(f"PROGRESS phase=load ts={int(time.time())}")
        elif self.phase == "search":
            self.log(f"PROGRESS done={self.done} total={self.total} ts={int(time.time())}")

    def _beat(self):
        while True:
            time.sleep(30)
            self.tick()


def mem_available_kb():
    with open("/proc/meminfo") as fh:
        for ln in fh:
            if ln.startswith("MemAvailable:"):
                return int(ln.split()[1])
    return 0


def wait_memory(life):
    """True when MemAvailable >= 16 GB; re-read every 60 s for up to 30 min."""
    t0 = time.time()
    while True:
        avail = mem_available_kb()
        if avail >= MEM_NEED_KB:
            return True
        if time.time() - t0 > 1800:
            return False
        prev = life.phase
        life.phase = "wait"
        life.log(f"WAITING-MEM avail_mb={avail // 1024} ts={int(time.time())}")
        time.sleep(60)
        life.phase = prev


# --------------------------------------------------------------------------- questions
def load_questions():
    out = []
    for fname in QUESTION_FILES:
        with open(os.path.join(SHARED, fname)) as fh:
            for q in json.load(fh)["queries"]:
                out.append({"id": q["id"], "repo": q["repo"], "question": q["question"]})
    if len(out) != 200:
        raise BriefWrong(f"BRIEF-WRONG {len(out)} questions, not 200")
    return out


def check_pin(repo):
    head = subprocess.check_output(["git", "-C", os.path.join(DATA, repo), "rev-parse", "HEAD"], text=True).strip()
    if not head.startswith(PINS[repo]):
        raise BriefWrong(f"BRIEF-WRONG {repo} HEAD {head} is not its pin {PINS[repo]}")
    return head


def largest_repo():
    counts = {r: len(subprocess.check_output(["git", "-C", os.path.join(DATA, r), "ls-files"], text=True).splitlines())
              for r in REPOS}
    return max(counts, key=counts.get), counts


def piece(repo, r):
    c = r.chunk
    return {"repo": repo, "file": c.file_path, "start_line": c.start_line, "end_line": c.end_line,
            "chars": len(c.content), "score": round(float(r.score), 6)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("full", "trial"))
    ap.add_argument("--threads", type=int, required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--out")
    ap.add_argument("--drill-sleep", type=float, default=0.0)
    a = ap.parse_args()
    life = Life(a.log)
    no_network()
    t_start = time.time()
    s = settings(a.threads)
    if sha256_file(model_file()) != MODEL_SHA256:
        raise BriefWrong("BRIEF-WRONG model file is not the pinned one")
    qs = load_questions()
    if a.mode == "trial":
        big, counts = largest_repo()
        repos = [big]
        picked = sorted(random.Random(TRIAL_SEED).sample(range(len(qs)), len(qs) // 10))
        qs = [dict(qs[i], repo=big) for i in picked]  # timing only: all searched in the largest repo
        path = a.out or os.path.join(OUT, f"trial-{s['fp12']}.jsonl")
        s["trial"] = {"repo": big, "file_counts": counts, "seed": TRIAL_SEED, "questions": [q["id"] for q in qs]}
    else:
        repos = list(REPOS)
        path = a.out or os.path.join(OUT, f"results-{s['fp12']}.jsonl")
    life.log(f"START mode={a.mode} fp12={s['fp12']} out={path}")
    done = load_done(path, s, life.log)
    life.log(f"RESUME already={len(done)}")
    new = not os.path.exists(path) or os.path.getsize(path) == 0
    fh = open(path, "a")
    if new:
        append(fh, dict(s, kind="header"))
    from semble import SembleIndex
    life.total, life.done = len(qs), sum(1 for q in qs if q["id"] in done)
    state_path = os.path.join(OUT, f"{'trial' if a.mode == 'trial' else 'state'}-{s['fp12']}-procs.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    for repo in repos:
        todo = [q for q in qs if q["repo"] == repo and q["id"] not in done]
        if not todo:
            continue
        head = check_pin(repo)
        if not wait_memory(life):
            for q in todo:
                append(fh, {"id": q["id"], "fp": s["fp"], "repo": repo, "not_run": "memory"})
            continue
        life.phase = "load"
        life.tick()
        t0 = time.time()
        index = SembleIndex.from_path(os.path.join(DATA, repo))
        t_index = time.time() - t0
        files = sorted(index._file_mapping)
        state[repo] = {"head": head, "index_seconds": round(t_index, 2), "files": len(files),
                       "chunks": len(index.chunks), "indexed_files": files}
        write_state(state_path, state)
        life.phase = "search"
        life.tick()
        for q in todo:
            t1 = time.time()
            top5 = [piece(repo, r) for r in index.search(q["question"], top_k=5)]
            top10 = [piece(repo, r) for r in index.search(q["question"], top_k=10)]
            append(fh, {"id": q["id"], "fp": s["fp"], "repo": repo, "top5": top5, "results": top10,
                        "seconds": round(time.time() - t1, 4)})
            life.done += 1
            life.tick()
            if a.drill_sleep:
                time.sleep(a.drill_sleep)
        del index  # free before the next repo
        import gc
        gc.collect()
    fh.close()
    peak_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    state["_proc"] = state.get("_proc", []) + [{"log": os.path.basename(a.log), "peak_rss_mb": round(peak_mb, 1),
                                                 "seconds": round(time.time() - t_start, 2),
                                                 "network_calls": len(NETWORK_CALLS), "threads": a.threads}]
    write_state(state_path, state)
    life.log(f"END peak_rss_mb={peak_mb:.1f} network_calls={len(NETWORK_CALLS)} {NETWORK_CALLS[:3]}")
    if NETWORK_CALLS:
        raise SystemExit(f"network calls in a measured run: {NETWORK_CALLS}")


if __name__ == "__main__":
    try:
        main()
    except BriefWrong as e:
        print(e, file=sys.stderr)
        sys.exit(3)
