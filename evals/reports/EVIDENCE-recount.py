"""Recount library files and non-blank library lines per R4 repo via index.gate_n (read only)."""
import importlib.util, os, sys
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
spec = importlib.util.spec_from_file_location("idx", os.path.join(LAB, "swap-rerun/fixplan/index.py"))
idx = importlib.util.module_from_spec(spec); spec.loader.exec_module(idx)
R = idx.R
tf = tl = 0
for repo in ("requests", "flask", "chartjs", "zod", "excalidraw"):
    root = os.path.join(R.DATA, repo)
    out = idx.gate_n(root, [])
    files = len(idx.L.library_files(root))
    nb = out["nonblank"]
    nb = sum(nb.values()) if isinstance(nb, dict) else nb
    tf += files; tl += nb
    print(f"{repo}\t{files}\t{nb}\ttest_signal_failures={len(out['test_signal_failures'])}")
print(f"TOTAL\t{tf}\t{tl}")
