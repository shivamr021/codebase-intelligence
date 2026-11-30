"""Seam S-Q (PF section B, QAD19): build the r9 question files from the pinned old ones, a repairs draft and blind reads.
--dry-run checks a draft and writes nothing; --freeze runs every check, then writes the three r9 files,
questions-removed-r9.json and MANIFEST-r9.json; --verify re-hashes a manifest's files. Units come only from
index.load_units_n (`--units-dir`, QAD20). KEEP re-derives its five unit fields and copies every other byte; REPOINT
re-derives unit, position and rivals; REPLACE adds <id>-r9; REMOVE-VAGUE drops the id with a reason."""
import argparse
import hashlib
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "..", "shared"))
for path in (SHARED, HERE):
    if path not in sys.path:
        sys.path.append(path)
from library import is_library_file  # noqa: E402
from retrieval import pinned_tokenizer, span_position  # noqa: E402

INDEX_PY = os.path.join(HERE, "index.py")
_ix = importlib.util.spec_from_file_location("questions_index", INDEX_PY)  # by path, as index.py:23-27 loads its deps
_ix.loader.exec_module(IX := importlib.util.module_from_spec(_ix))

OLD = {"dev": "queries-r5.json", "heldout": "queries-r6-heldout.json", "github": "queries-r7-github.json"}
PINS = {"queries-r5.json": "c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5",  # PF-B1
        "queries-r6-heldout.json": "7a5aee2ba2132b673017fa9c3c593950878224b58cb30c5d354718800962b5eb",
        "queries-r7-github.json": "b85237298afcc0f82c23081699ea86240a63b03df7ac5b742d33321291d095e4"}
OUT_NAMES = {s: f"queries-r9-{s}.json" for s in OLD}
REMOVED, MANIFEST, CAP = "questions-removed-r9.json", "MANIFEST-r9.json", 30
EXPECT = {"KEEP": ("one",), "REPOINT": ("one",), "NEW": ("one",), "REPLACE": ("none",), "REMOVE-VAGUE": ("several", "none")}
RECORD_KEYS, PACKET_KEYS = {"id", "reader", "packet", "answers", "extra", "category", "opened"}, {"stem", "repo", "pin", "candidates"}


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def units_n_path(units_dir, repo):  # the file index.load_units_n reads (index.py:127-128)
    return os.path.join(units_dir, f"units-n-{repo}.json")


def key(f, s, e):
    return f"{f}:{s}-{e}"


def parse(span):
    f, lines = span.rsplit(":", 1)
    s, e = lines.split("-")
    return f, int(s), int(e)


def overlaps(a, b):
    return a[0] == b[0] and a[1] <= b[2] and b[1] <= a[2]


def is_lib(root, rel):
    try:
        return is_library_file(rel, root)
    except ValueError:
        return False


