"""Lane RT-X: red tests for the cross-lane rows 12, 27, 28, 48 and 51 of the P4 fix map. Each one needs code from two
fix lanes: the one test rule `is_library_file` (S-LIB, `library.py`) and its consumer (S-Q `questions.py`, S-IDX
`index.py`), or the re-scorer (S-RES `rescore.py`) with `collapse_top` (S-COL `collapse.py`). Real temp git repos,
the app chunker via mirror.py, CLIs run by path, no mocks, hand-worked literals. Modules under test load inside each
test body, so a missing one fails that test and never breaks collection.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_integration.py"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lane_coverage", os.path.join(HERE, "..", "coverage", "coverage.py"))
C = importlib.util.module_from_spec(_spec)
sys.modules["lane_coverage"] = C
_spec.loader.exec_module(C)


def _load(name, rel):
    """Load a fixplan file by path inside the test; an unbuilt one fails the test and names itself."""
    path = os.path.join(HERE, rel)
    if not os.path.isfile(path):
        pytest.fail(f"not built: {path}", pytrace=False)
    spec = importlib.util.spec_from_file_location(name, path)
    sys.modules[name] = mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _repo(tmp_path, files):
    for rel, source in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(source, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "--", *files], check=True)
    return str(tmp_path)


# ---- S-IDX + S-LIB (rows 27, 28). Per fixture: library files (each test-like or re-added one included), test files.
PY_LIB = {
    "src/app.py": 'def serve_the_application(port):\n    return f"serving the application on port {port}"\n',  # 1, 2
    "src/flask/testing.py": ("class FlaskClient:\n"                                         # 1  test-like library
                             '    """Works like a regular client but knows about the app."""\n\n'  # 2, 3 blank
                             "    def open_the_request(self, path):\n"                      # 4
                             "        return self.application.handle(path)\n"),             # 5
    ".ci/release.py": 'def publish_the_release(version):\n    return "publishing release " + version\n',  # dot-folder
}
PY_TEST = {
    ".ci/tests/helper.py": 'def make_the_helper_client():\n    return "a helper client for the tests"\n',  # R2, re-added
    "test_x.py": "def test_the_application_serves():\n    assert serve_the_application(80)\n",  # R1, walked by name
    "tests/compat.py": "import sys\n\nis_py3 = sys.version_info[0] == 3\n",  # R2 only: the app rule passes compat.py
}
TS_LIB = {
    "src/index.ts": 'export const greeting = "hello from the index module";\n',
    "packages/bench/arktype-morph-test.ts": "export const morphBench = (n: number) => n * 2;\n",  # test-like library
    ".storybook/main.ts": 'export const stories = ["../src/**/*.stories.tsx"];\n',  # dot-folder library
}
TS_TEST = {
    ".storybook/test-utils.ts": "export const renderStory = (s: string) => s.trim();\n",  # R5 only, re-added
    "src/box.spec.ts": 'export const boxSpec = "the box opens";\n',  # R1, walked by name
    "tests/helpers/api.ts": "export const apiHelper = () => 42;\n",  # R2 only
}
FX = {"python": (PY_LIB, PY_TEST), "typescript": (TS_LIB, TS_TEST)}
# What coverage.py:154 re-adds for each fixture (the dot-folder prune at walker.py:152 stays on): worked out by hand
ADDED = {"python": [".ci/release.py", ".ci/tests/helper.py"], "typescript": [".storybook/main.ts", ".storybook/test-utils.ts"]}


@pytest.mark.parametrize("lang", sorted(FX))
def test_xlist_walked_or_re_added_test_files_never_yield_a_piece(tmp_path, monkeypatch, lang):
    """Row 27 (bad, new). Breaks: N1 run on the walked list before the re-add at coverage.py:154 (the dot-folder test
    file gets pieces); the app's basename rule (`tests/compat.py`, `.storybook/test-utils.ts` get pieces); dropping
    every re-added file or every test-like name (a library file loses its pieces); an empty build."""
    lib, tests = FX[lang]
    root = _repo(tmp_path, {**lib, **tests})
    monkeypatch.chdir(root)  # DEC q9: a slash-free path is answered against the repo root
    _, added, _ = C.walk_all(root, C.code_files(root))
    assert sorted(i["rel_path"] for i in added) == ADDED[lang]  # premise: both dot-folder files reach the re-add step
    ix = _load("rtx_index", "index.py")
    assert sorted({p["file"] for p in ix.build_row_n(root)}) == sorted(lib)


TESTING_LINES = [("src/flask/testing.py", n) for n in (1, 2, 4, 5)]  # its non-blank lines, by hand


@pytest.mark.parametrize("drop, want", [(None, []), ("src/flask/testing.py", TESTING_LINES)], ids=["all-pieces", "no-testing-py"])
def test_xgate_counts_library_files_not_every_tracked_file(tmp_path, monkeypatch, drop, want):
    """Row 28 (bad, new). Breaks: gate_n counting every tracked file (coverage.gate's list, coverage.py:321), so 6 files
    count and the 3 test files' lines are lost; or counting only files that have pieces, so a library file with none
    (the test-like `testing.py`, its pieces dropped here) is never seen lost; or a constant clean report."""
    root = _repo(tmp_path, {**PY_LIB, **PY_TEST})
    monkeypatch.chdir(root)
    ix = _load("rtx_index", "index.py")
    report = ix.gate_n(root, [p for p in ix.build_row_n(root) if p["file"] != drop])
    watched = set(PY_TEST) | {"src/flask/testing.py"}
    lost = sorted((f, n) for lines in report["lost_lines"].values() for f, n in lines if f in watched)
    assert (report["code_files"], report["nonblank"], lost) == (3, 8, want)  # 3 library files, 2 + 4 + 2 lines


# ---- S-Q + S-LIB (rows 12, 48): RT-Q's temp-folder fixture `World` (test_questions.py:22-132), loaded read only as
# test_freeze_r9.py:19-22 does; its corpus FILES gains each file a case names, in both the clean and the bad run.
def _refused(w, *tokens):
    """`--dry-run` and `--freeze` both exit non-zero naming every token, report no OK/FROZEN, and change no byte."""
    before = w.tree()
    for mode in ("--dry-run", "--freeze"):
        rc, out = w.run(mode)
        assert rc != 0 and all(t in out for t in tokens) and not re.search(r"\bOK\b|FROZEN", out), (mode, out[-600:])
        assert w.tree() == before, mode


ARK = ("packages/bench/arktype-morph-test.ts", 1354, 1361)  # zod bench: a test-like library file (PF-G "Not test files")


@pytest.mark.parametrize("qid, repo, rel, s, e", [
    pytest.param("R5-tsx-07", "excalidraw", "packages/excalidraw/tests/helpers/ui.ts", 406, 423, id="repoint-R2-folder"),
    pytest.param("R6-tsx-03", "excalidraw", "packages/excalidraw/components/App.test.tsx", 958, 976, id="repoint-R1-name"),
    pytest.param("R4-tsx-14", "zod", "scripts/fail-on-console.ts", 73, 78, id="repoint-R8-setup-file"),
    pytest.param("R5-python-10", "requests", "tests/compat.py", 300, 310, id="replace-R2-folder")])
def test_xq_new_span_in_a_test_file_refused(tmp_path, monkeypatch, qid, repo, rel, s, e):
    """Row 12 (bad, new). Breaks: new spans never run through N1; the app's basename rule (`ui.ts`, `compat.py` and
    the R8 setup file pass it); replacements' new spans skipped. Control: the clean twin (same draft, the test-file
    span swapped back for the library one) freezes, with R7-typescript-02 re-pointed into the zod bench file, so an
    always-refuse or `-test` suffix rule fails."""
    T = _load("rtx_rtq_fixture", "test_questions.py")
    monkeypatch.setattr(T, "FILES", T.FILES | {(repo, rel), ("zod", ARK[0])})
    draft, old = {**T.REPAIRS, "R7-typescript-02": T.rp(*ARK)}, T.REPAIRS[qid]
    bad = T.rp(rel, s, e, **{k: old[k] for k in ("question",) if k in old}) if old["verdict"] == "REPOINT" else T.new(rel, s, e)
    clean, worse = T.World(tmp_path / "clean", repairs=draft), T.World(tmp_path / "bad", repairs={**draft, qid: bad})
    _load("rtx_questions", "questions.py")
    rec = clean.frozen()["R7-typescript-02"]
    assert (rec.get("file"), rec.get("start_line"), rec.get("end_line")) == ARK
    _refused(worse, qid, rel)


LIB_GOLD = {"R4-python-04": "docs/_themes/flask_theme_support.py", "R5-python-02": "src/requests/exceptions.py",
            "R4-tsx-14": "packages/docs/components/blog-toc.tsx"}  # each KEEP id's own library gold in the clean twin


@pytest.mark.parametrize("qid, repo, rel, field", [
    pytest.param("R4-python-04", "requests", "tests/compat.py", "file", id="gold-R2-folder"),
    pytest.param("R5-python-02", "requests", "src/requests/test_help.py", "file", id="gold-R1-name"),
    pytest.param("R4-tsx-14", "zod", "scripts/fail-on-console.ts", "file", id="gold-R8-setup-file"),
    pytest.param("R4-python-04", "requests", "tests/compat.py", "alternates", id="alternate-R2-folder"),
    pytest.param("R4-python-04", "requests", "src/requests/test_help.py", "alternates", id="alternate-R1-name")])
def test_xq_keep_of_a_test_file_gold_or_alternate_refused(tmp_path, monkeypatch, qid, repo, rel, field):
    """Row 48 (bad, new). Breaks: KEEP rows copied without N1 (B1); N1 run on the gold only, so a test alternate gets
    in; the app's basename rule (`compat.py` and the R8 setup file pass it). Control: the clean twin (same KEEP draft,
    old records unpatched) freezes and keeps R5-python-03's `src/flask/testing.py` gold, so always-refuse fails."""
    T = _load("rtx_rtq_fixture", "test_questions.py")
    monkeypatch.setattr(T, "FILES", T.FILES | {(repo, rel)})
    draft = {**T.REPAIRS, qid: {"verdict": "KEEP"}}
    reads = {k: v for k, v in T.READS.items() if not k == qid == "R4-tsx-14"}  # its re-point read goes: plain KEEP (B2)
    clean = T.World(tmp_path / "clean", repairs=draft, reads=reads, first=reads)
    rec = T.BY_ID[qid]  # the same dict OLDQ holds; patched after the twin wrote its old files
    rec[field] = rel if field == "file" else [[rel, 10, 12]]
    worse = T.World(tmp_path / "bad", repairs=draft, reads=reads, first=reads)
    _load("rtx_questions", "questions.py")
    recs = clean.frozen()
    assert (recs["R5-python-03"]["file"], recs[qid]["file"]) == ("src/flask/testing.py", LIB_GOLD[qid])
    _refused(worse, qid, rel)


