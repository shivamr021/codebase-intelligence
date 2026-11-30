╭──────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 chunking: LlamaIndex CodeSplitter                                                         │
│ Line windows against CodeSplitter (raw and snapped), scored on rules 1-3 and the 9 P4 cases. │
│ 2 runs × 3 strategies × (9 cases + 2 repos)                                                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────╯
───────────────────────────────────────────── 9 P4 cases: before (line windows) / after (LlamaIndex raw) ─────────────────────────────────────────────
                                                         Case Report                                                          
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #     ┃ Case                                                                      ┃ Before ┃ After ┃ Snapped ┃    Delta    ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━┩
│ P4-M2 │ A long function becomes windows covering every line                       │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-E1 │ Exactly at the limit stays one chunk                                      │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-E2 │ Over-limit fallback chunk (file with no functions, 12 lines)              │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-E3 │ Over-limit module chunk: 40 top-level lines (5-44) between two functions  │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-E4 │ Overlap of 2 lines                                                        │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-E6 │ Text over 3000 characters (3,500) in 12 long words, under the token limit │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-E7 │ The 2 special tokens count: 18 words = limit, so it splits                │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-B1 │ One line alone over the limit (line 3 holds 30 words)                     │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
├───────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┼─────────────┤
│ P4-B2 │ Form feed inside line 3 of a 12-line fallback file                        │  PASS  │ FAIL  │  FAIL   │ REGRESSED ✗ │
└───────┴───────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────┴─────────────┘
  Line windows       : 9/9 passed, 0 case units whose parse raised
  LlamaIndex raw     : 0/9 passed, 9 case units whose parse raised
  LlamaIndex snapped : 0/9 passed, 9 case units whose parse raised
  Regressions (before PASS → after FAIL) : 9
  Fixes       (before FAIL → after PASS) : 0
────────────────────────────────────────────────────────────────── Failure Details ───────────────────────────────────────────────────────────────────

