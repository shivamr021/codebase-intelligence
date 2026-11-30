Results file: `semble/out/results-df687fc49fa9.jsonl`; fingerprint df687fc49fa9; questions with a Semble row: 200; missing: none
Semble rows marked not run: none

### Main table

| Set | n | Semble shared-line hit@5 | Ours 6d shared-line hit@5 | Ours 6d strict span-hit@5 | Ours 6-base shared-line hit@5 | Semble recall@10 |
|---|---|---|---|---|---|---|
| 80 untuned (github+heldout) | 80 | 24/80 (30%) | 51/80 (64%) | 51/80 (64%) | 43/80 (54%) | 34/80 (42%) |
| github 40 | 40 | 19/40 (48%) | 28/40 (70%) | 28/40 (70%) | 24/40 (60%) | 26/40 (65%) |
| heldout 40 | 40 | 5/40 (12%) | 23/40 (58%) | 23/40 (58%) | 19/40 (48%) | 8/40 (20%) |
| dev 120 | 120 | 46/120 (38%) | 99/120 (82%) | 99/120 (82%) | 88/120 (73%) | 51/120 (42%) |
| all 200 | 200 | 70/200 (35%) | 150/200 (75%) | 150/200 (75%) | 131/200 (66%) | 85/200 (42%) |

### Answers in test files

Path rule: `(^|/)(tests?|__tests__|testing)/|(^|/)test_[^/]*$|_test\.[^/.]+$|\.(test|spec)\.[^/]+$` on the gold file path. Questions: 21 {'github': 0, 'heldout': 7, 'dev': 14}

| id | gold file | Semble hit@5 | Ours 6d hit@5 | Ours 6d strict |
|---|---|---|---|---|
| R6-tsx-02 | excalidraw/packages/excalidraw/tests/elementLocking.test.tsx | no | no | no |
| R6-tsx-03 | excalidraw/packages/excalidraw/tests/dragCreate.test.tsx | no | no | no |
| R6-tsx-04 | excalidraw/packages/element/tests/frame.test.tsx | no | no | no |
| R6-tsx-05 | excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx | no | yes | yes |
| R6-tsx-06 | excalidraw/packages/excalidraw/actions/actionProperties.test.tsx | no | yes | yes |
| R6-tsx-08 | excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx | no | no | no |
| R6-tsx-09 | excalidraw/packages/excalidraw/components/Stats/stats.test.tsx | no | no | no |
| R4-tsx-01 | excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx | no | yes | yes |
| R4-tsx-03 | excalidraw/packages/excalidraw/components/Stats/stats.test.tsx | no | yes | yes |
| R4-tsx-05 | excalidraw/packages/excalidraw/tests/fitToContent.test.tsx | yes | yes | yes |
| R4-tsx-09 | excalidraw/packages/excalidraw/tests/flip.test.tsx | no | no | no |
| R4-tsx-11 | excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx | no | yes | yes |
| R4-tsx-13 | excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx | no | yes | yes |
| R4-tsx-15 | excalidraw/packages/element/tests/resize.test.tsx | no | yes | yes |
| R4-tsx-17 | excalidraw/packages/excalidraw/tests/search.test.tsx | no | yes | yes |
| R5-python-10 | requests/tests/testserver/server.py | no | yes | yes |
| R5-tsx-04 | excalidraw/packages/excalidraw/tests/excalidraw.test.tsx | no | yes | yes |
| R5-tsx-05 | excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx | no | yes | yes |
| R5-tsx-07 | excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx | no | yes | yes |
| R5-tsx-09 | excalidraw/packages/excalidraw/actions/actionFlip.test.tsx | no | no | no |
| R5-tsx-10 | excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx | no | yes | yes |

Totals: Semble 1/21, ours 6d 14/21

Main table without the test-file questions:

