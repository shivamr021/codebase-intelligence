"""Lane S0-ONEINDEX: red checks D2 3-5 (QAD20; DESIGN-ONEINDEX.md:98-100) for where `questions.py` takes a question's
unit: only the stamped units-n files (`--units-dir`), never the old `units-<repo>.json` lists. The temp-folder fixture
(`World`: pinned old files, repairs, blind reads, labels, committed corpus repos, stamped units-n files and a garbage old
list) is loaded by path from `test_questions.py`, as `test_freeze_r9.py:19-22` does. No mocks; literals by hand.

Contract pinned here: `derive()` refuses a missing `units-n-<repo>.json`, and one whose `index_sha256`, `deps_sha256` or
`repo_head` differs from the live value, naming the file and the field, in `--dry-run` and in `--freeze`. The freeze
writes `index_sha256` and `units` ({repo: sha256 of its units-n file}) into `MANIFEST-r9.json`; `--verify --manifest P
--units-dir D` re-hashes index.py and those files too.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_unit_source.py"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("s0_rtq_fixture", os.path.join(HERE, "test_questions.py"))
T = importlib.util.module_from_spec(_spec)
sys.modules["s0_rtq_fixture"] = T
_spec.loader.exec_module(T)
H, World, refused = T.H, T.World, T.refused

TYPES = "packages/zod/src/v3/types.ts"  # R7-typescript-02's re-point target, 1354-1361 (test_questions.py:52)
FSR = ["export function floatSafeRemainder(val: number, step: number) {",
       '  const valDecCount = (val.toString().split(".")[1] || "").length;',
       '  const stepDecCount = (step.toString().split(".")[1] || "").length;',
       "  const decCount = valDecCount > stepDecCount ? valDecCount : stepDecCount;",
       '  const valInt = Number.parseInt(val.toFixed(decCount).replace(".", ""));',
       '  const stepInt = Number.parseInt(step.toFixed(decCount).replace(".", ""));',
       "  return (valInt % stepInt) / 10 ** decCount;", "}"]  # lines 1354-1361: the real zod function's 8 lines


def corpus_line(i):  # the World corpus line (test_questions.py docstring)
    return "" if i % 100 in (1, 2, 3) else f'  const v{i} = "alpha beta gamma delta";'


def test_repoint_into_a_file_over_max_bytes_freezes_with_its_index_unit(tmp_path):
    """D2 check 3 (edge, new). Break: the unit pass or the units-n writer skips files over `MAX_BYTES` = 50,000
    (`semble/score.py:24`) as the old app walk did, so no unit holds 1354-1361 and the re-point is refused; or derive()
    reads another source than the units-n file (the old list, here garbage; a re-run unit pass with other names)."""
    w = World(tmp_path)
    zod = w.data / "zod"
    (zod / TYPES).write_text("\n".join([*map(corpus_line, range(1, 1354)), *FSR, *map(corpus_line, range(1362, 1401))]) + "\n")
    assert (zod / TYPES).stat().st_size > 50_000  # premise: 56,145 bytes, a file the old lists never held
    H.git(zod, "commit", "-q", "-am", "floatSafeRemainder at 1354-1361")
    (w.data / "units-n-zod.json").unlink()  # the real writer replaces the hand-made zod units, stamped at the new HEAD
    got = subprocess.run([sys.executable, H.INDEX, "--write-units", "--out", str(w.data), str(zod)], capture_output=True,
                         text=True)
    assert got.returncode == 0 and (w.data / "units-n-zod.json").is_file(), "no units-n writer: " + got.stdout + got.stderr
    held = [u for u in json.loads((w.data / "units-n-zod.json").read_text())["units"] if u["file"] == TYPES
            and u["start_line"] <= 1354 and 1361 <= u["end_line"]]
    assert [(u["name"], u["start_line"], u["end_line"]) for u in held] == [("floatSafeRemainder", 1354, 1361)], held
    rec = w.frozen()["R7-typescript-02"]  # 8 lines from the unit's start: well under 512 tokens, so `inside`
    assert [rec.get(k) for k in T.FIVE] == ["floatSafeRemainder", 1354, 1361, held[0]["tokens"], "inside"]


OTHER = hashlib.sha256(b"a file as it was before the units-n write").hexdigest()
STALE = {  # each edits only units-n-requests.json's stamp (or the live checkout it names); `missing` deletes the file
    "index_sha256": lambda w, doc: doc.update(index_sha256=OTHER),
    "deps_sha256": lambda w, doc: doc["deps_sha256"].update({"shared/retrieval.py": OTHER}),
    "repo_head": lambda w, doc: H.git(w.data / "requests", "commit", "-q", "--allow-empty", "-m", "the checkout moved on"),
}


@pytest.mark.parametrize("field", [*STALE, "missing"])
def test_stale_or_missing_units_n_stamp_refused_in_dry_run_and_freeze(tmp_path, field):
    """D2 check 4 (bad, new). Break: the stamp is read but never compared (or only `index_sha256` is), HEAD is not
    re-read from the checkout, a missing units-n file falls back to another source, or `--freeze` writes first.
    Control: the same draft with good stamps passes `--dry-run`, so a reader that refuses everything fails."""
    clean = World(tmp_path / "clean")
    rc, out = clean.run("--dry-run")
    assert rc == 0 and re.search(r"\bOK\b", out), out[-600:]
    w = World(tmp_path / "bad")
    path = w.data / "units-n-requests.json"
    if field == "missing":
        path.unlink()
    else:
        doc = json.loads(path.read_text())
        STALE[field](w, doc)
        path.write_text(json.dumps(doc))
    refused(w, "units-n-requests.json")  # both modes refuse naming the file; no byte of the folder changes
    if field != "missing":
        refused(w, field)


def changed_units_n(w):  # one unit's token count moves: the zod units-n file still parses, its bytes differ
    doc = json.loads((w.data / "units-n-zod.json").read_text())
    doc["units"][0]["tokens"] += 1
    (w.data / "units-n-zod.json").write_text(json.dumps(doc))


def changed_index_stamp(w):  # the manifest claims another index.py than the one on disk now
    m = json.loads((w.out / "MANIFEST-r9.json").read_text())
    (w.out / "MANIFEST-r9.json").write_text(json.dumps({**m, "index_sha256": OTHER}))


@pytest.mark.parametrize("edit,names", [(changed_units_n, ("units-n-zod.json",)), (changed_index_stamp, ("index",))],
                         ids=["units-n-file-changed", "index-stamp-stale"])
def test_manifest_records_index_and_units_n_hashes_and_verify_rehashes_them(tmp_path, edit, names):
    """D2 check 5 (middle, new). Break: the freeze leaves the index stamp or a units-n hash out of `MANIFEST-r9.json`,
    hashes other bytes than the units-n file it read, or `--verify` re-hashes only the five r9 files (as
    `questions.py:249-255` does today), so a changed units-n file or a stale index stamp still prints MANIFEST OK."""
    w = World(tmp_path)
    w.frozen()
    m = json.loads((w.out / "MANIFEST-r9.json").read_text())
    assert m.get("index_sha256") == H.sha(H.INDEX)
    assert m.get("units") == {r: H.sha(w.data / f"units-n-{r}.json") for r in ("excalidraw", "flask", "requests", "zod")}

    def verify():
        p = subprocess.run([sys.executable, T.QPY, "--verify", "--manifest", str(w.out / "MANIFEST-r9.json"),
                            "--units-dir", str(w.data)], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr
    rc, out = verify()
    assert (rc, "MANIFEST OK" in out) == (0, True), out[-600:]  # control: an always-mismatch verify fails here
    edit(w)
    rc, out = verify()
    assert rc == 1 and "MANIFEST MISMATCH" in out and all(n in out for n in names), out[-600:]
