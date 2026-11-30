"""D4 one-shot builder: the r10 docstring guard set. Never scored as unseen; never mixed into the r10 candidates.

Fixed rule (set in LANE-R8-STEP0 before the build):
- Eligible: a library function or method (fixplan/library.py is_library_file) with a docstring (Python: the first
  statement is a string) or a JSDoc block (/** ... */ ending on the line right above it, JS/TS); the docstring's
  first sentence has 6 or more words; its body span is 30 lines or fewer.
- Record: question = that first sentence; gold = the body span (the function's units-n start..end lines); the same
  fields as an r10 candidate record; "kind": "docstring-check"; ids DOC-<repo>-NN.
- Per repo, the first 20 by sha256("<repo>:<file>:<start>") order; fewer eligible -> all of them.
- Checks 1-6 are not applied; overlap with r9 gold is allowed.
Functions come from index-n/units-n-<repo>.json (node types below). No search code is imported, so "position"
(computed by retrieval.span_position for candidates) is null here.
Run: .venv-app/bin/python -I build_docstring_set.py
"""
import ast
import hashlib
import json
import os
import re
import sys
import textwrap
from collections import Counter

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
QDIR = os.path.dirname(HERE)
FIX = os.path.join(os.path.dirname(QDIR), "fixplan")
DATA = os.path.realpath(os.path.join(QDIR, "..", "..", "shared", "data"))
sys.path.append(FIX)
from library import is_library_file  # noqa: E402

REPOS = ("chartjs", "excalidraw", "flask", "requests", "zod")
FUNC_TYPES = {"function_definition", "function_declaration", "method_definition", "arrow_function"}
CAP, PICK, MIN_WORDS = 30, 20, 6
OUT = os.path.join(HERE, "queries-r10-docstring.json")
IDENT = re.compile(r"`([^`]+)`|\b([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)\b")
STOP_LINE = re.compile(r"^(@|:param|:return|:rtype|:raises|:type|\.\. |>>>)")


def lines_of(repo, rel):
    with open(os.path.join(DATA, repo, rel), encoding="utf-8", errors="replace", newline="") as fh:
        ls = fh.read().split("\n")
    return ls[:-1] if ls and ls[-1] == "" else ls


def is_lib(repo, rel):
    try:
        return is_library_file(rel, os.path.join(DATA, repo))
    except ValueError:
        return False


def first_sentence(text_lines):
    para = []
    for raw in text_lines:
        line = raw.strip()
        if not line or STOP_LINE.match(line):
            if para:
                break
            continue
        para.append(line)
    text = " ".join(para).strip()
    m = re.match(r"^(.+?[.!?])(?=\s|$)", text)
    return (m.group(1) if m else text).strip()


def py_doc(src_lines):
    try:
        tree = ast.parse(textwrap.dedent("\n".join(src_lines)))
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                return b[0].value.value.split("\n")
            return None
    return None


def jsdoc_above(ls, start):
    i = start - 2  # 0-based index of the line right above the function
    if i < 0 or not ls[i].strip().endswith("*/"):
        return None
    j = i
    while j >= 0 and "/*" not in ls[j]:
        j -= 1
    if j < 0 or not ls[j].strip().startswith("/**"):
        return None
    body = []
    for k in range(j, i + 1):
        t = ls[k].strip()
        t = t[3:] if t.startswith("/**") else t
        t = t[:-2] if t.endswith("*/") else t
        t = t.strip()
        t = t[1:].strip() if t.startswith("*") else t
        body.append(t)
    return body


def identifier_like(tok):  # product/file names like Chart.js are not code identifiers
    if re.search(r"\.(js|ts|py)$", tok, re.I):
        return False
    return "_" in tok or "." in tok or re.search(r"[a-z][A-Z]", tok) is not None


def shared_ids(question, gold_text):
    out = []
    for m in IDENT.finditer(question):
        tok = m.group(1) or m.group(2)
        if (m.group(1) or identifier_like(tok)) and re.search(r"(?<![A-Za-z0-9_])" + re.escape(tok) + r"(?![A-Za-z0-9_])", gold_text):
            out.append(tok)
    return list(dict.fromkeys(out))


def main():
    records, counts = [], {}
    for repo in REPOS:
        with open(os.path.join(FIX, "index-n", f"units-n-{repo}.json"), encoding="utf-8") as fh:
            units = json.load(fh)["units"]
        by_file = {}
        for u in units:
            by_file.setdefault(u["file"], []).append(u)
        seen, eligible, cache, libc = set(), [], {}, {}
        for u in units:
            if u.get("node_type") not in FUNC_TYPES or u["kind"] not in ("unit", "method"):
                continue
            f, s, e = u["file"], int(u["start_line"]), int(u["end_line"])
            if (f, s, e) in seen or e - s + 1 > CAP:
                continue
            seen.add((f, s, e))
            if f not in libc:
                libc[f] = is_lib(repo, f)
            if not libc[f]:
                continue
            if f not in cache:
                cache[f] = lines_of(repo, f)
            ls = cache[f]
            doc = py_doc(ls[s - 1:e]) if u["language"] == "python" else jsdoc_above(ls, s)
            if not doc:
                continue
            sent = first_sentence(doc)
            if len(sent.split()) < MIN_WORDS:
                continue
            eligible.append((hashlib.sha256(f"{repo}:{f}:{s}".encode()).hexdigest(), f, s, e, u, sent))
        eligible.sort(key=lambda t: t[0])
        picked = eligible[:PICK]
        counts[repo] = {"eligible": len(eligible), "picked": len(picked)}
        for n, (_, f, s, e, u, sent) in enumerate(picked, 1):
            held = [x for x in by_file[f] if int(x["start_line"]) <= s and e <= int(x["end_line"])]
            h = min(held, key=lambda x: int(x["end_line"]) - int(x["start_line"]))
            gold_text = "\n".join(cache[f][s - 1:e])
            records.append({"id": f"DOC-{repo}-{n:02d}", "language": h["language"], "repo": repo, "file": f,
                            "unit": h["name"], "unit_start": int(h["start_line"]), "unit_end": int(h["end_line"]),
                            "unit_tokens": int(h["tokens"]), "position": None, "start_line": s, "end_line": e,
                            "question": sent, "why": f"first docstring sentence of {u['name']}; gold = its body span",
                            "shared_identifiers": shared_ids(sent, gold_text), "status": "guard",
                            "kind": "docstring-check"})
    with open(OUT, "x", encoding="utf-8") as fh:
        json.dump({"about": "r10 docstring guard set (D4); never scored as unseen, never mixed into r10 candidates",
                   "rule": __doc__.split("Fixed rule", 1)[1].split("Run:", 1)[0].strip(), "counts": counts,
                   "queries": records}, fh, indent=1)
        fh.write("\n")
    for repo in REPOS:
        print(f"{repo}: eligible={counts[repo]['eligible']} picked={counts[repo]['picked']}")
    print(f"total={len(records)} langs={dict(Counter(r['language'] for r in records))} wrote={OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