def test_xbase_write_baselines_scores_collapsed_lists_prints_raw_and_hashes_the_file(tmp_path):
    """Row 51 (middle, new). Breaks: baselines scored on the raw top 5 (collapse off), or with the rejected one-way
    containment collapse (keeps a whole-class under its own method); raw numbers not printed, or printed from the
    collapsed lists; `baselines-r9.json` written without its sha256 printed, or the print not matching the bytes.
    RT-R's fixture (test_rescore.py:40-71, read only) fills unset ranks with distinct src/other.py misses."""
    T = _load("rtx_rtr_fixture", "test_rescore.py")
    q, c, ranked, A, J, Z = T.q, T.c, T.ranked, "src/flask/app.py", "src/flask/json.py", "packages/zod/src/a.ts"

    def up(f, repo="flask"):  # gold span 50-52 at raw rank 6; two-way collapse drops the 1-40 whole-class: rank 5
        return ranked((1, c(f, 10, 20, repo=repo)), (2, c(f, 1, 40, repo=repo)), (6, c(f, 50, 55, repo=repo)))

    def down(f, repo="flask"):  # gold span 130-132 at raw rank 2, under a kept miss 100-125 it overlaps: dropped
        return ranked((1, c(f, 100, 125, repo=repo)), (2, c(f, 120, 140, repo=repo)))
    dev = [q("R4-python-01", "python", A, 50, 52), q("R4-python-02", "python", A, 130, 132),
           q("R4-python-03", "python", A, 300, 301)]
    dev_rk = {"R4-python-01": up(A), "R4-python-02": down(A), "R4-python-03": ranked((1, c(A, 300, 310)))}
    held, gh = [q("R6-python-01", "python", J, 50, 52)], [q("R7-typescript-01", "typescript", Z, 130, 132, repo="zod")]
    sets = {"dev": (dev, dev_rk, {}, {}), "heldout": (held, {"R6-python-01": up(J)}, {}, {}),
            "github": (gh, {"R7-typescript-01": down(Z, "zod")}, {}, {})}
    src, gold = T.saved(tmp_path, sets)
    out = tmp_path / "baselines-r9.json"
    _load("rtx_rescore", "rescore.py")
    got = subprocess.run([sys.executable, os.path.join(HERE, "rescore.py"), "--write-baselines", "--source", str(src),
                          *(a for s in gold for a in (f"--{s}", str(gold[s]))), "--out", str(out)],
                         capture_output=True, text=True)
    assert got.returncode == 0 and out.exists(), got.stdout + got.stderr
    assert {s: (v["hits"], v["main"]) for s, v in json.loads(out.read_text())["sets"].items()} == {
        "dev": (2, {"R4-python-01": True, "R4-python-02": False, "R4-python-03": True}),
        "heldout": (1, {"R6-python-01": True}), "github": (0, {"R7-typescript-01": False})}
    assert "RAW dev=2 heldout=0 github=1" in got.stdout, got.stdout  # raw: R4-python-02 and -03, none, R7-typescript-01
    assert hashlib.sha256(out.read_bytes()).hexdigest() in re.findall(r"sha256[ =:]+([0-9a-f]{64})", got.stdout), got.stdout
