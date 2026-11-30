# REPORT: Chonkie CodeChunker (P4 round 2)

## Question and answer

Question: does Chonkie `CodeChunker` meet rules 1-3 and the 9 P4 cases as well as our line-window baseline?

Answer: no. Chonkie raw passes 6/9 cases and loses 0 lines, but it has chunks over the limit and chunks with wrong lines on both repositories. The line windows pass 9/9 cases with 0 / 0 / 0.

## Numbers

Every number comes from `output-1.md`. Library: chonkie 1.7.0, tree-sitter-language-pack 1.25.2 (`uv pip show`). Token limit 512, real `tokenizer.json`, 2 special tokens counted. Repositories: 25 files and 279 functions in requests, 49 files and 406 functions in flask (`output-1.md:72`, `:103`).

| Number | Line windows | Chonkie raw | Chonkie snapped | `output-1.md` line |
|---|---|---|---|---|
| Cases passed | 9/9 | 6/9 | 6/9 | 32-34 |
| Regressions / fixes (raw against line windows) | | 3 / 0 | | 35-36 |
| requests: rule 1, chunks over limit | 0 | 4 | 5 | 76 |
| requests: rule 1, max tokens | 512 | 533 | 533 | 78 |
| requests: unsplittable single lines | 0 | 0 | 0 | 80 |
| requests: rule 2, chunks with wrong lines | 0 | 29 | 0 | 82 |
| requests: rule 3, function lines lost | 0 | 0 | 0 | 84 |
| requests: lines cut short | 0 | 17 | 0 | 88 |
| requests: chunks | 299 | 301 | 301 | 90 |
| requests: median tokens | 111 | 112 | 112 | 92 |
| requests: seconds | 0.6 | 0.23 | 0.24 | 94 |
| flask: rule 1, chunks over limit | 0 | 1 | 5 | 107 |
| flask: rule 1, max tokens | 512 | 516 | 524 | 109 |
| flask: unsplittable single lines | 0 | 0 | 0 | 111 |
| flask: rule 2, chunks with wrong lines | 0 | 21 | 0 | 113 |
| flask: rule 3, function lines lost | 0 | 0 | 0 | 115 |
| flask: lines cut short | 0 | 12 | 0 | 119 |
| flask: chunks | 424 | 425 | 425 | 121 |
| flask: median tokens | 105 | 105 | 105 | 123 |
| flask: seconds | 0.78 | 0.3 | 0.31 | 125 |

Seconds are wall-clock time for one run. They are not part of the repeat-run check.

## Repeat runs

The two runs matched: "stable" (`output-1.md:134`). The check compares every case result and every repository number, except seconds.

## What failed and why

Chonkie raw and Chonkie snapped fail the same 3 cases (`output-1.md:39-69`):

- P4-E4: Chonkie has no line overlap, so the wrapper does not use `overlap=2`. This is a limit of the library. The wrapper does not fake an overlap.
- P4-E7: Chonkie cuts inside line 4, before its last word. The second chunk is "w\nw w" (characters 30-35), so it maps to lines 4-5, not 5-5. Snapped mode widens it to all of line 4, so line 4 is in 2 chunks.
- P4-B1: the 30-word line 3 is cut inside the line. Line 3 shows in 3 chunks: 3-3, 3-3 and 3-5.

On the repositories, raw mode has cuts inside lines (29 and 21 chunks with wrong lines). Chonkie sizes chunks in bytes from the average bytes per token of the whole function (`chonkie/chunker/code.py:156-163`). Thus a dense part of a function can go over the limit (4 and 1 chunks). Snapped mode makes chunks larger, so more of them go over the limit (5 and 5).

## Recommendation and next step

Do not use Chonkie `CodeChunker` in its place. It meets rule 3 only. Raw mode breaks rule 1 and rule 2. Snapped mode trades the rule 2 breaks for more rule 1 breaks. The line-window baseline meets all three rules and is as fast as needed (0.6 and 0.78 seconds).

