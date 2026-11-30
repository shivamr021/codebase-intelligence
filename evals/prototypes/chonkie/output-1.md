╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 chunking: Chonkie CodeChunker 1.7.0                                                                               │
│ Line windows (before) against Chonkie raw offsets (after) and Chonkie snapped to lines, scored on rules 1-3 and the  │
│ 9 P4 cases.                                                                                                          │
│ 2 runs × 3 strategies × (9 cases + 2 repos)                                                                          │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
─────────────────────────────── 9 P4 cases: before (line windows) / after (Chonkie raw) ────────────────────────────────
                                                      Case Report                                                       
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ #     ┃ Case                                                                ┃ Before ┃ After ┃    Delta    ┃ Snapped ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━┩
│ P4-M2 │ A long function becomes windows covering every line                 │  PASS  │ PASS  │    same     │  PASS   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-E1 │ Exactly at the limit stays one chunk                                │  PASS  │ PASS  │    same     │  PASS   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-E2 │ Over-limit fallback chunk (file with no functions, 12 lines)        │  PASS  │ PASS  │    same     │  PASS   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-E3 │ Over-limit module chunk: 40 top-level lines (5-44) between two      │  PASS  │ PASS  │    same     │  PASS   │
│       │ functions                                                           │        │       │             │         │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-E4 │ Overlap of 2 lines                                                  │  PASS  │ FAIL  │ REGRESSED ✗ │  FAIL   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-E6 │ Text over 3000 characters (3,500) in 12 long words, under the token │  PASS  │ PASS  │    same     │  PASS   │
│       │ limit                                                               │        │       │             │         │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-E7 │ The 2 special tokens count: 18 words = limit, so it splits          │  PASS  │ FAIL  │ REGRESSED ✗ │  FAIL   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-B1 │ One line alone over the limit (line 3 holds 30 words)               │  PASS  │ FAIL  │ REGRESSED ✗ │  FAIL   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-B2 │ Form feed inside line 3 of a 12-line fallback file                  │  PASS  │ PASS  │    same     │  PASS   │
└───────┴─────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴─────────┘
  Line windows     : 9/9 passed
  Chonkie raw      : 6/9 passed
  Chonkie snapped  : 6/9 passed
  Regressions (before PASS → after FAIL) : 3
  Fixes       (before FAIL → after PASS) : 0
─────────────────────────────────────────────────── Failure Details ────────────────────────────────────────────────────

P4-E4 (Chonkie raw)
  Expected: [[1, 4], [3, 6], [5, 8]]
  Got:      [[1, 4], [5, 8]]
  Failed Reason: windows differ from the row
  Library limit: Chonkie has no line overlap; overlap=2 is not used.

P4-E7 (Chonkie raw)
  Expected: [[1, 4], [5, 5]]
  Got:      [[1, 4], [4, 5]]
  Failed Reason: windows differ from the row

P4-B1 (Chonkie raw)
  Expected: [[1, 2], [3, 3], [4, 5]]
  Got:      [[1, 2], [3, 3], [3, 3], [3, 5]]
  Failed Reason: windows differ from the row

P4-E4 (Chonkie snapped)
  Expected: [[1, 4], [3, 6], [5, 8]]
  Got:      [[1, 4], [5, 8]]
  Failed Reason: windows differ from the row
  Library limit: Chonkie has no line overlap; overlap=2 is not used.

P4-E7 (Chonkie snapped)
  Expected: [[1, 4], [5, 5]]
  Got:      [[1, 4], [4, 5]]
  Failed Reason: windows differ from the row

P4-B1 (Chonkie snapped)
  Expected: [[1, 2], [3, 3], [4, 5]]
  Got:      [[1, 2], [3, 3], [3, 3], [3, 5]]
  Failed Reason: windows differ from the row

