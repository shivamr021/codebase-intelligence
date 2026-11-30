"""Lane RT-Q: red tests for question repair (P1) at seam S-Q, the `questions.py` CLI (`--dry-run`, `--freeze`) run by
path on a temp folder: three small pinned old question files, a repairs draft, blind read records (`--reads`), vague
labels and a tiny corpus (temp git repos plus stamped `units-n-<repo>.json`, QAD20; a garbage `units-<repo>.json` beside
it is never opened). No mocks. Expected values are literals worked out by hand from the fixture: files have 1400 lines
(`App.tsx` 10010), line n reads `  const v<n> = "alpha beta gamma delta";` (15 tokens, 12 in a run), blank for n % 100 in 1..3.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_questions.py"""
import copy, hashlib, importlib.util, json, os, re, subprocess, sys  # noqa: E401

import pytest

QPY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions.py")
_h = importlib.util.spec_from_file_location("s0_units_n", os.path.join(os.path.dirname(QPY), "test_units_n.py"))
_h.loader.exec_module(H := importlib.util.module_from_spec(_h))  # units-n stamp helpers (`stamp`, `git`), by path
OLD = {"dev": "queries-r5.json", "heldout": "queries-r6-heldout.json", "github": "queries-r7-github.json"}
R9 = ["queries-r9-dev.json", "queries-r9-heldout.json", "queries-r9-github.json", "questions-removed-r9.json",
      "MANIFEST-r9.json"]
EX, V4, STICKY = "packages/excalidraw/components/", "packages/zod/src/v4/core/util.ts", "packages/element/src/stickyNote.ts"
LANG = {".py": "python", ".js": "javascript", ".ts": "typescript", ".tsx": "tsx"}
FIVE = ("unit", "unit_start", "unit_end", "unit_tokens", "position")  # QAD20: a KEEP re-derives these from units-n
KEPT = {"R4-python-04": "past", "R5-python-02": "inside", "R7-tsx-03": "past"}  # 4..64: 61 x 12 > 512; 4..41: 456 tokens


def q(qid, repo, file, s, e, **more):
    return {"id": qid, "language": LANG[os.path.splitext(file)[1]], "repo": repo, "file": file, "unit": "old",
            "unit_start": s, "unit_end": e, "unit_tokens": 9, "position": "inside", "start_line": s, "end_line": e,
            "question": f"Old stem of {qid}?", "why": "w", **more}


OLDQ = {"dev": [q("R5-python-03", "flask", "src/flask/testing.py", 95, 99),
                q("R5-python-02", "requests", "src/requests/exceptions.py", 40, 41),
                q("R4-python-04", "requests", "docs/_themes/flask_theme_support.py", 65, 65),
                q("R4-javascript-04", "excalidraw", "scripts/woff2/woff2-vite-plugins.js", 77, 92),
                q("R4-tsx-14", "zod", "packages/docs/components/blog-toc.tsx", 76, 78),
                q("R5-tsx-07", "excalidraw", "packages/excalidraw/tests/stickyNotes.test.tsx", 804, 809),
                q("R4-tsx-01", "excalidraw", "packages/excalidraw/tests/pixelSnap.test.tsx", 248, 254),
                q("R5-python-10", "requests", "tests/testserver/server.py", 61, 65),
                q("R4-python-01", "flask", "src/flask/views.py", 44, 45)],
        "heldout": [q("R6-tsx-09", "excalidraw", EX + "Stats/stats.test.tsx", 556, 559, alternates=[
                        [EX + "Stats/MultiDimension.tsx", 503, 504], [EX + "Stats/stats.test.tsx", 560, 563]]),
                    q("R6-tsx-03", "excalidraw", "packages/excalidraw/tests/dragCreate.test.tsx", 519, 529)],
        "github": [q("R7-tsx-03", "excalidraw", EX + "LayerUI.tsx", 490, 495, rivals=[EX + "LayerUI.tsx:502-502"]),
                   q("R7-tsx-04", "excalidraw", EX + "Actions.tsx", 172, 176,
                     rivals=[EX + "shapeActionPredicates.ts:64-77", EX + "LayerUI.tsx:502-502"]),
                   q("R7-typescript-02", "zod", V4, 327, 334, alternates=[[V4, 340, 345]])]}
