"""Trial projections (never scored): seconds per token from a trial cache's facts and TIME lines,
times all 10000 pairs' tokens, x1.2 margin; also the plain per-pair mean. Usage: trial_report.py <log> <arm>"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
log, arm = sys.argv[1], sys.argv[2]
lens = json.load(open(os.path.join(HERE, "data", f"lengths-{arm}.json")))["lengths"]
sel = [" ".join(json.loads(x)) for x in open(os.path.join(HERE, "data", "trial", f"select-{arm}.jsonl"))]
text = open(log).read()
secs = sum(float(s) for s in re.findall(r"TIME q=\S+ pairs=\d+ s=([\d.]+)", text))
peak = re.findall(r"PEAK rss_mb=(\d+)", text)
tok = sum(lens[k] for k in sel)
total_tok, n = sum(lens.values()), len(lens)
by_tok = secs / tok * total_tok * 1.2
by_pair = secs / len(sel) * n * 1.2
proj = max(by_tok, by_pair)
print(json.dumps({"log": log, "pairs": len(sel), "seconds": round(secs, 1), "s_per_pair": round(secs / len(sel), 3),
                  "peak_rss_mb": int(peak[-1]) if peak else None,
                  "projection_10000_pairs_s_x1.2": {"by_tokens": round(by_tok), "by_pairs": round(by_pair), "used": round(proj)},
                  "s_per_query_50_pairs_x1.2": round(proj / 200, 2)}))