class Build:
    def __init__(self, a):
        self.a, self.bad, self.data, self.lines, self.units, self._tok = a, [], a.data, {}, {}, None
        self.unit_sha = {}

    def file_lines(self, repo, rel):
        if (repo, rel) not in self.lines:
            with open(os.path.join(self.data, repo, rel), encoding="utf-8", errors="replace", newline="") as fh:
                lines = fh.read().split("\n")
            self.lines[(repo, rel)] = lines[:-1] if lines and lines[-1] == "" else lines
        return self.lines[(repo, rel)]

    def library(self, qid, repo, rel, what):
        ok = is_lib(os.path.join(self.data, repo), rel)
        if not ok:
            self.bad.append(f"{qid}: {what} {rel} is in a test file (or is a bare name with no tracked root file)")
        return ok

    def check_span(self, qid, repo, f, s, e):
        """A new span: library file, 1 <= s <= e <= end of file, at most CAP lines, not all blank."""
        if not self.library(qid, repo, f, "span"):
            return False
        path = os.path.join(self.data, repo, f)
        lines = self.file_lines(repo, f) if os.path.isfile(path) else None
        problem = ("file not found" if lines is None else "bad line numbers" if not (isinstance(s, int) and isinstance(e, int) and 1 <= s <= e)
                   else f"past the end of the file ({len(lines)} lines)" if e > len(lines)
                   else f"{e - s + 1} lines, over the {CAP}-line cap" if e - s + 1 > CAP
                   else "all blank" if not any(x.strip() for x in lines[s - 1:e]) else None)
        if problem:
            self.bad.append(f"{qid}: span {key(f, s, e)} refused: {problem}")
        return problem is None

    def derive(self, rec, repo, f, s, e):
        """unit = the innermost entry of index.load_units_n's units holding the span (a loader ValueError, missing file or
        stale stamp, is a refusal); position from the pinned tokenizer. Hashes the units-n file it used for the manifest."""
        if repo not in self.units:
            try:
                self.units[repo] = IX.load_units_n(self.a.units_dir, repo, os.path.join(self.data, repo))
                self.unit_sha[repo] = sha(units_n_path(self.a.units_dir, repo))
            except ValueError as err:
                self.units[repo] = None
                self.bad.append(f"{rec['id']}: {err}")
        if self.units[repo] is None:
            return
        held = [u for u in self.units[repo] if u["file"] == f and u["start_line"] <= s and e <= u["end_line"]]
        if not held:
            self.bad.append(f"{rec['id']}: no unit in units-n-{repo}.json holds {key(f, s, e)}")
            return
        u = min(held, key=lambda u: u["end_line"] - u["start_line"])
        self._tok = self._tok or pinned_tokenizer()
        count = lambda text: len(self._tok.encode(text).ids)  # noqa: E731
        rec.update(file=f, unit=u["name"], unit_start=u["start_line"], unit_end=u["end_line"], unit_tokens=u["tokens"],
                   position=span_position(self.file_lines(repo, f), u["start_line"], s, e, count), start_line=s, end_line=e)


def blind_fault(rec, name):
    """Readers see stem, repo, pin and unlabelled candidates only; any other field (hit, verdict, rank...) fails."""
    packet = rec.get("packet")
    extra = set(rec) - RECORD_KEYS or (set(packet) - PACKET_KEYS if isinstance(packet, dict) else {"packet"})
    if extra:
        return f"fields {sorted(extra)}"
    cands, answers = packet.get("candidates"), rec.get("answers")
    if not (isinstance(cands, list) and all(isinstance(c, str) for c in cands) and isinstance(answers, dict)
            and set(answers) == set(cands) and all(isinstance(v, bool) for v in answers.values())):
        return "candidates are not a plain list answered one by one"
    if rec.get("category") not in ("one", "several", "none") or not name.startswith(f"{rec.get('id')}."):
        return "bad category or id"
    spans = [*rec.get("extra", []), *rec.get("opened", [])]
    if not all(isinstance(x, str) or isinstance(x, list) and all(isinstance(y, (str, int)) for y in x) for x in spans):
        return "extra or opened holds a non-span entry"
    return None


def read_reads(b, folder):
    reads = {}
    for name in sorted(os.listdir(folder)) if folder and os.path.isdir(folder) else []:
        if name.endswith(".json"):
            rec = load(os.path.join(folder, name))
            fault = blind_fault(rec, name) if isinstance(rec, dict) else "not an object"
            if fault:
                b.bad.append(f"{rec.get('id', name) if isinstance(rec, dict) else name}: blind check failed ({name}): {fault}")
            else:
                reads.setdefault(rec["id"], []).append(rec)
    return reads


def settle(kind, gold, first, reads):
    """The settling read, or None (tie). The first verdict counts one vote; each blind read agrees or not; an owner
    record decides alone. A read agrees when its category is the verdict's, the proposed gold answers, and it gives
    the same answer as the first read on every candidate both judged."""
    def agrees(r):
        same = all(r["answers"][k] == v for k, v in (first or {}).get("answers", {}).items() if k in r["answers"])
        return r["category"] in EXPECT[kind] and (gold is None or r["answers"].get(gold) is True) and same
    owner = [r for r in reads if r["reader"] == "owner"]
    if owner:
        return owner[-1] if agrees(owner[-1]) else None
    yes = [r for r in reads if agrees(r)]
    return yes[0] if yes and 1 + len(yes) > len(reads) - len(yes) else None