BY_ID = {r["id"]: r for rs in OLDQ.values() for r in rs}
rp = lambda f, s, e, **more: {"verdict": "REPOINT", "file": f, "start_line": s, "end_line": e, **more}  # noqa: E731
new = lambda f, s, e: {"verdict": "REPLACE", "new": {"file": f, "start_line": s, "end_line": e, "question": "New?", "why": "w"}}  # noqa: E731,E501
REPAIRS = {"R4-python-04": {"verdict": "KEEP"}, "R4-javascript-04": rp("scripts/woff2/woff2-vite-plugins.js", 77, 106),
           "R4-tsx-14": rp("packages/docs/components/blog-toc.tsx", 73, 78),
           "R5-tsx-07": rp(STICKY, 406, 423, question="How is a sticky note's font size normalised?"),
           "R6-tsx-09": rp(EX + "Stats/MultiDimension.tsx", 503, 504), "R6-tsx-03": rp(EX + "App.tsx", 9958, 9976),
           "R7-tsx-04": rp(EX + "shapeActionPredicates.ts", 64, 79),
           "R7-typescript-02": rp("packages/zod/src/v3/types.ts", 1354, 1361), "R4-tsx-01": new(EX + "App.tsx", 9000, 9010),
           "R5-python-10": new("src/requests/models.py", 300, 310), "R4-python-01": {"verdict": "REMOVE-VAGUE"}}
# Second (and first) reads: id -> (answers for candidates besides the proposed gold, which always answers; category)
READS = {"R5-python-02": ({}, "one"), "R4-python-04": ({}, "one"), "R7-tsx-03": ({EX + "LayerUI.tsx:502-502": False}, "one"),
         "R4-javascript-04": ({"scripts/woff2/woff2-vite-plugins.js:77-92": True}, "one"),
         "R4-tsx-14": ({"packages/docs/components/blog-toc.tsx:76-78": True}, "one"), "R5-tsx-07": ({}, "one"),
         "R6-tsx-09": ({}, "one"), "R6-tsx-03": ({}, "one"),
         "R7-tsx-04": ({EX + "shapeActionPredicates.ts:64-77": True, EX + "LayerUI.tsx:502-502": True,
                        EX + "Actions.tsx:172-176": False}, "one"),
         "R7-typescript-02": ({V4 + ":327-334": True, V4 + ":340-345": False}, "one"), "R4-tsx-01": ({}, "none"),
         "R4-tsx-01-r9": ({}, "one"), "R5-python-10": ({}, "none"), "R5-python-10-r9": ({}, "one"),
         "R4-python-01": ({"src/flask/views.py:44-45": True, "src/flask/views.py:66-76": True}, "several")}
UNITS = {STICKY: [("getFontSize", 300, 399, 700), ("newStickyNote", 400, 430, 260)],
         EX + "App.tsx": [("renderStaticScene", 9000, 9100, 900), ("App", 9700, 10000, 3100)]}
FILES = {(r["repo"], f) for r in BY_ID.values() for f in re.findall(r"[\w./-]+\.(?:py|js|tsx?)\b", json.dumps(
    [r, REPAIRS.get(r["id"]), READS.get(r["id"]), READS.get(r["id"] + "-r9")]))}


def read_of(qid, rep, extra, category):
    """A read: the proposed gold (re-point span, new span, else the kept old gold) answers; removals have none."""
    base = qid.removesuffix("-r9")
    v = rep.get(base, {})
    verdict = v.get("verdict")
    g = v["new"] if qid != base else v if verdict == "REPOINT" else None if verdict in ("REPLACE", "REMOVE-VAGUE") else BY_ID[qid]
    return {"answers": {**({f'{g["file"]}:{g["start_line"]}-{g["end_line"]}': True} if g else {}), **extra}, "category": category}


sha = lambda path: hashlib.sha256(open(path, "rb").read()).hexdigest()  # noqa: E731


