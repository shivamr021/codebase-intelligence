"""Speed table from the timed manifests (any venv; JSON only).
  tables.py speed <ts>  -> data/speed-<ts>.json and markdown rows on stdout
Row = model x variant x layout: s/query (50 pieces) of timing 1 and 2, ratio, marks, peak RSS (marks.speed_row).
V5 / V6: V0's measured s/pair x 20 / 30 pairs (brief), per timing, so they carry V0's ratio and marks."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marks  # noqa: E402

RUNS = os.path.join(os.path.dirname(HERE), "shared", "data", "runs")
LAYOUTS = ("0-7", "0_16", "0_1", "0_1-AVX2")


def load(ts):
    got = {}
    for f in sorted(glob.glob(os.path.join(RUNS, f"{ts}-p4-lab2-speed-*", "timing", "*.json"))):
        m = json.load(open(f))
        tag, n = os.path.basename(f)[:-5].rsplit("-t", 1)
        got.setdefault((m["model"], m["variant"], tag), {})[int(n)] = dict(m, file=f)
    return got


def speed(ts):
    got, rows = load(ts), []
    for (model, variant, tag), t in sorted(got.items()):
        if set(t) != {1, 2}:
            rows.append({"model": model, "variant": variant, "layout": tag, "missing": sorted({1, 2} - set(t))})
            continue
        r = marks.speed_row(t[1], t[2])
        r.update(model=model, variant=variant, layout=tag, s_per_pair=[x / marks.PIECES for x in r["s_per_query"]],
                 busy=[t[1]["busy_start_pct"], t[2]["busy_start_pct"]], pressure=[t[1]["pressure_end_avg10"], t[2]["pressure_end_avg10"]],
                 lock_wait_s=[t[1]["lock_wait_s"], t[2]["lock_wait_s"]], load_s=[t[1]["load_s"], t[2]["load_s"]],
                 cpus=[t[1]["cpus_allowed"], t[2]["cpus_allowed"]], files=[t[1]["file"], t[2]["file"]])
        rows.append(r)
        if variant == "V0":
            for v, k in (("V5", 20), ("V6", 30)):
                rows.append(dict(r, variant=v, s_per_query=[x * k for x in r["s_per_pair"]], derived=f"V0 s/pair x {k}"))
    return rows


def md(rows):
    out = []
    for r in rows:
        if "missing" in r:
            out.append(f"| {r['model']} | {r['variant']} | {r['layout']} | missing timing {r['missing']} |")
            continue
        a, b = r["s_per_query"]
        out.append(f"| {r['model']} | {r['variant']} | {r['layout']} | {a:.2f} | {b:.2f} | {r['ratio']:.3f} | "
                   f"{' '.join(r['marks']) or '-'} | {r['peak_rss_mb']} | {200 * min(a, b) / 60:.1f} |")
    return "\n".join(out)


if __name__ == "__main__":
    ts = sys.argv[2]
    rows = speed(ts)
    with open(os.path.join(HERE, "data", f"speed-{ts}.json"), "w") as fh:
        json.dump(rows, fh, indent=1)
    print("| model | variant | layout | s/q t1 | s/q t2 | ratio | marks | peak RSS MB | min for 200 q (faster timing) |")
    print("|---|---|---|---|---|---|---|---|---|")
    print(md(rows))
