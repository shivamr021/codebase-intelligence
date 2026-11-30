"""Sample picker: input-length bands, whole questions, seeded order, swap when a reference cache lacks a pair."""
import random
from collections import namedtuple

Sample = namedtuple("Sample", "questions swaps")


def pick_sample(lengths, seed, bands=10, per_band=2, usable=lambda q: True):
    """Sort by (length, id), cut into `bands` equal-count bands, take `per_band` per band in seeded order.
    An unusable question is listed in `swaps` and the next one in that band's seeded order replaces it."""
    ordered = sorted(lengths, key=lambda q: (lengths[q], q))
    size = len(ordered) // bands
    rng = random.Random(seed)
    questions, swaps = [], []
    for b in range(bands):
        band = ordered[b * size:(b + 1) * size]
        rng.shuffle(band)
        chosen = [q for q in band if usable(q)][:per_band]
        swaps += [q for q in band[:per_band] if not usable(q)]
        questions += chosen
    return Sample(questions, swaps)
