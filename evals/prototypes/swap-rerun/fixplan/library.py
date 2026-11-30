"""Seam S-LIB (PF section G): which tracked code files are library code, and an independent test-import gate.
`is_library_file(rel)` True = library, False = test (rules R1-R8); a slash-free path that is no tracked root file raises
ValueError (DEC q9). `library_files(root)` = tracked code files that are library. `test_signal(rel)` never calls
`is_library_file`: True = no listed test-framework import, or the path is on the reviewed allow-list."""
import importlib.util
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

R2_FOLDERS = {"test", "tests", "__tests__", "__mocks__", "fixtures", "__fixtures__"}
R1_SUFFIXES = (".test.js", ".test.ts", ".test.jsx", ".test.tsx", ".spec.js", ".spec.ts", ".spec.jsx", ".spec.tsx")
R4_EXTRA = tuple(f".{kind}.{ext}" for kind in ("test", "spec") for ext in ("cjs", "mjs", "cts", "mts"))
R5_PREFIXES = ("test-utils.", "test_utils.", "setuptests.", "vitest.setup.")
R6_SUFFIXES = (".test-d.ts", ".test-d.tsx")
R8_FILES = {  # test inputs (PF-G R8; zod); extras found by the repo scan are added here with their config line
    "scripts/fail-on-console.ts", "scripts/enable-compile.ts",
    "packages/resolution/src/index.ts", "packages/resolution/src/index.cts", "packages/resolution/src/index.mts",
}
R8_TREESHAKE = "packages/treeshake/"  # a package that exists only to be tested: its non-test .ts files
SIGNAL_ALLOW = {"src/flask/testing.py"}  # reviewed: flask's FlaskClient, a library module that imports test tooling
_PY_IMPORT = re.compile(r"^\s*(?:import|from)\s+(pytest|unittest)\b", re.M)
_JS_IMPORT = re.compile(r"""(?:from\s*|import\s*\(?\s*|require\(\s*)["'](vitest|@jest/globals|@testing-library/[^"']*)["']""")


def _norm(rel):
    rel = rel.replace("\\", "/").lower()
    while rel.startswith("./"):
        rel = rel[2:]
    return rel


def _tracked_root_file(name, root):
    out = subprocess.run(["git", "-C", root, "ls-files", "-z", "--", name], capture_output=True, text=True, check=False)
    return name in out.stdout.split("\0")


def is_library_file(rel, root="."):
    path = _norm(rel)
    if "/" not in path and not _tracked_root_file(rel.removeprefix("./"), root):
        raise ValueError(f"bare basename with no tracked root file: {rel!r}")
    *folders, name = path.split("/")
    if (name.startswith("test_") or name.endswith("_test.py") or name.endswith(R1_SUFFIXES)  # R1: walker.py:97-113
            or R2_FOLDERS.intersection(folders)  # R2
            or name == "conftest.py"  # R3
            or name.endswith(".tests.js") or ".specs." in name or name.endswith(R4_EXTRA)  # R4
            or name.startswith(R5_PREFIXES) or ".test.helpers." in name  # R5
            or name.endswith(R6_SUFFIXES)  # R6
            or name.startswith("test-")  # R7
            or path in R8_FILES  # R8
            or (path.startswith(R8_TREESHAKE) and name.endswith(".ts"))):
        return False
    return True


def _coverage():
    spec = importlib.util.spec_from_file_location("lane_coverage", os.path.join(HERE, "..", "coverage", "coverage.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def library_files(root):
    """Tracked code files (coverage.code_files) that are library code, sorted."""
    return [rel for rel in _coverage().code_files(root) if is_library_file(rel, root)]


def test_signal(rel, root="."):
    if _norm(rel) in SIGNAL_ALLOW:
        return True
    with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    return not (_PY_IMPORT.search(text) or _JS_IMPORT.search(text))
