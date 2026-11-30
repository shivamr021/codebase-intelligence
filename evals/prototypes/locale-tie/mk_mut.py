import json
d = json.load(open('/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie/mutation.json'))
print("| # | file | what the mutant breaks | result | test that went red |")
print("|---|---|---|---|---|")
for i, r in enumerate(d['mutants'], 1):
    t = ", ".join(x.split("::")[-1] for x in r.get('tests', []))
    print(f"| {i} | {r['file']} | {r['mutation']} | {r['status']} | `{t}` |")
print()
print("tests green after restore:", d['tests_green_after_restore'])
