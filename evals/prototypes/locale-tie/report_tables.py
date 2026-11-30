import json, sys
sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
ts = open("/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie/run-ts.txt").read().strip()
base = "/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/"
LANGS = ["python", "javascript", "typescript", "tsx"]
def load(arm, n=1):
    return json.load(open(f"{base}{ts}-p4-lab-{arm}/run-{n}/{arm}.json"))
rows = []   # (label, metrics)
base6 = load("6d")["result"]["variants"]["6d"]["metrics"]
rows.append(("6d", base6))
for arm in ("l1", "l2", "t1", "s1"):
    d = load(arm)
    for name, v in d["result"]["variants"].items():
        rows.append((name + (" (PICK)" if name == d["result"]["pick"] else ""), v["metrics"]))
g = load("s1-gb")
for name, v in g["rows"].items():
    rows.append((name + (" (secondary)" if name != "G-B" else " (replay ref)"), v["metrics"]))
out = []
out.append("| arm / variant | dev strict | dev +alt | held-out | GitHub | unit@5 dev | near@10 dev | recall@50 dev | dev hit@5 py/js/ts/tsx | changed dev/ho/gh |")
out.append("|---|---|---|---|---|---|---|---|---|---|")
for name, m in rows:
    d = m["dev"]
    out.append(f"| {name} | {d['strict5']} | {d['alt5']} | {m['heldout']['strict5']} | {m['github']['strict5']} | {d['unit5']} | {d['near10']} | {d['recall50']} | "
               f"{'/'.join(str(d['by_language'][l]) for l in LANGS)} | {len(d['changed'])}/{len(m['heldout']['changed'])}/{len(m['github']['changed'])} |")
out.append("")
out.append("| arm / variant | dev fix / loss (languages of fixes) | held-out fix / loss | GitHub fix / loss |")
out.append("|---|---|---|---|")
for name, m in rows:
    if name == "6d": continue
    f = lambda p: f"+{len(m[p]['fixes'])} {','.join(m[p]['fixes']) or '-'} / -{len(m[p]['losses'])} {','.join(m[p]['losses']) or '-'}"
    out.append(f"| {name} | +{len(m['dev']['fixes'])} / -{len(m['dev']['losses'])} ({','.join(m['dev']['fix_languages']) or '-'}) ids: {','.join(m['dev']['fixes']) or '-'} / {','.join(m['dev']['losses']) or '-'} | {f('heldout')} | {f('github')} |")
print("\n".join(out))
print()
pi = load("s1")["per_id"]
print("| id | 6d | L1 | L2 pick | T1 pick | S1 |"); print("|---|---|---|---|---|---|")
for q, r in pi.items():
    print(f"| {q} | " + " | ".join(str(r[a]) if r[a] else "OUT" for a in ("6d","L1","L2","T1","S1")) + " |")