| Set | n | Semble shared-line hit@5 | Ours 6d shared-line hit@5 | Ours 6d strict span-hit@5 | Ours 6-base shared-line hit@5 | Semble recall@10 |
|---|---|---|---|---|---|---|
| 80 untuned (github+heldout) | 73 | 24/73 (33%) | 49/73 (67%) | 49/73 (67%) | 41/73 (56%) | 34/73 (47%) |
| github 40 | 40 | 19/40 (48%) | 28/40 (70%) | 28/40 (70%) | 24/40 (60%) | 26/40 (65%) |
| heldout 40 | 33 | 5/33 (15%) | 21/33 (64%) | 21/33 (64%) | 17/33 (52%) | 8/33 (24%) |
| dev 120 | 106 | 45/106 (42%) | 87/106 (82%) | 87/106 (82%) | 78/106 (74%) | 50/106 (47%) |
| all 200 | 179 | 69/179 (39%) | 136/179 (76%) | 136/179 (76%) | 119/179 (66%) | 84/179 (47%) |

### Per language, 80 untuned

| Language | n | Semble hit@5 | Ours 6d hit@5 | Ours 6d strict |
|---|---|---|---|---|
| python | 20 | 10/20 (50%) | 19/20 (95%) | 19/20 (95%) |
| javascript | 20 | 8/20 (40%) | 15/20 (75%) | 15/20 (75%) |
| typescript | 20 | 4/20 (20%) | 10/20 (50%) | 10/20 (50%) |
| tsx | 20 | 2/20 (10%) | 7/20 (35%) | 7/20 (35%) |

### Returned code size in the top 5 (per question, all 200)

| System | median lines | mean lines | median characters | mean characters |
|---|---|---|---|---|
| Semble | 93 | 97.1 | 3270 | 3605 |
| Ours 6d (lines start..end) | 180 | 178.2 | 6443 | 6145 |
| Ours 6d (lines read, start..read_end) | 178 | 176.7 | 6430 | 6117 |

### Wins and losses (shared-line hit@5, Semble vs ours 6d)

- github: Semble finds, 6d misses (1): R7-tsx-09
- github: 6d finds, Semble misses (10): R7-python-05, R7-python-09, R7-javascript-05, R7-javascript-09, R7-typescript-04, R7-typescript-06, R7-typescript-09, R7-tsx-02, R7-tsx-06, R7-tsx-07
- heldout: Semble finds, 6d misses (1): R6-typescript-03
- heldout: 6d finds, Semble misses (19): R6-python-01, R6-python-03, R6-python-04, R6-python-05, R6-python-06, R6-python-07, R6-python-08, R6-javascript-01, R6-javascript-02, R6-javascript-03, R6-javascript-08, R6-javascript-10, R6-typescript-01, R6-typescript-02, R6-typescript-04, R6-typescript-10, R6-tsx-05, R6-tsx-06, R6-tsx-07
- dev: Semble finds, 6d misses (0): none
- dev: 6d finds, Semble misses (53): R4-python-03, R4-python-04, R4-python-07, R4-python-10, R4-python-12, R4-python-16, R4-javascript-02, R4-javascript-08, R4-javascript-13, R4-javascript-14, R4-javascript-17, R4-javascript-18, R4-javascript-19, R4-javascript-20, R4-typescript-01, R4-typescript-02, R4-typescript-05, R4-typescript-06, R4-typescript-07, R4-typescript-12, R4-typescript-14, R4-typescript-19, R4-typescript-20, R4-tsx-01, R4-tsx-03, R4-tsx-06, R4-tsx-08, R4-tsx-11, R4-tsx-13, R4-tsx-15, R4-tsx-17, R4-tsx-18, R5-python-01, R5-python-03, R5-python-04, R5-python-07, R5-python-08, R5-python-10, R5-javascript-02, R5-javascript-03, R5-javascript-06, R5-javascript-07, R5-javascript-09, R5-javascript-10, R5-typescript-02, R5-typescript-03, R5-typescript-04, R5-typescript-06, R5-tsx-02, R5-tsx-04, R5-tsx-05, R5-tsx-07, R5-tsx-10

### Unreachable answers

- Gold files over 50000 bytes (our walker skips, walker.py:207): none
- Gold files Semble did not index: none

### Checks

