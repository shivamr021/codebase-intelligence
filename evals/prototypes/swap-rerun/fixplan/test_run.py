"""Lane RT-R: red tests for the P5 run driver `run.py` (seam S-RUN): the guard, the run-2 store and the bar, on temp
folders holding manifests, test logs, gate results and store paths. No mocks; no embedder is ever called here.

Contract pinned here: `guard(manifest=P, test_log=P, gate=P, units_dir=P, data=P)` returns when the `MANIFEST-r9.json`
hashes match ({"files": {name: sha256}}, names relative to the manifest), the P1-P5 pytest log's summary line is all
`passed`, the gate result JSON holds 0 for each of its five counts, and the index stamp holds (QAD20: the manifest's
`index_sha256` is index.py's sha256 now, and each repo in its `units` map, a checkout at `data/<repo>`, has a fresh unit
pass whose fingerprint is the `units_sha256` of `units_dir/units-n-<repo>.json`); else it prints `BLOCKED not-fixed
<what>` (<what> begins `manifest`, `test-log`, `gate` or `index`) and raises SystemExit. `--guard-only --manifest P
--test-log P --gate P --units-dir P --data P` prints `GUARD OK`. `fresh_store(path)` stops with `BLOCKED store-not-empty` on a path that exists, else returns a `Vectors` store with
`seeded == reused == 0` and no vectors. `bar(parts)` returns `KEEP-CANDIDATE` or `NOT KEPT` naming each failed part
(`gate`, `questions`, `github`, `dev`, `heldout`, `run2`).

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_run.py"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE_OK = {"test_files_indexed": 0, "test_signal_failures": 0, "lost_library_lines": 0, "line_mismatch": 0, "gap18": 0}
GREEN = "........................................ [100%]\n41 passed in 2.10s\n"


@pytest.fixture
def run():
    """Loads run.py by path inside the test, so a missing module is a failure, not an error."""
    def load():
        spec = importlib.util.spec_from_file_location("lane_run", os.path.join(HERE, "run.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    return load


_h = importlib.util.spec_from_file_location("s0_units_n", os.path.join(HERE, "test_units_n.py"))
_h.loader.exec_module(H := importlib.util.module_from_spec(_h))  # units-n stamp helpers and the `tiny` repo, by path


def inputs(root, log=GREEN, gate=GATE_OK, edit=None):
    """A frozen r9 folder: three files hashed into the manifest with the index stamp (QAD20), for one checkout
    `data/tiny` whose units-n file holds its real unit pass (test_units_n.CALC); then `edit(folder)` may change one."""
    folder, units_dir = root / "questions", root / "index-n"
    folder.mkdir()
    units_dir.mkdir()
    units = H.as_units(H.CALC)
    stamp = H.stamp(H.repo(root / "data" / "tiny", {"src/calc.py": H.CALC_PY}), "tiny", units)
    (units_dir / "units-n-tiny.json").write_text(json.dumps({"units": units, **stamp}))
    files = {f"queries-r9-{s}.json": json.dumps({"queries": [{"id": f"{s}-1"}]}) for s in ("dev", "heldout", "github")}
    for name, text in files.items():
        (folder / name).write_text(text)
    (folder / "MANIFEST-r9.json").write_text(json.dumps(
        {"files": {n: hashlib.sha256(t.encode()).hexdigest() for n, t in files.items()},
         "index_sha256": H.sha(H.INDEX), "units": {"tiny": H.sha(units_dir / "units-n-tiny.json")}}))
    if edit:
        edit(folder)
    (root / "p1-p5.log").write_text(log)
    (root / "gate.json").write_text(json.dumps(gate))
    return {"manifest": folder / "MANIFEST-r9.json", "test_log": root / "p1-p5.log", "gate": root / "gate.json",
            "units_dir": units_dir, "data": root / "data"}


def test_run_guard_passes_when_manifest_log_and_gate_are_good(run, tmp_path, capsys):
    """Break: a guard that always stops (which would pass every refusal below)."""
    paths = inputs(tmp_path)
    assert run().guard(**{k: str(v) for k, v in paths.items()}) is None
    assert "BLOCKED" not in capsys.readouterr().out
    got = subprocess.run([sys.executable, os.path.join(HERE, "run.py"), "--guard-only", "--manifest", paths["manifest"],
                          "--test-log", paths["test_log"], "--gate", paths["gate"], "--units-dir", paths["units_dir"],
                          "--data", paths["data"]], capture_output=True, text=True)
    assert got.returncode == 0 and "GUARD OK" in got.stdout and "BLOCKED" not in got.stdout, got.stdout + got.stderr


def refusal(run, capsys, paths):
    """Runs the guard on paths that must fail; returns its one `BLOCKED not-fixed` line."""
    with pytest.raises(SystemExit):
        run().guard(**{k: str(v) for k, v in paths.items()})
    lines = [x for x in capsys.readouterr().out.splitlines() if x.startswith("BLOCKED not-fixed ")]
    assert len(lines) == 1, lines
    return lines[0]


def only(line, what):
    """`<what>` names the one failed check and neither of the other two."""
    assert line.startswith(f"BLOCKED not-fixed {what}"), line
    assert [w for w in ("manifest", "test-log", "gate") if w in line] == [what], line


@pytest.mark.parametrize("edit", [
    lambda d: (d / "queries-r9-heldout.json").write_text('{"queries": [{"id": "heldout-2"}]}'),   # bytes changed
    lambda d: (d / "queries-r9-github.json").unlink(),                                          # listed file gone
], ids=["changed", "missing"])
def test_run_guard_refuses_a_manifest_hash_mismatch(run, tmp_path, capsys, edit):
    """Break: trusting the manifest without re-hashing, or skipping a listed file that is gone."""
    only(refusal(run, capsys, inputs(tmp_path, edit=edit)), "manifest")


@pytest.mark.parametrize("log", [
    "...F.................................... [100%]\n1 failed, 40 passed in 2.10s\n",
    "........................................ [100%]\n40 passed, 1 error in 2.10s\n",
    "\nno tests ran in 0.01s\n",
], ids=["failed", "error", "none-ran"])
def test_run_guard_refuses_a_red_p1_p5_test_log(run, tmp_path, capsys, log):
    """Break: reading `passed` anywhere in the summary as green, or treating a run of no tests as green."""
    only(refusal(run, capsys, inputs(tmp_path, log=log)), "test-log")


@pytest.mark.parametrize("bad", [{"gap18": 1}, {"line_mismatch": 4}, {"test_files_indexed": 1}],
                         ids=["gap18", "line-mismatch", "test-file"])
def test_run_guard_refuses_a_failed_gate(run, tmp_path, capsys, bad):
    """Break: a guard that checks only some of the gate's counts, or none."""
    only(refusal(run, capsys, inputs(tmp_path, gate=dict(GATE_OK, **bad))), "gate")


