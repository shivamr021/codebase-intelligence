"""Score-cache reader for the lane (Run safety 1-2): header carries `fp` of the settings; a file whose fp differs is
never reused; a torn LAST line is skipped and reported (never parsed); a bad middle line stops the load."""
import json
import os


class StaleCache(Exception):
    pass


class TornCache(Exception):
    pass


def read_scores(path, fp):
    """-> ({(qid, text sha256): score}, torn line number or None). Streams the file line by line; never writes it."""
    scores, torn, header = {}, None, None
    with open(path, "rb") as fh:
        lines = fh.read().split(b"\n")
    tail_open = lines[-1] != b""            # last line has no newline: torn
    body = lines[:-1] + ([lines[-1]] if tail_open else [])
    for n, raw in enumerate(body, 1):
        last = n == len(body)
        if last and tail_open and n > 1:
            torn = n                        # no newline at the end: the append was cut, never trust it
            break
        if n == 1:
            try:
                row = json.loads(raw)
            except ValueError:
                row = None
            if not isinstance(row, dict) or "header" not in row:
                raise StaleCache(f"{path}: no header line")
            header = row
            if row.get("fp") != fp:
                raise StaleCache(f"{path}: settings fp {row.get('fp')} != {fp}")
            continue
        try:
            row = json.loads(raw)
            row["q"], row["h"], row["s"]
        except (ValueError, KeyError, TypeError):
            if last:
                torn = n
                break
            raise TornCache(f"{path}: torn line {n}")
        scores[(row["q"], row["h"])] = float(row["s"])
    if header is None and body:
        raise StaleCache(f"{path}: no header line")
    return scores, torn


import hashlib  # noqa: E402
import os  # noqa: E402


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ScoreStore:
    """Old replay cache (read only, same settings fp required) + this lane's new cache (appended, fsynced)."""

    def __init__(self, old_path, new_path, fp, settings, log=None):
        self.old, self.torn = read_scores(old_path, fp) if old_path else ({}, None)
        self.new_path, self.fp = new_path, fp
        self.new, self.new_torn = ({}, None)
        if os.path.exists(new_path) and os.path.getsize(new_path):
            self.new, self.new_torn = read_scores(new_path, fp)
            if self.new_torn:
                # drop the torn tail so later appends start on a clean line
                with open(new_path, "rb") as fh:
                    keep = fh.read().split(b"\n")[:self.new_torn - 1]
                with open(new_path, "wb") as fh:
                    fh.write(b"\n".join(keep) + b"\n")
                    fh.flush()
                    os.fsync(fh.fileno())
        else:
            with open(new_path, "w") as fh:
                fh.write(json.dumps({"header": settings, "fp": fp}) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

    def get(self, qid, text):
        k = (qid, sha(text))
        return self.new[k] if k in self.new else self.old[k]

    def has(self, qid, text):
        k = (qid, sha(text))
        return k in self.new or k in self.old

    def missing(self, qid, texts):
        out, seen = [], set()
        for t in texts:
            h = sha(t)
            if not self.has(qid, t) and h not in seen:
                seen.add(h)
                out.append(t)
        return out

    def add(self, qid, text, score, label=""):
        with open(self.new_path, "a") as fh:
            fh.write(json.dumps({"q": qid, "h": sha(text), "s": float(score), "label": label}) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self.new[(qid, sha(text))] = float(score)


def write_once(path, obj):
    """Temp file in the same folder, flush + fsync, then os.link (never overwrites), temp removed; then fsync the dir."""
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, f".{os.path.basename(path)}.tmp{os.getpid()}")
    with open(tmp, "w") as fh:
        json.dump(obj, fh)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.link(tmp, path)
    finally:
        os.unlink(tmp)
    fd = os.open(d, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
