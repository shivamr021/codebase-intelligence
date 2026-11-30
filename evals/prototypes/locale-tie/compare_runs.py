"""Run 1 vs run 2 for every arm: top-10 id lists of all 200 questions and every metric must match."""
import json, os, sys
sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
ts = open("/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie/run-ts.txt").read().strip()
base = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/"
out = {}
for arm in ("6d", "l1", "l2", "t1", "s1", "s1-gb"):
    d = [json.load(open(f"{base}{ts}-p4-lab-{arm}/run-{n}/{arm}.json")) for n in (1, 2)]
    for n in (1, 2):
        assert open(f"{base}{ts}-p4-lab-{arm}/run-{n}/{arm}.exit").read().strip() == "0"
    key = "rows" if arm == "s1-gb" else "result"
    vs = d[0][key]["variants"] if key == "result" else d[0][key]
    vs2 = d[1][key]["variants"] if key == "result" else d[1][key]
    diff_lists = diff_metrics = 0
    for name in vs:
        a, b = vs[name], vs2[name]
        t1 = a["top10"]; t2 = b["top10"]
        diff_lists += sum(t1[q] != t2[q] for q in t1)
        for p in a["metrics"]:
            for k in a["metrics"][p]:
                if a["metrics"][p][k] != b["metrics"][p][k]:
                    diff_metrics += 1
    out[arm] = {"questions_differing_top10": diff_lists, "metric_fields_differing": diff_metrics,
                "network_calls": [d[0]["network_calls"], d[1]["network_calls"]], "match": diff_lists == 0 and diff_metrics == 0}
print(json.dumps(out, indent=1))