class World:
    """The temp folder. `reads` replaces the second reads, `first` the first reads, `leak` edits one read record."""

    def __init__(self, tmp, repairs=None, reads=None, first=None, leak=None):
        rep, rd, first = copy.deepcopy(REPAIRS if repairs is None else repairs), READS if reads is None else reads, first or READS
        self.root, self.data, self.old, self.reads, self.out = tmp, tmp / "data", tmp / "old", tmp / "reads", tmp / "out"
        for d in (self.old, self.reads, self.out):
            d.mkdir(parents=True)
        for repo in {r for r, _ in FILES}:
            files = {f: 10010 if f.endswith("App.tsx") else 1400 for r, f in FILES if r == repo}
            for f, n in files.items():
                (self.data / repo / f).parent.mkdir(parents=True, exist_ok=True)
                (self.data / repo / f).write_text("".join("\n" if i % 100 in (1, 2, 3) else
                                                          f'  const v{i} = "alpha beta gamma delta";\n' for i in range(1, n + 1)))
            units = [{"file": f, "language": LANG[os.path.splitext(f)[1]], "node_type": "function_definition", "name": u[0],
                      "start_line": u[1], "end_line": u[2], "tokens": u[3]}
                     for f, n in files.items() for u in UNITS.get(f, [("whole", 4, n, 99)])]
            subprocess.run(["git", "init", "-q", str(self.data / repo)], check=True)
            [H.git(self.data / repo, *a) for a in (("add", "--", *files), ("commit", "-q", "-m", "corpus"))]  # a HEAD to stamp
            (self.data / f"units-n-{repo}.json").write_text(json.dumps({"units": units, **H.stamp(self.data / repo, repo, units)}))
            (self.data / f"units-{repo}.json").write_bytes(b"{not json: P4 never opens the old units lists")
        for s, name in OLD.items():
            (self.old / name).write_text(json.dumps({"about": f"tiny {s} fixture", "queries": OLDQ[s]}, indent=1))
        self.pins, self.labels, self.repairs = tmp / "pins.json", tmp / "labels.json", tmp / "question-repairs-r9.json"
        self.pins.write_text(json.dumps({name: sha(self.old / name) for name in OLD.values()}))
        self.labels.write_text(json.dumps({"queries": {"R5-python-02": {"label": "vague", "confidence": "sure"}}}))
        for qid, (extra, category) in rd.items():
            got = read_of(qid, rep, extra, category)
            rec = {"id": qid, "reader": "r2", "packet": {"stem": "stem", "repo": BY_ID[qid.removesuffix("-r9")]["repo"],
                   "pin": "p0", "candidates": sorted(got["answers"])}, **got, "extra": [], "opened": ["src/x.py"]}
            if leak and leak[0] == qid:
                leak[1](rec)
            (self.reads / f"{qid}.r2.json").write_text(json.dumps(rec))
        for qid, v in rep.items():
            for key, holder in ((qid, v), (qid + "-r9", v.get("new"))):
                if holder is not None and key in first:
                    holder["first_read"] = read_of(key, rep, *first[key])
        self.repairs.write_text(json.dumps({"repairs": [{"id": qid, **v} for qid, v in rep.items()]}, indent=1))

    def run(self, mode):
        cmd = [sys.executable, QPY, mode, "--repairs", self.repairs, "--reads", self.reads, "--out", self.out,
               "--old-dir", self.old, "--pins", self.pins, "--data", self.data, "--labels", self.labels, "--units-dir", self.data]
        p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=self.root)
        return p.returncode, p.stdout + p.stderr

    def tree(self):
        return {str(p.relative_to(self.root)): sha(p) for p in self.root.rglob("*") if p.is_file() and ".git" not in p.parts}

    def frozen(self):
        rc, out = self.run("--freeze")
        assert rc == 0 and "FROZEN" in out, out[-800:]
        return {r["id"]: r for n in R9[:3] for r in json.loads((self.out / n).read_text())["queries"]}


def test_questions_keep_copies_record_byte_for_byte(tmp_path):
    """Break: KEEP rewrites the record (adds `rivals: []`, re-orders keys) or keeps the old unit fields (QAD20 beats
    `questions.py:4`: the five unit fields come from the units-n holder, `whole` 4-1400 here, every other byte is copied)."""
    recs = World(tmp_path).frozen()
    for qid, pos in KEPT.items():  # explicit KEEP, vague-labelled KEEP, KEEP with a rival
        rest = [json.dumps({k: v for k, v in r.items() if k not in FIVE}) for r in (recs[qid], BY_ID[qid])]
        assert rest[0] == rest[1] and [recs[qid].get(k) for k in FIVE] == ["whole", 4, 1400, 99, pos], qid


