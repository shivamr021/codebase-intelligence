"""Seam S-IDX (PF section G, QAD19): row N, the index of library code only, every piece in whole lines.
`build_row_n(root)` = row h's units (coverage.h_units) over the walked plus re-added files that pass
`is_library_file`, each piece's text in whole lines (no mid-line app text), units over 512 tokens cut into
line windows that the model reads to the end, name header counted. `gate_n(root, pieces)` = coverage.gate's report over `library_files`, checked by `test_signal`.
QAD20 (one index): `units_n(root)` = that unit pass; `index.py --write-units --out D ROOT [ROOT ...]` writes one stamped
write-once `D/units-n-<repo>.json` per checkout; `load_units_n(D, repo, root)` reads it back, refusing a stale stamp."""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "..", "shared"))
if SHARED not in sys.path:
    sys.path.append(SHARED)
import retrieval as R  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load("lane_index_coverage", os.path.join(HERE, "..", "coverage", "coverage.py"))  # read only, never edited
L = _load("lane_index_library", os.path.join(HERE, "library.py"))
_TOOLS = {}


def _tools():
    """(token count, content offsets), the pinned tokenizer, built once."""
    if not _TOOLS:
        _TOOLS.update(count=C.E.counter(), offsets=R.pinned_offsets())
    return _TOOLS["count"], _TOOLS["offsets"]


def library_infos(root):
    """Row N's files: the skip-lists-off walk plus the re-add (coverage.walk_all, coverage.py:142-155), then
    `is_library_file` on that final list, so a re-added test file is dropped too."""
    walked, added, _ = C.walk_all(root, C.code_files(root))
    return [i for i in walked + added if L.is_library_file(i["rel_path"], root)]


def finalize_n(repo, root, units, count):
    """coverage.finalize with whole lines: a unit at or under the limit keeps its whole-line `text` (it stands in for
    the app's `chunk_text` in resolve_texts); a unit over it is cut into line windows by line-windows' splitter,
    each window sized with the name header windows 2+ carry (build_arm puts it on after sizing, retrieval.py:426-429)."""
    sources, split, chunks = {}, C.E.line_windows(), []
    for n, u in enumerate(units):
        base = {"repo": repo, "file": u["file"], "name": u["name"], "language": u["language"],
                "unit_start": u["start_line"], "kind": u.get("kind"), "part": u.get("part"), "unit": n}
        if "app_name" in u:  # as build_arm (retrieval.py:417): resolve_texts keys on the app's name
            base["app_name"] = u["app_name"]
        if u["tokens"] <= R.LIMIT:
            chunks.append(dict(base, start_line=u["start_line"], end_line=u["end_line"], text=None))
            continue
        if u["file"] not in sources:
            sources[u["file"]] = "\n".join(C.read_lines(os.path.join(root, u["file"])))
        head = R.name_header(u["file"], u["name"]) + "\n"
        windows = split(lambda text: count(head + text), 0, u["language"])(
            sources[u["file"]], u["start_line"], u["end_line"], R.LIMIT)
        for i, (start, end, text) in enumerate(windows):
            chunks.append(dict(base, start_line=start, end_line=end, text=head + text if i else text))
    return R.resolve_texts({"chunks": chunks}, {"chunks": [dict(u, repo=repo) for u in units]})  # text, not chunk_text


def units_n(root, repo=None):
    """Row N's unit pass (QAD20): the list `build_row_n` finalizes, so piece `p` belongs to `units[p["unit"]]`."""
    count, _ = _tools()
    repo = repo or os.path.basename(os.path.realpath(root))
    with C.mirror.patched(C, finalize=finalize_n):  # h_units' own pass (coverage.py:272) sees whole lines too
        return C.h_units(root, repo, library_infos(root), count)


def build_row_n(root, repo=None):
    """Row N's pieces (dicts as coverage.py's row h chunks), for one checkout."""
    count, _ = _tools()
    repo = repo or os.path.basename(os.path.realpath(root))
    return finalize_n(repo, root, units_n(root, repo), count)


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def stamp(root, repo, units):
    """The units-n stamp (QAD20): sha256 of index.py and of the 5 files it loads, the checkout's git HEAD, and the
    units' fingerprint (retrieval.py:372-376); any change to one of these can change the unit pass."""
    deps = {"coverage/coverage.py": C, "fixplan/library.py": L, "index/mirror.py": C.mirror, "index/engine.py": C.E,
            "shared/retrieval.py": R}
    head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], check=True, capture_output=True, text=True)
    return {"index_sha256": _sha(os.path.abspath(__file__)), "deps_sha256": {k: _sha(m.__file__) for k, m in deps.items()},
            "repo_head": head.stdout.strip(), "units_sha256": R.units_fingerprint([(repo, {"units": units})])}


