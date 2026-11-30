# Evidence: new index holds the big-file spans (orchestrator run 2026-11-23)

Script: /home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/EVIDENCE-bigcheck.py (copy of the scratchpad script). Command: PYTHONDONTWRITEBYTECODE=1 /home/anshu0312/personal/ai-feature-lab/p4-chunking/.venv-app/bin/python bigcheck.py

```
excalidraw packages/excalidraw/components/App.tsx:6055-6060 in_index_files=True pieces_in_file=755 pieces_holding_span=2 App@6019-6066,getElementsAtPosition@6040-6078
excalidraw packages/excalidraw/components/App.tsx:9958-9976 in_index_files=True pieces_in_file=755 pieces_holding_span=1 anonymous@9928-9996
zod packages/zod/src/v3/types.ts:1354-1361 in_index_files=True pieces_in_file=642 pieces_holding_span=1 floatSafeRemainder@1354-1361
```

Recount of library lines via index.gate_n (recount.py, exit 0):
```
requests	22	5557	test_signal_failures=0
flask	35	8051	test_signal_failures=0
chartjs	106	22116	test_signal_failures=0
zod	286	46624	test_signal_failures=0
excalidraw	566	142266	test_signal_failures=0
TOTAL	1015	224614
```

Q2 dry run rerun (exit 1):
```
exit=1
R5-tsx-07: no unit in units-excalidraw.json holds packages/element/src/stickyNote.ts:406-423
R6-tsx-02: no unit in units-excalidraw.json holds packages/excalidraw/components/App.tsx:6055-6060
R6-tsx-03: no unit in units-excalidraw.json holds packages/excalidraw/components/App.tsx:9958-9976
R7-typescript-02: no unit in units-zod.json holds packages/zod/src/v3/types.ts:1354-1361
REFUSED 4 n=178 unread=69 ties=0

[exited with code 0]
```
