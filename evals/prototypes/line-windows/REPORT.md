# REPORT: line windows (P4 baseline)

## Question and answer

Question: do whole-line token windows meet rules 1-3 and the 9 P4 cases, where today's char cut fails?

Answer: yes. The line windows pass 9/9 cases and lose 0 function lines on both repositories. The char cut passes 1/9 and loses 152 lines in requests and 229 in flask.

## Numbers

Every number comes from `output-1.md`. Repositories: psf/requests `3c7baaa05ab4`, pallets/flask `49943b5a9441`. Token limit 512, real `tokenizer.json`, 2 special tokens counted.

| Number | Char cut (today) | Line windows | `output-1.md` line |
|---|---|---|---|
| Cases passed | 1/9 | 9/9 | 29-30 |
| Fixes / regressions | | 8 / 0 | 31-32 |
| requests: files, functions, functions over 512 tokens | 25, 279, 16 | same | 76 |
| requests: rule 1, chunks over limit | 16 | 0 | 80 |
| requests: rule 1, max tokens | 1018 | 512 | 82 |
| requests: unsplittable single lines | 0 | 0 | 84 |
| requests: rule 2, chunks with wrong lines | 5 | 0 | 86 |
| requests: rule 3, function lines lost | 152 | 0 | 88 |
| requests: chunks | 279 | 299 | 94 |
| requests: median tokens | 107 | 111 | 96 |
| requests: seconds | 0.09 | 0.58 | 98 |
| flask: files, functions, functions over 512 tokens | 49, 406, 13 | same | 103 |
| flask: rule 1, chunks over limit | 13 | 0 | 107 |
| flask: rule 1, max tokens | 815 | 512 | 109 |
| flask: unsplittable single lines | 0 | 0 | 111 |
| flask: rule 2, chunks with wrong lines | 5 | 0 | 113 |
| flask: rule 3, function lines lost | 229 | 0 | 115 |
| flask: chunks | 406 | 424 | 121 |
| flask: median tokens | 104 | 105 | 123 |
| flask: seconds | 0.12 | 0.75 | 125 |

The char-cut loss of 152 and 229 lines matches today's measurement (`quality-fix/evidence-v2/sweep.txt:1-2`, `'function': (5, 152)` and `(5, 229)`).

## Repeat runs

The two runs matched: "stable" (`output-1.md:130`). The check compares every case result and every repository number, except seconds.

## What failed and why

The line windows failed no case. The char cut failed 8 cases (`output-1.md:33-73`):

- P4-M2, E2, E3, E4, E7, B1 and B2 fail because the char cut makes one chunk for the whole unit, so no windows exist.
- P4-E6 has the right line range, but its text is cut at 3000 characters, so the text is not the file's lines.

## Recommendation and next step

Keep the line windows as the baseline for round 2. Each library must reach 0 / 0 / 0 on rules 1-3 for both repositories and 9/9 cases to beat it. The cost of the baseline is 4% to 7% more chunks (20 of 279, 18 of 406) and about 6 times the seconds of the char cut (0.58 against 0.09, 0.75 against 0.12).

Next step: round 2 runs text-splitter, LlamaIndex `CodeSplitter` and Chonkie `CodeChunker` through the same scorer.

## Round 3: real app units in 4 languages

Question: do the line windows keep rules 1-3 on the units the app really makes, in every language the app reads?

Answer: yes. In python, javascript, typescript and tsx the line windows have 0 chunks over the limit, 0 wrong lines and 0 lost lines, and pass 9/9 real-code twins each.

Units come from the app itself (`shared/units.py`, app 5667733587d5). Token limit 512, pinned tokenizer, 2 special tokens counted. Every number is from `output-r3.md`.

