# Report: LlamaIndex CodeSplitter (round 2)

## Question and answer

Question: does LlamaIndex `CodeSplitter` (`llama-index-core` 0.14.26) meet P4 rules 1-3 and the 9 P4 cases, when the shared scorer measures it?

Answer: no. Raw mode passes rule 1 but fails rules 2 and 3 in about 3 of 4 chunks. Snapped mode passes rule 2 but fails rules 1 and 3 a few times. Both modes pass 0 of 9 cases.

## Numbers

All numbers come from `output-1.md`, the saved run of `llamaindex/.venv/bin/python llamaindex/main.py` (exit 0).

| Measure | Line windows | LlamaIndex raw | LlamaIndex snapped | Source line |
|---|---|---|---|---|
| Cases passed | 9/9 | 0/9 | 0/9 | `output-1.md:29-31` |
| Case units whose parse raised | 0 | 9 | 9 | `output-1.md:29-31` |
| requests: chunks over limit | 0 | 0 | 3 | `output-1.md:131` |
| requests: max tokens | 512 | 512 | 559 | `output-1.md:133` |
| requests: unsplittable single lines | 0 | 0 | 0 | `output-1.md:135` |
| requests: chunks with wrong lines | 0 | 242 | 0 | `output-1.md:137` |
| requests: function lines lost | 0 | 245 | 9 | `output-1.md:139` |
| requests: functions losing lines | 0 | 201 | 9 | `output-1.md:141` |
| requests: lines cut short | 0 | 3 | 0 | `output-1.md:143` |
| requests: units whose parse raised | - | 0 | 0 | `output-1.md:145` |
| requests: chunks | 299 | 324 | 324 | `output-1.md:147` |
| requests: median tokens | 111 | 105 | 105 | `output-1.md:149` |
| requests: seconds | 0.64 | 1.5 | 1.48 | `output-1.md:151` |
| flask: chunks over limit | 0 | 0 | 3 | `output-1.md:164` |
| flask: max tokens | 512 | 512 | 526 | `output-1.md:166` |
| flask: unsplittable single lines | 0 | 0 | 0 | `output-1.md:168` |
| flask: chunks with wrong lines | 0 | 312 | 0 | `output-1.md:170` |
| flask: function lines lost | 0 | 312 | 4 | `output-1.md:172` |
| flask: functions losing lines | 0 | 290 | 3 | `output-1.md:174` |
| flask: lines cut short | 0 | 3 | 0 | `output-1.md:176` |
| flask: units whose parse raised | - | 0 | 0 | `output-1.md:178` |
| flask: chunks | 424 | 435 | 435 | `output-1.md:180` |
| flask: median tokens | 105 | 104 | 104 | `output-1.md:182` |
| flask: seconds | 0.81 | 1.18 | 1.25 | `output-1.md:184` |

Corpus: requests has 25 files and 279 functions, 16 of them over 512 tokens (`output-1.md:127`). Flask has 49 files and 406 functions, 13 of them over 512 tokens (`output-1.md:160`).

## Repeat runs

