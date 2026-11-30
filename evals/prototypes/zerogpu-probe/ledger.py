"""Quota ledger: a flushed JSONL, one row per call: call, model, in-function seconds, running total."""
import json
import os


class Ledger:
    def __init__(self, path, cap=240.0):
        self.path, self.cap, self.total = path, cap, 0.0
        if os.path.exists(path):
            with open(path) as fh:
                for line in fh:
                    self.total = json.loads(line)["cum"]

    def add(self, call, model, seconds):
        self.total += seconds
        with open(self.path, "a") as fh:
            fh.write(json.dumps({"call": call, "model": model, "s": seconds, "cum": self.total}) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    def allows(self, expected_s):
        """A call is allowed only if the total after it stays strictly under the cap."""
        return self.total + expected_s < self.cap