@pytest.mark.parametrize("qid,want", [  # unit = the units-n entry holding the span, not the file's first one
    ("R5-tsx-07", dict(file=STICKY, start_line=406, end_line=423, unit="newStickyNote", unit_start=400, unit_end=430,
                       unit_tokens=260, position="inside", rivals=[], question="How is a sticky note's font size normalised?",
                       old_gold="packages/excalidraw/tests/stickyNotes.test.tsx:804-809")),  # 24 lines x 15 tokens < 512
    ("R6-tsx-03", dict(file=EX + "App.tsx", start_line=9958, end_line=9976, unit="App", unit_start=9700, unit_end=10000,
                       unit_tokens=3100, position="past", rivals=[], question="Old stem of R6-tsx-03?",
                       old_gold="packages/excalidraw/tests/dragCreate.test.tsx:519-529"))])  # 258 lines before: > 512
def test_questions_repoint_rederives_unit_position_rivals(tmp_path, qid, want):
    """Break: a re-point keeps the old `unit`/`position`, picks the wrong unit, drops the reworded stem or the old span."""
    rec = World(tmp_path).frozen()[qid]
    assert {k: rec.get(k) for k in want} == want


def refused(w, token, dry=None):
    """`--dry-run` refuses naming `token` (or, for read gaps, only prints `dry`), `--freeze` refuses; no byte changes."""
    before = w.tree()
    for mode, count in (("--dry-run", dry), ("--freeze", None)):
        rc, out = w.run(mode)
        ok = re.search(rf"\b{count}\b", out) if count else rc != 0 and token in out and not re.search("OK|FROZEN", out)
        assert ok and w.tree() == before, (mode, out[-600:])


@pytest.mark.parametrize("name,edit", [("queries-r5.json", "file"), ("queries-r7-github.json", "pin")])
def test_questions_old_file_off_its_pin_stops_build(tmp_path, name, edit):
    """Break: the old files are read without checking their sha256 pin, or `--freeze` writes before it checks."""
    w = World(tmp_path)
    pins = json.loads(w.pins.read_text())
    (w.old / name).write_bytes((w.old / name).read_bytes() + b"\n") if edit == "file" else w.pins.write_text(
        json.dumps({**pins, name: "0" * 64}))
    refused(w, name)


@pytest.mark.parametrize("s,e", [(401, 403), (1395, 1405), (400, 430)])  # all blank; 11 lines past 1400; 31 lines
def test_questions_blank_past_end_or_over_30_line_span_refused(tmp_path, s, e):
    """Break: a new span is checked only for being in a library file, so a blank, past-end or 31-line span gets in."""
    refused(World(tmp_path, repairs={**REPAIRS, "R5-tsx-07": rp(STICKY, s, e)}), "R5-tsx-07")


TIE = ({"src/flask/views.py:44-45": True, "src/flask/views.py:66-76": False}, "one")  # reader 2: one answer, not vague


@pytest.mark.parametrize("second,count", [(None, "unread=1"), (TIE, "ties=1")])
def test_questions_removal_with_one_read_or_unsettled_tie_refused(tmp_path, second, count):
    """Break: a removal is frozen on the first read alone, or on a second read that disagrees with no third read."""
    reads = {k: v for k, v in READS.items() if k != "R4-python-01"} | ({"R4-python-01": second} if second else {})
    refused(World(tmp_path, reads=reads), "R4-python-01", dry=count)


@pytest.mark.parametrize("qid", [pytest.param("R5-tsx-07", id="row13-repoint"), pytest.param("R4-tsx-01-r9", id="row13-new"),
                                 pytest.param("R5-python-02", id="row45-vague-keep"), pytest.param("R7-tsx-03", id="row46-rival-keep")])
def test_questions_question_needing_second_read_without_one_refused(tmp_path, qid):
    """Break: second reads are demanded only of removals, so a re-point, new question, vague KEEP or rival KEEP slips by."""
    refused(World(tmp_path, reads={k: v for k, v in READS.items() if k != qid}), qid, dry="unread=1")
