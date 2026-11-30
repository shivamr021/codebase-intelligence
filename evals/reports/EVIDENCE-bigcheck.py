"""Read only: does the new index (index.build_row_n) give pieces for the 3 big-file question spans?"""
import importlib.util, os
LAB = "/home/anshu0312/personal/ai-feature-lab/p4-chunking"
spec = importlib.util.spec_from_file_location("idx", os.path.join(LAB, "swap-rerun/fixplan/index.py"))
idx = importlib.util.module_from_spec(spec); spec.loader.exec_module(idx)
WANT = {"excalidraw": [("packages/excalidraw/components/App.tsx", 6055, 6060),
                       ("packages/excalidraw/components/App.tsx", 9958, 9976)],
        "zod": [("packages/zod/src/v3/types.ts", 1354, 1361)]}
for repo, spans in WANT.items():
    root = os.path.join(idx.R.DATA, repo)
    files = {i["rel_path"] for i in idx.library_infos(root)}
    pieces = idx.build_row_n(root, repo)
    for f, s, e in spans:
        mine = [p for p in pieces if p["file"] == f]
        hold = [p for p in mine if p["start_line"] <= s and e <= p["end_line"]]
        print(f"{repo} {f}:{s}-{e} in_index_files={f in files} pieces_in_file={len(mine)} "
              f"pieces_holding_span={len(hold)} " + ",".join(f"{p['name']}@{p['start_line']}-{p['end_line']}" for p in hold[:3]))
