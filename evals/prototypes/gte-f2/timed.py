"""One timed step (stdlib only): flock, busy check of the timed CPU set, pinned scope run, manifest line.
  timed.py <label> <AllowedCPUs> <threads> <out.jsonl> -- <python> speed.py time --threads N
CPU rules: qf-p4-lab2-common.md "CPU rules". Busy over 10% of 0-7,16-23 -> wait 60 s, up to 20 min, then run and mark VOID-LOAD."""
import fcntl
import json
import os
import subprocess
import sys
import time

LOCK = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lab-timing.lock"
TIMED_SET = [*range(0, 8), *range(16, 24)]


def stat():
    out = {}
    for line in open("/proc/stat"):
        if line.startswith("cpu") and line[3].isdigit():
            f = line.split()
            v = list(map(int, f[1:9]))
            out[int(f[0][3:])] = (sum(v), v[3] + v[4])  # total, idle+iowait
    return out


def busy_pct():
    a = stat()
    time.sleep(5)
    b = stat()
    tot = sum(b[c][0] - a[c][0] for c in TIMED_SET)
    idle = sum(b[c][1] - a[c][1] for c in TIMED_SET)
    return round(100 * (tot - idle) / max(tot, 1), 1)


def main():
    label, cpus, threads, out = sys.argv[1:5]
    cmd = sys.argv[sys.argv.index("--") + 1:]
    t_wait = time.time()
    with open(LOCK, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        wait_min = round((time.time() - t_wait) / 60, 2)
        first = busy = busy_pct()
        waited = 0
        while busy > 10 and waited < 20:
            time.sleep(60)
            waited += 1
            busy = busy_pct()
        void_start = busy > 10
        unit = f"gtef2-timed-{int(time.time())}"
        mem = open("/proc/meminfo").read()
        env = dict(os.environ, OMP_NUM_THREADS=threads, MKL_NUM_THREADS=threads, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                   PYTHONDONTWRITEBYTECODE="1", TOKENIZERS_PARALLELISM="false")
        r = subprocess.run(["systemd-run", "--user", "--scope", "--quiet", f"--unit={unit}", "-p", f"AllowedCPUs={cpus}", "-p", "MemoryMax=8G",
                            "-p", "MemorySwapMax=0", *cmd], capture_output=True, text=True, env=env)
    res = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {"error": r.stderr[-500:]}
    pr = res.get("scope_cpu_pressure_some_avg10")
    res.update(label=label, cpus=cpus, lock_wait_min=wait_min, busy_pct_first_read=first, busy_pct_at_start=busy, waited_min=waited,
               mem_available_kb=int([l for l in mem.splitlines() if l.startswith("MemAvailable")][0].split()[1]), exit=r.returncode,
               void_load=bool(void_start or (pr is not None and pr > 5)), ts=int(time.time()))
    with open(out, "a") as fh:
        fh.write(json.dumps(res) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(json.dumps(res))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