def build(a):
    b = Build(a)
    for name, pin in (load(a.pins) if a.pins else PINS).items():
        got = sha(os.path.join(a.old_dir, name)) if os.path.isfile(os.path.join(a.old_dir, name)) else "missing"
        if got != pin:
            b.bad.append(f"{name}: sha256 {got} is not its pin {pin}; build stopped")
    if b.bad:
        return b, None
    old = {s: load(os.path.join(a.old_dir, n)) for s, n in OLD.items()}
    labels = load(a.labels).get("queries", {}) if a.labels and os.path.isfile(a.labels) else {}
    repairs = {r["id"]: r for r in load(a.repairs)["repairs"]}
    known = {r["id"] for d in old.values() for r in d["queries"]}
    b.bad += [f"{qid}: repair names no old question" for qid in sorted(set(repairs) - known)]
    reads = read_reads(b, a.reads)
    out, removed, widened, unread, ties = {s: [] for s in OLD}, [], [], [], []

    def gate(qid, kind, gold, first):
        got = settle(kind, gold, first, reads.get(qid, []))
        if not reads.get(qid):
            unread.append(qid)
        elif got is None:
            ties.append(qid)
        return got or {"answers": {}}

    for s, doc in old.items():
        for rec in doc["queries"]:
            qid, repo, v = rec["id"], rec["repo"], repairs.get(rec["id"], {"verdict": "KEEP"})
            kind, old_gold = v.get("verdict"), (rec["file"], rec["start_line"], rec["end_line"])
            if kind == "KEEP":
                b.library(qid, repo, rec["file"], "gold")
                for alt in rec.get("alternates", []):
                    b.library(qid, repo, alt[0], f"alternate {key(*alt)}:")
                if labels.get(qid, {}).get("label") == "vague" or rec.get("rivals"):
                    gate(qid, kind, key(*old_gold), v.get("first_read"))
                new = dict(rec)  # QAD20: the five unit fields from the units-n holder, every other key and byte as is
                b.derive(new, repo, *old_gold)
                out[s].append(new)
            elif kind == "REPOINT":
                f, s1, e1 = v.get("file"), v.get("start_line"), v.get("end_line")
                if not b.check_span(qid, repo, f, s1, e1):
                    continue
                read, new = gate(qid, kind, key(f, s1, e1), v.get("first_read")), dict(rec)
                b.derive(new, repo, f, s1, e1)
                new_gold, ans = (f, s1, e1), read["answers"]
                root = os.path.join(b.data, repo)
                alts = [x for x in rec.get("alternates", []) if is_lib(root, x[0])]
                golds = [g for g in [old_gold, *map(tuple, alts)] if is_lib(root, g[0])]
                joins = [key(*g) for g in golds if ans.get(key(*g)) is True and not overlaps(g, new_gold)]
                rivals = [r for r in rec.get("rivals", []) if ans.get(r) is not False and not overlaps(parse(r), new_gold)
                          and is_lib(root, parse(r)[0])]
                new["rivals"] = list(dict.fromkeys(rivals + joins))
                alts = [x for x in alts if key(*x) not in joins and ans.get(key(*x)) is not False]
                new.pop("alternates", None) if not alts else new.update(alternates=alts)
                new.update(question=v.get("question", rec["question"]), old_gold=key(*old_gold))
                if f == old_gold[0] and s1 <= old_gold[1] and e1 >= old_gold[2] and (s1, e1) != old_gold[1:]:
                    new["widened"] = True
                    widened.append(qid)
                out[s].append(new)
            elif kind == "REPLACE":
                n, nid = v.get("new", {}), qid + "-r9"
                gate(qid, kind, None, v.get("first_read"))
                if not b.check_span(nid, repo, n.get("file"), n.get("start_line"), n.get("end_line")):
                    continue
                gate(nid, "NEW", key(n["file"], n["start_line"], n["end_line"]), n.get("first_read"))
                new = {"id": nid, "language": rec["language"], "repo": repo}
                b.derive(new, repo, n["file"], n["start_line"], n["end_line"])
                new.update(question=n.get("question"), why=n.get("why"), rivals=[], replaces=qid)
                out[s].append(new)
                removed.append({"id": qid, "reason": v.get("reason") or f"test-file gold, no library re-point: replaced by {nid}"})
            elif kind == "REMOVE-VAGUE":
                gate(qid, kind, None, v.get("first_read"))
                removed.append({"id": qid, "reason": v.get("reason") or "vague: several spans answer equally"})
            else:
                b.bad.append(f"{qid}: unknown verdict {kind!r}")
    b.unread, b.ties = unread, ties
    return b, {"out": out, "removed": removed, "widened": widened, "n": sum(map(len, out.values())), "units": b.unit_sha}


