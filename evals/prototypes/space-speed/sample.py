"""Length-band timing sample (round-2 common): 10 bands of input tokens (deciles of all pairs), equal
pairs per band, grouped by question so batching works as in the full run."""
import random


def band_sample(pairs, lengths, seed, per_band, bands=10):
    """`pairs` [(q, id)] in pool order; `lengths` {(q, id): tokens}. Seeded question order; questions are
    added until every band holds `per_band` of their pairs; then `per_band` per band, emitted question
    by question in pool order."""
    order = sorted(pairs, key=lambda p: (lengths[p], p))
    band = {p: i * bands // len(order) for i, p in enumerate(order)}
    rng = random.Random(seed)
    qs = list(dict.fromkeys(q for q, _ in pairs))
    rng.shuffle(qs)
    chosen, have = [], [0] * bands
    for q in qs:
        chosen.append(q)
        for p in pairs:
            if p[0] == q:
                have[band[p]] += 1
        if min(have) >= per_band:
            break
    else:
        raise ValueError(f"bands short of {per_band}: {have}")
    keep = set(chosen)
    pick = set()
    for b in range(bands):
        pick |= set(rng.sample([p for p in pairs if p[0] in keep and band[p] == b], per_band))
    return [p for q in chosen for p in pairs if p[0] == q and p in pick]
