"""P4 Semble prototype: scoring. Runs in p4-chunking/.venv-app (`python -I -B`), imports
shared/retrieval.py read-only for the hit rules (is_hit :136, strict_hit :183, span_hit :891).

  score.py baseline            step 0: recompute our saved 6d strict span-hit@5 (must be 99/23/28)
                               and our shared-line hit@5 for 6d and 6-base
  score.py report <results>    every table of the report, Semble next to ours
"""
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
SHARED = os.path.join(P4, "shared")
sys.path.insert(0, SHARED)
from retrieval import is_hit, span_hit  # noqa: E402

RUN = os.path.join(SHARED, "data", "runs", "20261120-152608-p4-r7-bge-gate", "run-1")
SETS = (("github", "queries-r7-github.json", 40), ("heldout", "queries-r6-heldout.json", 40),
        ("dev", "queries-r5.json", 120))
EXPECTED_STRICT = {"dev": 99, "heldout": 23, "github": 28}
MAX_BYTES = 50_000  # the app's walker skips bigger files (codebase-intelligence core/ingestion/walker.py:207)
LANGS = ("python", "javascript", "typescript", "tsx")
# Test-path rule (pre-registered): a path part is `test`, `tests`, `__tests__`, `testing`, or the file
# name has `.test.` / `.spec.` / starts with `test_` / ends with `_test.<ext>`.
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|testing)/|(^|/)test_[^/]*$|_test\.[^/.]+$|\.(test|spec)\.[^/]+$")


def is_test_path(path):
    return bool(TEST_RE.search(path))


def load_questions():
    """{set: [small records]}; read once."""
    out = {}
    for name, fname, n in SETS:
        with open(os.path.join(SHARED, fname)) as fh:
            qs = json.load(fh)["queries"]
        if len(qs) != n:
            raise SystemExit(f"BRIEF-WRONG {fname} has {len(qs)} questions, not {n}")
        out[name] = [{k: q[k] for k in ("id", "language", "repo", "file", "start_line", "end_line", "question")}
                     for q in qs]
    return out


def load_ours(step):
    with open(os.path.join(RUN, f"{step}.json")) as fh:
        d = json.load(fh)
    return {name: d[name]["ranked"] for name, _, _ in SETS}


def hit5(q, ranked, hit=is_hit, k=5):
    return any(hit(c, q) for c in ranked[:k])


def baseline():
    qs = load_questions()
    d6, base = load_ours("6d"), load_ours("6-base")
    bad = 0
    for name, _, n in SETS:
        strict = sum(hit5(q, d6[name][q["id"]], span_hit) for q in qs[name])
        line6d = sum(hit5(q, d6[name][q["id"]]) for q in qs[name])
        lineb = sum(hit5(q, base[name][q["id"]]) for q in qs[name])
        ok = strict == EXPECTED_STRICT[name]
        bad += not ok
        print(f"{name:8s} 6d strict span-hit@5 {strict}/{n} (saved {EXPECTED_STRICT[name]}) {'OK' if ok else 'MISMATCH'}"
              f" | 6d shared-line hit@5 {line6d}/{n} | 6-base shared-line hit@5 {lineb}/{n}")
    if bad:
        print("BASELINE MISMATCH")
        return 1
    print("BASELINE OK")
    return 0


def load_results(path):
    """{qid: row} from a Semble results file (header line skipped)."""
    rows = {}
    with open(path) as fh:
        header = json.loads(fh.readline())
        for line in fh:
            r = json.loads(line)
            rows[r["id"]] = r
    return header, rows


def pct(a, n):
    return f"{a}/{n} ({100 * a / n:.0f}%)" if n else "0/0"


