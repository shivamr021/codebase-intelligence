"""Run-2 vector match: every key (model rev + role + prefix + text sha256) in the run-2 store against the
run-1 store, max abs diff <= 1e-5. A run-2 key missing from run 1 is an error.
Usage: vecmatch.py <run1-store> <run2-store> <out.json>"""
import json
import sys

import numpy as np

import pool
import shards
from wrapper_r7 import write_safe


def vectors(out):
    from store import VectorStore
    got = {}
    for r in shards.roots(out):
        s = VectorStore(r)
        for key, e in s.index.items():
            got.setdefault(key, np.asarray(s.rows[e["row"]], np.float64))
    return got


def main(one, two, out):
    a, b = vectors(one), vectors(two)
    res = dict(pool.run_match(a, b, tol=1e-5), run1=one, run2=two, dim=len(next(iter(b.values()))))
    write_safe(out, json.dumps(res, indent=1))
    print(json.dumps(res))
    return 0 if res["match"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
