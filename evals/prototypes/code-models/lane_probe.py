"""Is a heavy lane alive? Usage: lane_probe.py <log> --window 60

Reads <log>, <log>.pid (`<pid> <starttime>`, field 22 of /proc/<pid>/stat) and <log>.exit twice,
`window` seconds apart, and prints one line `<VERDICT> <evidence>`. VERDICT is one of
EXITED rc=<n>, RUNNING, WAITING-MEM, STALLED, DEAD, UNKNOWN. RUNNING needs a live pid with the same
start time and a larger `done`; a `phase=load` line counts as alive for 10 min.
"""
import os
import re
import sys
import time

LOAD_GRACE = 600  # s: a model load may print nothing but phase=load lines this long


def proc_start(pid):
    """Start time (field 22 of /proc/<pid>/stat) of a live pid, else None."""
    try:
        with open(f"/proc/{pid}/stat") as fh:
            rest = fh.read().rsplit(")", 1)[1].split()
    except (OSError, IndexError):
        return None
    return int(rest[19])  # rest[0] is field 3


def _last(pattern, text):
    found = re.findall(pattern, text)
    return found[-1] if found else None


def read(log, start_of=proc_start, now=None):
    """One look at the lane: what its files say and whether its pid is the one that wrote them."""
    snap = {"now": time.time() if now is None else now, "exit": None, "pid": None, "start": None, "alive": False}
    if os.path.exists(log + ".exit"):
        with open(log + ".exit") as fh:
            snap["exit"] = fh.read().strip()
    if os.path.exists(log + ".pid"):
        with open(log + ".pid") as fh:
            pid, start = fh.read().split()
        snap.update(pid=int(pid), start=int(start))
        snap["alive"] = start_of(int(pid)) == int(start)
    text = open(log).read() if os.path.exists(log) else ""
    done = _last(r"PROGRESS done=(\d+) total=\d+ ts=\d+", text)
    snap["done"] = int(done) if done is not None else None
    wait = _last(r"WAITING-MEM avail_mb=\d+ ts=(\d+)", text)
    snap["waiting_ts"] = int(wait) if wait is not None else None
    loads = re.findall(r"PROGRESS phase=load ts=(\d+)", text)
    snap["load_since"] = int(loads[0]) if loads and done is None else None
    return snap


def verdict(first, second=None):
    """(VERDICT, evidence) from two reads."""
    if second is None:
        return "UNKNOWN", f"one read only (done {first['done']}); two reads a window apart are needed"
    if second["exit"] is not None:
        return f"EXITED rc={second['exit']}", "exit file present"
    if second["pid"] is None:
        return "UNKNOWN", "no pid file"
    if not (first["alive"] and second["alive"]):
        return "DEAD", f"pid {second['pid']} gone or its start time is not {second['start']}; no exit file"
    if second["load_since"] is not None and second["now"] - second["load_since"] <= LOAD_GRACE:
        return "RUNNING", f"pid {second['pid']} loading since ts={second['load_since']}"
    if (second["done"] or 0) > (first["done"] or 0):
        return "RUNNING", f"pid {second['pid']} done {first['done']}->{second['done']}"
    if second["waiting_ts"] is not None and second["waiting_ts"] > first["now"]:
        return "WAITING-MEM", f"pid {second['pid']} WAITING-MEM ts={second['waiting_ts']} after read 1"
    return "STALLED", f"pid {second['pid']} done {first['done']}->{second['done']}"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--window", type=int, default=60)
    a = ap.parse_args(argv)
    first = read(a.log)
    time.sleep(a.window)
    v, why = verdict(first, read(a.log))
    print(f"{v} {why}")


if __name__ == "__main__":
    main(sys.argv[1:])
