"""Lane S0-ONEINDEX: red checks D2 6-7 (QAD20; DESIGN-ONEINDEX.md:101-102) for `run.py`: the guard ties the frozen
questions to the index the run searches, and no run step opens the old `units-<repo>.json` lists. The guard inputs
(`inputs`: manifest with `index_sha256` and `units`, test log, gate, a committed checkout `data/tiny`, its units-n file)
and the `run` loader are loaded by path from `test_run.py`. No mocks, except the embedder model (the external boundary).
(Named `test_stale_guard.py`, not the brief's `test_stale_index.py`: the seal hook reads a path ending `index.py` as
the sealed index.py.)

Contract pinned here: see `test_run.py:4-11` for the guard. The fake-embedder run is `run.main(argv)` with the guard's
flags plus `--out D`; it returns 0 after embedding row N's pieces through `retrieval.app_embedder()` (the model boundary
that `coverage.Vectors` calls, `coverage.py:417`).

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_stale_guard.py"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "run.py")
_spec = importlib.util.spec_from_file_location("s0_rtr_fixture", os.path.join(HERE, "test_run.py"))
T = importlib.util.module_from_spec(_spec)
sys.modules["s0_rtr_fixture"] = T
_spec.loader.exec_module(T)
H, inputs, run = T.H, T.inputs, T.run  # `run`: test_run.py's fixture (loads run.py by path inside the test)


def flags(paths):
    return [a for k, v in paths.items() for a in (f"--{k.replace('_', '-')}", str(v))]


def guard_only(paths):
    p = subprocess.run([sys.executable, RUN, "--guard-only", *flags(paths)], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def stale_manifest(paths):  # the manifest names an index.py other than the one on disk now
    m = json.loads(paths["manifest"].read_text())
    paths["manifest"].write_text(json.dumps({**m, "index_sha256": hashlib.sha256(b"index.py at freeze time").hexdigest()}))


def stale_units(paths):  # the checkout gained a function after its units-n file was written: the fresh pass differs
    calc = paths["data"] / "tiny" / "src" / "calc.py"
    calc.write_text(calc.read_text() + "\n\ndef settle(ledger):\n    return ledger.total\n")


@pytest.mark.parametrize("edit", [stale_manifest, stale_units], ids=["manifest-index-sha256", "fresh-units-sha256"])
def test_guard_only_blocks_a_stale_index(tmp_path, edit):
    """D2 check 6 (bad, new). Break: the guard checks the r9 file hashes only (`test_run.py:85-87`), so a manifest
    frozen against another index.py, or a units-n fingerprint the live unit pass no longer gives, still prints GUARD OK;
    or it compares the stamp with itself instead of re-hashing index.py and re-running the unit pass."""
    paths = inputs(tmp_path)
    edit(paths)
    rc, out, err = guard_only(paths)
    blocked = [x for x in out.splitlines() if x.startswith("BLOCKED not-fixed ")]
    assert rc != 0 and "GUARD OK" not in out and len(blocked) == 1, out + err
    assert blocked[0].startswith("BLOCKED not-fixed index"), blocked


GARBAGE = b"{not json: P4 never opens the old units lists"
OLD_LIST = r"(^|/)units-(?!n-)[^/]*\.json$"  # units-<repo>.json, here or in shared/data; never units-n-<repo>.json
WATCH = ("import atexit, os, re, runpy, sys\n"  # runs run.py as __main__, printing every old-list path it opened
         "seen = []\n"
         "sys.addaudithook(lambda event, args: event == 'open' and seen.append(str(args[0])))\n"
         f"atexit.register(lambda: print('OPENED-OLD', [p for p in seen if re.search({OLD_LIST!r}, p)], file=sys.stderr))\n"
         "sys.argv = sys.argv[1:]\n"
         "sys.path.insert(0, os.path.dirname(sys.argv[0]))\n"
         "runpy.run_path(sys.argv[0], run_name='__main__')\n")
_SEEN = None  # the in-process run's opened paths, while a test watches


def _audit(event, args):
    if event == "open" and _SEEN is not None:
        _SEEN.append(str(args[0]))


sys.addaudithook(_audit)


def test_guard_only_passes_with_a_garbage_old_units_list_and_opens_none(tmp_path):
    """D2 check 7 (bad, new), guard half. Break: the guard reads any old list (`R.load_repo_units`, `scorer.load_corpus`,
    a `units-<repo>.json` beside the data): the garbage one crashes it and a real one in shared/data shows in
    OPENED-OLD. Control: the same inputs pass, so a guard that blocks everything fails."""
    paths = inputs(tmp_path)
    (paths["data"] / "units-tiny.json").write_bytes(GARBAGE)
    p = subprocess.run([sys.executable, "-c", WATCH, RUN, "--guard-only", *flags(paths)], capture_output=True, text=True)
    assert p.returncode == 0 and "GUARD OK" in p.stdout and "BLOCKED" not in p.stdout, p.stdout + p.stderr
    assert "OPENED-OLD []" in p.stderr, p.stderr[-600:]


def test_fake_embedder_run_with_a_garbage_old_units_list_embeds_row_n(tmp_path, monkeypatch, run):
    """D2 check 7 (bad, new), run half. Break: a run step builds pieces from the old lists (`swaplab.baseline`,
    `R.baseline_chunks`, `R.apply_names`) instead of `index.build_row_n`: it crashes on the garbage list, opens a real
    one, or embeds no row N text. Asserting the embedded texts also fails a `main` that returns 0 and does nothing."""
    global _SEEN
    paths = inputs(tmp_path)
    (paths["data"] / "units-tiny.json").write_bytes(GARBAGE)
    texts, mod = [], run()

    def fake_embedder():  # retrieval.app_embedder's shape: (passage batch -> vectors, question -> vector)
        def embed(batch):
            texts.extend(batch)
            return [[1.0, 0.0, 0.0, 0.0] for _ in batch]
        return embed, lambda question: [1.0, 0.0, 0.0, 0.0]
    monkeypatch.setattr(sys.modules["retrieval"], "app_embedder", fake_embedder)
    _SEEN = seen = []
    try:
        code = mod.main([*flags(paths), "--out", str(tmp_path / "run-1")])
    except SystemExit as stop:
        code = stop.code
    finally:
        _SEEN = None
    assert code in (0, None)
    assert [t for t in texts if "def post(self, amount):" in t], texts[:5]  # row N's `post` and whole-class pieces
    assert [p for p in seen if re.search(OLD_LIST, p)] == []
