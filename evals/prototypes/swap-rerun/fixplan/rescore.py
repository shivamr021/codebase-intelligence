"""The P5 re-scorer (QAD19 step 7, S-RES; source QAD21). Scores the saved `ranked` lists of bge-gate `run-1/6d.json` as
saved: no re-sort, no model, no index, strict span-hit@5 (`retrieval.span_hit`, start_line..read_end_line), no alternates.
--reproduce        old gold; prints `REPRODUCED dev= heldout= github=` when every set equals its saved hit5 sum.
--write-baselines  frozen r9 gold with `collapse_top` on (raw also printed); `-r9` ids are "n/a"; widened ids are also
                   scored apart; writes and hashes `baselines-r9.json`; prints the miss rate among removals (DEC q6)."""
import argparse
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "..", "shared"))
QUESTIONS = os.path.realpath(os.path.join(HERE, "..", "questions"))
for _path in (SHARED, HERE):
    if _path not in sys.path:
        sys.path.append(_path)
from retrieval import span_hit  # noqa: E402
from collapse import collapse_top  # noqa: E402

SETS = ("dev", "heldout", "github")
SOURCE_TAIL = ("20261120-152608-p4-r7-bge-gate", "run-1", "6d.json")
K = 5
OLD_GOLD = {"dev": os.path.join(SHARED, "queries-r5.json"), "heldout": os.path.join(SHARED, "queries-r6-heldout.json"),
            "github": os.path.join(SHARED, "queries-r7-github.json")}
R9_GOLD = {s: os.path.join(QUESTIONS, f"queries-r9-{s}.json") for s in SETS}
REMOVED = os.path.join(QUESTIONS, "questions-removed-r9.json")
MANIFEST = os.path.join(QUESTIONS, "MANIFEST-r9.json")
OUT = os.path.join(HERE, "baselines-r9.json")


class Blocked(Exception):
    """A refusal; the message is the word after `BLOCKED`."""


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_source(path):
    """bge-gate run 1 step 6d only: the path ends in the bge-gate run-1 file and the file says run 1, step 6d."""
    parts = tuple(os.path.normpath(os.path.abspath(path)).split(os.sep)[-3:])
    data = _json(path) if parts == SOURCE_TAIL and os.path.isfile(path) else None
    if not isinstance(data, dict) or data.get("run") != 1 or data.get("step") != "6d":
        raise Blocked("source")
    return data


def hit(ranked, query, collapse):
    """Strict span-hit@5 over the saved order; with `collapse`, over the two-way collapsed top 5."""
    top = collapse_top(ranked, K) if collapse else ranked[:K]
    return any(span_hit(piece, query) for piece in top)


def _queries(path):
    return _json(path)["queries"]


def reproduce(data, gold):
    got, bad = {}, []
    for s in SETS:
        ranked = data[s]["ranked"]
        qs = _queries(gold[s])
        saved = sum(v["all"]["hit5"] for v in data[s]["span"].values())
        got[s] = sum(hit(ranked[q["id"]], q, False) for q in qs if q["id"] in ranked)
        if got[s] != saved or any(q["id"] not in ranked for q in qs):
            bad.append(s)
    return got, bad


def _check_frozen(gold):
    """A gold file inside the questions folder must match its MANIFEST-r9 sha256."""
    pins = _json(MANIFEST)["files"]
    for s in SETS:
        path = os.path.realpath(gold[s])
        name = os.path.basename(path)
        if os.path.dirname(path) == QUESTIONS and name in pins and _sha(path) != pins[name]:
            raise Blocked(f"gold {name}")


def baselines(data, gold):
    sets, raw = {}, {}
    for s in SETS:
        ranked, main, widened, raw[s] = data[s]["ranked"], {}, {}, 0
        for q in _queries(gold[s]):
            qid = q["id"]
            if qid.endswith("-r9"):
                main[qid] = "n/a"
                continue
            if qid not in ranked:
                raise Blocked(s)
            main[qid] = hit(ranked[qid], q, True)
            raw[s] += hit(ranked[qid], q, False)
            if q.get("widened"):
                widened[qid] = main[qid]
        sets[s] = {"hits": sum(v is True for v in main.values()), "main": main, "widened": widened}
    return sets, raw


def removal_misses(data, old_gold, removed_path):
    """Per set: 6d misses (strict raw top 5, old gold) among removed ids against misses in the whole set."""
    removed = {r["id"] for r in _json(removed_path)["removed"]}
    lines = []
    for s in SETS:
        ranked = data[s]["ranked"]
        miss = {q["id"]: not hit(ranked[q["id"]], q, False) for q in _queries(old_gold[s]) if q["id"] in ranked}
        gone = [qid for qid in miss if qid in removed]
        lines.append(f"REMOVALS {s} missed={sum(miss[q] for q in gone)}/{len(gone)}"
                     f" set missed={sum(miss.values())}/{len(miss)}")
    return lines


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reproduce", action="store_true")
    mode.add_argument("--write-baselines", action="store_true")
    p.add_argument("--source", required=True)
    for s in SETS:
        p.add_argument(f"--{s}", help="gold: old shared file for --reproduce, frozen r9 file for --write-baselines")
        p.add_argument(f"--old-{s}", default=OLD_GOLD[s], help="old gold for the removal miss rate")
    p.add_argument("--removed", default=REMOVED)
    p.add_argument("--out", default=OUT)
    a = p.parse_args(argv)
    gold = {s: getattr(a, s) or (OLD_GOLD if a.reproduce else R9_GOLD)[s] for s in SETS}
    try:
        data = load_source(a.source)
        if a.reproduce:
            got, bad = reproduce(data, gold)
            if bad:
                raise Blocked(" ".join(bad))
            print("REPRODUCED " + " ".join(f"{s}={got[s]}" for s in SETS))
            return 0
        _check_frozen(gold)
        if os.path.exists(a.out):
            raise Blocked(f"out exists {a.out}")
        sets, raw = baselines(data, gold)
        doc = {"source": {"path": os.path.abspath(a.source), "sha256": _sha(a.source)}, "collapse": "collapse_top k=5",
               "gold": {s: {"path": os.path.abspath(gold[s]), "sha256": _sha(gold[s])} for s in SETS}, "sets": sets}
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
            f.write("\n")
        print("BASELINE " + " ".join(f"{s}={sets[s]['hits']}" for s in SETS) + " (collapse_top on)")
        print("RAW " + " ".join(f"{s}={raw[s]}" for s in SETS))
        print("\n".join(removal_misses(data, {s: getattr(a, f"old_{s}") for s in SETS}, a.removed)))
        print(f"sha256 {_sha(a.out)} {os.path.abspath(a.out)}")
        return 0
    except Blocked as e:
        print(f"BLOCKED {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
