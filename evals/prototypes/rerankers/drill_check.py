"""Drill pass check: the resumed cache equals the uninterrupted trial cache exactly (same keys, diff 0),
and no line of it fails to parse. Usage: drill_check.py <drill-cache> <uninterrupted-cache>"""
import json
import sys

a, b = ({}, {})
for path, d in ((sys.argv[1], a), (sys.argv[2], b)):
    with open(path) as fh:
        lines = fh.readlines()
    for raw in lines[1:]:
        r = json.loads(raw)  # a torn line used anywhere raises here
        d[(r["q"], r["id"])] = r["s"]
diff = max(abs(a[k] - b[k]) for k in b) if set(a) == set(b) else None
ok = set(a) == set(b) and diff == 0.0
print(f"drill: keys {len(a)} vs {len(b)}, same keys {set(a) == set(b)}, max abs diff {diff}: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