def write_json(path, obj):
    with open(path, "x", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)
        fh.write("\n")


def freeze(a, res):
    os.makedirs(a.out, exist_ok=True)
    names = [*OUT_NAMES.values(), REMOVED, MANIFEST]
    taken = [n for n in names if os.path.exists(os.path.join(a.out, n))]
    if taken:
        return [f"{a.out}: already holds {taken}; frozen files are never overwritten"]
    for s, name in OUT_NAMES.items():
        write_json(os.path.join(a.out, name), {"about": f"r9 {s} questions (QAD19)", "queries": res["out"][s]})
    write_json(os.path.join(a.out, REMOVED), {"removed": res["removed"]})
    files = {n: sha(os.path.join(a.out, n)) for n in names[:4]}
    write_json(os.path.join(a.out, MANIFEST), {"files": files, "widened": res["widened"], "repairs_sha256": sha(a.repairs),
                                               "old": {n: sha(os.path.join(a.old_dir, n)) for n in OLD.values()},
                                               "index_sha256": sha(INDEX_PY), "units": dict(sorted(res["units"].items()))})
    return []


def verify(path, units_dir):
    """Re-hash the five r9 files, index.py against `index_sha256` and each repo's units-n file in `units_dir`."""
    m = load(path)
    want = {n: (os.path.join(os.path.dirname(os.path.abspath(path)), n), h) for n, h in m["files"].items()}
    want["index.py"] = (INDEX_PY, m.get("index_sha256"))
    want.update({os.path.basename(p): (p, h) for r, h in m.get("units", {}).items() for p in [units_n_path(units_dir, r)]})
    bad = [f"{n}: want {h} got {sha(p) if os.path.isfile(p) else 'missing'}"
           for n, (p, h) in want.items() if not os.path.isfile(p) or sha(p) != h]
    print("\n".join(["MANIFEST MISMATCH", *bad]) if bad else "MANIFEST OK")
    return 1 if bad else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    for m in ("--dry-run", "--freeze", "--verify"):
        mode.add_argument(m, action="store_true")
    p.add_argument("--repairs")
    p.add_argument("--reads")
    p.add_argument("--out", default=os.path.join(HERE, "..", "questions"))
    p.add_argument("--manifest")
    p.add_argument("--old-dir", default=SHARED)
    p.add_argument("--pins", help="JSON name -> sha256; default: the PF-B1 pins")
    p.add_argument("--data", default=os.path.join(SHARED, "data"))
    p.add_argument("--labels", default=os.path.join(SHARED, "query-labels-r6.json"))
    p.add_argument("--units-dir", default=os.path.join(HERE, "index-n"), help="folder of units-n-<repo>.json (QAD20)")
    a = p.parse_args(argv)
    if a.verify:
        return verify(a.manifest, a.units_dir) if a.manifest else p.error("--verify needs --manifest")
    if not a.repairs:
        p.error("--dry-run and --freeze need --repairs")
    b, res = build(a)
    counts = f"n={res['n'] if res else 0} unread={len(getattr(b, 'unread', []))} ties={len(getattr(b, 'ties', []))}"
    if a.freeze:
        b.bad += [f"{q}: needs a second blind read; none found" for q in getattr(b, "unread", [])]
        b.bad += [f"{q}: reads disagree with no settling third read or owner ruling" for q in getattr(b, "ties", [])]
    if not b.bad and a.freeze:
        b.bad = freeze(a, res)
    if b.bad:
        print("\n".join([*b.bad, f"REFUSED {len(b.bad)} {counts}"]))
        return 1
    print(f"FROZEN {counts} widened={','.join(res['widened'])}" if a.freeze else f"DRY-RUN OK {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
