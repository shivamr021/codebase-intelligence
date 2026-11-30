"""Lane RT-T: red tests for P2 `is_library_file` and `test_signal` (seam S-LIB, `library.py`), PF section G rules R1-R8.
Real files in a temp git repo that is the current directory (DEC q9); no mocks; hand-worked literals; every table mixes
both answers. Contract: `is_library_file(rel)` True = library, False = test, ValueError = slash-free path with no
tracked root file of that name; `test_signal(rel)` True = passes (no listed framework import, or allow-listed).
Run: cd /home/anshu0312 && PYTHONDONTWRITEBYTECODE=1 personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_library.py"""
import importlib.util
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "library.py")
CORPUS = os.path.join(HERE, "..", "..", "shared", "data")


class _Missing:
    """Stands in for the unbuilt module, so each test fails (not errors) and names what is missing."""
    def __getattr__(self, name):
        pytest.fail(f"S-LIB not built: {LIB} has no {name}", pytrace=False)


@pytest.fixture
def L():
    if not os.path.isfile(LIB):
        return _Missing()
    spec = importlib.util.spec_from_file_location("lane_library", LIB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lane_library"] = mod
    spec.loader.exec_module(mod)
    return mod


# rel -> is_library_file answer, one table per row; all paths are tracked at the corpus pins unless marked
ROW15 = {"src/requests/models.py": True, "tests/test_requests.py": False}
ROW16 = {"packages/excalidraw/actions/actionFlip.test.tsx": False, "packages/excalidraw/actions/actionFlip.ts": True}
ROW17 = {
    "test/specs/controller.bar.tests.js": False, "test/fixtures/controller.bar/aligned-pixels.js": False,
    "tests/testserver/server.py": False, "packages/utils/src/test-utils.ts": False,
    "packages/resolution/test-resolution.ts": False, "packages/treeshake/zod-boolean.ts": False,
    "scripts/fail-on-console.ts": False, "src/controllers/controller.bar.js": True, "scripts/check-semver.ts": True,
    "packages/integration/fixtures/ai-sdk/index.ts": False,  # zod: R2 `fixtures` alone, no `test` folder above it
    "src/core/core.plugins.tests.js": False,  # lab-made: R4 `*.tests.js` alone, outside `test/`
}
ROW18 = {"src/flask/testing.py": True, "packages/bench/arktype-morph-test.ts": True,
         "packages/resolution/test-resolution.ts": False}
ROW19 = {"Tests/compat.py": False, "packages/excalidraw/__TESTS__/helpers/api.ts": False,  # both lab-made case shapes
         "./tests/testserver/server.py": False, "./src/requests/models.py": True, "./scripts/fail-on-console.ts": False}
ROW20_ROOT = {"vitest.config.ts": True, "setupTests.ts": False}
ROW49 = {"docs/_themes/flask_theme_support.py": True, "examples/celery/src/task_app/tasks.py": True,
         "excalidraw-app/ExcalidrawPlusIframeExport.tsx": True, "examples/tutorial/tests/conftest.py": False}
ROW55 = {"packages/resolution/src/index.ts": False, "packages/resolution/src/index.cts": False,
         "packages/resolution/src/index.mts": False, "packages/zod/src/index.ts": True}
ROW56 = {"vitest.config.ts": True, "karma.conf.cjs": True, "packages/zod/vitest.config.ts": True,
         "setupTests.ts": False}
ROW58 = {"setupTests.ts": False, "packages/excalidraw/components/Sidebar/siderbar.test.helpers.tsx": False,
         "packages/excalidraw/components/Sidebar/Sidebar.tsx": True}

SIGNAL_CASES = {  # rel -> (file text, passes test_signal); flask's real `testing.py:11-14` imports werkzeug.test, click
    "packages/zod/src/v4/core/util.ts": ('import { expect } from "vitest";\nexport const u = 1;\n', False),
    "packages/zod/src/v4/core/errors.ts": ('import { jest } from "@jest/globals";\n', False),
    "packages/excalidraw/components/App.tsx": ('import { render } from "@testing-library/react";\n', False),
    "src/requests/utils.py": ("from unittest import mock\n", False),
    "src/flask/helpers2.py": ("import pytest\nfrom werkzeug.test import Client\n", False),  # lab-made: not allow-listed
    "src/flask/testing.py": ("import pytest\nfrom werkzeug.test import Client\n", True),  # same text, allow-listed
    "src/flask/sessions.py": ("import werkzeug.test\nfrom click.testing import CliRunner\n", True),  # no listed one
    "packages/zod/src/v4/core/api.ts": ('import { z } from "./schemas";\n', True),
    "src/requests/models.py": ("import json\n", True),
    "src/requests/testing.py": ("import pytest\n", False),  # lab-made: the allow-list is a path, not a basename
}
SIGNAL = {rel: passes for rel, (_, passes) in SIGNAL_CASES.items()}
TEXT = {rel: text for rel, (text, _) in SIGNAL_CASES.items()}
TABLES = (ROW15, ROW16, ROW17, ROW18, ROW19, ROW20_ROOT, ROW49, ROW55, ROW56, ROW58, SIGNAL)
TRACKED = {os.path.normpath(rel): TEXT.get(rel, "") for t in TABLES for rel in t}
UNTRACKED = {"models.py": ""}  # written at the root, never added: still no tracked root file of that name


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A git checkout holding TRACKED (added to the index) and UNTRACKED, used as the current directory."""
    for rel, text in {**TRACKED, **UNTRACKED}.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "--", *TRACKED], check=True)
    monkeypatch.chdir(tmp_path)


def _answers(L, table):
    return {rel: L.is_library_file(rel) for rel in table}


def test_library_requests_models_is_library(L, repo):
    """Row 15 (middle, new). Break: a rule that calls every `.py` under a folder a test, or a constant answer."""
    assert _answers(L, ROW15) == ROW15


def test_library_action_flip_test_is_test(L, repo):
    """Row 16 (middle, new). Break: R1 (the app's `.test.tsx` suffix) dropped, so a test file reads as library."""
    assert _answers(L, ROW16) == ROW16


def test_library_r1_app_tests_are_never_library(L, monkeypatch):
    """Row 16 (middle, new), over the 5 pinned checkouts. Break: an R1 suffix dropped; R1 via `coverage.py:27`."""
    spec = importlib.util.spec_from_file_location("lane_coverage", os.path.join(HERE, "..", "coverage", "coverage.py"))
    C = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(C)
    seen = 0
    for name in ("requests", "flask", "chartjs", "zod", "excalidraw"):
        root = os.path.join(CORPUS, name)
        monkeypatch.chdir(root)
        for rel in C.code_files(root):
            if C.walker().is_test_file(os.path.basename(rel)):
                seen += 1
                assert L.is_library_file(rel) is False, rel
    assert seen == 393  # PF-G table, column "by R1": 9 + 27 + 1 + 203 + 153
    assert L.is_library_file("packages/excalidraw/actions/actionFlip.ts") is True  # an always-False build fails here


def test_library_test_edges_the_app_rule_misses(L, repo):
    """Row 17 (edge, new). Breaks: R2 folders, R4 `*.tests.js`, R5 `test-utils.*`, R7 `test-` or the R8 list missing
    (zod `vitest.config.ts:22`, `bundle-size.test.ts:84`); contrasts catch R8 = `scripts/`, a `controller.bar` rule."""
    assert _answers(L, ROW17) == ROW17


def test_library_library_edges_named_test_but_not_tests(L, repo):
    """Row 18 (edge, new). Breaks: a `testing` substring rule (flask's FlaskClient module), a `-test` suffix rule
    (zod bench). The contrast `test-resolution.ts` (R7, `test-` prefix) must stay a test."""
    assert _answers(L, ROW18) == ROW18


def test_library_signal_allow_list_is_by_path(L, repo):
    """Row 18 (edge, new). Break: no allow-list (the allow-listed file fails), or an allow-list by text. The same
    `import pytest` text passes only at `src/flask/testing.py`; werkzeug.test/click.testing pass anywhere."""
    want = {rel: SIGNAL[rel] for rel in ("src/flask/testing.py", "src/flask/helpers2.py", "src/flask/sessions.py")}
    assert {rel: L.test_signal(rel) for rel in want} == want


def test_library_case_and_leading_dot_slash(L, repo):
    """Row 19 (bad, new). Breaks: folder names matched without lower-casing (PF-G "All matching is lower case"), and a
    leading `./` that hides the first folder or turns `./src/...` into a refused or different answer."""
    assert _answers(L, ROW19) == ROW19


@pytest.mark.parametrize("bare", ["models.py", "actionFlip.test.tsx", "server.py"])
def test_library_bare_basename_refused(L, repo, bare):
    """Row 20 (bad, new; DEC q9). Break: the `coverage.py:57` mistake, answering from a basename alone. Refused: a
    slash-free name with no tracked root file (`models.py` exists at the root but is untracked)."""
    with pytest.raises(ValueError):
        L.is_library_file(bare)


def test_library_root_files_are_answered(L, repo):
    """Row 20 (bad, new; DEC q9). Break: refusing every slash-free path, so real root files get no answer."""
    assert _answers(L, ROW20_ROOT) == ROW20_ROOT


def test_library_signal_fails_on_framework_import(L, repo):
    """Row 21 (bad, new). Breaks: `test_signal` that never reads imports, misses a listed framework (vitest, jest,
    testing-library, unittest), or flags any import containing `test`."""
    assert {rel: L.test_signal(rel) for rel in SIGNAL} == SIGNAL


def test_library_code_outside_core_package_is_library(L, repo):
    """Row 49 (edge, new; PF A8, QAD19). Break: counting only package `src/` (the rejected option), so docs (requests),
    examples (flask) and `excalidraw-app` drop out. Contrast: a flask example's own `tests/conftest.py` (R2, R3)."""
    assert _answers(L, ROW49) == ROW49


def test_library_signal_never_calls_is_library_file(L, repo, monkeypatch):
    """Row 50 (bad, new; PF:31 "This check never calls N1"). Break: `test_signal` that defers to `is_library_file`,
    so a hole in N1 hides from the gate. With N1 replaced by a raiser, every SIGNAL answer is unchanged."""

    def raiser(rel):
        raise AssertionError(f"test_signal called is_library_file({rel!r})")
    monkeypatch.setattr(L, "is_library_file", raiser)
    assert {rel: L.test_signal(rel) for rel in SIGNAL} == SIGNAL


def test_library_resolution_src_is_test_input(L, repo):
    """Row 55 (edge, new; R8, DEC q2). Break: R8 missing the resolution package (only built and checked by
    `attw.test.ts` and `test-resolution.ts`, PF:59) or one of its extensions. Contrast: zod's `src/index.ts`."""
    assert _answers(L, ROW55) == ROW55


def test_library_test_configs_stay_library(L, repo):
    """Row 56 (edge, new; DEC q3). Break: config caught as a test by a `vitest`/`karma` name rule, or root config
    refused as a bare basename (DEC q9: both are tracked root files). Contrast: root `setupTests.ts` (R5)."""
    assert _answers(L, ROW56) == ROW56


def test_library_r5_helpers_are_tests(L, repo):
    """Row 58 (edge, new; R5, PF:237, PF:254). Break: R5's `setupTests.*` or `*.test.helpers.*` missing (R1 misses
    both). Contrast: `Sidebar.tsx` beside the helper stays library, catching a whole-folder rule."""
    assert _answers(L, ROW58) == ROW58
