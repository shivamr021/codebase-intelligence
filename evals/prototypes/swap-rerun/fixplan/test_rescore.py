"""Lane RT-R: red tests for the P5 re-scorer `rescore.py` (seam S-RES), run through its CLI on small saved-list fixtures
in temp folders, and read only on the real bge-gate and jina-code M1 run files. No mocks: no model call is made.

Contract pinned here: `--reproduce --source S [--dev P --heldout P --github P]` (gold defaults to the old shared files)
re-scores each set's saved `ranked` lists with strict span-hit@5 (start_line..read_end_line, no alternates). When every
set equals its saved number (the sum of `<set>.span.<lang>.all.hit5`) it prints `REPRODUCED dev=<n> heldout=<n>
github=<n>` and exits 0; else it prints `BLOCKED <set>` and exits non-zero. A source that is not
`20261120-152608-p4-r7-bge-gate/run-1/6d.json` (the old-index baseline, ADR QAD21; never the jina-code M1 file
`20261120-152608-p4-r7-m1-6d/run-1/6d.json`) with `"run": 1, "step": "6d"` prints `BLOCKED source`. `--write-baselines
--source S --dev P --heldout P --github P --out F` writes F = {"sets": {set: {"hits": n, "main": {id: true|false|"n/a"},
"widened": {id: true|false}}}}. Hit counts in fixtures are worked out by hand from `ranked`, never from `span_ranks`.

Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q
-p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan
personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_rescore.py"""
import importlib.util
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
BGE = "20261120-152608-p4-r7-bge-gate"   # QAD21: the old-index baseline (embed Qdrant/bge-small-en-v1.5-onnx-Q)
JINA = "20261120-152608-p4-r7-m1-6d"     # jinaai/jina-embeddings-v2-base-code: the old wrong baseline, never a source
RUNS = os.path.join(HERE, "..", "..", "shared", "data", "runs")
REAL = os.path.join(RUNS, BGE)


@pytest.fixture
def cli():
    """Runs rescore.py's CLI after loading it by path inside the test, so a missing module is a failure, not an error."""
    path = os.path.join(HERE, "rescore.py")

    def run(*args):
        spec = importlib.util.spec_from_file_location("lane_rescore", path)
        spec.loader.exec_module(importlib.util.module_from_spec(spec))
        return subprocess.run([sys.executable, path, *map(str, args)], capture_output=True, text=True)
    return run


def q(qid, lang, file, start, end, repo="flask", **extra):
    return dict(id=qid, language=lang, repo=repo, file=file, unit="U", unit_start=1, unit_end=300, unit_tokens=900,
                position="inside", start_line=start, end_line=end, question="Which line?", why="w", **extra)


def c(file, start, end, read=None, repo="flask"):
    return dict(id=f"{repo}:{file}:{start}", repo=repo, file=file, name="f", unit_start=start, start_line=start,
                end_line=end, read_end_line=end if read is None else read, tokens=120)


def ranked(*placed):
    """Seven misses in a file no question uses, with (1-based rank, piece) pairs put in place."""
    out = [c("src/other.py", 1 + 10 * k, 9 + 10 * k) for k in range(7)]
    for rank, piece in placed:
        out[rank - 1] = piece
    return out


def saved(root, sets, where=f"{BGE}/run-1/6d.json", run=1, step="6d"):
    """Writes a 6d.json shaped like the real one; `sets` maps set -> (questions, ranked, stale span_ranks, saved hit5)."""
    data, gold = {"run": run, "step": step, "base": "6-base"}, {}
    for name, (qs, rk, stale, hit5) in sets.items():
        gold[name] = root / f"gold-{name}.json"
        gold[name].write_text(json.dumps({"queries": qs}))
        span = {lang: {k: {"n": 1, "hit1": 0, "hit5": h, "mrr": 0.0} for k in ("all", "inside", "past")}
                for lang, h in hit5.items()}
        data[name] = dict(ranked=rk, span_ranks=stale, unit_ranks=stale, span=span, unit=span, recall={},
                          top5_tokens_median=900.0, truncation_class=[])
    src = root / where
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(json.dumps(data))
    return src, gold