FREEZE = os.path.join(HERE, "..", "..", "shared", "data", "runs", "20261122-205222-p4-swap-index", "freeze")


def used_store(path, rows):
    """A store as `Vectors` writes it (`coverage.py:397-412`), under R/freeze's own embed settings, so it would resume."""
    with open(os.path.join(FREEZE, "manifest.json")) as fh:
        head = json.dumps({"settings": json.load(fh)["settings"]["embed"]}, sort_keys=True)
    vec = '{"h": "%064x", "v": "AACAPwAAAEAAAEBAAACAQA=="}'   # float32 [1, 2, 3, 4]
    path.write_text("\n".join([head] + [vec % n for n in range(rows)]) + "\n" + ('{"h": "torn' if rows == 1 else ""))
    return path.read_bytes()


@pytest.mark.parametrize("rows", [2, 1], ids=["two-vectors", "one-vector-and-a-torn-line"])
def test_run_store_stops_on_a_path_that_already_holds_vectors(run, tmp_path, capsys, rows):
    """Break: handing a used path to `Vectors`, which resumes from it and fakes a repeat run."""
    path = tmp_path / "vectors.jsonl"
    before = used_store(path, rows)
    with pytest.raises(SystemExit):
        run().fresh_store(str(path))
    assert any(x.startswith("BLOCKED store-not-empty") for x in capsys.readouterr().out.splitlines())
    assert path.read_bytes() == before


@pytest.mark.parametrize("beside", [False, True], ids=["empty-folder", "run-1-store-beside-it"])
def test_run_store_on_an_empty_path_holds_no_seeded_vectors(run, tmp_path, beside):
    """Break: building on `Vectors`, which seeds 19953 vectors from R/freeze (`coverage.py:393-396`), or on run 1's store."""
    if beside:
        (tmp_path / "run-1").mkdir()
        used_store(tmp_path / "run-1" / "vectors.jsonl", 2)
    path = tmp_path / "vectors.jsonl"
    store = run().fresh_store(str(path))
    assert (store.seeded, store.reused, len(store.v)) == (0, 0, 0)
    assert not path.exists() or [x for x in path.read_text().split("\n")[1:] if x] == []   # a header, no vector rows


PARTS = ("gate", "questions", "github", "dev", "heldout", "run2")


def parts(**bad):
    """All six parts at their pass boundary (equal hits, losses == fixes); `bad` overrides one field per part."""
    good = {"gate": dict(GATE_OK), "questions": {"manifest_ok": True, "test_golds": 0, "unread": 0},
            "github": {"N": 12, "base": 12}, "dev": {"losses": 3, "fixes": 3}, "heldout": {"N": 9, "base": 9},
            "run2": {"flips": 0}}
    for part, fields in bad.items():
        good[part].update(fields)
    return good


@pytest.mark.parametrize("bad, named", [
    ({"gate": {"gap18": 2}}, ["gate"]),
    ({"questions": {"manifest_ok": False}}, ["questions"]),
    ({"questions": {"unread": 1}}, ["questions"]),
    ({"github": {"N": 11}}, ["github"]),
    ({"dev": {"losses": 4}}, ["dev"]),
    ({"heldout": {"N": 8}}, ["heldout"]),
    ({"run2": {"flips": 1}}, ["run2"]),
    ({"github": {"N": 11}, "run2": {"flips": 2}}, ["github", "run2"]),
], ids=lambda v: "-".join(v) if isinstance(v, list) else None)
def test_run_bar_returns_not_kept_naming_each_failed_part(run, bad, named):
    """Break: an always-KEEP bar, a bar that names only the first failure, or one that skips a part."""
    verdict = run().bar(parts(**bad))
    assert verdict.startswith("NOT KEPT"), verdict
    assert [p for p in PARTS if p in verdict] == named, verdict


@pytest.mark.parametrize("over", [{}, {"github": {"N": 13}, "dev": {"fixes": 5}, "heldout": {"N": 10}}],
                         ids=["at-the-boundary", "above-it"])
def test_run_bar_keeps_only_when_all_six_hold(run, over):
    """Break: `>` for `>=` or `<` for `<=` (the boundary case), or an always-NOT-KEPT bar."""
    assert run().bar(parts(**over)) == "KEEP-CANDIDATE"
