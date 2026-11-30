"""Score a check_run.py ranked.json with lab functions only (as base/score_app5e.py):
retrieval.read_end_line (pinned tokenizer) then score_r10.score_row (collapse_top K=5 + strict span_hit).
Network refused by an audit hook. Writes RUN_DIR/<set>/result.json per set and RUN_DIR/result.json (totals).
Usage: check_score.py RUN_DIR"""
import json
import os
import sys

sys.dont_write_bytecode = True
CALLS = []


def _hook(event, args):
    if event in ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname"):
        CALLS.append(f"{event} {args!r}"[:200])
        raise OSError(f"network refused: {event}")


HERE = os.path.dirname(os.path.abspath(__file__))
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
BY_SET = os.path.join(HERE, "..", "base", "records-by-set.json")
SETS = ("dev", "heldout", "github", "r10")


def write_once(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "x") as fh:
        json.dump(doc, fh, indent=1)


def main(run_dir):
    sys.addaudithook(_hook)
    sys.path[:0] = [os.path.join(LAB, "shared"), os.path.join(LAB, "swap-rerun", "r8")]
    import retrieval as R
    import score_r10 as S
    src = os.path.join(run_dir, "ranked.json")
    doc = json.load(open(src))
    offsets = R.pinned_offsets()
    by_set = json.load(open(BY_SET))
    totals, rows, cut = {}, {}, 0
    for s in SETS:
        recs = [r for r in by_set[s] if r["repo"] == "requests"]
        h, set_rows = 0, {}
        for rec in recs:
            es = doc["ranked"].get(rec["id"])
            if es is None:
                set_rows[rec["id"]] = {"hit5": None, "missing": True}
                continue
            ranked = [dict({k: v for k, v in e.items() if k != "text"}, read_end_line=R.read_end_line(e, offsets))
                      for e in es]
            cut += sum(e["read_end_line"] != e["end_line"] for e in ranked)
            hit5, rank = S.score_row(ranked, rec)
            set_rows[rec["id"]] = {"hit5": bool(hit5), "first_hit_rank": rank, "depth": len(ranked)}
            h += bool(hit5)
        totals[s] = [h, len(recs)]
        rows.update(set_rows)
        write_once(os.path.join(run_dir, s, "result.json"),
                   {"set": s, "repo": "requests", "totals": totals[s], "questions": set_rows,
                    "rule": "score_r10.score_row: collapse_top K=5 + strict span_hit"})
    totals["unseen"] = [sum(totals[s][0] for s in SETS[1:]), sum(totals[s][1] for s in SETS[1:])]
    if CALLS:
        raise SystemExit(f"BLOCKED network calls {CALLS}")
    write_once(os.path.join(run_dir, "result.json"),
               {"repo": "requests", "source": src, "rule": "score_r10.score_row: collapse_top K=5 + strict span_hit",
                "totals": totals, "read_end_differs": cut, "network_calls": len(CALLS), "questions": rows})
    print("RESULT " + " ".join(f"{s} {a}/{b}" for s, (a, b) in totals.items())
          + f" read_end_differs={cut} NETWORK calls={len(CALLS)}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
