"""Trial sample per arm (never scored as a result): a seeded 1% of the 10000 pairs stratified by the
arm's own token length (10 deciles x 10) plus always the 64 longest. -> data/trial/select-<arm>.jsonl"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261121
arm = sys.argv[1]
lens = json.load(open(os.path.join(HERE, "data", f"lengths-{arm}.json")))["lengths"]
order = sorted(lens, key=lambda k: (lens[k], k))
rng = random.Random(SEED)
pick = []
for d in range(10):
    stratum = order[d * len(order) // 10:(d + 1) * len(order) // 10]
    pick += rng.sample(stratum, 10)
longest = order[-64:]
keys = list(dict.fromkeys(pick + longest))
os.makedirs(os.path.join(HERE, "data", "trial"), exist_ok=True)
with open(os.path.join(HERE, "data", "trial", f"select-{arm}.jsonl"), "w") as fh:
    for k in keys:
        fh.write(json.dumps(k.split(" ")) + "\n")
strata = {d: [lens[k] for k in order[d * len(order) // 10:(d + 1) * len(order) // 10]] for d in range(10)}
json.dump({"seed": SEED, "n": len(keys), "sample": pick, "longest": longest,
           "strata_sizes": {d: len(v) for d, v in strata.items()}, "strata_tokens": {d: sum(v) for d, v in strata.items()}},
          open(os.path.join(HERE, "data", "trial", f"sample-{arm}.json"), "w"))
print(arm, len(keys), "pairs;", "longest 64 min tokens", lens[longest[0]])
