╭─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 3: line-window baseline                                                                                                │
│ App units (app 5667733587d5) in 4 languages, scored on rules 1-3, repeats, ID collisions, missing names and 36 real-code twins. │
│ 2 runs × 2 strategies × 4 languages × (9 twins + app units over 512 tokens)                                                     │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
───────────────────────────────────────────────────────────── python: 9 real-code twins, before (Char cut (today)) / after (Line windows) ──────────────────────────────────────────────────────────────
                                                 Case Report (python)                                                  
┏━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┓
┃ #            ┃ Case                                                                      ┃ Before ┃ After ┃ Delta   ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━┩
│ P4-M2-python │ A long function becomes windows covering every line                       │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E1-python │ Exactly at the limit stays one chunk                                      │ PASS   │ PASS  │ same    │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E2-python │ Over-limit fallback chunk (file with no functions, 12 lines)              │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E3-python │ Over-limit module chunk: 40 top-level lines (5-44) between two functions  │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E4-python │ Overlap of 2 lines                                                        │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E6-python │ Text over 3000 characters (3,500) in 12 long words, under the token limit │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E7-python │ The 2 special tokens count: 18 words = limit, so it splits                │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B1-python │ One line alone over the limit (line 3 holds 30 words)                     │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B2-python │ Form feed inside line 3 of a 12-line fallback file                        │ FAIL   │ PASS  │ FIXED ✓ │
└──────────────┴───────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────┘
  Char cut (today)        : 1/9 twins passed
  Line windows            : 9/9 twins passed
  Regressions (before PASS → after FAIL) : 0
  Fixes       (before FAIL → after PASS) : 8