def old_sets(dev_saved=None, github_saved=None):
    """Hand count from `ranked`: dev 1, heldout 1, github 2. Stale `span_ranks` would count 3, 2, 3."""
    dev = [q("D1", "python", "src/flask/app.py", 10, 12), q("D2", "python", "src/flask/app.py", 40, 41),
           q("D3", "javascript", "src/flask/cli.py", 30, 31,
             alternates=[{"repo": "flask", "file": "src/flask/views.py", "start_line": 1, "end_line": 5}])]
    dev_rk = {"D1": ranked((1, c("src/flask/app.py", 5, 20))),                      # rank 1: hit
              "D2": ranked((6, c("src/flask/app.py", 40, 41))),                     # rank 6: past the top 5
              "D3": ranked((1, c("src/flask/views.py", 1, 9)),                      # an alternate, not the gold
                           (3, c("src/flask/cli.py", 20, 40, read=28)))}            # read stops at 28 < 30
    held = [q("H1", "python", "src/flask/json.py", 7, 8), q("H2", "python", "src/flask/json.py", 50, 52)]
    held_rk = {"H1": ranked((5, c("src/flask/json.py", 1, 30))),                    # rank 5: hit
               "H2": ranked((2, c("src/flask/yaml.py", 50, 52)))}                   # same lines, other file
    gh = [q(f"G{n}", "typescript", "packages/zod/src/a.ts", 3, 4, repo="zod") for n in (1, 2, 3)]
    gh_rk = {"G1": ranked((3, c("packages/zod/src/a.ts", 1, 8, repo="zod"))),       # hit
             "G2": ranked((1, c("packages/zod/src/a.ts", 4, 4, repo="zod"))),       # hit
             "G3": ranked((2, c("packages/zod/src/a.ts", 3, 4, repo="arktype")),    # same path, other repo
                          (7, c("packages/zod/src/a.ts", 3, 4, repo="zod")))}       # rank 7
    return {"dev": (dev, dev_rk, {"D1": 1, "D2": 2, "D3": 3}, dev_saved or {"python": 1, "javascript": 0}),
            "heldout": (held, held_rk, {"H1": 3, "H2": 2}, {"python": 1}),
            "github": (gh, gh_rk, {"G1": 3, "G2": 1, "G3": 2}, github_saved or {"typescript": 2})}


def reproduce(cli, src, gold):
    return cli("--reproduce", "--source", src, *(a for s in gold for a in (f"--{s}", gold[s])))


def test_rescore_counts_ranked_not_stale_span_ranks(cli, tmp_path):
    """Break: counting saved `span_ranks`, a lenient or alternates hit, top-10, or ignoring file or repo."""
    got = reproduce(cli, *saved(tmp_path, old_sets()))
    assert "REPRODUCED dev=1 heldout=1 github=2" in got.stdout, got.stdout + got.stderr
    assert got.returncode == 0


@pytest.mark.parametrize("sets, bad", [
    (old_sets(dev_saved={"python": 1, "javascript": 1}), "dev"),   # 2 saved: what a lenient or alternates scorer gets
    (old_sets(github_saved={"typescript": 3}), "github"),          # 3 saved: what stale span_ranks give
])
def test_rescore_stops_when_a_reproduced_number_differs_from_the_saved_one(cli, tmp_path, sets, bad):
    """Break: echoing the saved numbers, skipping the compare, or blocking the wrong set."""
    got = reproduce(cli, *saved(tmp_path, sets))
    assert f"BLOCKED {bad}" in got.stdout, got.stdout + got.stderr
    assert got.returncode != 0 and "REPRODUCED" not in got.stdout
    assert [s for s in ("dev", "heldout", "github") if f"BLOCKED {s}" in got.stdout] == [bad]


@pytest.mark.parametrize("where, run", [
    ("20261121-101010-p4-r7-bge-gate/run-1/6d.json", 1),   # another dated bge-gate folder
    (f"{BGE}/run-2/6d.json", 2),                            # bge-gate's own run 2
    (f"{BGE}/run-1/6d.json", 2),                            # right path, but the file says run 2
    (f"{JINA}/run-1/6d.json", 1),                           # the jina-code M1 file: the old wrong baseline
])
def test_rescore_refuses_a_source_other_than_bge_run_1(cli, tmp_path, where, run):
    """Break: scoring any 6d-shaped file, or refusing every file. The same lists reproduce dev=1 heldout=1 github=2
    from bge-gate run 1, so the refusal is caused by the path or run, not by the contents."""
    (tmp_path / "ok").mkdir()
    control = reproduce(cli, *saved(tmp_path / "ok", old_sets()))
    assert "REPRODUCED dev=1 heldout=1 github=2" in control.stdout, control.stdout + control.stderr
    got = reproduce(cli, *saved(tmp_path, old_sets(), where=where, run=run))
    assert "BLOCKED source" in got.stdout, got.stdout + got.stderr
    assert got.returncode != 0 and "REPRODUCED" not in got.stdout


