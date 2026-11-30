# REPORT: semantic-text-splitter `CodeSplitter` (P4 round 2)

## Question and answer

Question: does semantic-text-splitter `CodeSplitter` meet rules 1-3 and the 9 P4 cases as well as the line-window baseline?

Answer: no. It loses 0 lines, but in raw mode 65 chunks (requests) and 45 chunks (flask) start or end inside a line. Snapped to whole lines, 6 and 8 chunks go over 512 tokens.

## Numbers

Every number comes from `output-1.md`. Library: `semantic-text-splitter` 0.33.3 (`uv pip show`). Token limit 512, real `tokenizer.json`, 2 special tokens counted.

| Number | Line windows | Raw | Snapped | `output-1.md` line |
|---|---|---|---|---|
| Cases passed | 9/9 | 7/9 | 7/9 | 31-33 |
| Regressions / fixes (raw against line windows) | | 2 / 0 | | 34-35 |
| requests: files, functions, functions over 512 tokens | 25, 279, 16 | same | same | 59 |
| requests: rule 1, chunks over limit | 0 | 0 | 6 | 63 |
| requests: rule 1, max tokens | 512 | 511 | 521 | 65 |
| requests: unsplittable single lines | 0 | 0 | 0 | 67 |
| requests: rule 2, chunks with wrong lines | 0 | 65 | 0 | 69 |
| requests: rule 3, function lines lost | 0 | 0 | 0 | 71 |
| requests: lines cut short | 0 | 46 | 0 | 75 |
| requests: chunks | 299 | 330 | 330 | 77 |
| requests: median tokens | 111 | 105 | 105 | 79 |
| requests: seconds | 0.63 | 0.23 | 0.27 | 81 |
| flask: files, functions, functions over 512 tokens | 49, 406, 13 | same | same | 90 |
| flask: rule 1, chunks over limit | 0 | 0 | 8 | 94 |
| flask: rule 1, max tokens | 512 | 511 | 536 | 96 |
| flask: unsplittable single lines | 0 | 0 | 0 | 98 |
| flask: rule 2, chunks with wrong lines | 0 | 45 | 0 | 100 |
| flask: rule 3, function lines lost | 0 | 0 | 0 | 102 |
| flask: lines cut short | 0 | 31 | 0 | 106 |
| flask: chunks | 424 | 439 | 439 | 108 |
| flask: median tokens | 105 | 102 | 103 | 110 |
| flask: seconds | 0.79 | 0.29 | 0.28 | 112 |

The line-window numbers are the same as in `line-windows/output-1.md`.

## Repeat runs

The two runs matched: "stable" (`output-1.md:121`). The check compares every case result and every repository number, except seconds.

## What failed and why

Failures in `output-1.md:36-56`:

- P4-E4 fails in both modes. The case needs 2 lines of overlap. The library counts overlap in tokens, so the wrapper gives it 0. This is a limit of the library.
- P4-B1 fails in both modes. Line 3 has 30 words, over the limit of 18. The library cuts it into 2 pieces, so line 3 shows two times: `[3, 3], [3, 3]`. The baseline keeps the long line as one window.
- Raw mode breaks rule 2 (`output-1.md:69,100`). The library cuts after the indent of the next line. So a chunk ends with spaces of the next line, and the next chunk starts inside that line.
- Snapped mode breaks rule 1 (`output-1.md:63,94`). When a chunk grows to whole lines, it can pass the limit by up to 24 tokens (536 against 512).

## Recommendation and next step

Do not take this library as it is. The baseline is better on rules 1-3 and on the cases. The library is about 2.7 times faster: 0.23 s against 0.63 s in requests, and 0.29 s against 0.79 s in flask. But it gives 4% to 10% more chunks (31 more of 299, 15 more of 424).

Next step: the orchestrator compares this report with the LlamaIndex and Chonkie reports in `p4-chunking/REPORT.md`.

## Round 3: real app units in 4 languages

Question: does text-splitter keep rules 1-3 on the units the app really makes, in every language?

Answer: no. Raw mode never goes over the limit and loses no line, but it cuts inside lines in every language (369 to 4574 wrong chunks). Snapped mode fixes the lines but then goes over the limit (43 to 325 chunks).

Each language gets its own grammar: python, javascript, typescript and tsx (`main.py` `GRAMMARS`). Units come from the app (`shared/units.py`, app 5667733587d5). Every number is from `output-r3.md`. Columns: line windows / raw / snapped.