- Questions whose top_k=5 list differs from the first 5 of the top_k=10 list: 170 ['R7-python-01', 'R7-python-02', 'R7-python-04', 'R7-python-05', 'R7-python-06', 'R7-python-08', 'R7-python-09', 'R7-python-10', 'R7-javascript-01', 'R7-javascript-02', 'R7-javascript-03', 'R7-javascript-04', 'R7-javascript-05', 'R7-javascript-06', 'R7-javascript-08', 'R7-javascript-09', 'R7-typescript-01', 'R7-typescript-02', 'R7-typescript-03', 'R7-typescript-04', 'R7-typescript-05', 'R7-typescript-06', 'R7-typescript-08', 'R7-typescript-09', 'R7-typescript-10', 'R7-tsx-01', 'R7-tsx-02', 'R7-tsx-03', 'R7-tsx-04', 'R7-tsx-05', 'R7-tsx-07', 'R7-tsx-08', 'R7-tsx-09', 'R6-python-01', 'R6-python-02', 'R6-python-04', 'R6-python-05', 'R6-python-06', 'R6-python-07', 'R6-python-09', 'R6-python-10', 'R6-javascript-01', 'R6-javascript-02', 'R6-javascript-03', 'R6-javascript-04', 'R6-javascript-05', 'R6-javascript-06', 'R6-javascript-07', 'R6-javascript-08', 'R6-javascript-09', 'R6-javascript-10', 'R6-typescript-01', 'R6-typescript-02', 'R6-typescript-03', 'R6-typescript-04', 'R6-typescript-05', 'R6-typescript-06', 'R6-typescript-07', 'R6-typescript-09', 'R6-typescript-10', 'R6-tsx-01', 'R6-tsx-02', 'R6-tsx-03', 'R6-tsx-04', 'R6-tsx-05', 'R6-tsx-06', 'R6-tsx-07', 'R6-tsx-08', 'R6-tsx-09', 'R6-tsx-10', 'R4-python-01', 'R4-python-02', 'R4-python-03', 'R4-python-05', 'R4-python-06', 'R4-python-08', 'R4-python-09', 'R4-python-10', 'R4-python-11', 'R4-python-12', 'R4-python-13', 'R4-python-14', 'R4-python-16', 'R4-python-17', 'R4-python-18', 'R4-python-20', 'R4-javascript-01', 'R4-javascript-02', 'R4-javascript-03', 'R4-javascript-04', 'R4-javascript-05', 'R4-javascript-06', 'R4-javascript-08', 'R4-javascript-10', 'R4-javascript-11', 'R4-javascript-12', 'R4-javascript-13', 'R4-javascript-14', 'R4-javascript-16', 'R4-javascript-17', 'R4-javascript-19', 'R4-javascript-20', 'R4-typescript-01', 'R4-typescript-02', 'R4-typescript-03', 'R4-typescript-05', 'R4-typescript-07', 'R4-typescript-08', 'R4-typescript-09', 'R4-typescript-10', 'R4-typescript-11', 'R4-typescript-12', 'R4-typescript-13', 'R4-typescript-14', 'R4-typescript-15', 'R4-typescript-17', 'R4-typescript-18', 'R4-typescript-19', 'R4-typescript-20', 'R4-tsx-01', 'R4-tsx-03', 'R4-tsx-04', 'R4-tsx-07', 'R4-tsx-09', 'R4-tsx-10', 'R4-tsx-11', 'R4-tsx-12', 'R4-tsx-13', 'R4-tsx-15', 'R4-tsx-16', 'R4-tsx-17', 'R4-tsx-18', 'R4-tsx-19', 'R4-tsx-20', 'R5-python-01', 'R5-python-02', 'R5-python-03', 'R5-python-04', 'R5-python-05', 'R5-python-06', 'R5-python-07', 'R5-python-08', 'R5-python-09', 'R5-python-10', 'R5-javascript-01', 'R5-javascript-02', 'R5-javascript-03', 'R5-javascript-04', 'R5-javascript-06', 'R5-javascript-08', 'R5-javascript-09', 'R5-javascript-10', 'R5-typescript-01', 'R5-typescript-02', 'R5-typescript-03', 'R5-typescript-04', 'R5-typescript-07', 'R5-typescript-08', 'R5-typescript-09', 'R5-typescript-10', 'R5-tsx-01', 'R5-tsx-02', 'R5-tsx-03', 'R5-tsx-04', 'R5-tsx-05', 'R5-tsx-06', 'R5-tsx-07', 'R5-tsx-08', 'R5-tsx-09', 'R5-tsx-10']
- Semble top-5 pieces: 1000; largest 110 lines; whole-line token count with our pinned tokenizer: max 1282 (R4-javascript-04 packages/excalidraw/fonts/Excalifont/index.ts:11-120), over our read limit 510 content tokens: 21 -> strict span-hit for Semble not applicable
