import sys; sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
import json
import lt_world as W, lt_core as C, lt_run as RUN
w = W.World(); lg, sb, s6 = W.legs(1), W.saved_base(1), W.saved_6d(1); st = RUN.store()
bad, hits = [], 0
for q in w.S["github"]:
    o, _ = RUN.base_order(w, q["id"], st, lg, sb)
    if [e["id"] for e in o[:10]] != [e["id"] for e in s6[q["id"]][:10]]:
        bad.append(q["id"])
    hits += C.strict_hits([q], {q["id"]: o})[q["id"]]
print(json.dumps({"github_resort_mismatch": len(bad), "github_resorted_matches": 40 - len(bad), "github_strict_hit5": hits}))
print("GATE-GITHUB", "PASS" if not bad and hits == 28 else "BRIEF-WRONG")
