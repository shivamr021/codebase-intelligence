╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 chunking: semantic-text-splitter CodeSplitter                                                                 │
│ Line-window baseline against the library's raw and line-snapped offsets, scored on rules 1-3 and the 9 P4 cases. │
│ 2 runs × 3 strategies × (9 cases + 2 repos)                                                                      │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
──────────────────────────── 9 P4 cases: before (line windows) / after (text-splitter raw) ─────────────────────────────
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
│ P4-E7 │ The 2 special tokens count: 18 words = limit, so it splits          │  PASS  │ PASS  │    same     │  PASS   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-B1 │ One line alone over the limit (line 3 holds 30 words)               │  PASS  │ FAIL  │ REGRESSED ✗ │  FAIL   │
├───────┼─────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────────┼─────────┤
│ P4-B2 │ Form feed inside line 3 of a 12-line fallback file                  │  PASS  │ PASS  │    same     │  PASS   │
└───────┴─────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴─────────┘
  Line windows          : 9/9 passed
  text-splitter raw     : 7/9 passed
  text-splitter snapped : 7/9 passed
  Regressions (before PASS → after FAIL) : 2
  Fixes       (before FAIL → after PASS) : 0
─────────────────────────────────────────────────── Failure Details ────────────────────────────────────────────────────

P4-E4 (text-splitter raw)
  Expected: [[1, 4], [3, 6], [5, 8]]
  Got:      [[1, 4], [5, 8]]
  Failed Reason: windows differ from the row

P4-B1 (text-splitter raw)
  Expected: [[1, 2], [3, 3], [4, 5]]
  Got:      [[1, 2], [3, 3], [3, 3], [4, 5]]
  Failed Reason: windows differ from the row

P4-E4 (text-splitter snapped)
  Expected: [[1, 4], [3, 6], [5, 8]]
  Got:      [[1, 4], [5, 8]]
  Failed Reason: windows differ from the row

P4-B1 (text-splitter snapped)
  Expected: [[1, 2], [3, 3], [4, 5]]
  Got:      [[1, 2], [3, 3], [3, 3], [4, 5]]
  Failed Reason: windows differ from the row

────────────────────────────────────────── Repo: requests (limit 512 tokens) ───────────────────────────────────────────
  25 files, 279 functions, 16 over 512 tokens
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Measure                         ┃ Line windows ┃ text-splitter raw ┃ text-splitter snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit       │            0 │                 0 │                     6 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 1: max tokens              │          512 │               511 │                   521 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Unsplittable single lines       │            0 │                 0 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 2: chunks with wrong lines │            0 │                65 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 3: function lines lost     │            0 │                 0 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 3: functions losing lines  │            0 │                 0 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Lines cut short                 │            0 │                46 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Chunks                          │          299 │               330 │                   330 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Median tokens                   │          111 │               105 │                   105 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Seconds                         │         0.63 │              0.23 │                  0.27 │
└─────────────────────────────────┴──────────────┴───────────────────┴───────────────────────┘
  Line windows           chunks within limit    XXXXXXXXXXXXXXXXXXXX  299/299  (100%)
  Line windows           chunks with right lines XXXXXXXXXXXXXXXXXXXX  299/299  (100%)
  text-splitter raw      chunks within limit    XXXXXXXXXXXXXXXXXXXX  330/330  (100%)
  text-splitter raw      chunks with right lines XXXXXXXXXXXXXXXX....  265/330  (80%)
  text-splitter snapped  chunks within limit    XXXXXXXXXXXXXXXXXXXX  324/330  (98%)
  text-splitter snapped  chunks with right lines XXXXXXXXXXXXXXXXXXXX  330/330  (100%)
──────────────────────────────────────────── Repo: flask (limit 512 tokens) ────────────────────────────────────────────
  49 files, 406 functions, 13 over 512 tokens
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Measure                         ┃ Line windows ┃ text-splitter raw ┃ text-splitter snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit       │            0 │                 0 │                     8 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 1: max tokens              │          512 │               511 │                   536 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Unsplittable single lines       │            0 │                 0 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 2: chunks with wrong lines │            0 │                45 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 3: function lines lost     │            0 │                 0 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Rule 3: functions losing lines  │            0 │                 0 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Lines cut short                 │            0 │                31 │                     0 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Chunks                          │          424 │               439 │                   439 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Median tokens                   │          105 │               102 │                   103 │
├─────────────────────────────────┼──────────────┼───────────────────┼───────────────────────┤
│ Seconds                         │         0.79 │              0.29 │                  0.28 │
└─────────────────────────────────┴──────────────┴───────────────────┴───────────────────────┘
  Line windows           chunks within limit    XXXXXXXXXXXXXXXXXXXX  424/424  (100%)
  Line windows           chunks with right lines XXXXXXXXXXXXXXXXXXXX  424/424  (100%)
  text-splitter raw      chunks within limit    XXXXXXXXXXXXXXXXXXXX  439/439  (100%)
  text-splitter raw      chunks with right lines XXXXXXXXXXXXXXXXXX..  394/439  (89%)
  text-splitter snapped  chunks within limit    XXXXXXXXXXXXXXXXXXXX  431/439  (98%)
  text-splitter snapped  chunks with right lines XXXXXXXXXXXXXXXXXXXX  439/439  (100%)
─────────────────────────────────────────────────── Overall Summary ────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
  Library overlap counts tokens, not lines: 0 is passed, so P4-E4 cannot pass (library limit).
  Snapped: rule 2 is true by construction; rule 1 can fail and is counted.
                                               Results                                               
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Strategy              ┃ Cases passed ┃ requests: over / wrong / lost ┃ flask: over / wrong / lost ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Line windows          │     9/9      │           0 / 0 / 0           │         0 / 0 / 0          │
├───────────────────────┼──────────────┼───────────────────────────────┼────────────────────────────┤
│ text-splitter raw     │     7/9      │          0 / 65 / 0           │         0 / 45 / 0         │
├───────────────────────┼──────────────┼───────────────────────────────┼────────────────────────────┤
│ text-splitter snapped │     7/9      │           6 / 0 / 0           │         8 / 0 / 0          │
└───────────────────────┴──────────────┴───────────────────────────────┴────────────────────────────┘
╭───────────────────────────────────────────────────── Conclusion ─────────────────────────────────────────────────────╮
│ Verdict: Line windows wins with 0 rule 1-3 faults on the repos and 9/9 cases. text-splitter raw: 110 faults, 7/9;    │
│ text-splitter snapped: 14 faults, 7/9.                                                                               │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