─────────────────────────────────────────────────────────────────────────────────────── Failure Details (python) ───────────────────────────────────────────────────────────────────────────────────────
P4-M2-python (Char cut (today))  Expected: [[1, 4], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E2-python (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
P4-E3-python (Char cut (today))  Expected: [[5, 8], [9, 12], [13, 16], [17, 20], [21, 24], [25, 28], [29, 32], [33, 36], [37, 40], [41, 44]]  Got: [[5, 44]]  Failed Reason: windows differ from the row
P4-E4-python (Char cut (today))  Expected: [[1, 4], [3, 6], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E6-python (Char cut (today))  Expected: [[1, 3]]  Got: [[1, 3]]  Failed Reason: window text is not the file's lines: 1-3
P4-E7-python (Char cut (today))  Expected: [[1, 4], [5, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B1-python (Char cut (today))  Expected: [[1, 2], [3, 3], [4, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B2-python (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
────────────────────────────────────────────────────────────────────────────────── python: app units over 512 tokens ───────────────────────────────────────────────────────────────────────────────────
  793 units, 62 over 512 tokens, from flask, requests
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Measure                                         ┃ Char cut (today) ┃ Line windows ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit                       │               62 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 1: max tokens                              │             1018 │          512 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Unsplittable single lines                       │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 2: chunks with wrong lines                 │               38 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: unit lines lost                         │             5500 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: units losing lines                      │               38 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Lines cut short                                 │               38 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Repeated lines (across units)                   │             6720 │         6720 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ ID collisions (chunks sharing file:name:start)  │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Windows without the unit name (after the first) │                0 │          130 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Units the library raised on                     │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Chunks (all units)                              │              793 │          963 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Seconds                                         │             0.08 │         1.81 │
└─────────────────────────────────────────────────┴──────────────────┴──────────────┘
  Char cut (today)         over-limit units losing no line XXXXXXXX............  24/62  (38%)
  Line windows             over-limit units losing no line XXXXXXXXXXXXXXXXXXXX  62/62  (100%)
─────────────────────────────────────────────────────────── javascript: 9 real-code twins, before (Char cut (today)) / after (Line windows) ────────────────────────────────────────────────────────────
                                                 Case Report (javascript)                                                  
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┓
┃ #                ┃ Case                                                                      ┃ Before ┃ After ┃ Delta   ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━┩
│ P4-M2-javascript │ A long function becomes windows covering every line                       │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E1-javascript │ Exactly at the limit stays one chunk                                      │ PASS   │ PASS  │ same    │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E2-javascript │ Over-limit fallback chunk (file with no functions, 12 lines)              │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E3-javascript │ Over-limit module chunk: 40 top-level lines (5-44) between two functions  │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E4-javascript │ Overlap of 2 lines                                                        │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E6-javascript │ Text over 3000 characters (3,500) in 12 long words, under the token limit │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E7-javascript │ The 2 special tokens count: 18 words = limit, so it splits                │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B1-javascript │ One line alone over the limit (line 3 holds 30 words)                     │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B2-javascript │ Form feed inside line 3 of a 12-line fallback file                        │ FAIL   │ PASS  │ FIXED ✓ │
└──────────────────┴───────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────┘
  Char cut (today)        : 1/9 twins passed
  Line windows            : 9/9 twins passed
  Regressions (before PASS → after FAIL) : 0
  Fixes       (before FAIL → after PASS) : 8
───────────────────────────────────────────────────────────────────────────────────── Failure Details (javascript) ─────────────────────────────────────────────────────────────────────────────────────
P4-M2-javascript (Char cut (today))  Expected: [[1, 4], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E2-javascript (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
P4-E3-javascript (Char cut (today))  Expected: [[5, 8], [9, 12], [13, 16], [17, 20], [21, 24], [25, 28], [29, 32], [33, 36], [37, 40], [41, 44]]  Got: [[5, 44]]  Failed Reason: windows differ from the
row
P4-E4-javascript (Char cut (today))  Expected: [[1, 4], [3, 6], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E6-javascript (Char cut (today))  Expected: [[1, 3]]  Got: [[1, 3]]  Failed Reason: window text is not the file's lines: 1-3
P4-E7-javascript (Char cut (today))  Expected: [[1, 4], [5, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B1-javascript (Char cut (today))  Expected: [[1, 2], [3, 3], [4, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B2-javascript (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
──────────────────────────────────────────────────────────────────────────────── javascript: app units over 512 tokens ─────────────────────────────────────────────────────────────────────────────────
  1193 units, 71 over 512 tokens, from chartjs, excalidraw
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Measure                                         ┃ Char cut (today) ┃ Line windows ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit                       │               71 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 1: max tokens                              │             1042 │          512 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Unsplittable single lines                       │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 2: chunks with wrong lines                 │               37 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: unit lines lost                         │             6825 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: units losing lines                      │               37 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Lines cut short                                 │               34 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Repeated lines (across units)                   │             8516 │         8516 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ ID collisions (chunks sharing file:name:start)  │                0 │            4 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Windows without the unit name (after the first) │                0 │          180 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Units the library raised on                     │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Chunks (all units)                              │             1193 │         1400 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Seconds                                         │             0.09 │         2.06 │
└─────────────────────────────────────────────────┴──────────────────┴──────────────┘
  Char cut (today)         over-limit units losing no line XXXXXXXXXX..........  34/71  (47%)
  Line windows             over-limit units losing no line XXXXXXXXXXXXXXXXXXXX  71/71  (100%)
─────────────────────────────────────────────────────────── typescript: 9 real-code twins, before (Char cut (today)) / after (Line windows) ────────────────────────────────────────────────────────────
                                                 Case Report (typescript)                                                  
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┓
┃ #                ┃ Case                                                                      ┃ Before ┃ After ┃ Delta   ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━┩
│ P4-M2-typescript │ A long function becomes windows covering every line                       │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E1-typescript │ Exactly at the limit stays one chunk                                      │ PASS   │ PASS  │ same    │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E2-typescript │ Over-limit fallback chunk (file with no functions, 12 lines)              │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E3-typescript │ Over-limit module chunk: 40 top-level lines (5-44) between two functions  │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E4-typescript │ Overlap of 2 lines                                                        │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E6-typescript │ Text over 3000 characters (3,500) in 12 long words, under the token limit │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E7-typescript │ The 2 special tokens count: 18 words = limit, so it splits                │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B1-typescript │ One line alone over the limit (line 3 holds 30 words)                     │ FAIL   │ PASS  │ FIXED ✓ │
├──────────────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B2-typescript │ Form feed inside line 3 of a 12-line fallback file                        │ FAIL   │ PASS  │ FIXED ✓ │
└──────────────────┴───────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────┘
  Char cut (today)        : 1/9 twins passed
  Line windows            : 9/9 twins passed
  Regressions (before PASS → after FAIL) : 0
  Fixes       (before FAIL → after PASS) : 8
───────────────────────────────────────────────────────────────────────────────────── Failure Details (typescript) ─────────────────────────────────────────────────────────────────────────────────────
P4-M2-typescript (Char cut (today))  Expected: [[1, 4], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E2-typescript (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
P4-E3-typescript (Char cut (today))  Expected: [[5, 8], [9, 12], [13, 16], [17, 20], [21, 24], [25, 28], [29, 32], [33, 36], [37, 40], [41, 44]]  Got: [[5, 44]]  Failed Reason: windows differ from the
row
P4-E4-typescript (Char cut (today))  Expected: [[1, 4], [3, 6], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E6-typescript (Char cut (today))  Expected: [[1, 3]]  Got: [[1, 3]]  Failed Reason: window text is not the file's lines: 1-3
P4-E7-typescript (Char cut (today))  Expected: [[1, 4], [5, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B1-typescript (Char cut (today))  Expected: [[1, 2], [3, 3], [4, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B2-typescript (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
──────────────────────────────────────────────────────────────────────────────── typescript: app units over 512 tokens ─────────────────────────────────────────────────────────────────────────────────
  5402 units, 474 over 512 tokens, from chartjs, excalidraw, zod
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Measure                                         ┃ Char cut (today) ┃ Line windows ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit                       │              474 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 1: max tokens                              │             1369 │          512 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Unsplittable single lines                       │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 2: chunks with wrong lines                 │              231 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: unit lines lost                         │            18337 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: units losing lines                      │              231 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Lines cut short                                 │              225 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Repeated lines (across units)                   │            23395 │        23395 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ ID collisions (chunks sharing file:name:start)  │               36 │           48 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Windows without the unit name (after the first) │                0 │          880 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Units the library raised on                     │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Chunks (all units)                              │             5402 │         6341 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Seconds                                         │             0.61 │         9.21 │
└─────────────────────────────────────────────────┴──────────────────┴──────────────┘
  Char cut (today)         over-limit units losing no line XXXXXXXXXX..........  243/474  (51%)
  Line windows             over-limit units losing no line XXXXXXXXXXXXXXXXXXXX  474/474  (100%)
─────────────────────────────────────────────────────────────── tsx: 9 real-code twins, before (Char cut (today)) / after (Line windows) ───────────────────────────────────────────────────────────────
                                                 Case Report (tsx)                                                  
┏━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┓
┃ #         ┃ Case                                                                      ┃ Before ┃ After ┃ Delta   ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━┩
│ P4-M2-tsx │ A long function becomes windows covering every line                       │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E1-tsx │ Exactly at the limit stays one chunk                                      │ PASS   │ PASS  │ same    │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E2-tsx │ Over-limit fallback chunk (file with no functions, 12 lines)              │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E3-tsx │ Over-limit module chunk: 40 top-level lines (5-44) between two functions  │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E4-tsx │ Overlap of 2 lines                                                        │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E6-tsx │ Text over 3000 characters (3,500) in 12 long words, under the token limit │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-E7-tsx │ The 2 special tokens count: 18 words = limit, so it splits                │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B1-tsx │ One line alone over the limit (line 3 holds 30 words)                     │ FAIL   │ PASS  │ FIXED ✓ │
├───────────┼───────────────────────────────────────────────────────────────────────────┼────────┼───────┼─────────┤
│ P4-B2-tsx │ Form feed inside line 3 of a 12-line fallback file                        │ FAIL   │ PASS  │ FIXED ✓ │
└───────────┴───────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────┘
  Char cut (today)        : 1/9 twins passed
  Line windows            : 9/9 twins passed
  Regressions (before PASS → after FAIL) : 0
  Fixes       (before FAIL → after PASS) : 8
──────────────────────────────────────────────────────────────────────────────────────── Failure Details (tsx) ─────────────────────────────────────────────────────────────────────────────────────────
P4-M2-tsx (Char cut (today))  Expected: [[1, 4], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E2-tsx (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
P4-E3-tsx (Char cut (today))  Expected: [[5, 8], [9, 12], [13, 16], [17, 20], [21, 24], [25, 28], [29, 32], [33, 36], [37, 40], [41, 44]]  Got: [[5, 44]]  Failed Reason: windows differ from the row
P4-E4-tsx (Char cut (today))  Expected: [[1, 4], [3, 6], [5, 8]]  Got: [[1, 8]]  Failed Reason: windows differ from the row
P4-E6-tsx (Char cut (today))  Expected: [[1, 3]]  Got: [[1, 3]]  Failed Reason: window text is not the file's lines: 1-3
P4-E7-tsx (Char cut (today))  Expected: [[1, 4], [5, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B1-tsx (Char cut (today))  Expected: [[1, 2], [3, 3], [4, 5]]  Got: [[1, 5]]  Failed Reason: windows differ from the row
P4-B2-tsx (Char cut (today))  Expected: [[1, 4], [5, 8], [9, 12]]  Got: [[1, 12]]  Failed Reason: windows differ from the row
──────────────────────────────────────────────────────────────────────────────────── tsx: app units over 512 tokens ────────────────────────────────────────────────────────────────────────────────────
  4457 units, 476 over 512 tokens, from chartjs, excalidraw, zod; .tsx files with ERROR nodes: TypeScript grammar 332/356, TSX grammar 3/356
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Measure                                         ┃ Char cut (today) ┃ Line windows ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ Rule 1: chunks over limit                       │              476 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 1: max tokens                              │             2065 │        11863 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Unsplittable single lines                       │                0 │            5 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 2: chunks with wrong lines                 │              238 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: unit lines lost                         │            35063 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Rule 3: units losing lines                      │              238 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Lines cut short                                 │              234 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Repeated lines (across units)                   │            44491 │        44491 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ ID collisions (chunks sharing file:name:start)  │                4 │          244 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Windows without the unit name (after the first) │                0 │         1220 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Units the library raised on                     │                0 │            0 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Chunks (all units)                              │             4457 │         5692 │
├─────────────────────────────────────────────────┼──────────────────┼──────────────┤
│ Seconds                                         │             0.46 │        14.98 │
└─────────────────────────────────────────────────┴──────────────────┴──────────────┘
  Char cut (today)         over-limit units losing no line XXXXXXXXXX..........  238/476  (50%)
  Line windows             over-limit units losing no line XXXXXXXXXXXXXXXXXXXX  476/476  (100%)
─────────────────────────────────────────────────────────────────────────────────────────── Overall Summary ────────────────────────────────────────────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
                                                     Results per language: twins passed | over / wrong / lost / repeated / collisions / no-name                                                     
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Strategy         ┃ 9 word cases ┃ python                              ┃ javascript                          ┃ typescript                               ┃ tsx                                     ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Char cut (today) │ 1/9          │ 1/9 | 62 / 38 / 5500 / 6720 / 0 / 0 │ 1/9 | 71 / 37 / 6825 / 8516 / 0 / 0 │ 1/9 | 474 / 231 / 18337 / 23395 / 36 / 0 │ 1/9 | 476 / 238 / 35063 / 44491 / 4 / 0 │
├──────────────────┼──────────────┼─────────────────────────────────────┼─────────────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────────┤
│ Line windows     │ 9/9          │ 9/9 | 0 / 0 / 0 / 6720 / 0 / 130    │ 9/9 | 0 / 0 / 0 / 8516 / 4 / 180    │ 9/9 | 0 / 0 / 0 / 23395 / 48 / 880       │ 9/9 | 0 / 0 / 0 / 44491 / 244 / 1220    │
└──────────────────┴──────────────┴─────────────────────────────────────┴─────────────────────────────────────┴──────────────────────────────────────────┴─────────────────────────────────────────┘
╭───────────────────────────────────────────────────────────────────────────────────────────── Conclusion ─────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: Line windows has 0 rule 1-3 faults over the 4 languages and passes 36/36 twins. Char cut (today): 67352 faults, 4/36.                                                                       │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