def write_units(out, roots):
    """One stamped units-n file per checkout, `out/units-n-<basename>.json`, opened write-once like questions.py:228-231.
    Refuses (returns the reasons, writes nothing) when a target exists or two checkouts share a basename."""
    names = [f"units-n-{os.path.basename(os.path.realpath(r))}.json" for r in roots]
    taken = sorted({n for n in names if os.path.exists(os.path.join(out, n))})
    if taken or len(set(names)) < len(names):
        return [f"{out}: already holds {taken}; units-n files are never overwritten" if taken
                else f"two checkouts share one units-n name: {names}"]
    docs = []
    for root, name in zip(roots, names):  # every pass and stamp first, so a failing checkout leaves no partial folder
        repo = name[len("units-n-"):-len(".json")]
        units = units_n(root, repo)
        docs.append((name, {"units": units, **stamp(root, repo, units)}))
    os.makedirs(out, exist_ok=True)
    for name, doc in docs:
        with open(os.path.join(out, name), "x", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
    return []


def load_units_n(units_dir, repo, root):
    """The units of `units_dir/units-n-<repo>.json`. Raises ValueError naming the file when it is missing or not a
    units-n document, or when a stamp field differs from the live value: index.py and its deps re-hashed, HEAD re-read
    from `root`, the fingerprint re-computed over the file's own units (DESIGN-ONEINDEX.md:72 wording)."""
    name = f"units-n-{repo}.json"
    path = os.path.join(units_dir, name)
    if not os.path.isfile(path):
        raise ValueError(f"{name} is missing from {units_dir}")
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except ValueError as err:
        raise ValueError(f"{name} is not JSON: {err}") from None
    if not isinstance(doc, dict) or not isinstance(doc.get("units"), list):
        raise ValueError(f"{name} holds no `units` list")
    for field, live in stamp(root, repo, doc["units"]).items():
        if doc.get(field) != live:
            raise ValueError(f"{name} stamp {field} is stale")
    return doc["units"]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write one stamped write-once units-n file per checkout (QAD20).")
    ap.add_argument("--write-units", action="store_true", required=True)
    ap.add_argument("--out", required=True, help="folder for units-n-<repo>.json")
    ap.add_argument("roots", nargs="+", help="corpus checkouts (git work trees)")
    a = ap.parse_args(argv)
    errors = write_units(a.out, a.roots)
    for err in errors:
        print(f"REFUSED {err}", file=sys.stderr)
    if not errors:
        print(f"WROTE {len(a.roots)} units-n files to {a.out}")
    return 1 if errors else 0


def gate_n(root, pieces):
    """coverage.gate (coverage.py:316) with its file list swapped for `library_files(root)` (QAD19: the gate counts
    only library files), lines read by coverage.read_lines; a library file with a piece counts as chunked, so one with
    none is lost as not-walked. `nonblank` is the library-line count of record (PF:259). Added keys:
    `test_files_indexed` (piece files that are not library files, never counted), `test_signal_failures` (library
    files `test_signal` flags outside its allow-list), and `passed` (0 lost lines, gap18 0, both lists empty)."""
    count, offsets = _tools()
    libs = L.library_files(root)
    keep = set(libs)
    lib_pieces = [p for p in pieces if p["file"] in keep]
    files = sorted({p["file"] for p in lib_pieces})
    with C.mirror.patched(C, code_files=lambda _root: libs):
        out = C.gate(root, {"chunks": lib_pieces, "walked": files, "added": []}, offsets, count)
    out["test_files_indexed"] = sorted({p["file"] for p in pieces} - keep)
    out["test_signal_failures"] = [rel for rel in libs if not L.test_signal(rel, root)]
    out["passed"] = not (any(out["lost"].values()) or out["gap18"] or out["test_files_indexed"]
                         or out["test_signal_failures"])
    return out


if __name__ == "__main__":
    sys.exit(main())
