"""Lane S0-ONEINDEX: red checks D2 1-2 (QAD20; DESIGN-ONEINDEX.md:96-97) for index.py's unit pass and its write-once
units-n writer, plus the units-n stamp helpers that `test_questions.py` (`World`) and `test_run.py` (`inputs`) load by
path. Real temp git repos, no mocks. Unit rows are hand-checked against the source lines below; token counts are the
pinned tokenizer's, read once from index.py's own unit pass (`index.py:70-71`) on this fixture.

Contract pinned here (QAD20): `units_n(root, repo=None)` returns the unit-pass list that `build_row_n` finalizes, so
piece `p` belongs to `units[p["unit"]]`. `index.py --write-units --out D ROOT [ROOT ...]` writes, per checkout,
`D/units-n-<basename of ROOT>.json` = {"units": [...], "index_sha256": sha256 of index.py, "deps_sha256": {DEPS key:
sha256}, "repo_head": the checkout's git HEAD, "units_sha256": R.units_fingerprint([(repo, {"units": units})])}, and
never overwrites a file that exists.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_units_n.py"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX, LAB = os.path.join(HERE, "index.py"), os.path.realpath(os.path.join(HERE, "..", ".."))
if os.path.join(LAB, "shared") not in sys.path:
    sys.path.append(os.path.join(LAB, "shared"))
import retrieval as R  # noqa: E402  (shared, read only: the units_sha256 formula QAD20 names)

DEPS = {k: os.path.join(LAB, k if k.startswith("shared/") else os.path.join("swap-rerun", k)) for k in (
    "coverage/coverage.py", "fixplan/library.py", "index/mirror.py", "index/engine.py", "shared/retrieval.py")}
STAMP = ("index_sha256", "deps_sha256", "repo_head", "units_sha256")


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def git(root, *args):
    """git in `root` with a fixed identity and no user hooks or signing, so a temp commit never depends on ~/.gitconfig."""
    return subprocess.run(["git", "-c", "user.name=lab", "-c", "user.email=lab@example.invalid", "-c", "commit.gpgsign=false",
                           "-c", "core.hooksPath=/dev/null", "-C", str(root), *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def repo(root, files):
    """A temp checkout holding `files`, added and committed, so it has a HEAD."""
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", "fixture")
    return str(root)


def stamp(root, name, units):
    """The units-n stamp from the live files (QAD20): index.py and its 5 deps by sha256, HEAD, the units' fingerprint."""
    return {"index_sha256": sha(INDEX), "deps_sha256": {k: sha(p) for k, p in DEPS.items()},
            "repo_head": git(root, "rev-parse", "HEAD"), "units_sha256": R.units_fingerprint([(name, {"units": units})])}


CALC_PY = ('def add_two_numbers(a, b):\n'                  # 1  (too small for its own unit: the sweep takes 1-2)
           '    return a + b\n\n\n'                       # 2, 3, 4
           'class Ledger:\n'                              # 5
           '    """Keeps a running total of entries."""\n\n'  # 6, 7
           '    def post(self, amount):\n'                # 8
           '        self.total += amount\n'               # 9
           '        return self.total\n')                 # 10
LOADER_PY = "def load_every_environment_variable(env):\n" + "".join(f"    a{i} = {i}\n" for i in range(260)) + "    return env\n"
# (file, name, kind, start, end, tokens): sweep of 1-2, Ledger whole class 5-10, its head 5-6 (class line + docstring),
# post 8-10; loader.py is one unit 1-262 (def + 260 body lines + return), 1132 tokens: over 512, so windowed.
CALC = [("src/calc.py", "calc.py", "sweep", 1, 2, 18), ("src/calc.py", "Ledger", "whole-class", 5, 10, 36),
        ("src/calc.py", "Ledger", "head", 5, 6, 18), ("src/calc.py", "post", "method", 8, 10, 20)]
LOADER = [("src/loader.py", "load_every_environment_variable", "unit", 1, 262, 1132)]


def row(u):
    return u["file"], u["name"], u.get("kind"), u["start_line"], u["end_line"], u["tokens"]


def as_units(rows):
    return [dict(file=f, language="python", node_type="function_definition", name=n, kind=k, start_line=s, end_line=e,
                 tokens=t) for f, n, k, s, e, t in rows]


@pytest.fixture
def ix():
    """index.py loaded by path inside the test, so a missing `units_n` fails the test and never breaks collection."""
    spec = importlib.util.spec_from_file_location("s0_index", INDEX)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_units_n_is_the_unit_pass_that_build_row_n_finalizes(ix, tmp_path):
    """D2 check 1 (middle, new). Break: `units_n` returns another list than the one `build_row_n` finalizes: the pass run
    without the finalize_n patch (other token counts), a re-sorted or filtered list (piece `unit` indexes point at the
    wrong entry), an empty list, or the final pieces themselves (loader.py's 3 windows instead of its 1 unit)."""
    root = repo(tmp_path / "tiny", {"src/calc.py": CALC_PY, "src/loader.py": LOADER_PY})
    units = ix.units_n(root)
    assert [row(u) for u in units] == CALC + LOADER
    pieces = ix.build_row_n(root)  # unchanged by QAD20: loader.py's unit is cut into 3 line windows
    assert [(p["unit"], p["start_line"], p["end_line"]) for p in pieces] == [
        (0, 1, 2), (1, 5, 10), (2, 5, 6), (3, 8, 10), (4, 1, 112), (4, 113, 225), (4, 226, 262)]
    assert [(p["unit_start"], units[p["unit"]]["start_line"]) for p in pieces] == [(p["unit_start"],) * 2 for p in pieces]


def write_units(out, *roots):
    return subprocess.run([sys.executable, INDEX, "--write-units", "--out", str(out), *roots], capture_output=True, text=True)


def test_write_units_stamps_one_file_per_repo_and_never_overwrites(tmp_path):
    """D2 check 2 (middle, new). Break: no writer; one file for all repos, or one HEAD stamped on both; a stamp hashed
    from other files (index.py not hashed, a dep left out, the old lists' `app_commit`), the fingerprint over other
    units; or a second run that overwrites, which here would change the bytes because `tiny` gained a commit."""
    tiny = repo(tmp_path / "tiny", {"src/calc.py": CALC_PY})
    envs = repo(tmp_path / "envs", {"src/loader.py": LOADER_PY})
    out = tmp_path / "index-n"
    out.mkdir()
    first = write_units(out, tiny, envs)
    assert first.returncode == 0, first.stdout + first.stderr
    assert sorted(os.listdir(out)) == ["units-n-envs.json", "units-n-tiny.json"]
    for name, root, want in (("tiny", tiny, CALC), ("envs", envs, LOADER)):
        doc = json.loads((out / f"units-n-{name}.json").read_text())
        assert [row(u) for u in doc["units"]] == want, name
        assert {k: doc.get(k) for k in STAMP} == stamp(root, name, doc["units"]), name
    before = {n: sha(out / n) for n in os.listdir(out)}
    (tmp_path / "tiny" / "src" / "calc.py").write_text(CALC_PY + "\n\ndef settle(ledger):\n    return ledger.total\n")
    git(tiny, "commit", "-q", "-am", "a later commit")
    second = write_units(out, tiny, envs)
    assert second.returncode != 0, second.stdout + second.stderr
    assert {n: sha(out / n) for n in os.listdir(out)} == before
