"""Timing marks (round-2 common CPU rules): NOISY when two timings differ by more than 1.15x."""
import os
NOISY_RATIO = 1.15


def ratio_marks(t1, t2):
    """(slower / faster, marks); NOISY only when the ratio is over 1.15."""
    ratio = max(t1, t2) / min(t1, t2)
    return ratio, (["NOISY"] if ratio > NOISY_RATIO else [])


VOID_PRESSURE = 5.0  # scope cpu.pressure `some avg10` at the end; over 5 -> VOID-LOAD


def pressure_marks(text):
    """(`some avg10`, marks) from a cgroup cpu.pressure file."""
    some = next(line for line in text.splitlines() if line.startswith("some "))
    avg10 = float(dict(f.split("=") for f in some.split()[1:])["avg10"])
    return avg10, (["VOID-LOAD"] if avg10 > VOID_PRESSURE else [])


class Refused(RuntimeError):
    """A timed step without proof that it holds the shared timing lock."""


def require_lock(locks_text, dev, inode, ancestors):
    """The pid in `ancestors` (self first) that holds a FLOCK WRITE lock on (dev, inode) per /proc/locks
    text; else Refused. /proc/locks prints the device as hex major:minor."""
    want = f"{os.major(dev):02x}:{os.minor(dev):02x}:{inode}"
    for line in locks_text.splitlines():
        f = line.split()
        if len(f) >= 6 and f[1] == "FLOCK" and f[3] == "WRITE" and f[5] == want and int(f[4]) in ancestors:
            return int(f[4])
    raise Refused(f"timing lock {want} not held by {ancestors}")


PIECES = 50  # pieces reranked per question


def speed_row(m1, m2, pieces=PIECES):
    """Two timed manifests of one variant and layout -> s/query (50 pieces), ratio, marks, peak RSS."""
    sq = [m["score_s"] / m["pairs"] * pieces for m in (m1, m2)]
    ratio, noisy = ratio_marks(*sq)
    marks = sorted(set(m1["marks"]) | set(m2["marks"]) | set(noisy))
    return {"s_per_query": sq, "ratio": ratio, "marks": marks, "peak_rss_mb": max(m1["peak_rss_mb"], m2["peak_rss_mb"])}


TIMED_CPUS = set(range(0, 8)) | set(range(16, 24))  # big-cache half: the only CPUs whose load matters
BUSY_MAX = 10.0  # percent at start; over -> wait, then VOID-LOAD


def _cpu_times(text, cpus):
    out = {}
    for line in text.splitlines():
        f = line.split()
        if f and f[0].startswith("cpu") and f[0] != "cpu" and int(f[0][3:]) in cpus:
            v = [int(x) for x in f[1:9]]  # user nice system idle iowait irq softirq steal
            out[int(f[0][3:])] = (sum(v), v[3] + v[4])
    return out


def busy_percent(stat_a, stat_b, cpus=TIMED_CPUS):
    """Busy percent of `cpus` between two /proc/stat reads (idle and iowait count as not busy)."""
    a, b = _cpu_times(stat_a, cpus), _cpu_times(stat_b, cpus)
    total = sum(b[c][0] - a[c][0] for c in a)
    idle = sum(b[c][1] - a[c][1] for c in a)
    return 100.0 * (total - idle) / total if total else 0.0


def mount_dev(mountinfo_text, path):
    """The device (os.makedev) of the mount holding `path`: the longest mount point that is `path` or a
    parent folder of it. /proc/locks prints this device, which on btrfs differs from os.stat().st_dev."""
    best = None
    for line in mountinfo_text.splitlines():
        f = line.split()
        point = f[4]
        if path == point or path.startswith(point.rstrip("/") + "/"):
            if best is None or len(point) > len(best[0]):
                best = (point, f[2])
    major, minor = best[1].split(":")
    return os.makedev(int(major), int(minor))


def cpu_set(text):
    """'0-7,16' -> {0..7, 16}."""
    out = set()
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out |= set(range(int(lo), int(hi or lo) + 1))
    return out


def require_cpus(asked, status_text):
    """The process's Cpus_allowed_list (from /proc/self/status) when it equals the asked set; else Refused
    (systemd-run --user AllowedCPUs is silently ignored on this machine: logs/cpuset-evidence.txt)."""
    allowed = status_text.split("Cpus_allowed_list:")[1].split()[0]
    if cpu_set(allowed) != cpu_set(asked):
        raise Refused(f"CPUs {allowed} != asked {asked}")
    return allowed