def report(path):
    header, sem = load_results(path)
    with open(path.replace("results-", "state-").replace(".jsonl", "-procs.json")) as fh:
        state = json.load(fh)
    header["indexed_files"] = {r: v["indexed_files"] for r, v in state.items() if r != "_proc"}
    qs = load_questions()
    d6, base = load_ours("6d"), load_ours("6-base")
    allq = {name: qs[name] for name, _, _ in SETS}
    missing = [q["id"] for name in allq for q in allq[name] if q["id"] not in sem]
    groups = [("80 untuned (github+heldout)", allq["github"] + allq["heldout"]), ("github 40", allq["github"]),
              ("heldout 40", allq["heldout"]), ("dev 120", allq["dev"]),
              ("all 200", allq["github"] + allq["heldout"] + allq["dev"])]
    set_of = {q["id"]: name for name in allq for q in allq[name]}

    def ours(q, which):
        return (d6 if which == "6d" else base)[set_of[q["id"]]][q["id"]]

    def row(q):
        s = sem.get(q["id"])
        sr = s["results"] if s and "results" in s else []
        s5 = s["top5"] if s and "top5" in s else []
        return {"sem5": hit5(q, s5), "sem10": hit5(q, sr, k=10), "d6": hit5(q, ours(q, "6d")),
                "d6s": hit5(q, ours(q, "6d"), span_hit), "base": hit5(q, ours(q, "6-base"))}

    rows = {q["id"]: row(q) for name in allq for q in allq[name]}
    cols = ("sem5", "d6", "d6s", "base", "sem10")
    head = ("| Set | n | Semble shared-line hit@5 | Ours 6d shared-line hit@5 | Ours 6d strict span-hit@5 "
            "| Ours 6-base shared-line hit@5 | Semble recall@10 |\n|---|---|---|---|---|---|---|")

    def table(filter_fn=lambda q: True):
        lines = [head]
        for label, group in groups:
            g = [q for q in group if filter_fn(q)]
            lines.append(f"| {label} | {len(g)} | " + " | ".join(pct(sum(rows[q['id']][c] for q in g), len(g))
                                                            for c in cols) + " |")
        return "\n".join(lines)

    out = [f"Results file: `{os.path.relpath(path, P4)}`; fingerprint {header.get('fp12')}; "
           f"questions with a Semble row: {len(sem)}; missing: {missing or 'none'}",
           f"Semble rows marked not run: {[k for k, v in sem.items() if 'results' not in v] or 'none'}", "",
           "### Main table", "", table(), ""]
    test_q = [q for name in allq for q in allq[name] if is_test_path(q["file"])]
    out += ["### Answers in test files", "",
            f"Path rule: `{TEST_RE.pattern}` on the gold file path. Questions: {len(test_q)} "
            + str({n: sum(1 for q in test_q if set_of[q['id']] == n) for n in allq}), "",
            "| id | gold file | Semble hit@5 | Ours 6d hit@5 | Ours 6d strict |", "|---|---|---|---|---|"]
    for q in test_q:
        r = rows[q["id"]]
        out.append(f"| {q['id']} | {q['repo']}/{q['file']} | {'yes' if r['sem5'] else 'no'} | "
                   f"{'yes' if r['d6'] else 'no'} | {'yes' if r['d6s'] else 'no'} |")
    out += ["", f"Totals: Semble {sum(rows[q['id']]['sem5'] for q in test_q)}/{len(test_q)}, "
            f"ours 6d {sum(rows[q['id']]['d6'] for q in test_q)}/{len(test_q)}", "",
            "Main table without the test-file questions:", "", table(lambda q: not is_test_path(q["file"])), ""]
    untuned = allq["github"] + allq["heldout"]
    out += ["### Per language, 80 untuned", "", "| Language | n | Semble hit@5 | Ours 6d hit@5 | Ours 6d strict |",
            "|---|---|---|---|---|"]
    for lang in LANGS:
        g = [q for q in untuned if q["language"] == lang]
        out.append(f"| {lang} | {len(g)} | {pct(sum(rows[q['id']]['sem5'] for q in g), len(g))} | "
                   f"{pct(sum(rows[q['id']]['d6'] for q in g), len(g))} | {pct(sum(rows[q['id']]['d6s'] for q in g), len(g))} |")
    # code size: lines = end-start+1 over top 5; characters = Semble's returned characters / our window
    # characters measured from the pinned file text (lines start..end joined with newlines)
    cache = {}

    def file_lines(repo, f):
        k = (repo, f)
        if k not in cache:
            with open(os.path.join(SHARED, "data", repo, f), encoding="utf-8", errors="replace") as fh:
                cache[k] = fh.read().split("\n")
        return cache[k]

    def size(items, chars_key=None):
        ln = sum(c["end_line"] - c["start_line"] + 1 for c in items)
        if chars_key:
            ch = sum(c[chars_key] for c in items)
        else:
            ch = sum(len("\n".join(file_lines(c["repo"], c["file"])[c["start_line"] - 1:c["end_line"]])) for c in items)
        return ln, ch

    out += ["", "### Returned code size in the top 5 (per question, all 200)", "",
            "| System | median lines | mean lines | median characters | mean characters |", "|---|---|---|---|---|"]
    allqs = untuned + allq["dev"]
    for label, fn in (("Semble", lambda q: size(sem[q["id"]].get("top5", []), "chars")),
                      ("Ours 6d (lines start..end)", lambda q: size(ours(q, "6d")[:5])),
                      ("Ours 6d (lines read, start..read_end)",
                       lambda q: size([dict(c, end_line=c["read_end_line"]) for c in ours(q, "6d")[:5]]))):
        vals = [fn(q) for q in allqs]
        L, C = [v[0] for v in vals], [v[1] for v in vals]
        out.append(f"| {label} | {statistics.median(L):.0f} | {statistics.mean(L):.1f} | "
                   f"{statistics.median(C):.0f} | {statistics.mean(C):.0f} |")
    out += ["", "### Wins and losses (shared-line hit@5, Semble vs ours 6d)", ""]
    for name in ("github", "heldout", "dev"):
        sw = [q["id"] for q in allq[name] if rows[q["id"]]["sem5"] and not rows[q["id"]]["d6"]]
        ow = [q["id"] for q in allq[name] if rows[q["id"]]["d6"] and not rows[q["id"]]["sem5"]]
        out.append(f"- {name}: Semble finds, 6d misses ({len(sw)}): {', '.join(sw) or 'none'}")
        out.append(f"- {name}: 6d finds, Semble misses ({len(ow)}): {', '.join(ow) or 'none'}")
    out += ["", "### Unreachable answers", ""]
    indexed = header.get("indexed_files", {})
    big = []
    for q in allqs:
        sz = os.path.getsize(os.path.join(SHARED, "data", q["repo"], q["file"]))
        if sz > MAX_BYTES:
            big.append((q["id"], q["repo"], q["file"], sz))
    sem_missing = [q["id"] for q in allqs if indexed and q["file"] not in set(indexed.get(q["repo"], []))]
    out.append(f"- Gold files over {MAX_BYTES} bytes (our walker skips, walker.py:207): "
               + (", ".join(f"{i} ({r}/{f}, {s} B, Semble indexed: "
                            f"{'yes' if f in set(indexed.get(r, [])) else 'no'})" for i, r, f, s in big) or "none"))
    out.append(f"- Gold files Semble did not index: {', '.join(sem_missing) or 'none'}")
    diff = [q["id"] for q in allqs if [(c["file"], c["start_line"]) for c in sem[q["id"]]["top5"]]
            != [(c["file"], c["start_line"]) for c in sem[q["id"]]["results"][:5]]]
    out += ["", "### Checks", "",
            f"- Questions whose top_k=5 list differs from the first 5 of the top_k=10 list: {len(diff)} {diff}"]
    from retrieval import LIMIT, pinned_offsets
    offsets = pinned_offsets()
    toks = []
    for q in allqs:
        for c in sem[q["id"]]["top5"]:
            text = "\n".join(file_lines(c["repo"], c["file"])[c["start_line"] - 1:c["end_line"]])
            toks.append((len(offsets(text)), q["id"], c["file"], c["start_line"], c["end_line"]))
    top = max(toks)
    over = [x for x in toks if x[0] > LIMIT - 2]
    lines5 = [c["end_line"] - c["start_line"] + 1 for q in allqs for c in sem[q["id"]]["top5"]]
    out.append(f"- Semble top-5 pieces: {len(toks)}; largest {max(lines5)} lines; whole-line token count with our "
               f"pinned tokenizer: max {top[0]} ({top[1]} {top[2]}:{top[3]}-{top[4]}), over our read limit "
               f"{LIMIT - 2} content tokens: {len(over)} -> strict span-hit for Semble "
               + ("equals shared-line hit@5 (no piece is cut)" if not over else "not applicable"))
    print("\n".join(out))
    return 0 if not missing else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["baseline"]:
        sys.exit(baseline())
    if sys.argv[1:2] == ["report"]:
        sys.exit(report(sys.argv[2]))
    sys.exit(__doc__)