| Number | python | javascript | typescript | tsx | `output-r3.md` lines |
|---|---|---|---|---|---|
| Units, units over 512 | 793, 62 | 1193, 71 | 5402, 474 | 4457, 476 | 43, 113, 183, 252 |
| Twins passed: char cut / line windows | 1/9 / 9/9 | 1/9 / 9/9 | 1/9 / 9/9 | 1/9 / 9/9 | 29-30, 98-99, 168-169, 238-239 |
| Rule 1, chunks over limit: char cut / line windows | 62 / 0 | 71 / 0 | 474 / 0 | 476 / 0 | 47, 117, 187, 256 |
| Rule 1, max tokens: line windows | 512 | 512 | 512 | 11863 | 49, 119, 189, 258 |
| Unsplittable single lines: line windows | 0 | 0 | 0 | 5 | 51, 121, 191, 260 |
| Rule 2, wrong lines: char cut / line windows | 38 / 0 | 37 / 0 | 231 / 0 | 238 / 0 | 53, 123, 193, 262 |
| Rule 3, unit lines lost: char cut / line windows | 5500 / 0 | 6825 / 0 | 18337 / 0 | 35063 / 0 | 55, 125, 195, 264 |
| Repeated lines (both) | 6720 | 8516 | 23395 | 44491 | 61, 131, 201, 270 |
| ID collisions: char cut / line windows | 0 / 0 | 0 / 4 | 36 / 48 | 4 / 244 | 63, 133, 203, 272 |
| Windows without the unit name: line windows | 130 | 180 | 880 | 1220 | 65, 135, 205, 274 |
| Chunks: char cut / line windows | 793 / 963 | 1193 / 1400 | 5402 / 6341 | 4457 / 5692 | 69, 139, 209, 278 |
| Seconds: char cut / line windows | 0.08 / 1.81 | 0.09 / 2.06 | 0.61 / 9.21 | 0.46 / 14.98 | 71, 141, 211, 280 |

Repeat runs: "stable (run 1 = run 2, seconds excluded)" (`output-r3.md:285`).

What this shows:
- The tsx max of 11863 tokens is 5 single lines that are each over 512 on their own. They are counted as unsplittable, not as rule-1 failures (P4-B1 ruling).
- Repeated lines are the same for both strategies. They come from the app itself: a class unit and its method units hold the same lines.
- Line windows add ID collisions (javascript 4, typescript 48, tsx 244 against 0 / 36 / 4). A one-off check found every colliding chunk is named "anonymous". In tsx, 240 of the 244 come from a later window that starts on the line where another anonymous unit starts.
- Windows after the first hold no unit name: 130 to 1220 per language. Search over those windows has no function name to match.

Next step: the ID collisions and the missing names are app-side questions for P4 (window ID and name header), not reasons to drop the line windows.

## Round 4: does search find the right code?

- Line windows reach the top 5 for 47 of 80 questions; the app today reaches 56 (`output-r4.md:331-333`).
- Adding a one-line file and unit name to every later window lifts that to 53 (`output-r4.md:335`).
- The brief's hit rule counts the app's whole unit line range, even the text cut off at 512 tokens. That favors the app.
- The app's ID key lost 148 windows to collisions (`output-r4.md:315`). Only 5 windows are over 512 tokens; with the header, 1218 are.
- The two runs match: `Repeat runs: stable (run 1 = run 2, seconds excluded)` (`output-r4.md:326`).
- Next: re-score with a hit rule that only counts text the model reads, then decide.

## Round 5: strict scoring and better search strategies

- Line windows with the name header find the answer for 76 of 120 questions; the app today finds 62 (`output-r5.md:760-762`).
- Adding keyword search (hybrid: vectors plus BM25, merged by RRF) lifts that to 88 of 120, the best of all arms (`output-r5.md:766`).
- The decision rule proposes hybrid (p 0.000042), small-to-big (p 0.007) and line-windows+name (p 0.029); bm25 alone is not (`output-r5.md:746-752`).
- Small-to-big returns whole units: 96 unit-hits, but 3 times the context; at hybrid's budget it gets 63 (`output-r5.md:718,734`).
- With the fixed ID, no window is lost; 11 true duplicates merge (`output-r5.md:714-716`).
- Repeat runs: identical except one arm's recorded app commit, which moved mid-run (`output-r5.md:755`).
- Next: build hybrid search in the app.

## Round 6: re-sorting the hybrid top 50

- This arm's `line-windows+name` chunks feed every round 6 step. Output: `output-r6.md`.
- Kept: `6d` (jina v2 multilingual reranker), 99/120 dev and 23/40 held-out, against `6-base`'s 88 and 19.
- Miss repair on `6d`: `6r1` (a header on every reranker input) scored 100, and `6r2` (sibling windows) scored 102 with no losses. Both were dropped by the keep rule.