| Number | python | javascript | typescript | tsx | `output-r3.md` lines |
|---|---|---|---|---|---|
| Units, units over 512 | 793, 62 | 1193, 71 | 5402, 474 | 4457, 476 | 46, 119, 192, 263 |
| Twins passed | 9 / 5 / 5 | 9 / 5 / 5 | 9 / 5 / 5 | 9 / 5 / 5 | 29-31, 102-104, 175-177, 248-250 |
| Rule 1, chunks over limit | 0 / 0 / 43 | 0 / 0 / 52 | 0 / 0 / 224 | 0 / 0 / 325 | 50, 123, 196, 267 |
| Rule 1, max tokens | 512 / 512 / 536 | 512 / 512 / 543 | 512 / 512 / 590 | 11863 / 512 / 11894 | 52, 125, 198, 269 |
| Unsplittable single lines | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 5 / 0 / 47 | 54, 127, 200, 271 |
| Rule 2, wrong lines | 0 / 369 / 0 | 0 / 520 / 0 | 0 / 3730 / 0 | 0 / 4574 / 0 | 56, 129, 202, 273 |
| Rule 3, unit lines lost | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 58, 131, 204, 275 |
| Lines cut short | 0 / 295 / 0 | 0 / 340 / 0 | 0 / 2005 / 0 | 0 / 2303 / 0 | 62, 135, 208, 279 |
| Repeated lines | 6720 (all) | 8516 (all) | 23395 (all) | 44491 (all) | 64, 137, 210, 281 |
| ID collisions | 0 / 54 / 54 | 4 / 306 / 306 | 48 / 2888 / 2888 | 244 / 4663 / 4663 | 66, 139, 212, 283 |
| Windows without the unit name | 130 / 226 / 225 | 180 / 383 / 324 | 880 / 3037 / 2969 | 1220 / 4065 / 4051 | 68, 141, 214, 285 |
| Units the library raised on | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 70, 143, 216, 287 |
| Chunks | 963 / 1104 / 1104 | 1400 / 1642 / 1642 | 6341 / 8661 / 8661 | 5692 / 8555 / 8555 | 72, 145, 218, 289 |
| Seconds | 1.94 / 0.74 / 0.74 | 2.26 / 0.99 / 0.99 | 10.85 / 6.54 / 7.03 | 13.88 / 9.38 / 9.68 | 74, 147, 220, 291 |

Repeat runs: "stable (run 1 = run 2, seconds excluded)" (`output-r3.md:297`).

What failed and why:
- The same 4 twins fail in every language: P4-M2, E4, E7 and B1. The library cuts at syntax nodes, so the first chunk ends after the function header (for example `[[1, 1], [1, 5], [5, 8]]` for P4-M2-javascript, `output-r3.md:108`).
- P4-E4 cannot pass: the library counts overlap in tokens, not lines, so 0 is passed.
- On P4-B1 the library cuts the one long line into many pieces (`[3, 3]` many times), so line 3 is never one window.
- Many chunks start on the same line, so ID collisions rise from 0 / 4 / 48 / 244 (line windows) to 54 / 306 / 2888 / 4663.

Recommendation: not a drop-in. Raw mode breaks rule 2 and snapped mode breaks rule 1, in all 4 languages.

## Round 4: does search find the right code?

- Snapped text-splitter chunks reach the top 5 for 48 of 80 questions; the app today reaches 56 (`output-r4.md:255-257`).
- The app's ID key (file, name, start line) overwrote 5596 of 19962 chunks (`output-r4.md:239`), because snapped windows share start lines.
- So this arm loses more chunks to collisions than any other before search starts. It would need an end line in the ID.
- The two runs match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-r4.md:250`).
- Next: drop this arm unless the app's ID gains the end line.

## Round 5: strict scoring and the fixed ID

- With the fixed ID, snapped text-splitter chunks find the answer for 75 of 120 questions; the app today finds 62 (`output-r5.md:446-448`).
- The decision rule proposes it (22 fixes, 9 regressions, p 0.029, all 4 languages won; `output-r5.md:438`).
- Of the 5596 chunks the app's old ID overwrote, 3288 were true duplicates; the fixed ID keeps the other 2308 (`output-r5.md:418-424`).
- It returns the smallest context of all arms, a median of 1318 tokens in the top 5 (`output-r5.md:426`).
- The two runs match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-r5.md:441`).
- Next: hybrid search over line windows beats it (88 of 120); see `REPORT.md`, round 5.
