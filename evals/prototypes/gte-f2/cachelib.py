"""Read-only score reuse for the gte-F2 lane. Never writes to a cache it reads."""
import json
import sys


class SettingsMismatch(RuntimeError):
    """A cache written under other settings than ours: never reused."""


def read_scores(path, settings):
    """{(question id, sha256 of input text): score} of one JSONL cache."""
    out = {}
    with open(path, "rb") as fh:
        header = json.loads(next(fh))
        if header.get("settings") != settings:
            raise SettingsMismatch(f"{path} holds other settings: {header.get('settings')}")
        lines = fh.readlines()
    for n, raw in enumerate(lines, start=2):
        if n == len(lines) + 1 and not raw.endswith(b"\n"):
            print(f"cache: skipped torn last line {n} of {path}", file=sys.stderr)
            break
        row = json.loads(raw)
        out[(row["q"], row["h"])] = row["s"]
    return out


def plan_pairs(pool_sets, queries, texts, cache):
    """(reused {(q, h): score}, need [pair]) over the pools of every run: a pair is (question id, text hash)."""
    import hashlib
    reused, need, seen = {}, [], set()
    for pools in pool_sets:
        for x in queries:
            for cid in pools[x["id"]]:
                t = texts[cid]
                key = (x["id"], hashlib.sha256(t.encode()).hexdigest())
                if key in cache:
                    reused[key] = cache[key]
                elif key not in seen:
                    seen.add(key)
                    need.append({"q": x["id"], "id": cid, "h": key[1], "query": x["question"], "text": t})
    return reused, need