P4-M2 (LlamaIndex raw)
  Expected: [[1, 4], [5, 8]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E1 (LlamaIndex raw)
  Expected: [[1, 4]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E2 (LlamaIndex raw)
  Expected: [[1, 4], [5, 8], [9, 12]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E3 (LlamaIndex raw)
  Expected: [[5, 8], [9, 12], [13, 16], [17, 20], [21, 24], [25, 28], [29, 32], [33, 36], [37, 40], [41, 44]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E4 (LlamaIndex raw)
  Expected: [[1, 4], [3, 6], [5, 8]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E6 (LlamaIndex raw)
  Expected: [[1, 3]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E7 (LlamaIndex raw)
  Expected: [[1, 4], [5, 5]]
  Got:      []
  Failed Reason: windows differ from the row

P4-B1 (LlamaIndex raw)
  Expected: [[1, 2], [3, 3], [4, 5]]
  Got:      []
  Failed Reason: windows differ from the row

P4-B2 (LlamaIndex raw)
  Expected: [[1, 4], [5, 8], [9, 12]]
  Got:      []
  Failed Reason: windows differ from the row

P4-M2 (LlamaIndex snapped)
  Expected: [[1, 4], [5, 8]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E1 (LlamaIndex snapped)
  Expected: [[1, 4]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E2 (LlamaIndex snapped)
  Expected: [[1, 4], [5, 8], [9, 12]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E3 (LlamaIndex snapped)
  Expected: [[5, 8], [9, 12], [13, 16], [17, 20], [21, 24], [25, 28], [29, 32], [33, 36], [37, 40], [41, 44]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E4 (LlamaIndex snapped)
  Expected: [[1, 4], [3, 6], [5, 8]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E6 (LlamaIndex snapped)
  Expected: [[1, 3]]
  Got:      []
  Failed Reason: windows differ from the row

P4-E7 (LlamaIndex snapped)
  Expected: [[1, 4], [5, 5]]
  Got:      []
  Failed Reason: windows differ from the row

P4-B1 (LlamaIndex snapped)
  Expected: [[1, 2], [3, 3], [4, 5]]
  Got:      []
  Failed Reason: windows differ from the row

P4-B2 (LlamaIndex snapped)
  Expected: [[1, 4], [5, 8], [9, 12]]
  Got:      []
  Failed Reason: windows differ from the row

───────────────────────────────────────────────────────── Repo: requests (limit 512 tokens) ──────────────────────────────────────────────────────────
  25 files, 279 functions, 16 over 512 tokens
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┓
┃ Measure                         ┃ Line windows ┃ LlamaIndex raw ┃ LlamaIndex snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit       │            0 │              0 │                  3 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 1: max tokens              │          512 │            512 │                559 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Unsplittable single lines       │            0 │              0 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 2: chunks with wrong lines │            0 │            242 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 3: function lines lost     │            0 │            245 │                  9 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 3: functions losing lines  │            0 │            201 │                  9 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Lines cut short                 │            0 │              3 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Units whose parse raised        │            - │              0 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Chunks                          │          299 │            324 │                324 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Median tokens                   │          111 │            105 │                105 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Seconds                         │         0.64 │            1.5 │               1.48 │
└─────────────────────────────────┴──────────────┴────────────────┴────────────────────┘
  Line windows        chunks with the file's exact lines   XXXXXXXXXXXXXXXXXXXX  299/299  (100%)
  Line windows        chunks within limit                  XXXXXXXXXXXXXXXXXXXX  299/299  (100%)
  LlamaIndex raw      chunks with the file's exact lines   XXXXX...............  82/324  (25%)
  LlamaIndex raw      chunks within limit                  XXXXXXXXXXXXXXXXXXXX  324/324  (100%)
  LlamaIndex snapped  chunks with the file's exact lines   XXXXXXXXXXXXXXXXXXXX  324/324  (100%)
  LlamaIndex snapped  chunks within limit                  XXXXXXXXXXXXXXXXXXXX  321/324  (99%)
─────────────────────────────────────────────────────────── Repo: flask (limit 512 tokens) ───────────────────────────────────────────────────────────
  49 files, 406 functions, 13 over 512 tokens
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┓
┃ Measure                         ┃ Line windows ┃ LlamaIndex raw ┃ LlamaIndex snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit       │            0 │              0 │                  3 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 1: max tokens              │          512 │            512 │                526 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Unsplittable single lines       │            0 │              0 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 2: chunks with wrong lines │            0 │            312 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 3: function lines lost     │            0 │            312 │                  4 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Rule 3: functions losing lines  │            0 │            290 │                  3 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Lines cut short                 │            0 │              3 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Units whose parse raised        │            - │              0 │                  0 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Chunks                          │          424 │            435 │                435 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Median tokens                   │          105 │            104 │                104 │
├─────────────────────────────────┼──────────────┼────────────────┼────────────────────┤
│ Seconds                         │         0.81 │           1.18 │               1.25 │
└─────────────────────────────────┴──────────────┴────────────────┴────────────────────┘
  Line windows        chunks with the file's exact lines   XXXXXXXXXXXXXXXXXXXX  424/424  (100%)
  Line windows        chunks within limit                  XXXXXXXXXXXXXXXXXXXX  424/424  (100%)
  LlamaIndex raw      chunks with the file's exact lines   XXXXXX..............  123/435  (28%)
  LlamaIndex raw      chunks within limit                  XXXXXXXXXXXXXXXXXXXX  435/435  (100%)
  LlamaIndex snapped  chunks with the file's exact lines   XXXXXXXXXXXXXXXXXXXX  435/435  (100%)
  LlamaIndex snapped  chunks within limit                  XXXXXXXXXXXXXXXXXXXX  432/435  (99%)
────────────────────────────────────────────────────────────────── Overall Summary ───────────────────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
  Overlap: CodeSplitter never reads chunk_lines_overlap, so P4-E4 gets overlap 0 (library limit).
                                             Results                                              
┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Strategy           ┃ Cases passed ┃ requests: over / wrong / lost ┃ flask: over / wrong / lost ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Line windows       │     9/9      │           0 / 0 / 0           │         0 / 0 / 0          │
├────────────────────┼──────────────┼───────────────────────────────┼────────────────────────────┤
│ LlamaIndex raw     │     0/9      │         0 / 242 / 245         │       0 / 312 / 312        │
├────────────────────┼──────────────┼───────────────────────────────┼────────────────────────────┤
│ LlamaIndex snapped │     0/9      │           3 / 0 / 9           │         3 / 0 / 4          │
└────────────────────┴──────────────┴───────────────────────────────┴────────────────────────────┘
╭──────────────────────────────────────────────────────────────────── Conclusion ────────────────────────────────────────────────────────────────────╮
│ Verdict: Line windows wins with 0 rule 1-3 faults on the repos. LlamaIndex raw: 1111 faults, 0/9 cases; snapped: 19 faults; line windows: 0        │
│ faults.                                                                                                                                            │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