def test_rescore_refuses_the_real_bge_run_2_file(cli):
    """Break: the real bge-gate run-2 file (read only) is a mixed-run baseline if accepted; refusing run 1 as well is
    a broken source check, so run 1 of the same folder must reproduce."""
    control = cli("--reproduce", "--source", os.path.join(REAL, "run-1", "6d.json"))
    assert control.returncode == 0 and "REPRODUCED" in control.stdout, control.stdout + control.stderr
    got = cli("--reproduce", "--source", os.path.join(REAL, "run-2", "6d.json"))
    assert "BLOCKED source" in got.stdout, got.stdout + got.stderr
    assert got.returncode != 0 and "REPRODUCED" not in got.stdout


def test_rescore_refuses_the_real_jina_code_m1_file(cli):
    """Break: accepting the real jina-code M1 run-1 file (read only), the wrong old-index baseline QAD21 rules out."""
    got = cli("--reproduce", "--source", os.path.join(RUNS, JINA, "run-1", "6d.json"))
    assert "BLOCKED source" in got.stdout, got.stdout + got.stderr
    assert got.returncode != 0 and "REPRODUCED" not in got.stdout


def test_rescore_bge_reproduces_99_23_28(cli):
    """Break: refusing the real bge-gate run-1 file, or a wrong metric or set on it (read only, old gold by default)."""
    got = cli("--reproduce", "--source", os.path.join(REAL, "run-1", "6d.json"))
    assert "REPRODUCED dev=99 heldout=23 github=28" in got.stdout, got.stdout + got.stderr
    assert got.returncode == 0


def baselines(cli, tmp_path):
    """r9 gold over saved lists. Hand result: dev K1 hit, W1 hit, W2 miss, X1 n/a; heldout H miss; github G hit, X2 n/a."""
    dev = [q("R4-python-01", "python", "src/flask/app.py", 10, 12),
           q("R4-javascript-04", "javascript", "src/flask/app.py", 77, 106, widened=True),
           q("R4-tsx-14", "tsx", "src/flask/app.py", 200, 210, widened=True),
           q("R4-python-05-r9", "python", "src/flask/app.py", 300, 301)]
    dev_rk = {"R4-python-01": ranked((2, c("src/flask/app.py", 8, 11))),
              "R4-javascript-04": ranked((4, c("src/flask/app.py", 100, 120))),
              "R4-tsx-14": ranked((6, c("src/flask/app.py", 200, 210))),
              "R4-python-05": ranked((1, c("src/flask/app.py", 290, 310)))}   # the old id's list holds X1's gold
    gh = [q("R7-typescript-01", "typescript", "packages/zod/src/a.ts", 3, 4, repo="zod"),
          q("R7-typescript-02-r9", "typescript", "packages/zod/src/b.ts", 9, 9, repo="zod")]
    gh_rk = {"R7-typescript-01": ranked((1, c("packages/zod/src/a.ts", 1, 5, repo="zod"))),
             "R7-typescript-02": ranked()}
    held = [q("R6-python-03", "python", "src/flask/json.py", 7, 8)]
    sets = {"dev": (dev, dev_rk, {}, {}), "heldout": (held, {"R6-python-03": ranked()}, {}, {}),
            "github": (gh, gh_rk, {}, {})}
    src, gold = saved(tmp_path, sets)
    out = tmp_path / "baselines-r9.json"
    got = cli("--write-baselines", "--source", src, *(a for s in gold for a in (f"--{s}", gold[s])), "--out", out)
    assert got.returncode == 0 and out.exists(), got.stdout + got.stderr
    return json.loads(out.read_text())["sets"]


def test_rescore_gives_n_a_for_an_r9_question_and_never_counts_it(cli, tmp_path):
    """Break: scoring an `-r9` question on its old id's list (a hit here), or counting the truthy "n/a" as a hit."""
    sets = baselines(cli, tmp_path)
    assert sets["dev"]["main"]["R4-python-05-r9"] == "n/a" and sets["github"]["main"]["R7-typescript-02-r9"] == "n/a"
    assert (sets["dev"]["hits"], sets["heldout"]["hits"], sets["github"]["hits"]) == (2, 0, 1)


def test_rescore_scores_a_widened_id_in_both_the_main_and_the_widened_only_tables(cli, tmp_path):
    """Break: moving widened ids out of main, listing every id as widened, or a widened table that is always a hit."""
    sets = baselines(cli, tmp_path)
    assert {k: sets["dev"]["main"][k] for k in ("R4-python-01", "R4-javascript-04", "R4-tsx-14")} == {
        "R4-python-01": True, "R4-javascript-04": True, "R4-tsx-14": False}
    assert sets["dev"]["widened"] == {"R4-javascript-04": True, "R4-tsx-14": False}
    assert sets["heldout"]["widened"] == {} and sets["github"]["widened"] == {}