The two runs match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-1.md:193`).

## What failed and why

- **All 9 cases, both modes.** The case files are lines such as `w w w w`. They are not Python, so the parse tree starts with an `ERROR` node and the library raises `ValueError` (`code.py:301-315`). The wrapper counts each one (9 raised, `output-1.md:30-31`) and gives the unit no chunks. It does not fall back to line windows. The Failure Details show `Got: []` for each case (`output-1.md:36-124`).
- **P4-E4 (overlap).** The library has no line overlap. It never reads `chunk_lines_overlap`, and it rejects the value 0 (`gt=0`). So this case cannot pass even with Python input (`output-1.md:194`).
- **Raw rule 2 and rule 3.** The library strips each chunk (`code.py:306`). A chunk that starts with an indented line loses its indent. So its text is not the file line (242 and 312 wrong chunks), and the scorer does not count that first line as covered (245 and 312 lines lost).
- **Raw lines cut short (3 per repo).** The library cuts a long leaf node, such as a long string, inside a line (`code.py:236-275`). The library drops no text there.
- **Snapped rule 1.** Growing a chunk to whole lines adds the stripped indent and the rest of a cut line. 3 chunks per repo go over 512 tokens (max 559 and 526).
- **Snapped rule 3.** The lost lines are empty lines between two chunks. The strip removes them from both chunks, and snapping only grows a chunk to the ends of its own lines. A probe of the snapped run showed only empty lines (`''`) among the lost lines.

## Recommendation and next step

Do not use `CodeSplitter` for P4. In raw mode most chunks do not match the file lines. In snapped mode, chunks go over the limit and empty lines are lost. Also, any unit that does not parse gives no chunks. Our line windows meet rules 1-3 on both repositories (`output-1.md:199`).

Next step: the orchestrator compares this report with the text-splitter and Chonkie reports in `p4-chunking/REPORT.md`.

## Round 3: real app units in 4 languages

Question: does LlamaIndex keep rules 1-3 on the units the app really makes, in every language?

Answer: no. It is the only candidate that loses lines: raw mode loses 465 to 9057 unit lines per language, and snapped mode still loses 156 to 7140.

Each language gets its own name: python, javascript, typescript, tsx (`main.py` `LANGUAGE_NAMES`). Units come from the app (`shared/units.py`, app 5667733587d5). Every number is from `output-r3.md`. Columns: line windows / raw / snapped.

| Number | python | javascript | typescript | tsx | `output-r3.md` lines |
|---|---|---|---|---|---|
| Units, units over 512 | 793, 62 | 1193, 71 | 5402, 474 | 4457, 476 | 46, 119, 192, 265 |
| Twins passed | 9 / 5 / 5 | 9 / 5 / 5 | 9 / 5 / 5 | 9 / 5 / 5 | 29-31, 102-104, 175-177, 248-250 |
| Rule 1, chunks over limit | 0 / 0 / 13 | 0 / 0 / 19 | 0 / 0 / 85 | 0 / 0 / 137 | 50, 123, 196, 269 |
| Rule 1, max tokens | 512 / 512 / 559 | 512 / 512 / 528 | 512 / 512 / 548 | 11863 / 512 / 11863 | 52, 125, 198, 271 |
| Unsplittable single lines | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 5 / 0 / 57 | 54, 127, 200, 273 |
| Rule 2, wrong lines | 0 / 330 / 0 | 0 / 543 / 0 | 0 / 4222 / 0 | 0 / 5484 / 0 | 56, 129, 202, 275 |
| Rule 3, unit lines lost | 0 / 465 / 156 | 0 / 738 / 435 | 0 / 5593 / 4037 | 0 / 9057 / 7140 | 58, 131, 204, 277 |
| Rule 3, units losing lines | 0 / 62 / 45 | 0 / 71 / 53 | 0 / 444 / 303 | 0 / 463 / 380 | 60, 133, 206, 279 |
| Lines cut short | 0 / 12 / 0 | 0 / 62 / 0 | 0 / 893 / 0 | 0 / 958 / 0 | 62, 135, 208, 281 |
| Repeated lines | 6720 / 6713 / 6713 | 8516 / 8260 / 8260 | 23395 / 21081 / 21081 | 44491 / 42437 / 42437 | 64, 137, 210, 283 |
| ID collisions | 0 / 18 / 18 | 4 / 310 / 310 | 48 / 3143 / 3143 | 244 / 5520 / 5520 | 66, 139, 212, 285 |
| Windows without the unit name | 130 / 242 / 240 | 180 / 410 / 355 | 880 / 3580 / 3519 | 1220 / 5032 / 5022 | 68, 141, 214, 287 |
| Units the library raised on | 0 / 0 / 0 | 0 / 3 / 3 | 0 / 36 / 36 | 0 / 47 / 47 | 70, 143, 216, 289 |
| Chunks | 963 / 1105 / 1105 | 1400 / 1665 / 1665 | 6341 / 9159 / 9159 | 5692 / 9473 / 9473 | 72, 145, 218, 291 |
| Seconds | 1.95 / 4.79 / 4.88 | 2.12 / 0.9 / 0.87 | 9.61 / 4.72 / 4.68 | 12.83 / 8.82 / 8.79 | 74, 147, 220, 293 |

Repeat runs: "stable (run 1 = run 2, seconds excluded)" (`output-r3.md:299`).

What failed and why:
- Round 2 found the library strips each chunk, so edge lines are lost, and snapping cannot bring back a dropped line. Round 3 did not re-check that cause per language.
- It raised a parse error on 3 javascript, 36 typescript and 47 tsx units. Those units get no chunks, so all their lines count as lost (no fallback, by design).
- Repeated lines are lower than for the line windows only because lines are lost, not because of better cuts.
- Real code now parses: twins pass 5/9 in each language, against 0/9 word cases in round 2. The same 4 twins fail: P4-M2, E4, E7 and B1.

Recommendation: drop LlamaIndex. It breaks rule 3 in all 4 languages, in both modes.
