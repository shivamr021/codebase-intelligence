"""Per-arm score cache: JSONL, first line the settings header, then one line per scored
(query id, chunk id): {"q", "id", "h" (sha256 of the input text), "s"}. Appends are one whole line,
flushed and fsynced. A torn last line is skipped (and cut off, so the next append starts clean); a
bad middle line stops the load. A file whose header holds other settings is never reused."""
import hashlib
import json
import os
import sys


def fingerprint(settings):
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()


def header_line(settings):
    return json.dumps({"settings": settings, "fp": fingerprint(settings)}, sort_keys=True) + "\n"


class SettingsMismatch(RuntimeError):
    """The cache file was written under other settings."""


class TornCache(RuntimeError):
    """A line other than the last does not parse."""


class ScoreCache:
    def __init__(self, path, settings):
        self.path, self.settings, self.scores, self.by_hash = path, settings, {}, {}
        if not os.path.exists(path):
            with open(path, "w") as fh:
                fh.write(header_line(settings))
                fh.flush()
                os.fsync(fh.fileno())
            return
        good = 0  # byte offset after the last whole line
        with open(path, "rb") as fh:
            lines = fh.readlines()
        for n, raw in enumerate(lines, start=1):
            try:
                if not raw.endswith(b"\n"):
                    raise ValueError("no newline")
                row = json.loads(raw)
            except ValueError:
                if n < len(lines):
                    raise TornCache(f"cache torn at line {n}: {path}")
                print(f"cache: skipped torn last line {n} of {path}", file=sys.stderr)
                with open(path, "r+b") as fh:
                    fh.truncate(good)
                break
            if n == 1:
                if row.get("settings") != settings:
                    raise SettingsMismatch(f"{path} holds other settings: {row.get('settings')}")
            else:
                self._keep(row)
            good += len(raw)

    def _keep(self, row):
        self.scores[(row["q"], row["id"])] = row["s"]
        self.by_hash[(row["q"], row["h"])] = row["s"]

    def add(self, q, cid, h, s):
        row = {"q": q, "id": cid, "h": h, "s": float(s)}
        with open(self.path, "a") as fh:
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self._keep(row)


def todo(pairs, cache):
    """The pairs the cache has no score for, in pair order (a resume never re-scores)."""
    return [p for p in pairs if (p["q"], p["id"]) not in cache.scores]
