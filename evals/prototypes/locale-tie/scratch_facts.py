import json
ts = open('/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie/run-ts.txt').read().strip()
b = '/home/anshu0312/personal/ai-feature-lab/p4-chunking/shared/data/runs/'
d = json.load(open(f'{b}{ts}-p4-lab-s1/run-1/s1.json'))
print(json.dumps(d['settings']), d['fp'], d['old_cache_torn'], d['new_cache_torn'])
print(json.dumps(d['locale'])[:1800])
for arm in ('l1', 'l2', 't1', 's1'):
    runs = []
    for n in (1, 2):
        j = json.load(open(f'{b}{ts}-p4-lab-{arm}/run-{n}/{arm}.json'))
        pk = j['result']['pick']
        m = j['result']['variants'][pk]['metrics']['dev']
        runs.append((m['fixes'], m['losses']))
    print(arm, runs[0] == runs[1], [(len(f), len(l)) for f, l in runs])