────────────────────────────────────────── Repo: requests (limit 512 tokens) ───────────────────────────────────────────
  25 files, 279 functions, 16 over 512 tokens
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Measure                         ┃ Line windows ┃ Chonkie raw ┃ Chonkie snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit       │            0 │           4 │               5 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 1: max tokens              │          512 │         533 │             533 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Unsplittable single lines       │            0 │           0 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 2: chunks with wrong lines │            0 │          29 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 3: function lines lost     │            0 │           0 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 3: functions losing lines  │            0 │           0 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Lines cut short                 │            0 │          17 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Chunks                          │          299 │         301 │             301 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Median tokens                   │          111 │         112 │             112 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Seconds                         │          0.6 │        0.23 │            0.24 │
└─────────────────────────────────┴──────────────┴─────────────┴─────────────────┘
  Line windows      chunks within limit   XXXXXXXXXXXXXXXXXXXX  299/299  (100%)
  Line windows      chunks with right lines XXXXXXXXXXXXXXXXXXXX  299/299  (100%)
  Chonkie raw       chunks within limit   XXXXXXXXXXXXXXXXXXXX  297/301  (98%)
  Chonkie raw       chunks with right lines XXXXXXXXXXXXXXXXXX..  272/301  (90%)
  Chonkie snapped   chunks within limit   XXXXXXXXXXXXXXXXXXXX  296/301  (98%)
  Chonkie snapped   chunks with right lines XXXXXXXXXXXXXXXXXXXX  301/301  (100%)
──────────────────────────────────────────── Repo: flask (limit 512 tokens) ────────────────────────────────────────────
  49 files, 406 functions, 13 over 512 tokens
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Measure                         ┃ Line windows ┃ Chonkie raw ┃ Chonkie snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit       │            0 │           1 │               5 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 1: max tokens              │          512 │         516 │             524 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Unsplittable single lines       │            0 │           0 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 2: chunks with wrong lines │            0 │          21 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 3: function lines lost     │            0 │           0 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Rule 3: functions losing lines  │            0 │           0 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Lines cut short                 │            0 │          12 │               0 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Chunks                          │          424 │         425 │             425 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Median tokens                   │          105 │         105 │             105 │
├─────────────────────────────────┼──────────────┼─────────────┼─────────────────┤
│ Seconds                         │         0.78 │         0.3 │            0.31 │
└─────────────────────────────────┴──────────────┴─────────────┴─────────────────┘
  Line windows      chunks within limit   XXXXXXXXXXXXXXXXXXXX  424/424  (100%)
  Line windows      chunks with right lines XXXXXXXXXXXXXXXXXXXX  424/424  (100%)
  Chonkie raw       chunks within limit   XXXXXXXXXXXXXXXXXXXX  424/425  (99%)
  Chonkie raw       chunks with right lines XXXXXXXXXXXXXXXXXXX.  404/425  (95%)
  Chonkie snapped   chunks within limit   XXXXXXXXXXXXXXXXXXXX  420/425  (98%)
  Chonkie snapped   chunks with right lines XXXXXXXXXXXXXXXXXXXX  425/425  (100%)
─────────────────────────────────────────────────── Overall Summary ────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
                                            Results                                            
┏━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Strategy        ┃ Cases passed ┃ requests: over / wrong / lost ┃ flask: over / wrong / lost ┃
┡━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Line windows    │     9/9      │           0 / 0 / 0           │         0 / 0 / 0          │
├─────────────────┼──────────────┼───────────────────────────────┼────────────────────────────┤
│ Chonkie raw     │     6/9      │          4 / 29 / 0           │         1 / 21 / 0         │
├─────────────────┼──────────────┼───────────────────────────────┼────────────────────────────┤
│ Chonkie snapped │     6/9      │           5 / 0 / 0           │         5 / 0 / 0          │
└─────────────────┴──────────────┴───────────────────────────────┴────────────────────────────┘
╭───────────────────────────────────────────────────── Conclusion ─────────────────────────────────────────────────────╮
│ Verdict: Line windows wins with 9/9 cases and rules 1-3 met on both repos. Chonkie raw: 6/9 cases; over / wrong /    │
│ lost = requests 4 / 29 / 0; flask 1 / 21 / 0.                                                                        │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