Next step: the orchestrator compares this result with text-splitter and LlamaIndex `CodeSplitter` in `p4-chunking/REPORT.md`.

## Round 3: real app units in 4 languages

Question: does Chonkie keep rules 1-3 on the units the app really makes, in every language?

Answer: no. Raw mode goes over the limit (25 to 193 chunks) and cuts inside lines (232 to 1813 chunks) in every language. Snapped mode fixes the lines but goes over the limit more often (39 to 253).

Each language gets its own name: python, javascript, typescript, tsx (`main.py` `LANGUAGE_NAMES`). Units come from the app (`shared/units.py`, app 5667733587d5). Every number is from `output-r3.md`. Columns: line windows / raw / snapped.

| Number | python | javascript | typescript | tsx | `output-r3.md` lines |
|---|---|---|---|---|---|
| Units, units over 512 | 793, 62 | 1193, 71 | 5402, 474 | 4457, 476 | 44, 117, 189, 260 |
| Twins passed | 9 / 6 / 6 | 9 / 5 / 5 | 9 / 5 / 5 | 9 / 5 / 5 | 29-31, 100-102, 173-175, 245-247 |
| Rule 1, chunks over limit | 0 / 25 / 39 | 0 / 37 / 51 | 0 / 193 / 252 | 0 / 144 / 253 | 48, 121, 193, 264 |
| Rule 1, max tokens | 512 / 612 / 617 | 512 / 575 / 575 | 512 / 688 / 688 | 11863 / 678 / 12464 | 50, 123, 195, 266 |
| Unsplittable single lines | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 5 / 30 / 36 | 52, 125, 197, 268 |
| Rule 2, wrong lines | 0 / 232 / 0 | 0 / 284 / 0 | 0 / 1251 / 0 | 0 / 1813 / 0 | 54, 127, 199, 270 |
| Rule 3, unit lines lost | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 56, 129, 201, 272 |
| Lines cut short | 0 / 175 / 0 | 0 / 217 / 0 | 0 / 876 / 0 | 0 / 1353 / 0 | 60, 133, 205, 276 |
| Repeated lines | 6720 (all) | 8516 (all) | 23395 (all) | 44491 (all) | 62, 135, 207, 278 |
| ID collisions | 0 / 0 / 0 | 4 / 18 / 18 | 48 / 234 / 234 | 244 / 1668 / 1668 | 64, 137, 209, 280 |
| Windows without the unit name | 130 / 158 / 157 | 180 / 211 / 208 | 880 / 988 / 982 | 1220 / 1500 / 1498 | 66, 139, 211, 282 |
| Units the library raised on | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 68, 141, 213, 284 |
| Chunks | 963 / 998 / 998 | 1400 / 1432 / 1432 | 6341 / 6462 / 6462 | 5692 / 5974 / 5974 | 70, 143, 215, 286 |
| Seconds | 1.85 / 0.49 / 0.31 | 2.11 / 0.54 / 0.39 | 9.96 / 2.6 / 1.96 | 16.3 / 2.76 / 2.81 | 72, 145, 217, 288 |

Repeat runs: "stable (run 1 = run 2, seconds excluded)" (`output-r3.md:294`).

What failed and why:
- Chonkie still goes over the limit in raw mode. Round 2 traced this to sizes guessed from bytes (`p4-chunking/REPORT.md`, round 2); round 3 did not re-check the cause.
- Twins P4-E4, E7 and B1 fail in every language; P4-M2 fails in javascript, typescript and tsx (`output-r3.md:35-37, 106-109, 179-182, 251-254`).
- P4-E4 cannot pass: Chonkie has no line overlap.
- In tsx raw mode Chonkie returns 30 single lines over 512 tokens, against 5 for the line windows. It keeps lines whole only some of the time.

Recommendation: not a drop-in. Raw mode breaks rules 1 and 2; snapped mode breaks rule 1, in all 4 languages.
